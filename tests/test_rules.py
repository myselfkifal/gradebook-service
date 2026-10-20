import pytest

from errors import ValidationError
from rules import ensure_weight_fits


def test_weight_fits_empty_existing() -> None:
    ensure_weight_fits([], 50)


def test_weight_exceeds_100_raises_validation_error() -> None:
    with pytest.raises(ValidationError, match="100"):
        ensure_weight_fits([60], 50)


def test_weight_exactly_100_fits() -> None:
    ensure_weight_fits([60], 40)


def test_weight_floating_point_imprecision_fits() -> None:
    ensure_weight_fits([9.3, 27.3, 33.7], 29.7)
