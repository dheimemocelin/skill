from decimal import Decimal, ROUND_HALF_UP

THRESHOLD = Decimal("100.00")
RATE = Decimal("0.10")


def final_total(subtotal: Decimal) -> Decimal:
    """Return the amount to charge. Orders from THRESHOLD get RATE off."""
    if subtotal < 0:
        raise ValueError("subtotal must be non-negative")
    discount = subtotal * RATE if subtotal >= THRESHOLD else Decimal("0")
    return (subtotal - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
