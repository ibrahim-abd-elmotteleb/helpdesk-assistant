"""Reads the content files and returns every article as one list."""

import re
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path

from kb_builder.countries import NAMES, TOPICS, VALUES

CONTENT = Path(__file__).parent / "content"

# Folder and owner for each number prefix of the hand-written articles.
DEPARTMENTS = {
    "IT": "IT", "SEC": "IT Security", "DRV": "Drivers", "WH": "Warehouse", "OPS": "Operations",
    "FLT": "Fleet", "HR": "HR", "FIN": "Finance", "CS": "Customer Service",
    "MER": "Merchant Services", "LEG": "Legal", "FAC": "Facilities", "NEWS": "Communications",
    "NOTE": "Communications",
}  # fmt: skip
RESTRICTED = {"it-security", "hr-compensation", "executives", "managers", "sales-managers"}
FORMATS = {
    "policy": "pdf", "table": "pdf", "report": "pdf", "procedure": "docx", "faq": "docx",
    "memo": "docx", "form": "docx", "guide": "html", "news": "html", "note": "html",
}  # fmt: skip
# Paper documents that were scanned: a picture without text, so they need OCR.
SCANNED = {"SEC-0405", "WH-0608", "DRV-0507", "LEG-1201", "HR-0103", "HR-JO-06", "HR-EG-07",
           "WH-0604"}  # fmt: skip


@dataclass
class Article:
    number: str
    title: str
    type: str
    department: str
    updated: date
    body: str
    version: int = 1
    access: list[str] = field(default_factory=lambda: ["all"])
    country: str = "all"
    site: str | None = None
    system: str | None = None
    status: str = "published"
    trap: str | None = None

    @property
    def doc_id(self) -> str:
        return f"{self.number}_v{self.version}"

    @property
    def level(self) -> str:
        if "all" in self.access:
            return "everyone"
        return "restricted" if RESTRICTED & set(self.access) else "department"

    @property
    def language(self) -> str:
        return "ar" if len(re.findall(r"[\u0600-\u06ff]", self.body)) > 50 else "en"

    @property
    def format(self) -> str:
        if self.number in SCANNED and self.status == "published":
            return "scan"
        return "html" if self.language == "ar" else FORMATS[self.type]


def rows(name: str) -> list[list[str]]:
    lines = (CONTENT / name).read_text(encoding="utf-8").splitlines()
    return [[c.strip() for c in x.split(" | ")] for x in lines if x and not x.startswith("#")]


def core_articles() -> list[Article]:
    found: list[Article] = []
    for path in [*sorted(CONTENT.glob("core_*.txt")), CONTENT / "news_and_traps.txt"]:
        for block in re.split(r"^@@ ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
            head, *lines = block.strip().splitlines()
            number, title, kind, access, updated, version = head.split(" | ")
            options = [x[1:].split(" ", 1) for x in lines if x.startswith("%")]
            single = {key: value for key, value in options if key != "old"}
            article = Article(
                number, title, kind, DEPARTMENTS[number.split("-")[0]],
                date.fromisoformat(updated), "\n".join(x for x in lines if not x.startswith("%")),
                int(version), access.split(","), system=single.get("system"),
                trap=single.get("trap"),
            )  # fmt: skip
            found.append(article)
            if changes := [value for key, value in options if key == "old"]:
                found.append(old_version(article, changes))
    return found


def old_version(article: Article, changes: list[str]) -> Article:
    """The version before this one: same text, but with the values that were true then."""
    body = article.body
    for change in changes:
        now, before = change.split(" => ")
        if now not in body:
            raise ValueError(f"{article.number}: '{now}' is not in the text")
        body = body.replace(now, before)
    return replace(
        article, body=body, version=article.version - 1, status="retired",
        updated=article.updated - timedelta(days=390),
        trap="retired: " + "; ".join(f"was '{c.split(' => ')[1]}'" for c in changes),
    )  # fmt: skip


def error_articles() -> list[Article]:
    found: list[Article] = []
    for name in ("error_codes_1.txt", "error_codes_2.txt"):
        system = department = ""
        for line in (CONTENT / name).read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                system, _, department, _ = line[3:].split(" | ")
            elif line and not line.startswith("#"):
                code, title, seen, cause, steps, helper, note = line.split(" | ")
                numbered = "\n".join(f"{i}. {s}." for i, s in enumerate(steps.split(" ; "), 1))
                position = len(found)
                body = (
                    f"## What you see\n{seen}.\n## Why it happens\n{cause}.\n"
                    f"## What to do\n{numbered}\n## If it does not help\n{helper}.\n"
                    f"## Good to know\n{note}"
                )
                found.append(Article(
                    code, f"{code}: {title}", "guide", department,
                    date(2026, 1, 11) + timedelta(days=position * 37 % 330), body,
                    1 + position % 3, system=system,
                ))  # fmt: skip
    return found


def country_articles() -> list[Article]:
    return [
        Article(
            f"HR-{code}-{i:02d}", f"{title} in {NAMES[code]}", "policy", "HR",
            date(2026, 1, 4) + timedelta(days=i * 9),
            text.format(name=NAMES[code], **VALUES[code]), 2, country=code,
        )
        for code in NAMES for i, (title, text) in enumerate(TOPICS, 1)
    ]  # fmt: skip


def site_articles() -> list[Article]:
    found = []
    for i, row in enumerate(rows("sites.txt")):
        code, name, country, kind, area, hours, people, desk, meet, machines, note = row
        prayer = "Ground floor, next to reception" if kind == "Office" else "Next to the canteen"
        cash = f"{machines} CashPoint machines at the exit." if machines != "0" else (
            "There is no CashPoint machine. Drivers do not deposit here.")  # fmt: skip
        extra = {
            "Office": "Desks are free to choose. Book one in PeopleDesk, then Desk, one day before.",
            "Hub": "Yellow vest and closed shoes are needed in all halls. Walk only on green paths.",
            "Station": "Drivers enter from the side gate. Customers can collect parcels from 10:00 "
            "to 20:00 with their ID and the order number.",
        }[kind]
        body = f"""{name} is a Nilway {kind.lower()} with about {people} employees. Site code: {code}.
## Address and hours
{area}, {NAMES[country]}. {hours}.
## IT help on site
{desk}. For urgent problems call 1500.
## Emergency
**Assembly point:** {meet}. Safety line: 1999.
## Printers and Wi-Fi
Label printers start with {code}-LBL. Laptops use NW-STAFF, and scanners use NW-SCAN.
## Cash
{cash}
## Prayer rooms
{prayer}.
## Rules for this site
{extra}
## Special note
{note}"""
        found.append(Article(
            f"SITE-{code}", f"{name}: site information", "guide", "Facilities",
            date(2026, 2, 1) + timedelta(days=i * 11), body, 2, country=country, site=code,
        ))  # fmt: skip
    return found


def role_articles() -> list[Article]:
    found = []
    for i, (role, department, systems, extra, excluded) in enumerate(rows("roles.txt"), 1):
        table = "\n".join("| {} | {} |".format(*s.strip().split(":")) for s in systems.split(","))
        body = f"""Standard system access for the job **{role}**, from the first day.
## Standard access
| System | Level |
|---|---|
{table}
Email and basic training are included for jobs with a company account.
## Extra access
{extra}.
## Not included
{excluded}. If your work really needs it, your manager sends an access request with the reason.
## When you change jobs
Old access is removed after 14 days. Do not keep it "to help the old team"."""
        found.append(Article(
            f"ROLE-{i:02d}", f"Access guide: {role}", "guide", department,
            date(2026, 3, 2) + timedelta(days=i * 8), body, 2,
        ))  # fmt: skip
    return found


def handbook_articles(articles: list[Article]) -> list[Article]:
    """Long documents that repeat the current rules, as real handbooks do."""
    open_now = [a for a in articles if a.status == "published" and a.level == "everyone"]

    def handbook(number: str, title: str, department: str, chapters: list[Article], country="all"):
        parts = [f"This handbook has {len(chapters)} chapters. If a rule changes during the year, "
                 "the single policy page is always the newest."]  # fmt: skip
        for i, a in enumerate(chapters, 1):
            text = re.sub(r"^## (.*)$", r"**\1**", a.body, flags=re.M)
            parts.append(f"## Chapter {i}: {a.title}\n{text}\n(Source: {a.number})")
        return Article(number, title, "policy", department, date(2026, 11, 1), "\n".join(parts),
                       country=country)  # fmt: skip

    def chapters(*prefixes: str) -> list[Article]:
        return [a for a in open_now if a.number.startswith(prefixes) and not a.trap]

    general = ("HR-01", "SEC-0402", "SEC-0404", "FIN-0901", "FIN-0905")
    found = [
        handbook(f"HB-{c}", f"Employee handbook 2026: {name[0].upper()}{name[1:]}", "HR",
                 chapters(f"HR-{c}", *general), c)
        for c, name in NAMES.items()
    ]  # fmt: skip
    return [
        *found,
        handbook("HB-DRV", "Driver handbook 2026", "Drivers", chapters("DRV", "FIN-0902", "FLT")),
        handbook("HB-WH", "Warehouse and safety handbook 2026", "Warehouse", chapters("WH")),
        handbook("HB-IT", "IT and security handbook 2026", "IT", chapters("IT-03", "SEC")),
    ]


def all_articles() -> list[Article]:
    single = [
        *core_articles(), *error_articles(), *country_articles(), *site_articles(),
        *role_articles(),
    ]  # fmt: skip
    return [*single, *handbook_articles(single)]
