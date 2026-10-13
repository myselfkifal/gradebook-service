"""Unit tests for models and parsers."""

import pytest

from errors import ValidationError
from models import Assessment, parse_assessment, parse_mark, parse_number


@pytest.mark.parametrize("value", [
    pytest.param("15", id="numeric-string"),
    pytest.param(15, id="integer"),
    pytest.param("2.5", id="decimal-string"),
])
def test_good_numbers_are_accepted(value: object) -> None:
    result = parse_number(value, "score")
    assert isinstance(result, float)


@pytest.mark.parametrize("value", [
    pytest.param("abc", id="letters"),
    pytest.param(True, id="boolean"),
    pytest.param(None, id="none"),
    pytest.param([], id="list"),
    pytest.param("nan", id="nan-string"),
    pytest.param("inf", id="inf-string"),
])
def test_bad_numbers_are_rejected(value: object) -> None:
    with pytest.raises(ValidationError):
        parse_number(value, "score")


def test_zero_total_rejected() -> None:
    with pytest.raises(ValidationError):
        Assessment(id="A1", title="Quiz", weight=10.0, total=0.0)


def test_negative_score_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_mark({"student": "S1", "assessment": "A1", "score": -5.0})


def test_missing_field_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_assessment({"id": "A1", "title": "Quiz", "weight": 10.0})


def test_payload_not_dict_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_assessment("not a dict")


def test_valid_assessment_parsed() -> None:
    ass = parse_assessment({"id": "A1", "title": "Midterm", "weight": "20", "total": "100"})
    assert ass.id == "A1"
    assert ass.weight == 20.0
