"""Incompatible N-1 dates must not create a significant change or reference chart."""
from google_ecommerce_mcp.report.i18n import fmt_money
from google_ecommerce_mcp.report.period import parse_periods, period_warnings
from google_ecommerce_mcp.report.render import build_context
from google_ecommerce_mcp.report.sections import render_kpi
from google_ecommerce_mcp.report.summary import build_messages


def payload(current=None, yoy=None):
    def node(start, revenue, orders):
        totals = {"purchaseRevenue": revenue, "ecommercePurchases": orders, "sessions": orders * 2}
        return {"currency": "EUR", "totals": totals,
                "rows": [{"date": start + "-01", **totals}, {"date": start + "-02", **totals}]}
    return {"meta": {"currency": "EUR"}, "periods": {"current": current, "yoy": yoy},
            "sources": {"ga4": {"kpi": {"current": node("2026-01", 500, 300),
                                        "yoy": node("2025-01", 100, 300)}}}}


class Capture:
    def __init__(self, data, lang):
        self.ctx = build_context(data, lang=lang)
        self.cards = []
        self.deltas = []
        self.reference = []
        self.svg = self

    def __getattr__(self, key):
        return getattr(self.ctx, key)

    def delta(self, *args, **kwargs):
        self.deltas.append(args)
        return "DELTA"

    def kpi_card(self, label, value, lines, **kwargs):
        self.cards.append((label, value, lines))
        return ""

    def sparkline(self, values, reference, **kwargs):
        self.reference.append(reference)
        return ""

    def headline(self, *args, **kwargs):
        return ""

    def figure(self, *args, **kwargs):
        return ""


def test_incompatible_or_unconfirmed_dates_keep_amount_without_conclusion():
    for lang, mismatch, unknown in [
        ("fr", "Période de comparaison (dates différentes)", "Période de comparaison (dates non confirmées)"),
        ("en", "Comparison period (different dates)", "Comparison period (dates not confirmed)"),
    ]:
        for period, label in [
            (["2025-01-01", "2025-12-31"], mismatch),
            (None, unknown),
        ]:
            data = payload(["2026-01-01", "2026-01-31"], period)
            msg = next(m for m in build_messages(data, lang) if m.key == "revenue")
            assert label in msg.detail and fmt_money(100, "EUR", lang) in msg.detail
            assert "%" not in msg.detail
            c = Capture(data, lang)
            render_kpi(data, c)
            assert label in c.cards[0][2][1] and fmt_money(100, "EUR", lang) in c.cards[0][2][1]
            assert "DELTA" not in c.cards[0][2][1] and not c.deltas
            assert c.reference and all(ref is None for ref in c.reference)


def test_comparable_calendar_month_preserves_change_and_reference():
    data = payload(["2026-01-01", "2026-01-31"], ["2025-01-01", "2025-01-31"])
    msg = next(m for m in build_messages(data, "en") if m.key == "revenue")
    assert "Same period last year" in msg.detail and "%" in msg.detail
    c = Capture(data, "en")
    render_kpi(data, c)
    assert "Same month 2025" in c.cards[0][2][1] and "DELTA" in c.cards[0][2][1]
    assert c.deltas and c.reference[0] == [100, 100]


def test_year_one_has_no_previous_year_and_does_not_raise():
    periods = parse_periods({"current": ["0001-12-01", "0001-12-07"], "yoy": ["0001-01-01", "0001-01-07"]})
    assert period_warnings(periods)
    ctx = build_context({"periods": {"current": ["0001-12-01", "0001-12-07"],
                                     "yoy": ["0001-01-01", "0001-01-07"]}}, lang="en")
    assert ctx.yoy_label_raw() == "Comparison period (different dates)"


def test_shifted_same_length_total_comparison_keeps_no_calendar_reference():
    data = payload(["2026-01-01", "2026-01-07"], ["2025-01-02", "2025-01-08"])
    c = Capture(data, "en")
    render_kpi(data, c)
    assert c.deltas and "DELTA" in c.cards[0][2][1]
    assert c.reference and all(ref is None for ref in c.reference)
