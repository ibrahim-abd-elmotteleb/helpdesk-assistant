from fastapi import FastAPI, Response

from helpdesk.health import run_checks

app = FastAPI(title="Helpdesk assistant")


@app.get("/live")
async def live() -> dict[str, str]:
    """The app itself is running. Does not look at other services."""
    return {"status": "ok"}


@app.get("/health")
async def health(response: Response) -> dict:
    """The app and everything it needs is running."""
    services = await run_checks()
    healthy = all(result == "ok" for result in services.values())
    response.status_code = 200 if healthy else 503
    return {"status": "ok" if healthy else "failed", "services": services}
