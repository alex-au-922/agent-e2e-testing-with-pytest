"""Each test owns a fresh list of bookings and its starting capacity."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from mypy_boto3_dynamodb import DynamoDBClient


@pytest.fixture
def seats() -> int:
    """Start with ten seats unless the test specifies a different capacity."""
    return 10


@pytest.fixture
def bookings_table(dynamodb_client: DynamoDBClient, seats: int) -> Iterator[str]:
    """Seed the capacity before the first booking and remove the table afterward."""
    name = f"bookings-{uuid4().hex}"
    dynamodb_client.create_table(
        TableName=name,
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    try:
        dynamodb_client.put_item(
            TableName=name,
            Item={"pk": {"S": "capacity"}, "remaining": {"N": str(seats)}},
        )
        yield name
    finally:
        dynamodb_client.delete_table(TableName=name)
