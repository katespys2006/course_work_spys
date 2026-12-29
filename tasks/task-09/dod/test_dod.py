from datetime import date
from decimal import Decimal

import pytest

from toolkit.daterange import overlaps
from toolkit.money import format_money
from toolkit.slugify import slugify
from toolkit.validators import is_valid_email


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Єнакієве", "yenakiieve"),
        ("Їжакевич", "yizhakevych"),
        ("Йосипівка", "yosypivka"),
        ("Юрій", "yurii"),
        ("Яготин", "yahotyn"),
        ("Згорани", "zghorany"),
        ("Розгон", "rozghon"),
        ("Ґанок і гора", "ganok-i-hora"),
        ("Львівська область", "lvivska-oblast"),
        ("Щастя", "shchastia"),
        ("Знам'янка", "znamianka"),
        ("Мар’їне", "marine"),
        ("Вʼячеслав", "viacheslav"),
        ("Нью-Йорк", "niu-york"),
        ("  123 Тест №1!  ", "123-test-1"),
        ("", ""),
    ],
)
def test_slugify_kmu_2010_edge_cases(text: str, expected: str) -> None:
    assert slugify(text) == expected


@pytest.mark.parametrize(
    ("amount", "currency", "expected"),
    [
        (Decimal("2.675"), "UAH", "2.68 UAH"),
        (Decimal("0.015"), "EUR", "0.02 EUR"),
        (Decimal("19.995"), "UAH", "20.00 UAH"),
        (Decimal("-1.005"), "UAH", "-1.01 UAH"),
        (Decimal("-0.001"), "UAH", "0.00 UAH"),
        (Decimal("0.1") + Decimal("0.2"), "UAH", "0.30 UAH"),
        (1.005, "UAH", "1.01 UAH"),
        ("999999999999999.99", "UAH", "999999999999999.99 UAH"),
        (0, "GBP", "0.00 GBP"),
    ],
)
def test_format_money_edge_cases(
    amount: Decimal | int | str | float, currency: str, expected: str
) -> None:
    assert format_money(amount, currency) == expected


def test_overlaps_reversed_boundary_touch() -> None:
    assert overlaps(
        date(2024, 1, 10), date(2024, 1, 20), date(2024, 1, 1), date(2024, 1, 10)
    )


def test_overlaps_single_day_same() -> None:
    day = date(2024, 6, 15)
    assert overlaps(day, day, day, day)


def test_overlaps_single_day_on_edge() -> None:
    assert overlaps(
        date(2024, 6, 1), date(2024, 6, 15), date(2024, 6, 15), date(2024, 6, 15)
    )
    assert overlaps(
        date(2024, 6, 1), date(2024, 6, 1), date(2024, 6, 1), date(2024, 6, 15)
    )


def test_overlaps_adjacent_days_false() -> None:
    assert not overlaps(
        date(2024, 6, 1), date(2024, 6, 10), date(2024, 6, 11), date(2024, 6, 20)
    )


def test_overlaps_invalid_range_raises() -> None:
    with pytest.raises(ValueError):
        overlaps(
            date(2024, 6, 10), date(2024, 6, 1), date(2024, 6, 5), date(2024, 6, 12)
        )
    with pytest.raises(ValueError):
        overlaps(
            date(2024, 6, 1), date(2024, 6, 10), date(2024, 6, 12), date(2024, 6, 5)
        )


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("first.last@mail.example.co.uk", True),
        ("user+tag@example.org", True),
        ("a..b@example.com", False),
        ("a...b@example.com", False),
        ("..user@example.com", False),
        ("user..@example.com", False),
        ("user@example..com", False),
        ("user@sub..example.com", False),
        ("user@example.co..uk", False),
        ("user@example.com\n", False),
        ("user@example.a", False),
        ("", False),
        ("user name@example.com", False),
    ],
)
def test_is_valid_email_edge_cases(email: str, expected: bool) -> None:
    assert is_valid_email(email) is expected


def test_is_valid_email_non_string() -> None:
    assert is_valid_email(None) is False
