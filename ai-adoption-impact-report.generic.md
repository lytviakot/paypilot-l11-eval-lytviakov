# AI Adoption Impact Report: test assistant for `<module>`

> **How to use this template.** It measures whether a test-writing assistant helps on one module of your system. Fill the sections in order and do not open the assistant before section 1 is done. Every row needs a number, a file or a run output behind it; an empty cell is better than an invented number. A negative result is a valid result.

**System:** <name> · **Module under test:** `<path>` · **Date:** <date> · **Mandate:** <e.g. ship fast / zero regulatory risk> · **Author:** <name>
**Assistant:** <tool and model> · **What the assistant saw:** <module code only / code + requirements / …> · **Starting commit:** <SHA before your first commit>

---

## Prediction (before section 1)

| What is predicted | Prediction | Measured |
| --- | --- | --- |
| Mutants out of N killed by the manual set | | |
| Mutants out of N killed by the generated set | | |
| Class where each set is weaker (manual / generated) | | |

**Biggest gap and what it means:** <after section 6>

---

## 1. Manual baseline set

| Field | Value |
| --- | --- |
| Directory | `<tests/…>` |
| Test functions (a parametrized test counts as one) | |
| What from test-design theory was considered on purpose (e.g. a test exactly on a limit) | |
| Timer: start / finish | <hh:mm> / <hh:mm> |
| Actual time, min | <exact number> |
| All tests green on the original code | yes / no |
| Where expected values come from | <requirements document, written into tests as literals> |
| Set commit | <SHA> |

| ID | Test name | Rule under test | Mutant class |
| --- | --- | --- | --- |
| M-01 | | | |

---

## 2. Mutant list

Choose 3–4 classes of defects that matter for the module (for example: a wrong configured value, a wrong limit, wrong arithmetic, a wrong result format) and 3 mutants per class. Commit the list before generation and do not change it afterwards.

**File:** `<mutant list>` · **Commit / date fixed:** <SHA> / <date> · **First mutant run:** <date, must be later>

| ID | Class | Change (original → mutant) | Location |
| --- | --- | --- | --- |
| | | | |

---

## 3. Review criteria and prompt

Commit both before the generated tests appear.

**Commit / date fixed:** <SHA> / <date>

| Criterion | Accept | Reject |
| --- | --- | --- |
| Oracle | expected value from the requirements, written into the test as a literal | expected value from the function output, from constants the code under test reads, or from a patched table |
| Assertion level | comparison with a concrete value | type check, not-null, "greater than zero" as the only check |
| Edge case | test exactly on a limit, or a test that does not claim to test a limit | test named as a limit test that stands far from the limit |
| Independence | result does not depend on test order or the clock | current time, state shared between tests |
| Name | name states the rule under test | `test_1`, `test_works` |
| Novelty | new input class or a new check of the result | same input class and same check with another number |

**Generation prompt** (verbatim):

```
<prompt>
```

---

## 4. Generation and coverage

| Field | Value |
| --- | --- |
| Generation command | |
| Deviations from the planned command | |
| Model | |
| Machine time on generation, min | |
| Generation cost, USD | |
| Test functions generated | |
| Generated set green on the original code | yes / no (red tests: …) |

| Set | Command | Line coverage of the module |
| --- | --- | --- |
| Manual | | % |
| Generated | | % |

---

## 5. Generation review log

One entry for every generated test, accepted ones included. Rewritten tests go into a separate directory with ids `R-01`, `R-02`, …; the generated file stays as generated, except for removing tests that are red on the original code (in a separate commit, logged as rejected).

| id | Test | Verdict | Criterion | Reason | Action | Minutes (review + rewrite) |
| --- | --- | --- | --- | --- | --- | --- |
| G-01 | | accepted / rejected | | | accepted / rejected / rewritten as R-… | |

**Log summary:**

| Measure | Value |
| --- | --- |
| Tests generated | |
| Accepted as is | |
| Rejected | |
| Rewritten out of the rejected | |
| Share rejected, % | |
| Most frequent rejection criterion | |
| Classes from accepted tests not in the manual set | |
| Review minutes, total | |
| Rewrite minutes, total | |

---

## 6. Result by mutant class

Same mutant list for all three sets.

| Mutant class | Manual | Generated | Combined |
| --- | --- | --- | --- |
| <class 1> | _/3 | _/3 | _/3 |
| <class 2> | _/3 | _/3 | _/3 |
| <class 3> | _/3 | _/3 | _/3 |
| <class 4> | _/3 | _/3 | _/3 |
| **Total of N** | | | |
| **Mutation score** | % | % | % |
| Line coverage (section 4) | % | % | — |

**Surviving mutants:** manual … · generated … · combined …

**The class of the survivors in one sentence:** <which class survived, in which set, and why>

**Class where the assistant is stronger than the author:** <…>

**Accepted tests only:** repeat the generated and combined runs with only the accepted generated tests. This shows what the assistant adds after review, not before it.

---

## 7. Price in two currencies

| Line | Manual set | Generated set |
| --- | --- | --- |
| Human time on writing, min | | 0 |
| Machine time on generation, min | — | |
| Generation cost, USD | — | |
| Human time on review and selection, min | 0 | |
| Human time on rewriting rejected tests, min | 0 | |
| **Total human minutes** | | |
| Mutants killed of N | | |

**What follows (one sentence):** <…>

---

## 8. AI Adoption Impact Report

The main number is the mutation score by class; time comes second and always next to review time.

### Block 1. What was measured

| Row | Content |
| --- | --- |
| 1. On what | <module, mutant list and its commit, fresh-clone commit, what the assistant saw> |
| 2. Number | <mutation score per set; share of rejected generated tests> |

### Block 2. Where it does not work and what it costs

| Row | Content |
| --- | --- |
| 3. Where it does not work | <mutant class and the set where it survived, not a list of IDs> |
| 4. Price | <human minutes per set, machine minutes, cost> |

### Block 3. Decision

| Row | Content |
| --- | --- |
| 5. What we do | <the assistant's role: what it writes, what people write and review> |
| 6. Mandate | <decision under each mandate that applies, with different actions> |
| 7. When we revisit | <events that change the decision: new model, change of the module, requirements given to the assistant, new mutant class> |

**Answer to "does anyone have a number?" in one sentence:** <…>

---

## 9. Residual risk

| Not covered | What happens | Why we live with it now | Defer or accept |
| --- | --- | --- | --- |
| | | | |

Typical rows: mutants that survived in every set; defect types outside the mutant list; one generation run only; verdicts from one reviewer.

---

## 10. AI declaration and chain-ready check

**AI declaration:** where AI was used: … · what from its output was rejected: section 5 · anything else: …

| Check on a fresh clone | Command | Passes |
| --- | --- | --- |
| Manual set | | yes / no |
| Generated set | | yes / no |
| Mutant run on the committed list | | yes / no |
