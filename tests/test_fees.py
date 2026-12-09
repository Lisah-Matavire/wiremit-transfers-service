from decimal import Decimal
import pytest
from app.fees import calculate_fee


@pytest.mark.parametrize("amount, expected", [
    ("10.00",   "2.00"),    # minimum fee applies
    ("50.00",   "2.00"),    # 3% = 1.50, below the minimum
    ("66.67",   "2.00"),    # 3% = 2.0001, rounds to 2.00
    ("100.00",  "3.00"),
    ("1000.00", "30.00"),
    ("333.50",  "10.01"),   # 10.005 rounds UP (not banker's rounding)
    ("70.00",   "2.10"),    # cents are kept
])
def test_fee_values(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_accepts_floats():
    assert calculate_fee(66.67) == Decimal("2.00")


def test_returns_decimal():
    assert isinstance(calculate_fee(100), Decimal)


@pytest.mark.parametrize("bad", [0, -5])
def test_rejects_non_positive(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)
