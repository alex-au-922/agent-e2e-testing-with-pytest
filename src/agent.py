"""One confirmed request owns its tool, receipt and retry budget."""

from dataclasses import dataclass, field

from botocore.exceptions import ClientError, ReadTimeoutError
from strands import (
    Agent,
    ToolContext,
    tool,  # pyright: ignore[reportUnknownVariableType]
)
from strands.hooks import BeforeModelCallEvent, BeforeToolCallEvent
from strands.models import Model
from strands.tools.executors import SequentialToolExecutor

from src.booking import BookingStore
from src.models import BookingResult

BOOKING_INSTRUCTIONS = (
    "You handle confirmed event bookings. Use the reserve tool once to book the seat. "
    "If the tool returns outcome_unknown, try reserve once more. "
    "Never request a second seat."
)


@dataclass
class BookingAgent:
    """Expose a single reservation tool bound to the caller’s confirmation."""

    store: BookingStore
    model: Model
    confirmation_id: str
    _call_ids: list[str] = field(default_factory=list[str], init=False)
    _receipt: str | None = field(default=None, init=False)
    _failure: ClientError | ValueError | None = field(default=None, init=False)
    _can_ask_model: bool = field(default=True, init=False)
    _can_reserve: bool = field(default=False, init=False)

    def _start_turn(self, event: BeforeModelCallEvent) -> None:
        """Allow one turn initially and one more only after a read timeout."""
        event.cancel = not self._can_ask_model
        self._can_reserve = self._can_ask_model
        self._can_ask_model = False

    def _limit_tools(self, event: BeforeToolCallEvent[Agent]) -> None:
        """Accept only the first tool request in each turn."""
        event.cancel_tool = not self._can_reserve
        self._can_reserve = False

    @tool(context=True)
    def reserve(self, tool_context: ToolContext[Agent]) -> str:
        """Reserve the seat the caller already confirmed."""
        call_id = tool_context.tool_use["toolUseId"]
        self._call_ids.append(call_id)
        try:
            self._receipt = self.store.reserve(self.confirmation_id)
        except ReadTimeoutError:
            # Only an ambiguous first write gives the model a second turn.
            self._can_ask_model = len(self._call_ids) == 1
            return "outcome_unknown"
        except (ClientError, ValueError) as exc:
            # Strands turns tool failures into messages. Keep the original cause.
            self._failure = exc
            raise
        return "booked"

    def run(self, prompt: str) -> BookingResult:
        agent = Agent(
            model=self.model,
            system_prompt=BOOKING_INSTRUCTIONS,
            tools=[self.reserve],
            tool_executor=SequentialToolExecutor(),
            callback_handler=None,
        )
        agent.hooks.add_callback(BeforeModelCallEvent, self._start_turn)
        agent.hooks.add_callback(BeforeToolCallEvent, self._limit_tools)
        agent(prompt)

        if self._failure is not None:
            raise self._failure
        if self._receipt is None:
            raise RuntimeError("The agent did not complete the booking.")
        return BookingResult(
            booking_id=self._receipt,
            tool_calls=len(self._call_ids),
            tool_call_ids=self._call_ids,
        )
