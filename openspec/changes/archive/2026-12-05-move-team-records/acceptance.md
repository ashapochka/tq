# Acceptance: move-team-records

## Outcome

The team's run records now live apart from what a copy of the team carries (B-45, first
half; the scripts half is B-139, next). The ledger, work, time, defects and suite-time
records, the retro log, `.retro` and the R-07 material moved with `git mv` to
`records/team/`; `docs/team/` keeps the carried records (profile, roster, prices, KPIs,
lessons, estimates). `STRUCTURE.md` maps the new folder with keys (`run records`, `retros
covered`, `retro material`) and marks the copy's set with the key `team core` (ADR-38).
`scripts/team_lib/records.py` reads the two folders from the map's `run records` and `team
folder` keys (amended at G2, below); the scripts, the notebook and the decisions scan use it,
and a copy whose folders lie elsewhere edits the map, not code. New checks: the core is read from the map (FT-3), no core file names
a mapped path literally (D6 b, FT-5), no agent or skill names the run records folder (FT-4),
and every `map:` group of a citation is checked. No product behavior changed.

## Demo

```
$ ls -A records/team
retro/ .retro agent-runs.csv agent-times.csv defects.csv lead-calls.csv qa-times.csv
retro-log.md test-times.csv work-records.csv
$ ls docs/team
estimates.md kpis.md lessons.md prices.json profile.md roster.md
$ uv run python scripts/suite_times.py tests --help
  --out OUT   the file to write (default: records/team/test-times.csv or
              records/team/qa-times.csv)
$ uv run python scripts/run_notebooks.py --help
  --records DIR  one folder holding every record, such as a test snapshot
                 (default: records/team and docs/team)
```

## Gates

Final gate run, after the G2 amendment (the last `fixes` task):

```
ok    uv sync                 0.0s  Checked 66 packages in 0.39ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  889 files already formatted
ok    mypy                    0.4s  Success: no issues found in 149 source files
ok    pytest --cov           42.6s  5388 passed in 41.57s | TOTAL 6796 0 1724 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

QA: the final pack passed 211 of 211 in 120 s; 0 open, 0 blocking. Earlier packs: 211 of 211
at each `fixes` run (133 s, 124 s). `architecture_candidates.py`: no structural trigger.

During one devops run of the amendment, two tests wrote their samples over the real
`records/team/test-times.csv` and `qa-times.csv` (an intermediate version of
`suite_times.py` bypassed the helper the tests replace). The fingerprint check caught it; both
files were restored from the index and the final code writes into the tests' temporary folder
(see Findings).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect (1 run) | opus / medium | 3 (2 major, 1 minor), at PROPOSE | 3, in the design before G1 | 0 | 0 | 0 |
| code-reviewer, round 1 | opus / high | 7 (1 major, 6 minor) | 7 | 0 | 0 | 0 |
| code-reviewer, round 2 | opus / high | 4 (4 minor), F-01 to F-07 resolved | 4 | 0 | 0 | 0 |
| prompt-auditor, round 1 | opus / high | 3 (3 minor) | 3 | 0 | 0 | 0 |
| prompt-auditor, round 2 | opus / high | 0 (F-01 to F-03 fixed; one seen in passing, fixed) | - | - | - | - |
| ux-reviewer, round 1 | opus / medium | 3 (3 minor) | 3 | 0 | 0 | 0 |
| ux-reviewer, round 2 | opus / medium | 0 (F-01 to F-03 fixed; one seen in passing, fixed) | - | - | - | - |
| code-reviewer, G2 amendment round 1 | opus / high | 7 (2 major, 5 minor) | 7 | 0 | 0 | 0 |
| prompt-auditor, G2 amendment | opus / high | 2 (2 minor) | 2 | 0 | 0 | 0 |
| code-reviewer, G2 amendment round 2 | opus / high | 7 (2 major, 5 minor) | 4 minor | 1 (F-05, a B-139 line) | 2 majors, fixed as you chose | 0 |
| qa-engineer | haiku / high | 0 (pack 211 of 211; 0 open, 0 blocking) | - | - | - | - |

Also in round 1: two minors from the Lead's own mutations on the tests (M-1, M-2), fixed. They are not in a reviewer's count. Round 2's fixes were all minor, so no third review (findings policy).

The work records table counts: code-reviewer 11 (1 major, 10 minor), prompt-auditor 3 (3 minor), solution-architect 3 (2 major, 1 minor), ux-reviewer 3 (3 minor).

## Findings

solution-architect (1 run, at PROPOSE, the review that drafted ADR-38):
- F-01 major layer-leak: the notebook would read the carried records through the run-record
  folder. Adopted before G1: ADR-38 rule 5, two folders in `records.py` with one override
  (D3, D4).
- F-02 major decision-violation: core files named `docs/team/.retro` and the retro log
  literally, against ADR-37 rule 8. Adopted before G1: the `retros covered` and `retro
  material` keys, citations by key, FT-4 (D2, D5, D6).
- F-03 minor fitness-gap: the core file set was written twice in tests. Adopted before G1:
  FT-3, one reader of the `team core` key; the term check moved to `tests/shared/` (D6).
- Seen in passing: `scripts/guard_draft.py` named the retro log twice; fixed in group 1.

Round 1 (triage.md):

ux-reviewer:
- F-01 minor: `run_notebooks --records` help. auto-fix: devops (help text, metavar DIR).
- F-02 minor: `suite_times --out` help. auto-fix: test-engineer and devops (the help names the files).
- F-03 minor: `notebooks/README.md` `--records` sentence. auto-fix: Lead.

prompt-auditor:
- F-01 minor: `kpis.md:4` "this folder" and `:53` defects record key. auto-fix: Lead.
- F-02 minor: `drafter.md` lane sentence. auto-fix: Lead.
- F-03 minor: `roster.md:157` QA runner library citation. auto-fix: Lead.

code-reviewer:
- F-01 major: `test_arch_docs_shared` scans both homes. auto-fix: test-engineer.
- F-02 minor: `drivers.md` QS-10 and QS-11 old paths. auto-fix: Lead.
- F-03 minor: `test_work_records` docstring. auto-fix: test-engineer.
- F-04 minor: FT-4 predicate moved into `map_key_checks` with a sample; a tautology dropped. auto-fix: test-engineer.
- F-05 minor: `_matches` file-entry guard sample. auto-fix: test-engineer.
- F-06 minor: team docs test key; KPI reader by module name; QA runner and its library. auto-fix: Lead.
- F-07 minor: `run_notebooks` docstring reflow; "the two homes" wording. auto-fix: devops-engineer.
- Seen in passing: `arch_lib/decisions.py` imports `team_lib`. Note in B-139 at CLOSE.

Lead mutations on the tests:
- M-1 minor test-weakness (placeholder split survives). auto-fix: the dead clause and its sample removed; design D6 b updated.
- M-2 minor test-weakness (`break` to `pass` survives). auto-fix: a sample with a token matching two keys, one message.

Round 2 (round2.md):

code-reviewer (F-01 to F-07 resolved; four new):
- F-08 minor test-weakness: the `--out` help test depended on the terminal width (it failed at COLUMNS=66 and 96, confirmed by the Lead). auto-fix: both help tests pin COLUMNS=200; they pass at 66 and 96.
- F-09 minor contract-drift: help texts wrote the folder paths literally, against design D3/D4. auto-fix: built from `records.RUN_RECORDS` and `CARRIED_RECORDS`; design D4 corrected during apply.
- F-10 minor correctness: the drafter's lane sentence hid one key from FT-2. auto-fix: Lead, two sentences, each key in its own parenthesis.
- F-11 minor readability: `names_run_records` docstring. auto-fix: fixed.

ux-reviewer: no findings. Seen in passing: the drafter's lane sentence read awkwardly (fixed with F-10).

prompt-auditor: no findings. Seen in passing: FT-2's `MAP_CITATION` checked only the last `map:` group in one parenthesis. Fixed: every `map:` group of a parenthesis is checked; new sample `test_every_map_group_of_one_parenthesis_is_checked`; the mutation "last group only" is caught.

G2 amendment (the map names the folders; task group 4):

code-reviewer, round 1:
- F-01 major error-path: a broken map ended `agent_costs.py`, `suite_times.py` and
  `run_notebooks.py` in a traceback. auto-fix: each ends through its parser's error (exit 2,
  one line), with a test each; `HIDDEN_PATHS` became `agent_args.hidden_paths()`.
- F-02 major rule-violation: the new rule ("no script writes either folder's path") was broken
  by the draft guard and the KPI header. auto-fix: ADR-38 rule 5 and the skill bullet
  narrowed (the guard keeps its written roots under ADR-37, a test keeping them equal; whether
  it reads the map goes to B-139); the KPI header names the file it read.
- F-03 minor: `records_dir` read the map even when `TEAM_RECORDS` was set. auto-fix: a
  callable default.
- F-04, F-06 minor docs-sync: docstrings and design wording. auto-fix.
- F-05 minor readability: the FT-4 test's name and literal `"docs"`. auto-fix.
- F-07 minor docs-sync: this report. auto-fix.

prompt-auditor: F-01 and F-02 minor ambiguous-instruction in the new skill bullet (a location
with no key yet; "code" against "script"). auto-fix: the auditor's wording.

code-reviewer, round 2 (majors escalated; you chose both fixes):
- F-01 major error-path: `architecture_candidates.py` still ended in a traceback on a broken
  map. fixed the same way, with a test.
- F-02 major rule-violation: tooling tests now read the real map, but `--changed` mapped
  `STRUCTURE.md` to the records tests only. fixed: `STRUCTURE.md` selects the records and
  tooling sets (ADR-36 amendment line); the KPI header test no longer reads the real KPI
  record.
- F-03 minor: the decisions scan read this repository's map for any `--root`. auto-fix: it
  reads the scanned root's map, with a test on another layout.
- F-04 minor docs-sync: design D3, D4, the package tree and task 4.1. auto-fix.
- F-05 minor rule-violation: `agent_args.hidden_paths` still writes `qa/DEFECTS.md` and
  `PLAN.md`. backlog: a line in B-139, so move-team-scripts reads them from keys.
- F-06, F-07 minor readability: a test name, a test's filter. auto-fix.

Process findings (all minor):
- The Write tool once created a placeholder `tasks.md` at the wrong path, outside the repository (`/home/asher/prj/openspec/changes/...`); deleted, reported at G1.
- A red-run assertion printed the whole environment, an API key prefix included, into a flow log; the two `/tmp/flow-*` logs were deleted and the test engineer changed the assertions to compare one variable.
- Run C wrote support code whose tests passed at once (a weaker red step for those samples); the Lead's mutations later proved them.
- A shared Agent and Bash call was refused once by the auto-mode classifier (no verdict); reissued alone; once more a call changed by the output hook was reissued as the hook gave it.
- During a devops run of the amendment, two tests overwrote the real `records/team/test-times.csv` and `qa-times.csv` with their samples (an intermediate code version bypassed the helper the tests replace). The fingerprint check caught it; both were restored from the index; the next run's brief asked the maker to confirm no test writes under `records/` or `docs/`.
- The test engineer could not run a `COLUMNS=66` command (the hook denied the prefix); the Lead ran it.

Watchdog: it ran for every unattended stretch (from "Start next" to the G2 notice, from your answer at G2 to the escalation, and from your answer to this report). No notice failed. No time-box overruns (0 of 27 runs).

Reinstalls: none (no run reinstalled the product command; no product code changed).

## Maker edits to watched paths

Work records (from `work --change move-team-records`):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-45 | code-reviewer | 4 | 3.49 | - | 25 (5 major, 20 minor) | 0 |
| B-45 | devops-engineer | 6 | 1.19 | 2.1, 4, 4.1 | - | 26 |
| B-45 | drafter | 2 | 0.50 | - | - | 6 |
| B-45 | prompt-auditor | 3 | 1.37 | - | 5 (5 minor) | 0 |
| B-45 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-45 | solution-architect | 1 | 1.12 | - | 3 (2 major, 1 minor) | 0 |
| B-45 | test-engineer | 8 | 2.07 | 1.1, 2.1, 3.1, 4, 4.1 | - | 46 |
| B-45 | ux-reviewer | 2 | 0.57 | - | 3 (3 minor) | 0 |

Changed (23 files changed, 599 insertions(+), 155 deletions(-)):

```
scripts/agent_args.py                          |  26 +++-
scripts/agent_costs.py                         |  37 +++--
scripts/agent_kpis.py                          |  10 +-
scripts/arch_lib/decisions.py                  |   5 +-
scripts/architecture_candidates.py             |   6 +-
scripts/gate_sets.py                           |   6 +-
scripts/run_notebooks.py                       |  55 ++++++--
scripts/team_lib/ledger.py                     |   2 +-
scripts/team_lib/records.py                    |  56 ++++++--
scripts/team_lib/repo_map.py                   |  15 ++-
scripts/team_lib/work.py                       |   2 +-
tests/records/unit/test_team_docs.py           |   7 +-
tests/records/unit/test_team_profile.py        |  68 +---------
tests/shared/unit/test_arch_docs_shared.py     |   5 +-
tests/shared/unit/test_structure_map_shared.py | 180 ++++++++++++++++++++++---
tests/shared/unit/test_team_docs_shared.py     |   3 +-
tests/support/map_key_checks.py                |  64 ++++++++-
tests/support/profile_checks.py                |  43 +++++-
tests/support/structure_checks.py              |   2 +-
tests/tooling/unit/team/test_repo_map.py       |  22 +++
tests/tooling/unit/team/test_structure_keys.py | 127 ++++++++++++++++-
tests/tooling/unit/test_gate_sets.py           |   5 +-
tests/tooling/unit/test_guard_draft.py         |   8 +-
```

New: none (the `watched paths new` step printed no file).

Fix runs, fingerprint checks and mutations (round2.md):
- Round 1, test-engineer: items 1-9 (CR F-01, F-03, F-04, F-05; mutations M-1, M-2; UX F-01/F-02 tests; the team docs test key). `flow.py` red: 7 of 7 as expected (5 passing guards, 2 red). Fingerprint unchanged.
- Round 1, devops-engineer: UX F-01, F-02, CR F-07. Ops fingerprint and `checks.sums` unchanged; gate `--changed` 7/7, 5369 passed.
- Round 2, test-engineer: F-08, F-11, `MAP_CITATION`. Fingerprint unchanged. It could not run the COLUMNS=66 command (the hook denied the prefix); the Lead ran it.
- Round 2, devops-engineer: F-09. Ops fingerprint and `checks.sums` unchanged; gate `--changed` 7/7, 5370 passed.
- G2 amendment: one test-engineer and one devops run for group 4 (red 11 of 11, then green), then a pair per review round; every fingerprint check unchanged after the two overwritten records were restored; mutations on `map_folder`: three caught, one equivalent (`paths[-1]` where one path is guaranteed).
- Lead's mutations on the gap-closing tests, all caught, each file restored and checked with `cmp`: `see ADR-99` appended to `records/team/retro-log.md` (1 failed); `break` to `pass` in `core_path_problems` (1 failed); `_matches` folder guard dropped (1 failed); `names_run_records` to `return False` (1 failed). The `MAP_CITATION` mutation "last group only" was caught too.

## Decisions for you

1. **ADR-38, "What a copy of the team carries"** (proposed): accept it. It records that a
   copy carries the map's `team core` entries, that run records live in `records/team/`
   and a copy starts them empty, and its five fitness tests. I recommend accepting: every
   rule is built and checked by the gates. On "accept" I set it accepted at CLOSE.
2. **Amended at G2, at your request:** the two folders are read from the map, not written in
   `records.py` (design D3, ADR-38 rule 5, lesson L-63). Task group 4 built it; the review of
   the amendment found two majors, both fixed: a broken map now ends each script with a
   one-line error (exit 2), and rule 5 is narrowed so the guard scripts keep their written
   roots under ADR-37, with a test keeping them equal to the map. Whether the guards read
   the map too goes to move-team-scripts (B-139).
3. **RK-38** (a copy that misses a core file breaks silently, medium/low) is in the risk
   register; no action.
4. At CLOSE I note in B-139 that `scripts/arch_lib/decisions.py` now imports `team_lib`, so
   the scripts move must take that import along.

## Team cost

```
Agent cost, change move-team-records (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 4 | 3,487,900 | 3.49 | 0.87 |
| devops-engineer | claude-sonnet-5-5 | medium | 6 | 2,595,506 | 1.19 | 0.20 |
| drafter | claude-sonnet-5-5 | medium | 2 | 536,045 | 0.50 | 0.25 |
| prompt-auditor | claude-opus-5-5 | high | 3 | 1,053,677 | 1.37 | 0.46 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 351,390 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,235,151 | 1.12 | 1.12 |
| test-engineer | claude-sonnet-5-5 | low | 8 | 3,710,169 | 2.07 | 0.26 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 263,422 | 0.57 | 0.29 |

Total 10.32 over 27 runs
```

Lead session:

```
Agent cost, run 6a720a90-9a70-452e-861c-c8baff5cf600 (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 60,115,367 | 20.00 | 20.00 |

Total 20.00 over 1 runs
First call: 45,340 tokens of context.
```

Total: agents $10.32 plus Lead session $20.00 is $30.32.

The change's KPIs:

```
KPIs of move-team-records (targets: docs/team/kpis.md)
- Turnaround: 81 min from G1, estimate 50-110: met
- Cost per change: $30.32 (agents $10.32, Lead session $20.00), estimate $20-38: met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 66%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 27 runs: met (≤ 10%)
```

Lead's share of cost 66%: not met. Cause: most of this change's edits lie in the Lead's own
lane (the map, the skills and agent files, the KPI record, the roster, the ADRs, the guard),
and the session ran from INTAKE through two review rounds, a compaction and the G2 amendment
with its two review rounds; the Lead's 60.1 M tokens are mostly re-read context. Within the
change's cost estimate all the same.

Estimate against the actuals:
- **Size:** large, as estimated.
- **Cost:** $30.32 against $20-38: inside the range; the G2 amendment added about $8.65.
- **Time:** 81 minutes from G1 against 50-110: inside the range.
- The Lead session's first-call context was 45,340 tokens.

## Tier changes

None. Tiers change at retros; nothing in this change argues for one.

Reply "accept", or say what to change.
