"""Replay a confirmation after a timeout or a lost receipt."""

import json
import re
from pathlib import Path
from textwrap import dedent
from typing import cast

import pytest
from docker import DockerClient
from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import HttpWaitStrategy


@pytest.mark.parametrize(
    "fault",
    [
        "timeout-before-commit",
        "timeout-after-commit",
    ],
)
def test_retry_reserves_one_seat(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
    fault: str,
    fault_lua: Path,
    fault_proxy_container: DockerContainer,
) -> None:
    """A timeout on either side of the write must cost the caller just one seat."""
    # Load this test's timeout rule before submitting the booking.
    fault_lua.write_text(
        dedent(
            f"""\
                local fault = "{fault}"
                local injected = false

                return function()
                    local target = ngx.req.get_headers()["X-Amz-Target"]
                    if injected or ngx.req.is_internal()
                        or target ~= "DynamoDB_20120810.TransactWriteItems" then
                        return
                    end
                    injected = true

                    if fault == "timeout-before-commit" then
                        ngx.log(ngx.NOTICE, fault, ": first write held at OpenResty")
                        ngx.sleep(4)
                        return ngx.exit(504)
                    end

                    ngx.req.read_body()
                    local body = ngx.req.get_body_data()
                    local response = ngx.location.capture(
                        "/",
                        {{
                            method = ngx.HTTP_POST,
                            body = body,
                        }}
                    )
                    if response.status ~= 200 then
                        return ngx.exit(response.status)
                    end

                    -- Only record a receipt once the transaction has succeeded.
                    local request = require("cjson").decode(body)
                    for _, action in ipairs(request.TransactItems) do
                        if action.Put then
                            ngx.log(ngx.NOTICE, fault, ": saved ", action.Put.Item.booking_id.S)
                        end
                    end
                    ngx.sleep(4)
                    ngx.print(response.body)
                    return ngx.exit(response.status)
                end
            """,
        )
    )
    fault_proxy_container.get_wrapped_container().restart()
    HttpWaitStrategy(8080, "/health").for_status_code(200).wait_until_ready(
        fault_proxy_container
    )

    # Submit once. The agent must handle the missing response itself.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    result = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))

    assert "FunctionError" not in response, result

    # Check where OpenResty delayed the request and whether the agent retried.
    _, log = fault_proxy_container.get_logs()
    assert log.count(f"{fault}:".encode()) == 1
    assert result["tool_calls"] == 2
    call_ids = result["tool_call_ids"]
    assert isinstance(call_ids, list) and len(call_ids) == 2
    assert call_ids[0] != call_ids[1]
    first_write = re.search(rb"timeout-after-commit: saved ([a-f0-9-]+)", log)
    if fault == "timeout-after-commit":
        assert first_write is not None
        print(f"第一次登记嘅编号  {first_write[1].decode()}  |  回复迟咗")
    else:
        assert b"first write held at OpenResty" in log
        print("第一次交表畀 OpenResty 拦住咗，名单仲係空嘅")

    # Count the actual bookings and seats directly in DynamoDB.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    (capacity,) = [row["remaining"] for row in items if "remaining" in row]
    assert "N" in capacity
    remaining = int(capacity["N"])
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]
    print(f"再交表收到嘅编号  {result['booking_id']}")
    print(
        f"确认 1 次  |  工具执行 {result['tool_calls']} 次  |  "
        f"名单 {len(booking_ids)} 笔  |  剩 {remaining} 个位"
    )

    # The receipt must match both the list and any earlier committed write.
    assert remaining == 9, "一次确认只能占一个名额"
    assert booking_ids == [result["booking_id"]], (
        f"名单 {len(booking_ids)} 笔，剩 {remaining} 位。"
        f"名单编号 {', '.join(map(str, booking_ids))}，回执编号 {result['booking_id']}"
    )
    if first_write is not None:
        assert result["booking_id"] == first_write[1].decode()


def test_two_timeouts_stop_without_a_receipt(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
    fault_lua: Path,
    fault_proxy_container: DockerContainer,
) -> None:
    """Repeated timeouts must not lead to an invented receipt or endless retries."""
    # Delay both writes before they reach DynamoDB.
    fault_lua.write_text(
        dedent(
            """\
                return function()
                    local target = ngx.req.get_headers()["X-Amz-Target"]
                    if target == "DynamoDB_20120810.TransactWriteItems" then
                        ngx.log(ngx.NOTICE, "timeout-twice: held at OpenResty")
                        ngx.sleep(4)
                        return ngx.exit(504)
                    end
                end
            """,
        )
    )
    fault_proxy_container.get_wrapped_container().restart()
    HttpWaitStrategy(8080, "/health").for_status_code(200).wait_until_ready(
        fault_proxy_container
    )

    # Submit one confirmed booking and wait for the agent to stop.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "ReadTimeoutError"

    # Inspect the attempts in OpenResty and the actual seat count in DynamoDB.
    _, log = fault_proxy_container.get_logs()
    assert log.count(b"timeout-twice:") == 2
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]


@pytest.mark.parametrize("function_count", [2], ids=["two-lambdas"])
def test_fresh_lambda_recovers_booking_after_commit(
    lambda_client: LambdaClient,
    booking_functions: list[str],
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
    docker_client: DockerClient,
) -> None:
    """A fresh Lambda must recover the recorded ID after a lost receipt."""
    # Discard the first receipt without reading its booking ID.
    first, second = booking_functions
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(FunctionName=first, Payload=json.dumps(event))
    assert response["StatusCode"] == 200
    assert "FunctionError" not in response, response["Payload"].read()
    response["Payload"].close()

    # Read the original ID from the list before submitting the request again.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    (original_id,) = [
        row["booking_id"].get("S") for row in items if "booking_id" in row
    ]
    assert original_id is not None
    labels = [
        "io.floci.service=lambda",
        f"io.floci.resource-id={first.rsplit(':', 1)[-1]}",
    ]
    (old,) = docker_client.containers.list(filters={"label": labels})
    print(f"容器 {old.short_id}  |  唔睇第一次回复  |  名单上嘅编号  {original_id}")

    # Resubmit to a different container that has no memory of the first call.
    response = lambda_client.invoke(FunctionName=second, Payload=json.dumps(event))
    recovered = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" not in response, recovered
    labels = [
        "io.floci.service=lambda",
        f"io.floci.resource-id={second.rsplit(':', 1)[-1]}",
    ]
    (new,) = docker_client.containers.list(filters={"label": labels})
    assert old.id != new.id
    print(
        f"容器 {new.short_id}  |  再交同一份表  |  收到嘅编号  {recovered['booking_id']}"
    )

    # Neither the receipt nor the number of seats may change.
    assert recovered["booking_id"] == original_id
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    assert booking_ids == [original_id]
    print("换咗容器，编号冇变  |  小林只报咗一次名  |  仲有 9 个位")


def test_transaction_error_without_item_reasons_is_preserved(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
    fault_lua: Path,
    fault_proxy_container: DockerContainer,
) -> None:
    """When AWS omits cancellation reasons, preserve the service error and message."""
    fault_lua.write_text(
        dedent("""\
            return function()
                local target = ngx.req.get_headers()["X-Amz-Target"]
                if target == "DynamoDB_20120810.TransactWriteItems" then
                    ngx.status = 400
                    ngx.header.content_type = "application/x-amz-json-1.0"
                    ngx.say([[{
                        "__type": "TransactionCanceledException",
                        "message": "Transaction cancelled without item details"
                    }]])
                    return ngx.exit(400)
                end
            end
        """)
    )
    fault_proxy_container.get_wrapped_container().restart()
    HttpWaitStrategy(8080, "/health").for_status_code(200).wait_until_ready(
        fault_proxy_container
    )

    response = lambda_client.invoke(
        FunctionName=booking_function,
        Payload=json.dumps(
            {"confirmation_id": "lin", "prompt": "我确认报名，帮我留一个位。"}
        ),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "TransactionCanceledException"
    assert "without item details" in str(error["errorMessage"])
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
