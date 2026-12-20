PASS_MARK = 50


def letter(percentage: float) -> str:
    """Turn a percentage into a letter grade."""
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
