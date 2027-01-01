"""Opens every created file and checks that its text survived."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

docx = pytest.importorskip("docx", reason="run with: uv run --isolated --group kb pytest")
pypdf = pytest.importorskip("pypdf")

from kb_builder.articles import RESTRICTED, all_articles  # noqa: E402

ROOT = Path("data/kb")
MANIFEST = [
    json.loads(x) for x in (ROOT / "manifest.jsonl").read_text(encoding="utf-8").splitlines()
]


def read(path: Path) -> str:
    if path.suffix == ".html":
        parts: list[str] = []
        parser = HTMLParser()
        parser.handle_data = parts.append
        parser.handle_comment = parts.append
        parser.feed(path.read_text(encoding="utf-8"))
        return " ".join(parts)
    if path.suffix == ".docx":
        document = docx.Document(path)
        cells = [c.text for t in document.tables for r in t.rows for c in r.cells]
        return " ".join([*(p.text for p in document.paragraphs), *cells])
    return " ".join(page.extract_text() for page in pypdf.PdfReader(path).pages)


def words(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))


def test_files_and_manifest_match():
    listed = {m["path"] for m in MANIFEST}
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "documents").rglob("*.*")}
    assert listed == on_disk
    assert len(listed) == len(MANIFEST)


def test_every_file_contains_its_text():
    paths = {m["doc_id"]: ROOT / m["path"] for m in MANIFEST}
    for article in all_articles():
        found = words(read(paths[article.doc_id]))
        if article.format == "scan":
            assert not found, f"{article.doc_id} should be a picture only"
        else:
            # Web pages do not store the numbers of a list. The browser adds them.
            expected = words(re.sub(r"^\d+\. ", "", article.body, flags=re.M))
            assert not expected - found, (article.doc_id, expected - found)


def test_handbooks_have_no_restricted_chapters():
    closed = {a.number for a in all_articles() if RESTRICTED & set(a.access)}
    for article in all_articles():
        if article.number.startswith("HB-"):
            assert not closed & set(re.findall(r"\(Source: (.+?)\)", article.body))


def test_manifest_does_not_reveal_traps():
    assert all("trap" not in m for m in MANIFEST)
