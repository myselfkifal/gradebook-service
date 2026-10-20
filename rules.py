"""Domain rules and validation logic for gradebook-service."""

from collections.abc import Iterable

from errors import ValidationError

MAX_TOTAL_WEIGHT: float = 100.0
TOLERANCE: float = 1e-9


def ensure_weight_fits(existing_weights: Iterable[float], new_weight: float) -> None:
    """Ensure that the total weight of assessments does not exceed MAX_TOTAL_WEIGHT."""
    if (sum(existing_weights) + new_weight) - MAX_TOTAL_WEIGHT > TOLERANCE:
        raise ValidationError("Total assessment weight cannot exceed 100")
