# Acceptance: add-task-notifications

All of wave 1 as one change, by the user's choice (L-50): decide-notifications (B-70) and
add-task-notifications (B-07).

## Outcome

`tq` now reminds you of due tasks:

- **`tq watch`** runs in a spare pane until Ctrl-C. It checks every 30 seconds and prints
  each task once when its due time comes: `due #1  pay rent  [high]  (Sun 29 Nov 22:53)`.
  Tasks already overdue are each reminded once at the next check, earliest first. Done
  tasks, tasks in the bin and tasks with no due time are never reminded, and `undo` or
  `restore` does not remind a task twice.
- **`tq watch --once`** makes one quick check for your shell prompt (the README gives the
  bash and zsh lines). It prints nothing when nothing is due, returns at once on a busy
  database, and creates or upgrades nothing. It takes a median of 37.8 ms through the
  installed command, inside QS-06's 50 ms.
- **`--toast`** also shows one Windows notification per check that reminds a task (`tq: 2
  tasks due`, one `#<id>  <title>` line per task), which stays until dismissed. If it
  cannot be shown, `watch` says why once and keeps printing.
- ADR-14's spike is recorded, and ADR-14 is revised to match (proposed, below).

## Demo

Against a throwaway data directory and a fresh `uv tool install` of this tree, at 22:52
local time:

```
$ tq add pay rent -p high --due +1m
added #1  pay rent  [high]  (due Sun 29 Nov 22:53)
$ tq add call mom --due +1m
added #2  call mom  (due Sun 29 Nov 22:53)
$ tq watch --once        # nothing due yet: prints nothing
(exit 0)
$ timeout -s INT 75 tq watch
Watching for due tasks every 30 seconds. Press Ctrl-C to stop.
due #1  pay rent  [high]  (Sun 29 Nov 22:53)
due #2  call mom  (Sun 29 Nov 22:53)

(exit 124: `timeout`'s own status after it sent INT; `tq` itself exits 0 on Ctrl-C, as the
end-to-end test checks)
$ tq watch --once        # already reminded: nothing
(exit 0)
$ tq add water plants --due +1m; sleep 62; tq watch --once --toast
added #3  water plants  (due Sun 29 Nov 22:54)
due #3  water plants  (Sun 29 Nov 22:54)
(exit 0)
```

The last command started the real `powershell.exe` once: a notification titled
`tq: 1 task due` with the line `#3  water plants` should have appeared on your screen
(see Decisions for you, 5).

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.15ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  511 files already formatted
ok    mypy                    0.1s  Success: no issues found in 97 source files
ok    pytest --cov           59.9s  3889 passed in 59.36s | TOTAL 4206 0 1074 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.5s  Totals: 10 passed, 0 failed (10 items)
7 of 7 gates passed.
```

QA: the scripted pack after the fixes, 130 scenarios: 126 passed, 3 known (D-11), 0 failed,
1 fixed (QA-123, D-12); `--check-defects`: 1 open, 0 blocking. QA's exploration (R-24) ran
before the fixes (L-34).

Watch: the gate's `pytest --cov` is at 59.4 s, against the plan's 60 s trigger for
speed-up-test-suite (wave 4).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 10 | 10 | 0 | 0 | 0 |
| solution-architect decide (1 run) | opus / medium | 3 | 3 | 0 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 8 | 7 | 1 | 1 | 0 |
| code-reviewer (2 runs) | sonnet / high (the user's experiment; default opus / high) | 8 | 7 | 1 | 1 | 0 |
| ux-reviewer (2 runs) | opus / medium | 5 | 4 | 0 | 0 | 1 |
| prompt-auditor | opus / high | 6 | 6 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 1 defect, 5 observations | 1 | 2 (B-92) | 0 | 0 |
| makers' reports (software engineer) | sonnet / medium and high | 5 | 5 | 0 | 0 | 0 |

The architecture review's F-01 and the code review's F-04 are one finding (counted in both
rows); it is the one item under Decisions for you, 3.

## Findings

PROPOSE:

- spec-reviewer F-01 to F-10 (4 major, 6 minor): all fixed in the deltas (busy-database
  exception in failure-reporting, scenarios that add or finish a task while `watch` runs,
  the closed pipe, the notification's environment in the GIVEN, wording, the interval,
  `[low]` and the tie order). Report: `docs/reviews/spec-review/2026-11-29-add-task-notifications.md`.
- solution-architect decide F-01 major (rescheduling and a missing driver): fixed; QS-08 is
  added, and an undo scenario is added. Rescheduling: no command changes a due time yet,
  so ADR-14 says the change that adds one decides re-arming. F-02 major (stale statements
  in ADR-09, ADR-22 and the storage rule): fixed. F-03 minor (`subprocess` fitness test):
  fixed.

BUILD (makers' reports and the Lead's checks):

- software-engineer F-01 blocker test-dispute, two test modules named `test_reminders.py`
  stopped collection: fixed (the service one renamed `test_reminder_service.py`).
- software-engineer F-02 major test-dispute, a fake `powershell.exe` needed `PATH` for
  `sleep`: fixed (`/bin/sleep`).
- Lead: the software engineer removed the close-on-failure of `open_existing_connection`,
  saying the pragma cannot fail; it does fail on a file that is not a database (checked):
  a test proving the leak, then the close restored.
- software-engineer F-01 minor test-dispute, a step compared standard error exactly while
  the scenario says "no other text": fixed in the step (non-empty lines); proved by a
  mutation that prints a busy line.
- software-engineer F-02 minor contract, `cli` recognized a busy error by its class name:
  fixed in the design; the service now turns a busy database into an empty list.

VERIFY round 1:

- code-reviewer F-01 major test-weakness, the race tests rarely overlap: a deterministic
  test runs a competing claim between the read-only check and the lock. The mutation
  "select before the lock" fails it 3 of 3 runs; the racing tests caught it in only some
  runs.
- code-reviewer F-02 and architecture F-02 major, a non-UTF-8 byte in PowerShell's error
  output would end `watch` with `UnicodeDecodeError`: fixed (output not captured, payload
  as ASCII bytes), with two tests.
- code-reviewer F-03 major, `status` is read-only in zsh, so the README's zsh hook failed:
  fixed (`local last=$?` in both).
- code-reviewer F-04 minor and architecture F-01 major, `Path.exists()` can raise
  `PermissionError` for a folder that cannot be searched: sent to B-68 (Decisions, 3).
- code-reviewer F-05 minor (one `UPDATE ... WHERE` the predicate), F-06 minor (an unused
  settings copy), F-07 minor (the README's tuning values): fixed.
- architecture F-03 minor (the storage rule's boundary list), F-04 minor (a fitness test
  that only the claim writes `announced_utc`): fixed.
- ux-reviewer F-01 minor (the cost of `--toast` in a prompt hook), F-02 minor (`watch
  --help`'s description named only the loop), F-03 minor (overdue tasks after an upgrade):
  fixed; seen in passing, a Ctrl-C during the start-up open exited 130: fixed, with a test.
- prompt-auditor F-01 to F-06 minor (the storage boundary list, the reminder busy timeout,
  a pointer to a register entry not yet written, an ambiguous allowance, L-50's core place
  in GROOM step 4, the roster's retro interval of 4 against the skill's 8): fixed.
- QA R-24, D-12 wrong: `tq watch --once` was silent on a database from a newer `tq`; fixed
  (refused with the text every command gives, through a shared `newer_version_error`), with
  a unit test; QA-123 passes in the scripted pass after the fixes, so D-12 is verified.
  Observations: Ctrl-C's empty line (settled by the step fix); `tq watch --help extra`
  shows help (the spec now says `--help` shows help, as for every command); the toast's
  success path is not testable in the QA runner (no `@env PATH`) and the runner's 60 s
  cap makes the loop scenarios wait on real due times: both added to B-92; an older
  database at the hook waits for another command to upgrade it (README note, RK-16).

VERIFY round 2 (no third review; minor findings fixed, L-38):

- code-reviewer F-01 minor and architecture F-02 minor, two docstrings made untrue by the
  D-12 fix: fixed.
- architecture F-01 minor (the storage rule claimed `claim_due_tasks` translates its
  `OSError`), F-04 minor (the `subprocess` rule narrowed to storage): fixed in the rules.
- architecture F-03 minor, the `announced_utc` fitness test allowed `schema.py` and used a
  subset: fixed (equality, the claim only); proved by its mutation.
- ux-reviewer F-01 minor (two "busy database" waits in one README list): fixed.
- ux-reviewer F-02 minor, dismissed: "about half a second" for `--toast` is measured (the
  spike's whole `powershell.exe` call took 0.44 to 0.45 s).

Process findings (minor):

- The QA engineer ran about 24 minutes against its 20-minute time box. The cause: the
  scripted pack now takes about 4 minutes longer, because three new loop scenarios wait
  on real due times. Nothing was hung (checked with `ps`).
- The workflow `red` task cannot take a parametrized test id that holds spaces, and a
  collection error in one file stops the whole red run. The Lead checked those failures
  with pytest directly, four times. This is B-94, not yet placed.
- The Lead edited `tasks.md` after saving a code-lane fingerprint and re-saved it before
  the maker could write. The Lead also edited a QA tag after a maker's clean check, so the
  `green` check flagged it; the gate command was then run directly.

## Maker edits to watched paths

- Changed: `tests/unit/test_architecture_rules.py` (+165 -1): the `subprocess` fitness test
  (FT-1) and its samples, the start-up import test widened to `watch --once` (FT-5), the
  service-boundary entry for `reminders.py`, `watch` in the command names, and the
  `announced_utc` fitness test. Every change is in the design's D6 or a review finding;
  no existing check was loosened.
- New: none.

## Decisions for you

1. **ADR-14 (proposed).** *Reminders for due tasks: one claim step in storage that reads
   before it locks, delivered by `tq watch`, its one-shot form in a prompt hook, and an
   opt-in Windows toast.* I recommend accepting it, because the code, the tests and the
   fitness tests now follow it, and it records the spike's figures.
2. **Register entries (drafts from the architecture review, as restated after the
   fixes).**
   - RK-01 change:
     - status: open, likelihood: medium → status: mitigating, likelihood: low;
     - mitigation gains: the spike measured `tq list` at a median of 37.7 to 38.3 ms; the
       hook `watch --once` reads before it locks and creates and migrates nothing; it
       measured a median of 37.8 and 37.9 ms (p95 40.5 and 40.7 ms); the toast is
       imported only with `--toast`, which the start-up import test checks; above 45 ms,
       lazy-import `cli.capture`;
     - review: when the installed `watch --once` measures above 45 ms median, or a change
       adds an import on its path;
     - links gain: QS-08.
   - RK-13 (new, accepted, medium/low): the toast depends on WSL interop and Windows
     PowerShell 5.1's WinRT call. Mitigation (accept): it is opt-in, the terminal line
     comes first, one failure line per run, and the output is not captured.
   - RK-14 (new, accepted, low/medium): at-most-once delivery can lose a reminder if
     `watch` is killed, or its reader goes away, between the claim's commit and the
     print. Mitigation (accept): chosen over at-least-once, so that `watch` and the hook
     never both remind one task; a closed pipe exits 141.
   - RK-15 (new, mitigating, low/medium): the claim's SQL restates the domain's rule for
     an active task. Mitigation (reduce): a storage test compares the two for every
     combination of states, and the check, select and mark share one predicate.
   - RK-16 (new, accepted, medium/low): the prompt hook is silent on a database that
     another command has not upgraded yet. Mitigation (accept): the README says to run
     any command once after an upgrade and to restart `watch`; a newer database is
     refused (D-12).
   - I recommend accepting all five, because each names a real trade-off that this change
     made on purpose.
3. **The unsearchable data folder** (architecture F-01, major; code review F-04). With the
   data folder at `chmod 000`, `tq watch --once` prints `tq: cannot write the output:
   Permission denied` and exits 1, and so do `tq list` and `tq add`. I checked all three:
   one line, no traceback. I recommend the backlog (B-68, settle-database-failures,
   wave 3), because the misleading text comes from the shared path checks and
   `cli/exits.py`, not from this change. B-68's estimate is raised to $11-20 and 25-50
   minutes.
4. **The tier experiment** (L-50): the code reviewer ran on sonnet / high instead of opus /
   high.
   - The first run found 3 majors, and all were real; two of them only it found (the
     race-test weakness and the zsh hook).
   - Its rerun found 1 minor.
   - Cost: $0.82 for 2 runs, against opus / high's usual $1 to $3.6 per run in the ledger.
   - I recommend keeping opus / high as the default and comparing again at R-06, as L-50
     says, because one change is not enough evidence to move a tier.
5. **The notification in the demo.** Did a `tq: 1 task due` notification with
   `#3  water plants` appear at about 22:54? It is the only check of the toast's success
   path on your machine. QA's runner cannot reach `powershell.exe`, and the tests use a
   fake. If it did not appear, I'll look into it before CLOSE.

## Team cost

From the `report` task (harvested 300 runs):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-sonnet-5-5 | high | 2 | 956,727 | 0.82 | 0.41 |
| prompt-auditor | claude-opus-5-5 | high | 1 | 801,259 | 0.83 | 0.83 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 6,817,982 | 0.51 | 0.51 |
| software-engineer | claude-sonnet-5-5 | high | 1 | 1,031,137 | 0.37 | 0.37 |
| software-engineer | claude-sonnet-5-5 | medium | 5 | 2,079,876 | 0.90 | 0.18 |
| solution-architect | claude-opus-5-5 | medium | 3 | 1,727,787 | 2.70 | 0.90 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 141,307 | 0.44 | 0.44 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 1,713,267 | 1.09 | 0.18 |
| test-engineer | claude-sonnet-5-5 | medium | 1 | 3,408,341 | 1.25 | 1.25 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 380,198 | 0.81 | 0.41 |
| **agents** | | | **23** | | **9.74** | |
| lead (this session) | claude-opus-5-5 | high | 1 | 51,506,994 | 16.67 | |

The Lead session total, $16.67, includes PROPOSE and the spike. Its first call held 44,480
tokens of context, under the 50,000-token mark.

Work per backlog item: each of the 23 runs served B-70 and B-07 together. The `work` table
lists each run under both items:

- test engineer: 7 runs, $2.33, tasks 1, 1.2, 2 and 2.2, 29 files;
- software engineer: 6 runs, $1.28, tasks 1.3 and 2.3, 22 files, 5 findings;
- solution architect: 3 runs, $2.70, 11 findings;
- code reviewer: 2 runs, $0.82, 8 findings;
- spec reviewer: 1 run, $0.44, 10 findings;
- UX reviewer: 2 runs, $0.81, 5 findings;
- prompt auditor: 1 run, $0.83, 6 findings;
- QA engineer: 1 run, $0.51, 1 finding, 14 files.

No run is without a work record.

Estimate against actuals:

| | Estimate | Actual | |
|---|---|---|---|
| Size | large | large: 3 capabilities (1 new, 25 scenarios), 4 new source modules, 1 ADR revised | inside |
| Cost | $30-52 | $26.41 ($9.74 agents + $16.67 Lead) | below the range |
| Time, G1 to G2 | 60-120 min | about 78 min (19:42 to 21:00 UTC) | inside |

The two wave-1 rows were estimated at $30-56 and 45-115 minutes as separate changes. One
change, with one review round over the whole wave, came in below the low end of their
cost.

## Tier changes

- code-reviewer: sonnet / high for this change only, by the user's instruction (L-50, an
  experiment). The roster's default, opus / high, is unchanged. The code reviewer was
  still not below the makers.
- test-engineer: one run raised to medium (group 2, a complex task group), as the roster
  allows.
- software-engineer: one run raised to high (group 2's code), as the roster allows.

Reply "accept", or say what to change.
