"""Tests for add_mark() using stub clock, fake state, and Mock save."""

from typing import Any
from unittest.mock import Mock

import pytest

import models
from errors import NotFoundError, ValidationError
from gradebook import add_mark

FIXED_TIME = "2026-10-12 09:00:00"


def stub_clock() -> str:
    """Stub clock that always returns a fixed timestamp."""
    return FIXED_TIME


def test_valid_mark_is_stored_as_expected_dict(state: dict[str, Any]) -> None:
    # Arrange
    mark = models.Mark(student="S1", assessment="A1", score=15.0)
    save = Mock()
    # Act
    result = add_mark(state, mark, stub_clock, save)
    # Assert
    assert result == {
        "student": "S1",
        "assessment": "A1",
        "score": 15.0,
        "at": FIXED_TIME,
    }


def test_valid_mark_calls_save_exactly_once(state: dict[str, Any]) -> None:
    # Arrange
    mark = models.Mark(student="S1", assessment="A1", score=15.0)
    save = Mock()
    # Act
    add_mark(state, mark, stub_clock, save)
    # Assert
    save.assert_called_once_with()


@pytest.mark.parametrize(("mark_kwargs", "exc"), [
    pytest.param(
        {"student": "UNKNOWN", "assessment": "A1", "score": 10.0},
        NotFoundError,
        id="unknown-student",
    ),
    pytest.param(
        {"student": "S1", "assessment": "UNKNOWN", "score": 10.0},
        NotFoundError,
        id="unknown-assessment",
    ),
    pytest.param(
        {"student": "S1", "assessment": "A1", "score": 999.0},
        ValidationError,
        id="score-above-total",
    ),
])
def test_bad_mark_raises_and_does_not_save(
    state: dict[str, Any],
    mark_kwargs: dict[str, Any],
    exc: type[Exception],
) -> None:
    # Arrange
    mark = models.Mark(**mark_kwargs)
    save = Mock()
    # Act & Assert
    with pytest.raises(exc):
        add_mark(state, mark, stub_clock, save)
    assert state["marks"] == []
    save.assert_not_called()


def test_new_mark_replaces_old_mark_for_same_student_and_assessment(
    state: dict[str, Any],
) -> None:
    mark1 = models.Mark(student="S1", assessment="A1", score=5.0)
    mark2 = models.Mark(student="S1", assessment="A1", score=18.0)
    save = Mock()

    add_mark(state, mark1, stub_clock, save)
    res = add_mark(state, mark2, stub_clock, save)

    assert res["score"] == 18.0
    matching = [
        m for m in state["marks"]
        if m["student"] == "S1" and m["assessment"] == "A1"
    ]
    assert len(matching) == 1
    assert matching[0]["score"] == 18.0
