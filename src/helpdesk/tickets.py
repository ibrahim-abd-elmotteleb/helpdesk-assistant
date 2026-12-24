"""Creates tickets in ServiceNow, using its standard Table API."""

from typing import Any, Self
from uuid import UUID

import httpx
from pydantic import BaseModel, Field

INCIDENTS = "/api/now/table/incident"
FIELDS = "sys_id,number,short_description"
TEMPORARY_STATUSES = {408, 429, 500, 502, 503, 504}


class NewTicket(BaseModel):
    request_id: UUID = Field(description="Our own ID. Sending it twice must not make two tickets.")
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(max_length=4000)
    notes_for_support: str | None = Field(default=None, description="Hidden from the employee.")


class Ticket(BaseModel):
    id: str
    number: str
    title: str


class TicketSystemUnavailable(Exception):
    """Temporary: asleep, busy or unreachable. Trying again later can work."""


class TicketRejected(Exception):
    """Permanent: wrong password, no permission or bad data. Trying again will not help."""


class ServiceNowTickets:
    def __init__(
        self,
        url: str,
        username: str,
        password: str,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._client = httpx.AsyncClient(
            base_url=url,
            auth=(username, password),
            headers={"Accept": "application/json"},
            timeout=httpx.Timeout(20, connect=5),
            transport=transport,
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self._client.aclose()

    async def check(self) -> None:
        await self._request("GET", INCIDENTS, params={"sysparm_limit": 1, "sysparm_fields": FIELDS})

    async def create(self, new: NewTicket) -> Ticket:
        """Safe to repeat one after another: the same request_id returns the existing ticket.

        ServiceNow does not block duplicates itself, so two calls at the same moment could
        still create two. The caller must run only one at a time for each request_id.
        """
        existing = await self._request(
            "GET",
            INCIDENTS,
            params={
                "sysparm_query": f"correlation_id={new.request_id}",
                "sysparm_fields": FIELDS,
                "sysparm_limit": 1,
            },
        )
        if existing:
            return self._ticket(existing[0])

        body = {
            "correlation_id": str(new.request_id),
            "short_description": new.title,
            "description": new.description,
        }
        if new.notes_for_support:
            body["work_notes"] = new.notes_for_support
        created = await self._request(
            "POST", INCIDENTS, params={"sysparm_fields": FIELDS}, json=body
        )
        return self._ticket(created)

    async def add_support_note(self, ticket_id: str, note: str) -> None:
        await self._request(
            "PATCH",
            f"{INCIDENTS}/{ticket_id}",
            params={"sysparm_fields": FIELDS},
            json={"work_notes": note},
        )

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            response = await self._client.request(method, path, **kwargs)
        except httpx.TransportError as error:
            raise TicketSystemUnavailable(f"ServiceNow unreachable: {error!r}") from error

        if response.status_code in TEMPORARY_STATUSES:
            raise TicketSystemUnavailable(f"ServiceNow answered {response.status_code}")
        if response.is_error:
            raise TicketRejected(f"ServiceNow refused with {response.status_code}")
        try:
            return response.json()["result"]
        except (ValueError, KeyError, TypeError) as error:
            # A sleeping developer instance answers with a web page instead of data.
            raise TicketSystemUnavailable("ServiceNow did not return data. Asleep?") from error

    @staticmethod
    def _ticket(record: dict[str, str]) -> Ticket:
        return Ticket(
            id=record["sys_id"], number=record["number"], title=record["short_description"]
        )
