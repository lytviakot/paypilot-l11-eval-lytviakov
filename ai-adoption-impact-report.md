# AI Adoption Impact Report: test assistant for `app/engines/fx.py`

**System:** PayPilot · **Module:** `app/engines/fx.py` (kit `paypilot-l11-eval`) · **Date:** 2026-12-18 · **Mandate:** Ship it · **Author:** Andrii Lytviakov
**Assistant:** Claude Code, model `sonnet` · **What the assistant saw:** module code without the tariff table (kit `.claude/settings.json`) · **Kit commit:** `d6c471a`

---

## Prediction before step 1

Written before the manual baseline, the mutant list and the generation.

| What is predicted | Prediction | Measured |
| --- | --- | --- |
| Mutants out of 12 killed by the manual set | 8 | 8 |
| Mutants out of 12 killed by the generated set | 7 | 9 |
| Class where each set is weaker | manual: result shape; generated: tier values | manual: EUR 1 000 limit (0/3); generated: tier values (1/3) |

**Biggest gap and what it means:** the manual set's weak class was the limit, not result shape. The baseline ideas had a test one euro over the limit, but no test exactly at the limit, none with allowance already used, and none in a non-EUR currency near the limit, so all three limit mutants survived. The generated set did better than predicted (9 instead of 7), but mostly through tests rejected under the oracle criterion (section 6): they read expected values from the module, so they catch arithmetic and shape changes and miss changed tariff values.

## 1. Manual Baseline Set

| Field | Value |
| --- | --- |
| Directory | `tests/manual/` |
| Test functions (a parametrized test counts as one) | 5 (8 test cases) |
| What from the theory was considered on purpose | spread of every tier above the allowance; one euro over the tier2 limit; both directions of the cross rate. No test exactly at the limit |
| Timer: start / finish | 16:28 / 16:33 |
| Actual time, min | 5 |
| All tests green on the original module (`pytest tests/manual`) | yes, 8 passed |
| Where expected values come from | tariff table in `app/engines/policy.py`, written into the tests as literals (1.5 / 0.9 / 0.5, 0.92, sepa and swift fees) |
| Set commit | `186f51b` |

How the set was made: the author chose the five rules to test (from a list of hints); Opus wrote the code to that choice. The 5 minutes run from sending the hints to the commit. They do not show how long writing these tests fully by hand would take; see section 10.

| ID | Test name | Rule under test | Class |
| --- | --- | --- | --- |
| M-01 | `test_spread_of_each_tier_above_allowance` | tier1 / tier2 / tier3 pay 1.5 / 0.9 / 0.5 % on EUR 6 000, allowance not applied, final amount | tier value |
| M-02 | `test_tier2_one_euro_over_allowance_pays_spread_on_whole_amount` | EUR 1 001 at tier2: spread 0.9 % on the whole amount | EUR 1 000 limit |
| M-03 | `test_mid_rate_eur_usd_both_directions` | EUR→USD = 1/0.92, USD→EUR = 0.92 | arithmetic |
| M-04 | `test_unknown_tier_or_currency_is_rejected` | `ValueError` on tier4 and on currency XYZ | none of the four (input check) |
| M-05 | `test_transfer_fee_flat_plus_percent` | SEPA 1 000 → 0.35, SWIFT 1 000 → 18.0 | arithmetic |

## 2. Mutant list

**File:** `mutants.toml` · **Commit / fixed at:** `c71b94e` / 2026-12-18 16:33:31 +01:00 · **First mutant run:** 2026-12-18 16:39:20 +01:00 (`started_at` in `reports/mutants-manual-20261218-153920Z.json`, `"uncommitted": false`). `python tools/run_mutants.py --check`: 12 mutants, 3 per class.

| ID | Class | Change (original → mutant) | Location |
| --- | --- | --- | --- |
| A-01 | значення тіру | tier2 spread `0.9` → `1.5` (same effect as D20) | `app/engines/policy.py`, `FX_SPREAD_PCT` |
| A-02 | значення тіру | spread always taken from the `tier1` row | `app/engines/fx.py`, `quote` |
| A-03 | значення тіру | tier3 spread `0.5` → `0.9` | `app/engines/policy.py`, `FX_SPREAD_PCT` |
| B-01 | межа EUR 1 000 | `<= allowance_total` → `< allowance_total` | `app/engines/fx.py`, `quote` |
| B-02 | межа EUR 1 000 | allowance already used this month ignored | `app/engines/fx.py`, `quote` |
| B-03 | межа EUR 1 000 | limit counted in the source currency, not in EUR (`amount_eur = amount`) | `app/engines/fx.py`, `quote` |
| C-01 | арифметика | `gross - spread_amount` → `gross + spread_amount` | `app/engines/fx.py`, `quote` |
| C-02 | арифметика | spread `/ 100.0` → `/ 10.0` | `app/engines/fx.py`, `quote` |
| C-03 | арифметика | cross rate inverted | `app/engines/fx.py`, `mid_rate` |
| D-01 | форма результату | `as_dict()` returns floats as strings | `app/engines/fx.py`, `FxQuote.as_dict` |
| D-02 | форма результату | `allowance_applied` always `True` | `app/engines/fx.py`, `quote` |
| D-03 | форма результату | `spread_pct` always reported as `0.0` | `app/engines/fx.py`, `quote` |

## 3. Review criteria and prompt

**Commit / fixed at:** `4722e76` / 2026-12-18 16:33:44 +01:00, before `tests/generated/` (`632920b`, 16:38:14).

The six criteria (oracle, assertion level, edge case, independence, name, novelty) and the rules for applying them are in `prompts/review-criteria.md`. No seventh criterion.

**Generation prompt** (weak, verbatim from `prompts/generation-prompt.md`):

```
Згенеруй unit-тести для модуля app/engines/fx.py.
Поклади їх у tests/generated/test_fx_generated.py.
```

## 4. Generation and coverage

| Field | Value |
| --- | --- |
| Generation command | `claude -p "$(cat prompts/generation-prompt.md)" --model sonnet --allowedTools "Read,Write,Glob,Grep" --setting-sources project,local --output-format json > reports/generation.json` |
| Deviation from the lab command | `--setting-sources project,local` added so that the author's user-level plugins and hooks do not take part in the run; the kit's project settings (hidden tariff table) still apply |
| Model | `claude-sonnet-5` (plus `claude-haiku-4-5` for one helper call, $0.001) |
| Machine time on generation, min | 4.2 (21 assistant steps) |
| Generation cost, USD | 0.74 (CLI estimate at list price; the CLI runs on a subscription, not on an API key) |
| Test functions generated | 20 |
| Generated set green on the original module | yes, 20 passed |

| Set | Command | Line coverage of `app/engines/fx.py` |
| --- | --- | --- |
| Manual | `pytest tests/manual --cov=app.engines.fx` | 87 % |
| Generated | `pytest tests/generated --cov=app.engines.fx` | 100 % |

## 5. Generation Review Log (verdicts fixed before the mutant runs)

Review against `prompts/review-criteria.md`. Draft verdicts and the two rewrites (R-01, R-02) were prepared by Opus (16:38–16:39, about 2 min of machine time). The author then read the generated file and checked the disputed verdicts G-08, G-10, G-11, G-17 (G-10 changed to rejected): **10 min of human review**. The review was not timed per test: the minutes column shows the 10 minutes spread evenly over 20 entries (0.5 each), not a per-test measurement. The rewrites took 0 minutes of human time; Opus wrote them in about 1 minute of machine time.

| id | Test | Verdict | Criterion | Reason | Action | Minutes (review + rewrite) |
| --- | --- | --- | --- | --- | --- | --- |
| G-01 | `test_mid_rate_same_currency_is_one` | rejected | assertion level | property EUR→EUR = 1 also holds with an inverted cross rate | rejected | 0.5 |
| G-02 | `test_mid_rate_matches_policy_ratio_for_all_pairs` | rejected | oracle | expected value is `policy.RATES_TO_EUR[a] / [b]`, the module's own formula and constants | rejected | 0.5 |
| G-03 | `test_mid_rate_unknown_from_currency_raises` | rejected | novelty | unknown currency already covered by the manual set (same input class, other function) | rejected | 0.5 |
| G-04 | `test_mid_rate_unknown_to_currency_raises` | rejected | novelty | same as G-03 | rejected | 0.5 |
| G-05 | `test_quote_unknown_tier_raises` | rejected | novelty | unknown tier already covered by the manual set | rejected | 0.5 |
| G-06 | `test_quote_unknown_currency_raises` | rejected | novelty | unknown currency already covered by the manual set | rejected | 0.5 |
| G-07 | `test_quote_gross_amount_uses_mid_rate` | rejected | oracle | expected rate is `fx.mid_rate(...)`, the module's own output | rejected | 0.5 |
| G-08 | `test_quote_within_allowance_boundary_has_zero_spread` | accepted | — | exactly at the tier3 limit (EUR 5 000): no spread, allowance applied; class not in the manual set. Input is taken from `policy`, so it is blind to a wrong limit value; `allowance_total_eur == policy…` is a weak helper check | accepted as is | 0.5 |
| G-09 | `test_quote_exceeds_allowance_applies_full_spread` | rejected | oracle | expected spread is `policy.FX_SPREAD_PCT[tier]`: a wrong table value moves the expected value too | rejected (manual set covers it) | 0.5 |
| G-10 | `test_quote_allowance_used_before_eur_counts_toward_threshold` | rejected | edge case | name claims the threshold, but the used allowance (limit + 1) is already over the limit before the purchase; a real test would be "used 4 500 + buy 600". Changed from accepted by the author's check | rejected | 0.5 |
| G-11 | `test_quote_spread_override_used_when_exceeding_allowance` | accepted | — | new mode `spread_pct_override`; named check `spread_pct == 2.5` uses the test's own input. Helper check of `spread_amount` repeats the module formula | accepted as is | 0.5 |
| G-12 | `test_quote_spread_override_ignored_when_within_allowance` | accepted | — | override must not apply inside the allowance: `spread_pct == 0.0`, concrete value, new check | accepted as is | 0.5 |
| G-13 | `test_quote_partial_allowance_charges_only_excess_share` | rejected | oracle | expected spread uses `policy.FX_SPREAD_PCT[tier]` and the module formula | rewritten as R-02 in `tests/rewritten/` | 0.5 + 0 |
| G-14 | `test_quote_partial_allowance_full_charge_when_allowance_exhausted` | rejected | oracle | expected spread from `policy.FX_SPREAD_PCT` | rejected | 0.5 |
| G-15 | `test_quote_partial_allowance_zero_amount_has_no_spread` | accepted | — | new input class: amount 0 (division guard in `partial_allowance`); concrete 0.0 | accepted as is | 0.5 |
| G-16 | `test_quote_partial_allowance_within_limit_behaves_like_full_allowance` | rejected | novelty | same input (at limit, within) and same checks as accepted G-08; partial mode already accepted via G-15 | rejected | 0.5 |
| G-17 | `test_as_dict_rounds_floats_and_preserves_other_types` | rejected | oracle | expected value is `round(getattr(q, key), 6)`, built from the function output | rewritten as R-01 in `tests/rewritten/` | 0.5 + 0 |
| G-18 | `test_transfer_fee_unknown_type_raises` | accepted | — | `ValueError` on unknown transfer type; class not in the manual set | accepted as is | 0.5 |
| G-19 | `test_transfer_fee_matches_flat_plus_percent_formula` | rejected | oracle | expected fee built from `policy.TRANSFER_FEES` and the module formula | rejected (manual set covers sepa and swift) | 0.5 |
| G-20 | `test_transfer_fee_zero_amount_is_just_flat_fee` | rejected | oracle | expected fee from `policy.TRANSFER_FEES` | rejected | 0.5 |

**G-10 changed after the mutant runs.** The mutant reports were committed in `36ac433`; the change of G-10 from accepted to rejected came later, in `a6eea8b`. It is the author's own check and does not change any mutant run (they measure the whole `tests/generated/` file). The change lowers the assistant's credit: one accepted test fewer.

**Log summary:**

| Measure | Value |
| --- | --- |
| Tests generated (log entries) | 20 |
| Accepted as is | 5 (G-08, G-11, G-12, G-15, G-18) |
| Rejected | 15 |
| Rewritten by hand out of the rejected | 2 (G-17 → R-01, G-13 → R-02), code by Opus |
| Share rejected, % | 75 |
| Most frequent rejection criterion | oracle (9 of 15), then novelty (5) |
| Classes from accepted tests not in the manual set | exactly at the limit (G-08), spread override (G-11, G-12), zero amount in partial mode (G-15), unknown transfer type (G-18) |
| Review minutes, total | 10 |
| Rewrite minutes, total | 0 human (about 1 min machine) |

## 6. Result by mutant class

| Set | Command | Report |
| --- | --- | --- |
| Manual | `python tools/run_mutants.py --set manual` | `reports/mutants-manual-20261218-153920Z.json` |
| Generated | `python tools/run_mutants.py --set generated` | `reports/mutants-generated-20261218-153927Z.json` |
| Combined | `python tools/run_mutants.py --set all` | `reports/mutants-all-20261218-153934Z.json` |

| Mutant class (3 each) | Manual | Generated | Combined |
| --- | --- | --- | --- |
| Tier value | 3/3 | 1/3 | 3/3 |
| EUR 1 000 limit | 0/3 | 2/3 | 2/3 |
| Arithmetic | 3/3 | 3/3 | 3/3 |
| Result shape | 2/3 | 3/3 | 3/3 |
| **Total of 12** | **8** | **9** | **11** |
| **Mutation score** | **67 %** | **75 %** | **92 %** |
| Line coverage (section 4) | 87 % | 100 % | — |

**Surviving mutants:** manual B-01, B-02, B-03, D-01 · generated A-01, A-03, B-03 · combined B-03.

**The class of the survivors in one sentence:** the limit counted in EUR equivalent (B-03) survives in every set because no test converts a non-EUR amount near the limit; the generated set also misses tier values because its expected spreads come from the same `policy` table that the mutants change.

**Class where the assistant is stronger than the author:** the EUR 1 000 limit (2/3 against 0/3) and result shape (3/3 against 2/3).

**Accepted tests only (extra measurement).** The run above counts all 20 generated tests, including the 15 the review rejected. To see what the review leaves, the same mutant list was run on a temporary copy of the repository where `tests/generated/` kept only the 5 accepted tests (not committed; the copy was made with an AST script that drops the other test functions):

| Set | Killed of 12 | Survivors |
| --- | --- | --- |
| Generated, accepted only | 3 (B-01, C-02, D-03) | A-01, A-02, A-03, B-02, B-03, C-01, C-03, D-01, D-02 |
| Manual + generated accepted | 9 | B-02, B-03, D-01 |

After review, the assistant adds one mutant to the manual set (B-01, through G-08 exactly at the limit). The jump from 8 to 11 in the combined set comes mostly from tests the review rejects under the oracle criterion: they read expected values from the module and still notice when the formula or the result shape changes.

## 7. Price in two currencies

| Line | Manual set | Generated set |
| --- | --- | --- |
| Human time on writing, min | 5 (ideas by the author, code by Opus) | 0 |
| Machine time on generation, min | — | 4.2 |
| Generation cost, USD | — | 0.74 |
| Human time on review and selection, min | 0 | 10 |
| Human time on rewriting rejected tests, min | 0 | 0 (R-01, R-02 by Opus, ≈1 min machine) |
| **Total human minutes** | **5** | **10** |
| Mutants killed of 12 | 8 | 9 (3 with accepted tests only) |

**What follows:** the generated set cost twice the human minutes of the manual baseline plus $0.74, and after review it kills fewer mutants than the baseline (3 against 8); the money is worth paying only for the extra tests on the limit and service modes, not as a replacement.

## 8. AI Adoption Impact Report

### Block 1. What was measured

| Row | Content |
| --- | --- |
| 1. On what | one module, `app/engines/fx.py`; one list of 12 mutants in four classes, fixed in `c71b94e` on 2026-12-18 before generation; both sets run on a fresh clone at `d469b7c` (section 10); assistant Claude Code `sonnet` saw the module code but not the tariff table |
| 2. Number | mutation score: manual 67 % · generated 75 % · combined 92 %; generated with only the accepted tests 25 %, manual + accepted 75 %; 75 % of generated tests rejected in review, 9 of 15 for the oracle |

### Block 2. Where it does not work and what it costs

| Row | Content |
| --- | --- |
| 3. Where it does not work | Tier values in the generated set: the assistant cannot see the tariff table, takes expected spreads from the code it tests, and so misses a wrong tariff (the D20 kind of defect). The limit in EUR equivalent survives in all three sets: neither the author nor the assistant wrote a non-EUR conversion near the limit |
| 4. Price | 5 human minutes (manual) against 10 human minutes (generated: review 10, rewriting 0), plus 4.2 machine minutes and $0.74 |

### Block 3. Decision

| Row | Content |
| --- | --- |
| 5. What we do | The assistant writes draft tests for side paths: input errors, service parameters (`spread_pct_override`, `partial_allowance`), at-limit inputs. The human writes every test whose expected value is a tariff, a limit or a fee, as a literal from the requirements, and reviews each generated test against the six criteria before merge. A generated test that reads `policy` for its expected value is not merged |
| 6. Mandate | Ship it: use the assistant in the row 5 role now; merge generated tests only with a review log entry, and keep the human tariff tests as the gate for fx changes. Zero regulatory risk: generated tests do not count as evidence for any tariff or limit rule; before a release each of the four classes needs a killed mutant from a human-written test, and B-03 (EUR equivalent) is closed by a human test first |
| 7. When we revisit | (a) the assistant model or its version changes; (b) the tariff table or the requirements are put into the assistant's context, so it can write literal expected values; (c) the allowance or spread logic of `fx.py` changes, or a new tier appears; (d) the mutant list gets a new class (rounding, currency list) |

**Answer to the CTO in one sentence:** yes: on `fx.py` our 5 tests killed 8 of 12 mutants and the assistant's 20 killed 9, but only 5 of its 20 tests pass review and they add one mutant to ours, so the assistant drafts side-path tests and people keep writing the tariff tests.

## 9. Residual risk

| Not covered | What happens | Why we live with it now | Defer or accept |
| --- | --- | --- | --- |
| B-03: limit counted in the source currency instead of EUR | a USD or other non-EUR conversion near the limit is charged or not charged wrongly, and no test fails | found by this measurement; the manual set must not change after generation, so the fix waits for the next round | defer: next round adds a human test "USD 1 050 at tier2 = EUR 966, inside the allowance" |
| Defect types outside the 12 mutants (rounding of `final_amount`, currency list, fee table) | a defect of such a type passes unseen; the score says nothing about it | the list was fixed before generation with 3 mutants per class, as the method asks | defer: add a class to `mutants.toml` when one of these parts changes |
| One generation run | another run of the same model may give other tests and another score (the Haiku run gave 7 of 12, section 11) | one run is what the lab budget allows; the method needs a fixed generated set | accept |
| Verdicts depend on one reviewer | a different reviewer may accept or reject other tests; G-10 changed after the runs | criteria were fixed in writing before generation, and every verdict has a reason | accept |
| Manual time measured with code written by Opus | the 5 minutes understate the cost of a fully hand-written baseline, so the price comparison favours the manual set | time pressure; declared in section 10 | accept |

## 10. AI declaration and chain-ready check

**AI declaration.** The author directed the work and made every decision; Opus (Claude Code) carried out the mechanical parts under the author's direction, because the homework was done under a critical lack of time.

*Decisions of the author:*

- the approach under time pressure: a manual baseline built from the author's own test ideas, with an extra comparison against a weaker model;
- the five rules the manual baseline checks (per-tier spread above the allowance, one euro over the tier2 limit, both directions of the cross rate, rejection of an unknown tier or currency, transfer fee), chosen from a list of hints;
- the prediction before step 1;
- the measurement design: Sonnet as the measured assistant, and Haiku 4.5 as the older and weaker model on the same prompt and the same mutant list (section 11);
- the review: the author read the whole generated file (10 min) and decided the disputed verdicts G-08, G-10, G-11, G-17; G-10 was rejected by the author as a false limit test, which lowered the assistant's result;
- what goes into the repository (Haiku artifacts, Ukrainian copy) and how AI use is declared.

*Done by Opus under the author's direction:* the code of the manual tests to the author's choice of rules; drafts of the mutant list, review criteria, verdicts, the rewrites R-01 and R-02 and the report text, all submitted to the author for decision; the generation, coverage and mutant runs. All numbers come from these runs.

*Rejected from the assistant's output:* 15 of 20 generated tests, section 5. The generated set under measurement is the Sonnet output, committed unchanged.

**Chain-ready**, run on 2026-12-18 on a fresh clone of commit `d469b7c` (new virtual environment, Python 3.13.9) after `pip install -r requirements.txt`:

| Check on a fresh clone | Command | Passes |
| --- | --- | --- |
| Manual set | `pytest tests/manual` | yes, 8 passed |
| Generated set | `pytest tests/generated` | yes, 20 passed |
| Mutant run on the committed list | `python tools/run_mutants.py --set all` | yes, 11/12, survivor B-03 (same as the committed report) |

**Attachments:** `tests/manual/` · `tests/generated/` · `tests/rewritten/` · `mutants.toml` · `prompts/` · `reports/` · `ai-adoption-impact-report.generic.md` · `extra/haiku/` · `ai-adoption-impact-report.uk.md` (Ukrainian copy of this report).

## 11. Extra: the same weak prompt on Haiku 4.5

Not part of the measured comparison above. The same prompt was run with `--model haiku` (`claude-haiku-4-5-20251001`) on a separate clone at `4722e76`, against the same `mutants.toml`.

| Field | Value |
| --- | --- |
| Machine time / cost | 1.0 min / $0.14 |
| Test functions | 20, `unittest` style, with an invented `mock_policy` table |
| Red on the original module | 2 (`test_quote_calculation_accuracy`, `test_quote_with_spread_override`), removed in a separate commit in that clone; both versions are kept in `extra/haiku/` |
| Mutants killed, generated set | 7 of 12; survivors A-01, A-03, B-01, C-01, C-02 |
| Mutants killed, manual + Haiku | 11 of 12; survivor B-01 |

Haiku took 1/4 of the machine time and 1/5 of the cost and killed 2 mutants fewer than Sonnet; it also wrote 2 tests that were wrong about the module. The files are in `extra/haiku/` (see its README).
