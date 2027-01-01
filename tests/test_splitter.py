from helpdesk.splitter import LONGEST, split, words


def sentence(name: str, length: int) -> str:
    return " ".join([name] * length) + "."


def test_short_document_stays_whole_and_keeps_its_title():
    pieces = split("VPN", "# VPN\nOpen it.\n## Problems\n1. Restart.\n2. Call us.")
    assert [(p.title, p.text) for p in pieces] == [
        ("VPN", "Open it.\nProblems\n1. Restart.\n2. Call us.")
    ]


def test_long_document_is_cut_at_headings():
    text = "\n".join(f"## Chapter {i}\n{sentence(f'w{i}', 200)}" for i in range(3))
    pieces = split("Book", text)
    assert [p.text.splitlines()[0] for p in pieces] == ["Chapter 0", "Chapter 1", "Chapter 2"]
    assert {p.title for p in pieces} == {"Book"}


def test_long_chapter_is_cut_at_smaller_headings_and_keeps_its_own():
    parts = "\n".join(f"### Part {i}\n{sentence('x', 180)}" for i in range(2))
    pieces = split("Book", f"## Chapter 1\n{parts}")
    assert [p.text.splitlines()[:2] for p in pieces] == [
        ["Chapter 1", "Part 0"],
        ["Chapter 1", "Part 1"],
    ]


def test_steps_and_tables_stay_together():
    steps = [f"{i}. {sentence('step', 15)}" for i in range(1, 9)]
    table = [f"row {i} | value {i}" for i in range(20)]
    text = "\n".join([sentence("a", 220), "Do this:", *steps, sentence("b", 220), *table])
    pieces = [p.text for p in split("Guide", text)]
    assert any(all(s in p for s in ["Do this:", *steps]) for p in pieces)
    assert any(all(row in p for row in table) for p in pieces)


def test_a_table_longer_than_a_piece_repeats_its_first_row():
    table = ["Code | Meaning"] + [f"E{i} | {sentence('text', 10)}" for i in range(100)]
    pieces = [p.text for p in split("Codes", "\n".join(table))]
    assert len(pieces) > 3
    assert all(p.startswith("Code | Meaning\n") for p in pieces)
    assert all(sum(f"E{i} | " in p for p in pieces) == 1 for i in range(100))


def test_no_piece_is_much_too_long_and_nothing_is_lost():
    text = "\n".join([" ".join(f"n{i}" for i in range(1000)), sentence("s", 290), "tiny"])
    pieces = [p.text for p in split("Mess", text)]
    assert max(words(p) for p in pieces) <= LONGEST
    assert " ".join(pieces).split() == text.split()


def test_empty_document_gives_no_piece():
    assert split("Empty", "# Empty\n\n") == split("Empty", "Empty") == []
