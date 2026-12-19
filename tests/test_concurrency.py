"""对比两人抢同一个名额和同一份申请提交两次的结果。"""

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
    """小林和小陈同时抢最后一个名额，只能有一人拿到票。

    两个 Lambda 分别处理两份申请。核对名单里只有成功者的票号，
    另一人收到 SoldOut，剩余名额为 0。
    """
    # Send the two confirmations to different Lambda functions at the same time.
    lin = {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
    chen = {"confirmation_id": "chen", "prompt": "我确认报名，请帮我留一个名额。"}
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


@pytest.mark.parametrize(("seats", "function_count"), [(1, 2)], ids=["two-lambdas"])
def test_two_lambdas_submit_the_same_confirmation(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """只剩一个名额时，两个 Lambda 同时提交同一份申请。

    两次请求都应成功，返回同一个票号。名单上只有一条报名，名额刚好用完。
    """
    # Send the identical request to two independent functions.
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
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
