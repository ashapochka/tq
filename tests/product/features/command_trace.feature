Feature: Command trace
  As someone troubleshooting tq, or an agent that runs it, I can switch on a trace
  that records one line per command without its free text.

  # Requirement: A command writes no trace unless TQ_TRACE asks for one

  Scenario: No trace is written when TQ_TRACE is not set
    Given `TQ_TRACE` is not set and `XDG_STATE_HOME` is an absolute path to an empty folder
    When the user runs `tq add call dentist`
    Then the command prints the line `added #1  call dentist`
    And the command exits with status 0
    And no trace file exists in the state home

  Scenario: TQ_TRACE set to 0 writes no trace and no warning
    Given `TQ_TRACE` is set to `0` and `XDG_STATE_HOME` is an absolute path to an empty folder
    When the user runs `tq add call dentist`
    Then the command prints the line `added #1  call dentist`
    And nothing is written to standard error
    And no trace file exists in the state home

  Scenario: An empty TQ_TRACE writes no trace and no warning
    Given `TQ_TRACE` is set to the empty string and `XDG_STATE_HOME` is an absolute path to an empty folder
    When the user runs `tq add call dentist`
    Then the command prints the line `added #1  call dentist`
    And nothing is written to standard error
    And no trace file exists in the state home

  Scenario: An unknown TQ_TRACE value writes no trace and warns once
    Given `TQ_TRACE` is set to `true` and `XDG_STATE_HOME` is an absolute path to an empty folder
    When the user runs `tq add call dentist`
    Then the command prints the line `added #1  call dentist`
    And standard error is the line `tq: warning: TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.`
    And the command exits with status 0
    And no trace file exists in the state home

  Scenario: A relative TQ_TRACE path writes no trace and warns once
    Given `TQ_TRACE` is set to the relative path `trace.jsonl` and `XDG_STATE_HOME` is an absolute path to an empty folder
    When the user runs `tq add call dentist`
    Then the command prints the line `added #1  call dentist`
    And standard error is one warning line that names `'trace.jsonl'`
    And no file named `trace.jsonl` exists in the current folder or the state home

  # Requirement: TQ_TRACE=1 appends one line per command to the trace file in the state home

  Scenario: Each command appends one line to the trace file in the state home
    Given `TQ_TRACE` is `1` and `XDG_STATE_HOME` is an absolute path to a folder that holds no `tq` folder
    When the user runs `tq add call dentist`
    And the user then runs `tq list`
    Then the file `tq/trace.jsonl` in that folder holds exactly two lines
    And the first line has `"cmd":"add"` and the second has `"cmd":"list"`
    And the two lines have different `run` values

  Scenario: A relative XDG_STATE_HOME puts the trace under the home folder
    Given `TQ_TRACE` is `1`, `XDG_STATE_HOME` is the relative path `state` and the home folder is an empty folder
    When the user runs `tq list`
    Then the file `.local/state/tq/trace.jsonl` in the home folder holds one line
    And no folder `state` exists in the current folder

  Scenario: The trace file is created readable by its owner only
    Given `TQ_TRACE` is `1` and no trace file exists
    When the user runs `tq list`
    Then the trace file exists with the permissions `600`

  # Requirement: TQ_TRACE set to an absolute path appends to that file

  Scenario: An absolute TQ_TRACE path receives the trace line
    Given `TQ_TRACE` is the absolute path of a file `agent.jsonl` in an existing folder, and `agent.jsonl` already holds one line
    When the user runs `tq list`
    Then `agent.jsonl` holds two lines, the second with `"cmd":"list"` and `"exit":0`
    And no trace file is made in the state home

  # Requirement: A trace line carries its format version, time, run, tq's version, event and data folder

  Scenario: A trace line carries the format version, the time, the run and tq's version
    Given `TQ_TRACE` is `1`, `TZ` is `Europe/Kyiv` and the clock reads 2026-12-14 10:15:30.123 UTC
    When the user runs `tq list`
    Then the trace line has `"v":1`, `"ts":"2026-12-14T10:15:30.123Z"` and `"event":"exit"`
    And its `run` is 12 lowercase hexadecimal characters and its `tq` is the installed version

  Scenario: A trace line names the data folder the command used
    Given `TQ_TRACE` is `1` and `XDG_DATA_HOME` is set in turn to two absolute folders A and B
    When the user runs `tq list` once with each
    Then the `data` of the two lines are `<A>/tq` and `<B>/tq`

  # Requirement: A trace line names the command, its options, its task IDs and its exit status, never its free text

  Scenario: A successful add is traced without its title
    Given `TQ_TRACE` is `1`
    When the user runs `tq add call the dentist --due fri -p 1`
    Then the trace line has `"cmd":"add"`, `"options":["--due","-p"]`, `"ids":[]`, `"words":5` and `"exit":0`
    And the trace line does not contain `dentist`

  Scenario: A quoted title counts as one word
    Given `TQ_TRACE` is `1`
    When the user runs `tq add "call the dentist"`
    Then the trace line has `"cmd":"add"` and `"words":1`
    And the trace line does not contain `dentist`

  Scenario: The task IDs of a command are traced
    Given `TQ_TRACE` is `1` and tasks 3 and 4 are open
    When the user runs `tq done 3 #4`
    Then the trace line has `"cmd":"done"`, `"ids":[3,4]`, `"words":0` and `"exit":0`

  Scenario: The task ID form is traced as id
    Given `TQ_TRACE` is `1` and task 3 is open
    When the user runs `tq 3 --due fri`
    And the user then runs `tq 3 --due -1h`
    Then the first trace line has `"cmd":"id"`, `"options":["--due"]`, `"ids":[3]`, `"words":1` and `"exit":0`
    And the second trace line has `"options":["--due"]`, `"ids":[3]` and `"words":1`
    And the second trace line holds `-1h` only in its error's message

  Scenario: An unknown command word is not kept in the trace
    Given `TQ_TRACE` is `1`
    When the user runs `tq buy milk`
    Then the trace line has `"cmd":"unknown"`, `"words":1` and `"exit":2`
    And the trace line does not contain `milk` or `buy`
    And its `error` is `{"kind":"usage"}` with no message

  Scenario: An unknown option is traced as a usage error
    Given `TQ_TRACE` is `1`
    When the user runs `tq list --bogus`
    Then the trace line has `"cmd":"list"`, `"options":["--bogus"]`, `"exit":2` and `"error":{"kind":"usage"}`

  # Requirement: A refusal is traced with its kind and the message the user saw

  Scenario: A refusal is traced with its kind and message
    Given `TQ_TRACE` is `1` and no task 99 exists
    When the user runs `tq done 99`
    Then the command prints `tq: There is no task #99.` on standard error and exits with status 1
    And the trace line is `{"v":1,"ts":...,"run":...,"tq":...,"event":"exit","data":...,"cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}` with the elided values filled in

  Scenario: A storage failure is traced with the error beneath it
    Given `TQ_TRACE` is `1`
    And the task database file holds text that is not a database
    When the user runs `tq list`
    Then the command exits with status 1
    And the trace line has `"error":{"kind":"NotADatabaseError"` with a `cause` whose `kind` and `message` are both non-empty

  # Requirement: A crash is traced with its kind, message and frames, and still ends as a crash

  Scenario: A crash is traced with its frames
    Given `TQ_TRACE` is `1` and listing tasks fails with an unexpected error whose message is `boom`
    When the user runs `tq list`, which fails unexpectedly
    Then the crash still reaches the caller of the program and the exit status is 1
    And the trace line has `"exit":1` and an `error` with `"message":"boom"`
    And the last string of its `traceback` starts with `tq/` and names the function that failed

  Scenario: A deep crash keeps its 30 innermost frames
    Given `TQ_TRACE` is `1` and listing tasks fails with an unexpected error raised 40 calls deep
    When the user runs `tq list`, which fails unexpectedly
    Then the `traceback` of the trace line holds 30 strings
    And the last of them names the function that failed

  # Requirement: A trace that cannot be written leaves the command's result unchanged

  Scenario: An unwritable trace gives one warning after the command's output
    Given `TQ_TRACE` is the absolute path of a file in a folder that does not exist
    When the user runs `tq add milk`
    Then the command prints the line `added #1  milk`
    And standard error is the line `tq: warning: cannot write the trace file '<path>': no such file or directory; the command itself is not affected.`, with the path for `<path>`
    And the command exits with status 0
    And the folder still does not exist

  Scenario: A refused command keeps its exit status when its trace cannot be written
    Given `TQ_TRACE` is the absolute path of a file in a folder that does not exist and no task 99 exists
    When the user runs `tq done 99`
    Then standard error is the line `tq: There is no task #99.` and then the trace warning
    And the command exits with status 1

  Scenario: A folder named as the trace file gives one warning
    Given `TQ_TRACE` is the absolute path of an existing folder
    When the user runs `tq list`
    Then standard error is the line `tq: warning: cannot write the trace file '<path>': is a directory; the command itself is not affected.`, with the path for `<path>`
    And the command exits with status 0

  # Requirement: tq watch is traced when it starts, when it stops and at each failed check

  Scenario: watch writes a start line and an exit line
    Given `TQ_TRACE` is `1` and no task is due
    When the user starts `tq watch` and stops it with Ctrl-C after its first check
    Then the trace file holds a line with `"event":"start"` and `"cmd":"watch"` followed by a line with `"event":"exit"` and `"exit":0`
    And both lines have the same `run`
    And the `ts` of the `exit` line is not earlier than the `ts` of the `start` line

  Scenario: A busy check of watch is traced
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And another program holds a write lock on the task database for longer than five seconds
    And `TQ_TRACE` is `1`
    When the user runs `tq watch --once`
    Then the trace file holds a line with `"event":"check"` and an `error` whose `kind` is `DatabaseBusyError`
    And a line with `"event":"exit"` follows it

  Scenario: A failed notification of watch is traced
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And Windows PowerShell ends with status 1 when it is asked to show a notification
    And `TQ_TRACE` is `1`
    When the user runs `tq watch --once --toast`
    Then the trace file holds a line with `"event":"check"` and an `error` whose `message` is the text of the failure watch reports
    And a line with `"event":"exit"` follows it

  Scenario: A healthy check of watch writes no line
    Given `TQ_TRACE` is `1` and the task database is not locked and no task is due
    When the user runs `tq watch --once`
    Then the trace file holds exactly one line, with `"event":"exit"` and `"exit":0`

  Scenario: watch warns once when its trace cannot be written
    Given another program holds a write lock on the task database for longer than five seconds
    And `TQ_TRACE` is the absolute path of a file in a folder that does not exist and the task database is busy for two checks
    When the user starts `tq watch` and it runs two checks and the user stops it
    Then standard error holds exactly one line starting `tq: warning: cannot write the trace file`

  # Requirement: A calendar command's trace holds no secret, client file path or Google text

  Scenario: A connect is traced without the client file's path
    Given `TQ_TRACE` is `1` and a client file `desktop-client.json` for a desktop application
    When the user runs `tq calendar connect --client-file <client file>` and the sign-in arrives
    Then the trace line has `"cmd":"calendar"`, `"options":["--client-file"]`, `"words":2` and `"exit":0`
    And the trace line does not contain the client file's path or its name

  Scenario: A refused connect is traced in tq's own words
    Given `TQ_TRACE` is `1`, a stored client, and the fake Google answers the sign-in code with `invalid_grant` and a description text
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the trace line has `"exit":1` and an `error` whose `message` is `Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.`
    And the `error` has no `cause`
    And the description text appears nowhere in the trace file

  Scenario: A calendar refusal without the network is traced with no cause
    Given `TQ_TRACE` is `1`, a stored client, and the fake Google cannot be reached
    When the user runs `tq calendar connect` and the sign-in arrives
    Then the trace line has `"exit":1` and an `error` with a `kind` and the `message` `Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.`
    And the `error` has no `cause`

  Scenario: No secret of a sign-in reaches the trace
    Given `TQ_TRACE` is `1`, a client file whose secret is a fake `GOCSPX-` value built at run time, and the fake Google issues a fake refresh token and checks a fake code and verifier
    When the user runs `tq calendar connect --client-file <client file>`, completes the sign-in, and then runs `tq calendar disconnect`
    Then the trace file holds a line for each command
    And the fake client secret, the refresh token, the sign-in code and the verifier appear nowhere in the trace file
