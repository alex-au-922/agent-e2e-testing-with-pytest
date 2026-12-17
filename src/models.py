from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, RootModel, StringConstraints

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class BookingRequest(BaseModel):
    """A confirmed submission. Existing callers can keep sending just these fields."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    confirmation_id: NonEmptyString
    prompt: NonEmptyString


class Ticket(BaseModel):
    """A ticket identifies both the original submission and its receipt."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    confirmation_id: NonEmptyString
    booking_id: NonEmptyString


class CheckIn(Ticket):
    action: Literal["check_in"]


class CancelBooking(Ticket):
    action: Literal["cancel"]


class Request(RootModel[BookingRequest | CheckIn | CancelBooking]):
    """Accept a booking prompt or an explicit ticket action, never both."""


class BookingRecord(BaseModel):
    """A stored reservation. Its DynamoDB key stays out of the public receipt."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    pk: NonEmptyString = Field(exclude=True)
    booking_id: NonEmptyString
    status: Literal["RESERVED", "CHECKED_IN", "CANCELLED"]


class BookingResult(BaseModel):
    """Return the saved receipt and the tool calls made for this request."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    booking_id: NonEmptyString
    tool_calls: int
    tool_call_ids: list[str]
