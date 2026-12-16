"""A control case using Floci's default Bedrock reply instead of inference."""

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
    """Override only the model endpoint, leaving the shared Lambda and table alone."""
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
    """An answer without a tool call cannot reserve a seat."""
    # Submit a confirmed booking while Floci returns plain text.
    event = {"confirmation_id": "confirmed-1", "prompt": "我确认报名，帮我留一个位。"}
    response = lambda_client.invoke(
        FunctionName=booking_function, Payload=json.dumps(event)
    )
    result = cast(dict[str, JsonValue], json.loads(response["Payload"].read()))
    assert "FunctionError" in response
    assert "The agent did not complete the booking" in str(result["errorMessage"])

    # No booking or seat deduction should appear in the list.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
    print("Floci 默认回复  |  冇执行工具  |  冇报名编号  |  冇人报名  |  仲有 10 个位")
