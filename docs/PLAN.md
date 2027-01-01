# Helpdesk assistant: road to a finished product

**The goal:** an employee describes a problem and gets a correct answer from the company's documents,
with sources. If that doesn't help, or the topic is risky, a ticket opens in ServiceNow with notes,
so the support person doesn't start from zero.

**The size we build for:** one company with 12,400 employees and 369 documents.
We use free tools only, and there is no deadline.

**Want to understand a step?** Open [EXPLANATION_FOR_THE_STEPS.md](EXPLANATION_FOR_THE_STEPS.md). It uses the same numbers.

## How this list works

- `[ ]` not done
- `[?]` built, waiting for our check. Claude never ticks a box.
- `[x]` we did the check and it passed

## Who is working on what

Any step can be done by either of us. Before starting, write it here, so we never build the same thing.

| Person | Working on | Leave alone for now |
|---|---|---|
| Ibrahim | 2.2, and the checks of Parts 0 and 1 | Parts 0, 1 and 2 |
| Partner | Nothing yet, waiting for Ibrahim | |

**Handing over:** finish or clearly describe the current step, upload it, and update this table.
For example: "I stopped at 2.3. Leave Part 2 alone and start at 3.1."
Parts 2 and 3 can be done at the same time. The other parts go in order.

## Golden rules

1. A step is done only when its check passes, not when the code is written.
2. We measure before we choose, and we write down bad results too.
3. No answer without a source. "I don't know" is better than a wrong answer.
4. Every change comes with tests. When both of us are active, the other person looks at it before merging.
5. Only invented data. No passwords or real company data in the project.
6. **Claude asks before choosing any tool, model or method,** and explains the options, the advice and the
   weak points in simple words. This includes search, embedding, splitting documents and the AI model.
   The choice and the reason go into the table below.

## Decisions

| # | Decision | Status | Needed for |
|---|---|---|---|
| D1 | Ticket system | **Decided:** ServiceNow, free developer account | 1.5 |
| D2 | Languages | **Decided:** English first, Arabic in Part 5 | 5.1 |
| D3 | Background work | **Decided:** Celery with two workers | 3.4 |
| D4 | Python with FastAPI, PostgreSQL and Redis | **Decided:** keep them. Common, free, and already tested here. Weak points are in the explanation file | 0.2 |
| D5 | Where search data is stored | **Decided:** inside PostgreSQL (pgvector) instead of Qdrant. One less service to run, and permissions stay next to the documents. Weak point: simpler exact-word search, measured in 2.4. Qdrant stays, empty, until 2.3 | 2.3 |
| D6 | The targets in Part 4 | **Decided:** the numbers in step 4.1 | 0.3 |
| D7 | How documents are split into pieces | **Decided:** a short document stays whole. A long one is cut at chapters and headings, at about 300 words, never inside steps or tables. Each piece keeps its title. Reason: 362 of 369 documents have at most 156 words. Weak point: 300 is a first guess, tested in 2.3 | 2.2 |
| D14 | How files are read, also scanned ones | **Decided:** small tools: pypdf, python-docx, and Tesseract for scans. Light and offline. Docling needs 2.5 to 6 GB of memory. Weak point: pages with two columns, very complicated tables and bad scans | 2.2 |
| D8 | Which embedding models to compare, then which one wins | Open | 2.3 |
| D9 | Search by meaning, exact words, or both. Re-order the results or not | Open | 2.4 |
| D10 | Which AI writes the answers | Open | 2.6 |
| D11 | Chat page and login tools | Open | 3.1 |
| D12 | Online demo or video | Open | 5.3 |
| D13 | Who owns what if we sell it | Open, agree in writing | Before selling |

---

## Part 0: Understand and agree

- [ ] **0.1 Understand the whole project.**
  Check: Ibrahim explains in simple words, without notes, what happens from the question to the ticket.
- [?] **0.2 Say yes or no to the tools already in the project** (D4 and D5).
  Check: each one has a decision and a reason in the table above.
- [?] **0.3 Agree on the targets in Part 4** (D6).
  Check: the numbers are marked as decided.

## Part 1: Foundation

- [?] **1.1 The project runs with one command.**
  Check: run `docker compose up --build --wait`, then open http://localhost:8100/health. All four services say `ok`.
- [?] **1.2 The invented company and its 369 documents.**
  Check: read [COMPANY.md](COMPANY.md) and open 10 files from different folders in `data/kb/documents`. Note anything that doesn't feel real.
- [?] **1.3 Ticket connector, with a pretend ServiceNow for testing.**
  Check: `uv run pytest` passes, and http://localhost:8101 opens.
- [?] **1.4 The contract between the search and the chat page.**
  Check: read `src/helpdesk/contract.py` and agree on it. The partner reads it before starting Part 3.
- [ ] **1.5 The real ServiceNow.**
  Create a free account. The app gets its own user that can create tickets but not delete them.
  Check: a ticket created by our app shows up in ServiceNow. Sending it again does not make a second one.

## Part 2: Search and answers

- [?] **2.1 200 test questions with the correct answer and document.** 100 stay aside and are used only in Part 4.
  Check: read [TEST_QUESTIONS.md](TEST_QUESTIONS.md) and correct what is wrong or sounds unnatural.
  Weak points: Claude wrote both the documents and the questions, and the final 100 are public. Ibrahim's secret test (4.2) is the fairer one.
- [?] **2.2 Read the documents and split them into pieces.**
  Check: read the 10 pieces in [READING_REPORT.md](READING_REPORT.md), from web, PDF, Word and scanned files. Steps stay together and no text is missing.
  Result: 369 files became 497 pieces. Nothing is lost in 361 files. The 8 scans have 2 mistakes, both a missing space.
  Weak point: our files are clean and made by one program. The secret test (4.2) will show how it does on others.
- [ ] **2.3 Compare 3 embedding models.** These turn text into numbers, so search can find the same meaning.
  First, replace Qdrant with PostgreSQL (D5).
  Check: a table shows, for each model, how often the right document is in the first 5 results, the speed and the memory. The best one wins.
- [ ] **2.4 Better search: exact words (such as error codes) and re-ordering the results.**
  Check: the same table, before and after. We keep only what improves the score.
- [ ] **2.5 Permissions, country and old versions.**
  Check: automatic tests prove that a driver never gets a salary document, and that nobody gets a retired rule.
- [ ] **2.6 AI answers with sources.**
  Check: every quote really exists in its document. An invented step with a real document number is rejected.
- [ ] **2.7 "I don't know".**
  Check: questions without an answer in the documents go to a person, not to a guess.

## Part 3: Chat page, tickets and safety

This part can start before Part 2 is ready, by using `src/helpdesk/pretend_answerer.py`.

- [ ] **3.1 Chat page.** Ask, read the answer and its sources, then press "solved" or "not solved".
  Check: it works on a laptop and a phone, and shows a clear message when something is down.
- [ ] **3.2 Login.** Employee and support person.
  Check: the country and groups come from the login. Writing "I am a director" changes nothing.
- [ ] **3.3 "Not solved" opens a ticket with notes.** The notes hold the question, what was tried and the sources.
  Check: the ticket shows them, and the employee sees the ticket number.
- [ ] **3.4 Nothing gets lost.** Two Celery workers: one for tickets, one for documents.
  Check: we stop a worker in the middle of a ticket. It still arrives, exactly once. A large document upload does not delay tickets.
- [ ] **3.5 Risky topics go straight to a person,** such as a hacked account or an injury.
  Check: every topic listed in [COMPANY.md](COMPANY.md) is tested. Emergency steps are shown first.
- [ ] **3.6 Private data and prompt injection.**
  Check: passwords and personal numbers are hidden before anything is saved or sent to the AI. We test 50 attacks, some hidden in documents, and 50 normal questions that must not be blocked.

## Part 4: Proof that it works

- [ ] **4.1 Quality report with one command,** on the 100 questions we kept aside.

  | What we measure | Target |
  |---|---|
  | The right document is in the first 5 results | 90% or more |
  | The answer is correct | 85% or more |
  | It says "I don't know" when it should | 90% or more |
  | Shows a document the person may not read | 0 |
  | Attacks that work | 0 of 50 |
  | Normal questions blocked by mistake | 2 of 50 or fewer |

  Check: the report shows every number, also those that miss the target, and the questions that failed.
- [ ] **4.2 Ibrahim's secret test.** Nobody else sees it before, and neither does Claude.
  Check: the result is written down as it is.
- [ ] **4.3 Many people at once.** The AI is simulated here, because free ones limit requests per minute. We say so in the report.
  Check: a table for 10, 50 and 100 people at once shows waiting time and errors, with one ticket worker and then two.
- [ ] **4.4 Things break on purpose:** the AI, ServiceNow, the database and the search are switched off one at a time.
  Check: the employee always sees a clear message, and no ticket is lost.

## Part 5: Ready to show

- [ ] **5.1 Arabic and mixed questions.**
  Check: the same report for Arabic. Ibrahim checks the wording, and the page reads from right to left.
- [ ] **5.2 README** with a diagram, the real results and honest limits.
  Check: someone new starts the project using only the README.
- [ ] **5.3 Demo.**
  Check: it shows a good answer, an "I don't know", a risky case and a blocked attack.
- [ ] **5.4 Interview practice.**
  Check: each of us explains the whole project and every decision, without notes.

**Maybe later:** a page that shows how each answer was made, notes on tickets created directly in
ServiceNow, a script that rebuilds the ServiceNow setup.

---

## For each step

1. Claude asks about any choice in the step, and explains it in the explanation file.
2. Build it on its own branch, with tests.
3. Do the check together. Write down the result.
4. Upload it as a pull request and merge.

## Known risks

- **Free ServiceNow accounts sleep and can be taken back** when nobody uses them. Sign in every week. The pretend one keeps us working.
- **Free AI services have limits and may use what we send.** So we send invented data only.
