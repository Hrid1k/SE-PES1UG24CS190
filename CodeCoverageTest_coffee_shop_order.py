"""
Lab 6 - Code (line) coverage tests for coffee_shop_order.py

Run:
    coverage run -m pytest CodeCoverageTest_coffee_shop_order.py
    coverage report -m
Goal: execute every line of the module at least once (>= 90% line coverage).
"""
import pytest
from coffee_shop_order import process_order_batch, check_espresso_machine


def make_order(**kw):
    order = {"paid": True, "size": "medium", "strict_allergy": False,
             "is_member": False, "customizations": []}
    order.update(kw)
    return order


# ---- starter test (kept from the original file) ----
def test_single_medium_coffee():
    orders = [make_order(customizations=[{"type": "standard", "cost": 0.5}])]
    result = process_order_batch(orders, 0.1)
    assert result["total"] == 5.5
    assert result["status"] == "COMPLETED"


# ---- validation ----
def test_invalid_orders_type_raises():
    with pytest.raises(ValueError):
        process_order_batch("not a list", 0.1)


# ---- order handling ----
def test_unpaid_order_is_skipped_gives_no_sale():
    result = process_order_batch([make_order(paid=False)], 0.1)
    assert result == {"total": 0.0, "status": "NO_SALE"}


def test_small_size_price():
    result = process_order_batch([make_order(size="small")], 0.0)
    assert result == {"total": 3.0, "status": "COMPLETED"}


def test_large_size_price():
    result = process_order_batch([make_order(size="large")], 0.0)
    assert result == {"total": 6.0, "status": "COMPLETED"}


def test_invalid_size_is_rejected():
    result = process_order_batch([make_order(size="huge")], 0.1)
    assert result == {"total": 0.0, "status": "NO_SALE"}


# ---- customizations ----
def test_cheap_syrup_charged_in_full():
    orders = [make_order(customizations=[{"type": "syrup", "cost": 1.0}])]
    assert process_order_batch(orders, 0.0)["total"] == 5.5


def test_expensive_syrup_is_capped():
    orders = [make_order(customizations=[{"type": "syrup", "cost": 3.0}])]
    assert process_order_batch(orders, 0.0)["total"] == 6.0  # 4.5 + 1.5 cap


def test_negative_cost_customization_rejected():
    orders = [make_order(customizations=[{"type": "standard", "cost": -1.0}])]
    assert process_order_batch(orders, 0.0)["total"] == 4.5


def test_allergen_alert_non_strict_still_sells():
    orders = [make_order(customizations=[{"type": "allergen_alert", "cost": 0.0}])]
    assert process_order_batch(orders, 0.0) == {"total": 4.5, "status": "COMPLETED"}


def test_allergen_alert_strict_voids_item():
    orders = [make_order(strict_allergy=True,
                         customizations=[{"type": "allergen_alert", "cost": 0.0},
                                         {"type": "standard", "cost": 2.0}])]
    assert process_order_batch(orders, 0.1) == {"total": 0.0, "status": "NO_SALE"}


def test_member_discount_applied():
    result = process_order_batch([make_order(is_member=True, size="large")], 0.0)
    assert result["total"] == pytest.approx(5.4)


# ---- batch status ----
def test_audit_rejected_when_more_than_four_rejections():
    orders = [make_order(size="bad") for _ in range(5)] + [make_order()]
    result = process_order_batch(orders, 0.0)
    assert result["status"] == "AUDIT_REJECTED"
    assert result["total"] == 4.5


# ---- espresso machine ----
def test_espresso_no_data():
    assert check_espresso_machine([]) == "NO_DATA"


def test_espresso_shutdown_on_two_consecutive_overheats():
    assert check_espresso_machine([[90.0, 97.0, 98.0]]) == "SHUTDOWN"


def test_espresso_optimal():
    assert check_espresso_machine([[90.0, 97.0, 92.0, 97.0]]) == "OPTIMAL"
