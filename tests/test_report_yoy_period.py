"""Year-on-year labels require comparable declared calendar windows."""
from google_ecommerce_mcp.report.period import parse_periods, period_warnings
from google_ecommerce_mcp.report.render import build_context


def periods(current, yoy):
    return {"current": current, "yoy": yoy}


def test_mismatched_year_on_year_length_is_warned_and_neutrally_labelled():
    raw = periods(["2026-01-01", "2026-01-31"], ["2025-01-01", "2025-12-31"])
    parsed = parse_periods(raw)
    assert len(period_warnings(parsed)) == 1
    assert build_context({"periods": raw}, lang="fr").yoy_label_raw() == "Période de comparaison (dates différentes)"
    assert build_context({"periods": raw}, lang="en").yoy_label_raw() == "Comparison period (different dates)"
    # The supplied dates are not rewritten or thrown away.
    assert parsed["yoy"].days == 365


def test_same_start_with_incompatible_end_not_a_comparable_window():
    raw = periods(["2026-06-05", "2026-06-11"], ["2025-06-05", "2025-06-30"])
    assert period_warnings(parse_periods(raw))
    raw = periods(["2026-06-05", "2026-06-11"], ["2025-06-05", "2025-06-05"])
    assert period_warnings(parse_periods(raw))


def test_calendar_month_must_remain_calendar_month():
    raw = periods(["2026-06-01", "2026-06-30"], ["2025-06-02", "2025-07-01"])
    assert period_warnings(parse_periods(raw))
    raw = periods(["2026-06-01", "2026-06-30"], ["2025-06-01", "2025-06-30"])
    assert not period_warnings(parse_periods(raw))
    assert build_context({"periods": raw}, lang="en").yoy_label_raw() == "Same month 2025"


def test_leap_month_and_same_length_shifted_windows_still_comparable():
    for cur, old in [
        (["2028-02-01", "2028-02-29"], ["2027-02-01", "2027-02-28"]),
        (["2026-06-05", "2026-06-11"], ["2025-06-06", "2025-06-12"]),
        (["2028-02-29", "2028-03-03"], ["2027-02-28", "2027-03-03"]),
    ]:
        assert not period_warnings(parse_periods(periods(cur, old)))
    assert not period_warnings(parse_periods({"current": ["2026-06-01", "2026-06-30"]}))
