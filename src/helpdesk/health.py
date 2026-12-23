"""Checks every service the app needs. Error details go to the log, not to the visitor."""

import asyncio
import logging
from collections.abc import Awaitable, Callable

import asyncpg
import httpx

from helpdesk.config import get_settings
from helpdesk.tickets.servicenow import ServiceNowTickets
from helpdesk.worker import app as celery_app

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 5


async def check_database() -> None:
    connection = await asyncpg.connect(get_settings().database_url.get_secret_value())
    try:
        await connection.execute("SELECT 1")
    finally:
        await connection.close()


async def check_search() -> None:
    async with httpx.AsyncClient() as client:
        (await client.get(f"{get_settings().qdrant_url}/readyz")).raise_for_status()


async def check_workers() -> None:
    """Both queues need a listening worker. This also proves that Redis answers."""

    def listening_queues() -> set[str]:
        replies = celery_app.control.inspect(timeout=2).active_queues() or {}
        return {queue["name"] for queues in replies.values() for queue in queues}

    missing = {"tickets", "documents"} - await asyncio.to_thread(listening_queues)
    if missing:
        raise RuntimeError(f"No worker is listening to: {', '.join(sorted(missing))}")


async def check_tickets() -> None:
    settings = get_settings()
    async with ServiceNowTickets(
        settings.servicenow_url,
        settings.servicenow_username,
        settings.servicenow_password.get_secret_value(),
    ) as tickets:
        await tickets.check()


CHECKS: dict[str, Callable[[], Awaitable[None]]] = {
    "database": check_database,
    "search": check_search,
    "workers": check_workers,
    "tickets": check_tickets,
}


async def run_checks() -> dict[str, str]:
    async def run(name: str, check: Callable[[], Awaitable[None]]) -> str:
        try:
            await asyncio.wait_for(check(), TIMEOUT_SECONDS)
            return "ok"
        except Exception:
            logger.exception("Health check failed: %s", name)
            return "failed"

    results = await asyncio.gather(*(run(name, check) for name, check in CHECKS.items()))
    return dict(zip(CHECKS, results, strict=True))
