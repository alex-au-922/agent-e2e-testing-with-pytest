import json
import os
import re
import subprocess
import sys
from collections.abc import AsyncIterator, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, cast
from uuid import uuid4

import boto3
import pytest
from strands.types.content import Messages
from strands.types.streaming import StreamEvent
from testcontainers.core.container import DockerContainer
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import HttpWaitStrategy

from agent_testing_demo.booking import BookingStore
from agent_testing_demo.booking import book as run_booking
from agent_testing_demo.scripted_model import ScriptedModel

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
    agent_reply: str
    booking_id: str
    tool_call_ids: list[str]
    tool_calls: int


@pytest.fixture(scope="session")
def docker_network() -> Iterator[Network]:
    with Network() as network:
        yield network


@pytest.fixture(scope="session")
def endpoint(docker_network: Network) -> Iterator[str]:
    port = 4566
    with (
        DockerContainer("floci/floci:2.3.0")
        .with_network(docker_network)
        .with_network_aliases("floci")
        .with_exposed_ports(port)
        .waiting_for(HttpWaitStrategy(port, "/_floci/health")) as container
    ):
        yield f"http://{container.get_container_host_ip()}:{container.get_exposed_port(port)}"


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
        DockerContainer(
            "openresty/openresty:1.29.2.5-1-alpine"
            "@sha256:57ff12584886d4bdcd415b52580ef194d06f361ebaeb07f9155b1af8ac957cf6"
        )
        .with_network(docker_network)
        .with_exposed_ports(port)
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
            "Please finish my confirmed booking.",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
        env={**os.environ, "OTEL_SDK_DISABLED": "true"},
    )


def booking_result(process: subprocess.CompletedProcess[str]) -> BookingResult:
    assert process.returncode == 0, process.stderr
    result = cast(BookingResult, json.loads(process.stdout))
    assert result["agent_reply"] == result["booking_id"]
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
    print(f"报名 {len(booking_ids)} 笔  |  空位 10 → {remaining}  |  编号一致")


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
        f"报名 {len(booking_ids)} 笔  |  空位 10 → {remaining}"
    )
    assert remaining == 9, "一次确认只能占一个名额"
    assert booking_ids == [result["booking_id"]]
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


class TextOnlyModel(ScriptedModel):
    async def stream(
        self, messages: Messages, *args: object, **kwargs: object
    ) -> AsyncIterator[StreamEvent]:
        yield {"messageStart": {"role": "assistant"}}
        yield {
            "contentBlockDelta": {"delta": {"text": "I have confirmed your booking."}}
        }
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "end_turn"}}


def test_text_only_reply_cannot_complete_booking(table: BookingTable) -> None:
    with pytest.raises(RuntimeError, match=r"The agent did not complete the booking\."):
        run_booking(
            BookingStore(table.client, table.name),
            TextOnlyModel(),
            "confirmed-1",
            "Please finish my confirmed booking.",
        )

    assert persisted_state(table) == (10, [])
    print("模型只说已确认  |  应用拒绝发回执  |  报名 0 笔  |  空位 10")
