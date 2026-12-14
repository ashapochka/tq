# The command trace (add-agent-logging)

Written in R-83 for the change add-agent-logging (B-220): the opt-in trace, `TQ_TRACE`, its
warnings and the watch lines. The runner cannot name its throwaway folder, cannot set
`XDG_STATE_HOME` (`@env` refuses it) and cannot read a file, so the scenarios that need a
trace line point `TQ_TRACE` at `/dev/stdout`: an absolute path, so the trace is appended to
standard output, where the expected lines can see it. Nothing real is touched. The trace
lines are pinned with `<ANY>` for the time, the run, the data folder and the message, and
with `<version>` for tq's version. The file's own checks (its mode, its folder, its
contents beyond these lines) are not in this file: the runner cannot read a file.

QA-269 and QA-270 pin D-14 (the option-value leak). They were tagged `@known D-14` until the
fix in the add-agent-logging working tree; they now pass and carry no tag.

## QA-258 Tracing on writes one trace line per command, without the title [errors, args]
- origin: change add-agent-logging, specs command-trace (requirement "A trace line names the command, its options, its task IDs and its exit status, never its free text", scenario "A successful add is traced without its title"; requirement "A refusal is traced with its kind and the message the user saw", scenario "A refusal is traced with its kind and message"). The add's own line is not pinned exactly, since the order of the trace line and the output is not in the spec: the `...` lines allow either order
@env TQ_TRACE=/dev/stdout
$ tq add buy milk
...
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"add","options":[],"ids":[],"words":2,"exit":0}
...
$ tq done 99
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}
! tq: There is no task #99.
[exit 1]

## QA-259 Trace set to 1 writes to the state home without a warning [args]
- origin: change add-agent-logging, specs command-trace (requirement "TQ_TRACE=1 appends one line per command to the trace file in the state home", the trace goes to the state home, not to standard output). The runner gives its own HOME, so the default state home is inside the throwaway folder; the scenario shows that a trace there is written without a warning and that nothing reaches standard output
@env TQ_TRACE=1
$ tq add buy milk
added #1  buy milk
$ tq list
#1  -  -  buy milk

## QA-260 Tracing unset, then 0, writes no trace and no warning [errors]
- origin: change add-agent-logging, specs command-trace (requirement "A command writes no trace unless TQ_TRACE asks for one", scenarios "No trace is written when TQ_TRACE is not set" and "TQ_TRACE set to 0 writes no trace and no warning"). The first command runs with the runner's environment, which has no TQ_TRACE; the trace file itself is not visible, so the check is that no trace line or warning reaches the output
$ tq add buy milk
added #1  buy milk
@env TQ_TRACE=0
$ tq done 99
! tq: There is no task #99.
[exit 1]

## QA-261 An empty TQ_TRACE writes no trace and no warning [errors]
- origin: change add-agent-logging, specs command-trace (requirement "A command writes no trace unless TQ_TRACE asks for one", scenario "An empty TQ_TRACE writes no trace and no warning")
@env TQ_TRACE=
$ tq list
No tasks.

## QA-262 An unknown TQ_TRACE value gives one warning after the list [errors, args]
- origin: change add-agent-logging, specs command-trace (requirement "A command writes no trace unless TQ_TRACE asks for one", scenario "An unknown TQ_TRACE value writes no trace and warns once"; the warning text is the spec's exact line, as the VERIFY round 1 escalation changed it)
@env TQ_TRACE=true
$ tq list
No tasks.
! tq: warning: TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.
[exit 0]

## QA-263 A relative TQ_TRACE path gives the same warning, naming the value [errors, args]
- origin: change add-agent-logging, specs command-trace (requirement "A command writes no trace unless TQ_TRACE asks for one", scenario "A relative TQ_TRACE path writes no trace and warns once"; the warning has the same form as for `true`, with the value named)
@env TQ_TRACE=trace.jsonl
$ tq list
No tasks.
! tq: warning: TQ_TRACE is 'trace.jsonl', which is not understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.
[exit 0]

## QA-264 An unwritable trace gives one warning after the output and keeps the task [errors]
- origin: change add-agent-logging, specs command-trace (requirement "A trace that cannot be written leaves the command's result unchanged", scenario "An unwritable trace gives one warning after the command's output"). The folder named is absolute and does not exist, so tq cannot write there and must not create it; the warning shows that the folder is still missing. Each command is its own process, so `tq list` gives the warning again
@env TQ_TRACE=/nonexistent-qa-trace-folder/t.jsonl
$ tq add milk
added #1  milk
! tq: warning: cannot write the trace file '/nonexistent-qa-trace-folder/t.jsonl': no such file or directory; the command itself is not affected.
[exit 0]
$ tq list
#1  -  -  milk
! tq: warning: cannot write the trace file '/nonexistent-qa-trace-folder/t.jsonl': no such file or directory; the command itself is not affected.
[exit 0]

## QA-265 A refused command keeps its exit status when its trace cannot be written [errors]
- origin: change add-agent-logging, specs command-trace (requirement "A trace that cannot be written leaves the command's result unchanged", scenario "A refused command keeps its exit status when its trace cannot be written")
@env TQ_TRACE=/nonexistent-qa-trace-folder/t.jsonl
$ tq done 99
! tq: There is no task #99.
! tq: warning: cannot write the trace file '/nonexistent-qa-trace-folder/t.jsonl': no such file or directory; the command itself is not affected.
[exit 1]

## QA-266 A folder named as the trace file gives one warning and keeps the output [errors]
- origin: change add-agent-logging, specs command-trace (requirement "A trace that cannot be written leaves the command's result unchanged", scenario "A folder named as the trace file gives one warning"). `/` is an existing folder
@env TQ_TRACE=/
$ tq list
No tasks.
! tq: warning: cannot write the trace file '/': is a directory; the command itself is not affected.
[exit 0]

## QA-267 A quick check with a due task traces its exit line [watch, errors]
- origin: change add-agent-logging, specs command-trace (requirement "tq watch is traced when it starts, when it stops and at each failed check", scenario "watch writes a start line and an exit line", the `--once` case: no start line, one exit line). The trace is switched on after the add, so the add writes no line; the check finds the task due after `@advance`
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
@env TQ_TRACE=/dev/stdout
@advance 62
$ tq watch --once
due #1  call mom  (<TIME>)
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"watch","options":["--once"],"ids":[],"words":0,"exit":0}
[exit 0]

## QA-268 A quick check whose notification fails traces the check, then the exit [watch, errors]
- origin: change add-agent-logging, specs command-trace (requirement "tq watch is traced when it starts, when it stops and at each failed check", scenario "A failed notification of watch is traced"); the notification and reminder lines are those of QA-175. The check's message is pinned loosely (`<ANY>`): the spec says only "the text of the failure watch reports", and the trace holds the cause (see the report's observations)
@db new
@fake-powershell fail
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
@env TQ_TRACE=/dev/stdout
@advance 62
$ tq watch --once --toast
due #1  call mom  (<TIME>)
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"check","data":"<ANY>","cmd":"watch","options":["--once","--toast"],"ids":[],"words":0,"error":{"kind":"<ANY>","message":"<ANY>"}}
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"watch","options":["--once","--toast"],"ids":[],"words":0,"exit":0}
! tq watch: could not show a Windows notification (powershell.exe ended with status 1); reminders still print here.
~ tq: 1 task due
~ #1  call mom
[exit 0]

## QA-269 A word after a task ID that starts with a dash is not traced as an option [args, errors]
- origin: change add-agent-logging, specs command-trace (requirement "A trace line names the command, its options, its task IDs and its exit status, never its free text": "Outside an error's message a line SHALL NOT hold a title, an option value or an unknown command word"; scenario "The task ID form is traced as id", whose `--due fri` gives `"words":1`); README "Tracing for troubleshooting" (the trace never holds an option's value). The refusal's message may quote `-2d`, so only the trace's options and word count are pinned
$ tq add call mom
added #1  call mom
@env TQ_TRACE=/dev/stdout
$ tq 1 --due -2d
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"id","options":["--due"],"ids":[1],"words":1,"exit":1,"error":{"kind":"<ANY>","message":"<ANY>"}}
! tq: Unrecognized due time '-2d'.<ANY>
[exit 1]

## QA-270 A dash-led word that is not an option is not traced as one [args, errors]
- origin: change add-agent-logging, specs command-trace (requirement "A trace line names the command, its options, its task IDs and its exit status, never its free text": "Outside an error's message a line SHALL NOT hold a title, an option value or an unknown command word"; requirement "A refusal is traced with its kind and the message the user saw": a usage error is traced with `"error":{"kind":"usage"}` only); README "Tracing for troubleshooting" (never an option's value). The usage text on standard error names `-pizza` in the message, which the spec allows, so those lines are `<ANY>`
@env TQ_TRACE=/dev/stdout
$ tq add -pizza
{"v":1,"ts":"<ANY>","run":"<ANY>","tq":"<version>","event":"exit","data":"<ANY>","cmd":"add","options":[],"ids":[],"words":<ANY>,"exit":2,"error":{"kind":"usage"}}
! <ANY>
! <ANY>
! <ANY>
! <ANY>
[exit 2]
