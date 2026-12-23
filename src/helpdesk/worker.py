"""Background work. Tickets and documents use separate queues and separate workers,
so a large document upload never blocks a ticket."""

import os

from celery import Celery

app = Celery("helpdesk", broker=os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
app.conf.update(
    result_backend=app.conf.broker_url,
    result_expires=3600,
    task_default_queue="tickets",
    task_routes={
        "helpdesk.tickets.*": {"queue": "tickets"},
        "helpdesk.documents.*": {"queue": "documents"},
    },
    # Confirm a job after it finishes, not before, so a killed worker's job runs again.
    # Jobs can therefore run twice: each one must be safe to repeat.
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    task_soft_time_limit=240,
    task_time_limit=300,
    # Must be longer than the longest job, or Redis hands out a job still in progress.
    broker_transport_options={"visibility_timeout": 900},
    broker_connection_retry_on_startup=True,
)


@app.task(name="helpdesk.tickets.ping")
def ping_tickets() -> str:
    return "tickets"


@app.task(name="helpdesk.documents.ping")
def ping_documents() -> str:
    return "documents"
