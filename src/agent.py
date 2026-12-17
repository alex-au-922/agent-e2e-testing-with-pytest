"""Ask Strands for one reservation at a time. Let the caller see write errors."""

from botocore.exceptions import ReadTimeoutError
from pydantic import BaseModel, ConfigDict, PrivateAttr
from strands import (
    Agent,
    ToolContext,
    tool,  # pyright: ignore[reportUnknownVariableType]
)
from strands.models import Model
from strands.tools.executors import SequentialToolExecutor
from strands.types.tools import AgentTool

from src.booking import BookingStore
from src.models import BookingResult, NonEmptyString

BOOKING_INSTRUCTIONS = (
    "You handle confirmed event bookings. Use the reserve tool once to book the seat. "
    "If the booking outcome is unknown, try reserve once more. "
    "Never request a second seat."
)


class BookingAgent(BaseModel):
    """One confirmed request can be submitted twice, but only after a timeout."""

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

    @tool(context=True)
    def reserve(self, tool_context: ToolContext[Agent]) -> str:
        """Submit the caller's confirmed request for one seat."""
        self._call_ids.append(tool_context.tool_use["toolUseId"])
        # Stop this turn before a second tool can submit the same form.
        tool_context.agent.cancel()
        return "submitted"

    def submit(self, agent: Agent, prompt: str) -> BookingResult | None:
        """Only a new tool call authorizes a write. Plain text does nothing."""
        previous = len(self._call_ids)
        agent(prompt, limits={"turns": 1})
        if len(self._call_ids) == previous:
            return None

        booking_id = self.store.reserve(self.confirmation_id)
        return BookingResult(
            booking_id=booking_id,
            tool_calls=len(self._call_ids),
            tool_call_ids=self._call_ids,
        )

    def run(self, prompt: str) -> BookingResult | None:
        self._call_ids.clear()
        agent = Agent(
            model=self.model,
            system_prompt=BOOKING_INSTRUCTIONS,
            tools=[self.reserve],
            tool_executor=SequentialToolExecutor(),
            callback_handler=None,
        )
        try:
            return self.submit(agent, prompt)
        except ReadTimeoutError:
            return self.submit(agent, "Outcome unknown. Retry the same booking.")
