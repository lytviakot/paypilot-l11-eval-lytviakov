# Extra run: the same weak prompt on Haiku 4.5

Not part of the measured comparison in the report (section 11 there). Kept for reference.

How it was made: a separate clone of this repository at `4722e76` (criteria and prompt committed, no generated tests yet), then

```
claude -p "$(cat prompts/generation-prompt.md)" --model haiku --allowedTools "Read,Write,Glob,Grep" --setting-sources project,local --output-format json > reports/generation-haiku.json
```

The model resolved to `claude-haiku-4-5-20251001`: 1.0 min of machine time, $0.14, 20 test functions.

| File | What it is |
| --- | --- |
| `test_fx_haiku_as_generated.py` | the generated file as written; 2 tests are red on the original module |
| `test_fx_haiku.py` | the same file with the 2 red tests removed (`test_quote_calculation_accuracy`, `test_quote_with_spread_override`); this set was run against the mutants |
| `reports/generation-haiku.json` | CLI output of the generation |
| `reports/mutants-generated-…json` | Haiku set alone: 7 of 12 killed, survivors A-01, A-03, B-01, C-01, C-02 |
| `reports/mutants-all-…json` | manual set + Haiku set: 11 of 12, survivor B-01 |

The files are outside `tests/`, so `pytest` and `tools/run_mutants.py` in this repository do not pick them up. To run the cleaned set on the original module: `pytest extra/haiku/test_fx_haiku.py` (21 passed).

The mutant reports were made in the separate clone, where this file sat at `tests/generated/test_fx_generated.py`.
