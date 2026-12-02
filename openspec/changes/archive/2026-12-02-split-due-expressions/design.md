# Design

## Interview

Held on 2026-12-01, before the unattended run of the rest of wave 3 (L-53): a local time
that happens twice in the autumn (`2027-10-31 02:30` in Europe/Berlin) means its **first
instant**, the summer-time one (the user's choice; it is what calendar programs and
Python's default do, and the earlier reminder is the safer one). Everything else in B-01 was
decided by the reviews it merges: split along the three jobs (2026-11-30 F-04), one
statement of the due-time format (F-07), one message for a time not in the future (F-09:
the code already gives one), dates for undated scenarios (F-12), one term each (F-13: the
"accepted forms", "the task database").

## D1. The split (delta specs; built by a script from the main specs, so every moved
requirement keeps its scenarios word for word except the fixes named here)

| Requirement in task-capture | Goes to | Name there |
|---|---|---|
| Schedule a task with an absolute date and time | due-expressions | An absolute date and time |
| Schedule a task with a relative offset | due-expressions | A relative offset |
| Schedule a task with a time of day | due-expressions | A time of day alone |
| Reject a due time in the past | due-expressions | A due time must be in the future |
| Reject unrecognized due formats | due-expressions | An unrecognized due expression is refused |
| Named days as dates ... A date or time outside the calendar or the clock lists the accepted forms (12 more) | due-expressions | unchanged |
| Display times in local time | due-expressions | How a due time is written (its time-zone-change scenario goes to task-list) |
| Tasks are kept in the data location; Stored tasks survive interrupts and crashes | task-storage | unchanged |
| the other 15 | stay | 5 MODIFIED for the terms; "Add a task from the command line" says its `--due` value is a due expression |

New in due-expressions: "A time repeated by a daylight-saving change means its first
instant", scenario "Due time in the daylight-saving overlap": in Europe/Berlin, `tq add
call --due 2027-10-31 02:30`; after the time zone changes to UTC+00:00, `tq list` shows
`Sun 31 Oct 2027 00:30`.

Text fixes in the moved scenarios: "Explicit past date" pins `tq: The due time 2020-01-01
09:00 is in the past or now. It must be in the future.` and status 1; "Today with a time
already passed" and "Zero offset" pin the message's end and status 1; "Future absolute due
time", "Slash separated year-first date", "T separator between date and time" and
"One-digit hour" get `GIVEN the local date is Tuesday 24 November 2026`; "the accepted due
formats" becomes "the accepted forms" everywhere (also due-preview).

Spec review (`docs/reviews/spec-review/2026-12-02-split-due-expressions.md`): eight
findings, all fixed by a second pass of the build script: the past-time rule names the
date-only exception and writes its time `YYYY-MM-DD HH:MM`; the format rule leaves out
error messages that name a due time; "Confirmation names the interpreted due time" points
at due-expressions; "Future absolute due time" pins its line; "the accepted forms" and "the
task database" also in failure-reporting, task-duplication, task-rescheduling and
task-priority (MODIFIED blocks, scenarios kept); due-expressions' requirement texts say
"due expression".

## D2. The Gherkin follows its requirements

- `tests/features/task_capture_flexible_due.feature` becomes
  `tests/features/due_expressions.feature` (git mv), and its binder
  `test_task_capture_flexible_due.py` becomes `test_due_expressions.py` (it keeps binding
  `due_preview.feature` too).
- The scenarios of the moved requirements leave `task_capture.feature` for
  `due_expressions.feature`, under `# Requirement:` comments with the new names, in the
  order of the delta.
- `tests/features/task_storage.feature` (new) and `test_task_storage.py` (new binder) take
  the two storage requirements' scenarios.
- "Due time keeps its meaning when the time zone changes" moves to `task_list.feature`.
- Steps: the "accepted forms" wording and the new message ends; a step "the local time
  zone changes to UTC+00:00" beside the UTC+01:00 one (`steps_common.py`), only if no step
  covers it.
- The overlap scenario passes on the current code (Python's default `fold=0` is the first
  instant): red only under the mutation `datetime.combine(day, wanted).replace(fold=1)
  .astimezone()` in `src/tq/domain/due/resolve.py`, which the Lead runs.

## Package tree and layers

No source module changes. `STRUCTURE.md` and `README.md` name no feature file.

## Test strategy

Behavior only: every scenario of the deltas runs under its new feature file; the
traceability check confirms every spec scenario still has a Gherkin scenario. No unit or
end-to-end test changes; the gates as always (ruff `--no-cache`, mypy strict, 100% branch
coverage).

## ADR candidates

None: the overlap rule is the user's product decision, recorded in the spec.

## Estimate

Counted: 1 test-engineer run (a mechanical migration across 8 test files), no
software-engineer run; 5 delta specs, about 95 scenarios moved, 1 new; reviewers: spec
review (large), code review of the test diff, QA (areas: due), prompt audit (L-54 from
polish-task-id-form). Size **large** (spec volume). Comparable: polish-cli-wording
($28.23), reschedule-and-duplicate ($24.45), close-spec-gaps ($18.80). Range **$28-50,
30-80 min** (the plan's estimate).

## Risks

- A scenario lost or doubled in the move: low/medium; the traceability check finds a
  missing name, and the code review checks that each feature file holds what its spec does.
- Does not outlive the change.
