"""Manual baseline for app/engines/fx.py (L11, step 1).

Expected values come from the tariff table (app/engines/policy.py),
written into the tests as numbers:
  spread 1.5 / 0.9 / 0.5 % for tier1 / tier2 / tier3,
  free allowance EUR 500 / 1 000 / 5 000,
  1 USD = 0.92 EUR, so 1 EUR = 1 / 0.92 USD,
  transfer fees: sepa 0.35 EUR flat, swift 15 EUR + 0.3 %.
"""
import pytest

from app.engines import fx

EUR_TO_USD = 1 / 0.92


@pytest.mark.parametrize("tier, spread", [
    ("tier1", 1.5),
    ("tier2", 0.9),
    ("tier3", 0.5),
])
def test_spread_of_each_tier_above_allowance(tier, spread):
    # EUR 6 000 is above the free allowance of every tier
    q = fx.quote(6000, "EUR", "USD", tier)
    assert q.spread_pct == spread
    assert q.allowance_applied is False
    assert q.final_amount == pytest.approx(6000 * EUR_TO_USD * (1 - spread / 100))


def test_tier2_one_euro_over_allowance_pays_spread_on_whole_amount():
    q = fx.quote(1001, "EUR", "USD", "tier2")
    assert q.allowance_applied is False
    assert q.spread_pct == 0.9
    assert q.gross_amount == pytest.approx(1001 * EUR_TO_USD)
    assert q.spread_amount == pytest.approx(1001 * EUR_TO_USD * 0.009)
    assert q.final_amount == pytest.approx(1001 * EUR_TO_USD * 0.991)


def test_mid_rate_eur_usd_both_directions():
    assert fx.mid_rate("EUR", "USD") == pytest.approx(1 / 0.92)
    assert fx.mid_rate("USD", "EUR") == pytest.approx(0.92)


def test_unknown_tier_or_currency_is_rejected():
    with pytest.raises(ValueError):
        fx.quote(100, "EUR", "USD", "tier4")
    with pytest.raises(ValueError):
        fx.quote(100, "EUR", "XYZ", "tier2")


@pytest.mark.parametrize("transfer_type, amount, total", [
    ("sepa", 1000, 0.35),
    ("swift", 1000, 18.0),  # 15 + 1000 * 0.3 %
])
def test_transfer_fee_flat_plus_percent(transfer_type, amount, total):
    fee = fx.transfer_fee(amount, transfer_type)
    assert fee["total_fee_eur"] == total
