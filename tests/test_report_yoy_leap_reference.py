"""Daily N-1 comparison never coerces a leap day into February 28."""
from datetime import date

from google_ecommerce_mcp.report.sections import _by_day, _daily


def node(*pairs):
    return {"rows": [{"date": date, "purchaseRevenue": revenue} for date, revenue in pairs]}


def test_leap_reference_skips_unmatched_day_in_both_source_orders():
    cur = node(("2025-02-27", 100), ("2025-02-28", 200))
    reference = [("2024-02-27", 11), ("2024-02-28", 22), ("2024-02-29", 99)]
    for order in (reference, list(reversed(reference))):
        days, values = _daily(cur, node(*order), "revenue")
        assert days == [("2025-02-27", 100), ("2025-02-28", 200)]
        assert values == [11, 22]


def test_no_observed_28_february_is_a_gap_not_29_substitution():
    cur = node(("2025-02-27", 100), ("2025-02-28", 200))
    _, values = _daily(cur, node(("2024-02-27", 11), ("2024-02-29", 99)), "revenue")
    assert values == [11, None]
    _, absent = _daily(cur, node(("2024-02-29", 99)), "revenue")
    assert absent == []


def test_current_leap_day_remains_measurement_with_reference_gap():
    cur = node(("2024-02-28", 100), ("2024-02-29", 200), ("2024-03-01", 300))
    days, values = _daily(cur, node(("2023-02-28", 11), ("2023-03-01", 22)), "revenue")
    assert days == [("2024-02-28", 100), ("2024-02-29", 200), ("2024-03-01", 300)]
    assert values == [11, None, 22]


def test_out_of_range_reference_year_is_unknown():
    assert _by_day(node(("9999-12-31", 1)), "revenue", years=1) == {}
    assert _by_day(node(("2024-02-29", 99)), "revenue") == {date(2024, 2, 29): 99}


def test_last_representable_day_current_range_and_reference():
    cur = node(("9999-12-29", 100), ("9999-12-31", 300))
    ref = node(("9998-12-29", 11), ("9998-12-31", 33))
    days, values = _daily(cur, ref, "revenue")
    assert days == [("9999-12-29", 100), ("9999-12-30", None), ("9999-12-31", 300)]
    assert values == [11, None, 33]


def test_last_representable_day_only_or_unrepresentable_reference():
    assert _daily(node(("9999-12-31", 1)), node(("9998-12-31", 2)), "revenue") == ([], [])
    days, values = _daily(node(("9999-12-30", 2), ("9999-12-31", 3)),
                          node(("9999-12-31", 99)), "revenue")
    assert days == [("9999-12-30", 2), ("9999-12-31", 3)]
    assert values == []


def test_normal_cross_year_range_preserves_days_and_alignment():
    cur = node(("2025-12-30", 3), ("2026-01-02", 4))
    ref = node(("2024-12-31", 5), ("2025-01-02", 6))
    days, values = _daily(cur, ref, "revenue")
    assert days == [("2025-12-30", 3), ("2025-12-31", None),
                    ("2026-01-01", None), ("2026-01-02", 4)]
    assert values == [None, 5, None, 6]
