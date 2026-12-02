# Spec review: close-spec-gaps, 2026-12-02

- run: `[close-spec-gaps] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/close-spec-gaps/specs/task-list/spec.md`, `openspec/changes/close-spec-gaps/specs/task-capture/spec.md`, `openspec/changes/close-spec-gaps/specs/task-priority/spec.md`, `openspec/changes/close-spec-gaps/specs/task-completion/spec.md`, `openspec/changes/close-spec-gaps/specs/task-removal/spec.md`, `openspec/changes/close-spec-gaps/specs/task-purge/spec.md`, `openspec/changes/close-spec-gaps/specs/task-reminders/spec.md`, `openspec/changes/close-spec-gaps/specs/program-help/spec.md`, `openspec/changes/close-spec-gaps/specs/failure-reporting/spec.md`, with the main spec of each
- candidates: negative-only-outcome (3), implementation-term (none), terminology (none), sizes (9), archives-since-last-review (1)

## Report

Verdict: the delta is mostly sound and closes what B-69 and B-102 set out to close. Five
findings: one major (the new "highest ID first" tie-order scenarios rest on a rule no spec
states), four minor (wording and placement).

The candidate script's three negative-only scenarios ("Unknown ID refused", "Unknown ID
refused by rm", "Unknown ID refused by restore") are dismissed: each prints an error naming
#7, a positive outcome. The stale task-removal Purpose is real but already planned in
tasks.md 3.1.

### F-01 ambiguous-wording | major | confidence medium
- where: `openspec/changes/close-spec-gaps/specs/task-list/spec.md:33` and `:98`; the rule they rely on is in `openspec/specs/task-completion/spec.md:10` and `openspec/specs/task-removal/spec.md:10`
- evidence: "Done view lists the highest ID first among tasks done at once" / "the user has run `tq done 1 3 2`" / "listed in the order "third", "second", "first""; the only rule on when a task is done: "marks each of those tasks as done at the current time".
- why: both new scenarios assume every task of one `done` (or `rm`) gets the same time, so the ID tie-break decides; no requirement says so, and a frozen test clock cannot tell the readings apart.
- proposal: add to "Mark tasks done" and "Remove tasks to the bin" that all tasks of one command get the same completion (removal) time.

### F-02 overlap-or-contradiction | minor | confidence high
- where: `openspec/changes/close-spec-gaps/specs/task-capture/spec.md:55-59`, against `openspec/specs/task-capture/spec.md:584` and `:592-596`
- evidence: "Impossible calendar value" now pins `tq: '2026-13-45 25:99' is not a real date and time.`, which "A date or time outside the calendar or the clock lists the accepted forms" already states and checks.
- why: the message would be stated under two requirements, the kind of duplicate the change removes.
- proposal: move the scenario under that requirement, or keep it where it is with only "lists the accepted due formats" and status 1.

### F-03 ambiguous-wording | minor | confidence medium
- where: `openspec/changes/close-spec-gaps/specs/task-priority/spec.md:4`
- evidence: "A word after `-p` or `--priority` starting with a dash but not a dash and a digit is not its value."
- why: dropping "right" makes it read as any later word.
- proposal: restore "right".

### F-04 ambiguous-wording | minor | confidence medium
- where: `openspec/changes/close-spec-gaps/specs/failure-reporting/spec.md:4`
- evidence: "starts with the name it was run as and `: `"
- why: "it" can be read as the configuration file or the line.
- proposal: "the name the program was run as".

### F-05 ambiguous-wording | minor | confidence low
- where: `openspec/specs/task-completion/spec.md:243` (undo's refusal requirement, not in the delta)
- evidence: "Text that is not a task ID, and no ID at all, are usage errors."
- why: done, rm, restore and purge now say status 2; undo alone does not, though its scenarios pin 2.
- proposal: add undo's requirement to the delta with "with exit status 2".

Widened to: the change's proposal and tasks (intent, task 3.1); task-completion 9-35 and
task-removal 9-41 (F-01); task-completion 242-294 (F-05).

## Work record
- backlog: B-69, B-102
- tasks: none
- findings: F-01 major, F-02 minor, F-03 minor, F-04 minor, F-05 minor

## Decisions

- F-01: accepted, fixed in close-spec-gaps (MODIFIED "Mark tasks done" and "Remove tasks to the bin": one time for every task of one command; the behavior already holds)
- F-02: accepted, fixed in close-spec-gaps (the scenario keeps "lists the accepted due formats" with status 1)
- F-03: accepted, fixed in close-spec-gaps
- F-04: accepted, fixed in close-spec-gaps
- F-05: accepted, fixed in close-spec-gaps
