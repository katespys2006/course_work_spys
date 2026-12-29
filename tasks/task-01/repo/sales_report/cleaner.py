from decimal import Decimal


def clean_amount(raw: str) -> Decimal:
    normalized = raw.strip().replace(" ", "").replace("\u00a0", "").replace(",", "")
    if not normalized:
        raise ValueError("Amount string is empty")
    return Decimal(normalized)
