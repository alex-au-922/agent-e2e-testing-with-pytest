"""通过同一个 Lambda 接口报名、验票和退票。"""

import json
from concurrent.futures import ThreadPoolExecutor
from typing import cast

import pytest
from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue


def test_ticket_admits_one_person_once(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """先扫错票号，再扫正确的票号，最后重复验票并尝试退票。

    错票不能入场，原票仍可用一次。入场后再验票或退票都应失败，
    名单上的状态保持 CHECKED_IN，剩余名额仍为 9。
    """
    event = {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(event),
    )
    receipt = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, receipt
    ticket = {"confirmation_id": "lin", "booking_id": receipt["booking_id"]}

    # The wrong number must not invalidate the real ticket.
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "check_in", **ticket, "booking_id": "wrong"}),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "InvalidTicket"

    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "check_in", **ticket}),
    )
    admitted = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, admitted
    assert admitted == {"booking_id": ticket["booking_id"], "status": "CHECKED_IN"}

    # An admitted ticket cannot let another person in or release its seat.
    for action in ("check_in", "cancel"):
        response = lambda_client.invoke(
            FunctionName=booking_function,
            Payload=json.dumps({"action": action, **ticket}),
        )
        error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
        assert "FunctionError" in response
        assert error["errorType"] == "InvalidTicket"

    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert len(items) == 2
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    assert {
        "pk": {"S": "booking#lin"},
        "booking_id": {"S": ticket["booking_id"]},
        "status": {"S": "CHECKED_IN"},
    } in items


def test_cancel_returns_one_seat_once(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """同一张票退两次，只能退回一个名额。

    先确认错误票号不能退票，再用正确票号连续退两次。两次都应返回
    CANCELLED，名额从 9 恢复到 10。旧票不能入场，重交原申请也不能恢复报名。
    """
    event = {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(event),
    )
    receipt = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, receipt
    ticket = {"confirmation_id": "lin", "booking_id": receipt["booking_id"]}
    capacity = {"pk": {"S": "capacity"}}
    saved = dynamodb_client.get_item(
        TableName=bookings_table, Key=capacity, ConsistentRead=True
    )
    assert "Item" in saved
    assert saved["Item"]["remaining"] == {"N": "9"}

    # Knowing the confirmation alone does not entitle someone to cancel a seat.
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "cancel", **ticket, "booking_id": "wrong"}),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "InvalidTicket"

    # The same cancellation may be delivered twice. Check both writes separately.
    for _ in range(2):
        response = lambda_client.invoke(
            FunctionName=booking_function,
            Payload=json.dumps({"action": "cancel", **ticket}),
        )
        result = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
        assert "FunctionError" not in response, result
        assert result == {"booking_id": ticket["booking_id"], "status": "CANCELLED"}
        items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)[
            "Items"
        ]
        assert len(items) == 2
        assert {**capacity, "remaining": {"N": "10"}} in items
        assert {
            "pk": {"S": "booking#lin"},
            "booking_id": {"S": ticket["booking_id"]},
            "status": {"S": "CANCELLED"},
        } in items

    # Neither a stale ticket nor a delayed submission can revive the booking.
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "check_in", **ticket}),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "InvalidTicket"
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(event),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "BookingCancelled"
    saved = dynamodb_client.get_item(
        TableName=bookings_table, Key=capacity, ConsistentRead=True
    )
    assert "Item" in saved
    assert saved["Item"]["remaining"] == {"N": "10"}


@pytest.mark.parametrize("function_count", [2], ids=["two-lambdas"])
def test_check_in_and_cancellation_cannot_both_succeed(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """两个 Lambda 同时对同一张票验票和退票，只能有一个操作成功。

    验票成功应剩 9 个名额，退票成功应恢复到 10 个。核对名单上的门票状态
    与成功的操作一致，另一个操作返回 InvalidTicket。
    """
    response = lambda_client.invoke(
        FunctionName=booking_functions[0],
        Payload=json.dumps(
            {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
        ),
    )
    receipt = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, receipt
    ticket = {"confirmation_id": "lin", "booking_id": receipt["booking_id"]}

    # The attendee cancels just as the door scans the same ticket.
    actions = ["check_in", "cancel"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [
            pool.submit(
                lambda_client.invoke,
                FunctionName=function,
                Payload=json.dumps({"action": action, **ticket}),
            )
            for action, function in zip(actions, booking_functions, strict=True)
        ]
        responses = [attempt.result() for attempt in attempts]

    ((winner, accepted),) = [
        (action, response)
        for action, response in zip(actions, responses, strict=True)
        if "FunctionError" not in response
    ]
    (rejected,) = [response for response in responses if "FunctionError" in response]
    result = cast(dict[str, JsonValue], json.loads(accepted["Payload"].read()))
    error = cast(dict[str, JsonValue], json.loads(rejected["Payload"].read()))
    assert error["errorType"] == "InvalidTicket"

    # Verify both the ticket and capacity against the winning action.
    status, seats = {"check_in": ("CHECKED_IN", "9"), "cancel": ("CANCELLED", "10")}[
        winner
    ]
    assert result == {"booking_id": ticket["booking_id"], "status": status}
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert len(items) == 2
    assert {"pk": {"S": "capacity"}, "remaining": {"N": seats}} in items
    assert {
        "pk": {"S": "booking#lin"},
        "booking_id": {"S": ticket["booking_id"]},
        "status": {"S": status},
    } in items
