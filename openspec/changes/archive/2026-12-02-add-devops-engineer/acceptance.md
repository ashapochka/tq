# Acceptance: add-devops-engineer

## Outcome

The team has a third maker, the devops engineer (sonnet / medium). It writes the tooling
lane: `scripts/` except the guard scripts, plus `pyproject.toml` and `uv.lock`. It works
in BUILD groups whose `Code:` lies in that lane, and it can be called on call for a hung
or failing gate, a broken sync or install, or a slow step. The software engineer now
writes `src/tq/` only. The Lead keeps the guard scripts and `.claude/settings.json`.
Because the devops engineer edits the scripts that check its own run, `save ops` also
records the sums of the 8 check scripts and the two build files. The Lead verifies them
with `sha256sum -c --strict` before it trusts a green run, and the check prints
environment start-up changes on a line of their own. The code reviewer reads less (B-90).
The diff comes first. The design is read only by the sections that are cited. No earlier
diff is read. Searches are narrow.

## Demo

All runs used the guard directly or throwaway scratchpad folders. `tq` was not run.

```
$ ops-bash: uv add --dev pytest-timeout          -> allow - inside the lane
$ ops-bash: uv add requests                      -> deny - The devops engineer may only run the gates ...
$ ops-bash: uv tool install --reinstall .        -> allow - inside the lane (the brief must allow it: ADR-31 rule 7)
$ ops-write: scripts/run_gates.py                -> allow - inside the lane
$ ops-write: scripts/guard_makers.py             -> deny - ... never the guard scripts
$ ops-write: scripts/guard_makers/__init__.py    -> deny (a package that would shadow a guard script)
$ code-write: scripts/run_gates.py               -> deny - The software engineer may only write files under src/tq/ ...
$ lane_fingerprint.py save ops <scratchpad>/demo-ops
saved 770 files outside the ops lane: ea80f5710669
saved 10 check inputs in <scratchpad>/demo-ops/checks.sums
$ sha256sum -c --strict --quiet <scratchpad>/demo-ops/checks.sums
sha256sum -c --strict: OK
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.21ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  736 files already formatted
ok    mypy                    0.3s  Success: no issues found in 123 source files
ok    pytest --cov           35.0s  4420 passed in 34.15s | TOTAL 5111 0 1220 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.8s  Totals: 16 passed, 0 failed (16 items)
```

The final `fixes` run also ran the QA pack (205 of 205 passed, 0 known, 0 failed) and the
defect check (0 open, 0 blocking).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 7 (4 major, 3 minor) | 7, in the design and ADR-31 before G1 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 13 (1 major, 12 minor) | 13 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 15 (4 major, 11 minor) | 15 | 0 | 1 (fixed; see Decisions) | 0 |
| spec-reviewer calibration (4 stand-in runs) | opus / medium | on the fixtures | - | - | 1 (second failure) | - |
| qa-engineer | haiku / high | 0 defects | - | - | - | - |
| test-engineer (8 runs) | sonnet / low | 0 | - | - | - | - |

There was no architecture review: the verify task printed no TRIGGER. There was no UX
review, because there is no user-visible product text.

## Findings

VERIFY, code review (round one):
- F-01 security | major | fixed: a package or extension under `scripts/` named after an
  existing script (`scripts/guard_makers/__init__.py`, `scripts/lane_ops.cpython-*.so`)
  would have been imported in place of that script. `guard_moves.shadows_a_script` now
  refuses it for writes, moves and ruff's writes (design D10).
- F-02 error-path | minor | fixed: `save ops` fails with exit 2 on an unreadable check
  input, and the Lead runs `sha256sum -c --strict`.
- F-03 test-weakness | minor | fixed: `OPS_COMMANDS` is pinned word for word. The proposed
  mutation now fails the test.
- F-04 test-weakness | minor | fixed: the guard-import test walks the whole tree. The
  proposed mutation (a nested `import team_lib`) now fails the test.
- F-05 error-path | minor | fixed: the environment lines are read inside the error
  handling, and a malformed line is skipped.
- F-06 correctness | minor | fixed: `flow.py` imports `team_lib.transcripts` only in the
  `report` task. A fitness test checks that the check tasks load only check inputs.
- F-07 contract-drift | minor | fixed: ADR-31 names `lane_ops`.
- F-08 readability | minor | fixed by its first option, a comment on flow's `__all__`. The
  optional `NamedTuple` for `LANES` was not taken.

VERIFY, code review (round two), all minor and fixed:
- F-01: a failed read of the environment record now gets its own line,
  `cannot read the environment record: ...`, after the command's result. The new test
  fails under a mutation back to `cannot check:`.
- F-02: the `foreign_imports` docstring is corrected.
- F-03: one `imported_names` helper replaces two copies of a loop.
- F-04: flow's import comment is on its own line.
- F-05: a test made redundant by the word-for-word test is deleted.

VERIFY, prompt audit (round one):
- 3 major, fixed:
  - the light lane and the on-call run now save and check the fingerprints and
    `checks.sums`;
  - the reinstall's limit is in BUILD step 3 and on call, with a "Reinstalls" line in G2's
    Findings;
  - the devops engineer's table of denied commands is checked by `test_maker_commands.py`.
- 8 minor, fixed:
  - review-checklist's reading order;
  - the Done line, with reasons and risk triggers;
  - the sync allowance on call;
  - "configuration other than the build files";
  - the software engineer's sync line;
  - the code reviewer's prompt list;
  - the on-call brief;
  - `ps -eo`.

VERIFY, prompt audit (round two):
- 1 major, fixed (see Decisions): the devops engineer's sync and reinstall allowances are
  now separate.
- 3 minor, fixed:
  - the check after an on-call run (`check ops`, not `green`);
  - a light-lane reinstall is named in the commit message;
  - review-checklist's first step for the Lead.
- Seen in passing, fixed: the `sha256sum` test runs `--strict`.

Calibration (L-35; the spec reviewer reads `diff-first-reading`):
- First pair (`docs/reviews/spec-review/2026-12-02-calibration-seeded.md`, `-clean.md`):
  failed. The seeded run missed K-5 (pinning a note that does not exist). The clean run
  raised a medium-confidence stale-purpose finding on the fixture's own Purpose.
- Fixes:
  - the spec reviewer's coverage-gap line now asks the question of every requirement,
    including one whose scenarios have other defects;
  - the clean fixture's Purpose now describes the capability.
- Second pair (`-seeded-2.md`, `-clean-2.md`): the clean run passed with no findings. The
  seeded run named all 7 planted defects, K-5 included, but filed K-6 under
  ambiguous-wording instead of coverage-gap. This is a second failure by the key's bar, so
  it is escalated (Decisions).

QA (R-41): 3 of 3 smoke scenarios passed and there were 0 defects. The pack ran 205 of 205
at `qa-end`, and again in each `fixes` run.

Notes:
- The red for groups 1 and 2 was a collection error, because the new modules did not
  exist yet. It was accepted as red for the right reason (the B-94 limitation).
- The devops-engineer agent type became loadable during the session. It was not run: the
  Lead built this change's guard and check scripts, as ADR-31 says (Consequences, Harder).
  Its first run comes in the next change that has an ops group.
- The Lead made every edit to `scripts/`, since those files were outside the makers' lanes
  during the build.

Process (minor):
- Several Lead edits used Python heredocs through Bash instead of the file tools (L-20).
  No guard question resulted.
- Twice, a `pkill`/`kill` of a timer in the same Bash call as `qa-end` ended that call with
  exit 144. `qa-end` was rerun on its own and passed.
- The prompt audit's rerun started before the calibration had a Result. The lifecycle says
  to hold it. As a result, the spec reviewer's coverage-gap line (a fix after the failed
  calibration) had no prompt audit; the second calibration is its check.
- The prompt audit's round-two major finding was fixed instead of being sent to you as it
  was (the lifecycle, VERIFY). It is listed under Decisions.
- No run overran its time box. The watchdog ran for every unattended stretch of this
  session, and no notice failed.
- Reinstalls: none.

## Maker edits to watched paths

Changed, relative to `HEAD`: 12 files, +751 -159.
- `scripts/flow.py` (83), `scripts/flow_red.py` (2), `scripts/flow_steps.py` (2) and
  `scripts/lane_fingerprint.py` (91): the Lead's edits. Before this change these were
  check scripts that no maker could write.
- Tests, the test engineer's edits:
  - `tests/unit/test_architecture_rules.py` (30)
  - `tests/unit/test_claude_guard.py` (30)
  - `tests/unit/test_flow.py` (70)
  - `tests/unit/test_guard_makers.py` (212)
  - `tests/unit/test_lane_fingerprint.py` (211)
  - `tests/unit/test_maker_commands.py` (5)
  - `tests/unit/test_maker_lanes.py` (129)
  - `tests/unit/test_team_docs.py` (45)

  No gate setting or coverage floor was loosened. `pyproject.toml` is unchanged.

New: `scripts/flow_qa.py` and `scripts/lane_ops.py`, both the Lead's.

## Decisions for you

1. **ADR-31**, "A third maker, the devops engineer, writes the tooling lane; the Lead
   keeps the guard scripts" (proposed). I recommend accepting it, because it records the
   interview's answers and the G1 answer.
2. **RK-26, RK-27 and RK-28** (design, Risks): a devops run edits the scripts that check
   it (low/medium); a start-up file changes unseen (low/medium); a reinstall puts an
   unaccepted build in your hands (low/high). I recommend adding all three to the register,
   because each one outlives this change and has a review trigger.
3. **B-90 closes with this change.** The code reviewer's runs here cost $1.06 each, and the
   target is $0.80 or less a run. Its first run read the
   whole working-tree diff (2925 lines), so this change is no clean measure. I recommend
   closing B-90 and measuring at the next change (retro R-08), as the design says.
4. **The calibration's second failure** (escalated by `/spec-review` step 6). Every planted
   defect is named. K-5 was missed in the first run and found once the new coverage-gap
   line was added. K-6 is described ("mark notes past their deadline" has no scenario)
   but filed as ambiguous-wording. I recommend adding one sentence to the spec reviewer's
   coverage-gap line before the commit: "a SHALL clause with no scenario is a
   coverage-gap, even when its wording is also ambiguous: report both". I would then
   calibrate the seeded fixture once more, at about $0.30 and 2 minutes. The miss is in
   the category, which that sentence names. Alternatively, accept the result as it is.
5. **Keep the round-two prompt-audit fix.** The devops engineer's on-call step now gives
   the sync and the reinstall separate allowances. The lifecycle would have sent it to you
   unfixed. I recommend keeping it, because the joined wording let a sync-only brief allow
   a reinstall, which ADR-31 rule 7 limits.

## Team cost

Agent cost for the change (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| Explore | claude-opus-5-5 | high | 1 | 314,492 | 0.63 | 0.63 |
| code-reviewer | claude-opus-5-5 | high | 2 | 1,837,572 | 2.12 | 1.06 |
| general-purpose (spec-reviewer stand-ins) | claude-opus-5-5 | high | 4 | 526,245 | 1.12 | 0.28 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 2,524,527 | 2.29 | 1.14 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 313,873 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 650,941 | 1.09 | 1.09 |
| test-engineer | claude-sonnet-5-5 | low | 8 | 4,359,617 | 1.79 | 0.22 |

Agents: $9.05 over 19 runs. Lead session: $17.01 (47,544,332 tokens; the first call had
45,914 tokens of context). Change total: $26.06.

Work records, per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-106 | code-reviewer | 2 | 2.12 | - | 13 (1 major, 12 minor) | 0 |
| B-106 | general-purpose | 4 | 1.12 | - | 23 (17 major, 6 minor) | 0 |
| B-106 | prompt-auditor | 2 | 2.29 | - | 15 (4 major, 11 minor) | 0 |
| B-106 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-106 | solution-architect | 1 | 1.09 | - | 7 (4 major, 3 minor) | 0 |
| B-106 | test-engineer | 8 | 1.79 | 1.1, 2.1, 3.1 | - | 20 |
| B-90 | Explore | 1 | 0.63 | - | - | 0 |
| B-90 | code-reviewer | 2 | 2.12 | - | 13 (1 major, 12 minor) | 0 |
| B-90 | general-purpose | 4 | 1.12 | - | 23 (17 major, 6 minor) | 0 |
| B-90 | prompt-auditor | 2 | 2.29 | - | 15 (4 major, 11 minor) | 0 |

The general-purpose findings are the calibration runs' findings on the fixtures, not on
this change. Every run has a work record.

Estimate against actuals:
- **Size:** large, as estimated (35 files in the first review diff).
- **Cost:** $26.06, below the $28-48 range. The Lead built the scripts, as estimated, but
  the test-engineer runs on sonnet / low were cheaper than the comparables.
- **Time:** 34 minutes from G1 (19:00 UTC) to this report (19:35 UTC), below the 80-150
  range. The reviewers, the QA pass and the calibration ran in parallel with other work.

## Tier changes

None.

Reply "accept", or say what to change.

## After G2

The user answered "accept" (2026-12-02), which applied the recommendations above:
- ADR-31 is accepted, and RK-26 to RK-28 are in the risk register.
- The spec reviewer's coverage-gap line gained the sentence "A SHALL clause with no
  scenario is a `coverage-gap`, even when its wording is also ambiguous: report both".
- A third seeded calibration
  (`docs/reviews/spec-review/2026-12-02-calibration-seeded-3.md`) named all 7 planted
  items with their categories. Result: pass.
