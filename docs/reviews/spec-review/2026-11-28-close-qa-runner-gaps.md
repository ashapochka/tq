# Spec review: close-qa-runner-gaps, 2026-11-28

- run: `[close-qa-runner-gaps] spec review`, spec-reviewer, opus / high
- specs: `openspec/changes/close-qa-runner-gaps/specs/failure-reporting/spec.md`, `openspec/changes/close-qa-runner-gaps/specs/task-capture/spec.md`, `openspec/specs/failure-reporting/spec.md`, `openspec/specs/task-capture/spec.md`
- candidates: negative-only-outcome 1, implementation-term 3, terminology 1, sizes 2, archives-since-last-review 1

## Report

I reviewed the delta specs of `close-qa-runner-gaps`: the ADDED requirement "A data location under /mnt is refused" in failure-reporting, and in task-capture the REMOVED "Durable and atomic storage" with the ADDED "Stored tasks survive interrupts and crashes". I read both main specs in full to check overlaps and Purposes. The split is clean. The three moved scenarios are word-for-word the same as before, and the new /mnt scenarios each have a positive outcome (the error line). Overall verdict: usable, with one major problem. The new refusal "for every command" does not say how it ranks against the existing rule that a mistake in an `add` command is reported before the database is used. A test cannot decide which error wins. There are three minor wording problems.

### F-01 overlap-or-contradiction | major | confidence medium
- where: openspec/changes/close-qa-runner-gaps/specs/failure-reporting/spec.md:4
- evidence: "The system SHALL refuse, for every command, a data location under `/mnt`" against openspec/specs/failure-reporting/spec.md:68 "The system SHALL check the title, priority and due value given to `add` before it opens the task database, so that a mistake in them is reported, and nothing changes, even when the database cannot be used."
- why: Take `tq add "   "` (or `tq add call --due blah`) with the data location under `/mnt/c`. One requirement says every command is refused because of the location. The other says the input mistake is reported even when the database cannot be used. The two give different stderr lines and exit statuses: the input mistake gives exit status 1, while the refusal only promises "a non-zero status". A behavior test written from either requirement could fail against code that follows the other, and neither scenario set covers this case.
- proposal: State the order in one of the two requirements, for example add to the new one: "A mistake in the title, priority or due value given to `add` is reported first, as 'Mistakes in an add command are reported before the database is used' says". Or state the opposite if that is the intent. Then add a scenario such as "Empty title reported although the data location is on a Windows mount" with GIVEN data location under `/mnt/c`, WHEN `tq add "   "`, THEN the expected line and status.

### F-02 ambiguous-wording | minor | confidence high
- where: openspec/changes/close-qa-runner-gaps/specs/task-capture/spec.md:9-10
- evidence: "### Requirement: Stored tasks survive interrupts and crashes" / "The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record."
- why: The new name and SHALL cover only interrupts and crashes. Two of the three scenarios check behavior the SHALL never states. "Two terminals add at the same time" requires "both tasks are stored with different IDs" and "neither command fails because of the other", which is about concurrent adds, not interrupts. "First run" requires "the data location is created and the task is stored". The old name "Durable and atomic storage" at least suggested the concurrency part. After the rename, someone looking for the concurrent-add or first-run contract will not find it under this heading, and the SHALL does not back what those tests assert.
- proposal: Extend the SHALL text to state the behavior the scenarios already check: "...never a partial record; two `add` commands run at the same time both store their task, each with its own ID; and on the first run the data location is created". Alternatively choose a name that covers all three, such as "Stored tasks are durable and safe under concurrent adds". This changes no behavior.

### F-03 ambiguous-wording | minor | confidence medium
- where: openspec/changes/close-qa-runner-gaps/specs/failure-reporting/spec.md:4
- evidence: "The system SHALL refuse, for every command, a data location under `/mnt`"
- why: The same spec has commands that do not use the data location: `tq when 2026-11-25 09:00` and `tq when +1h` (lines 94, 101), and `tq --version` (line 124). A test cannot tell whether "every command" means these also fail with the /mnt line when the data location is under `/mnt/c`, or only the commands that open the task database. "Under `/mnt`" is also unclear in one way a user can easily hit: is the path judged as written, or after links are resolved? An example is `XDG_DATA_HOME=~/data`, where `~/data` is a symlink into `/mnt/c`.
- proposal: Name the scope, for example "for every command that uses the data location (all but `when`, `--version` and `--help`)", or say explicitly that it covers them all. Also say whether "under `/mnt`" applies to the path as given or as resolved. Add one scenario for whichever side is not obvious.

### F-04 overlap-or-contradiction | minor | confidence low
- where: openspec/changes/close-qa-runner-gaps/specs/task-capture/spec.md:5
- evidence: "**Migration**: None for users: `tq` behaves as before." against failure-reporting delta line 9 "the command prints one line starting `tq: ` that names the data location"
- why: The old scenario (openspec/specs/task-capture/spec.md:167) required only "an error telling the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem". The moved scenario now also requires the message to be one line, to start with `tq: ` and to name the data location. This is a hypothesis, because I did not read the source: if the current message is missing any of these, the claim "behaves as before" is wrong, and the change adds a visible behavior that the Reason does not mention.
- proposal: If the message really changes, say so in the Reason, for example "the refusal now names the data location in one `tq: ` line". Otherwise none.

Dismissed candidate: the `implementation-term` hits on `XDG_DATA_HOME` (failure-reporting delta lines 4, 9, 17). The user sets this environment variable, so it is visible to the user, and the main spec already uses it the same way (line 21). It is not an implementation leak.

Known and accepted
- none (the list has no entries)

Widened to: nothing

## Work record
- backlog: B-20
- tasks: none
- findings: F-01 major, F-02 minor, F-03 minor, F-04 minor

## Decisions

- F-01: accepted, fixed in close-qa-runner-gaps (the new requirement says a mistake in what the user typed to `add` is reported first, which is what `tq` does today; scenario "Empty title reported although the data location is on a Windows mount")
- F-02: accepted, fixed in close-qa-runner-gaps (the SHALL states the concurrent-add and first-run behavior its scenarios check)
- F-03: accepted, fixed in close-qa-runner-gaps (scope: every command that reads or changes the tasks; the location is judged as written and once symbolic links are followed; scenario "Data location linked to a Windows mount refused"). Checked on the current code: `when` and `--version` ignore the data location; `done`, `rm` and a link into `/mnt` are refused
- F-04: dismissed: the current message is already one `tq: ` line that names the data location (checked with `XDG_DATA_HOME=/mnt/<nonexistent> tq list`), so `tq` does behave as before
