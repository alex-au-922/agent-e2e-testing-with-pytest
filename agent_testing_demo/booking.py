import os
from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import uuid4

from botocore.exceptions import ClientError, ReadTimeoutError
from strands import (
    Agent,
    ToolContext,
    tool,  # pyright: ignore[reportUnknownVariableType]
)
from strands.hooks import BeforeModelCallEvent, BeforeToolCallEvent
from strands.models import BedrockModel
from strands.tools.executors import SequentialToolExecutor

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient

CRASH_EXIT_CODE = 75
BOOKING_INSTRUCTIONS = (
    "You handle confirmed event bookings. Use the reserve tool once to book the seat. "
    "If the tool returns outcome_unknown, try reserve once more. "
    "Never request a second seat."
)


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
    tool_calls: int
    tool_call_ids: tuple[str, ...]


def book(
    store: BookingStore,
    model: BedrockModel,
    confirmation_id: str,
    prompt: str,
    *,
    crash_after_commit: bool = False,
) -> BookingResult:
    tool_call_ids: list[str] = []
    receipt: str | None = None
    failure: ClientError | ValueError | None = None
    allow_turn = True
    allow_tool = False

    # Each model turn can request at most one action. Only an ambiguous first
    # write permits another turn. The model still has to choose the tool.
    def start_turn(event: BeforeModelCallEvent) -> None:
        nonlocal allow_turn, allow_tool
        event.cancel = not allow_turn
        allow_tool, allow_turn = allow_turn, False

    def limit_tools(event: BeforeToolCallEvent[Agent]) -> None:
        nonlocal allow_tool
        event.cancel_tool = not allow_tool
        allow_tool = False

    @tool(context=True)
    def reserve(tool_context: ToolContext[Agent]) -> str:
        """Reserve the seat the caller already confirmed."""
        nonlocal receipt, allow_turn, failure
        call_id = tool_context.tool_use["toolUseId"]
        tool_call_ids.append(call_id)
        try:
            booking_id, created = store.reserve(confirmation_id)
        except ReadTimeoutError:
            allow_turn = len(tool_call_ids) == 1
            return "outcome_unknown"
        except (ClientError, ValueError) as exc:
            # Strands translates tool errors into messages. Preserve the cause for the CLI.
            failure = exc
            raise

        if created and crash_after_commit:
            # Local crash drill: the transaction succeeded but the caller saw no receipt.
            os._exit(CRASH_EXIT_CODE)

        receipt = booking_id
        return "booked"

    agent = Agent(
        model=model,
        system_prompt=BOOKING_INSTRUCTIONS,
        tools=[reserve],
        tool_executor=SequentialToolExecutor(),
        callback_handler=None,
    )
    agent.hooks.add_callback(BeforeModelCallEvent, start_turn)
    agent.hooks.add_callback(BeforeToolCallEvent, limit_tools)
    agent(prompt)
    if failure is not None:
        raise failure
    if receipt is None:
        raise RuntimeError("The agent did not complete the booking.")

    # Return the tool's receipt directly. No second transcription by the LLM.
    return BookingResult(receipt, len(tool_call_ids), tuple(tool_call_ids))
