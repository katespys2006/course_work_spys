from decimal import Decimal

from sales_report import clean_amount, format_report, group_by_month, parse_row


def test_sales_report_pipeline() -> None:
    lines = [
        '2024-01-15,"Кава, зернова","1 234,50"',
        '2024-01-20,"Фільтр, паперовий","0,005"',
        '2025-01-10,"Чай, чорний","500,25"',
    ]

    rows = [parse_row(line) for line in lines]
    assert [len(row) for row in rows] == [3, 3, 3]

    records = [(row[0], clean_amount(row[2])) for row in rows]
    assert records == [
        ("2024-01-15", Decimal("1234.50")),
        ("2024-01-20", Decimal("0.005")),
        ("2025-01-10", Decimal("500.25")),
    ]

    grouped = group_by_month(records)
    assert grouped == {
        "2024-01": Decimal("1234.505"),
        "2025-01": Decimal("500.25"),
    }

    report = format_report(grouped)
    assert report == "2024-01: 1234.51\n2025-01: 500.25"
