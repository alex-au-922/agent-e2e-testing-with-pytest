"""模拟超时、回执丢失和事务错误，核对最终报名结果。"""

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
    """小林只确认一次报名，助手超时后重试也只能扣一个名额。

    写入前超时，第一次请求被 OpenResty 拦下，由重试完成登记。
    写入后超时，第一次已经登记成功，重试必须返回第一次保存的票号。
    两次工具调用的编号不同，但名单上只能有一条报名，还剩 9 个名额。
    """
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
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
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
    else:
        assert b"first write held at OpenResty" in log

    # Count the actual bookings and seats directly in DynamoDB.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    (capacity,) = [row["remaining"] for row in items if "remaining" in row]
    assert "N" in capacity
    remaining = int(capacity["N"])
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]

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
    """首次提交和唯一一次重试都超时，助手应停止并返回 ReadTimeoutError。

    OpenResty 在写入前拦下两次请求。核对日志中只有两次尝试，
    名单为空，10 个名额都还在。
    """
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
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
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
    """第一次登记成功但回执丢失，换一个 Lambda 重交也能取回原票号。

    丢弃首次响应，从名单中读出原票号，再用另一个容器提交同一确认号。
    核对新回执上的票号与原票号一致，名单里仍只有一条报名，还剩 9 个名额。
    """
    # Discard the first receipt without reading its booking ID.
    first, second = booking_functions
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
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

    # Neither the receipt nor the number of seats may change.
    assert recovered["booking_id"] == original_id
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    booking_ids = [row["booking_id"].get("S") for row in items if "booking_id" in row]
    assert {"pk": {"S": "capacity"}, "remaining": {"N": "9"}} in items
    assert booking_ids == [original_id]


def test_transaction_error_without_item_reasons_is_preserved(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
    fault_lua: Path,
    fault_proxy_container: DockerContainer,
) -> None:
    """事务失败时如果没有提供具体原因，调用方应收到原始错误。

    让 OpenResty 返回缺少逐项失败原因的 TransactionCanceledException。
    核对错误类型和消息，确认没有新增报名或扣减名额。
    """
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
            {"confirmation_id": "lin", "prompt": "我确认报名，请帮我留一个名额。"}
        ),
    )
    error = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert error["errorType"] == "TransactionCanceledException"
    assert "without item details" in str(error["errorMessage"])
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
