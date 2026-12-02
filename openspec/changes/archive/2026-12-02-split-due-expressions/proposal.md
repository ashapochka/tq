# Proposal

## Why

task-capture (596 lines, 31 requirements) does three jobs: the `add` command line, the
grammar of due expressions that `add --due` and `tq when` share, and where the data lives
and how it survives. A change to date parsing has to edit the add capability, and `when`
can only point at "the `--due` value". Three whole-spec reviews found it (2026-11-24,
2026-11-28 F-01, 2026-11-30 F-04), with smaller gaps merged into B-01: the due-time format
stated three times (F-07), the zero offset's message (F-09), scenarios that turn false
after 5 March 2027 (F-12, F-02), two terms each said two ways (F-13, B-02), the time-zone
scenario owned by task-list (B-55), and the autumn daylight-saving overlap undecided
(B-58).

## What Changes

- A new capability `due-expressions` holds the 17 grammar requirements, unchanged in
  behavior, plus "How a due time is written" (the one statement of the format) and "A time
  repeated by a daylight-saving change means its first instant" (the user's choice,
  2026-12-01).
- A new capability `task-storage` holds "Tasks are kept in the data location" and "Stored
  tasks survive interrupts and crashes".
- task-capture keeps the `add` command line and its confirmation; its `--due` value is a
  due expression.
- task-list's "Show due times in local time" and due-preview's "Preview a due expression"
  point at "How a due time is written"; the time-zone-change scenario moves to task-list.
- Every refusal of a due time that is not in the future says `tq: The due time <time> is
  in the past or now. It must be in the future.` (it already does; the specs now agree).
- Undated scenarios get a local date; "accepted forms" and "the task database" are the
  one terms.
- No code change is expected: the overlap already resolves to its first instant (checked
  on 2026-12-02: 2027-10-31 02:30 Europe/Berlin is stored as 00:30 UTC).

## Capabilities

### New Capabilities

- `due-expressions`: how a due expression is read, refused and written.
- `task-storage`: where tasks are kept and how they survive interrupts and crashes.

### Modified Capabilities

- `task-capture`: the moved requirements removed; terms settled.
- `task-list`: the format by reference; the time-zone-change scenario.
- `due-preview`: the grammar and format by reference; terms settled.

## Impact

- Code: none expected.
- Tests: the Gherkin moves with its requirements (`task_capture_flexible_due.feature`
  becomes `due_expressions.feature`; a new `task_storage.feature`), and one new scenario.
- Docs: `README.md` and `STRUCTURE.md` where they name the feature files; the specs'
  Purposes at archive.
- Decisions: no ADR; the overlap rule is a spec decision the user made.
- Backlog: completes B-01.
- Risks: a moved scenario lost or duplicated (the traceability check catches a missing
  name; the design's checklist catches placement).
