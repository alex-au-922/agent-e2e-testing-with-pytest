"""用 Floci 的默认文字回复验证助手没有执行工具时的行为。"""

import json
from collections.abc import Iterator
from typing import cast

import pytest
from mypy_boto3_dynamodb import DynamoDBClient
from mypy_boto3_lambda import LambdaClient
from pydantic import JsonValue
from testcontainers.core.container import DockerContainer
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import HttpWaitStrategy


@pytest.fixture(scope="session")
def bedrock_internal_url(docker_network: Network, session_id: str) -> Iterator[str]:
    """仅在本文件中把 Bedrock 地址指向另一个使用默认配置的 Floci。

    pytest 优先选择本文件的同名 fixture，session 只决定容器复用多久。
    创建 Lambda 和准备报名表仍使用原来的 fixture。
    """
    container = (
        DockerContainer(
            "floci/floci:2.3.0@sha256:e0b292df4dc9559b7b1bf4f51bdda4bb8e269276236438cd03cae661260ea8a9"
        )
        .with_name(f"floci-text-{session_id}")
        .with_network(docker_network)
    )
    container.ports["4566"] = ("127.0.0.1", None)  # pyright: ignore[reportArgumentType]
    container.waiting_for(HttpWaitStrategy(4566, "/_floci/health").for_status_code(200))
    with container:
        yield f"http://{container.get_wrapped_container().name}:4566"


def test_text_only_reply_cannot_complete_booking(
    lambda_client: LambdaClient,
    booking_function: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """用户已确认报名，但服务只回复文字，助手不能据此出票。

    本文件的 fixture 把 Bedrock 请求发给未连接 Qwen 的 Floci。
    默认回复里没有 toolUse，reserve 不会执行。Lambda 应返回
    BookingNotCompleted，名单为空，仍有 10 个名额。
    """
    # Submit a confirmed booking while Floci returns plain text.
    event = {
        "confirmation_id": "confirmed-1",
        "prompt": "我确认报名，请帮我留一个名额。",
    }
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    result = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert result["errorType"] == "BookingNotCompleted"

    # No booking or seat deduction should appear in the list.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
