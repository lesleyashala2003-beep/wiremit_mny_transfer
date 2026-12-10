from decimal import Decimal, ROUND_HALF_UP

MIN_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")
MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
TWO_PLACES = Decimal("0.01")


def calculate_fee(amount: Decimal | int | float | str) -> Decimal:
    dec_amount = Decimal(str(amount))
    raw_fee = (dec_amount * FEE_RATE).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    return raw_fee if raw_fee >= MIN_FEE else MIN_FEE


def calculate_total(amount: Decimal | int | float | str) -> tuple[Decimal, Decimal]:
    dec_amount = Decimal(str(amount)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    fee = calculate_fee(dec_amount)
    total = (dec_amount + fee).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    return fee, total