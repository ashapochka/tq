# command-trace Specification

## Purpose

An opt-in trace that lets the user, or an AI agent helping them, see afterwards what a
command did without running it again: one line per command with what was asked, how it
ended and the error the user saw, never the free text the user typed, and never at the
cost of the command's own result.

## Requirements

### Requirement: A command writes no trace unless TQ_TRACE asks for one
The system SHALL write a trace only when the environment variable `TQ_TRACE` is exactly `1` or an absolute path. Unset, empty or `0` SHALL leave tracing off with no message. Any other value (such as `true` or a relative path) SHALL leave tracing off and give one warning line naming the value on standard error, after the command has written all of its standard output, with the exit status unchanged.

#### Scenario: No trace is written when TQ_TRACE is not set
- **GIVEN** `TQ_TRACE` is not set and `XDG_STATE_HOME` is an absolute path to an empty folder
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints the added task line
- **AND** exits with status 0
- **AND** no trace file exists in the state home

#### Scenario: TQ_TRACE set to 0 writes no trace and no warning
- **GIVEN** `TQ_TRACE` is set to `0` and `XDG_STATE_HOME` is an absolute path to an empty folder
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints the added task line and no warning
- **AND** no trace file exists in the state home

#### Scenario: An empty TQ_TRACE writes no trace and no warning
- **GIVEN** `TQ_TRACE` is set to the empty string and `XDG_STATE_HOME` is an absolute path to an empty folder
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints the added task line and no warning
- **AND** no trace file exists in the state home

#### Scenario: An unknown TQ_TRACE value writes no trace and warns once
- **GIVEN** `TQ_TRACE` is set to `true` and `XDG_STATE_HOME` is an absolute path to an empty folder
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints the added task line
- **AND** then prints on standard error `tq: warning: TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.`
- **AND** exits with status 0
- **AND** no trace file exists in the state home

#### Scenario: A relative TQ_TRACE path writes no trace and warns once
- **GIVEN** `TQ_TRACE` is set to the relative path `trace.jsonl` and `XDG_STATE_HOME` is an absolute path to an empty folder
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints the added task line
- **AND** then prints on standard error the warning that names `'trace.jsonl'`
- **AND** no file named `trace.jsonl` exists in the current folder or the state home

### Requirement: TQ_TRACE=1 appends one line per command to the trace file in the state home
When `TQ_TRACE` is `1`, the system SHALL append one line per command to the file `trace.jsonl` in the folder `tq` of the state home (`XDG_STATE_HOME` when it is an absolute path, else `.local/state` in the home folder), SHALL create the missing folders, and SHALL create the file readable and writable by its owner only.

#### Scenario: Each command appends one line to the trace file in the state home
- **GIVEN** `TQ_TRACE` is `1`, `XDG_STATE_HOME` is an absolute path to a folder that holds no `tq` folder
- **WHEN** the user runs `tq add call dentist` and then `tq list`
- **THEN** the file `tq/trace.jsonl` in that folder holds exactly two lines
- **AND** the first line has `"cmd":"add"` and the second `"cmd":"list"`
- **AND** the two lines have different `run` values

#### Scenario: A relative XDG_STATE_HOME puts the trace under the home folder
- **GIVEN** `TQ_TRACE` is `1`, `XDG_STATE_HOME` is the relative path `state` and the home folder is an empty folder
- **WHEN** the user runs `tq list`
- **THEN** the file `.local/state/tq/trace.jsonl` in the home folder holds one line
- **AND** no folder `state` exists in the current folder

#### Scenario: The trace file is created readable by its owner only
- **GIVEN** `TQ_TRACE` is `1` and no trace file exists
- **WHEN** the user runs `tq list`
- **THEN** the trace file exists with the permissions `600`

### Requirement: TQ_TRACE set to an absolute path appends to that file
When `TQ_TRACE` is an absolute path, the system SHALL append the trace lines to that file instead, SHALL NOT create the folder that holds it, and SHALL create a file it makes there readable and writable by its owner only.

#### Scenario: An absolute TQ_TRACE path receives the trace line
- **GIVEN** `TQ_TRACE` is the absolute path of a file `agent.jsonl` in an existing folder, and `agent.jsonl` already holds one line
- **WHEN** the user runs `tq list`
- **THEN** `agent.jsonl` holds two lines, the second with `"cmd":"list"` and `"exit":0`
- **AND** no trace file is made in the state home

### Requirement: A trace line carries its format version, time, run, tq's version, event and data folder
Each trace line SHALL be one JSON object with the keys `v`, `ts`, `run`, `tq`, `event`, `data`, `cmd`, `options`, `ids`, `words`, `exit` and `error`, in that order. `v` SHALL be 1; `ts` UTC to the millisecond, the time the command started (for `watch`, the time of that step); `run` 12 lowercase hex characters shared by one process's lines; `tq` tq's version; `event` `exit`, `start` or `check`; `data` the `tq` folder of the data home. `exit` SHALL appear on `exit` lines only.

#### Scenario: A trace line carries the format version, the time, the run and tq's version
- **GIVEN** `TQ_TRACE` is `1`, `TZ` is `Europe/Kyiv` and the clock reads 2026-12-14 10:15:30.123 UTC
- **WHEN** the user runs `tq list`
- **THEN** the trace line has `"v":1`, `"ts":"2026-12-14T10:15:30.123Z"` and `"event":"exit"`
- **AND** its `run` is 12 lowercase hexadecimal characters and its `tq` is the installed version

#### Scenario: A trace line names the data folder the command used
- **GIVEN** `TQ_TRACE` is `1` and `XDG_DATA_HOME` is set in turn to two absolute folders A and B
- **WHEN** the user runs `tq list` once with each
- **THEN** the `data` of the two lines are `<A>/tq` and `<B>/tq`

### Requirement: A trace line names the command, its options, its task IDs and its exit status, never its free text
`cmd` SHALL be the command name; `-h`, `--help` or `--version` when that is the first argument; `id` for the task ID form; `unknown` for any other first word; `""` with no argument. `options` SHALL be the option names, cut at `=`; `ids` the task IDs written first after the command word (none for `add`); `words` the count of the other arguments, option values included. Outside an error's message a line SHALL NOT hold a title, an option value or an unknown command word.

#### Scenario: A successful add is traced without its title
- **GIVEN** `TQ_TRACE` is `1`
- **WHEN** the user runs `tq add call the dentist --due fri -p 1`
- **THEN** the trace line has `"cmd":"add"`, `"options":["--due","-p"]`, `"ids":[]`, `"words":5` and `"exit":0`
- **AND** the line does not contain `dentist`

#### Scenario: A quoted title counts as one word
- **GIVEN** `TQ_TRACE` is `1`
- **WHEN** the user runs `tq add "call the dentist"`
- **THEN** the trace line has `"cmd":"add"` and `"words":1`
- **AND** the line does not contain `dentist`

#### Scenario: The task IDs of a command are traced
- **GIVEN** `TQ_TRACE` is `1` and tasks 3 and 4 are open
- **WHEN** the user runs `tq done 3 #4`
- **THEN** the trace line has `"cmd":"done"`, `"ids":[3,4]`, `"words":0` and `"exit":0`

#### Scenario: The task ID form is traced as id
- **GIVEN** `TQ_TRACE` is `1` and task 3 is open
- **WHEN** the user runs `tq 3 --due fri`
- **THEN** the trace line has `"cmd":"id"`, `"options":["--due"]`, `"ids":[3]`, `"words":1` and `"exit":0`

#### Scenario: An unknown command word is not kept in the trace
- **GIVEN** `TQ_TRACE` is `1`
- **WHEN** the user runs `tq buy milk`
- **THEN** the trace line has `"cmd":"unknown"`, `"words":1` and `"exit":2`
- **AND** the line does not contain `milk` or `buy`
- **AND** its `error` is `{"kind":"usage"}` with no message

#### Scenario: An unknown option is traced as a usage error
- **GIVEN** `TQ_TRACE` is `1`
- **WHEN** the user runs `tq list --bogus`
- **THEN** the trace line has `"cmd":"list"`, `"options":["--bogus"]`, `"exit":2` and `"error":{"kind":"usage"}`

### Requirement: A refusal is traced with its kind and the message the user saw
A refusal is a command that tq declines with exit status 1 and one `tq: ` line. For a refusal, the trace line SHALL hold an `error` with `kind` (the name tq's code gives the error, for diagnosis and not a stable code), `message` (the line the user saw, without `tq: `) and, when the error came from another error, `cause` (its `kind` and `message`). A usage error (exit status 2) SHALL be traced with an `error` holding only `"kind":"usage"`.

#### Scenario: A refusal is traced with its kind and message
- **GIVEN** `TQ_TRACE` is `1` and no task 99 exists
- **WHEN** the user runs `tq done 99`
- **THEN** the command prints `tq: There is no task #99.` on standard error and exits with status 1
- **AND** the trace line is `{"v":1,"ts":...,"run":...,"tq":...,"event":"exit","data":...,"cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}` with the elided values filled in

#### Scenario: A storage failure is traced with the error beneath it
- **GIVEN** `TQ_TRACE` is `1` and the task database file holds text that is not a database
- **WHEN** the user runs `tq list`
- **THEN** the command exits with status 1
- **AND** the trace line has `"error":{"kind":"NotADatabaseError"` with a `cause` whose `kind` and `message` are both non-empty

### Requirement: A crash is traced with its kind, message and frames, and still ends as a crash
When a command fails with an unexpected error that is not a refusal, the trace line SHALL hold the error's kind and message and its traceback frames as `<file>:<line> in <function>` strings, innermost last, at most 30 of them with the innermost kept, and the command SHALL still end with its traceback on standard error and exit status 1. `<file>` is the path from the `tq` package folder (`tq/service/tasks.py`) for tq's own files and the file's name alone for others.

#### Scenario: A crash is traced with its frames
- **GIVEN** `TQ_TRACE` is `1` and listing tasks fails with an unexpected error whose message is `boom`
- **WHEN** the user runs `tq list`
- **THEN** standard error still shows the program traceback and the exit status is 1
- **AND** the trace line has `"exit":1` and an `error` with `"message":"boom"`
- **AND** the last string of its `traceback` starts with `tq/` and names the function that failed

#### Scenario: A deep crash keeps its 30 innermost frames
- **GIVEN** `TQ_TRACE` is `1` and listing tasks fails with an unexpected error raised 40 calls deep
- **WHEN** the user runs `tq list`
- **THEN** the `traceback` of the trace line holds 30 strings
- **AND** the last of them names the function that failed

### Requirement: A trace that cannot be written leaves the command's result unchanged
When the trace file cannot be made or written, the system SHALL print one line `tq: warning: cannot write the trace file '<path>': <reason>; the command itself is not affected.` on standard error after the command has written all of its standard output, SHALL keep the command's standard output and exit status, and SHALL write no more trace lines in that process. `<reason>` is the system's reason with its first letter lowered. `tq watch` SHALL write the line when its first trace line fails.

#### Scenario: An unwritable trace gives one warning after the command's output
- **GIVEN** `TQ_TRACE` is the absolute path of a file in a folder that does not exist
- **WHEN** the user runs `tq add milk`
- **THEN** the command prints its added task line, and then on standard error `tq: warning: cannot write the trace file '<path>': no such file or directory; the command itself is not affected.`
- **AND** exits with status 0
- **AND** the folder still does not exist

#### Scenario: A refused command keeps its exit status when its trace cannot be written
- **GIVEN** `TQ_TRACE` is the absolute path of a file in a folder that does not exist and no task 99 exists
- **WHEN** the user runs `tq done 99`
- **THEN** the command prints `tq: There is no task #99.` and then the trace warning on standard error
- **AND** exits with status 1

#### Scenario: A folder named as the trace file gives one warning
- **GIVEN** `TQ_TRACE` is the absolute path of an existing folder
- **WHEN** the user runs `tq list`
- **THEN** the command prints `tq: warning: cannot write the trace file '<path>': is a directory; the command itself is not affected.` on standard error
- **AND** exits with status 0

### Requirement: tq watch is traced when it starts, when it stops and at each failed check
`tq watch` SHALL write a `start` line when its loop begins (none for `--once`), a `check` line for each check that fails on a busy database or a failed notification, and an `exit` line when it ends, and SHALL write nothing for a healthy check.

#### Scenario: watch writes a start line and an exit line
- **GIVEN** `TQ_TRACE` is `1` and no task is due
- **WHEN** the user starts `tq watch` and stops it with Ctrl-C after its first check
- **THEN** the trace file holds a line with `"event":"start"` and `"cmd":"watch"` followed by a line with `"event":"exit"` and `"exit":0`
- **AND** both lines have the same `run`
- **AND** the `ts` of the `exit` line is not earlier than the `ts` of the `start` line

#### Scenario: A busy check of watch is traced
- **GIVEN** `TQ_TRACE` is `1`, a task is due, and another program holds a write lock on the task database for longer than five seconds
- **WHEN** `tq watch --once` runs its check
- **THEN** the trace file holds a line with `"event":"check"` and an `error` whose `kind` is `DatabaseBusyError`
- **AND** a line with `"event":"exit"` follows it

#### Scenario: A failed notification of watch is traced
- **GIVEN** `TQ_TRACE` is `1`, a task is due and a notification cannot be shown
- **WHEN** the user runs `tq watch --once --toast`
- **THEN** the trace file holds a line with `"event":"check"` and an `error` whose `message` is the text of the failure watch reports
- **AND** a line with `"event":"exit"` follows it

#### Scenario: A healthy check of watch writes no line
- **GIVEN** `TQ_TRACE` is `1` and the task database is not locked and no task is due
- **WHEN** `tq watch --once` runs its check
- **THEN** the trace file holds exactly one line, with `"event":"exit"` and `"exit":0`

#### Scenario: watch warns once when its trace cannot be written
- **GIVEN** `TQ_TRACE` is the absolute path of a file in a folder that does not exist and the task database is busy for two checks
- **WHEN** `tq watch` runs two checks and the user stops it
- **THEN** standard error holds exactly one line starting `tq: warning: cannot write the trace file`

### Requirement: A calendar command's trace holds no secret, client file path or Google text
A `tq calendar` command SHALL be traced like any command, without the value of `--client-file` or the file's path. A refused one SHALL be traced with the line the user saw as the `error`'s `message`, none of Google's description text and no `cause`: a calendar refusal is tq's own error, not one that came from another error (tq reports it in its own words). The client secret, the refresh token, the sign-in code and the verifier SHALL NOT appear in the trace file.

#### Scenario: A connect is traced without the client file's path
- **GIVEN** `TQ_TRACE` is `1` and a client file `desktop-client.json` for a desktop application
- **WHEN** the user runs `tq calendar connect --client-file <path>` and completes the sign-in
- **THEN** the trace line has `"cmd":"calendar"`, `"options":["--client-file"]`, `"words":2` and `"exit":0`
- **AND** the line does not contain the path or the file's name

#### Scenario: A refused connect is traced in tq's own words
- **GIVEN** `TQ_TRACE` is `1`, a stored client, and the fake Google answers the sign-in code with `invalid_grant` and a description text
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the trace line has `"exit":1` and an `error` whose `message` is `Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.`
- **AND** the `error` has no `cause`
- **AND** the description text appears nowhere in the trace file

#### Scenario: A calendar refusal without the network is traced with no cause
- **GIVEN** `TQ_TRACE` is `1`, a stored client, and the fake Google cannot be reached
- **WHEN** the user runs `tq calendar connect` and the sign-in arrives
- **THEN** the trace line has `"exit":1` and an `error` with a `kind` and the `message` `Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.`
- **AND** the `error` has no `cause`

#### Scenario: No secret of a sign-in reaches the trace
- **GIVEN** `TQ_TRACE` is `1`, a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake Google issues a fake refresh token and checks a fake code and verifier
- **WHEN** the user runs `tq calendar connect --client-file <path>`, completes the sign-in, and then runs `tq calendar disconnect`
- **THEN** the trace file holds a line for each command
- **AND** the fake client secret, the refresh token, the sign-in code and the verifier appear nowhere in the trace file
