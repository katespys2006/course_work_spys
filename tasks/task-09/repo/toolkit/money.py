from decimal import Decimal


def format_money(amount: Decimal | int | str | float, currency: str = "UAH") -> str:
    value = float(amount)
    return f"{value:.2f} {currency}"
