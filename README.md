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

Compare every document we read with its original text. This runs in Docker, because it needs Tesseract:

```powershell
docker run --rm -v "${PWD}:/project" -w /project -e PYTHONPATH=/project/src:/project helpdesk-app python -m evaluation.reading
```

## Change the documents

Edit the texts in `kb_builder/content`, then run:

```powershell
uv run --group kb python -m kb_builder.build
uv run pytest
```

The [200 test questions](docs/TEST_QUESTIONS.md) are in `data/eval/questions.json`. After a change, run
`uv run python -m evaluation.questions`.
