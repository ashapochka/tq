# Acceptance: gate-script-coverage

## Outcome

- **The gate now covers the scripts.** `uv run pytest --cov` measures `src/tq` and `scripts/` together, including scripts that tests run as subprocesses, and fails below 100% branch coverage. Losing a test anywhere in the product or the helper scripts now fails the gate (B-26).
- **The scripts are type-checked.** `uv run mypy` checks `src/` and `scripts/` strictly (your G1 answer 2). The 3 errors in `scripts/qa_lib/sandbox.py` were fixed without suppressions.
- **The gate guards itself.** `tests/unit/test_coverage_gate.py` fails if any coverage, mypy or pytest setting is loosened, if another config file would override `pyproject.toml`, or if a coverage pragma has no reason. 8 mutations confirm it.
- **Nothing in `tq` changed.** No line was deleted or excluded to reach 100%: every gap got a test.

## Demo

```
$ uv run pytest --cov -q
TOTAL                                 2195      0    566      0   100%
Required test coverage of 100.0% reached. Total coverage: 100.00%
1430 passed

$ uv run mypy
Success: no issues found in 54 source files        (was 28: src only)
```

Before this change, the same suite reported `qa_run.py`, `spec_review_candidates.py`, `check_traceability.py` and `qa_lib/explore.py` at 0%, because their tests run them as subprocesses.

## Gates

- `ruff check` and `ruff format --check` (`--no-cache`): clean.
- `mypy`: no issues in 54 source files (`src/` and `scripts/`).
- `pytest --cov`: **1430 passed**, 0 failed; branch coverage **100.00%** (2195 statements, 566 branches) against the new 100% floor.
- `check_traceability.py`: OK. `openspec validate --all --strict`: 8 passed.
- The fitness test also passes on Python 3.10, the supported minimum: 7 passed.
- Architecture: no structural trigger, so no review.
- QA: scripted `--since HEAD` 3 of 3 passed; full pack 56 scenarios, 52 passed, 4 known, 0 failed; defects 4 open, 0 blocking.
- Mutations: 8 run, all caught.
  - **The first five were proposed by the code review.** Before the fixes, four survived: an `omit` entry, mypy `strict = false`, an extra exclusion pattern, and `# pragma nocover`. The fifth (unsorted scenario files) was caught, but by luck of the filesystem's order.
  - **Three came from the second review:** a mypy override, the list form of `addopts`, and a `.coveragerc`. All were caught.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect `decide` | opus / medium | ADR-18 draft + 2 | 2 | 0 | 0 (the floor was your G1 choice) | 0 |
| test writer (general-purpose) | sonnet / medium | – (made 21 tests) | – | – | – | – |
| code-reviewer, first pass | opus / high | 8 (2 major) + 3 seen in passing | 8 | 1 (B-32) | 0 | 2 |
| code-reviewer, fixes pass | opus / high | 3 new (1 major) | 3 | 0 | 0 | 0 |
| qa-engineer | sonnet / high | 0 defects, 3 notes, +2 scenarios | 0 | 2 (B-20, B-31) | 0 | 1 |

## Findings

**Architect:**
- F-01: ADR-05's floor could not be edited in place, so ADR-18 supersedes it.
- F-02: no test held the coverage settings. The fitness test was written.

**Code review, first pass (all auto-fixed):**
- F-01 (major): the fitness test missed `omit` and `include`, extra exclusions, mypy `strict` and `exclude`, and pytest `addopts` overrides. Now checked; the surviving mutations are now caught.
- F-02 (major): the pragma check missed spellings coverage accepts and `# pragma: no branch`. Now matched.
- F-03: the fitness test skipped silently on Python 3.10. It no longer skips.
- F-04: the file-order test could pass by luck. It now writes nine files in reverse.
- F-05: the explore timeout test used 0.5 s for a command that must finish, which could flake. It now uses 2 s.
- F-06: the design read as a plan. It now describes what was built.
- F-07: the README Types row now names `src/` and `scripts/`.
- F-08: a dense comprehension became a plain loop.

**Code review, seen in passing:**
- The QA sandbox imports test helpers, and `mypy_path = "tests"` now records that: **backlog B-32**.
- ADR-18 restates all of ADR-05: **dismissed**, because the ADR rules allow only whole-record supersession, and the architect advised against a partial-supersession rule.
- B-29 and B-30 (your request today) land in this change's commit: noted.

**Code review, fixes pass (auto-fixed; these fixes were checked by gates and mutations, not by a third review, as the lifecycle says):**
- F-09 (major): a plain `import tomllib` broke test collection on Python 3.10, the minimum ADR-01 supports. Fixed with a development-only `tomli` backport for 3.10, which ADR-01 allows because it limits only run-time dependencies. Verified on a real 3.10.
- F-10: the list form of `addopts`, `--cov-config`, mypy overrides, and config files that take priority over `pyproject.toml`. All are now checked. `--no-cov-on-fail` is no longer mistaken for `--no-cov`.
- F-11: an ambiguous note in the design. Reworded.

**QA notes:**
- `@env` applies to the whole scenario, which `qa/README.md` does not say. So "change the time zone partway" sessions cannot be scripted: **backlog**, added to B-20.
- `--explore` prints nothing for a heading without an ID: already in B-20, **dismissed** as a duplicate.
- `tq add` with a closed output is unspecified (it stores and exits 141, or stops at the prompt): **backlog B-31** (spec).

QA added QA-055 and QA-056, about the scope of `@stdin` and `@stdout-closed`. Both pass.

## Decisions for you

1. **ADR-18 (proposed): "Specs are the contract; tests come first, in three layers; the product and its scripts are fully branch-covered and type-checked".** I recommend accepting it; it records your G1 answers (100%, mypy on scripts). On "accept", ADR-18 gets `supersedes: ADR-05`, and ADR-05 becomes `superseded`.

## Team cost

API list-price equivalents, from `agent_costs.py report --change gate-script-coverage`:

| Agent | Model | Effort | Runs | Cost |
|---|---|---|---|---|
| code-reviewer (2 passes) | opus | high | 2 | 1.38 |
| qa-engineer | sonnet | high | 1 | 0.65 |
| test writer (general-purpose) | sonnet | medium | 1 | 0.60 |
| solution-architect `decide` | opus | medium | 1 | 0.44 |
| **Agents** | | | 5 | **3.07** |

**Lead** (this session): 98.02 in total over both models. Its opus part was 37.28 at the last report and is about 44.77 now. So about 7.50 since then, which covers closing add-team-profile, the backlog items and this change. The Lead is still about two thirds of the spend.

The test writer is the first maker agent to run, on sonnet: 21 tests for $0.60, every one of which the review found sound. It is a small data point for Stage 3.

## Tier changes

None since the last report.

Reply "accept", or say what to change.
