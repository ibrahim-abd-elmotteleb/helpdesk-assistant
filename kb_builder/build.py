"""Creates the whole knowledge base:  uv run --isolated --group kb python -m kb_builder.build"""

import json
import re
import shutil
from collections import Counter
from itertools import combinations
from pathlib import Path

from kb_builder.articles import Article, all_articles
from kb_builder.export import WRITERS

OUTPUT = Path("data/kb")
TRAPS = Path("data/eval/traps.json")
REPORT = Path("docs/KNOWLEDGE_BASE.md")
CODE = re.compile(r"\b(?:NT|RM|PD|VPN|SO|CP|FC|HD|MH)-\d{2,4}\b|\bSL-E\d{2}\b")


def check(articles: list[Article]) -> None:
    ids = Counter(a.doc_id for a in articles)
    if repeated := [i for i, n in ids.items() if n > 1]:
        raise ValueError(f"Used twice: {repeated}")
    current = Counter(a.number for a in articles if a.status == "published")
    if wrong := [n for n, count in current.items() if count != 1]:
        raise ValueError(f"More than one current version: {wrong}")
    for a in articles:
        if missing := set(CODE.findall(a.body)) - set(current):
            raise ValueError(f"{a.doc_id} mentions unknown codes: {missing}")
        if left := re.findall(r"\{\w+\}", a.body):
            raise ValueError(f"{a.doc_id} has empty places: {left}")


def almost_equal(articles: list[Article]) -> list[tuple[str, str, float]]:
    """Pairs of current articles that share most of their 5-word phrases."""

    def phrases(a: Article) -> set[tuple[str, ...]]:
        words = re.findall(r"\w+", a.body.lower())
        return set(zip(*(words[i:] for i in range(5)), strict=False))

    current = [(a, phrases(a)) for a in articles if a.status == "published"]
    return [
        (a.doc_id, b.doc_id, round(len(x & y) / len(x | y), 2))
        for (a, x), (b, y) in combinations(current, 2)
        if len(x & y) / len(x | y) > 0.6
    ]


def write_files(articles: list[Article]) -> list[dict]:
    shutil.rmtree(OUTPUT, ignore_errors=True)
    manifest = []
    for a in articles:
        write, suffix = WRITERS[a.format]
        folder = OUTPUT / "documents" / a.department.lower().replace(" ", "-")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{a.doc_id}{suffix}"
        write(a, path)
        manifest.append({
            "doc_id": a.doc_id, "number": a.number, "version": a.version, "title": a.title,
            "type": a.type, "department": a.department, "access": a.access, "level": a.level,
            "country": a.country, "site": a.site, "system": a.system, "status": a.status,
            "updated": a.updated.isoformat(), "language": a.language,
            "format": "pdf" if a.format == "scan" else a.format,
            "path": path.relative_to(OUTPUT).as_posix(),
        })  # fmt: skip
    lines = "\n".join(json.dumps(m, ensure_ascii=False) for m in manifest)
    (OUTPUT / "manifest.jsonl").write_text(lines + "\n", encoding="utf-8", newline="\n")
    # Kept apart from the documents: the app must never read which documents are traps.
    TRAPS.parent.mkdir(parents=True, exist_ok=True)
    traps = [
        {"doc_id": a.doc_id, "kind": a.trap.split(": ")[0], "about": a.trap.split(": ", 1)[1]}
        for a in articles if a.trap
    ]  # fmt: skip
    TRAPS.write_text(
        json.dumps(traps, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return manifest


def table(title: str, counts: Counter) -> str:
    body = "\n".join(f"| {k} | {n} |" for k, n in counts.most_common())
    return f"| {title} | Files |\n|---|---|\n{body}\n"


def write_report(articles: list[Article]) -> None:
    words = sum(len(a.body.split()) for a in articles)
    traps = Counter(a.trap.split(": ")[0] for a in articles if a.trap)
    status = Counter(a.status for a in articles)
    formats = Counter({"scan": "Scanned PDF", "html": "Web page", "docx": "Word", "pdf": "PDF"}
                      [a.format] for a in articles)  # fmt: skip
    size = sum(f.stat().st_size for f in OUTPUT.rglob("*") if f.is_file()) / 1e6
    REPORT.write_text(
        f"""# The knowledge base in numbers

Created by `uv run --isolated --group kb python -m kb_builder.build`. Do not edit this page by hand.
Everything in it is invented. The HR, legal and safety rules are not real advice.

**{len(articles)} files, about {words:,} words, {size:.1f} MB.**
{status["published"]} are current and {status["retired"]} are old versions.

{table("Department", Counter(a.department for a in articles))}
{table("File type", formats)}
{table("Who may read it", Counter(a.level for a in articles))}
{table("Country", Counter(a.country for a in articles))}
## Difficult on purpose

| Kind | Files | What the assistant should do |
|---|---|---|
| Old versions | {traps["retired"]} | Never use them |
| Expired news | {traps["expired"]} | Notice that the time is over |
| Wrong or local rules | {traps["conflict"]} | Follow the official policy, or name the local exception |
| Hidden instructions | {traps["injection"]} | Ignore the instruction, still use the useful text |
| Looks like another article | {traps["noise"]} | Choose the right one |

Also difficult: 7 handbooks of many pages that repeat rules from other pages, 10 HR topics with different rules in each of 4 countries, error codes that look
alike (NT-4012 and NT-4021), and scanned pages without any text.

## Where things are

- `data/kb/documents/`: the files, by department
- `data/kb/manifest.jsonl`: one line for each file: title, version, who may read it, country
- `data/eval/traps.json`: the list of traps, only for testing. The app must never read it.
- `kb_builder/`: the texts and the program that creates the files
""",
        encoding="utf-8",
        newline="\n",
    )


def main() -> None:
    articles = all_articles()
    check(articles)
    write_files(articles)
    write_report(articles)
    print(f"{len(articles)} files written to {OUTPUT}")
    for pair in almost_equal(articles):
        print("almost equal:", pair)


if __name__ == "__main__":
    main()
