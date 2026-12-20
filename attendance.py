import math

MINIMUM = 75


def can_sit_exam(percent: float) -> bool:
    """True if attendance is enough for the exam."""
    return percent >= MINIMUM
