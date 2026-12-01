# Spec review: polish-cli-wording, 2026-11-30

- run: `[polish-cli-wording] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/polish-cli-wording/specs/program-help/spec.md`, `openspec/changes/polish-cli-wording/specs/task-capture/spec.md`, `openspec/changes/polish-cli-wording/specs/task-priority/spec.md`, `openspec/changes/polish-cli-wording/specs/task-completion/spec.md`, `openspec/changes/polish-cli-wording/specs/task-purge/spec.md`, `openspec/changes/polish-cli-wording/specs/task-list/spec.md`, `openspec/changes/polish-cli-wording/specs/task-reminders/spec.md`, `openspec/changes/polish-cli-wording/specs/due-preview/spec.md`, `openspec/changes/polish-cli-wording/specs/failure-reporting/spec.md`, and the main specs of those nine capabilities
- candidates: negative-only-outcome 0, implementation-term 7, terminology 0, sizes 9

## Report

I reviewed the nine delta specs of `polish-cli-wording` in full, and checked them against the Purpose and requirement headings of every main spec. Where a heading suggested an overlap, I read the main-spec requirement in full. Most of the delta is well written: the scenarios have positive, exact outcomes and the cross-references to program-help are consistent. There are two major defects. The new "does not exist" refusal clashes with the daylight-saving requirement, and the MODIFIED watch requirement quietly drops an outcome from an existing scenario. The rest are minor: cohesion and Purpose in program-help, a few wordings a test cannot decide, and some boundary cases no scenario covers.

### F-01 overlap-or-contradiction | major | confidence medium
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:77
- evidence: "The system SHALL refuse a due value whose date or time does not exist, such as `13 pm`, `0 am` or `2026-02-30`" vs main openspec/specs/task-capture/spec.md:407 "The system SHALL read a local time that does not exist, because the clocks move forward over it that night, as the time the same distance after the change"
- why: Both requirements use the words "does not exist", but one refuses and the other accepts. Read literally, the new requirement refuses `tq add call --due 2027-03-28 02:30` in Europe/Berlin, which the "Due time in the daylight-saving gap" scenario must create. The examples suggest that only impossible calendar or clock values are meant, but the SHALL does not say so.
- proposal: Narrow the new SHALL to "a date that is not on the calendar or an hour outside the clock (such as ...)" and add "a time skipped by a daylight-saving change is read as 'A time skipped by a daylight-saving change moves forward' says". Or use a different term than "does not exist" in one of the two.

### F-02 coverage-gap | major | confidence high
- where: openspec/changes/polish-cli-wording/specs/task-reminders/spec.md:16-20
- evidence: the main scenario "Watch reports a database it cannot use" (openspec/specs/task-reminders/spec.md:251) ends with "- **AND** the file's content is unchanged"; the MODIFIED copy ends at "- **AND** the command exits with status 1"
- why: The MODIFIED block keeps the scenario name but drops one of its outcomes. After archive, watch's damaged-database case no longer checks that the file is left untouched. This narrows the contract without saying so (CLAUDE.md: "Do not narrow, drop or defer specified behavior").
- proposal: Restore "- **AND** the file's content is unchanged" in the delta's "Watch reports a database it cannot use".

### F-03 cohesion | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/program-help/spec.md:58, :82
- evidence: "### Requirement: Prompts are written on standard error" and "### Requirement: An interrupted command prints only a line end"
- why: program-help used to do one job: say what tq can do and which version is installed. It now also holds two conventions that apply to every command: which stream the prompts go to, and what an interrupt prints. Someone looking for why `tq purge 1 > out.txt` still shows the question, or what Ctrl-C prints, would not look under "help".
- proposal: Draw the boundary between "help and the top-level command line" (help, version, unknown command or option) and "terminal conventions" (prompt stream, line end after unterminated input, interrupt output). Move the second group to failure-reporting or to a small capability of its own, and keep the references from task-capture and task-purge.

### F-04 stale-purpose | minor | confidence high
- where: openspec/specs/program-help/spec.md:5 (Purpose, unchanged by the delta)
- evidence: "Lets a user find out what `tq` can do and which version is installed: `tq` alone lists the commands, and `tq --version` names the installed version."
- why: After archive, the spec will also cover per-command `--help`, refusal of unknown commands and options, the prompts' stream and interrupt output. None of these is in the Purpose.
- proposal: Extend the Purpose to name them, or rewrite it after F-03 is settled.

### F-05 ambiguous-wording | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/program-help/spec.md:83, :89
- evidence: "What an interrupt leaves stored is what the requirements on interrupts of each command say." and the scenario line "- **AND** `tq list` prints `No tasks.`"
- why: The scenario asserts that nothing is stored after Ctrl-C at the title prompt, but its own requirement hands storage over to other requirements. No task-capture requirement says it: "Command interrupted during add" allows "either the complete new task or no new task", and the delta's "Prompt for a missing title" covers Ctrl-D only. The proposal's "Ctrl-C: status 130, nothing stored" has no SHALL behind it.
- proposal: Add to task-capture's "Prompt for a missing title": "When the user presses Ctrl-C at the prompt, the system SHALL store nothing (exit status and output as program-help says)". Then name that requirement in the program-help sentence instead of "the requirements on interrupts of each command".

### F-06 ambiguous-wording | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:45
- evidence: "the system SHALL check the due value and the priority given with it and the data location, and SHALL report a mistake in them, or a refused data location, without asking."
- why: "Check ... the data location" does not say which failures are meant. A test cannot decide whether `tq add` with no title words asks first or fails first when the data location cannot be entered or written, or when the database is damaged. Only the `/mnt` case has a scenario. "Given with it" is also unclear about what "it" refers to (add, or the title prompt).
- proposal: List the data-location failures reported before the prompt (for example: "a data location under /mnt, as failure-reporting says"), or say "every failure failure-reporting lists for the data location and the task database". Replace "given with it" with "given to `add`".

### F-07 coverage-gap | minor | confidence high
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:44-58
- evidence: "Before `add` asks for a title, the system SHALL check the due value and the priority"
- why: The due-value half of the requirement has no scenario. A user who runs `tq add --due blah` or `tq add --due yesterday` with no title words is a likely case, and nothing shows that the error comes before `Title:`.
- proposal: Add "Bad due value reported before the title prompt": `tq add --due blah`, THEN an error listing the accepted due formats, status 1, and no `Title:` prompt printed.

### F-08 ambiguous-wording | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:61
- evidence: "`<command>` is `tq add`, the title words as typed, `--due`, the due words as typed, and `17:00`. Without title words on the command line, `<command>` is `tq add --due <due words> 17:00`."
- why: tq never sees what was typed, only the words after the shell has removed quotes. Take `tq add "buy milk & eggs" --due today`: a test cannot decide whether the example is `tq add buy milk & eggs --due today 17:00` or a quoted form. The second sentence (no title words) also has no scenario, although the new before-prompt rule makes `tq add --due today` reach this error at once.
- proposal: Replace "as typed" with "the title words, joined by single spaces" (or say how a word holding spaces or shell characters is written). Add a scenario for `tq add --due today` at 10:00 that prints `... Give a time, for example: tq add --due today 17:00.`

### F-09 overlap-or-contradiction | minor | confidence high
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:63-74
- evidence: the new scenario "Example of a time names the whole add command" has "GIVEN the local time is 10:00 / WHEN the user runs `tq add review --due today`", the same setup as main openspec/specs/task-capture/spec.md:204-208 "Today with the default time already passed"; "Example of a time keeps the date as typed" repeats "Today's full date without a time after the default time" (:222-227)
- why: Two requirements now define the same refusal, one loosely ("an error saying 09:00 has passed and a time is needed") and one exactly. A later wording change has to find both.
- proposal: MODIFY "Default time for date-only input" so that its two refusal scenarios carry the exact text, and drop the new requirement. Or keep the new requirement and have the old scenarios refer to it.

### F-10 overlap-or-contradiction | minor | confidence high
- where: openspec/changes/polish-cli-wording/specs/task-purge/spec.md:4
- evidence: "On `y` or `yes`, in any letter case and with spaces around it, it SHALL erase them" vs main openspec/specs/task-purge/spec.md:112 "The system SHALL erase nothing when the user answers the question with anything other than `y` or `yes`"
- why: Read literally, `  yes  ` is "other than `yes`", so the unmodified requirement says it must erase nothing, while the modified one says it erases.
- proposal: MODIFY "Purge erases nothing unless the user agrees" to say "anything other than `y` or `yes` (in any letter case, with spaces around it)".

### F-11 coverage-gap | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/program-help/spec.md:24, :46
- evidence: "when it is run as `tq --help` or `tq -h`" and "other than `--help`, `-h` and `--version`"
- why: No scenario uses `-h`, either top-level or on a command. No scenario covers an abbreviation of a top-level option (`tq --vers`, `tq --he`). Users really type these, and the requirement says they are unknown options. Without a scenario, an abbreviation-accepting parser passes.
- proposal: Add `tq -h` to "Program help on standard output" (or as a separate scenario), and add `tq --vers` to "Unknown option in the place of a command refused".

### F-12 coverage-gap | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:4, openspec/changes/polish-cli-wording/specs/program-help/spec.md:59
- evidence: "When the input ends before a title is entered (Ctrl-D)" and "When the input ends after an answer that has no line end, the system SHALL end the prompt's line on standard error before it prints anything else."
- why: The line-end rule covers both prompts, but only purge has a scenario for it. At the title prompt, typing `call` and then Ctrl-D (the B-99 case) is not decided: is `call` the title (task created), or is it "input ends before a title is entered"? Where does the confirmation or error line start?
- proposal: Add a title-prompt scenario: the user types `call` and ends the input without a line end. THEN state the stored result and the exact standard error (`Title: `, a line end, ...).

### F-13 coverage-gap | minor | confidence medium
- where: openspec/changes/polish-cli-wording/specs/task-capture/spec.md:76-83
- evidence: "such as `13 pm`, `0 am` or `2026-02-30`" with the only scenario "Hour that does not exist refused with the accepted forms"
- why: The date half (`2026-02-30`, `2027-02-29`) is never tested. The boundary with "Reject unrecognized due formats" is also open: main "Impossible calendar value" (`2026-13-45 25:99`) checks only a non-zero status, so a test cannot tell which message a month 13 gets.
- proposal: Add a scenario for `tq add call --due 2026-02-30 10:00` printing `tq: '2026-02-30 10:00' is not a real date and time.` with the formats. Say whether an out-of-range month or minute falls under this requirement.

Dismissed candidates: the script flagged every `XDG_DATA_HOME` mention in failure-reporting and task-capture as `implementation-term`. All are dismissed: `XDG_DATA_HOME` is the environment variable the user is told to set, which is visible behavior and not an implementation detail. The script reported no negative-only or terminology candidates, and I found none on reading.

Known and accepted: none (the list has no entries).

Widened to:
- openspec/specs/task-capture/spec.md:94-120, 146-163, 196-304, 396-505: overlap checks for the due-error, interrupt, default-time, daylight-saving, dash-word and option requirements.
- openspec/specs/task-completion/spec.md:103-119, 219-241: the bin-refusal requirements next to the new hint.
- openspec/specs/task-purge/spec.md:1-200: the modified purge requirement and its neighbours (agreement, terminal, not-in-bin).
- openspec/specs/task-priority/spec.md:1-52: the priority mapping for `-p 01` and the original invalid-priority block.
- openspec/specs/failure-reporting/spec.md:105-216: the mistakes-before-database and /mnt requirements.
- openspec/specs/task-reminders/spec.md:1-45, 230-252: the watch start line and the original "Watch's command line" block (found F-02).
- openspec/specs/due-preview/spec.md and openspec/specs/program-help/spec.md, in full (both short).

## Work record
- backlog: B-93, B-61, B-63, B-86, B-99
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor, F-11 minor, F-12 minor, F-13 minor

## Decisions

- F-01: accepted, fixed in polish-cli-wording (the requirement names values outside the calendar or the clock, and defers a daylight-saving gap to its own requirement)
- F-02: accepted, fixed in polish-cli-wording (the dropped line restored)
- F-03: accepted, fixed in polish-cli-wording by widening program-help's Purpose to the program's command line as a whole (F-04), instead of a new capability: help, prompts and interrupts are all rules of the command line every command shares
- F-04: accepted, fixed in polish-cli-wording (the Purpose is rewritten at archive)
- F-05: accepted, fixed in polish-cli-wording
- F-06: accepted, fixed in polish-cli-wording
- F-07: accepted, fixed in polish-cli-wording
- F-08: accepted, fixed in polish-cli-wording
- F-09: accepted, fixed in polish-cli-wording (the default-time refusals carry the exact text; the new requirement keeps only the example's form)
- F-10: accepted, fixed in polish-cli-wording
- F-11: accepted, fixed in polish-cli-wording
- F-12: accepted, fixed in polish-cli-wording
- F-13: accepted, fixed in polish-cli-wording
