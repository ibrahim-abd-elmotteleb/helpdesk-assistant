"""Pretend ServiceNow for tests and demos.

Copies only the parts of the ServiceNow Table API that our connector uses. Tickets are kept in
memory and disappear on restart. Never expose this to the internet.
"""

import os
import secrets
from html import escape
from typing import Annotated, Any
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

basic = HTTPBasic()


def create_app(username: str, password: str) -> FastAPI:
    app = FastAPI(title="Pretend ServiceNow")
    incidents: dict[str, dict[str, str]] = {}
    app.state.incidents = incidents
    app.state.asleep = False

    def login(sent: Annotated[HTTPBasicCredentials, Depends(basic)]) -> None:
        correct_name = secrets.compare_digest(sent.username.encode(), username.encode())
        correct_password = secrets.compare_digest(sent.password.encode(), password.encode())
        if not (correct_name and correct_password):
            raise HTTPException(401, "User Not Authenticated")

    def pick(record: dict[str, str], fields: str | None) -> dict[str, str]:
        return {f: record.get(f, "") for f in fields.split(",")} if fields else record

    def find(sys_id: str) -> dict[str, str]:
        if sys_id not in incidents:
            raise HTTPException(404, "No Record found")
        return incidents[sys_id]

    @app.middleware("http")
    async def sleeping_instance(request: Request, call_next: Any) -> Any:
        if app.state.asleep and request.url.path.startswith("/api/"):
            return HTMLResponse("<html><body>Your instance is hibernating</body></html>")
        return await call_next(request)

    table = "/api/now/table/incident"

    @app.get(table, dependencies=[Depends(login)])
    async def list_incidents(
        sysparm_query: str = "", sysparm_fields: str | None = None, sysparm_limit: int = 100
    ) -> dict:
        found = list(incidents.values())
        for condition in filter(None, sysparm_query.split("^")):
            field, separator, value = condition.partition("=")
            if not separator:
                raise HTTPException(400, "The pretend server only understands field=value")
            found = [record for record in found if record.get(field, "") == value]
        return {"result": [pick(record, sysparm_fields) for record in found[:sysparm_limit]]}

    @app.post(table, status_code=201, dependencies=[Depends(login)])
    async def create_incident(body: dict[str, str], sysparm_fields: str | None = None) -> dict:
        record = {**body, "sys_id": uuid4().hex, "number": f"INC{len(incidents) + 1:07d}"}
        incidents[record["sys_id"]] = record
        return {"result": pick(record, sysparm_fields)}

    @app.patch(f"{table}/{{sys_id}}", dependencies=[Depends(login)])
    async def update_incident(
        sys_id: str, body: dict[str, str], sysparm_fields: str | None = None
    ) -> dict:
        record = find(sys_id)
        note = body.pop("work_notes", None)
        record.update(body)
        if note:  # Notes are added to the history, not replaced.
            record["work_notes"] = "\n\n".join(filter(None, [record.get("work_notes"), note]))
        return {"result": pick(record, sysparm_fields)}

    @app.get("/", response_class=HTMLResponse)
    async def show_tickets() -> str:
        columns = ["number", "short_description", "description", "work_notes"]
        rows = "".join(
            "<tr>" + "".join(f"<td>{escape(r.get(c, ''))}</td>" for c in columns) + "</tr>"
            for r in incidents.values()
        )
        head = "".join(f"<th>{c.replace('_', ' ').capitalize()}</th>" for c in columns)
        return (
            "<!doctype html><title>Pretend ServiceNow</title>"
            "<style>body{font:16px system-ui;margin:2rem}td,th{border:1px solid #bbb;"
            "padding:.5rem;text-align:left;vertical-align:top;white-space:pre-wrap}"
            "table{border-collapse:collapse}</style><h1>Pretend ServiceNow</h1>"
            f"<p>{len(incidents)} tickets</p><table><tr>{head}</tr>{rows}</table>"
        )

    return app


app = create_app(
    os.environ.get("FAKE_USERNAME", "helpdesk.app"), os.environ.get("FAKE_PASSWORD", "local-only")
)
