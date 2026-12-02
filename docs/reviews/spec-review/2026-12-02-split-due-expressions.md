# Spec review: split-due-expressions, 2026-12-02

- run: `[split-due-expressions] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/split-due-expressions/specs/due-expressions/spec.md`, `openspec/changes/split-due-expressions/specs/task-storage/spec.md`, `openspec/changes/split-due-expressions/specs/task-capture/spec.md`, `openspec/changes/split-due-expressions/specs/task-list/spec.md`, `openspec/changes/split-due-expressions/specs/due-preview/spec.md`, with the main spec of each modified capability
- candidates: negative-only-outcome (1), implementation-term (10, all `XDG_DATA_HOME`, dismissed: a user-facing variable), terminology (1), sizes (5), archives-since-last-review (1)

## Report

The split is complete: all 35 task-capture requirements are placed (18 to due-expressions,
2 to task-storage, 5 MODIFIED, 10 unchanged), every MODIFIED block keeps its scenarios,
the moved scenarios read word for word apart from the fixes D1 names, and the new overlap
scenario tells the two readings apart (00:30 against 01:30). Eight findings.

- F-01 overlap-or-contradiction | major: the widened past-time rule also claimed `--due today` after 09:00, which "Default time for date-only input" answers with another message. Proposal: name that exception.
- F-02 terminology-drift | major: "the accepted due formats" remained in failure-reporting, task-duplication and task-rescheduling. Proposal: MODIFIED blocks there.
- F-03 overlap-or-contradiction | major: "Confirmation names the interpreted due time" still stated the format. Proposal: point it at due-expressions.
- F-04 overlap-or-contradiction | minor: the format rule said "wherever it shows one" though the past-time error writes `2020-01-01 09:00`; the placeholder's form was unstated.
- F-05 ambiguous-wording | minor: "Future absolute due time" did not pin its confirmation line.
- F-06 ambiguous-wording | minor: the cited "The example of a time is a whole add command" did not name task-capture.
- F-07 terminology-drift | minor: "storage" remained in task-capture's "Options of add are written in full" and task-priority's rejection.
- F-08 terminology-drift | minor: "due value", "`--due` value" and "due expression" mixed in due-expressions.

## Work record
- backlog: B-01
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor

## Decisions

- F-01: accepted, fixed in split-due-expressions (the date-only exception named; the placeholder written `YYYY-MM-DD HH:MM` in local time)
- F-02: accepted, fixed in split-due-expressions (MODIFIED blocks in failure-reporting, task-duplication, task-rescheduling)
- F-03: accepted, fixed in split-due-expressions
- F-04: accepted, fixed in split-due-expressions (the format rule leaves out error messages that name a due time)
- F-05: accepted, fixed in split-due-expressions
- F-06: accepted, fixed in split-due-expressions
- F-07: accepted, fixed in split-due-expressions (also task-priority)
- F-08: accepted, fixed in split-due-expressions (requirement texts say "due expression")
