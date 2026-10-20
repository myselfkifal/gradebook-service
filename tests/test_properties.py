"""Property-based tests with Hypothesis."""

from typing import Any
from unittest.mock import Mock, patch

import pytest
from hypothesis import given, strategies as st

import gradebook
import models
from gradebook import add_mark


@pytest.mark.xfail(strict=True, reason="duplicate marks are all counted")
@given(scores=st.lists(st.integers(min_value=0, max_value=20), min_size=1, max_size=5))
def test_student_pct_never_exceeds_assessment_weight(scores: list[int]) -> None:
    state: dict[str, Any] = {
        "students": {"S1": {"id": "S1", "name": "Alice"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz", "weight": 10.0, "total": 20.0}},
        "marks": [],
    }
    save = Mock()
    for s in scores:
        mark = models.Mark(student="S1", assessment="A1", score=float(s))
        add_mark(state, mark, lambda: "2026-10-12 09:00:00", save)

    with patch.object(gradebook, "STATE", state):
        assert float(gradebook.pct("S1")) <= 10.0
