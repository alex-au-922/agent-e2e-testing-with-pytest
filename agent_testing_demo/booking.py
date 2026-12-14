import os
from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import uuid4

from botocore.exceptions import ReadTimeoutError
from strands import (
    Agent,
    ToolContext,
    tool,  # pyright: ignore[reportUnknownVariableType]
)
from strands.models import Model

from .scripted_model import OUTCOME_UNKNOWN

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient

CRASH_EXIT_CODE = 75


@dataclass(frozen=True)
class BookingStore:
    client: DynamoDBClient
    table: str

    def reserve(self, operation_id: str) -> tuple[str, bool]:
        key = {"pk": {"S": f"booking#{operation_id}"}}
        booking_id = str(uuid4())
        try:
            self.client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": self.table,
                            "Item": {**key, "booking_id": {"S": booking_id}},
                            "ConditionExpression": "attribute_not_exists(pk)",
                        },
                    },
                    {
                        "Update": {
                            "TableName": self.table,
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
                TableName=self.table, Key=key, ConsistentRead=True
            )
            if "Item" not in saved:
                raise
            original_id = saved["Item"]["booking_id"].get("S")
            if original_id is None:
                raise ValueError("The stored booking ID is not a string.") from exc
            return original_id, False

        return booking_id, True


@dataclass(frozen=True)
class BookingResult:
    booking_id: str
    agent_reply: str
    tool_calls: int
    tool_call_ids: tuple[str, ...]


def book(
    store: BookingStore,
    model: Model,
    confirmation_id: str,
    prompt: str,
    *,
    crash_after_commit: bool = False,
) -> BookingResult:
    tool_call_ids: list[str] = []
    receipt: str | None = None

    @tool(context=True)
    def reserve(tool_context: ToolContext[Agent]) -> str:
        """Reserve the seat the caller already confirmed."""
        nonlocal receipt
        call_id = tool_context.tool_use["toolUseId"]
        tool_call_ids.append(call_id)
        try:
            booking_id, created = store.reserve(confirmation_id)
        except ReadTimeoutError:
            return OUTCOME_UNKNOWN

        if created and crash_after_commit:
            # Local crash drill: the transaction succeeded but the caller saw no receipt.
            os._exit(CRASH_EXIT_CODE)

        receipt = booking_id
        return booking_id

    result = Agent(model=model, tools=[reserve], callback_handler=None)(prompt)
    if receipt is None or result.stop_reason != "end_turn":
        raise RuntimeError("The agent did not complete the booking.")

    reply = "".join(
        block["text"] for block in result.message["content"] if "text" in block
    )
    return BookingResult(receipt, reply, len(tool_call_ids), tuple(tool_call_ids))
