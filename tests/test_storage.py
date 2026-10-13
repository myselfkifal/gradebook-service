"""Tests for load() and save() using real files (no mocks)."""

import json
from pathlib import Path
from typing import Any

import pytest

import gradebook


@pytest.fixture
def storage(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Point gradebook.DATA at a temp file and return the path."""
    db = tmp_path / "gradebook.json"
    monkeypatch.setattr(gradebook, "DATA", db)
    return db


def test_saved_gradebook_loads_back_unchanged(storage: Path) -> None:
    # Arrange
    original: dict[str, Any] = {
        "students": {"S1": {"id": "S1", "name": "Alice"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz", "weight": 10, "total": 20}},
        "marks": [{"student": "S1", "assessment": "A1", "score": 15, "at": "2026-10-12 09:00:00"}],
    }
    storage.write_text(json.dumps(original), encoding="utf-8")
    # Act
    result = gradebook.load()
    # Assert
    assert result == original


def test_load_with_no_file_gives_empty_gradebook(storage: Path) -> None:
    # Arrange: storage fixture points at a non-existent file
    # Act
    result = gradebook.load()
    # Assert
    assert result == {"students": {}, "assessments": {}, "marks": []}


def test_load_bad_json_raises_decode_error(storage: Path) -> None:
    # Arrange
    storage.write_text("{bad", encoding="utf-8")
    # Act & Assert
    with pytest.raises(json.JSONDecodeError):
        gradebook.load()
