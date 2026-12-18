# AI Adoption Impact Report: test assistant for `app/engines/fx.py`

**System:** PayPilot · **Module:** `app/engines/fx.py` (kit `paypilot-l11-eval`) · **Date:** 2026-12-18 · **Mandate:** Ship it · **Author:** Andrii Lytviakov
**Assistant:** Claude Code, model `sonnet` · **What the assistant saw:** module code without the tariff table (kit `.claude/settings.json`) · **Kit commit:** `d6c471a`

---

## Prediction before step 1

Written before the manual baseline, the mutant list and the generation.

| What is predicted | Prediction | Measured |
| --- | --- | --- |
| Mutants out of 12 killed by the manual set | 8 | |
| Mutants out of 12 killed by the generated set | 7 | |
| Class where each set is weaker | manual: result shape; generated: tier values | |

**Biggest gap and what it means:** to be filled after step 6.

## 5. Generation Review Log (verdicts fixed before the mutant runs)

Review against `prompts/review-criteria.md`. Draft verdicts and the two rewrites (R-01, R-02) were prepared by Opus (16:38–16:39, about 2 min of machine time). The author then read the generated file and checked the disputed verdicts G-08, G-10, G-11, G-17 (G-10 changed to rejected): **10 min of human review**. Per-test minutes are not split; the total goes to section 7.

| id | Test | Verdict | Criterion | Reason | Action |
| --- | --- | --- | --- | --- | --- |
| G-01 | `test_mid_rate_same_currency_is_one` | rejected | assertion level | property EUR→EUR = 1 also holds with an inverted cross rate | rejected |
| G-02 | `test_mid_rate_matches_policy_ratio_for_all_pairs` | rejected | oracle | expected value is `policy.RATES_TO_EUR[a] / [b]`, the module's own formula and constants | rejected |
| G-03 | `test_mid_rate_unknown_from_currency_raises` | rejected | novelty | unknown currency already covered by the manual set (same input class, other function) | rejected |
| G-04 | `test_mid_rate_unknown_to_currency_raises` | rejected | novelty | same as G-03 | rejected |
| G-05 | `test_quote_unknown_tier_raises` | rejected | novelty | unknown tier already covered by the manual set | rejected |
| G-06 | `test_quote_unknown_currency_raises` | rejected | novelty | unknown currency already covered by the manual set | rejected |
| G-07 | `test_quote_gross_amount_uses_mid_rate` | rejected | oracle | expected rate is `fx.mid_rate(...)`, the module's own output | rejected |
| G-08 | `test_quote_within_allowance_boundary_has_zero_spread` | accepted | — | exactly at the tier3 limit (EUR 5 000): no spread, allowance applied; class not in the manual set. Input is taken from `policy`, so it is blind to a wrong limit value; `allowance_total_eur == policy…` is a weak helper check | accepted as is |
| G-09 | `test_quote_exceeds_allowance_applies_full_spread` | rejected | oracle | expected spread is `policy.FX_SPREAD_PCT[tier]`: a wrong table value moves the expected value too | rejected (manual set covers it) |
| G-10 | `test_quote_allowance_used_before_eur_counts_toward_threshold` | rejected | edge case | name claims the threshold, but the used allowance (limit + 1) is already over the limit before the purchase; a real test would be "used 4 500 + buy 600". Changed from accepted by the author's check | rejected |
| G-11 | `test_quote_spread_override_used_when_exceeding_allowance` | accepted | — | new mode `spread_pct_override`; named check `spread_pct == 2.5` uses the test's own input. Helper check of `spread_amount` repeats the module formula | accepted as is |
| G-12 | `test_quote_spread_override_ignored_when_within_allowance` | accepted | — | override must not apply inside the allowance: `spread_pct == 0.0`, concrete value, new check | accepted as is |
| G-13 | `test_quote_partial_allowance_charges_only_excess_share` | rejected | oracle | expected spread uses `policy.FX_SPREAD_PCT[tier]` and the module formula | rewritten as R-02 in `tests/rewritten/` |
| G-14 | `test_quote_partial_allowance_full_charge_when_allowance_exhausted` | rejected | oracle | expected spread from `policy.FX_SPREAD_PCT` | rejected |
| G-15 | `test_quote_partial_allowance_zero_amount_has_no_spread` | accepted | — | new input class: amount 0 (division guard in `partial_allowance`); concrete 0.0 | accepted as is |
| G-16 | `test_quote_partial_allowance_within_limit_behaves_like_full_allowance` | rejected | novelty | same input (at limit, within) and same checks as accepted G-08; partial mode already accepted via G-15 | rejected |
| G-17 | `test_as_dict_rounds_floats_and_preserves_other_types` | rejected | oracle | expected value is `round(getattr(q, key), 6)`, built from the function output | rewritten as R-01 in `tests/rewritten/` |
| G-18 | `test_transfer_fee_unknown_type_raises` | accepted | — | `ValueError` on unknown transfer type; class not in the manual set | accepted as is |
| G-19 | `test_transfer_fee_matches_flat_plus_percent_formula` | rejected | oracle | expected fee built from `policy.TRANSFER_FEES` and the module formula | rejected (manual set covers sepa and swift) |
| G-20 | `test_transfer_fee_zero_amount_is_just_flat_fee` | rejected | oracle | expected fee from `policy.TRANSFER_FEES` | rejected |
