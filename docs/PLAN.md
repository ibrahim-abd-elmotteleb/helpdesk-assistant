# Plan

An employee describes a problem. The AI searches the company's documents and answers with sources.
If that doesn't help, or the topic is risky, it opens a ticket in ServiceNow for a person.

We use free tools only, and there is no deadline.

## Who does what

- **Ibrahim:** search and AI answers
- **Partner:** chat page, tickets and safety
- **Together:** testing and the demo

The two halves meet in `src/helpdesk/contract.py`: a question goes in, an answer comes out.
Until the search works, the partner uses `src/helpdesk/pretend_answerer.py`.

## Steps

`[ ]` not done · `[?]` built, needs our check · `[x]` we checked it

**Start**
- [?] 1. Project runs in Docker
- [?] 2. Invented company and its 369 documents
- [?] 3. Ticket connector, with a pretend ServiceNow for testing
- [ ] 4. Agree on the contract (both)
- [ ] 5. Free ServiceNow account, then try the connector on it (both)

**Ibrahim**
- [ ] 6. About 100 test questions with the right answers
- [ ] 7. Search: compare 3 models and keep the best. People only find what they may read.
- [ ] 8. AI answers with sources, and "I don't know" when the documents don't say

**Partner**
- [ ] 9. Chat page with a simple login
- [ ] 10. "Not solved" and risky topics open a ticket. Two Celery workers, no lost or double tickets.
- [ ] 11. Safety: hide passwords and personal data, resist prompt injection

**Together**
- [ ] 12. Test it: answer quality, Ibrahim's secret questions, attacks, many users at once
- [ ] 13. Arabic and mixed questions
- [ ] 14. README with real results, a demo video, and interview practice

**Maybe later:** online demo, a page that shows how each answer was made, notes on tickets
created directly in ServiceNow, a script to rebuild the ServiceNow setup.

## How we work

1. Make a branch, build one step, open a pull request.
2. The other person looks at it. If the tests pass and we both agree, merge.

Before selling it: agree in writing on who owns what.
