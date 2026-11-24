"""Tests for add_assessment() function."""

from typing import Any
from unittest.mock import Mock

import pytest

import models
from errors import ConflictError, ValidationError
from gradebook import add_assessment


def test_valid_assessment_stored_and_saved_once(state: dict[str, Any]) -> None:
    ass = models.Assessment(id="A3", title="Lab", weight=40.0, total=100.0)
    save = Mock()

    res = add_assessment(state, ass, save)

    expected = {"id": "A3", "title": "Lab", "weight": 40.0, "total": 100.0}
    assert res == expected
    assert state["assessments"]["A3"] == expected
    save.assert_called_once_with()


def test_assessment_exceeding_weight_limit_raises_and_does_not_save(state: dict[str, Any]) -> None:
    ass = models.Assessment(id="A3", title="Project", weight=70.0, total=100.0)
    save = Mock()

    with pytest.raises(ValidationError):
        add_assessment(state, ass, save)

    assert "A3" not in state["assessments"]
    save.assert_not_called()


def test_assessment_with_existing_id_raises_conflict_and_does_not_save(state: dict[str, Any]) -> None:
    ass = models.Assessment(id="A1", title="Duplicate Quiz", weight=10.0, total=20.0)
    save = Mock()

    with pytest.raises(ConflictError):
        add_assessment(state, ass, save)

    save.assert_not_called()


def test_failed_save_leaves_no_trace(state: dict[str, Any]) -> None:
    def failed_save() -> None:
        raise OSError("disk full")

    assessment = models.Assessment("A3", "Final", 10.0, 50.0)
    with pytest.raises(OSError, match="disk full"):
        add_assessment(state, assessment, failed_save)

    assert "A3" not in state["assessments"]
