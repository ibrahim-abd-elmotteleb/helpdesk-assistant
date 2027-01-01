"""Reads web pages, Word files, PDFs and scanned pages into one simple text format:
"# Heading" ("##" is one level lower), "1. step", "- point", "cell | cell", and plain paragraphs."""

import re
import subprocess
from collections import Counter
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

import pypdf
from docx import Document
from docx.table import Table
from PIL import Image

OCR_SECONDS = 60
LIST_ITEM = re.compile(r"(\d+[.)]|-) ")
PAGE_NUMBER = re.compile(r"^(.*\bpage )?\d+( (of|/) \d+)?$", re.I)


def read(path: Path) -> str:
    readers = {".html": read_html, ".docx": read_docx, ".pdf": read_pdf}
    if path.suffix.lower() not in readers:
        raise ValueError(f"Cannot read this type of file: {path.name}")
    return readers[path.suffix.lower()](path)


def one_line(text: str) -> str:
    return " ".join(text.split())


class WebPage(HTMLParser):
    """Keeps the text of the page. Menus, footers, code and hidden comments are left out."""

    SKIP = {"head", "nav", "footer", "script", "style"}
    BLOCKS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self) -> None:
        super().__init__()
        self.lines: list[str] = []
        self.text = ""
        self.cells: list[str] = []
        self.lists: list[int | None] = []  # The next number, or None for a list with points
        self.skipping = 0
        self.inside = 0  # Above 0 in a list item or a table cell

    def end_line(self, prefix: str = "") -> None:
        if text := one_line(self.text):
            self.lines.append(prefix + text)
        self.text = ""

    def end_item(self) -> None:
        number = self.lists[-1] if self.lists else None
        self.end_line("- " if number is None else f"{number}. ")

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in self.SKIP:
            self.skipping += 1
        elif tag in ("ol", "ul"):
            if self.lists:  # A list inside a list: the outer step comes first
                self.end_item()
            self.lists.append(int(dict(attrs).get("start") or 1) if tag == "ol" else None)
        elif tag in ("li", "tr") or (tag in self.BLOCKS and not self.inside):
            self.end_line()
        elif tag in self.BLOCKS or tag == "br":
            self.text += " "
        if tag in ("li", "td", "th"):
            self.inside += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("li", "td", "th"):
            self.inside -= 1
        if tag in self.SKIP:
            self.skipping -= 1
        elif tag in ("ol", "ul") and self.lists:
            self.lists.pop()
        elif tag in ("td", "th"):
            self.cells.append(one_line(self.text))
            self.text = ""
        elif tag == "tr":
            self.lines.append(" | ".join(self.cells))
            self.cells = []
        elif tag == "li":
            self.end_item()
            if self.lists and self.lists[-1] is not None:
                self.lists[-1] += 1
        elif tag in self.BLOCKS and not self.inside:
            heading = re.fullmatch(r"h([1-6])", tag)
            self.end_line("#" * int(heading[1]) + " " if heading else "")

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.text += data


def read_html(path: Path) -> str:
    page = WebPage()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    page.end_line()
    return "\n".join(page.lines)


def read_docx(path: Path) -> str:
    lines: list[str] = []
    number = 0
    for part in Document(str(path)).iter_inner_content():
        if isinstance(part, Table):
            lines += [" | ".join(one_line(c.text) for c in row.cells) for row in part.rows]
            continue
        text, style = one_line(part.text), part.style.name if part.style else ""
        number = number + 1 if style.startswith("List Number") else 0
        if not text:
            continue
        if style == "Title":
            text = f"# {text}"
        elif heading := re.fullmatch(r"Heading (\d)", style):
            text = "#" * (int(heading[1]) + 1) + f" {text}"
        elif number:
            text = f"{number}. {text}"
        elif style.startswith("List"):
            text = f"- {text}"
        lines.append(text)
    return "\n".join(lines)


def read_pdf(path: Path) -> str:
    pages = pypdf.PdfReader(path).pages
    sizes: Counter[float] = Counter()  # How many letters each font size has
    size_of: dict[str, float] = {}

    def remember(text: str, cm: list, tm: list, _font: dict | None, size: float) -> None:
        if text := one_line(text):
            size = round(size * abs(tm[3] * cm[3]), 1)
            sizes[size] += len(text)
            size_of[text] = size

    layouts: list[list[str]] = []
    for page in pages:
        if page.extract_text(visitor_text=remember).strip():
            text = page.extract_text(extraction_mode="layout")
        else:
            text = "\n".join(read_picture(image.data) for image in page.images)
        text = re.sub("[•\x7f\uf0b7]", "- ", text)
        layouts.append([line.rstrip() for line in text.splitlines()])

    normal = sizes.most_common(1)[0][0] if sizes else 0
    bigger = sorted((s for s in sizes if s > normal * 1.1), reverse=True)
    levels = {text: bigger.index(s) + 1 for text, s in size_of.items() if s in bigger}
    return join_lines(without_margins(layouts), levels)


def read_picture(image: bytes) -> str:
    """Tesseract reads the letters in a picture (OCR). It is part of our Docker image."""
    return subprocess.run(
        ["tesseract", "-", "-", "-l", "eng"],  # noqa: S607
        input=as_png(image),
        capture_output=True,
        check=True,
        timeout=OCR_SECONDS,
    ).stdout.decode("utf-8")


def as_png(image: bytes) -> bytes:
    out = BytesIO()
    Image.open(BytesIO(image)).convert("L").save(out, "PNG")
    return out.getvalue()


def without_margins(pages: list[list[str]]) -> list[str]:
    """Removes page numbers, and a first or last line that is on most of the pages."""

    def same(line: str) -> str:
        return re.sub(r"\d+", "0", one_line(line))

    edges: Counter[str] = Counter()
    for page in pages:
        filled = [line for line in page if line.strip()]
        edges.update({same(line) for line in filled[:1] + filled[-1:]})
    kept: list[str] = []
    for page in pages:
        filled = [i for i, line in enumerate(page) if line.strip()]
        remove = {
            i
            for i in filled[:1] + filled[-1:]
            if PAGE_NUMBER.match(one_line(page[i])) or edges[same(page[i])] > max(1, len(pages) / 2)
        }
        kept += [line for i, line in enumerate(page) if i not in remove] + [""]
    return kept


def join_lines(lines: list[str], levels: dict[str, int]) -> str:
    """Turns the lines of a page back into headings, table rows and whole paragraphs."""
    widest = max((len(line) for line in lines), default=0)
    out: list[str] = []
    table: list[list[str]] = []
    starts: list[int] = []  # Where each column of the table begins
    may_continue = full = False

    def close_table() -> None:
        out.extend(" | ".join(row) for row in table)
        table.clear()

    for line in lines:
        text = one_line(line)
        cells = [(m.start(), one_line(m[0])) for m in re.finditer(r"\S+(?: {1,2}\S+)*", line)]
        if not text:
            may_continue = full = False
        elif text in levels:
            close_table()
            out.append("#" * levels[text] + f" {text}")
            may_continue = full = False
        elif table and cells[0][0] > starts[0] + 2:  # The rest of a cell with two lines
            for start, cell in cells:
                column = min(range(len(starts)), key=lambda i: abs(starts[i] - start))
                table[-1][column] = f"{table[-1][column]} {cell}".strip()
        elif len(cells) > 1 and not LIST_ITEM.match(text):
            row = [cell for _, cell in cells]
            if table and len(row) != len(table[0]):
                close_table()
            if not table:
                starts = [start for start, _ in cells]
            if not table or row != table[0]:  # The heading repeats on the next page
                table.append(row)
            may_continue = full = False
        else:
            close_table()
            goes_on = may_continue or (full and text[0].islower())
            if goes_on and not LIST_ITEM.match(text):
                out[-1] += f" {text}"
            else:
                out.append(text)
            full = len(line) > widest * 0.7  # A full line goes on, a short one has ended
            may_continue = full and " | " not in text and text[-1] not in ".:!?"
    close_table()
    return "\n".join(out)
