import pytest

from app.engines import fx
from app.engines import policy

ALL_TIERS = list(policy.TIERS)
ALL_CURRENCIES = list(policy.RATES_TO_EUR.keys())
GENEROUS_TIER = max(ALL_TIERS, key=lambda t: policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[t])


def _unknown_currency():
    code = "ZZZ"
    while code in policy.RATES_TO_EUR:
        code += "Z"
    return code


def _unknown_tier():
    name = "unknown_tier"
    while name in policy.TIERS:
        name += "_x"
    return name


def _unknown_transfer_type():
    name = "unknown_transfer"
    while name in policy.TRANSFER_FEES:
        name += "_x"
    return name


def _identity_currency():
    # EUR->EUR conversion is identity, so amount == amount_eur exactly,
    # letting allowance-boundary tests avoid guessing to_eur's rounding.
    assert "EUR" in policy.RATES_TO_EUR
    return "EUR"


# ---- mid_rate ----

def test_mid_rate_same_currency_is_one():
    code = ALL_CURRENCIES[0]
    assert fx.mid_rate(code, code) == pytest.approx(1.0)


def test_mid_rate_matches_policy_ratio_for_all_pairs():
    assert len(ALL_CURRENCIES) >= 2
    for a in ALL_CURRENCIES:
        for b in ALL_CURRENCIES:
            if a == b:
                continue
            expected = policy.RATES_TO_EUR[a] / policy.RATES_TO_EUR[b]
            assert fx.mid_rate(a, b) == pytest.approx(expected)


def test_mid_rate_unknown_from_currency_raises():
    with pytest.raises(ValueError):
        fx.mid_rate(_unknown_currency(), ALL_CURRENCIES[0])


def test_mid_rate_unknown_to_currency_raises():
    with pytest.raises(ValueError):
        fx.mid_rate(ALL_CURRENCIES[0], _unknown_currency())


# ---- quote: validation ----

def test_quote_unknown_tier_raises():
    currency = ALL_CURRENCIES[0]
    with pytest.raises(ValueError):
        fx.quote(100.0, currency, currency, _unknown_tier())


def test_quote_unknown_currency_raises():
    tier = ALL_TIERS[0]
    with pytest.raises(ValueError):
        fx.quote(100.0, _unknown_currency(), ALL_CURRENCIES[0], tier)


# ---- quote: rate and gross amount ----

def test_quote_gross_amount_uses_mid_rate():
    if len(ALL_CURRENCIES) < 2:
        pytest.skip("need at least two currencies")
    a, b = ALL_CURRENCIES[0], ALL_CURRENCIES[1]
    tier = ALL_TIERS[0]
    amount = 10.0
    q = fx.quote(amount, a, b, tier)
    expected_rate = fx.mid_rate(a, b)
    assert q.mid_rate == pytest.approx(expected_rate)
    assert q.gross_amount == pytest.approx(amount * expected_rate)


# ---- quote: allowance boundary ----

def test_quote_within_allowance_boundary_has_zero_spread():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    q = fx.quote(allowance_total, currency, currency, tier)
    assert q.allowance_applied is True
    assert q.spread_pct == 0.0
    assert q.spread_amount == pytest.approx(0.0)
    assert q.final_amount == pytest.approx(q.gross_amount)
    assert q.allowance_total_eur == allowance_total
    assert q.allowance_used_before_eur == 0.0


def test_quote_exceeds_allowance_applies_full_spread():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    spread_pct = policy.FX_SPREAD_PCT[tier]
    currency = _identity_currency()
    amount = allowance_total + 100.0
    q = fx.quote(amount, currency, currency, tier)
    expected_spread_amount = q.gross_amount * spread_pct / 100.0
    assert q.allowance_applied is False
    assert q.spread_pct == pytest.approx(spread_pct)
    assert q.spread_amount == pytest.approx(expected_spread_amount)
    assert q.final_amount == pytest.approx(q.gross_amount - expected_spread_amount)


def test_quote_allowance_used_before_eur_counts_toward_threshold():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    used = allowance_total + 1.0
    q = fx.quote(1.0, currency, currency, tier, allowance_used_eur=used)
    assert q.allowance_applied is False
    assert q.allowance_used_before_eur == used


# ---- quote: spread_pct_override ----

def test_quote_spread_override_used_when_exceeding_allowance():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    amount = allowance_total + 50.0
    override = 2.5
    q = fx.quote(amount, currency, currency, tier, spread_pct_override=override)
    assert q.spread_pct == override
    assert q.spread_amount == pytest.approx(q.gross_amount * override / 100.0)


def test_quote_spread_override_ignored_when_within_allowance():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    q = fx.quote(allowance_total, currency, currency, tier, spread_pct_override=99.0)
    assert q.spread_pct == 0.0
    assert q.spread_amount == pytest.approx(0.0)


# ---- quote: partial_allowance ----

def _tier_with_positive_allowance_and_spread():
    for t in ALL_TIERS:
        if policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[t] > 0 and policy.FX_SPREAD_PCT[t] > 0:
            return t
    return None


def test_quote_partial_allowance_charges_only_excess_share():
    tier = _tier_with_positive_allowance_and_spread()
    if tier is None:
        pytest.skip("no tier with both positive allowance and spread available")
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    spread_pct = policy.FX_SPREAD_PCT[tier]
    currency = _identity_currency()
    allowance_used = allowance_total / 2.0
    amount = allowance_total
    q = fx.quote(amount, currency, currency, tier,
                 allowance_used_eur=allowance_used, partial_allowance=True)
    assert q.allowance_applied is False
    charged_share = 0.5
    expected_spread_amount = q.gross_amount * charged_share * spread_pct / 100.0
    assert q.spread_amount == pytest.approx(expected_spread_amount)
    assert q.final_amount == pytest.approx(q.gross_amount - expected_spread_amount)


def test_quote_partial_allowance_full_charge_when_allowance_exhausted():
    tier = _tier_with_positive_allowance_and_spread()
    if tier is None:
        pytest.skip("no tier with both positive allowance and spread available")
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    spread_pct = policy.FX_SPREAD_PCT[tier]
    currency = _identity_currency()
    amount = allowance_total + 20.0
    q = fx.quote(amount, currency, currency, tier,
                 allowance_used_eur=allowance_total + 1000.0, partial_allowance=True)
    expected_spread_amount = q.gross_amount * spread_pct / 100.0
    assert q.spread_amount == pytest.approx(expected_spread_amount)


def test_quote_partial_allowance_zero_amount_has_no_spread():
    tier = ALL_TIERS[0]
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    q = fx.quote(0.0, currency, currency, tier,
                 allowance_used_eur=allowance_total + 10.0, partial_allowance=True)
    assert q.spread_amount == 0.0
    assert q.final_amount == 0.0


def test_quote_partial_allowance_within_limit_behaves_like_full_allowance():
    tier = GENEROUS_TIER
    allowance_total = policy.FX_FREE_MONTHLY_ALLOWANCE_EUR[tier]
    currency = _identity_currency()
    q = fx.quote(allowance_total, currency, currency, tier, partial_allowance=True)
    assert q.allowance_applied is True
    assert q.spread_amount == pytest.approx(0.0)
    assert q.final_amount == pytest.approx(q.gross_amount)


# ---- FxQuote.as_dict ----

def test_as_dict_rounds_floats_and_preserves_other_types():
    tier = ALL_TIERS[0]
    currency = ALL_CURRENCIES[0]
    q = fx.quote(1.234567891, currency, currency, tier)
    d = q.as_dict()
    assert d["from_currency"] == currency
    assert d["to_currency"] == currency
    assert d["tier"] == tier
    assert isinstance(d["allowance_applied"], bool)
    assert d["allowance_applied"] == q.allowance_applied
    for key in ("amount", "mid_rate", "spread_pct", "allowance_total_eur",
                "allowance_used_before_eur", "gross_amount", "spread_amount",
                "final_amount"):
        assert d[key] == round(getattr(q, key), 6)


# ---- transfer_fee ----

def test_transfer_fee_unknown_type_raises():
    with pytest.raises(ValueError):
        fx.transfer_fee(100.0, _unknown_transfer_type())


def test_transfer_fee_matches_flat_plus_percent_formula():
    for transfer_type, (flat, pct) in policy.TRANSFER_FEES.items():
        amount = 1000.0
        result = fx.transfer_fee(amount, transfer_type)
        expected_total = round(flat + amount * pct / 100.0, 2)
        assert result == {
            "transfer_type": transfer_type,
            "amount_eur": amount,
            "flat_fee_eur": flat,
            "percent_fee": pct,
            "total_fee_eur": expected_total,
        }


def test_transfer_fee_zero_amount_is_just_flat_fee():
    transfer_type = next(iter(policy.TRANSFER_FEES))
    flat, _pct = policy.TRANSFER_FEES[transfer_type]
    result = fx.transfer_fee(0.0, transfer_type)
    assert result["total_fee_eur"] == round(flat, 2)
