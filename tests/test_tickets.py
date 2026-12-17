"""Use the same public Lambda for booking, admission and cancellation."""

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
    """Reject the wrong number, admit the original once, then refuse a refund."""
    event = {"confirmation_id": "lin", "prompt": "我确认报名，帮我留一个位。"}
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
    print("门口对唔到编号  |  唔放行")

    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "check_in", **ticket}),
    )
    admitted = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, admitted
    assert admitted == {"booking_id": ticket["booking_id"], "status": "CHECKED_IN"}
    print(f"小林出示返原本张飞  |  编号 {ticket['booking_id']}  |  入到场")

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
    print("同一张飞再扫  |  唔放行  |  入咗场就唔退得  |  仲有 9 个位")


def test_cancel_returns_one_seat_once(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """Replay a cancellation, then try both the old ticket and the original form."""
    event = {"confirmation_id": "lin", "prompt": "我确认报名，帮我留一个位。"}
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
    print("原本有 10 个位  |  小林报咗名  |  剩返 9 个位")

    # Knowing the confirmation alone does not entitle someone to cancel a seat.
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps({"action": "cancel", **ticket, "booking_id": "wrong"}),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "InvalidTicket"

    # The same cancellation may be delivered twice. Check both writes separately.
    for attempt in (1, 2):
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
        print(f"第 {attempt} 次收到取消请求  |  查返名单  |  有 10 个位")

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
    print("旧飞入唔到场  |  旧表迟咗送到都冇再扣位")


@pytest.mark.parametrize("function_count", [2], ids=["two-lambdas"])
def test_check_in_and_cancellation_cannot_both_succeed(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """Even across two Lambdas, a seat cannot be occupied and returned."""
    response = lambda_client.invoke(
        FunctionName=booking_functions[0],
        Payload=json.dumps(
            {"confirmation_id": "lin", "prompt": "我确认报名，帮我留一个位。"}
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
    print(f"同时验飞同退飞  |  只有 {winner} 成功  |  剩返 {seats} 个位")
