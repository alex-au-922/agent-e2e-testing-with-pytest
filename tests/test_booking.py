"""Compare the receipt with the organiser’s list read directly from DynamoDB."""

import json
from typing import cast

import pytest
from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue


def test_one_confirmation_takes_one_seat(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """One confirmed booking takes one seat and returns the recorded ID."""
    # Submit the confirmed request and read the receipt.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(event),
    )
    result = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))

    assert "FunctionError" not in response, result

    # Read the organiser's list without going through the agent.
    page = dynamodb_client.scan(
        TableName=bookings_table,
        ConsistentRead=True,
    )
    items = page["Items"]
    (capacity,) = [row["remaining"] for row in items if "remaining" in row]
    assert "N" in capacity
    remaining = int(capacity["N"])
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]

    # Match the receipt to the only booking and check the seat count.
    assert remaining == 9
    assert len(items) == 2
    assert booking_ids == [result["booking_id"]]

    print(f"小林收到嘅编号  {result['booking_id']}")
    print(f"名单记低嘅编号  {booking_ids[0]}")
    print(
        f"工具执行 {result['tool_calls']} 次  |  名单 {len(booking_ids)} 笔  |  "
        f"剩 {remaining} 个位  |  编号一致"
    )


def test_separate_confirmations_make_separate_bookings(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """Separate confirmations must reserve separate seats."""
    # Submit two distinct confirmations to the same booking service.
    first_event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，帮我留一个位。",
    }
    second_event = {
        "confirmation_id": "confirmed-2",
        "prompt": "我确认报名，帮我留一个位。",
    }
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(first_event)
    )
    first = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, first
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(second_event)
    )
    second = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, second

    # Both receipts must match distinct bookings on the organiser's list.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert len(items) == 3
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "8"}} in items
    assert first["booking_id"] != second["booking_id"]
    assert {
        "pk": {"S": "booking#confirmed-1"},
        "booking_id": {"S": first["booking_id"]},
        "status": {"S": "RESERVED"},
    } in items
    assert {
        "pk": {"S": "booking#confirmed-2"},
        "booking_id": {"S": second["booking_id"]},
        "status": {"S": "RESERVED"},
    } in items


@pytest.mark.parametrize("seats", [0])
def test_sold_out_booking_leaves_no_record_or_receipt(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """No one can claim a seat once the event is full."""
    # Submit a valid confirmation to a sold-out event.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "SoldOut"

    # The failed transaction must leave no booking or negative balance.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "0"}}]
