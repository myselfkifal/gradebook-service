"""Unit tests for models and parsers."""

import pytest

from errors import ValidationError
from models import Assessment, parse_assessment, parse_mark, parse_number


def test_numeric_string_accepted() -> None:
    assert parse_number("10", "score") == 10.0


def test_invalid_types_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_number("abc", "score")
    with pytest.raises(ValidationError):
        parse_number(True, "score")
    with pytest.raises(ValidationError):
        parse_number(float("nan"), "score")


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
    assert ass.title == "Midterm"
    assert ass.weight == 20.0
    assert ass.total == 100.0
