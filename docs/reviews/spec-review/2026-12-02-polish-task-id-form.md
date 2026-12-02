# Spec review: polish-task-id-form, 2026-12-02

- run: `[polish-task-id-form] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/polish-task-id-form/specs/task-show/spec.md`, `openspec/changes/polish-task-id-form/specs/task-purge/spec.md`, `openspec/changes/polish-task-id-form/specs/program-help/spec.md`, with the main spec of each
- candidates: negative-only-outcome (1), implementation-term (2), terminology (1), sizes (3), archives-since-last-review (1)

## Report

The delta is well written: every scenario has a positive, observable outcome, and the
MODIFIED program-help requirement keeps its four scenarios. The two implementation-term
candidates ("write lock") are dismissed: they reuse task-list's wording and name something
the user observes. Five findings.

### F-01 overlap-or-contradiction | major | confidence medium
- where: `openspec/changes/polish-task-id-form/specs/task-show/spec.md:4`
- evidence: "the other words in their order and quoted for the shell where needed", against program-help's "between single quotes and as typed, whatever quotes it holds"
- why: the hint repeats typed words, so both requirements claim it and disagree for `don't` or a control character; "where needed" is not testable.
- proposal: say the hint's words are quoted for a POSIX shell with control characters still escaped, name the hint as an exception in program-help, and add a scenario with an apostrophe.

### F-02 coverage-gap | major | confidence medium
- where: `openspec/changes/polish-task-id-form/specs/task-show/spec.md:33-35`
- evidence: the unsaved change is a new task #2 while `tq 1` is shown
- why: only "does not wait" is checked; showing unsaved changes would pass.
- proposal: make the unsaved change touch task 1 (marked done, not saved) and expect no `(done)`.

### F-03 overlap-or-contradiction | minor | confidence medium
- where: `openspec/changes/polish-task-id-form/specs/task-show/spec.md:29`
- evidence: "and exit with status 0", against "Unknown ID refused by the ID form" (status 1)
- why: `tq 2` for an unsaved task #2 would be status 0 and 1 at once.
- proposal: answer from the snapshot with the output and status "Show tasks by ID" gives.

### F-04 coverage-gap | minor | confidence medium
- where: `openspec/changes/polish-task-id-form/specs/task-purge/spec.md:4`
- evidence: only an `n` answer; refusals and the empty bin not named
- why: a `y` under the lock, and the refusals before the list, are unspecified.
- proposal: a scenario answering `y` under the lock (the busy error), and name the refusals and `Nothing in the bin.` in the SHALL.

### F-05 stale-purpose | minor | confidence medium
- where: `openspec/specs/program-help/spec.md:5`
- evidence: the Purpose does not mention the quoting requirement
- proposal: add "and a value the user typed is quoted the same way in every message".

## Work record
- backlog: B-105, B-104, B-108
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor, F-05 minor

## Decisions

- F-01: accepted, fixed in polish-task-id-form (a requirement "A hint's words are written for the shell", the exception in program-help, the apostrophe scenario)
- F-02: accepted, fixed in polish-task-id-form
- F-03: accepted, fixed in polish-task-id-form
- F-04: accepted, fixed in polish-task-id-form
- F-05: accepted, fixed in polish-task-id-form at archive (Purposes are not in deltas; task 4.5)
