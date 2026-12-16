from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import uuid4

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient


@dataclass(frozen=True)
class BookingStore:
    client: "DynamoDBClient"
    table_name: str

    def reserve(self, confirmation_id: str) -> str:
        key = {"pk": {"S": f"booking#{confirmation_id}"}}
        booking_id = str(uuid4())
        try:
            self.client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": self.table_name,
                            "Item": {**key, "booking_id": {"S": booking_id}},
                            "ConditionExpression": "attribute_not_exists(pk)",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": {"pk": {"S": "capacity"}},
                            "UpdateExpression": "SET remaining = remaining - :one",
                            "ConditionExpression": "remaining >= :one",
                            "ExpressionAttributeValues": {":one": {"N": "1"}},
                        },
                    },
                ]
            )
        except self.client.exceptions.TransactionCanceledException as exc:
            saved = self.client.get_item(
                TableName=self.table_name, Key=key, ConsistentRead=True
            )
            if "Item" not in saved:
                raise
            original_id = saved["Item"]["booking_id"].get("S")
            if original_id is None:
                raise ValueError("The stored booking ID is not a string.") from exc
            return original_id

        return booking_id
