"""Tests for the pct() percentage calculation."""

from typing import Any

import pytest

import gradebook


@pytest.mark.parametrize(("marks_input", "expected"), [
    pytest.param({}, "0", id="no-marks"),
    pytest.param({"A1": 15}, "7.5", id="A1=15"),
    pytest.param({"A1": 20}, "10.0", id="A1=20"),
    pytest.param({"A1": 0}, "0.0", id="A1=0"),
    pytest.param({"A1": 15, "A2": 40}, "31.5", id="A1=15,A2=40"),
])
def test_pct_weighted_percentage(
    loaded: dict[str, Any],
    marks_input: dict[str, float],
    expected: str,
) -> None:
    for aid, score in marks_input.items():
        loaded["marks"].append({"student": "S1", "assessment": aid, "score": score})
    result = gradebook.pct("S1")
    assert result == expected


def test_mark_for_unknown_assessment_is_ignored(loaded: dict[str, Any]) -> None:
    loaded["marks"].append({"student": "S1", "assessment": "A99", "score": 15})
    result = gradebook.pct("S1")
    assert result == "0"
