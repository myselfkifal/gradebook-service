"""Data models and input parser functions for gradebook-service."""

import math
from dataclasses import dataclass

from errors import ValidationError


@dataclass(frozen=True)
class Student:
    id: str
    name: str

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("id cannot be empty")
        if not self.name:
            raise ValidationError("name cannot be empty")


@dataclass(frozen=True)
class Assessment:
    id: str
    title: str
    weight: float
    total: float

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("id cannot be empty")
        if not self.title:
            raise ValidationError("title cannot be empty")
        if not (0 <= self.weight <= 100):
            raise ValidationError("weight must be between 0 and 100")
        if self.total <= 0:
            raise ValidationError("total must be greater than 0")


@dataclass(frozen=True)
class Mark:
    student: str
    assessment: str
    score: float

    def __post_init__(self) -> None:
        if not self.student:
            raise ValidationError("student cannot be empty")
        if not self.assessment:
            raise ValidationError("assessment cannot be empty")
        if self.score < 0:
            raise ValidationError("score cannot be negative")


def parse_number(raw: object, field: str) -> float:
    """Parse number from float, int, or numeric string, rejecting bool/nan/inf."""
    if isinstance(raw, bool) or raw is None:
        raise ValidationError(f"{field} must be a number")
    if isinstance(raw, (int, float)):
        val = float(raw)
    elif isinstance(raw, str):
        try:
            val = float(raw)
        except ValueError:
            raise ValidationError(f"{field} must be a number") from None
    else:
        raise ValidationError(f"{field} must be a number")

    if not math.isfinite(val):
        raise ValidationError(f"{field} must be a finite number")
    return val


def parse_text(raw: object, field: str) -> str:
    """Parse non-blank string after stripping whitespace."""
    if not isinstance(raw, str):
        raise ValidationError(f"{field} must be a string")
    text = raw.strip()
    if not text:
        raise ValidationError(f"{field} cannot be empty")
    return text


def parse_student(payload: object) -> Student:
    """Parse payload dictionary into a Student dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("request body must be a JSON object")
    if "id" not in payload:
        raise ValidationError("missing field: id")
    if "name" not in payload:
        raise ValidationError("missing field: name")
    return Student(
        id=parse_text(payload["id"], "id"),
        name=parse_text(payload["name"], "name"),
    )


def parse_assessment(payload: object) -> Assessment:
    """Parse payload dictionary into an Assessment dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("request body must be a JSON object")
    for field in ("id", "title", "weight", "total"):
        if field not in payload:
            raise ValidationError(f"missing field: {field}")
    return Assessment(
        id=parse_text(payload["id"], "id"),
        title=parse_text(payload["title"], "title"),
        weight=parse_number(payload["weight"], "weight"),
        total=parse_number(payload["total"], "total"),
    )


def parse_mark(payload: object) -> Mark:
    """Parse payload dictionary into a Mark dataclass."""
    if not isinstance(payload, dict):
        raise ValidationError("request body must be a JSON object")
    for field in ("student", "assessment", "score"):
        if field not in payload:
            raise ValidationError(f"missing field: {field}")
    return Mark(
        student=parse_text(payload["student"], "student"),
        assessment=parse_text(payload["assessment"], "assessment"),
        score=parse_number(payload["score"], "score"),
    )
