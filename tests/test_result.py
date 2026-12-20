from result import letter


def test_letters() -> None:
    assert letter(90) == "A"
    assert letter(70) == "B"
    assert letter(55) == "C"
    assert letter(10) == "F"
