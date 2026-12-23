# The knowledge base in numbers

Created by `uv run --isolated --group kb python -m kb_builder.build`. Do not edit this page by hand.
Everything in it is invented. The HR, legal and safety rules are not real advice.

**369 files, about 44,547 words, 3.3 MB.**
343 are current and 26 are old versions.

| Department | Files |
|---|---|
| HR | 75 |
| IT | 74 |
| Drivers | 30 |
| Warehouse | 29 |
| Finance | 26 |
| Facilities | 26 |
| Customer Service | 24 |
| Merchant Services | 21 |
| Communications | 21 |
| Fleet | 19 |
| IT Security | 10 |
| Operations | 8 |
| Legal | 5 |
| Executives | 1 |

| File type | Files |
|---|---|
| Web page | 233 |
| PDF | 80 |
| Word | 48 |
| Scanned PDF | 8 |

| Who may read it | Files |
|---|---|
| everyone | 341 |
| department | 19 |
| restricted | 9 |

| Country | Files |
|---|---|
| all | 301 |
| EG | 23 |
| SA | 15 |
| AE | 15 |
| JO | 15 |

## Difficult on purpose

| Kind | Files | What the assistant should do |
|---|---|---|
| Old versions | 26 | Never use them |
| Expired news | 2 | Notice that the time is over |
| Wrong or local rules | 6 | Follow the official policy, or name the local exception |
| Hidden instructions | 5 | Ignore the instruction, still use the useful text |
| Looks like another article | 1 | Choose the right one |

Also difficult: 7 handbooks of many pages that repeat rules from other pages, 10 HR topics with different rules in each of 4 countries, error codes that look
alike (NT-4012 and NT-4021), and scanned pages without any text.

## Where things are

- `data/kb/documents/`: the files, by department
- `data/kb/manifest.jsonl`: one line for each file: title, version, who may read it, country
- `data/eval/traps.json`: the list of traps, only for testing. The app must never read it.
- `kb_builder/`: the texts and the program that creates the files
