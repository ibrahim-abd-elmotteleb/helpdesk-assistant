# Helpdesk assistant

An employee describes a problem. The assistant searches the company's documents and answers with
sources. If that doesn't help, it opens a ticket for a person.

**Status:** early. The documents and the ticket connector exist. Search, answers and the chat page
do not yet. See [the plan](docs/PLAN.md), [the invented company](docs/COMPANY.md) and
[its documents](docs/KNOWLEDGE_BASE.md).

## Run it

You need Docker Desktop and [uv](https://docs.astral.sh/uv/). On Windows, use a short folder such as
`C:\dev`.

```powershell
Copy-Item .env.example .env
docker compose up --build --wait
```

Then open http://localhost:8100/health (is everything running?) and http://localhost:8101 (pretend
tickets).

## Test it

```powershell
uv run pytest
uv run pytest -m stack    # needs Docker running
```

## Change the documents

Edit the texts in `kb_builder/content`, then run:

```powershell
uv run --isolated --group kb python -m kb_builder.build
uv run --isolated --group kb pytest
```

The [200 test questions](docs/TEST_QUESTIONS.md) are in `data/eval/questions.json`. After a change, run
`uv run python -m evaluation.questions`.
