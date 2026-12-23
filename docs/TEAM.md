# How the two of us work together

**Status:** proposed split. Both people should agree before the first step.

## Who owns what

| Track A: search and quality (Ibrahim) | Track B: tickets, safety and scale (partner) |
|---|---|
| 2.3 Test questions | 1.3 and 1.4 ServiceNow user and setup scripts |
| 3.1 to 3.6 Search | 4.4 Risky topics go to a human |
| 4.1 Choose the AI model | 4.5 Hide private data |
| 4.2 Answers with checked sources | 4.6 Prompt injection defence |
| 4.3 Refuse when there is no answer | 5.1 to 5.5 Chat page, tickets, Celery, login |
| 6.1 and 6.3 Quality report and gate | 6.4 and 6.5 Trace page and load test |

**Together:** Part 7 (Arabic), Part 8 (demo and interviews), and every open decision.
**Only Ibrahim:** 2.4 and 6.2, the secret test. His partner should not see it either.
**Both:** 1.1. Each person creates their own free ServiceNow instance.

## The first shared step: the contract

Do this before the tracks separate. It is one small pull request that both people approve.
It fixes how the two halves talk to each other:

- **In:** the question, and the employee's groups, country and language
- **Out:** `answered` or `needs_human`, the text, the sources (number, version, title, exact quote)
  and the reason

Track B starts with a pretend answer that follows the contract, so nobody waits for the other.
Changing the contract later needs both people.

## Files

| Track A | Track B | Both must agree |
|---|---|---|
| `src/helpdesk/search/` | `src/helpdesk/tickets/`, `src/fake_servicenow/` | the contract file |
| `src/helpdesk/answers/` | `src/helpdesk/safety/`, `src/helpdesk/web/` | `docker-compose.yml`, `pyproject.toml`, `uv.lock` |
| `data/eval/`, `kb_builder/` | `src/helpdesk/worker.py`, `src/helpdesk/main.py` | database tables, `docs/` |

Some of these folders do not exist yet.

## For each step

1. Update `main`, then make a branch, for example `a/3.1-read-documents` or `b/5.4-celery`.
2. Build it with tests. Mark it `[?]` in the checklist, with steps to check it.
3. Open a pull request: what changed, how to check it, what is not finished.
4. The other person runs the check and reviews it. The step's owner also checks it.
5. When both agree, mark it `[x]` and merge.

Keep pull requests small, about one step each. Talk for 15 minutes twice a week:
what is finished, what is next, what is blocking.

## Decide early
- Who owns the code, and how money is shared if it is sold. Write it down.
- In interviews, each person says clearly which part they built, and can explain the other part too.
