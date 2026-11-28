# Acceptance: fix-lead-commands

## Outcome

`tq` itself is unchanged. The team's tooling:

- The real-data guard reads quoted text and here-documents as data, so writing a file with
  `cat > f <<'EOF'` no longer stops you with a question. It now catches runs that passed
  before: `bash -c`, `sh -c`, `eval`, `python -c`, a here-document fed to a shell or Python,
  `"$(...)"` and backticks, `xargs`, `timeout`, `find -exec/-execdir/-ok/-okdir`, `#` comments
  hiding a later command, and wrapper options with values (`nice -n 10`, `sudo -u me`,
  `timeout --signal KILL`), a `$(...)` in an unquoted here-document even after an apostrophe,
  and a comment that only mentions `XDG_DATA_HOME`.
- The makers may run `ruff check --fix` and `ruff format` on paths inside their own lane.
- `review_diff.py full|since ... -- <path>...` limits the diff to those paths; the prompt
  audit uses it.
- Harvest reports a failed ledger or work-records write in one line and exits 3.
- The gate command reads output as UTF-8; the fingerprint command shows git's own error.
- New checks: `PLAN.md` names every open backlog item once with exactly one change next or in
  progress (`tests/unit/test_plan.py`); every open defect names `deferred` or `fixing`, and a
  fixed one of an archived change names `deferred` (B-36); the estimates and move-guard
  checks are pinned.
- Dropped by your choice at PROPOSE: the backlog listing script (B-14's part of B-46).

## Demo

No `tq` run (the product is unchanged). The tooling, from the project folder:

```
$ uv run python scripts/review_diff.py full HEAD demo.diff demo.snap -- qa/README.md
wrote demo.diff: 1 files, +10 -1

# runs_tq_without_sandbox(command): True means the guard asks
False  "cat > notes.md <<'EOF'\ntq add milk\nit's here\nEOF"
True   "bash -c 'tq list'"
True   'echo "$(tq list)"'
True   'ls | xargs -n1 tq rm'
False  "XDG_DATA_HOME=/tmp/x bash -c 'tq list'"
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.16ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  402 files already formatted
ok    mypy                    0.3s  Success: no issues found in 78 source files
ok    pytest --cov           52.5s  3034 passed in 51.78s | TOTAL 3264 0 856 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA (run R-15): scripted pass 82 of 82 passed; after each fixes round (L-34) `--all` 82 of 82
passed, `--check-defects` 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (3 runs, the third stopped by the user) | opus / high | 12 | 12 | 0 | 0 | 0 |
| prompt-audit, general-purpose (2 runs) | opus / high | 7 | 7 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 5 observations | 0 | 0 | 0 | 5 |
| solution-architect | not run | no TRIGGER | – | – | – | – |
| ux-reviewer | not run | no user-visible text path | – | – | – | – |

## Findings

Code review, first pass:
- F-01 major, correctness: substitutions in an unquoted here-document body were dropped (a regression). Auto-fixed: they are read as commands; rows added.
- F-02 major, correctness: `#` swallowed the rest of the command (pre-existing). Auto-fixed: comments off in the reader; rows added.
- F-03 major, correctness: long wrapper options and `nice`/`sudo`/`env`/`exec` values hid the command. Auto-fixed: a wrapper table with valued options; rows added.
- F-04 minor, test-weakness: three `find` runners untested. Auto-fixed: rows; the mutation `_FIND_RUNNERS = {"-exec"}` now fails 3 tests.
- F-05 minor, correctness: a part of a change name passed as `fixing`/`fixed-in`. Auto-fixed by the test engineer: exact or date-prefixed match.
- F-06 minor, docs: PLAN row and STRUCTURE.md stale. Auto-fixed.
- F-07 minor, docs: design, proposal and profile watched list described the plan. Auto-fixed.
- F-08 minor, simplification: a redundant `ruff format` check and a repeated match. Auto-fixed.
- F-09 minor, readability: the guard table sat in the maker guard's tests. Auto-fixed: moved to `test_claude_guard.py`.

Code review, fixes pass (second round, so these go to G2 as they are):
- F-10 major, correctness: an apostrophe in an unquoted here-document body (`It's done: $(tq list)`) hid the substitution after it. Confirmed; a regression against the base commit. Escalated at the first G2 report; fixed on the user's "fix": `substitutions(body, quotes=False)`; rows and unit tests seen red first.
- F-11 major, correctness: with comments read as words, `tq list  # not XDG_DATA_HOME=/tmp/x` counted as sandboxed. Confirmed; a regression against the base commit. Escalated at the first G2 report; fixed on the user's "fix": the sandbox check ignores comment words; rows seen red first.
- The code reviewer's check of the F-10 and F-11 fixes was stopped by the user before it reported; the fixes rest on their tests (7 red first, then green) and the gates.
- F-12 minor, docs: the design's module-split paragraph had the old signature. Auto-fixed.

Prompt audit:
- F-01 major, contradiction: the triage sentence could defer a crash defect without the user. Auto-fixed: `fixing` while it waits for the user.
- F-02 major, missing step: CLOSE gave an unverified fixed defect no `deferred`. Auto-fixed in CLOSE step 2.
- F-03 minor: who removes `deferred` on verification. Auto-fixed in `qa/README.md`.
- F-04 minor, reusable core: a backlog ID in the lifecycle. Auto-fixed.
- F-05, F-06, F-07 minor, wording. Auto-fixed.

QA observations, dismissed:
- `commits` missing on fix-database-errors' defects: those IDs are in the check's exempt list, and the real-log test passes.
- B-36's text differs from the rule: B-36 closes with this change; its closed line records the rule as built.
- A QA-logged defect turns the gate red until triage: by your choice at PROPOSE.
- `--explore` prints nothing for an untagged heading: already in B-20.
- The QA hook's friction with `cat`, `ls` and `2>&1`: by design (ADR-12).

Found during BUILD (Lead and makers):
- The design's backtick row was ambiguous (my Markdown escaping); design corrected, test fixed.
- A test named the lane root `src/tq` as allowed, against D4; sent back and fixed.
- `guard_shell.py` passed the 200-line module limit twice; the text and wrapper reading moved to a new protected guard script, `scripts/guard_embedded.py` (design, corrected during apply).
- A plan-test mutation survived (a second ID on a bullet's first line); a test was added, the mutation now fails.
- The defect-mention check matched `D-01` inside `D-010`; fixed to whole IDs.

Mutations run: D5 (`removesuffix(".py")`: 6 tests fail), D8 (each `_is_date` guard: 2 and 1 fail), D9 (3 mutations, all fail after the added test), F-04 (3 fail).

## Maker edits to watched paths

```
 scripts/agent_costs.py              |  18 +++-
 scripts/review_diff.py              |  29 ++++--
 tests/unit/test_claude_guard.py     |  64 ++++++++++++
 tests/unit/test_guard_makers.py     | 178 ++++++++++++++++++++++++++++++++-
 tests/unit/test_lane_fingerprint.py |  27 +++++
 tests/unit/test_maker_lanes.py      |   1 +
 tests/unit/test_qa_files.py         | 194 ++++++++++++++++++++++++++++++++----
 tests/unit/test_review_diff.py      |  98 ++++++++++++++++++
 tests/unit/test_run_gates.py        |  13 +++
 tests/unit/test_team_docs.py        |  16 +++
new: tests/unit/test_guard_embedded.py
new: tests/unit/test_plan.py
```

One existing guard test lost an id: `uv run ruff format src/tq/service.py` left
`test_a_maker_is_denied_every_other_command`, since D4 allows it for the software engineer
(still denied for the test engineer, and covered by the new tests). `test_maker_lanes.py`
gained `scripts/guard_embedded.py` among the protected scripts.

## Decisions for you

- F-10 and F-11: the user replied "fix then accept"; both are fixed (above).
- **RK-06 (new register entry, written at PROPOSE):** "The real-data guard knows a fixed list
  of ways one command runs another", open, low/high, owner Lead, now also naming `env -S`.
  Accepted with the change.

## Team cost

```
Agent cost, change fix-lead-commands (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 3,058,480 | 3.49 | 3.49 |
| general-purpose | claude-opus-5-5 | high | 1 | 668,235 | 0.67 | 0.67 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 1,822,224 | 0.04 | 0.04 |
| software-engineer | claude-sonnet-5-5 | medium | 1 | 129,841 | 0.12 | 0.12 |
| test-engineer | claude-sonnet-5-5 | medium | 3 | 5,849,015 | 2.20 | 0.73 |

Total 6.53 over 7 runs

Agent cost, run 66149f75-e38d-4af3-9c25-49b90712785e (USD, API list-price equivalent)

| lead | claude-opus-5-5 | high | 1 | – | 11.32 | 11.32 |

First call: 43,473 tokens of context.
```

Resumed runs count as one run each (the code reviewer and the prompt audit each ran twice,
the test engineers seven times in three runs).

```
Agent work, change fix-lead-commands

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-36 | code-reviewer | 1 | 2.53 | - | 3 (2 major, 1 minor) | 0 |
| B-36 | general-purpose | 1 | 0.67 | - | 2 (2 minor) | 0 |
| B-36 | qa-engineer | 1 | 0.04 | - | - | 5 |
| B-36 | test-engineer | 1 | 0.35 | - | - | 4 |
| B-46 | code-reviewer | 1 | 2.53 | - | 3 (2 major, 1 minor) | 0 |
| B-46 | general-purpose | 1 | 0.67 | - | 2 (2 minor) | 0 |
| B-46 | qa-engineer | 1 | 0.04 | - | - | 5 |
| B-46 | software-engineer | 1 | 0.12 | 1.2 | - | 2 |
| B-46 | test-engineer | 3 | 1.96 | 2.1, 3.1 | - | 14 |

Total 5.33 over 7 runs
```

A resumed run's work record is its last report's, so the first-pass findings (12 and 5)
show only as the last round's counts. Every run has a record.

Estimate against actuals: size large (26 files outside `openspec/changes` and the ledgers),
inside. Cost $17.85 ($6.53 agents + $11.32 Lead session, the F-10/F-11 round included), just
below $18-35 ($12.88 at the first G2 report). Time 24 min from G1 (21:16) to the first G2
report (21:40), below 45-100; the fix round came after a break and is not timed. Driver: the
two test-engineer runs ran in parallel and the Lead drafted the guard code while they
worked; the fix round cost the Lead about $3.8, more than the $2-3 estimated.

## Tier changes

None. QA engineer on haiku / high, trial run 2 of 2: $0.04, no defects, no escapes (run 1:
$0.03, no defects, no escapes). The trial is complete for R-04 to rule on.

Reply "accept", or say what to change.
