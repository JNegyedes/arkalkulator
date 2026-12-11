import pytest

from app.calculator import ValidationError, calculate_quote


def test_basic_quote_without_discount():
    r = calculate_quote([{"unit_price": 10000, "quantity": 2}])
    assert r["subtotal"] == 20000
    assert r["discount"] == 0
    assert r["net"] == 20000
    assert r["vat"] == 5400
    assert r["gross"] == 25400


def test_bulk_discount_applies_over_threshold():
    r = calculate_quote([{"unit_price": 50000, "quantity": 2}])
    assert r["discount_applied"] == "BULK"
    assert r["discount"] == 5000
    assert r["net"] == 95000
    assert r["gross"] == 120650


def test_coupon_code_discount():
    r = calculate_quote([{"unit_price": 1000, "quantity": 10}], "welcome10")
    assert r["discount_applied"] == "WELCOME10"
    assert r["net"] == 9000


def test_better_discount_wins_no_stacking():
    r = calculate_quote([{"unit_price": 100000, "quantity": 1}], "WELCOME10")
    assert r["discount_applied"] == "WELCOME10"
    assert r["discount"] == 10000


def test_unknown_code_rejected():
    with pytest.raises(ValidationError):
        calculate_quote([{"unit_price": 1000, "quantity": 1}], "NINCS")


@pytest.mark.parametrize("items", [
    None, [], "x", [{"unit_price": -1, "quantity": 1}],
    [{"unit_price": 10, "quantity": 0}], [{"quantity": 1}], ["x"],
    [{"unit_price": "abc", "quantity": 1}],
])
def test_invalid_input(items):
    with pytest.raises(ValidationError):
        calculate_quote(items)
