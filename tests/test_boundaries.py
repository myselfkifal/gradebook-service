"""Parametrized boundary tests for weights, totals, and marks."""

from typing import Any
from unittest.mock import Mock

import pytest

import models
from errors import ValidationError
from gradebook import add_mark


@pytest.mark.parametrize("weight", [0.0, 100.0])
def test_assessment_weight_accepted_boundaries(weight: float) -> None:
    ass = models.Assessment(id="A", title="Test", weight=weight, total=10.0)
    assert ass.weight == weight


@pytest.mark.parametrize("weight", [-0.01, 100.01])
def test_assessment_weight_rejected_boundaries(weight: float) -> None:
    with pytest.raises(ValidationError):
        models.Assessment(id="A", title="Test", weight=weight, total=10.0)


def test_assessment_total_accepted_boundary() -> None:
    ass = models.Assessment(id="A", title="Test", weight=10.0, total=0.01)
    assert ass.total == 0.01


def test_assessment_total_zero_rejected() -> None:
    with pytest.raises(ValidationError):
        models.Assessment(id="A", title="Test", weight=10.0, total=0.0)


@pytest.mark.parametrize("score", [0.0, 20.0])
def test_add_mark_score_boundaries_accepted(state: dict[str, Any], score: float) -> None:
    mark = models.Mark(student="S1", assessment="A1", score=score)
    save = Mock()
    res = add_mark(state, mark, lambda: "2026-10-12 09:00:00", save)
    assert res["score"] == score
    assert len(state["marks"]) == 1
    save.assert_called_once()


@pytest.mark.parametrize("score", [-0.01, 20.01])
def test_add_mark_score_boundaries_rejected(state: dict[str, Any], score: float) -> None:
    save = Mock()
    with pytest.raises(ValidationError):
        mark = models.Mark(student="S1", assessment="A1", score=score)
        add_mark(state, mark, lambda: "2026-10-12 09:00:00", save)
    assert state["marks"] == []
    save.assert_not_called()
