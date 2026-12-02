"""
Lab 6 - Branch coverage tests for coffee_shop_order.py

Run:
    coverage run --branch -m pytest BranchCoverageTest_coffee_shop_order.py
    coverage report -m
Goal: every decision (if/elif/else, loop enter/exit, boolean operand) is taken
both True and False, including boundary values (>= 90% branch coverage).
"""
import pytest
from coffee_shop_order import process_order_batch, check_espresso_machine


def order(**kw):
    o = {"paid": True, "size": "medium", "strict_allergy": False,
         "is_member": False, "customizations": []}
    o.update(kw)
    return o


def total(orders, tax=0.0):
    return process_order_batch(orders, tax)


# ---------- input validation: `not isinstance(...) or tax_rate < 0` ----------
@pytest.mark.parametrize("orders, tax", [
    ("string", 0.1),        # first operand True
    (None, 0.1),
    ({"a": 1}, 0.1),
    ([order()], -0.01),     # first False, second True
])
def test_invalid_input_raises(orders, tax):
    with pytest.raises(ValueError):
        process_order_batch(orders, tax)


def test_zero_tax_is_valid_boundary():
    assert total([order()], 0.0) == {"total": 4.5, "status": "COMPLETED"}


# ---------- loop over orders: zero iterations / paid False / paid True ----------
def test_empty_order_list_no_sale():
    assert total([]) == {"total": 0.0, "status": "NO_SALE"}


def test_missing_paid_key_defaults_to_unpaid():
    o = order()
    del o["paid"]
    assert total([o]) == {"total": 0.0, "status": "NO_SALE"}


def test_mixed_paid_and_unpaid():
    assert total([order(paid=False), order()])["total"] == 4.5


# ---------- size if / elif / elif / else ----------
@pytest.mark.parametrize("size, expected", [
    ("small", 3.0), ("medium", 4.5), ("large", 6.0),
])
def test_each_valid_size(size, expected):
    assert total([order(size=size)]) == {"total": expected, "status": "COMPLETED"}


def test_missing_size_defaults_to_medium():
    o = order()
    del o["size"]
    assert total([o])["total"] == 4.5


def test_unknown_size_rejected_and_skipped():
    assert total([order(size="XL")]) == {"total": 0.0, "status": "NO_SALE"}


# ---------- customizations loop: none / some / missing key ----------
def test_missing_customizations_key():
    o = order()
    del o["customizations"]
    assert total([o])["total"] == 4.5


def test_modifier_with_missing_fields_defaults():
    # no "type" -> "" (else branch), no "cost" -> 0.0
    assert total([order(customizations=[{}])])["total"] == 4.5


# ---------- cost < 0 ----------
def test_negative_cost_rejected_not_added():
    o = order(customizations=[{"type": "standard", "cost": -0.01}])
    assert total([o])["total"] == 4.5


def test_zero_cost_not_rejected():
    o = order(customizations=[{"type": "standard", "cost": 0.0}])
    assert total([o])["total"] == 4.5


def test_negative_cost_does_not_stop_later_modifiers():
    o = order(customizations=[{"type": "standard", "cost": -1.0},
                              {"type": "standard", "cost": 1.0}])
    assert total([o])["total"] == 5.5


# ---------- allergen_alert / syrup / else, with strict True/False ----------
def test_allergen_non_strict_continues_to_next_modifier():
    o = order(customizations=[{"type": "allergen_alert", "cost": 0.0},
                              {"type": "standard", "cost": 1.0}])
    assert total([o])["total"] == 5.5


def test_allergen_strict_zeroes_item_and_breaks():
    o = order(strict_allergy=True,
              customizations=[{"type": "allergen_alert", "cost": 0.0},
                              {"type": "standard", "cost": 5.0}])
    assert total([o]) == {"total": 0.0, "status": "NO_SALE"}


def test_strict_flag_without_allergen_has_no_effect():
    o = order(strict_allergy=True,
              customizations=[{"type": "standard", "cost": 1.0}])
    assert total([o])["total"] == 5.5


def test_strict_allergen_voids_only_its_own_order():
    bad = order(strict_allergy=True,
                customizations=[{"type": "allergen_alert", "cost": 0.0}])
    assert total([bad, order(size="small")])["total"] == 3.0


@pytest.mark.parametrize("cost, added", [
    (0.0, 0.0), (1.0, 1.0), (1.5, 1.5),   # <= cap (boundary 1.5)
    (1.51, 1.5), (4.0, 1.5),              # > cap
])
def test_syrup_cap_boundary(cost, added):
    o = order(customizations=[{"type": "syrup", "cost": cost}])
    assert total([o])["total"] == pytest.approx(4.5 + added)


def test_other_type_added_uncapped():
    o = order(customizations=[{"type": "extra_shot", "cost": 3.0}])
    assert total([o])["total"] == 7.5


# ---------- member discount ----------
def test_member_gets_ten_percent_off():
    assert total([order(is_member=True)])["total"] == pytest.approx(4.05)


def test_non_member_pays_full():
    assert total([order(is_member=False)])["total"] == 4.5


def test_member_discount_applies_after_customizations():
    o = order(is_member=True, customizations=[{"type": "standard", "cost": 1.5}])
    assert total([o])["total"] == pytest.approx(5.4)


# ---------- tax ----------
def test_tax_applied_and_rounded():
    assert total([order()], 0.0825)["total"] == round(4.5 * 1.0825, 2)


# ---------- final status: >4 rejected / ==0 / completed (boundary 4 vs 5) ----------
def test_exactly_four_rejections_not_audited():
    orders = [order(size="x") for _ in range(4)] + [order()]
    assert total(orders)["status"] == "COMPLETED"


def test_five_rejections_triggers_audit():
    orders = [order(size="x") for _ in range(5)] + [order()]
    assert total(orders) == {"total": 4.5, "status": "AUDIT_REJECTED"}


def test_audit_takes_priority_over_no_sale():
    orders = [order(size="x") for _ in range(5)]
    assert total(orders) == {"total": 0.0, "status": "AUDIT_REJECTED"}


def test_rejections_counted_across_modifiers():
    o = order(customizations=[{"type": "standard", "cost": -1}] * 3
              + [{"type": "allergen_alert", "cost": 0}] * 2)
    assert total([o])["status"] == "AUDIT_REJECTED"


# ---------- espresso machine ----------
def test_espresso_none_is_no_data():
    assert check_espresso_machine(None) == "NO_DATA"


def test_espresso_empty_list_is_no_data():
    assert check_espresso_machine([]) == "NO_DATA"


def test_espresso_empty_cycle_is_optimal():
    assert check_espresso_machine([[]]) == "OPTIMAL"


def test_espresso_exactly_96_is_not_overheat():
    assert check_espresso_machine([[96.0, 96.0, 96.0]]) == "OPTIMAL"


def test_espresso_just_above_96_twice_shuts_down():
    assert check_espresso_machine([[96.1, 96.1]]) == "SHUTDOWN"


def test_espresso_single_overheat_ok():
    assert check_espresso_machine([[97.0]]) == "OPTIMAL"


def test_espresso_streak_reset_by_normal_reading():
    assert check_espresso_machine([[97.0, 90.0, 97.0, 90.0]]) == "OPTIMAL"


def test_espresso_streak_does_not_carry_across_cycles():
    assert check_espresso_machine([[97.0], [97.0]]) == "OPTIMAL"


def test_espresso_shutdown_in_later_cycle():
    assert check_espresso_machine([[90.0], [97.0, 97.0]]) == "SHUTDOWN"


def test_espresso_shutdown_stops_at_first_bad_cycle():
    assert check_espresso_machine([[98.0, 99.0], [90.0]]) == "SHUTDOWN"
