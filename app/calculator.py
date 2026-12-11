"""Üzleti logika: egyszerű árajánlat-kalkulátor (nettó, kedvezmény, ÁFA, bruttó)."""
from decimal import Decimal, ROUND_HALF_UP

VAT_RATE = Decimal("0.27")            # magyar általános ÁFA-kulcs
BULK_THRESHOLD = Decimal("100000")    # ennyi nettó összeg felett automatikus kedvezmény
BULK_DISCOUNT = Decimal("0.05")       # 5%
DISCOUNT_CODES = {
    "WELCOME10": Decimal("0.10"),     # 10% kuponkedvezmény
}


class ValidationError(ValueError):
    """Hibás bemenet esetén dobjuk."""


def _round_huf(value: Decimal) -> int:
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _parse_item(raw: dict, index: int) -> Decimal:
    if not isinstance(raw, dict):
        raise ValidationError(f"A(z) {index + 1}. tétel formátuma hibás.")
    try:
        price = Decimal(str(raw["unit_price"]))
        qty = int(raw["quantity"])
    except (KeyError, ValueError, ArithmeticError):
        raise ValidationError(
            f"A(z) {index + 1}. tételből hiányzik vagy hibás az egységár/mennyiség.")
    if price < 0:
        raise ValidationError(f"A(z) {index + 1}. tétel egységára nem lehet negatív.")
    if qty <= 0:
        raise ValidationError(f"A(z) {index + 1}. tétel mennyisége pozitív kell legyen.")
    return price * qty


def calculate_quote(items, discount_code=None) -> dict:
    """Árajánlat számítása. Pénznem: HUF, egész forintra kerekítve."""
    if not isinstance(items, list) or not items:
        raise ValidationError("Legalább egy tételt meg kell adni.")

    subtotal = sum((_parse_item(item, i) for i, item in enumerate(items)), Decimal(0))

    rate = Decimal(0)
    applied = None
    if subtotal >= BULK_THRESHOLD:
        rate, applied = BULK_DISCOUNT, "BULK"
    if discount_code:
        code = str(discount_code).strip().upper()
        if code not in DISCOUNT_CODES:
            raise ValidationError("Ismeretlen kedvezménykód.")
        if DISCOUNT_CODES[code] > rate:   # a kedvezőbb kedvezmény érvényes, nem halmozódnak
            rate, applied = DISCOUNT_CODES[code], code

    discount = subtotal * rate
    net = subtotal - discount
    vat = net * VAT_RATE
    return {
        "currency": "HUF",
        "subtotal": _round_huf(subtotal),
        "discount_applied": applied,
        "discount": _round_huf(discount),
        "net": _round_huf(net),
        "vat": _round_huf(vat),
        "gross": _round_huf(net + vat),
    }
