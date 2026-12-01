# Acceptance: reschedule-and-duplicate

## Outcome

- `tq 3 --due fri 17:00` gives a task a new due time, and `tq 3 5 --due +2h` does several
  at once, all or nothing. The due words are read as `add` reads them, `-1h` included, and
  refused the same way. `--due none` removes the due time. The confirmation is
  `rescheduled #3  call dentist  (due Fri 4 Dec 17:00)`.
- A done task is refused with `tq undo`, and a task in the bin with `tq restore`.
- `tq watch` reminds a rescheduled task again at its new time.
- `tq 3` (or `tq 3 5`) shows tasks in any state, in the layout of `tq list`, marked
  `(done)`, `(in the bin)` or `(done, in the bin)`.
- `tq dup 3 [--due …]` adds a copy of any task, with its title and priority, as a new
  active task.
- `tq --help` lists `dup` and the `ID` form, and `tq 1 --help` and `tq dup --help` show
  their usage. Completes B-95.

## Demo

Throwaway data directory, Tuesday 1 December 2026, about 20:10 local time:

```
$ tq add call dentist -p high --due tomorrow 9am
added #1  call dentist  [high]  (due Wed 2 Dec 09:00)
$ tq add water plants
added #2  water plants
$ tq 1 2
#1  high  Wed 2 Dec 09:00  call dentist
#2  -     -                water plants
$ tq 1 --due fri 17:00
rescheduled #1  call dentist  [high]  (due Fri 4 Dec 17:00)
$ tq 2 --due +2h
rescheduled #2  water plants  (due Tue 1 Dec 22:11)
$ tq done 2
done #2  water plants
$ tq 2
#2  -  Tue 1 Dec 22:11 (done)  water plants
$ tq 2 --due +1h
tq: Task #2 is done; put it back on the list first with: tq undo 2          [exit 1]
$ tq dup 2 --due sat 10am
added #3  water plants  (due Sat 5 Dec 10:00)
$ tq 1 2 3
#1  high  Fri 4 Dec 17:00         call dentist
#2  -     Tue 1 Dec 22:11 (done)  water plants
#3  -     Sat 5 Dec 10:00         water plants
$ tq 1 --due none
rescheduled #1  call dentist  [high]  (no due time)
$ tq 1 --due -1h
tq: Unrecognized due time '-1h'. Use YYYY-MM-DD HH:MM (…), or HH:MM.         [exit 1]
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.18ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  590 files already formatted
ok    mypy                    0.1s  Success: no issues found in 105 source files
ok    pytest --cov           16.5s  3711 passed in 15.96s | TOTAL 4339 0 1048 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA (R-32, before the fixes): 187 scenarios, 187 passed, 0 known, 0 failed, 0 fixed?. The
`fixes` task's pass after the first fix round gave 187 of 187 passed, with 0 open and
0 blocking defects. The second fix round changed only docstrings and tests; the gates above
ran after it.

`tq watch --once` start-up (RK-01), 50 runs interleaved with HEAD: median 39.7 ms
(HEAD 40.2 ms), p95 43.6 ms (HEAD 43.0 ms). It is unchanged by this change.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (PROPOSE) | opus / medium | 11 (3 major, 8 minor) | 11 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 9 (1 major, 8 minor) | 8 | 1 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 6 (2 major, 4 minor) | 5 | 0 | 1 | 0 |
| ux-reviewer (2 runs) | opus / medium | 4 (1 major, 3 minor) | 3 | 1 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 2 (1 major, 1 minor) | 2 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects (4 scenarios added, 3 updated) | - | - | - | - |

## Findings

Spec review (PROPOSE, `docs/reviews/spec-review/2026-12-01-reschedule-and-duplicate.md`):
all 11 were fixed in the deltas.

Code review, round 1:
- F-01 test-weakness, major, auto-fixed. Nothing tested that a reschedule clears only the
  named tasks' reminded marks. The new test is
  `test_only_the_named_tasks_lose_the_reminded_mark`. The mutation that drops `WHERE id = ?`
  survived before and is caught now.
- F-02 readability, minor, auto-fixed: `id_command` now branches once to `_show` and
  `_reschedule`, and shares `_give_a_time`.
- F-03 readability, minor, auto-fixed: the help-column test is simpler.
- F-04 readability, minor, auto-fixed: the `storage/reminders.py` docstring names
  `clear_reminded`.
- F-05 correctness, minor (a hypothesis), backlog B-104: `tq 3` reads under the write
  lock, as purge's listing does. The fix is a read-only transaction helper in
  `connection.py`, which is another module.

Code review, round 2 (minor ones only, all fixed):
- F-01 test-weakness: the `announced_utc` fitness test now also reports module-level write
  constants. The mutation `_RESET = "UPDATE tasks SET announced_utc = NULL"` is caught.
- F-02 readability: the `cli/parsers.py` docstring and its README line.
- F-03: the "no tool checks these" heading. It is fixed together with prompt audit F-02.
- F-04 simplification: a redundant assertion in the dup help test.

Architecture review, round 1:
- F-01 rule-violation, major, auto-fixed. `TaskService` inherited from
  `StateChangeService` only to split a file. It now uses composition,
  `service.changes.*`, as storage does with `store.changes`.
- F-02 stale-decision, minor, auto-fixed: ADR-14 gets a dated consequence line (a new due
  time re-arms the reminder). QS-08's response and the drivers' attributes are updated.
- F-03 fitness-gap, minor, auto-fixed: a new test, `test_no_class_of_tq_inherits_for_code_reuse`.
- F-04 fitness-gap, minor, auto-fixed. The test is renamed
  `test_only_storage_reminders_writes_announced_utc`, it gains a check scoped to the
  function, and the storage-rule bullets are merged.

Architecture review, round 2:
- F-01 undocumented-decision, major, escalated (Decisions for you, 1).
- F-02 stale-decision, minor, auto-fixed. The base-class rule in
  `.claude/rules/architecture.md` now names its test, and the section heading no longer
  says that no tool checks it.

UX review:
- F-01 contract-drift, major, auto-fixed. `tq 1 --due -1h` and `tq dup 1 --due -1h` were
  usage errors (status 2), where `add` refuses `-1h` as an unrecognized time (status 1).
  The dash-digit rule now sits in the shared `cli/parsers.py` and is used by all three.
- F-02 and F-03 consistency, minor, auto-fixed: the `--due` help says "up to the next
  option", and dup's ID help gives the quoting note.
- F-04 message-clarity, minor, backlog B-105: a hint for `tq 3 done`. It is new
  user-visible text and needs a scenario.
- Rerun: no findings.

Prompt audit:
- F-01 contradiction, major, auto-fixed. The base-class rule said no ABC or `Protocol` may
  be a base, while the over-abstract bullet allowed them after two uses. That bullet now
  says to stop and raise it.
- F-02 contradiction, minor, auto-fixed: the heading is now "Design judgment", with a line
  saying that bullets naming a test are checked at the gates.
- Rerun: no findings.

QA (R-32): no defects. Notes from it:
- The `--due today` refusal after 09:00 cannot be pinned in the QA runner, so the behavior
  tests cover it with an injected clock.
- `qa/areas.json` lacked the three new capabilities. The Lead added them, which the
  archive needs (`test_every_spec_capability_has_an_entry_in_areas_json`).
- QA-191 adds about 3 minutes to the QA pack.

BUILD disputes and gaps:
- Group 1's code broke two existing rules that the design missed: the 200-line limit on
  `service/tasks.py` (230 lines) and ADR-14's test that only one module writes the
  reminded mark. The Lead amended D4 (the clearing goes into `reminders.py`) and D5 (the
  split), and the makers rebuilt.
- Four test-disputes were accepted and their tests updated:
  - the service boundary map (twice);
  - the command-name list gains `dup`;
  - the 1000-ID step now ignores letter case.
- The Lead found that the group 2 code put the `done` and `dup` help lines one column out
  of line. No test had caught it, so a new failing test pins the alignment and it was fixed.
- The reminder step "the first `tq watch --once` printed" now searches every earlier
  output, because a reschedule runs between the two checks. It is slightly weaker, but only
  a `watch` run prints a `due #` line.

Dismissed:
- Code review, seen in passing: `--due` is checked before the 1000-ID limit. The spec only
  requires the limit before reading tasks, and that holds.
- Architecture, seen in passing: `dup` copies the title without `check_new_task`. The copy
  repeats a title that was stored and checked when the source was added, and the spec says
  it copies the title.
- UX, seen in passing: the `ID` help line is about 86 characters, close to `list`'s 84.

Process findings (minor):
- The QA engineer overran its 20-minute time box (24 minutes). It ran the whole scripted
  pack itself, about 12 minutes of 62-second waits plus the new 3-minute QA-191. The Lead
  checked the processes, found them progressing, and gave it 10 more minutes.
- The first group 1 test run failed at collection, because the new files imported missing
  names at module level. It was rerun with the imports inside the tests.
- The design did not count the line headroom of `service/tasks.py` (175 of 200 lines
  before three new methods). The two BUILD amendments came from that. RK-19 below targets
  it, and `cli/parsers.py` now stands at 197 of 200.

## Maker edits to watched paths

- `tests/unit/test_architecture_rules.py` (+123 −1), with these edits:
  - the boundary map lists `TaskStore` for both service modules;
  - `dup` is in the command list;
  - `test_only_the_claim_writes_announced_utc` is renamed, with a function-scoped checker
    that also reports module-level constants;
  - new: `test_no_class_of_tq_inherits_for_code_reuse`, with sample tests for its checker.
  - None loosens a gate: the two list edits follow the design's amendments, and the rest
    add checks.
- New files in watched paths: none.

## Decisions for you

1. **A reschedule of an overdue task loses its old due time** (architecture rerun F-01,
   major). `--due` refuses past times, as `add` does, so once a task is overdue its old due
   time can't be given back after a reschedule or `--due none`. The drivers said nothing a
   single everyday command does is unrecoverable, except `purge`.
   - (a) Accept the trade-off. The drivers already carry this wording, marked for this
     decision: a reschedule can be taken back while the old time is still ahead.
   - (b) Keep the driver as it was and open a backlog item for a way to restore the old due
     time.

   I recommend (a) because you chose reschedule as a change of the due time only, read the
   way `add` reads it. An overdue task's old time has already passed, so giving it back
   would only make the task overdue again. "accept" takes (a), and I'll then add the
   trade-off to ADR-14's consequence line.
2. **RK-19 register entry** (architecture review, proposed). Crowded modules get split
   during BUILD, under time pressure.
   - likelihood and impact: medium/medium.
   - The modules at risk are `task_changes.py` (190 of 200 lines), `errors.py` (178) and
     `parsers.py` (now 197).
   - Mitigation: the design names every touched module above 85% of its limit and plans
     its split as a first task group.

   I recommend accepting it, because it is the cause of both BUILD amendments here.
3. **RK-20 register entry** (architecture rerun, proposed). An overdue task rescheduled by
   mistake loses its old due time.
   - likelihood and impact: medium/medium; status open.
   - Mitigation: transfer, by your decision 1.
   - Review trigger: the first report of a lost due time, or the next change to how
     `--due` is read.

   I recommend accepting it with decision 1(a), because it keeps the trade-off visible.
4. **RK-01, a change to an existing entry**:
   - What: its mitigation gains this change's measurement (median 39.7 ms, HEAD 40.2 ms,
     p95 43.6 ms).
   - Status: already written in `docs/architecture/risks.md`; "accept" keeps it.

ADRs of this change: none drafted. ADR-14 gains a dated consequence line, which reverses
none of its rules.

After CLOSE a grooming is due: 3 items wait under "Not yet placed" (B-103, B-104, B-105).

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,451,765 | 1.83 | 0.92 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 352,652 | 0.48 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 28,904,445 | 1.57 | 1.57 |
| software-engineer | claude-sonnet-5-5 | medium | 7 | 2,310,459 | 1.33 | 0.19 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,215,544 | 1.47 | 0.73 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 301,516 | 0.64 | 0.64 |
| test-engineer | claude-sonnet-5-5 | low | 9 | 3,644,523 | 1.83 | 0.20 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 784,345 | 0.90 | 0.45 |

Agents: $10.06 over 26 runs. Lead session: $14.39, 37,774,550 tokens. That figure is the
whole session, PROPOSE included. The first call's context was 44,440 tokens, under 50,000.

Work records: every run is for B-95, and none is missing a record.

| Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|
| code-reviewer | 2 | 1.83 | - | 9 (1 major, 8 minor) | 0 |
| prompt-auditor | 2 | 0.48 | - | 2 (1 major, 1 minor) | 0 |
| qa-engineer | 1 | 1.57 | - | - | 11 |
| software-engineer | 7 | 1.33 | 1.3, 2.3, 3, 3.2 | 7 (4 major, 3 minor) | 31 |
| solution-architect | 2 | 1.47 | - | 6 (2 major, 4 minor) | 0 |
| spec-reviewer | 1 | 0.64 | - | 11 (3 major, 8 minor) | 0 |
| test-engineer | 9 | 1.83 | 1, 1.2, 2.2, 3, 3.1 | - | 34 |
| ux-reviewer | 2 | 0.90 | - | 4 (1 major, 3 minor) | 0 |

The software engineer's "findings" are its test-disputes and design gaps, not code
defects.

Estimate against actuals:
- Size: large, as estimated (35 scenarios, about 40 files).
- Cost: $24.45 ($10.06 agents and $14.39 Lead), just below the $25–45 range. The Lead
  figure includes PROPOSE.
- Time: 18:45 to 20:15 from G1 to G2, 90 minutes, inside the 60–110 range.

## Tier changes

None.

Reply "accept", or say what to change.
