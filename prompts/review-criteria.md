# Review criteria for generated tests (written before generation)

| Criterion | Accept | Reject |
| --- | --- | --- |
| Oracle | expected value is a number from the tariff table in the requirements, written into the test (`0.9`) | expected value taken from the function output, through `policy.…` or other constants the module reads, or from a table replaced with `monkeypatch` |
| Assertion level | comparison with a concrete value (levels 1–2 of the L03 ladder) | `isinstance`, `is not None`, `> 0` as the only check |
| Edge case | test exactly at the tier limit (EUR 500 / 1 000 / 5 000), or a test that does not claim to test the limit | test whose name or comment says it checks the limit (boundary, limit) but stands far from it |
| Independence | result does not depend on test order or the clock | `datetime.now()`, state shared between tests |
| Name | name states the rule under test | `test_quote_1`, `test_works` |
| Novelty | new input class or a new check of the result (a field not checked by the manual set or by already accepted tests) | same input class and same check with another number |

How to apply:

- Tests on exceptions and properties: the Oracle criterion does not apply; judge by Assertion level and Novelty. `pytest.raises(ValueError)` is level 1 (accept); `pytest.raises(Exception)` is rejected. A property that still holds on broken code is a weak assertion.
- Several violations: record the first one in table order.
- Several assertions: the verdict follows the check of the rule named in the test name; weak helper checks go into the reason.
- Service parameters (`spread_pct_override`, `partial_allowance`) and other functions (`mid_rate`, `transfer_fee`): same criteria; expected value computed with the module's own formula is Oracle, reject.
- Input built from module constants (for example "limit plus one"): passes Oracle; note in the reason that it is blind to limit mutants.
- Novelty is judged against the manual set and the generated tests accepted before it.
