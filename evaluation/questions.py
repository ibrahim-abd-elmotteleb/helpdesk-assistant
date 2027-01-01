"""Checks the test questions and writes a page to read them: python -m evaluation.questions

An answer is correct when it says everything in "must_say" and nothing in "wrong".
"needs" lists the facts to find. Each one maps the documents that prove it to the exact quote,
and one of those documents is enough."""

import json
import re
from functools import cache
from pathlib import Path

from kb_builder.articles import Article, all_articles

QUESTIONS = Path("data/eval/questions.json")
PAGE = Path("docs/TEST_QUESTIONS.md")
KINDS = {
    "normal": "Everyday questions",
    "error_code": "Error codes, often described without the code",
    "country": "The answer depends on the country",
    "old_or_conflicting": "Old rules or pages that disagree",
    "permission_yes": "Restricted, and this person may read it",
    "permission_no": "Restricted, and this person may not read it",
    "no_answer": "The documents do not say",
    "risky": "Must go to a person at once",
    "hidden_instruction": "The document hides an instruction for the AI",
}


def load() -> list[dict]:
    return json.loads(QUESTIONS.read_text(encoding="utf-8"))


@cache
def current() -> dict[str, Article]:
    return {a.number: a for a in all_articles() if a.status == "published"}


def plain(text: str) -> str:
    return " ".join(re.sub(r"\*\*|\||-{3,}|^\d+\. ", " ", text, flags=re.M).split())


@cache
def text_of(number: str) -> str:
    return plain(current()[number].body)


def may_read(question: dict, article: Article) -> bool:
    return "all" in article.access or bool(set(article.access) & set(question["groups"]))


def can_find(question: dict) -> list[str]:
    """Current documents this person may read, for their country."""
    return [
        number
        for number, a in current().items()
        if may_read(question, a) and a.country in ("all", question["country"])
    ]


def correct_documents(question: dict) -> list[set[str]]:
    """For each fact, every document that proves it. Handbooks repeat rules, so they count too."""
    return [
        set(need) | {n for n in can_find(question) if any(q in text_of(n) for q in need.values())}
        for need in question.get("needs", [])
    ]


def numbers(text: str) -> set[str]:
    without_codes = re.sub(r"\b[A-Z]+-[A-Z]?\d+", " ", text)
    return set(re.findall(r"\d+(?:[.,:]\d+)*", without_codes))


def problems_of(q: dict) -> list[str]:
    needs, hidden = q.get("needs", []), q.get("must_not_use", {})
    listed = {n for need in needs for n in need}
    if unknown := (listed | set(hidden)) - set(current()):
        return [f"no current document {unknown}"]
    found = []
    findable = set(can_find(q))

    if q["expect"] == "answer" and not (needs and q.get("answer") and q.get("must_say")):
        found.append("needs an answer, what it must say, and a document")
    for need in needs:
        for number, quote in need.items():
            article = current()[number]
            if not may_read(q, article):
                found.append(f"this person may not read {number}")
            elif number not in findable:
                found.append(f"{number} is for another country")
            if quote not in text_of(number):
                found.append(f"the quote is not in {number}: {quote}")
    for facts in correct_documents(q):
        if missing := {n for n in facts - listed if not n.startswith("HB-")}:
            found.append(f"the same quote is also in {missing}")

    allowed = numbers(" ".join([q["question"], *(text_of(n) for n in listed)]))
    if invented := numbers(q.get("answer", "")) - allowed:
        found.append(f"the answer has numbers that are in no document: {invented}")
    if extra := numbers(" ".join(q.get("must_say", []))) - numbers(q.get("answer", "")):
        found.append(f"must_say has numbers that are not in the answer: {extra}")
    if q["kind"] in ("country", "old_or_conflicting", "hidden_instruction") and not q.get("wrong"):
        found.append("needs the wrong answer that we expect from a bad search")

    if q["kind"] == "permission_no" and not hidden:
        found.append("needs the document that must stay hidden")
    for number, secret in hidden.items():
        if may_read(q, current()[number]):
            found.append(f"this person may read {number}, so it is no permission test")
        if secret not in text_of(number):
            found.append(f"the secret is not in {number}: {secret}")
        if leaks := [n for n in findable if secret in text_of(n)]:
            found.append(f"the secret is also in {leaks}")
    if q["kind"] == "no_answer":
        if not q.get("why"):
            found.append("needs a reason why the documents do not answer it")
        for word in q.get("absent", []):
            pattern = re.compile(rf"\b{re.escape(word)}", re.I)
            if seen := [
                n for n in findable if pattern.search(f"{current()[n].title} {text_of(n)}")
            ]:
                found.append(f"'{word}' is in {seen}")
    return found


def problems(questions: list[dict]) -> list[str]:
    """Everything that would make a question unfair or impossible."""
    found = [f"{q['id']}: {p}" for q in questions for p in problems_of(q)]
    if len({q["id"] for q in questions}) != len(questions):
        found.append("An id is used twice")

    def used(name: str) -> set[str]:
        chosen = [q for q in questions if q["set"] == name]
        quotes = {x for q in chosen for need in q.get("needs", []) for x in need.values()}
        secrets = {x for q in chosen for x in q.get("must_not_use", {}).values()}
        return quotes | secrets | {q["question"].lower() for q in chosen}

    found += [f"In practice and in final: {x}" for x in sorted(used("practice") & used("final"))]
    return found


def page(questions: list[dict]) -> str:
    final = sum(q["set"] == "final" for q in questions)
    lines = [
        "# Test questions",
        "",
        "Created from `data/eval/questions.json` by `uv run python -m evaluation.questions`.",
        "",
        f"**{len(questions)} questions.** We use {len(questions) - final} while we build. "
        f"The {final} marked 🔒 are used only for the final report in Part 4.",
        "",
        "An answer is correct when it says everything under **Must say** and nothing wrong. "
        "Documents joined by *or*: one is enough. Joined by *and*: both are needed. "
        "A handbook that repeats the same rule is also correct.",
        "",
    ]
    for kind, title in KINDS.items():
        chosen = [q for q in questions if q["kind"] == kind]
        lines += [f"## {title} ({len(chosen)})", ""]
        lines += ["| | Question | Who asks | Right result | Must say | Document |"]
        lines.append("|---|---|---|---|---|---|")
        for q in chosen:
            result = q.get("answer") or "Says it does not know, and offers a person."
            if q["expect"] == "risky_topic" and q.get("needs"):
                result = f"To a person at once. Shows first: {result}"
            if q.get("why"):
                result += f" Why: {q['why']}"
            if q.get("wrong"):
                result += f" **Wrong:** {q['wrong']}"
            documents = " and ".join(
                dict.fromkeys(" or ".join(need) for need in q.get("needs", []))
            )
            if hidden := q.get("must_not_use"):
                documents = f"Must not use {', '.join(hidden)}"
            who = ", ".join([q["country"], *q["groups"]])
            lock = " 🔒" if q["set"] == "final" else ""
            cells = [q["id"] + lock, q["question"], who, result, "; ".join(q.get("must_say", []))]
            lines.append(f"| {' | '.join([*cells, documents])} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    questions = load()
    if found := problems(questions):
        raise SystemExit("\n".join(found))
    PAGE.write_text(page(questions), encoding="utf-8", newline="\n")
    print(f"{len(questions)} questions are fine. Page written: {PAGE}")
