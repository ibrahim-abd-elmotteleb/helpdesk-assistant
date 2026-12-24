import asyncio
from pathlib import Path

import pytest
from pydantic import ValidationError

from helpdesk.contract import Answer, Question
from helpdesk.pretend_answerer import answer


def ask(text):
    return asyncio.run(answer(Question(text=text, country="EG")))


def test_pretend_answers():
    assert ask("My VPN refuses my password").sources[0].number == "VPN-691"
    assert ask("The coffee machine is broken").needs_human == "no_answer"


def test_pretend_quote_is_in_the_real_document():
    page = Path("data/kb/documents/it/VPN-691_v1.html").read_text(encoding="utf-8")
    assert ask("vpn").sources[0].quote in page


@pytest.mark.parametrize("wrong", [{}, {"text": "Advice without a source"}])
def test_bad_answers_are_refused(wrong):
    with pytest.raises(ValidationError):
        Answer(**wrong)
