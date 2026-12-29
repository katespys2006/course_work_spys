from collections.abc import Iterable
from decimal import Decimal


def group_by_month(records: Iterable[tuple[str, Decimal]]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for date_str, amount in records:
        key = date_str.split("-")[1]
        totals[key] = totals.get(key, Decimal("0")) + amount
    return totals
