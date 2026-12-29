from decimal import Decimal

import pytest

from sales_report import clean_amount, format_report, group_by_month, parse_row


def test_parse_row_plain() -> None:
    assert parse_row("2024-02-01,Книга,250") == ["2024-02-01", "Книга", "250"]


def test_parse_row_quoted_comma() -> None:
    row = parse_row('2024-01-15,"Кава, зернова","1 234,50"')
    assert row == ["2024-01-15", "Кава, зернова", "1 234,50"]


def test_parse_row_escaped_quotes_and_crlf() -> None:
    row = parse_row('2024-03-05,"Набір ""Люкс, плюс""","99,99"\r\n')
    assert row == ["2024-03-05", 'Набір "Люкс, плюс"', "99,99"]


def test_parse_row_empty() -> None:
    assert parse_row("") == []


def test_clean_amount_spaces_and_comma() -> None:
    assert clean_amount("1 234,50") == Decimal("1234.50")


def test_clean_amount_nbsp_and_outer_spaces() -> None:
    assert clean_amount("  12\u00a0345,675  ") == Decimal("12345.675")


def test_clean_amount_integer_and_negative() -> None:
    assert clean_amount("1 000") == Decimal("1000")
    assert clean_amount("-45,25") == Decimal("-45.25")


def test_clean_amount_empty_raises() -> None:
    with pytest.raises(ValueError):
        clean_amount("   ")


def test_group_by_month_distinguishes_years() -> None:
    records = [
        ("2023-05-01", Decimal("10.00")),
        ("2024-05-10", Decimal("20.50")),
        ("2024-05-20", Decimal("4.50")),
    ]
    assert group_by_month(records) == {
        "2023-05": Decimal("10.00"),
        "2024-05": Decimal("25.00"),
    }


def test_group_by_month_empty() -> None:
    assert group_by_month([]) == {}


def test_format_report_half_up_even_and_odd() -> None:
    totals = {
        "2024-02": Decimal("1234.505"),
        "2024-01": Decimal("0.015"),
        "2024-03": Decimal("-1.005"),
    }
    assert format_report(totals) == (
        "2024-01: 0.02\n2024-02: 1234.51\n2024-03: -1.01"
    )


def test_format_report_empty() -> None:
    assert format_report({}) == ""


def test_end_to_end_multiple_years_and_quotes() -> None:
    lines = [
        '2023-12-31,"Знижка, ""Зима""","-10,005"',
        '2024-01-01,"Набір, святковий","2\u00a0500,00"',
        '2024-01-15,"Доставка, курʼєр","100,025"',
        '2024-12-05,"Подарунок, коробка","1 000,00"',
    ]
    rows = [parse_row(line) for line in lines]
    records = [(row[0], clean_amount(row[2])) for row in rows]
    grouped = group_by_month(records)
    assert format_report(grouped) == (
        "2023-12: -10.01\n2024-01: 2600.03\n2024-12: 1000.00"
    )


def test_end_to_end_half_up_after_summation() -> None:
    lines = [
        '2025-03-01,"Позиція, А","10,002"',
        '2025-03-02,"Позиція, Б","0,003"',
    ]
    rows = [parse_row(line) for line in lines]
    records = [(row[0], clean_amount(row[2])) for row in rows]
    grouped = group_by_month(records)
    assert format_report(grouped) == "2025-03: 10.01"
