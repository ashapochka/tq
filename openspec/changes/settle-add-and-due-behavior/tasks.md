# Tasks

Backlog items for every task group: B-21, B-19, B-31, B-03. The test engineer writes the
tests, the software engineer the source; the Lead writes the docs and records and runs
the mutations in design.md section 5. One test-engineer run serves groups 1 and 2, and
another serves groups 3 and 4; green, guarding and the loop count go per group.

## 1. Command-line hints move to `cli` (ADR-16 rules 1 and 2)

- [x] 1.1 Tests (test engineer):
  - `due_preview.feature`: "Preview of a due time followed by other words" and "Preview
    of today after the default time";
  - unit tests for `TaskInBinError`, `DefaultTimePassedError`, `PartlyRecognizedDueError`
    and the `render` hint functions, as in design.md section 1;
  - the fitness checker, with its three samples, and the real-code test, in
    `tests/unit/test_architecture_rules.py`.

  Red: the two `when` scenarios print `add`'s hints, the new names do not exist, and the
  real-code fitness test lists the `restore` and `--due today 17:00` strings. Run:
  `uv run pytest tests/features/test_task_capture_flexible_due.py tests/unit/test_architecture_rules.py tests/unit/domain tests/unit/test_render.py`.
- [x] 1.2 Code (software engineer): design.md section 1. The text `add` and `done` print
  stays the same: the existing scenarios "Due words before the title without a
  separator", "Today with the default time already passed" and the `done` bin scenarios
  pass unedited. Makes 1.1 pass. Run the gate command.

## 2. Due values (D-04, D-05, spaced am/pm, F-01, B-03, F-07)

- [x] 2.1 Tests (test engineer):
  - task-capture scenarios: "Hour and pm as separate words", "Weekday with minutes and pm
    as separate words", "Due value starting with a dash", "Last day of year 9999 refused",
    "First minute of 31 December 9999 refused", "Huge offset refused", "Day before the limit
    accepted", "Due time in the daylight-saving gap", "Second due option wins", "Unreadable
    first due option is not checked", "Today with a time already passed", the three "Today's
    … after the default time" scenarios, and the changed "Dotted date with unknown order"
    and "Month-first dashed date";
  - due-preview: "Preview of a due value starting with a dash";
  - unit tests for `normalize` and `parse_due` (design.md section 2), and one that pins the
    D-05 mechanism.

  Red for the new forms and messages. The scenarios of today's behavior get the Lead's
  mutations (design.md section 5). Run: `uv run pytest tests/features/test_task_capture.py tests/features/test_task_capture_flexible_due.py tests/unit/domain`.
- [x] 2.2 Code (software engineer): design.md section 2 (`normalize`, `DueTooFarError` in
  `parse_due`, dash-digit words in `cli/parsers.py`). Makes 2.1 pass. Run the gate
  command.

## 3. Titles and the command line (D-06, D-10, F-02, F-03, F-04, F-09, F-10, F-14)

- [x] 3.1 Tests (test engineer):
  - task-capture: the changed "Title given as separate words", "Task without a due time",
    "Only options given" and "Confirmation uses local time", plus "Confirmation with a
    priority and a due time", "Whitespace-only title argument", "Title starting with a
    negative number", "Title starting with a dash after the separator", "Title starting
    with a dash without the separator", "Tab in a title", "Line break inside a quoted
    title", "Control character typed at the prompt", "Abbreviated option refused by add"
    and "Unknown long option refused by add";
  - task-priority: "Second priority option wins", "Invalid first priority option is not
    checked";
  - task-completion: "An ID of thousands of digits is an unknown ID for done", "An ID with
    leading zeros is named without them"; task-removal: "An ID of thousands of digits is an
    unknown ID for rm";
  - task-list: the changed "Soonest due time first within a priority", "Priority outranks
    due time" and "Listing twice", plus "Abbreviated view option rejected";
  - task-removal: the three changed restore scenarios;
  - new `program_help.feature` and `test_program_help.py`: "No command given", "Version
    shown", "Help names the version option";
  - unit tests for `validate_title`, `format_dash_title_hint`, `installed_version` and
    D-10 with a 4400-digit ID;
  - end-to-end: `tq --version`, `tq` alone, D-10.

  Run: `uv run pytest tests/features tests/unit/domain tests/unit/test_cli.py tests/e2e -k "title or abbreviat or version or command or priority or list or restore or long"`.
- [x] 3.2 Code (software engineer): design.md section 3. Makes 3.1 pass. Run the gate
  command.

## 4. Failures (B-31, input before the database, unknown TZ)

- [x] 4.1 Tests (test engineer):
  - failure-reporting: "Reader of add output goes away", "Reader goes away before the title
    is asked for", "Empty title reported although the database is unusable", "Bad due value
    reported although the database is unusable", "Bad priority reported although the
    database is unusable", "Unknown time zone warned about"
    and "Time zone written as an offset rule is not warned about";
  - unit tests for `unknown_time_zone` (every case in design.md, Test strategy),
    `format_unknown_time_zone`, `check_new_task` and `TaskService.store_new_task`;
  - end-to-end: `TZ=Nowhere/Land`, and `add` with a closed pipe (both cases).

  Run: `uv run pytest tests/features/test_failure_reporting.py tests/unit tests/e2e/test_failures_e2e.py`.
- [x] 4.2 Code (software engineer): design.md section 4. Makes 4.1 pass. Run the gate
  command.
- [x] 4.3 Docs and records (Lead):
  - README: usage of `tq` alone and `--version`, `5 pm`, the dash rule and `--`, control
    characters, the TZ warning, abbreviations refused;
  - `.claude/rules/dates.md`: ADR-16's hint rule, now applied;
  - `qa/DEFECTS.md`: D-04, D-05, D-06 and D-10 become `fixed`;
  - `BACKLOG.md`: narrow B-01's trigger to the next due-form change after this one.

## 5. A closed item names its commits (L-30, the user's rule during BUILD)

- [x] 5.1 Records and lifecycle (Lead): the `commits` rule in `BACKLOG.md`'s rules,
  `qa/README.md`'s defect format, `docs/architecture/risks.md`'s entry format, the
  lifecycle's CLOSE step 2, and lessons-record L-30.
- [x] 5.2 Format tests (test engineer; the checks live in the tests, so no software
  engineer run): design.md section 6. Each checker gets a sample that it must reject (a
  bad hash, a hash that names no commit, `commits` on an open item) and one it must
  accept, and the real files pass. The Lead makes each check red by mutation. Run:
  `uv run pytest tests/unit/test_backlog.py tests/unit/test_qa_files.py tests/unit/test_arch_docs.py`.

## 6. Verify

- [x] 6.1 Code review on the diff (`code-reviewer`), triage, and the proposed mutations.
- [x] 6.2 `/architect review settle-add-and-due-behavior`, which stops by itself when
  nothing structural changed, and its report if it ran.
- [x] 6.3 UX review (`ux-reviewer`): the diff touches `src/tq/cli/`, `render.py`,
  `domain/errors.py`, `domain/due/` and `README.md`.
- [x] 6.4 Prompt audit (the lifecycle skill, the lessons record and the record formats
  changed in group 5).
- [x] 6.5 `/qa settle-add-and-due-behavior`: scripted pass and an exact report; QA
  verifies D-04, D-05, D-06 and D-10.
- [ ] 6.6 Move B-21, B-19, B-31 and B-03 to Done after the archive, with `commits` naming
  the change's commit, and the same on D-04, D-05, D-06 and D-10. Write `acceptance.md`.
- [ ] 6.7 At archive (Lead): amend ADR-16's Consequences (design.md, ADR candidates); give
  `program-help` its Purpose. Edit failure-reporting's main Purpose so that it covers the
  time-zone warning, input mistakes reported ahead of storage failures, and an `add` cut
  off at the prompt storing nothing (change spec review F-05). Append the estimates row.
