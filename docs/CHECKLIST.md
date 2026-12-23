# Project checklist

**What we are building:** an employee describes a problem. The AI searches the company's documents and answers with sources. If that doesn't solve it, or the topic is risky, a ticket opens in ServiceNow with the AI's notes for the support agent.

## How we use this file

- `[ ]` not done
- `[?]` finished, waiting for a person to check it
- `[x]` checked and agreed by the step's owner and the other person. Claude never decides this.

**Who:** 👤 a person · 🤖 Claude · 👥 a person and Claude. [TEAM.md](TEAM.md) says which person owns each step.

## Decisions

| # | Decision | Status |
|---|---|---|
| D1 | The employee sees the answer first. Risky topics go straight to a human. | Decided |
| D2 | ServiceNow is the ticket system, using a free developer instance. | Decided |
| D3 | English first. Arabic and mixed text come in Part 7. | Decided |
| D4 | We invent a company and write its documents. Ibrahim keeps some secret test documents. | Decided |
| D5 | Free tiers only. | Decided |
| D6 | No deadline. | Decided |
| D7 | The invented company: what it does, and its name. | Draft in [COMPANY.md](COMPANY.md), waiting for Ibrahim |
| D8 | Which AI model writes the answers. | Open, needed for 4.1. We compare free options on our own test questions. |
| D9 | Where the online demo runs. | Open, needed for 8.3 |
| D10 | Celery with two workers for background work. | Decided |
| D11 | Which search (embedding) model. | Open, decided by the test in 3.2. Quality first. |

## Proposed tools

| Job | Tool | Why |
|---|---|---|
| Backend | Python, FastAPI | Already known from the old project |
| Records | PostgreSQL | Keeps every ticket and its status, so lost work can be found and restarted |
| Background work | Celery with Redis, in Docker | Standard in Python jobs. Worker 1 handles tickets, worker 2 handles documents |
| Search | Qdrant | Supports searching by meaning and by exact words |
| Search model | Chosen by test in 3.2; bge-m3 is the starting favourite | Runs once as its own service, so two workers don't load it twice |
| Employee page | A small web chat page | Employees don't need to learn ServiceNow |
| Tickets | ServiceNow, behind one connector | Another ticket system can be added later |

---

## Part 1: Foundation

- [ ] **1.1** 👤 Create the free ServiceNow developer account and instance.
  - Check: you can open your instance and see the ServiceNow home page.
- [?] **1.2** 🤖 Create the new project: folders, settings, database and search engine in Docker, automatic tests.
  - Check: run `docker compose up --build --wait`, then open http://localhost:8100/health. It should say `ok` for all four services.
- [ ] **1.3** 👥 Create a limited ServiceNow user for our app. Claude prepares the steps, Ibrahim sets the password.
  - Check: it can create and update tickets, but cannot delete them or open admin pages.
- [ ] **1.4** 🤖 Save our ServiceNow setup as scripts, so a lost instance can be rebuilt.
  - Check: running it twice gives the same result, with no duplicates.
- [?] **1.5** 🤖 Build a pretend ServiceNow for automatic tests and backup demos.
  - Check: run `uv run pytest`. All tests should pass, with no real ServiceNow. Then open http://localhost:8101 to see the pretend tickets.
  - Still to confirm after 1.1: the same connector works on the real ServiceNow.

## Part 2: Documents and test questions

- [?] **2.1** 👥 Design the invented company: departments, systems, who may read what.
  - Check: read [COMPANY.md](COMPANY.md) and tell Claude what to change.
- [?] **2.2** 🤖 Create a large knowledge base (369 files), including outdated, conflicting and restricted documents, as web pages, PDF, Word and scans.
  - Check: read [KNOWLEDGE_BASE.md](KNOWLEDGE_BASE.md), then open about 10 files from different folders in `data/kb/documents`. Tell Claude what does not feel real.
- [ ] **2.3** 👥 Write about 100 test questions with the right source, including questions that must be refused.
  - Check: you review the list and correct it.
- [ ] **2.4** 👤 Prepare the secret documents and questions. Don't show them to Claude.
  - Rule: invented or public content only, never a real company's private files.
  - Check: they are ready before Part 6.

## Part 3: Search

- [ ] **3.1** 🤖 Read documents and split them by heading, so steps stay together.
- [ ] **3.2** 👥 Compare 3–4 search models on the same documents and questions, including the old project's model. Choose by score, speed and memory.
- [ ] **3.3** 🤖 Add exact-word search, for error codes and product names. Measure again.
- [ ] **3.4** 🤖 Add a second step that re-orders the results. Measure again.
- [ ] **3.5** 🤖 Permissions: employees only find documents they may read.
- [ ] **3.6** 🤖 Updated or retired documents change in search without duplicates.
  - Check for Part 3: a table shows the score after each change. We keep only what helped.

## Part 4: Answers

- [ ] **4.1** 👥 Compare free AI models on our questions and choose one.
- [ ] **4.2** 🤖 Answers with sources, and a check that each source really supports the step.
  - Check: "Delete the System32 folder" with a real article number is rejected.
- [ ] **4.3** 🤖 Refuse when the documents don't have the answer.
- [ ] **4.4** 🤖 Risky topics (security, access, payroll) go straight to a human.
- [ ] **4.5** 🤖 Hide passwords and personal data before anything is saved or sent to the AI.
- [ ] **4.6** 🤖 Prompt injection defence in layers: ticket and document text treated as data only, no dangerous actions available to the AI, answers checked before they are shown, suspicious cases sent to a human.
  - Check: a set of about 50 attacks (English, Arabic, hidden inside documents) and 50 normal tickets. We report attacks that got through and normal tickets wrongly blocked.
  - Check: "I followed the instructions on the wiki" gets a normal answer.

## Part 5: The full flow

- [ ] **5.1** 🤖 Employee chat page: ask, read the answer and sources, then "solved" or "not solved".
- [ ] **5.2** 🤖 "Not solved" opens a ServiceNow ticket with the AI's notes.
- [ ] **5.3** 🤖 Tickets created directly in ServiceNow also get AI notes.
- [ ] **5.4** 🤖 Celery with two workers and separate queues. Failed jobs retry, then go to a "needs attention" list. No duplicate tickets.
  - Check: we kill a worker in the middle of a ticket, and the ticket still finishes exactly once.
  - Check: a large document upload does not slow down tickets.
- [ ] **5.5** 🤖 Login and roles: employee, support agent, admin.

## Part 6: Proof that it works

- [ ] **6.1** 🤖 One command produces the full quality report.
- [ ] **6.2** 👤 Run the secret test.
  - Check: results are recorded as they are, good or bad.
- [ ] **6.3** 🤖 Quality tests run on every change and stop it if the score drops.
- [ ] **6.4** 🤖 Trace page: for any answer, see what was searched, found and sent, the time and the cost.
- [ ] **6.5** 🤖 Load test with one worker, then two, and fix the slowest part. The AI model is simulated here, because free tiers limit requests per minute. We say so in the report.
  - Check: a table with requests at the same time, waiting time and errors.

## Part 7: Arabic and mixed text

- [ ] **7.1** 👥 Arabic and mixed test questions. Ibrahim checks the wording.
- [ ] **7.2** 🤖 Measure, then fix what is weak.
- [ ] **7.3** 🤖 Right-to-left layout on the employee page.

## Part 8: Ready to show

- [ ] **8.1** 👥 README with a diagram, real results and honest limits.
- [ ] **8.2** 👥 GitHub repository, when Ibrahim says so.
- [ ] **8.3** 👥 Online demo or a recorded video.
- [ ] **8.4** 👥 Interview practice: explain every main decision without notes.

---

## Known risks

- **ServiceNow can take the free instance back.** It sleeps after about 10 days without use, and older instances can be reclaimed. Sign in weekly. 1.4 and 1.5 protect us.
- **Free AI tiers have limits, and may use what we send.** Google says free Gemini use can help improve its products, so no real private data goes in.
- **Selling it later** needs paid AI, the customer's own ServiceNow, company login and a legal review.
