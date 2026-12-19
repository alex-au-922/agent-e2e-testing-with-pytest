"""从报名回执和主办方名单两边核对票号与剩余名额。"""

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
    """小林确认报名一次，回执上的票号应该能在名单里查到。

    直接查询 DynamoDB，核对名单上只有这一条报名，剩余名额从 10 减到 9。
    """
    # Submit the confirmed request and read the receipt.
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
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


def test_separate_confirmations_make_separate_bookings(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """两份申请的报名内容相同，确认号不同，应分别出票。

    核对两个票号各自对应的确认号。名单上应有两条报名，还剩 8 个名额。
    """
    # Submit two distinct confirmations to the same booking service.
    first_event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
    second_event = {
        "confirmation_id": "confirmed-2",
        "prompt": "我确认报名，请帮我留一个名额。",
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
    """名额已满时提交新申请，应该收到 SoldOut。

    确认名单上没有新增报名，剩余名额仍为 0。
    """
    # Submit a valid confirmation to a sold-out event.
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "SoldOut"

    # The failed transaction must leave no booking or negative balance.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "0"}}]
