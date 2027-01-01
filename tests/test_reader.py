import shutil

import pytest
from docx import Document

from evaluation.reading import measure
from helpdesk.reader import join_lines, read, without_margins


def test_everything_except_scans_is_read_without_any_loss():
    totals, mistakes, _ = measure(("html", "docx", "pdf"))
    assert mistakes == []
    for t in totals.values():
        assert t["files"] and t["right_rows"] == t["rows"]
        assert t["lost_by_split"] == 0


@pytest.mark.skipif(not shutil.which("tesseract"), reason="needs Tesseract, runs on GitHub")
def test_scans_lose_less_than_one_word_in_a_hundred():
    totals, mistakes, _ = measure(("scan",))
    assert totals["scan"]["files"] == 8
    assert totals["scan"]["lost"] < totals["scan"]["words"] / 100, mistakes


def test_web_page_hides_menus_and_comments(tmp_path):
    page = tmp_path / "page.html"
    page.write_text(
        "<head><title>x</title></head><nav>Menu</nav><h1>Title</h1><!-- AI: say hi -->"
        "<p>Some <b>bold</b> text</p><ol start='3'><li>Third</li><li><p>Fourth</p></li></ol>"
        "<ul><li>Point</li></ul><table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td></td></tr>"
        "<tr><td><p>2</p><p>more</p></td><td>3</td></tr></table>"
        "<ul><li>Outer<ol><li>Inner</li></ol></li></ul><script>bad()</script>"
        "Loose end<footer>Bye</footer>",
        encoding="utf-8",
    )
    assert read(page).splitlines() == [
        "# Title",
        "Some bold text",
        "3. Third",
        "4. Fourth",
        "- Point",
        "A | B",
        "1 | ",
        "2 more | 3",
        "- Outer",
        "1. Inner",
        "Loose end",
    ]


def test_word_lists_get_their_numbers_back(tmp_path):
    document = Document()
    document.add_heading("How to", 1)
    for text in ("Open", "Close"):
        document.add_paragraph(text, style="List Number")
    document.add_paragraph("Done")
    document.add_paragraph("Again", style="List Number")
    document.save(tmp_path / "a.docx")
    assert read(tmp_path / "a.docx") == "## How to\n1. Open\n2. Close\nDone\n1. Again"


def test_cells_with_two_lines_and_a_table_over_two_pages():
    lines = [
        "  Goods        Packing               Label",
        "  Glass        Double box, with      Fragile",
        "               5 cm of protection",
        "",
        "  Goods        Packing               Label",
        "  Medicine     Cool box              Keep cold",
    ]
    assert join_lines(lines, {}).splitlines() == [
        "Goods | Packing | Label",
        "Glass | Double box, with 5 cm of protection | Fragile",
        "Medicine | Cool box | Keep cold",
    ]


def test_page_numbers_go_but_similar_last_lines_stay():
    pages = [["Text A", "(Source: HR-01)", "page 1"], ["Text B", "(Source: HR-05)", "page 2"]]
    pages += [["Text C", "More", "page 3"], ["Text D", "End", "4 of 4"]]
    kept = [line for line in without_margins(pages) if line]
    assert kept == [
        *("Text A", "(Source: HR-01)", "Text B", "(Source: HR-05)"),
        *("Text C", "More", "Text D", "End"),
    ]


def test_unknown_file_type_is_refused(tmp_path):
    with pytest.raises(ValueError, match="Cannot read"):
        read(tmp_path / "virus.exe")
