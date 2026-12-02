# Spec review: close-spec-review-findings, 2026-12-02

- run: `[close-spec-review-findings] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/close-spec-review-findings/specs/due-expressions/spec.md`, `openspec/changes/close-spec-review-findings/specs/due-preview/spec.md`, `openspec/changes/close-spec-review-findings/specs/failure-reporting/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-capture/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-completion/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-list/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-purge/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-reminders/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-removal/spec.md`, `openspec/changes/close-spec-review-findings/specs/task-storage/spec.md`
- candidates: negative-only-outcome 4, implementation-term 1, terminology 1, sizes 10, archives-since-last-review 1

## Report

Scope: the delta specs of `close-spec-review-findings`, all 10 of them (due-expressions, due-preview, failure-reporting, task-capture, task-completion, task-list, task-purge, task-reminders, task-removal, task-storage). I read them against the Purpose, the requirement headings and the requirements that overlap in the matching main specs, the proposal, `.claude/rules/openspec.md` and the candidate output.

Verdict: the deltas do what the proposal says for F-01, F-03, F-04, F-05, F-06 and F-07. The weak spot is the new task-storage requirement (F-02). It does not say that a mistake typed to `add` creates nothing, and no scenario tests that. Its list of exceptions also reads as complete, which clashes with failure-reporting. The rest are minor precedence and coverage points.

The candidate script flagged 4 `negative-only-outcome` scenarios: "Unknown ID refused", "Unknown ID refused by undo", "Unknown ID refused by rm" and "Unknown ID refused by restore". I dismissed all 4: each THEN prints a specific error and exits with status 1, which is a positive outcome.

### F-01 coverage-gap | major | confidence high
- where: openspec/changes/close-spec-review-findings/specs/task-storage/spec.md:23
- evidence: "a mistake typed to `add` is reported before the data location is used (failure-reporting); and `when` and `--help`, which do not use the tasks, SHALL create nothing."
- why: The proposal says "a mistake typed to `add`, `when` and `--help` create nothing". The requirement only says the mistake "is reported before the data location is used". It does not say the data location stays uncreated, and no scenario checks it. The one scenario, "Due preview and help create no data location", covers only `when` and `--help`. failure-reporting's matching requirement ("Mistakes in an add command are reported before the database is used") only tests a database that already exists. Example: a user's first command is `tq add "   "` or `tq add report --pri high` with no data location yet. No test decides whether `~/.local/share/tq/` gets created. "A mistake typed to `add`" also leaves open whether usage errors are included. failure-reporting lists only title, priority and due value, while `--pri` is a usage error with status 2. Two smaller points: the requirement says "data location" where failure-reporting says "database", and it is unclear whether a refused command such as `tq done milk` (status 2) counts as "a command that reads or changes the tasks".
- proposal: Reword the clause to "a mistake typed to `add`, a usage error included, is reported and SHALL create nothing (failure-reporting)". Add a scenario "A mistake typed to add on the first run creates no data location": GIVEN the data location does not exist yet, WHEN the user runs each of `tq add "   "` and `tq add report --pri high`, THEN each prints its error and exits with status 1 and 2 respectively, AND the data location still does not exist.

### F-02 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/close-spec-review-findings/specs/task-storage/spec.md:23
- evidence: "A command that reads or changes the tasks SHALL create the data location and the task database when they do not exist yet, with these exceptions:"; and openspec/specs/failure-reporting/spec.md:148: "SHALL exit with status 1, SHALL print no program traceback, and SHALL create nothing at the data location."
- why: "with these exceptions" reads as a complete list, and it leaves out failure-reporting's refusals. Example: `tq list` with a missing configuration file and no data location. task-storage says the data location SHALL be created; failure-reporting says nothing is created. The same clash exists with the `/mnt` refusal ("nothing created there", failure-reporting:172).
- proposal: Start the exceptions with "unless failure-reporting refuses the command first", or say the list covers successful commands only.

### F-03 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/close-spec-review-findings/specs/task-completion/spec.md:47 and :186; openspec/changes/close-spec-review-findings/specs/task-purge/spec.md:4 and :122
- evidence: "The system SHALL refuse a `done` command for a task that is in the bin, with an error that says to restore it first" against "Unknown IDs SHALL be checked before tasks in the bin: a command that names both is refused for the unknown IDs alone." In purge, the same pair is "SHALL refuse a `purge` command that names a task that is not in the bin, with an error that says to remove it first" against "refused for the unknown IDs alone".
- why: Read literally, the bin requirement demands the "restore it first" error for `tq done 2 7` when task 2 is in the bin. The new requirement demands only `tq: There is no task #7.`. The precedence is stated in only one of the two blocks, so someone reading the bin requirement alone (or a test written from it) gets the wrong outcome.
- proposal: In "A task in the bin cannot be marked done", "A task in the bin cannot be undone" and "Purge erases only tasks in the bin", qualify the refusal with "when it names no unknown ID", or add "unknown IDs are refused first, as 'One error names every unknown ID…' says".

### F-04 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings/specs/task-removal/spec.md:146 (also task-completion/spec.md:186)
- evidence: "When an `rm` or `restore` command names tasks that do not exist, the system SHALL refuse it with an error that names each missing ID once"
- why: The change fixes the order of unknown IDs against bin refusals. It leaves open the case where an unknown ID comes with a task that the "harmless" rules answer with a success line. The main spec says "each of the others gets that line" ("#1 is already in the bin", "#1 is not in the bin", and done's own "harmless" line). Example: a user runs `tq rm 1 7` with task 1 already in the bin. No scenario says whether `#1 is already in the bin` is still printed on standard output next to the refusal. Every "One unknown ID changes nothing" scenario uses a task that could be changed.
- proposal: State "a command refused for unknown IDs prints nothing on standard output". Add one scenario, such as "Unknown ID refused by rm beside a task already in the bin": standard error is `tq: There is no task #7.`, standard output is empty, status 1.

### F-05 stale-purpose | minor | confidence medium
- where: openspec/specs/task-storage/spec.md:5
- evidence: "Says where `tq` keeps the tasks and that a stored task survives an interrupt or a crash."
- why: After this change, task-storage also has the requirement "Which commands create the data location", including the commands that create nothing. The Purpose does not mention it. The proposal plans a Purpose update at archive only for task-show.
- proposal: At archive, change the Purpose to "Says where `tq` keeps the tasks, which commands create the data location, and that a stored task survives an interrupt or a crash."

## Known and accepted
None (the list has no entries).

Widened to:
- openspec/specs/task-show/spec.md lines 1-45: to check whether the ID form's unknown-ID error matches the new "one error names every unknown ID" rule (it does not cover several IDs; outside this change).
- openspec/specs/task-{show,rescheduling,duplication}/spec.md, a search for "There is no task" and "unknown": to check for wording that overlaps the new unknown-ID requirements (rescheduling defers to `done`, which is consistent).
- openspec/specs/failure-reporting/spec.md lines 130-229: the configuration-file and `/mnt` requirements, for F-02.

## Work record
- backlog: B-119
- tasks: none
- findings: F-01 major, F-02 minor, F-03 minor, F-04 minor, F-05 minor

## Decisions

F-01: accepted, fixed in close-spec-review-findings
F-02: accepted, fixed in close-spec-review-findings
F-03: accepted, fixed in close-spec-review-findings
F-04: accepted, fixed in close-spec-review-findings
F-05: accepted, fixed in close-spec-review-findings (task-storage's Purpose at archive, tasks 4.2)
