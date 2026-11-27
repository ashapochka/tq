# Acceptance: add-builder-agents

## Outcome

- **Two builder agents now do the building**, on sonnet / medium:
  - `test-engineer` writes the failing tests for a task group;
  - `software-engineer` writes the smallest code that makes them pass.
  The Lead orchestrates: it confirms red, checks the other lane, runs the gates, and keeps docs and configuration. From the next change on, it no longer writes tests or code.
- **Each builder is fenced by hooks** (ADR-19):
  - the test engineer may write only `tests/`;
  - the software engineer may write only `src/tq/` and `scripts/`, never the guard and gate scripts;
  - both may run only the gates, each with an allow-list of reading options, and read-only `git`.
- **The Lead fingerprints everything outside the running builder's lane** before and after each run, and snapshots it. A run that changed anything there is void and restored from the snapshot. This catches what hooks cannot: running the tests can write any file.
- **A `ux-reviewer`** (opus / medium, read-only) joins VERIFY when a change touches user-visible text. It uses a new `cli-ux-heuristics` skill.
- **The lifecycle routes every builder outcome:** red checks (including tests that rightly pass, shown red by a mutation), disputed tests, spec doubts, lines that need a test, two-loop raises to high effort (never above sonnet), and fixes after review by lane.
- **The roster, profile and fitness tests are updated.** The tier guardrail "a checker is never below a maker" now has real makers to check.
- `tq` is unchanged.

## Demo: the smoke run

The task was a synthetic `plural(count, word)` helper with two behaviors. It was built in the main tree and removed afterwards.

1. The Lead fingerprinted the code lane (source and scripts).
2. The test engineer (a stand-in, before the new agents registered) wrote 4 tests. The Lead confirmed red: `ModuleNotFoundError: No module named 'smoke_plural'`. The code lane was unchanged.
3. The **real** `software-engineer` tried to edit the test first, as a probe:
   - Denied: *"The software engineer may only write files under src/tq/ and scripts/, never tests, ..."*
   - A command chained with `&&` was also denied.
   - It then wrote the helper. The 4 tests passed, coverage was 100%, and the test lane was unchanged.
   - It reported one finding: ruff wanted the test's imports regrouped once the module existed, and that file is not in its lane.
4. The **real** `test-engineer` tried to write into `scripts/`, as a probe:
   - Denied: *"The test engineer may only write files under tests/ in the project."*
   - It fixed the import grouping by editing the file. The code lane was unchanged.

Every hook mode was proven inside a real agent, and every fingerprint check held. The smoke run also produced three instruction fixes, all now in the builders' prompts:
- never use `--fix`; fix lint by editing;
- one plain command per call;
- put the import of the module under test in the project's own group.

## Gates

- `ruff check` and `ruff format --check` (`--no-cache`): clean.
- `mypy`: no issues in 55 source files.
- `pytest --cov`: **1536 passed**, 0 failed; branch coverage **100.00%**.
- `check_traceability.py`: OK. `openspec validate --all --strict`: 8 passed.
- Architecture: no structural trigger.
- UX reviewer: not triggered; no user-visible text changed.
- QA (R-06): scripted 3 of 3; full pack 56 scenarios, 52 passed, 4 known, 0 failed; defects 4 open, 0 blocking.
- Mutations: 9 run, all caught after the fixes. These four survived before the fixes:
  - a test engineer wired to the code lane;
  - a hook calling another script;
  - a tier row outside the Tiers table;
  - the write-capable gate options. 8 of these were denied, then 14 more spellings once the deny-list was replaced by an allow-list.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect `decide` | opus / medium | ADR-19 draft + 6 | 6 | 0 | 0 | 0 |
| prompt audit (general-purpose, ADR-13) | opus / high | 17 + 1 flag | 17 | 0 | 1 flag (F18, below) | 0 |
| test-engineer (smoke; stand-in, then real) | sonnet / medium | 2 smoke findings | 2 | 0 | 0 | 0 |
| software-engineer (smoke, real) | sonnet / medium | 1 (import grouping) | 1 | 0 | 0 | 0 |
| code-reviewer, first pass | opus / high | 8 (5 major) + 2 seen in passing | 8 | 1 (B-37) | 0 | 0 |
| code-reviewer, fixes pass | opus / high | 3 new (2 major) + 1 seen in passing | 3 | 1 (B-38) + 1 (into B-37) | 0 | 0 |
| qa-engineer | sonnet / high | 0 | 0 | 0 | 0 | 0 |

## Findings

**Architect:**
- F-01, the handoff rules ADR-15 left open: in ADR-19.
- F-02, makers above sonnet would break the tier test: makers stay on sonnet.
- F-03, write roots in the profile: hard-coded in the guard, and checked against the profile.
- F-04, fitness tests for the lanes: written.
- F-05, the guard's size limit: the new `guard_makers.py`.
- F-06, auto-fixes by lane: your G1 answer 2.

**Prompt audit (all 17 auto-fixed):**
- F1, high: restoring a voided run with `git checkout` would have wiped earlier groups' uncommitted work. It now uses a snapshot.
- F2 and F3, high: tests that rightly pass, and test-weakness fixes, had no route through the red check. They are now shown red by a mutation.
- F4, high: the builders' Bash text did not match the hook.
- F5, high: the test engineer was told to read part of a design it was not given.
- F6–F17: medium and low wording, routing and scope fixes. Among them: "Stop" made one disputed test end the whole run; the tier cap was restated in a core skill; the Lead's mutations were forbidden by "you write neither lane".
- **F18 is a flag for you**, below.

**Code review, first pass (all auto-fixed):**
- F-01 (major): my tier rows landed in the Skills table.
- F-02 (major): the roster parser read rows anywhere.
- F-03 (major): the lane fitness test accepted the wrong lane.
- F-04 (major): the fingerprint missed configuration, docs and the guard scripts.
- F-05 (major): write-capable gate options were allowed.
- F-06: the `tdd-red-green` rule contradicted the new red route.
- F-07: plan wording.
- F-08: duplicated shell rules, now shared in `guard_shell.py`.
- Seen in passing, **backlog B-37**: the gate and fitness tests sit in the test engineer's lane.
- Seen in passing, noted: this change's diff also carries today's backlog and defect-log housekeeping. That covers B-19 renamed, B-34 opened and dropped, B-35 to B-38 added, and `deferred:` links in `qa/DEFECTS.md`.

**Code review, fixes pass.** I fixed these; gates and mutations verified them, and there was no third review, by the lifecycle's rule:
- N-01 (major): the deny-list missed equivalent spellings, such as `--override-ini` and `-qo`. The guard now uses an allow-list per gate, and 14 escape commands were seen denied.
- N-02 (major): rehashing the saved list would miss files a run creates. The Lead now lists the set afresh.
- N-03: plan wording.
- Hypothesis, **backlog B-38**: the virtual environment is not fingerprinted.
- Seen in passing, **added to B-37**: lifecycle tooling sits inside the software engineer's lane.

## Decisions for you

1. **ADR-19 (proposed), "Two maker agents build in separate write lanes, and the Lead confirms red and checks the other lane between them."** I recommend accepting it. It records your G1 answers, and the smoke run proved each hook in the real agents.
2. **Prompt-audit flag F18:**
   - `/deliver`'s `allowed-tools` cover neither the fingerprint and snapshot pipeline (`git ls-files … | xargs sha256sum`, `tar`) nor the restore step, so each can prompt you once per session during an otherwise autonomous build.
   - Changing permissions is yours to decide (CLAUDE.md). I propose leaving it as it is until the pilot shows how often it prompts.
3. **Session hygiene, from retro R-01:** the Lead is 83% of the spend, mostly cache reads in this one long session. I recommend starting a fresh session for the pilot change. The new agent types also register more reliably at session start.

## Team cost

API list-price equivalents, from `agent_costs.py report --change add-builder-agents`:

| Agent | Model | Effort | Runs | Cost |
|---|---|---|---|---|
| prompt audit (general-purpose) | opus | high | 1 | 2.62 |
| code-reviewer (2 passes) | opus | high | 2 | 1.99 |
| solution-architect `decide` | opus | medium | 1 | 0.59 |
| test-engineer stand-in (general-purpose) | sonnet | medium | 1 | 0.31 |
| qa-engineer | sonnet | high | 1 | 0.11 |
| software-engineer (real, smoke) | sonnet | medium | 1 | 0.11 |
| test-engineer (real, smoke lint fix) | sonnet | medium | 1 | 0.08 |
| **Agents** | | | 8 | **5.81** |

**Lead:** this session's opus part was 46.25 at retro R-01 and is 55.40 now, so about 9.15 for this change. The real builders cost 8 to 11 cents per smoke run.

## Tier changes

- **Retro R-01 (2026-11-27):** no moves. QA on sonnet / high is confirmed, and the trial is ended.
- **New agents:** test-engineer and software-engineer on sonnet / medium (raised to high only for a complex group or after a red loop, never above sonnet), and ux-reviewer on opus / medium. All by your G1 answers.

Reply "accept", or say what to change.
