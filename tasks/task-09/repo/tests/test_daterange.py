from datetime import date

from toolkit.daterange import overlaps


def test_overlaps_disjoint() -> None:
    assert not overlaps(
        date(2024, 1, 1), date(2024, 1, 5), date(2024, 1, 6), date(2024, 1, 10)
    )


def test_overlaps_strictly_inside() -> None:
    assert overlaps(
        date(2024, 1, 1), date(2024, 1, 10), date(2024, 1, 3), date(2024, 1, 7)
    )


def test_overlaps_touching_boundary() -> None:
    assert overlaps(
        date(2024, 1, 1), date(2024, 1, 10), date(2024, 1, 10), date(2024, 1, 20)
    )
