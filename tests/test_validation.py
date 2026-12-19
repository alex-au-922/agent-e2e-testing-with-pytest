"""Reject invalid requests and damaged records without changing the list."""

import json
from typing import cast

from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue


def test_blank_confirmation_is_rejected_before_writing(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A blank confirmation must not reserve a seat."""
    # Submit a request without a usable confirmation ID.
    event = {"confirmation_id": "  ", "prompt": "我确认报名，请帮我留一个名额。"}
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert "confirmation_id" in str(error["errorMessage"])

    # Check that all original seats are still available.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]


def test_event_cannot_redirect_the_database(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A caller cannot choose a table, model or service endpoint."""
    # Include deployment settings in an otherwise valid request.
    overrides = {
        "endpoint": "http://floci:4566",
        "table": "other-event",
        "BOOKING_TABLE_NAME": "other-event",
        "BOOKING_MODEL_ID": "other-model",
        "AWS_ENDPOINT_URL": "http://floci:4566",
        "AWS_ENDPOINT_URL_DYNAMODB": "http://floci:4566",
        "AWS_ENDPOINT_URL_BEDROCK_RUNTIME": "http://floci:4566",
    }
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
        **overrides,
    }
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))

    # Every override must be rejected before any booking is stored.
    assert "FunctionError" in response
    message = str(error["errorMessage"])
    assert "extra_forbidden" in message
    for field in overrides:
        assert field in message
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]


def test_invalid_stored_booking_id_leaves_capacity_unchanged(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A damaged record must not be replaced by a second reservation."""
    # Create a booking, then damage only its stored receipt number.
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    receipt = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, receipt
    stored = dynamodb_client.get_item(
        TableName=bookings_table,
        Key={"pk": {"S": "booking#confirmed-1"}},
        ConsistentRead=True,
    )
    assert "Item" in stored
    assert stored["Item"]["booking_id"] == {"S": receipt["booking_id"]}
    dynamodb_client.update_item(
        TableName=bookings_table,
        Key={"pk": {"S": "booking#confirmed-1"}},
        UpdateExpression="SET booking_id = :bad_id",
        ExpressionAttributeValues={":bad_id": {"N": "123"}},
    )

    # Replaying this confirmation must fail instead of inventing a receipt.
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "ValidationError"
    assert "booking_id" in str(error["errorMessage"])

    # Neither the corrupted record nor the number of seats can change.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert len(items) == 2
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    assert {
        "pk": {"S": "booking#confirmed-1"},
        "booking_id": {"N": "123"},
        "status": {"S": "RESERVED"},
    } in items


def test_missing_capacity_does_not_mean_sold_out(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A missing capacity row is an operational error, not a full event."""
    dynamodb_client.delete_item(
        TableName=bookings_table,
        Key={"pk": {"S": "capacity"}},
    )
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(
            {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
        ),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))

    assert "FunctionError" in response
    assert error["errorType"] == "TransactionCanceledException"
    assert (
        dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
        == []
    )


def test_failed_seat_return_keeps_the_ticket_valid(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A failed seat return must never leave a half-cancelled ticket."""
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(
            {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
        ),
    )
    receipt = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, receipt

    # Simulate the counter going missing before cancellation.
    dynamodb_client.delete_item(
        TableName=bookings_table,
        Key={"pk": {"S": "capacity"}},
    )
    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(
            {
                "action": "cancel",
                "confirmation_id": "lin",
                "booking_id": receipt["booking_id"],
            }
        ),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "TransactionCanceledException"

    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [
        {
            "pk": {"S": "booking#lin"},
            "booking_id": {"S": receipt["booking_id"]},
            "status": {"S": "RESERVED"},
        }
    ]
