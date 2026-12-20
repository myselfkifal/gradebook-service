import pytest

from ranking import class_average, honour_list, top_student


def test_normal_class() -> None:
    marks = {"Ayesha": 84.0, "Bilal": 40.0}
    assert top_student(marks) == "Ayesha"
    assert class_average(marks) == 62.0
    assert honour_list("Ayesha") == ["Ayesha"]


def test_top_student_zero_mark() -> None:
    assert top_student({"Ayesha": 0.0}) == "Ayesha"


def test_empty_class_raises_value_error() -> None:
    with pytest.raises(ValueError):
        top_student({})
    with pytest.raises(ValueError):
        class_average({})


def test_honour_list_starts_fresh_each_call() -> None:
    assert honour_list("Ayesha") == ["Ayesha"]
    assert honour_list("Bilal") == ["Bilal"]
