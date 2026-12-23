"""Writes one article as a web page, PDF, Word file or scanned PDF."""

import html
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from kb_builder.articles import Article

Block = tuple[str, object]


def blocks(text: str) -> list[Block]:
    """Splits our small text format into headings, lists, tables and paragraphs."""
    found: list[Block] = []
    for line in filter(None, (x.strip() for x in text.splitlines())):
        if line.startswith("## "):
            found.append(("heading", line[3:]))
            continue
        if line.startswith("|"):
            kind, value = "table", [c.strip() for c in line.strip("|").split("|")]
            if set("".join(value)) <= {"-"}:
                continue
        elif match := re.match(r"(\d+)\. (.*)", line):
            kind, value = "numbers", (int(match[1]), match[2])
        elif line.startswith("- "):
            kind, value = "bullets", line[2:]
        else:
            found.append(("text", line))
            continue
        if found and found[-1][0] == kind:
            found[-1][1].append(value)
        else:
            found.append((kind, [value]))
    return found


def facts(a: Article) -> str:
    audience = "All employees" if a.level == "everyone" else ", ".join(a.access)
    return (
        f"Number: {a.number} | Version: {a.version} | Updated: {a.updated:%d %B %Y} | "
        f"Owner: {a.department} | For: {audience}"
    )


def bold(text: str, tag: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", rf"<{tag}>\1</{tag}>", text)


def plain(text: str) -> str:
    return text.replace("**", "")


def write_html(a: Article, path: Path) -> None:
    def inline(text: str) -> str:
        return bold(html.escape(text, quote=False), "strong")

    out = []
    for kind, value in blocks(a.body):
        if kind == "heading":
            out.append(f"<h2>{inline(value)}</h2>")
        elif kind == "text":
            out.append(value if value.startswith("<!--") else f"<p>{inline(value)}</p>")
        elif kind == "table":
            lines = [
                "<tr>" + "".join(f"<{t}>{inline(c)}</{t}>" for c in row) + "</tr>"
                for t, row in zip(["th"] + ["td"] * len(value), value, strict=False)
            ]
            out.append("<table>" + "".join(lines) + "</table>")
        elif kind == "numbers":
            items = "".join(f"<li>{inline(x)}</li>" for _, x in value)
            out.append(f'<ol start="{value[0][0]}">{items}</ol>')
        else:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in value) + "</ul>")
    direction = "rtl" if a.language == "ar" else "ltr"
    # The menu and footer are on purpose: real wiki pages have them, and search must ignore them.
    path.write_text(
        f"""<!doctype html>
<html lang="{a.language}" dir="{direction}">
<head><meta charset="utf-8"><title>{html.escape(a.title)} - Nilway Knowledge</title></head>
<body>
<nav>Home | My tickets | Knowledge | Status | Search</nav>
<main>
<h1>{html.escape(a.title)}</h1>
<p class="facts">{html.escape(facts(a))}</p>
{chr(10).join(out)}
</main>
<footer>Was this page helpful? Yes / No. Nilway Express internal knowledge base.</footer>
</body>
</html>
""",
        encoding="utf-8",
        newline="\n",
    )


def write_docx(a: Article, path: Path) -> None:
    doc = Document()
    doc.core_properties.title = a.title
    doc.core_properties.author = a.department
    doc.add_heading(a.title, 0)
    doc.add_paragraph(facts(a))
    for kind, value in blocks(a.body):
        if kind == "heading":
            doc.add_heading(value, 1)
        elif kind == "text":
            doc.add_paragraph(plain(value))
        elif kind == "table":
            table = doc.add_table(rows=0, cols=len(value[0]), style="Table Grid")
            for row in value:
                for cell, text in zip(table.add_row().cells, row, strict=True):
                    cell.text = plain(text)
        elif kind == "numbers":  # Typed numbers, so that lists continue after a table.
            for number, text in value:
                doc.add_paragraph(f"{number}. {plain(text)}")
        else:
            for text in value:
                doc.add_paragraph(plain(text), style="List Bullet")
    doc.save(path)


def write_pdf(a: Article, path: Path) -> None:
    style = getSampleStyleSheet()

    def p(text: str, name: str = "BodyText") -> Paragraph:
        return Paragraph(bold(escape(text), "b"), style[name])

    story = [p(a.title, "Title"), p(facts(a), "Italic"), Spacer(1, 12)]
    for kind, value in blocks(a.body):
        if kind == "heading":
            story.append(p(value, "Heading2"))
        elif kind == "text":
            story.append(p(value))
        elif kind == "table":
            table = Table([[p(c) for c in row] for row in value], hAlign="LEFT", repeatRows=1)
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))  # fmt: skip
            story += [table, Spacer(1, 8)]
        elif kind == "numbers":
            story += [p(f"{number}. {text}") for number, text in value]
        else:
            story += [p(f"• {text}") for text in value]

    def footer(canvas, doc) -> None:
        canvas.setFont("Helvetica", 8)
        canvas.drawString(56, 30, f"Nilway Express - {a.number} - page {doc.page}")

    SimpleDocTemplate(
        str(path), pagesize=A4, title=a.title, author=a.department, invariant=1,
        leftMargin=56, rightMargin=56,
    ).build(story, onFirstPage=footer, onLaterPages=footer)  # fmt: skip


def write_scan(a: Article, path: Path) -> None:
    """Draws the text as a slightly crooked, noisy picture, like an office scanner."""
    lines: list[tuple[str, int]] = [(a.title, 34), (facts(a), 17)]
    for kind, value in blocks(a.body):
        if kind == "heading":
            lines.append((value, 28))
        elif kind == "text":
            lines.append((plain(value), 22))
        elif kind == "table":
            lines += [("   |   ".join(plain(c) for c in row), 22) for row in value]
        elif kind == "numbers":
            lines += [(f"{number}. {plain(text)}", 22) for number, text in value]
        else:
            lines += [(f"- {plain(text)}", 22) for text in value]

    page = Image.new("L", (1240, 1754), 250)
    draw = ImageDraw.Draw(page)
    y = 110
    for text, size in lines:
        font = ImageFont.load_default(size)
        line = ""
        for word in [*text.split(" "), None]:
            if word is None or draw.textlength(f"{line} {word}", font) > 1000:
                draw.text((120, y), line.strip(), 30, font)
                y += int(size * 1.5)
                line = word or ""
            else:
                line += f" {word}"
        y += 8
    if y > 1700:
        raise ValueError(f"{a.number} does not fit on one scanned page")
    randomizer = random.Random(a.number)  # noqa: S311
    for _ in range(2500):
        draw.point((randomizer.randrange(1240), randomizer.randrange(1754)), 150)
    page.rotate(randomizer.uniform(-1.2, 1.2), fillcolor=250).save(path, "PDF", resolution=150)


WRITERS = {
    "html": (write_html, ".html"),
    "docx": (write_docx, ".docx"),
    "pdf": (write_pdf, ".pdf"),
    "scan": (write_scan, ".pdf"),
}
