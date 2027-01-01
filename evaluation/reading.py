"""Compares every file we read with its original text, and shows example pieces.

It needs Tesseract, so it runs inside Docker. The README has the command."""

import json
import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from helpdesk.reader import one_line, read
from helpdesk.splitter import Piece, split, words
from kb_builder.articles import Article, all_articles

KB = Path("data/kb")
PAGE = Path("docs/READING_REPORT.md")
# One piece of each of these documents goes into the report.
EXAMPLES = {"IT-0305": 0, "NT-4102": 0, "DRV-0504": 0, "MER-1104": 0, "FIN-0902": 0, "IT-0312": 0,
            "WH-0608": 0, "WH-0604": 0, "HB-WH": 2, "HB-IT": 9}  # fmt: skip
NAMES = {"html": "Web page", "docx": "Word", "pdf": "PDF", "scan": "Scanned page"}


def original_lines(a: Article) -> list[str]:
    """What a perfect reader returns. Hidden comments and table lines are no text."""
    lines = []
    for line in a.body.splitlines():
        line = line.replace("**", "").strip()
        if not line or line.startswith("<!--") or re.fullmatch(r"[|\-]+", line):
            continue
        if line.startswith("|"):
            line = " | ".join(cell.strip() for cell in line.strip("|").split("|"))
        lines.append(one_line(re.sub(r"^#+ ", "", line)))
    return lines


def tokens(text: str) -> list[str]:
    return re.findall(r"[\w%°]+(?:[.,:'’@/-]\w+)*", text)


def compare(expected: str, found: str) -> tuple[int, list[str], list[str]]:
    """Words in the right order, the lost ones, and the ones that should not be there."""
    a, b = tokens(expected), tokens(found)
    lost, extra, same = [], [], 0
    for kind, i, j, k, n in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if kind == "equal":
            same += j - i
        else:
            lost += a[i:j]
            extra += b[k:n]
    return same, lost, extra


def body(text: str) -> str:
    """Without the title and the line with number and owner: the document list has both."""
    lines = text.splitlines()
    facts = next(i for i, line in enumerate(lines) if "Version:" in line)
    return "\n".join(lines[facts + 1 :])


def measure(kinds: tuple[str, ...] = tuple(NAMES)) -> tuple[dict, list, dict[str, list[Piece]]]:
    manifest = [json.loads(x) for x in (KB / "manifest.jsonl").read_text("utf-8").splitlines()]
    paths = {m["doc_id"]: KB / m["path"] for m in manifest}
    totals = {kind: Counter() for kind in kinds}
    mistakes, pieces = [], {}
    for a in (a for a in all_articles() if a.format in kinds):
        text = read(paths[a.doc_id])
        expected = original_lines(a)
        same, lost, extra = compare("\n".join(expected), body(text))
        pieces[a.doc_id] = split(a.title, text)
        after_split = " ".join([a.title, *(p.text for p in pieces[a.doc_id])])
        found = {re.sub(r"^#+ ", "", line) for line in text.splitlines()}
        rows = [line for line in expected if " | " in line]
        totals[a.format].update(
            files=1,
            words=same + len(lost),
            lost=len(lost),
            extra=len(extra),
            rows=len(rows),
            right_rows=sum(row in found for row in rows),
            lost_by_split=(Counter(tokens(text)) - Counter(tokens(after_split))).total(),
        )
        if lost or extra:
            mistakes.append((a.doc_id, lost, extra))
    return totals, mistakes, pieces


def page(totals: dict, mistakes: list, pieces: dict[str, list[Piece]]) -> str:
    sizes = [words(p.text) for found in pieces.values() for p in found]
    lines = [
        "# How well we read the documents",
        "",
        "Created by `evaluation/reading.py`. The README has the command.",
        "",
        "We compare every file with the original text we made it from.",
        "",
        "| Type | Files | Words | Lost or wrong | Extra | Table rows still right |",
        "|---|---|---|---|---|---|",
    ]
    for kind, t in totals.items():
        lines.append(
            f"| {NAMES[kind]} | {t['files']} | {t['words']:,} | {t['lost']} | {t['extra']} | "
            f"{t['right_rows']} of {t['rows']} |"
        )
    lines += ["", "**Every mistake:**", ""]
    lines += [f"- {n}: `{' '.join(a)}` became `{' '.join(b)}`" for n, a, b in mistakes]
    lost = sum(t["lost_by_split"] for t in totals.values())
    lines += [
        "",
        f"**Pieces:** {len(sizes)} from {len(pieces)} documents. The longest has {max(sizes)} "
        f"words. Words lost by splitting: {lost}.",
        "",
        "Weak point: our scanned pages are clean. A bad photo or handwriting gives more errors.",
        "",
        "## Ten pieces to check",
        "",
        "Do the steps stay together? Is each table row complete? Is anything missing?",
    ]
    for number, position in EXAMPLES.items():
        doc_id, found = next((k, v) for k, v in pieces.items() if k.startswith(f"{number}_"))
        kind = NAMES[next(a.format for a in all_articles() if a.doc_id == doc_id)]
        piece = found[position]
        lines += ["", f"### {doc_id}, piece {position + 1} of {len(found)} ({kind})", ""]
        lines += ["```text", piece.title, "", piece.text, "```"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = page(*measure())
    PAGE.write_text(result, encoding="utf-8", newline="\n")
    print(result.split("## Ten pieces")[0])
