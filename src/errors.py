class SoldOut(Exception):
    """A new confirmation cannot claim a seat at a full event."""


class BookingCancelled(Exception):
    """Replaying a cancelled confirmation must not bring the ticket back."""


class InvalidTicket(Exception):
    """The ticket does not match an active reservation."""


class BookingNotCompleted(Exception):
    """The model finished without a receipt from the reservation tool."""
