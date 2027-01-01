"""Splits a document into pieces for the search. A short document stays whole. A long one is cut
at headings, and never inside steps or a table, unless these alone are longer than one piece."""

import re
from dataclasses import dataclass

LONGEST = 300  # Words. A first guess: step 2.3 measures it.
SHORTEST = 40  # A smaller piece joins its neighbour.
LIST_OR_TABLE = re.compile(r"(\d+[.)]|-) |.* \| ")


@dataclass
class Piece:
    title: str  # Of the whole document, so that the piece makes sense alone
    text: str


def words(text: str) -> int:
    return len(text.split())


def split(title: str, text: str) -> list[Piece]:
    lines = [line for line in text.splitlines() if line.strip()]
    if lines and re.fullmatch(rf"(#+ )?{re.escape(title)}", lines[0]):
        lines = lines[1:]  # The title is stored with each piece
    whole = "\n".join(lines)
    texts = [whole] if words(whole) <= LONGEST else cut_at_headings(lines)
    return [Piece(title, re.sub(r"^#+ ", "", t, flags=re.M)) for t in texts if t]


def cut_at_headings(lines: list[str]) -> list[str]:
    levels = [len(line) - len(line.lstrip("#")) for line in lines]
    highest = min((level for level in levels if level), default=0)
    if not highest:
        return fill(blocks(lines), "\n")
    sections: list[list[str]] = [[]]
    for line, level in zip(lines, levels, strict=True):
        if level == highest:
            sections.append([])
        sections[-1].append(line)
    found: list[str] = []
    for section in filter(None, sections):
        text = "\n".join(section)
        if words(text) <= LONGEST:
            found.append(text)
        elif section[0].startswith("#"):  # Every part keeps the heading above it
            found += [f"{section[0]}\n{part}" for part in cut_at_headings(section[1:])]
        else:
            found += cut_at_headings(section)
    return join_small(found)


def join_small(texts: list[str]) -> list[str]:
    found: list[str] = []
    for text in texts:
        small = found and min(words(found[-1]), words(text)) < SHORTEST
        if small and words(found[-1]) + words(text) <= LONGEST:
            found[-1] += f"\n{text}"
        else:
            found.append(text)
    return found


def blocks(lines: list[str]) -> list[str]:
    """Steps, points and tables that follow each other stay together, with the line
    before them when it is short, such as "Do this:"."""
    found: list[list[str]] = []
    for line in lines:
        before = found[-1][-1] if found else ""
        belongs = LIST_OR_TABLE.match(before) or 0 < words(before) < SHORTEST
        if LIST_OR_TABLE.match(line) and belongs:
            found[-1].append(line)
        else:
            found.append([line])
    return [part for block in found for part in cut_long_block(block)]


def cut_long_block(block: list[str]) -> list[str]:
    text = "\n".join(block)
    if words(text) <= LONGEST:
        return [text]
    if len(block) == 1:
        sentences = re.split(r"(?<=[.!?]) ", text)
        if len(sentences) > 1:
            return fill(sentences, " ")
        every = text.split()
        return [" ".join(every[i : i + LONGEST]) for i in range(0, len(every), LONGEST)]
    # The first line of a table names its columns, so every part needs it.
    first = next((line for line in block if " | " in line), "")
    parts = fill([p for line in block for p in cut_long_block([line])], "\n")
    return [p if not first or first in p or " | " not in p else f"{first}\n{p}" for p in parts]


def fill(parts: list[str], between: str) -> list[str]:
    found: list[str] = []
    for part in parts:
        if found and words(found[-1]) + words(part) <= LONGEST:
            found[-1] += between + part
        else:
            found.append(part)
    return found
