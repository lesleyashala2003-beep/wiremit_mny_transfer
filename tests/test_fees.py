from decimal import Decimal
import pytest
from app.fees import calculate_fee


@pytest.mark.parametrize(
    "amount,expected_fee",
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
        ("250.50", "7.52"),
    ],
)
def test_calculate_fee_expected_cases(amount, expected_fee):
    assert calculate_fee(Decimal(amount)) == Decimal(expected_fee)