"""Search Console: truncate the list of eligible movers, not the list of uncertain absences."""
from google_ecommerce_mcp.report.sections import seo


class Capture:
    lang = "en"

    def __init__(self):
        self.svg = self
        self.movers = []

    def prev_label_raw(self):
        return "Previous period"

    def esc(self, value):
        return str(value)

    integer = esc
    value_or_na = esc

    def number(self, value, _digits):
        return str(value)

    def na(self):
        return "—"

    def delta(self, *_args):
        return ""

    def t(self, key, **_kwargs):
        return key

    def table(self, *_args, **_kwargs):
        return ""

    def figure(self, *_args, **_kwargs):
        return ""

    def diverging_bars(self, winners, losers, **_kwargs):
        self.movers.append((winners, losers))
        return ""


def row(query, clicks):
    return {"query": query, "clicks": clicks, "impressions": 1000, "position": 5}


def input_nodes(cur_trunc, prev_trunc):
    current = [row("known winner", 45), row("known loser", 20)]
    previous = [row("known winner", 10), row("known loser", 50)]
    current += [row(f"new {i:02}", 1000 + i) for i in range(25)]
    previous += [row(f"gone {i:02}", 1000 + i) for i in range(25)]
    return {"rows": current, "truncated": cur_trunc}, {"rows": previous, "truncated": prev_trunc}


def test_truncated_both_sides_keep_actual_movements():
    ctx = Capture()
    cur, prev = input_nodes(True, True)
    seo._queries(ctx, cur, prev, None)
    assert len(ctx.movers) == 1
    winners, losers = ctx.movers[0]
    assert [(label, diff) for label, diff, _ in winners] == [("known winner", 35)]
    assert [(label, diff) for label, diff, _ in losers] == [("known loser", -30)]


def test_only_current_truncated_new_queries_still_eligible():
    ctx = Capture()
    cur, prev = input_nodes(True, False)
    seo._queries(ctx, cur, prev, None)
    winners, losers = ctx.movers[0]
    assert [label for label, _, _ in winners] == [f"new {i:02}" for i in range(24, 19, -1)]
    assert [(label, diff) for label, diff, _ in losers] == [("known loser", -30)]


def test_only_previous_truncated_disappeared_queries_still_eligible():
    ctx = Capture()
    cur, prev = input_nodes(False, True)
    seo._queries(ctx, cur, prev, None)
    winners, losers = ctx.movers[0]
    assert [(label, diff) for label, diff, _ in winners] == [("known winner", 35)]
    assert [label for label, _, _ in losers] == [f"gone {i:02}" for i in range(24, 19, -1)]


def test_complete_lists_keep_original_top_five():
    ctx = Capture()
    cur, prev = input_nodes(False, False)
    seo._queries(ctx, cur, prev, None)
    winners, losers = ctx.movers[0]
    assert [label for label, _, _ in winners] == [f"new {i:02}" for i in range(24, 19, -1)]
    assert [label for label, _, _ in losers] == [f"gone {i:02}" for i in range(24, 19, -1)]
