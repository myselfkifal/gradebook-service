def letter(percentage: float) -> str:
    """Turn a percentage into a letter grade."""
    if percentage >= 80:
        return "A"
    if percentage >= 65:
        return "B"
    if percentage >= 50:
        return "C"
    return "F"
