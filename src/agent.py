"""One confirmed request owns its tool, receipt and retry budget."""

from botocore.exceptions import ReadTimeoutError
from pydantic import BaseModel, ConfigDict, PrivateAttr
from strands import (
    Agent,
    ToolContext,
    tool,  # pyright: ignore[reportUnknownVariableType]
)
from strands.hooks import AfterToolCallEvent, BeforeModelCallEvent, BeforeToolCallEvent
from strands.models import Model
from strands.tools.executors import SequentialToolExecutor
from strands.types.exceptions import EventLoopException
from strands.types.tools import AgentTool

from src.booking import BookingStore
from src.errors import BookingNotCompleted
from src.models import BookingResult, NonEmptyString

BOOKING_INSTRUCTIONS = (
    "You handle confirmed event bookings. Use the reserve tool once to book the seat. "
    "If the tool returns outcome_unknown, try reserve once more. "
    "Never request a second seat."
)


class BookingAgent(BaseModel):
    """Expose a single reservation tool bound to the caller’s confirmation."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        arbitrary_types_allowed=True,
        ignored_types=(AgentTool,),
    )

    store: BookingStore
    model: Model
    confirmation_id: NonEmptyString
    _call_ids: list[str] = PrivateAttr(default_factory=list)
    _receipt: str | None = None
    _can_ask_model: bool = True
    _can_reserve: bool = False

    def _start_turn(self, event: BeforeModelCallEvent) -> None:
        """Allow one turn initially and one more only after a read timeout."""
        event.cancel = not self._can_ask_model
        self._can_reserve = self._can_ask_model
        self._can_ask_model = False

    def _limit_tools(self, event: BeforeToolCallEvent[Agent]) -> None:
        """Accept only the first tool request in each turn."""
        event.cancel_tool = not self._can_reserve
        self._can_reserve = False

    @staticmethod
    def _raise_tool_error(event: AfterToolCallEvent[Agent]) -> None:
        """Strands reports tool exceptions as events. Let Lambda see the cause."""
        if event.exception is not None:
            raise event.exception

    @tool(context=True)
    def reserve(self, tool_context: ToolContext[Agent]) -> str:
        """Reserve the seat the caller already confirmed."""
        call_id = tool_context.tool_use["toolUseId"]
        self._call_ids.append(call_id)
        try:
            self._receipt = self.store.reserve(self.confirmation_id)
        except ReadTimeoutError:
            if len(self._call_ids) > 1:
                raise
            self._can_ask_model = True
            return "outcome_unknown"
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
        agent.hooks.add_callback(AfterToolCallEvent, self._raise_tool_error)
        try:
            agent(prompt)
        except EventLoopException as error:
            # A caller must distinguish a sold-out event from an AWS timeout.
            raise error.original_exception from None

        if self._receipt is None:
            raise BookingNotCompleted("The agent did not complete the booking.")
        return BookingResult(
            booking_id=self._receipt,
            tool_calls=len(self._call_ids),
            tool_call_ids=self._call_ids,
        )
