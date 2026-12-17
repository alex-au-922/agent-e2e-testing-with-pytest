from collections.abc import Mapping
from typing import TYPE_CHECKING, cast
from uuid import uuid4

from boto3.dynamodb.types import TypeDeserializer, TypeSerializer
from boto3.session import Session
from botocore.config import Config
from botocore.exceptions import ClientError
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.errors import BookingCancelled, InvalidTicket, SoldOut
from src.models import BookingRecord, Ticket

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient
    from mypy_boto3_dynamodb.type_defs import AttributeValueTypeDef


def _values(values: Mapping[str, str | int]) -> dict[str, "AttributeValueTypeDef"]:
    """Encode Python values for the low-level DynamoDB API."""
    serializer = TypeSerializer()
    return {name: serializer.serialize(value) for name, value in values.items()}


def _record(item: Mapping[str, object]) -> BookingRecord:
    """Validate the stored receipt before returning it to a caller."""
    deserializer = TypeDeserializer()
    return BookingRecord.model_validate(
        {
            name: deserializer.deserialize(cast("AttributeValueTypeDef", value))
            for name, value in item.items()
        }
    )


class CancellationReason(BaseModel):
    """An AWS transaction item may carry its value before the failed write."""

    code: str = Field(alias="Code")
    item: dict[str, object] = Field(default_factory=dict, alias="Item")


class TransactionFailure(BaseModel):
    """AWS returns reasons in the same order as our two writes."""

    reasons: tuple[CancellationReason, CancellationReason] = Field(
        alias="CancellationReasons"
    )

    @classmethod
    def from_error(cls, error: ClientError) -> "TransactionFailure":
        """Keep the AWS error when the service omits item-level reasons."""
        try:
            return cls.model_validate(error.response)
        except ValidationError:
            raise error from None


class BookingStore(BaseModel):
    """One confirmation owns one seat until check-in or cancellation."""

    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, arbitrary_types_allowed=True
    )

    session: Session
    table_name: str = Field(min_length=1)

    @property
    def client(self) -> "DynamoDBClient":
        """Use the injected AWS session for credentials, region and endpoint."""
        return self.session.client(  # pyright: ignore[reportUnknownMemberType]
            "dynamodb",
            config=Config(read_timeout=2),
        )

    def reserve(self, confirmation_id: str) -> str:
        """Claim one seat, or recover the existing receipt even at a full event."""
        client = self.client
        booking_id = str(uuid4())
        try:
            client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": self.table_name,
                            "Item": _values(
                                {
                                    "pk": f"booking#{confirmation_id}",
                                    "booking_id": booking_id,
                                    "status": "RESERVED",
                                }
                            ),
                            "ConditionExpression": "attribute_not_exists(pk)",
                            "ReturnValuesOnConditionCheckFailure": "ALL_OLD",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": _values({"pk": "capacity"}),
                            "UpdateExpression": "SET remaining = remaining - :one",
                            "ConditionExpression": "remaining >= :one",
                            "ExpressionAttributeValues": _values({":one": 1}),
                            "ReturnValuesOnConditionCheckFailure": "ALL_OLD",
                        },
                    },
                ]
            )
        except client.exceptions.TransactionCanceledException as error:
            booking, capacity = TransactionFailure.from_error(error).reasons
            if (
                booking.code == "ConditionalCheckFailed"
                and booking.item
                and capacity.code in ("None", "ConditionalCheckFailed")
            ):
                record = _record(booking.item)
                if record.status == "CANCELLED":
                    raise BookingCancelled("This booking was cancelled.") from error
                original_id = record.booking_id
                return original_id
            if (
                booking.code == "None"
                and capacity.code == "ConditionalCheckFailed"
                and capacity.item.get("remaining") == {"N": "0"}
            ):
                raise SoldOut("No seats left.") from error
            raise
        return booking_id

    def check_in(self, *, ticket: Ticket) -> BookingRecord:
        """Admit a matching unused ticket once. Admission never changes capacity."""
        client = self.client
        try:
            response = client.update_item(
                TableName=self.table_name,
                Key=_values({"pk": f"booking#{ticket.confirmation_id}"}),
                UpdateExpression="SET #status = :admitted",
                ConditionExpression="booking_id = :id AND #status = :reserved",
                ExpressionAttributeNames={"#status": "status"},
                ExpressionAttributeValues=_values(
                    {
                        ":id": ticket.booking_id,
                        ":reserved": "RESERVED",
                        ":admitted": "CHECKED_IN",
                    }
                ),
                ReturnValues="ALL_NEW",
            )
        except client.exceptions.ConditionalCheckFailedException as error:
            raise InvalidTicket("This ticket cannot be used for entry.") from error
        return _record(response["Attributes"])

    def cancel(self, *, ticket: Ticket) -> BookingRecord:
        """Cancel an unused ticket and return its seat in the same transaction."""
        client = self.client
        cancelled = BookingRecord(
            pk=f"booking#{ticket.confirmation_id}",
            booking_id=ticket.booking_id,
            status="CANCELLED",
        )
        try:
            client.transact_write_items(
                TransactItems=[
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": _values({"pk": cancelled.pk}),
                            "UpdateExpression": "SET #status = :cancelled",
                            "ConditionExpression": "booking_id = :id AND #status = :reserved",
                            "ExpressionAttributeNames": {"#status": "status"},
                            "ExpressionAttributeValues": _values(
                                {
                                    ":id": ticket.booking_id,
                                    ":reserved": "RESERVED",
                                    ":cancelled": cancelled.status,
                                }
                            ),
                            "ReturnValuesOnConditionCheckFailure": "ALL_OLD",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": _values({"pk": "capacity"}),
                            "UpdateExpression": "SET remaining = remaining + :one",
                            "ConditionExpression": "attribute_exists(remaining)",
                            "ExpressionAttributeValues": _values({":one": 1}),
                        }
                    },
                ]
            )
        except client.exceptions.TransactionCanceledException as error:
            booking, capacity = TransactionFailure.from_error(error).reasons
            if booking.code == "ConditionalCheckFailed" and capacity.code == "None":
                if booking.item and _record(booking.item) == cancelled:
                    return cancelled
                raise InvalidTicket("This ticket cannot be cancelled.") from error
            raise
        return cancelled
