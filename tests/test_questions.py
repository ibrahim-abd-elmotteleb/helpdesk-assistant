import copy

import pytest

from evaluation.questions import KINDS, PAGE, correct_documents, load, page, problems

QUESTIONS = load()


def first(kind, **fields):
    found = next(
        q
        for q in QUESTIONS
        if q["kind"] == kind and all(q[key] == value for key, value in fields.items())
    )
    return copy.deepcopy(found)


def test_questions_are_fair():
    assert problems(QUESTIONS) == []


def test_page_is_up_to_date():
    assert PAGE.read_text(encoding="utf-8") == page(QUESTIONS)


def test_final_test_is_big_enough():
    final = [q for q in QUESTIONS if q["set"] == "final"]
    assert len(final) >= 100
    assert {q["kind"] for q in final} == set(KINDS)
    assert sum(q["kind"] in ("no_answer", "permission_no") for q in final) >= 20


def test_a_handbook_that_repeats_the_rule_is_also_correct():
    question = first("country", country="EG", question="when do we get our salary")
    assert correct_documents(question) == [{"HR-EG-10", "HB-EG"}]


@pytest.mark.parametrize(
    ("kind", "change", "message"),
    [
        ("normal", {"needs": [{"IT-0302": "words that are not there"}]}, "quote is not in"),
        ("normal", {"needs": [{"IT-9999": "x"}]}, "no current document"),
        ("normal", {"needs": [{"HR-0106": "Strictly confidential."}]}, "may not read"),
        ("normal", {"country": "JO", "needs": [{"HR-EG-01": "x"}]}, "another country"),
        ("normal", {"needs": [{"WH-0604": "Certificates last 2 years."}]}, "also in {'SL-E81'}"),
        ("normal", {"answer": ""}, "needs an answer"),
        ("normal", {"answer": "No, only after 77 days."}, "in no document: {'77'}"),
        ("normal", {"must_say": ["77 days"]}, "not in the answer: {'77'}"),
        ("country", {"wrong": ""}, "needs the wrong answer"),
        ("permission_no", {"must_not_use": {"IT-0301": "x"}}, "no permission test"),
        ("permission_no", {"must_not_use": {"HR-0106": "1 million"}}, "secret is not in"),
        ("permission_no", {"must_not_use": {"MER-1102": "sales manager"}}, "secret is also in"),
        ("no_answer", {"why": ""}, "needs a reason"),
        ("no_answer", {"absent": ["parking"]}, "'parking' is in"),
    ],
)
def test_the_checker_finds_mistakes(kind, change, message):
    assert any(message in p for p in problems([first(kind) | change]))


def test_the_checker_finds_a_question_used_twice():
    question = first("normal", set="practice")
    found = problems([question, question | {"set": "final"}])
    assert "An id is used twice" in found
    assert any("In practice and in final" in p for p in found)
