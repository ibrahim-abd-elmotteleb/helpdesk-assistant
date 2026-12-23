"""Runs the real connector against the pretend ServiceNow."""

import asyncio
from uuid import uuid4

import httpx
import pytest

from fake_servicenow.main import create_app
from helpdesk.tickets import NewTicket, TicketRejected, TicketSystemUnavailable
from helpdesk.tickets.servicenow import ServiceNowTickets


@pytest.fixture
def server():
    return create_app("app", "right")


def connect(server, password="right"):
    return ServiceNowTickets(
        "http://servicenow", "app", password, transport=httpx.ASGITransport(server)
    )


def new_ticket(**changes):
    values = {"request_id": uuid4(), "title": "VPN fails", "description": "Since this morning"}
    return NewTicket(**{**values, **changes})


def test_creates_a_ticket_with_hidden_notes(server):
    ticket = asyncio.run(connect(server).create(new_ticket(notes_for_support="Tried a restart")))

    saved = server.state.incidents[ticket.id]
    assert ticket.number == "INC0000001"
    assert saved["short_description"] == "VPN fails"
    assert saved["work_notes"] == "Tried a restart"
    assert "Tried a restart" not in saved["description"]


def test_repeating_a_request_does_not_make_a_second_ticket(server):
    new = new_ticket()

    async def twice():
        async with connect(server) as tickets:
            return await tickets.create(new), await tickets.create(new)

    first, second = asyncio.run(twice())
    assert first == second
    assert len(server.state.incidents) == 1


def test_different_requests_make_different_tickets(server):
    async def two():
        async with connect(server) as tickets:
            await tickets.create(new_ticket())
            await tickets.create(new_ticket())

    asyncio.run(two())
    assert len(server.state.incidents) == 2


def test_adding_a_note_keeps_the_older_note(server):
    async def run():
        async with connect(server) as tickets:
            ticket = await tickets.create(new_ticket(notes_for_support="first"))
            await tickets.add_support_note(ticket.id, "second")
            return ticket

    ticket = asyncio.run(run())
    assert server.state.incidents[ticket.id]["work_notes"] == "first\n\nsecond"


def test_wrong_password_is_permanent(server):
    with pytest.raises(TicketRejected):
        asyncio.run(connect(server, password="wrong").check())


def test_sleeping_instance_is_temporary(server):
    server.state.asleep = True
    with pytest.raises(TicketSystemUnavailable):
        asyncio.run(connect(server).create(new_ticket()))
    assert server.state.incidents == {}


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (429, TicketSystemUnavailable),
        (503, TicketSystemUnavailable),
        (400, TicketRejected),
        (403, TicketRejected),
    ],
)
def test_error_codes(status, error):
    transport = httpx.MockTransport(lambda _: httpx.Response(status))
    with pytest.raises(error):
        asyncio.run(ServiceNowTickets("http://x", "a", "b", transport=transport).check())


def test_unreachable_is_temporary():
    def fail(request):
        raise httpx.ConnectError("no route")

    tickets = ServiceNowTickets("http://x", "a", "b", transport=httpx.MockTransport(fail))
    with pytest.raises(TicketSystemUnavailable):
        asyncio.run(tickets.check())


def test_ticket_page_does_not_run_injected_code(server):
    asyncio.run(connect(server).create(new_ticket(title="<script>alert(1)</script>")))

    async def page():
        transport = httpx.ASGITransport(server)
        async with httpx.AsyncClient(transport=transport, base_url="http://x") as client:
            return (await client.get("/")).text

    html = asyncio.run(page())
    assert "<script>" not in html and "&lt;script&gt;" in html
