import pytest
from hypothesis import given, strategies as st
from processor import lookup_drink_code, calculate_average_shot_cost, parse_order_modifiers

@given(st.text() | st.none())
def test_lookup_drink_code_no_crash(s):
    try:
        lookup_drink_code(s)
    except Exception as e:
        pytest.fail(f"lookup_drink_code crashed on {s!r}: {type(e).__name__}: {e}")


@given(st.text() | st.none())
def test_calculate_average_shot_cost_safe(s):
    try:
        calculate_average_shot_cost(s)
    except Exception as e:
        pytest.fail(f"calculate_average_shot_cost crashed on {s!r}: {type(e).__name__}: {e}")


@given(st.text() | st.none())
def test_parse_order_modifiers_safe(s):
    try:
        parse_order_modifiers(s)
    except Exception as e:
        pytest.fail(f"parse_order_modifiers crashed on {s!r}: {type(e).__name__}: {e}")
