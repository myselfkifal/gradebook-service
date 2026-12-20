def top_student(marks: dict[str, float]) -> str:
    """Return the name of the student with the highest percentage."""
    if not marks:
        raise ValueError("marks cannot be empty")
    best = ""
    highest = float("-inf")
    for name, percentage in marks.items():
        if percentage > highest:
            best = name
            highest = percentage
    return best


def class_average(marks: dict[str, float]) -> float:
    """Return the average percentage of the class."""
    if not marks:
        raise ValueError("marks cannot be empty")
    total = 0.0
    for percentage in marks.values():
        total += percentage
    return total / len(marks)


def honour_list(name: str, names: list[str] | None = None) -> list[str]:
    """Add a name to the list and return it."""
    if names is None:
        names = []
    names.append(name)
    return names
