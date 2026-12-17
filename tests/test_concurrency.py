"""Compare two people competing for one seat with one confirmation submitted twice."""

import json
from concurrent.futures import ThreadPoolExecutor
from typing import cast

import pytest
from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue


@pytest.mark.parametrize(("seats", "function_count"), [(1, 2)], ids=["last-seat"])
def test_two_people_compete_for_last_seat(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """When two people race for the last seat, only one receives a ticket."""
    # Send the two confirmations to different Lambda functions at the same time.
    lin = {"confirmation_id": "lin", "prompt": "我确认报名，帮我留一个位。"}
    chen = {"confirmation_id": "chen", "prompt": "我确认报名，帮我留一个位。"}
    events = [lin, chen]
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [
            pool.submit(
                lambda_client.invoke, FunctionName=function, Payload=json.dumps(event)
            )
            for function, event in zip(booking_functions, events, strict=True)
        ]
        responses = [attempt.result() for attempt in attempts]

    # Exactly one request must get a receipt and the other must fail.
    ((winner, accepted),) = [
        (event["confirmation_id"], response)
        for event, response in zip(events, responses, strict=True)
        if "FunctionError" not in response
    ]
    (rejected,) = [response for response in responses if "FunctionError" in response]
    receipt = cast(dict[str, JsonValue], json.loads(accepted["Payload"].read()))
    error = cast(dict[str, JsonValue], json.loads(rejected["Payload"].read()))
    assert error["errorType"] == "SoldOut"

    # The only booking on the list must belong to the successful caller.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert len(items) == 2
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "0"}} in items
    assert {
        "pk": {"S": f"booking#{winner}"},
        "booking_id": {"S": receipt["booking_id"]},
        "status": {"S": "RESERVED"},
    } in items
    print("两个人争最后一个位  |  1 个报到名，另一个冇位  |  满额")


@pytest.mark.parametrize(("seats", "function_count"), [(1, 2)], ids=["two-lambdas"])
def test_two_lambdas_submit_the_same_confirmation(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """Two simultaneous copies of a confirmation must return the same booking."""
    # Send the identical request to two independent functions.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [
            pool.submit(
                lambda_client.invoke, FunctionName=function, Payload=json.dumps(event)
            )
            for function in booking_functions
        ]
        responses = [attempt.result() for attempt in attempts]
    assert all("FunctionError" not in response for response in responses)
    first, second = [
        cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
        for response in responses
    ]

    # Both receipts must point to the only booking in DynamoDB.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]
    assert first["booking_id"] == second["booking_id"]
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "0"}} in items
    assert booking_ids == [first["booking_id"]]
    print("同一份表交两次  |  两边都收到同一个编号  |  最后一个位只扣咗一次")
