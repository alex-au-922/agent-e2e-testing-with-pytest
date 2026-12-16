from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class BookingRequest(BaseModel):
    """One confirmed submission. The caller cannot override deployment settings."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    confirmation_id: NonEmptyString
    prompt: NonEmptyString


class BookingResult(BaseModel):
    """Return the saved receipt and the tool calls made for this request."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    booking_id: NonEmptyString
    tool_calls: int
    tool_call_ids: list[str]
