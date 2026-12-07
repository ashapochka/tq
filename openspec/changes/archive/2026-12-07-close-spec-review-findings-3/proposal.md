# Proposal

## Why

The whole-spec review of 2026-12-07 (`docs/reviews/spec-review/2026-12-07-all.md`) found
ten minor gaps in the contract, and the user accepted all ten as proposed (B-154). F-01:
`tq add -- -h` is undecided, because program-help says every command accepts help
"whatever its own requirements say" and task-capture says a dash word after `--` is a
title word. F-02: failure-reporting promises "a non-zero" exit status for a storage
failure and a `/mnt` refusal, where task-reminders says status 1. F-03: nothing says how
the task ID form names several unknown IDs. F-04: `tq add call --due fri 5pm dentist` is
neither "swallows the title words" nor clearly another error. F-05: the repeated-ID limit
of the ID form has no scenario. F-06: a data location that cannot be entered before the
title prompt, and the order for other database failures, have no scenario. F-07: removing
a due time with `--due none` before a check has no scenario. F-08: plain `tq watch`
creating the task database has no scenario. F-09: `--due 09:00` at exactly 09:00 has no
scenario. F-10: due-preview's Purpose says "due-time expression" where every spec says
"due expression". The Lead's probes of 2026-12-07 on a throwaway data directory found
that the code already behaves as each fix states (design, D1), and answer the three
wording choices B-154 names (F-01, F-02, F-08). This change only states the behavior and
adds the tests.

## What Changes

Specs, Gherkin and tests only. The behavior already holds and no product code changes:

- **program-help (F-01):** "Help is printed on standard output" says help words after
  `add`'s `--` separator are title words, with the scenario "Help words after the
  separator of add are a title".
- **failure-reporting (F-02):** "Storage failures are reported in one line" and "A data
  location under /mnt is refused" say exit status 1, and every scenario of the two that
  says "a non-zero status" says "status 1". Its Purpose is reworded at archive.
- **task-show (F-03, F-05):** "An unknown ID in the task ID form is named without leading
  zeros" says several unknown IDs are named in one line, each once, with the scenario
  "Several unknown IDs refused by the ID form" and its twin "with --due". "At most 1000 task IDs per task ID form"
  gains "Repeated IDs count towards the limit for the ID form".
- **task-capture (F-04, F-06):** "Due expression spanning several words" says an
  unrecognized due expression whose first words read as a due time is refused with those
  words named, with or without title words before `--due`, with the scenario "Title words
  on both sides of the due expression". "Mistakes are reported before the title prompt"
  gains "Data location that cannot be entered refused before the title prompt" and
  "Database that is not a task database reported after the title prompt".
- **task-reminders (F-07):** "A rescheduled task is reminded at its new due time" gains
  "A task whose due time was removed is not reminded".
- **task-storage (F-08):** "Which commands create the data location" gains "Plain watch
  creates the task database".
- **due-expressions (F-09):** "A time of day alone" gains "Time of day equal to now".
- **due-preview (F-10):** its Purpose says "a due expression"; a delta cannot change a
  Purpose, so the Lead edits it at archive (design, D2).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `program-help`, `failure-reporting`, `task-show`, `task-capture`, `task-reminders`,
  `task-storage`, `due-expressions`: the spec fixes above. `due-preview`: its Purpose,
  at archive.

## Impact

- Code: none expected.
- Tests: the Gherkin of every new and changed scenario, in the behavior layer; no
  end-to-end test (design, D3).
- Docs: none.
- Decisions: no ADR. The change contradicts no accepted ADR.
- Backlog: `Backlog: B-154`.
- Risks: see the design ("Risks").

## Assumptions

The three wording choices follow the current behavior (design, D1); the G1 brief asks the
user to confirm each:

- F-01: help words after `add`'s `--` are a title (`tq add -- -h` stores the title `-h`).
- F-02: storage failures exit with status 1 (not only "non-zero").
- F-08: plain `tq watch` creates the data location and the task database, as every
  command that uses the tasks does; only `watch --once` creates nothing.
