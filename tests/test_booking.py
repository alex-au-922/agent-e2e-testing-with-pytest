"""Exercise the published Lambda event and check the local table independently."""

import json
import re
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from typing import TYPE_CHECKING, TypedDict, cast

import boto3
import pytest

from tests.lambda_image import runtime
from tests.local_stack import (
    MODEL_ID,
    BookingLambda,
    BookingTable,
    Deployment,
    FaultProxy,
)

if TYPE_CHECKING:
    from mypy_boto3_lambda.type_defs import InvocationResponseTypeDef


class BookingResult(TypedDict):
    booking_id: str
    tool_call_ids: list[str]
    tool_calls: int


class BookingRejected(Exception):
    """A function error is distinct from an HTTP error calling Invoke."""


def invoke(
    function: BookingLambda, confirmation_id: str = "confirmed-1", **extra: str
) -> InvocationResponseTypeDef:
    event = {
        "confirmation_id": confirmation_id,
        "prompt": "我确认报名，帮我留一个位。",
        **extra,
    }
    return function.client.invoke(
        FunctionName=function.name,
        InvocationType="RequestResponse",
        Payload=json.dumps(event, ensure_ascii=False).encode(),
    )


def book(
    function: BookingLambda, confirmation_id: str = "confirmed-1", **extra: str
) -> BookingResult:
    response = invoke(function, confirmation_id, **extra)
    assert response["StatusCode"] == 200
    with closing(response["Payload"]) as body:
        payload = json.loads(body.read())
    if response.get("FunctionError"):
        raise BookingRejected(payload)
    result = cast(BookingResult, payload)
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


def test_one_confirmation_takes_one_seat(
    table: BookingTable, function: BookingLambda
) -> None:
    result = book(function)

    remaining, booking_ids = persisted_state(table)
    assert remaining == 9
    assert booking_ids == [result["booking_id"]]

    print(f"报名回执  {result['booking_id']}")
    print(f"独立查表  {booking_ids[0]}")
    print(
        f"工具执行 {result['tool_calls']} 次  |  名单 {len(booking_ids)} 笔  |  "
        f"剩 {remaining} 个位  |  编号一致"
    )


def test_separate_confirmations_make_separate_bookings(
    table: BookingTable, function: BookingLambda
) -> None:
    first = book(function)
    second = book(function, confirmation_id="confirmed-2")

    assert first["tool_calls"] == second["tool_calls"] == 1
    assert first["booking_id"] != second["booking_id"]
    remaining, booking_ids = persisted_state(table)
    assert remaining == 8
    assert set(booking_ids) == {first["booking_id"], second["booking_id"]}


@pytest.mark.parametrize(
    "fault_proxy", ["timeout-before-commit", "timeout-after-commit"], indirect=True
)
def test_retry_reserves_one_seat(
    table: BookingTable, fault_proxy: FaultProxy, deployment: Deployment
) -> None:
    with deployment.deploy(fault_proxy) as function:
        result = book(function)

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


def test_blank_confirmation_is_rejected_before_writing(
    table: BookingTable, function: BookingLambda
) -> None:
    with pytest.raises(BookingRejected, match="confirmation_id"):
        book(function, confirmation_id="  ")
    assert persisted_state(table) == (10, [])


def test_event_cannot_redirect_the_database(
    table: BookingTable, function: BookingLambda
) -> None:
    with pytest.raises(BookingRejected, match="extra_forbidden"):
        book(function, endpoint="http://floci:4566", table="other-event")
    assert persisted_state(table) == (10, [])


def test_two_people_compete_for_last_seat(
    table: BookingTable, deployment: Deployment
) -> None:
    table.client.put_item(
        TableName=table.name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "1"}}
    )
    with (
        deployment.deploy() as first,
        deployment.deploy() as second,
        ThreadPoolExecutor(max_workers=2) as pool,
    ):
        attempts = [pool.submit(book, first, "lin"), pool.submit(book, second, "chen")]
        errors = [a.exception() for a in attempts]
        (failure,) = [error for error in errors if error is not None]
        assert isinstance(failure, BookingRejected)
        assert "TransactionCanceledException" in str(failure)
        (success,) = [a.result() for a in attempts if a.exception() is None]

    assert persisted_state(table) == (0, [success["booking_id"]])
    print("最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0")


def test_two_lambdas_submit_the_same_confirmation(
    table: BookingTable, deployment: Deployment
) -> None:
    with (
        deployment.deploy() as left,
        deployment.deploy() as right,
        ThreadPoolExecutor(max_workers=2) as pool,
    ):
        attempts = [pool.submit(book, fn) for fn in (left, right)]
        first, second = [a.result() for a in attempts]

    assert first["booking_id"] == second["booking_id"]
    assert persisted_state(table) == (9, [first["booking_id"]])
    print("同一次确认  |  2 个 Lambda  |  同一个编号  |  报名 1 笔  |  空位 9")


def test_fresh_lambda_recovers_booking_after_commit(
    table: BookingTable, deployment: Deployment
) -> None:
    with deployment.deploy() as first:
        response = invoke(first)
        response[
            "Payload"
        ].close()  # Deliberately discard the receipt, without decoding it.
        assert response["StatusCode"] == 200 and not response.get("FunctionError")
        old = runtime(deployment.docker, first.name).short_id

    remaining, booking_ids = persisted_state(table)
    assert remaining == 9
    (original_id,) = booking_ids
    print(f"容器 {old}  |  丢弃回执  |  查表  {original_id}")

    with deployment.deploy() as second:
        recovered = book(second)
        new = runtime(deployment.docker, second.name).short_id
        assert old != new

    assert recovered["tool_calls"] == 1
    assert recovered["booking_id"] == original_id
    assert persisted_state(table) == (9, [original_id])
    print(f"容器 {new}  |  再交一次  |  回执  {recovered['booking_id']}")
    print("换容器前后  |  报名 1 笔  |  空位 9  |  编号一致")


def test_sold_out_booking_leaves_no_record_or_receipt(
    table: BookingTable, function: BookingLambda
) -> None:
    table.client.put_item(
        TableName=table.name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "0"}}
    )
    with pytest.raises(BookingRejected, match="TransactionCanceledException"):
        book(function)
    assert persisted_state(table) == (0, [])


def test_invalid_stored_booking_id_leaves_capacity_unchanged(
    table: BookingTable,
    function: BookingLambda,
) -> None:
    previous = book(function)
    assert persisted_state(table) == (9, [previous["booking_id"]])
    table.client.update_item(
        TableName=table.name,
        Key={"pk": {"S": "booking#confirmed-1"}},
        UpdateExpression="SET booking_id = :bad_id",
        ExpressionAttributeValues={":bad_id": {"N": "123"}},
    )
    with pytest.raises(BookingRejected, match="The stored booking ID is not a string"):
        book(function)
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
    table: BookingTable, fault_proxy: FaultProxy, deployment: Deployment
) -> None:
    with (
        deployment.deploy(fault_proxy) as function,
        pytest.raises(BookingRejected, match="The agent did not complete the booking"),
    ):
        book(function)

    _, log = fault_proxy.container.get_logs()
    assert log.count(b"timeout-twice:") == 2
    assert persisted_state(table) == (10, [])


@pytest.mark.parametrize("endpoint", ["stub"], indirect=True, scope="session")
def test_text_only_reply_cannot_complete_booking(
    table: BookingTable, function: BookingLambda
) -> None:
    with pytest.raises(BookingRejected, match="The agent did not complete the booking"):
        book(function)
    assert persisted_state(table) == (10, [])
    print("Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10")
