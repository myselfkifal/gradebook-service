"""Shared pytest fixtures for gradebook-service tests."""

from typing import Any

import pytest

import gradebook


@pytest.fixture
def state() -> dict[str, Any]:
    return {
        "students": {"S1": {"id": "S1", "name": "Alice"}},
        "assessments": {
            "A1": {"id": "A1", "title": "Quiz", "weight": 10, "total": 20},
            "A2": {"id": "A2", "title": "Exam", "weight": 30, "total": 50},
        },
        "marks": [],
    }


@pytest.fixture
def loaded(monkeypatch: pytest.MonkeyPatch, state: dict[str, Any]) -> dict[str, Any]:
    monkeypatch.setattr(gradebook, "STATE", state)
    return state
