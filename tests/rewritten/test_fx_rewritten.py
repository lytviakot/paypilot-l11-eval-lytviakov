"""Tests rewritten from rejected generated tests (L11, step 5).

Expected values are numbers from the tariff table, not module constants.
Not part of the three mutant runs (manual / generated / all).
"""
import pytest

from app.engines import fx


def test_as_dict_rounds_floats_to_six_places_and_keeps_numbers():
    # R-01, rewritten from G-17: expected values written as literals
    d = fx.quote(1.234567891, "EUR", "EUR", "tier1").as_dict()
    assert d["amount"] == 1.234568
    assert d["mid_rate"] == 1.0
    assert d["spread_pct"] == 0.0
    assert d["allowance_total_eur"] == 500
    assert d["allowance_applied"] is True
    for key in ("amount", "gross_amount", "spread_amount", "final_amount"):
        assert isinstance(d[key], float)


def test_tier2_partial_allowance_charges_spread_only_on_excess():
    # R-02, rewritten from G-13: tier2, EUR 500 already used, EUR 1 000 now.
    # EUR 500 is still free, spread 0.9 % on the other EUR 500 only.
    q = fx.quote(1000, "EUR", "USD", "tier2", allowance_used_eur=500,
                 partial_allowance=True)
    gross = 1000 / 0.92
    assert q.allowance_applied is False
    assert q.spread_pct == 0.9
    assert q.spread_amount == pytest.approx(gross * 0.5 * 0.009)
    assert q.final_amount == pytest.approx(gross - gross * 0.5 * 0.009)
