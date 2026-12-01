"""Tests for the pct() percentage calculation."""

from copy import deepcopy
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
    state: dict[str, Any],
    marks_input: dict[str, float],
    expected: str,
) -> None:
    for aid, score in marks_input.items():
        state["marks"].append({"student": "S1", "assessment": aid, "score": score})
    result = gradebook.pct(state, "S1")
    assert result == expected


def test_mark_for_unknown_assessment_is_ignored(state: dict[str, Any]) -> None:
    state["marks"].append({"student": "S1", "assessment": "A99", "score": 15})
    result = gradebook.pct(state, "S1")
    assert result == "0"


def test_pct_accepts_explicit_state(state: dict[str, Any]) -> None:
    state["marks"].append({"student": "S1", "assessment": "A1", "score": 15})
    assert gradebook.pct(state, "S1") == "7.5"


def test_pct_keeps_independent_states_isolated(state: dict[str, Any]) -> None:
    first_state = deepcopy(state)
    second_state = deepcopy(state)
    first_state["marks"] = [{"student": "S1", "assessment": "A1", "score": 15}]
    second_state["marks"] = [{"student": "S1", "assessment": "A1", "score": 4}]
    first_before = deepcopy(first_state)
    second_before = deepcopy(second_state)

    assert gradebook.pct(first_state, "S1") == "7.5"
    assert gradebook.pct(second_state, "S1") == "2.0"
    assert gradebook.pct(first_state, "S1") == "7.5"
    assert gradebook.pct(second_state, "S1") == "2.0"
    assert first_state == first_before
    assert second_state == second_before
