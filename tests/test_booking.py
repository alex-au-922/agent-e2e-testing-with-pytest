import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, cast
from uuid import uuid4

import boto3
import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import HttpWaitStrategy, LogMessageWaitStrategy

from agent_testing_demo.__main__ import MODEL_ID
from tests.local_model import model_file

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient


@dataclass(frozen=True)
class BookingTable:
    endpoint: str
    name: str
    client: DynamoDBClient
    test_id: str


@dataclass(frozen=True)
class FaultProxy:
    endpoint: str
    fault: str
    container: DockerContainer


class BookingResult(TypedDict):
    booking_id: str
    tool_call_ids: list[str]
    tool_calls: int


@pytest.fixture(scope="session")
def docker_network() -> Iterator[Network]:
    with Network() as network:
        yield network


def local_service(image: str, port: int) -> DockerContainer:
    service = DockerContainer(image)
    # Docker supports a host address plus a dynamic port. Testcontainers types
    # expose only the simpler integer form, which binds every host interface.
    service.ports[str(port)] = ("127.0.0.1", None)  # pyright: ignore[reportArgumentType]
    return service


def inference(network: Network) -> DockerContainer:
    return (
        DockerContainer(
            "ghcr.io/ggml-org/llama.cpp:server"
            "@sha256:9547102e04ebb17443c8251ee0dd7fddfe4ecfe5a770d8a8dfba6ad12abc84b0"
        )
        .with_network(network)
        .with_network_aliases("inference")
        .with_volume_mapping(model_file(), "/models/booking.gguf", mode="ro")
        .with_command(
            f"-m /models/booking.gguf --alias {MODEL_ID} --host 0.0.0.0 --port 8080 "
            "--no-ui --jinja --reasoning off --parallel 2 --ctx-size 8192 "
            "--threads 6 --temp 0 --seed 42"
        )
        .waiting_for(
            LogMessageWaitStrategy("listening on http").with_startup_timeout(120)
        )
    )


@pytest.fixture(scope="session")
def endpoint(docker_network: Network, request: pytest.FixtureRequest) -> Iterator[str]:
    port = 4566
    floci = (
        local_service(
            "floci/floci:2.3.0"
            "@sha256:e0b292df4dc9559b7b1bf4f51bdda4bb8e269276236438cd03cae661260ea8a9",
            port,
        )
        .with_network(docker_network)
        .with_network_aliases("floci")
        .waiting_for(HttpWaitStrategy(port, "/_floci/health"))
    )
    with ExitStack() as services:
        if getattr(request, "param", "proxy") == "proxy":
            services.enter_context(inference(docker_network))
            floci.with_env("FLOCI_SERVICES_BEDROCK_RUNTIME_BACKEND", "proxy")
            floci.with_env(
                "FLOCI_SERVICES_BEDROCK_RUNTIME_PROXY_URL", "http://inference:8080/v1"
            )
            floci.with_env("FLOCI_SERVICES_BEDROCK_RUNTIME_PROXY_PASSTHROUGH", "true")
        services.enter_context(floci)
        yield f"http://{floci.get_container_host_ip()}:{floci.get_exposed_port(port)}"


@pytest.fixture
def fault_proxy(
    docker_network: Network, request: pytest.FixtureRequest, tmp_path: Path
) -> Iterator[FaultProxy]:
    fault = cast(str, request.param)
    mode = tmp_path / "fault_mode.lua"
    mode.write_text(f"return {json.dumps(fault)}\n")
    scripts = Path(__file__).with_name("openresty")
    port = 8080
    with (
        local_service(
            "openresty/openresty:1.29.2.5-1-alpine"
            "@sha256:57ff12584886d4bdcd415b52580ef194d06f361ebaeb07f9155b1af8ac957cf6",
            port,
        )
        .with_network(docker_network)
        .with_volume_mapping(
            scripts / "nginx.conf", "/usr/local/openresty/nginx/conf/nginx.conf"
        )
        .with_volume_mapping(scripts / "booking_fault.lua", "/faults/booking_fault.lua")
        .with_volume_mapping(mode, "/faults/fault_mode.lua")
        .waiting_for(HttpWaitStrategy(port, "/health"))
    ) as container:
        yield FaultProxy(
            f"http://{container.get_container_host_ip()}:{container.get_exposed_port(port)}",
            fault,
            container,
        )


@pytest.fixture
def table(endpoint: str, request: pytest.FixtureRequest) -> Iterator[BookingTable]:
    client = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=endpoint,
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    name = f"bookings-{uuid4().hex}"
    client.create_table(
        TableName=name,
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        BillingMode="PAY_PER_REQUEST",
    )
    client.get_waiter("table_exists").wait(
        TableName=name, WaiterConfig={"Delay": 1, "MaxAttempts": 20}
    )
    try:
        client.put_item(
            TableName=name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "10"}}
        )
        yield BookingTable(endpoint, name, client, request.node.nodeid)
    finally:
        client.delete_table(TableName=name)
        client.close()


def book(
    table: BookingTable,
    *options: str,
    confirmation_id: str = "confirmed-1",
    endpoint: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--context",
            table.test_id,
            "-m",
            "agent_testing_demo",
            "--endpoint",
            endpoint or table.endpoint,
            "--table",
            table.name,
            *options,
            "book",
            "--confirmation-id",
            confirmation_id,
            "--prompt",
            "我确认报名，帮我留一个位。",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=150,
        env={**os.environ, "OTEL_SDK_DISABLED": "true"},
    )


def booking_result(process: subprocess.CompletedProcess[str]) -> BookingResult:
    assert process.returncode == 0, process.stderr
    result = cast(BookingResult, json.loads(process.stdout))
    call_ids = result["tool_call_ids"]
    assert result["tool_calls"] == len(call_ids) == len(set(call_ids))
    return result


def persisted_state(table: BookingTable) -> tuple[int, list[str]]:
    items = table.client.scan(TableName=table.name, ConsistentRead=True)["Items"]
    remaining: int | None = None
    booking_ids: list[str] = []
    for item in items:
        key = item["pk"].get("S")
        assert key is not None
        if key == "capacity":
            count = item["remaining"].get("N")
            assert count is not None
            remaining = int(count)
        elif key.startswith("booking#"):
            booking_id = item["booking_id"].get("S")
            assert booking_id is not None
            booking_ids.append(booking_id)
    assert remaining is not None
    return remaining, booking_ids


def test_one_confirmation_takes_one_seat(table: BookingTable) -> None:
    result = booking_result(book(table))

    remaining, booking_ids = persisted_state(table)
    assert remaining == 9
    assert booking_ids == [result["booking_id"]]

    print(f"报名回执  {result['booking_id']}")
    print(f"独立查表  {booking_ids[0]}")
    print(
        f"工具执行 {result['tool_calls']} 次  |  名单 {len(booking_ids)} 笔  |  "
        f"剩 {remaining} 个位  |  编号一致"
    )


def test_separate_confirmations_make_separate_bookings(table: BookingTable) -> None:
    first = booking_result(book(table))
    second = booking_result(book(table, confirmation_id="confirmed-2"))

    assert first["tool_calls"] == second["tool_calls"] == 1
    assert first["booking_id"] != second["booking_id"]
    remaining, booking_ids = persisted_state(table)
    assert remaining == 8
    assert set(booking_ids) == {first["booking_id"], second["booking_id"]}


@pytest.mark.parametrize(
    "fault_proxy", ["timeout-before-commit", "timeout-after-commit"], indirect=True
)
def test_retry_reserves_one_seat(table: BookingTable, fault_proxy: FaultProxy) -> None:
    result = booking_result(book(table, endpoint=fault_proxy.endpoint))

    _, log = fault_proxy.container.get_logs()
    assert log.count(f"{fault_proxy.fault}:".encode()) == 1

    # A scenario check. The public contract below is about seats and receipts.
    assert result["tool_calls"] == 2
    remaining, booking_ids = persisted_state(table)
    first_write = re.search(rb"timeout-after-commit: saved ([a-f0-9-]+)", log)
    if fault_proxy.fault == "timeout-after-commit":
        assert first_write is not None
        print(f"首次写入  {first_write[1].decode()}  |  回执被延迟")
    else:
        assert b"first write held at OpenResty" in log
        print("首次请求被拦住，尚未写入")

    print(f"重试回执  {result['booking_id']}")
    print(
        f"确认 1 次  |  工具执行 {result['tool_calls']} 次  |  "
        f"名单 {len(booking_ids)} 笔  |  剩 {remaining} 个位"
    )
    assert remaining == 9, "一次确认只能占一个名额"
    assert booking_ids == [result["booking_id"]], (
        f"名单 {len(booking_ids)} 笔，剩 {remaining} 位。"
        f"名单编号 {', '.join(booking_ids)}，回执编号 {result['booking_id']}"
    )
    if first_write is not None:
        assert result["booking_id"] == first_write[1].decode()


def test_blank_confirmation_is_rejected_before_writing(table: BookingTable) -> None:
    rejected = book(table, confirmation_id="  ")

    assert rejected.returncode != 0
    assert "confirmation_id" in rejected.stderr
    assert rejected.stdout == ""
    assert persisted_state(table) == (10, [])


def test_two_people_compete_for_last_seat(table: BookingTable) -> None:
    table.client.put_item(
        TableName=table.name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "1"}}
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [
            pool.submit(book, table, confirmation_id=who) for who in ("lin", "chen")
        ]
        replies = [attempt.result() for attempt in attempts]

    (success,) = [booking_result(reply) for reply in replies if reply.returncode == 0]
    (failure,) = [reply for reply in replies if reply.returncode != 0]
    assert failure.stdout == ""
    assert "TransactionCanceledException" in failure.stderr
    assert persisted_state(table) == (0, [success["booking_id"]])
    print("最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0")


def test_two_processes_submit_the_same_confirmation(table: BookingTable) -> None:
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(book, table) for _ in range(2)]
        first, second = [booking_result(attempt.result()) for attempt in attempts]

    assert first["booking_id"] == second["booking_id"]
    assert persisted_state(table) == (9, [first["booking_id"]])
    print("同一次确认  |  2 个进程  |  同一个编号  |  报名 1 笔  |  空位 9")


def test_fresh_process_recovers_booking_after_commit(table: BookingTable) -> None:
    interrupted = book(table, "--crash-after-commit")

    assert interrupted.returncode == 75, interrupted.stderr
    assert interrupted.stdout == ""

    remaining, booking_ids = persisted_state(table)
    assert remaining == 9
    (original_booking_id,) = booking_ids
    print(f"程序中断  |  没收到回执  |  查表  {original_booking_id}")

    recovered = booking_result(book(table))

    assert recovered["tool_calls"] == 1
    assert recovered["booking_id"] == original_booking_id
    assert persisted_state(table) == (9, [original_booking_id])
    print(f"重新启动  |  收到原编号  |  回执  {recovered['booking_id']}")
    print("重启前后  |  报名 1 笔    |  空位 9")


def test_sold_out_booking_leaves_no_record_or_receipt(table: BookingTable) -> None:
    table.client.put_item(
        TableName=table.name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "0"}}
    )

    rejected = book(table)

    assert rejected.returncode != 0
    assert rejected.stdout == ""
    assert "TransactionCanceledException" in rejected.stderr
    assert persisted_state(table) == (0, [])


def test_invalid_stored_booking_id_leaves_capacity_unchanged(
    table: BookingTable,
) -> None:
    previous = booking_result(book(table))
    assert persisted_state(table) == (9, [previous["booking_id"]])
    table.client.update_item(
        TableName=table.name,
        Key={"pk": {"S": "booking#confirmed-1"}},
        UpdateExpression="SET booking_id = :bad_id",
        ExpressionAttributeValues={":bad_id": {"N": "123"}},
    )
    rejected = book(table)

    assert rejected.returncode != 0
    assert rejected.stdout == ""
    assert "The stored booking ID is not a string." in rejected.stderr
    items = table.client.scan(TableName=table.name, ConsistentRead=True)["Items"]
    assert len(items) == 2
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    assert {"pk": {"S": "booking#confirmed-1"}, "booking_id": {"N": "123"}} in items


def test_model_requests_tool_without_writing(table: BookingTable) -> None:
    # Ask Bedrock for the next action, with no executor attached.
    runtime = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "bedrock-runtime",
        endpoint_url=table.endpoint,
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    with closing(runtime):
        for prompt, reason in [
            ("我确认报名，帮我留一个位。", "tool_use"),
            ("我净系问吓，唔报名。", "end_turn"),
        ]:
            print(f"「{prompt}」")
            response = runtime.converse(
                modelId=MODEL_ID,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                toolConfig={
                    "tools": [
                        {
                            "toolSpec": {
                                "name": "reserve",
                                "description": "Reserve the seat the caller already confirmed.",
                                "inputSchema": {
                                    "json": {"type": "object", "properties": {}}
                                },
                            }
                        }
                    ]
                },
                inferenceConfig={"maxTokens": 72, "temperature": 0.0},
            )
            output = response["output"]
            assert "message" in output
            content = output["message"]["content"]
            assert response["stopReason"] == reason, content
            if reason == "tool_use":
                (call,) = [block["toolUse"] for block in content if "toolUse" in block]
                assert call["name"] == "reserve"
                print(f"确认报名  |  {MODEL_ID} → toolUse  {call['name']}")
            else:
                assert all("toolUse" not in block for block in content)
                assert any(block.get("text") for block in content)
                print(f"只系查询  |  {MODEL_ID} → 文字答复，冇叫工具")

    assert persisted_state(table) == (10, [])
    print("净系问模型  |  工具执行 0 次  |  名单 0 笔  |  剩 10 个位")


@pytest.mark.parametrize("fault_proxy", ["timeout-twice"], indirect=True)
def test_two_timeouts_stop_without_a_receipt(
    table: BookingTable, fault_proxy: FaultProxy
) -> None:
    rejected = book(table, endpoint=fault_proxy.endpoint)

    assert rejected.returncode != 0
    assert "The agent did not complete the booking." in rejected.stderr
    assert rejected.stdout == ""
    _, log = fault_proxy.container.get_logs()
    assert log.count(b"timeout-twice:") == 2
    assert persisted_state(table) == (10, [])


@pytest.mark.parametrize("endpoint", ["stub"], indirect=True, scope="session")
def test_text_only_reply_cannot_complete_booking(table: BookingTable) -> None:
    rejected = book(table)
    assert rejected.returncode != 0
    assert "The agent did not complete the booking." in rejected.stderr
    assert rejected.stdout == ""
    assert persisted_state(table) == (10, [])
    print("Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10")
