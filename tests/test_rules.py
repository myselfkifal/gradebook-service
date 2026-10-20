from rules import ensure_weight_fits


def test_weight_fits_empty_existing() -> None:
    ensure_weight_fits([], 50)
