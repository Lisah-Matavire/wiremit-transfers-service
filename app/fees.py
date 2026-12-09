from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")   # 3%
MIN_FEE = Decimal("2.00")    # minimum fee in USD
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Return the fee in USD: 3% of the amount, never less than 2.00."""
    amount = Decimal(str(amount))   # str() avoids float surprises
    if amount <= 0:
        raise ValueError("amount must be greater than zero")
    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MIN_FEE)
