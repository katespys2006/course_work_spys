from decimal import ROUND_HALF_EVEN, Decimal


def format_report(totals: dict[str, Decimal]) -> str:
    lines: list[str] = []
    for month in sorted(totals):
        rounded = totals[month].quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        lines.append(f"{month}: {rounded}")
    return "\n".join(lines)
