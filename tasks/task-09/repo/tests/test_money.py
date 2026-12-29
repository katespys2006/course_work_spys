from decimal import Decimal

from toolkit.money import format_money


def test_format_money_default_currency() -> None:
    assert format_money(Decimal("12.5")) == "12.50 UAH"


def test_format_money_custom_currency() -> None:
    assert format_money(Decimal("100"), "USD") == "100.00 USD"


def test_format_money_half_up_kopecks() -> None:
    assert format_money(Decimal("1.005")) == "1.01 UAH"
