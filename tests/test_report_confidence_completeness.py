"""Confidence cannot be high when date-range completeness is unproved (no network)."""
from google_ecommerce_mcp.report import confidence as conf


def test_settling_high_volume_is_not_high_confidence():
    assessment = conf.assess(complete=False, count=900)
    assert assessment.level == conf.MEDIUM
    assert assessment.score == 0.76
    assert "data_settling" in assessment.reasons


def test_unknown_or_malformed_completeness_cannot_be_high():
    for value in (None, "true", 1, [], {}):
        assessment = conf.assess(complete=value, count=900)
        assert assessment.level == conf.MEDIUM
        assert assessment.score == 0.88
        assert "completeness_unknown" in assessment.reasons
    # In particular, a source with no reported volume cannot invent completeness.
    assert conf.assess(complete=None).level == conf.MEDIUM


def test_existing_complete_low_volume_and_provenance_policy_preserved():
    assert conf.assess(complete=True, count=900).level == conf.HIGH
    assert conf.assess(complete=True, count=30).level == conf.MEDIUM
    assert conf.assess(complete=False, count=30).level == conf.LOW
    assert conf.assess(complete=True, count=499).level == conf.MEDIUM
    assert conf.assess(complete=True, count=500).level == conf.HIGH
    assert conf.assess(complete=True, count=900, partial=True).level == conf.MEDIUM
    assert conf.assess(complete=True, count=900, claimed=True).level == conf.MEDIUM
    assert conf.assess(complete=True, count=900, combined=True).level == conf.MEDIUM
    assert conf.assess(error=True).level == conf.LOW
