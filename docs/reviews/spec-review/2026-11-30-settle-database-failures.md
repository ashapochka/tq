# Spec review: settle-database-failures, 2026-11-30

- run: `[settle-database-failures] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/settle-database-failures/specs/failure-reporting/spec.md`, `openspec/changes/settle-database-failures/specs/task-capture/spec.md`, `openspec/specs/failure-reporting/spec.md`, `openspec/specs/task-capture/spec.md`
- candidates: negative-only-outcome (1 line: none), implementation-term (15 lines), terminology (1 line: none), sizes (2 lines), archives-since-last-review (1 line)

## Report

I reviewed the delta specs of `settle-database-failures`: `openspec/changes/settle-database-failures/specs/failure-reporting/spec.md` (5 ADDED requirements, 1 MODIFIED) and `openspec/changes/settle-database-failures/specs/task-capture/spec.md` (1 ADDED). I read both in full. I also read the Purpose and requirement headings of the two main specs, plus the main requirements that use the same terms in full: "Storage failures are reported in one line", the `/mnt` requirement and "Stored tasks survive interrupts and crashes".

The delta is mostly sound. Every scenario has a positive outcome. The MODIFIED `/mnt` requirement keeps all four existing scenarios under their names. The implementation-term candidates (`XDG_DATA_HOME`, SQLite's `.recover`, "schema", "write lock") are all words the user sees in the output or sets, so they are legitimate.

There is one real contradiction: two scenarios predict different messages for a data folder the user may neither open nor write. Two scenarios have a GIVEN that does not pin down which failure message applies. The main case of the data-location definition, `XDG_DATA_HOME` unset, has no scenario.

### F-01 overlap-or-contradiction | major | confidence medium
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:40 and openspec/specs/failure-reporting/spec.md:13
- evidence: new: "When the data location exists but the user may not open it, every command that uses the task database, `watch` included, SHALL print on standard error the line `tq: Cannot open the data folder <folder>: permission denied.`". Existing: "**GIVEN** the data location exists and holds a task database, but the user may not write to it" … "**THEN** the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written".
- why: "may not open" is not a permission a test can set; it could mean no read or no search permission. A data location with no permissions at all (mode 000) fits both GIVENs. One scenario then expects "cannot be written" and the other "Cannot open the data folder", both for `tq list`. The test author has to guess which one wins, and the two tests can disagree on the same state.
- proposal: Say in observable terms which state each requirement covers, and which message wins when both hold. For example: "When the user may not enter or list the data location (whatever its write permission), … Cannot open …". In the existing scenario's GIVEN, add "the user may still open it", so the two scenarios set different states.

### F-02 coverage-gap | major | confidence medium
- where: openspec/changes/settle-database-failures/specs/task-capture/spec.md:4
- evidence: "and otherwise the folder `.local/share/tq` in the user's home folder (when `XDG_DATA_HOME` is not set, empty or a relative path)"
- why: The requirement names three fallback cases, but only the relative case ("Relative XDG_DATA_HOME ignored") has a scenario. The unset case is what most users hit. The empty value is the case CLAUDE.md warns falls back to the real data. A bug that handles `""` or a missing variable differently from a relative path passes every scenario. The proposal says "There is a scenario for each case", which the delta does not deliver.
- proposal: Add "Unset XDG_DATA_HOME uses the home folder" and "Empty XDG_DATA_HOME ignored". Both should have a GIVEN that pins the home folder and an empty `.local`, and THEN "the file `.local/share/tq/tq.db` exists in the home folder" plus the `tq list` line.

### F-03 ambiguous-wording | major | confidence medium
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:4 and :7
- evidence: "When the task database file is a database whose content is damaged" and "**GIVEN** the task database holds tasks, but some of its content is overwritten with bytes that make it damaged"
- why: The main spec gives a different message for a file that is not a database ("File is not a task database": "says it is not a tq task database, and suggests moving it aside"). The delta does not say what puts a file on the "damaged" side of that line. If the overwritten bytes include the file's beginning, the observable result is the not-a-database message. If they are in a part `tq list` never reads, `tq list` succeeds. So "some of its content" does not fix a state in which the THEN is true, and a test can be red or green depending on which bytes the author picks.
- proposal: Make the GIVEN concrete in observable terms. For example: "the beginning of the file is intact, but the part holding its tasks is overwritten with zeros, so `tq list` must read it". In the requirement, say that a file whose beginning is not a task database is reported as "not a tq task database" instead.

### F-04 cohesion | minor | confidence medium
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:57
- evidence: "### Requirement: Reading the tasks does not wait for a writer" / "SHALL show the tasks as they were before that program's unfinished change, and SHALL exit with status 0"
- why: This requirement describes a successful `tq list`, not a failure. The failure-reporting Purpose is about how `tq` fails ("ends with one clear line on standard error and a non-zero exit status"), so someone looking for how listing behaves during a write will not find it there. task-list's Purpose ("read back their active tasks … without any risk of changing the data") is where it fits.
- proposal: Put the requirement in the `task-list` delta instead. Or, if it stays, have the CLOSE edit of the failure-reporting Purpose name it.

### F-05 ambiguous-wording | minor | confidence high
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:58
- evidence: "still wait for the lock as the busy requirement says"
- why: No requirement is called "the busy requirement". The busy behaviour is a scenario ("Database busy for too long") inside "Storage failures are reported in one line", so the reference cannot be followed by searching.
- proposal: "…still wait for the lock as the scenario "Database busy for too long" of "Storage failures are reported in one line" says".

### F-06 coverage-gap | minor | confidence medium
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:30
- evidence: "every command that uses the database, `watch` included, SHALL print on standard error the line `tq: <file> is a folder, not a tq task database.`"
- why: The requirement singles out `watch`, but its only scenario uses `tq add`. The newer-database and cannot-open requirements each have a `tq watch --once` scenario; this one does not. `watch --once` has its own path for a database that does not exist ("A quick check creates no database"), so a folder at the file's path is a likely place for it to differ. A user who puts `watch --once` in a prompt hook would hit it.
- proposal: Add "Quick check on a folder in place of the task database reported": GIVEN a folder stands where the task database file should be, WHEN `tq watch --once`, THEN the same line on standard error and exit status 1.

### F-07 coverage-gap | minor | confidence low
- where: openspec/changes/settle-database-failures/specs/failure-reporting/spec.md:78
- evidence: "For every command that reads or changes the tasks, the system SHALL refuse a data location under `/mnt`"
- why: `watch` reads the tasks and is run from a shell prompt hook, but none of the five scenarios uses `tq watch --once`. task-reminders says a quick check with no data location "exits with status 0" and prints nothing. So `watch --once` under `/mnt` could plausibly print nothing instead of refusing, and no scenario decides which.
- proposal: Add "Quick check on a Windows mount refused": GIVEN the data location is under `/mnt/c`, WHEN `tq watch --once`, THEN the refusal line on standard error, a non-zero exit status, and nothing created at that location.

Known and accepted
- none (the list has no entries)

Seen in passing
- Spec author (Lead): the newer-database scenarios hard-code "this version understands up to 3", so the next schema change must edit two scenarios. That is behaviour text, so it is not a finding here.

Widened to:
- openspec/specs/task-reminders/spec.md "One quick check for a shell prompt", "Watch skips a check while the database is busy" and "Watch's command line": to check the overlap with the delta's `watch --once` scenarios (named in the prompt).
- openspec/specs/task-list/spec.md Purpose: to see where the non-waiting read requirement belongs (F-04).
- openspec/specs (search for "newer version", "damaged", "write lock", "data location"): to check for an earlier definition of the newer-database refusal or of the data location; none found.

## Work record
- backlog: B-68, B-71, B-85
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 minor, F-05 minor, F-06 minor, F-07 minor

## Decisions

- F-01: accepted, fixed in settle-database-failures
- F-02: accepted, fixed in settle-database-failures
- F-03: accepted, fixed in settle-database-failures
- F-04: accepted, fixed in settle-database-failures
- F-05: accepted, fixed in settle-database-failures
- F-06: accepted, fixed in settle-database-failures
- F-07: accepted, fixed in settle-database-failures
