# Proposal

## Why

QA and the whole-spec review of 2026-11-27 left `add`, `when` and their specs with
undecided and wrong corners:

- **B-21**: seven behaviors QA saw that no spec states. The user decided each one in the
  PROPOSE interview (design: Interview). B-21 also carries ADR-16's rules 1 and 2:
  - move the three command-line hints out of `domain` and `service` into `cli`;
  - add a fitness test against new ones;
  - say in which order a bad due time and an unusable database are reported.
- **B-19**: four open QA defects.
  - D-04: the last day of 9999 is called "not a real date".
  - D-05: a due value starting with a dash is reported as missing.
  - D-06: `list` and `add` accept abbreviated options.
  - D-10: an ID of thousands of digits gets an internal-sounding usage error.
- **B-31**: `add` with its output closed stores the task and exits 141, and no spec says so.
- **The whole-spec review** (accepted by the user as "majors plus the add/due minors"):
  - F-01: a contradiction about date-only values for today. B-03 is the same question for
    `today 8am`.
  - F-02, F-03: scenarios whose result depends on an unset clock.
  - F-04: a scenario that passes before the feature exists.
  - F-07: two ambiguity scenarios that do not check the message.
  - F-09, F-10: the empty-title rule and a whitespace-only title argument.
  - F-14: a confirmation scenario with no concrete value.

## What Changes

- **Due times**:
  - `5 pm` and `5:30 pm` (am/pm after a space) are accepted.
  - A due value starting with a dash (`-1h`) gets the "unrecognized due time" error, in
    `add --due` and in `when`.
  - A due time on or after 31 Dec 9999 gets "too far in the future; tq accepts due times
    before 31 Dec 9999" instead of "not a real date".
  - A time skipped by a daylight-saving change moves forward (spec of today's behavior).
  - A repeated `--due` keeps the last value (spec of today's behavior).
  - A date-only value for today after 09:00 is refused for `today` and a full date, and
    moves to next week or next year for a weekday or a month and day (spec of today's
    behavior, F-01). `today 8am` after 08:00 is refused as past (B-03).
- **Titles**:
  - Tabs and other control characters become spaces.
  - A title word like `-5` stays a title word.
  - Another dash word gets a usage error that also says to write `--` before the title.
  - `tq add "   "` is refused at once without a prompt (spec of today's behavior, F-10).
- **Command line**:
  - `tq` alone prints the command list (exit 2).
  - `tq --version` prints `tq 0.1.0`.
  - Abbreviated options (`--don`, `--pri`) are refused.
  - A task ID of any length that names no task gets "There is no task #N." (D-10).
  - A repeated `-p` keeps the last value (spec of today's behavior).
- **Failures**:
  - An unknown `TZ` (`TZ=Nowhere/Land`) gets one warning line, `tq: warning: ...`, and
    the command goes on in UTC.
  - `add` checks the title, priority and due time before it opens the database, so a bad
    due time is reported even when the database is unusable.
  - `add` with its output closed is specified: the task is stored and the exit status is
    141; cut off at the title prompt, nothing is stored.
- **ADR-16 rules 1 and 2**:
  - `domain`, `service` and `storage` raise messages that name no subcommand and no
    option.
  - `cli` adds the `restore` hint, the "give a time" example and the title-first hint,
    with text built in `render`.
  - `when` no longer gets `add`'s title advice, and its time example reads
    `tq when today 17:00`.
  - A fitness test keeps the rules.
- **Spec fixes with no behavior change**:
  - F-02, F-03: set the clock in five scenarios.
  - F-04, F-07, F-14: give three scenarios positive, concrete outcomes.
  - F-09: the empty-title error is checked in both empty-title scenarios.
  - The confirmation line's format is stated (F-14).

## Capabilities

### New Capabilities

- `program-help`: what `tq` with no command and `tq --version` print.

### Modified Capabilities

- `task-capture`: confirmation format, empty and dash titles, control characters, the
  default time for today, `today` with a past time, spaced am/pm, a repeated `--due`, a
  due value starting with a dash, the daylight-saving gap, the year-9999 limit, unabbreviated
  options, ambiguity messages.
- `due-preview`: `when` errors fit `when` (no title advice, its own time example); a due
  value starting with a dash.
- `failure-reporting`: `add` with a closed output; input checked before the database; an
  unknown time zone warned about.
- `task-priority`: a repeated `-p` keeps the last value.
- `task-list`: fixed date in two ordering scenarios (F-03); a positive outcome for
  "Listing twice" (F-04); an abbreviated view option is refused (D-06).
- `task-removal`: fixed time of day in three scenarios (F-02); an ID of thousands of
  digits (D-10).
- `task-completion`: an ID of thousands of digits (D-10), and an ID with leading zeros is
  named without them.

## Impact

- Backlog: completes B-21, B-19, B-31 and B-03. B-01's trigger ("before adding or changing
  any due-time form") fires because `5 pm` is a new form; the user chose at PROPOSE to keep
  the split in the backlog, so B-01's trigger is narrowed to the next due-form change after
  this one. B-02 (wording) is related: the new text uses "due value", and B-02 stays open
  for the rest. The other findings of the review are B-52..B-57, and F-05 is B-01.
- Defects: D-04, D-05, D-06 and D-10 become `fixed` here and `verified` by QA.
- Decisions: no new ADR. ADR-16's Consequences are amended at archive: the fitness test
  checks the raised strings, not `COMMAND_NAME` imports (trial audit H-02). Its rules 1 and
  2 are then applied.
- Code: `cli` (dispatch, parsers, capture, changes, a new time-zone check), `render`
  (hint texts), `domain/errors.py`, `domain/task.py`, `domain/task_ids.py`,
  `domain/due/` (normalize, resolve, the package), `service/due_text.py`,
  `service/tasks.py`.
- Tests: features and steps for six capabilities and one new one; unit tests; the
  architecture rule test; end-to-end tests for the closed pipe, the TZ warning and
  `--version`.
- Records rule (the user, during BUILD, L-30): a closed backlog item, defect or register
  entry names the commits that closed it; the lifecycle's CLOSE fills it in, and the three
  format tests require and check the field.
- Docs: README (usage, `--version`, the spaced am/pm, the TZ warning, the dash rule),
  `.claude/rules/dates.md` (ADR-16's hint rule), `qa/DEFECTS.md`, `qa/areas.json` if a
  module is added.
