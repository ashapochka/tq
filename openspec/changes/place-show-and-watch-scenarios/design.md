# Design

## Interview

The run's first interview, 2026-12-11, for the run explain-numeric-date-refusal,
place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify and
raise-python-floor. The user's answers:

- Spending cap: none.
- Push each change as it closes: yes.
- B-196's example: the next 31 January, computed. The user chose it over an example made of a
  month name only, and over a fixed `2027-01-31`, which ages from February 2027.
- B-195's scenario states today's behavior (that change's own question; recorded here because
  the first interview asked it).

## D1. task-show: the clause, not a move

"Show tasks by ID" gains the sentence that an ID naming no task is refused as "An unknown ID
in the task ID form is named without leading zeros" says, naming that requirement in quotes.
The scenario "Unknown ID refused by the ID form" stays where it is. OpenSpec `--strict` caps
requirement text at 500 characters and the text was 469, so other wording is shortened without
changing its meaning ("besides `--help` and `-h` as program-help says" becomes "`--help` and
`-h` (program-help)").

Why not move the scenario: OpenSpec refuses a MODIFIED block that drops a scenario and refuses
one requirement in both REMOVED and ADDED; a rename would ripple into program-help's and
task-show's own references to the name (checked on a scratch copy, 2026-12-11).

## D2. task-reminders: a running watch

The requirement's text (corrected during apply, after the spec review) says that nothing is
written to standard error but the start line a running `watch` printed when it started
(`watch --once` prints none; the old "nothing written to standard error" is contradicted by a
running watch's start line), no longer deferring that part to program-help, and that a running `watch` finds that the reader is gone only when it next writes, so it ends
at its next reminder.

The spec review (2026-12-11) added "Reader goes away from a check of two tasks" (its F-01:
"every task of the check" was checked with one task only; probed the same day, both tasks
count as reminded) and had the text say which standard-error line a running watch may leave
(its F-02) and that a refused unknown ID prints no task (its F-03). The new scenario "Reader
of a running watch goes away" states today's behavior, probed on
2026-12-11 on a throwaway data directory: `tq watch | head -1` with two tasks due a minute
apart ended 91 s later with status 141 at the second reminder, standard error held only the
start line, and a later `tq watch --once` printed nothing. "Reader of watch output goes away"
is unchanged.

## D3. Test strategy and layers

- **Behavior (Gherkin):** the new scenario goes in `tests/product/features/task_reminders.feature`
  under the requirement's comment line, steps in `tests/product/features/test_task_reminders.py`
  and `tests/support/steps_reminders.py` (the `_run_into_pipe` helper and the `tq watch ... for
  N seconds` step are the starting points). The scenario's times come from the injected clock,
  as the other watch scenarios do; no real waiting. It passes on today's code by design: a
  boundary guard (the red check names it with `--passing`). If the in-process harness cannot
  close the pipe after the first line of a running watch, the test engineer says so and the
  Lead decides.
- **task-show:** no test change; the scenario is unchanged.
- **Unit and end-to-end:** none. No code changes, and nothing here needs the installed process.
- Lint tools and coverage: unchanged (ruff with `--no-cache`, mypy strict, pytest with 100%
  branch coverage of `src/` and `scripts/`).
- Package tree and layers: no file is added in `src/` and no layer rule changes.
- New abstraction: none.

## Estimate

Small (1 task group, 1 test-engineer run and no maker; 4 files; 2 requirements reworded and
1 scenario added; reviewers: code, QA; no decision draft). $4-10, 20-40 min from G1 to G2, as
planned; comparables clarify-spec-wording ($9.50, 19 min) and regroup-spec-requirements
($10.69, 19 min), at the low side since no code changes. Kind: other.

## Risks

None above low. The new scenario's harness may not close the pipe of a running watch in
process; the test engineer reports it, and the Lead decides the layer (low/low, this change).

## ADR candidates

None: no decision outlives this change.
