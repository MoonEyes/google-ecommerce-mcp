"""The decision list must use eligible SEO movers before ranking."""
from google_ecommerce_mcp.report.summary import build_decisions


def data(cur_truncated, prev_truncated):
    def row(query, clicks):
        return {"query": query, "clicks": clicks, "impressions": 1000, "position": 5}

    cur = [row("known winner", 45), row("known loser", 20)]
    prev = [row("known winner", 10), row("known loser", 50)]
    cur += [row(f"new {i:02}", 1000 + i) for i in range(25)]
    prev += [row(f"gone {i:02}", 1000 + i) for i in range(25)]
    return {"sources": {"search_console": {"queries": {
        "current": {"rows": cur, "truncated": cur_truncated},
        "previous": {"rows": prev, "truncated": prev_truncated},
    }}}}


def test_truncated_decisions_keep_actual_movements():
    for lang in ("fr", "en"):
        steps = build_decisions(data(True, True), lang)
        assert len(steps) == 2
        assert "known loser" in steps[0]
        assert "known winner" in steps[1]


def test_asymmetric_truncation_and_full_lists():
    for cur, prev, expected_lose, expected_win in [
        (True, False, "known loser", "new 24"),
        (False, True, "gone 24", "known winner"),
        (False, False, "gone 24", "new 24"),
    ]:
        steps = build_decisions(data(cur, prev), "en")
        assert len(steps) == 2
        assert expected_lose in steps[0]
        assert expected_win in steps[1]
