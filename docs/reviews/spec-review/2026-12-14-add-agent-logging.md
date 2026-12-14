# Spec review: add-agent-logging, 2026-12-14

- run: `[add-agent-logging] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/add-agent-logging/specs/command-trace/spec.md`
- candidates: negative-only-outcome 2, implementation-term 35, terminology 1 (none), sizes 1, archives-since-last-review 1

## Report

Scope: the delta spec of add-agent-logging, `openspec/changes/add-agent-logging/specs/command-trace/spec.md` (a new capability: 8 ADDED requirements, 20 scenarios). I checked it against the Purpose and requirement headings of every main spec. I read the failure-reporting Purpose, and the headings that touch refusals, watch and tracebacks.

Verdict: the spec is mostly sound and concrete, but it needs another pass before tests are written. Four findings are major:
- Two requirements contradict each other on unknown command words.
- The `cmd` value is undefined for command lines that have no command name, such as `tq 3`.
- One SHALL clause about watch (a failed notification) has no scenario.
- Exception class names, a library error and the package's file layout are fixed in the contract.

The rest are minor wording and boundary gaps.

### F-01 overlap-or-contradiction | major | confidence high
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:78 and :81
- evidence: Line 78: "**AND** the line does not contain `milk` or `buy`". Line 81: "When a command ends with a refusal, the trace line SHALL hold the error's kind (the exception class name) and its message, which is the line the user saw without `tq: `". Line 55: "Outside an error's message, it SHALL NOT hold ... an unknown command word." Main spec program-help, "An unknown command or option is refused": "`tq: unknown command '<word>'. Try 'tq --help'.`"
- why: In the main specs, an unknown command is a refusal (program-help says it "is refused", with status 2). By line 81, the trace line of `tq buy milk` must then hold the message `unknown command 'buy'. Try 'tq --help'.`, which contains `buy`. Line 55 even allows a word inside an error's message. Yet the scenario at 78 says the line holds no `buy`. Both cannot pass. The underlying cause is that "refusal" is not defined: does it cover only status 1, or usage errors (status 2) too?
- proposal: Define "refusal" in the requirement at :81. For example: "a refusal (exit status 1 or 2)". Then either (a) state that usage errors are traced without their message, or only with their kind, and make the "Outside an error's message" clause at :55 match; or (b) change the scenario at :78 so it allows `buy` inside `error.message`. Which one is a contract decision for the user.

### F-02 coverage-gap | major | confidence high
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:55
- evidence: "Each trace line SHALL be one JSON object with ... the command name, the option names, the task IDs ..."
- why: Some common command lines have no command name: the task ID form `tq 3 4` (task-show), rescheduling `tq 3 --due fri` (task-rescheduling), bare `tq`, `tq --help`, `tq --version`, and an unknown option such as `tq --bogus`. Neither the requirement nor any scenario says what `cmd` holds for them. The only rule given is `"cmd":"unknown"` for an unknown command word (:77). A user hits these cases every day, and each implementation will choose its own value.
- proposal: Name the `cmd` value for each of these forms in the requirement at :55. Add a scenario for the task ID form (for example `tq 3 --due fri` → its `cmd`, `"options":["--due"]`, `"ids":[3]`, `"words":1`) and one for an unknown option.

### F-03 coverage-gap | major | confidence high
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:121
- evidence: "a `check` line for each check that fails on a busy database or a failed notification"
- why: The busy-database case has a scenario (:128). The failed-notification case (`--toast` when PowerShell fails, per task-reminders "Watch goes on when a notification fails") has none. Nothing then defines what kind or message that `check` line holds, or that the line is written at all.
- proposal: Add a scenario. For example: GIVEN `TQ_TRACE` is `1`, a task is due and a notification cannot be shown; WHEN `tq watch --once --toast` runs its check; THEN the trace file holds a line with `"event":"check"` and an `error` naming the failure, followed by the `exit` line.

### F-04 implementation-leak | major | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:81, :87, :93, :103, :131
- evidence: "the error's kind (the exception class name)"; "\"kind\":\"UnknownTaskError\""; "\"kind\":\"NotADatabaseError\" with a `cause` whose `kind` is `DatabaseError`"; "the last string of its `traceback` starts with `tq/`"; "`kind` is `DatabaseBusyError`"
- why: The contract fixes Python class names, the standard library's sqlite3 exception (`DatabaseError` with SQLite's message "file is not a database") and the package's file layout (`tq/`). Renaming a class or moving a module would break a spec scenario even though no command changes what it prints. That breaks the rule "no class names, libraries" (`.claude/rules/openspec.md`). If an agent reading the trace really needs stable kinds, the contract should list them as its own vocabulary, not as whatever the code calls its classes. Confidence is medium because the design may want these names exposed on purpose.
- proposal: Either define `kind` as a stable name the spec lists (for example `unknown-task`, `not-a-database`, `database-busy`) and say how a cause is named, or state openly in the requirement that the kind is the class name, and record that choice in an ADR. For :103, say "the frame of the function that failed is last" without fixing the path prefix, or define the `<file>` form (see F-09).

### F-05 ambiguous-wording | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:55 and :66
- evidence: "the count of the other words"; "`tq add call the dentist --due fri -p 1`" → "\"words\":5"
- why: The scenario shows that option values count as words (call, the, dentist, fri, 1). It does not show whether a "word" is a shell argument or a space-separated word. For `tq add "call the dentist"` the count could be 1 or 3, and either implementation passes the one scenario there is.
- proposal: Define it in the requirement, for example: "the count of the other command-line arguments (option values included)". Add a scenario with a quoted title.

### F-06 coverage-gap | minor | confidence high
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:4
- evidence: "Unset, empty, `0`, `true` and a relative path all leave tracing off."
- why: Unset, `true` and a relative path have scenarios. Empty and `0` are listed in the SHALL but never exercised, and they are exactly what a user types to turn tracing off (`TQ_TRACE=` or `TQ_TRACE=0`).
- proposal: Add a scenario for `TQ_TRACE=0`, and one for `TQ_TRACE` set but empty, shaped like the one at :13.

### F-07 coverage-gap | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:26 and :46
- evidence: "SHALL create the file readable and writable by its owner only" (only under `TQ_TRACE` is `1`); "When `TQ_TRACE` is an absolute path, the system SHALL append the trace lines to that file instead, and SHALL NOT create the folder that holds it."
- why: (a) The owner-only rule is stated only for the default file. Nothing says whether a file created at an absolute `TQ_TRACE` path is also mode 600, although the proposal says "The file is owner-only." (b) "append" to an absolute path is shown only with a new file (:51 "holds one line"), never with lines already in it. (c) "SHALL NOT create the folder" is never asserted. The scenario at :109 checks the warning but not that the folder still does not exist afterwards.
- proposal: Say in the requirement at :46 whether the owner-only rule applies. Add "AND the folder still does not exist" to the scenario at :108. Optionally, give the scenario at :48 an existing line in `agent.jsonl` and expect two lines.

### F-08 coverage-gap | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:55
- evidence: "a run identifier shared by the lines of one process"
- why: Sharing only shows when one process writes several lines (watch's start, check and exit lines). No scenario checks that those lines share a `run`, or that two separate commands get different ones. The scenario at :61 checks only the shape ("12 lowercase hexadecimal characters").
- proposal: Add "AND both lines have the same `run`" to the scenario at :123. Add "AND the two lines have different `run` values" to the scenario at :28.

### F-09 coverage-gap | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:96
- evidence: "its traceback frames as `<file>:<line> in <function>` strings, innermost last, at most 30 of them with the innermost kept"
- why: The limit is a stated boundary, but no scenario has a traceback deeper than 30 frames, so "at most 30 ... with the innermost kept" is never checked. Also, `<file>` is not defined (absolute path, or relative to the package?). Only the scenario's "starts with `tq/`" decides it, which also ties into F-04.
- proposal: Add a scenario with a crash more than 30 frames deep: "its `traceback` holds 30 strings and the last names the function that failed". Define the `<file>` form in the requirement.

### F-10 ambiguous-wording | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:106 and :139
- evidence: "print one line `tq: Cannot write the trace file '<path>': <reason>.` on standard error after the command's own output"
- why: (a) When the command's output goes to standard output and the warning to standard error, "after" can only be observed when both streams reach one terminal or file. A test that captures them separately cannot decide it. (b) `tq watch` has no end to its "own output", so it is unclear when its warning comes: at the failed start line, or when it stops. The scenario at :139 checks only the count.
- proposal: Say what "after" means across the two streams (for example "written after the command has written all of its standard output"). Say when `watch` prints the warning: at the first trace line that fails.

### F-11 coverage-gap | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:106
- evidence: "When the trace file cannot be made or written"
- why: The only cause any scenario exercises is a missing folder (:109, :115, :140). A user can also give an existing file they may not write, or a folder as the `TQ_TRACE` path (for example `/tmp/`). The `<reason>` wording for those cases is not pinned down, and the scenario's lowercase "no such file or directory." is the only example of how the reason is written.
- proposal: Add a scenario where `TQ_TRACE` names an existing folder, or a file without write permission, with the exact warning line expected.

### F-12 ambiguous-wording | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:55 and :60
- evidence: "the format version, the time, a run identifier ..., tq's version, the command name, the option names, the task IDs, the count of the other words and the exit status"; "\"ts\":\"2026-12-14T10:15:30.123Z\" and \"event\":\"exit\""
- why: The SHALL lists the field contents but not their keys. It never mentions the `event` field, which the scenarios and the requirement at :121 rely on. Nor does it say that the time is UTC with milliseconds; only one scenario decides that, and its GIVEN sets no `TZ`. A reader of the requirement alone cannot tell whether the time is local time under a non-UTC `TZ`.
- proposal: Name the keys in the requirement (`v`, `ts`, `run`, `tq`, `event`, `cmd`, `options`, `ids`, `words`, `exit`, plus `error`, `cause` and `traceback`) and state that `ts` is UTC to the millisecond. Set a non-UTC `TZ` in the GIVEN at :58.

### F-13 terminology-drift | minor | confidence medium
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:7, :26, :52
- evidence: "the state folder is empty"; "in the folder `tq` of the state home (`XDG_STATE_HOME` when it is an absolute path, else `.local/state` in the home folder)"; "no `trace.jsonl` file is made in the state folder"
- why: The requirement defines "state home", while the scenarios use "state folder", which is never defined. It could mean the state home or its `tq` folder. The scenarios at :6 to :23 also do not set `XDG_STATE_HOME`, so on a real machine "the state folder is empty" refers to the user's own folder.
- proposal: Use one term, defined once (for example "the state home"), and say "the `tq` folder of the state home" where that is meant. Set `XDG_STATE_HOME` to an absolute empty folder in the GIVENs of :7, :14 and :20.

### F-14 vacuous-scenario | minor | confidence low
- where: openspec/changes/add-agent-logging/specs/command-trace/spec.md:6, :13, :19
- evidence: "**AND** no trace file exists in the state folder"; "prints the added task line and no warning"; "no file named `trace.jsonl` exists in the current folder or the state folder"
- why: The positive outcome in each scenario ("prints the added task line") is behavior `tq add` already has. The only outcome about this feature is an absence, so all three pass before the feature exists. For an off-by-default requirement that is largely unavoidable, which is why confidence is low.
- proposal: Keep them as guards, but mark them in the tasks as expected to pass before the code (the `--passing` ids of `flow.py red`) so that the red check does not treat them as broken. No contract change.

## Known and accepted
none (the list holds no entry)

Widened to:
- openspec/specs/failure-reporting/spec.md:5 (Purpose; the line was cut off in the heading search) and its requirement headings: overlap with the crash and storage-failure behavior
- openspec/specs (Grep of requirement headings for watch, refusal, unknown command and busy, then for "state home", XDG_STATE_HOME and "trace"): overlap and terminology; this found program-help "An unknown command or option is refused" (F-01) and the task-reminders watch requirements (F-03)
- openspec/changes/add-agent-logging/proposal.md (Grep for the capability's line): the owner-only intent behind F-07

## Work record
- backlog: B-220
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 minor, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor, F-11 minor, F-12 minor, F-13 minor, F-14 minor

## Decisions

- F-01: accepted, fixed in add-agent-logging
- F-02: accepted, fixed in add-agent-logging
- F-03: accepted, fixed in add-agent-logging
- F-04: accepted, fixed in add-agent-logging
- F-05: accepted, fixed in add-agent-logging
- F-06: accepted, fixed in add-agent-logging
- F-07: accepted, fixed in add-agent-logging
- F-08: accepted, fixed in add-agent-logging
- F-09: accepted, fixed in add-agent-logging
- F-10: accepted, fixed in add-agent-logging
- F-11: accepted, fixed in add-agent-logging
- F-12: accepted, fixed in add-agent-logging
- F-13: accepted, fixed in add-agent-logging
- F-14: accepted, fixed in add-agent-logging
