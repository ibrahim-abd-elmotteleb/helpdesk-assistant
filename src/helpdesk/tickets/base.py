"""What the app needs from any ticket system. Only the connector knows about ServiceNow."""

from typing import Protocol
from uuid import UUID

from pydantic import BaseModel, Field


class NewTicket(BaseModel):
    request_id: UUID = Field(description="Our own ID. Sending it twice must not make two tickets.")
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(max_length=4000)
    notes_for_support: str | None = Field(default=None, description="Hidden from the employee.")


class Ticket(BaseModel):
    id: str
    number: str
    title: str


class TicketError(Exception):
    pass


class TicketSystemUnavailable(TicketError):
    """Temporary: asleep, busy or unreachable. Trying again later can work."""


class TicketRejected(TicketError):
    """Permanent: wrong password, no permission or bad data. Trying again will not help."""


class TicketSystem(Protocol):
    async def check(self) -> None: ...
    async def create(self, new: NewTicket) -> Ticket: ...
    async def add_support_note(self, ticket_id: str, note: str) -> None: ...
