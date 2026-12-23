# Helpdesk assistant

An employee describes a problem. The assistant searches the company's documents and answers with
sources. If that does not solve it, or the topic is risky, it opens a ticket for a person.

**Status:** early. The base and the ServiceNow connector exist. Search and answers do not yet.
The plan is in [docs/CHECKLIST.md](docs/CHECKLIST.md), and the work split is in
[docs/TEAM.md](docs/TEAM.md).

## Run it

You need Docker Desktop and [uv](https://docs.astral.sh/uv/). On Windows, use a short folder path
such as `C:\dev`, because long paths break some packages.

```powershell
Copy-Item .env.example .env
docker compose up --build --wait
```

- Health page: http://localhost:8100/health
- Pretend ServiceNow tickets: http://localhost:8101

## Knowledge base

369 invented company documents are in `data/kb`. See [the numbers](docs/KNOWLEDGE_BASE.md).
To create them again after changing `kb_builder/content`:

```powershell
uv run --isolated --group kb python -m kb_builder.build
```

## Test it

```powershell
uv run pytest             # fast, no Docker needed
uv run pytest -m stack    # needs the services above to be running
uv run --isolated --group kb pytest    # also opens every knowledge base file
```
