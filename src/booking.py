from typing import TYPE_CHECKING
from uuid import uuid4

from boto3.session import Session
from botocore.config import Config
from botocore.exceptions import ClientError
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.errors import BookingCancelled, InvalidTicket, SoldOut
from src.models import BookingRecord, Ticket

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient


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
    """确认号标识一份申请，票号用于验票和退票。每份申请最多占一个名额。"""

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
        """出票和扣位必须同时成功。满座只拒绝新申请，重试返回原票号，已退票则报错。"""
        client = self.client
        booking_id = str(uuid4())
        try:
            client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": self.table_name,
                            "Item": {
                                "pk": {"S": f"booking#{confirmation_id}"},
                                "booking_id": {"S": booking_id},
                                "status": {"S": "RESERVED"},
                            },
                            "ConditionExpression": "attribute_not_exists(pk)",
                            "ReturnValuesOnConditionCheckFailure": "ALL_OLD",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": {"pk": {"S": "capacity"}},
                            "UpdateExpression": "SET remaining = remaining - :one",
                            "ConditionExpression": "remaining >= :one",
                            "ExpressionAttributeValues": {":one": {"N": "1"}},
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
                record = BookingRecord.model_validate(booking.item)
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
        """票号匹配且状态为 RESERVED 才能入场。只改为 CHECKED_IN，不再扣位。"""
        client = self.client
        try:
            response = client.update_item(
                TableName=self.table_name,
                Key={"pk": {"S": f"booking#{ticket.confirmation_id}"}},
                UpdateExpression="SET #status = :admitted",
                ConditionExpression="booking_id = :id AND #status = :reserved",
                ExpressionAttributeNames={"#status": "status"},
                ExpressionAttributeValues={
                    ":id": {"S": ticket.booking_id},
                    ":reserved": {"S": "RESERVED"},
                    ":admitted": {"S": "CHECKED_IN"},
                },
                ReturnValues="ALL_NEW",
            )
        except client.exceptions.ConditionalCheckFailedException as error:
            raise InvalidTicket("This ticket cannot be used for entry.") from error
        return BookingRecord.model_validate(response["Attributes"])

    def cancel(self, *, ticket: Ticket) -> BookingRecord:
        """票号相符且未入场才能退票。退票和归还名额同时生效，重复退票不会多还名额。"""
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
                            "Key": {"pk": {"S": cancelled.pk}},
                            "UpdateExpression": "SET #status = :cancelled",
                            "ConditionExpression": "booking_id = :id AND #status = :reserved",
                            "ExpressionAttributeNames": {"#status": "status"},
                            "ExpressionAttributeValues": {
                                ":id": {"S": ticket.booking_id},
                                ":reserved": {"S": "RESERVED"},
                                ":cancelled": {"S": cancelled.status},
                            },
                            "ReturnValuesOnConditionCheckFailure": "ALL_OLD",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table_name,
                            "Key": {"pk": {"S": "capacity"}},
                            "UpdateExpression": "SET remaining = remaining + :one",
                            "ConditionExpression": "attribute_exists(remaining)",
                            "ExpressionAttributeValues": {":one": {"N": "1"}},
                        }
                    },
                ]
            )
        except client.exceptions.TransactionCanceledException as error:
            booking, capacity = TransactionFailure.from_error(error).reasons
            if booking.code == "ConditionalCheckFailed" and capacity.code == "None":
                if (
                    booking.item
                    and BookingRecord.model_validate(booking.item) == cancelled
                ):
                    return cancelled
                raise InvalidTicket("This ticket cannot be cancelled.") from error
            raise
        return cancelled
