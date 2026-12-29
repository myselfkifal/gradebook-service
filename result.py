import os

PASS_MARK = 50


def letter(percentage: float) -> str:
    """Return A, B, C or F for a percentage from 0 to 100."""
    if percentage >= 80:
        return "A"
    if percentage >= 65:
        return "B"
    if percentage >= PASS_MARK:
        return "C"
    return "F"


def passed(percentage: float) -> bool:
    """Return True if the percentage meets the pass mark."""
    return percentage >= PASS_MARK


def add_bonus(percentage: float, bonus: float) -> float:
    """Return percentage plus bonus, capped at 100."""
    return min(percentage + bonus, 100)
