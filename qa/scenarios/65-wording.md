# Command-line wording (polish-cli-wording)

Written in R-31 for the change polish-cli-wording: the behaviors it adds that the pack did not
yet cover, one scenario per spec requirement it names. Each expected line is what the delta
specs promise, checked against the runner's first output.

## QA-180 A version option with a word after it is a usage error [args, errors]
- origin: R-31, polish-cli-wording (program-help, "Words after the version option refused", modified)
$ tq --version x
! tq: unexpected 'x' after --version. Try 'tq --version'.
[exit 2]
$ tq --version --help
! tq: unexpected '--help' after --version. Try 'tq --version'.
[exit 2]

## QA-181 An unknown option or command in the place of a command is refused, changing nothing [args, errors, list]
- origin: R-31, polish-cli-wording (program-help, "An unknown command or option is refused")
$ tq --versoin
! tq: unknown option '--versoin'. Try 'tq --help'.
[exit 2]
$ tq --vers
! tq: unknown option '--vers'. Try 'tq --help'.
[exit 2]
$ tq -V
! tq: unknown option '-V'. Try 'tq --help'.
[exit 2]
$ tq lsit
! tq: unknown command 'lsit'. Try 'tq --help'.
[exit 2]
$ tq list
No tasks.

## QA-182 tq --help and tq -h print the help on standard output and exit 0 [args]
- origin: R-31, polish-cli-wording (program-help, "Help is printed on standard output"; "Show the installed version" lists `--version`); R-32, reschedule-and-duplicate (program-help, "Help is printed on standard output": the list names `dup` and the task ID form); R-85, connect-google-calendar (program-help, "The command list names the calendar command": the `calendar` line is the spec's exact text; the subcommand help of `tq calendar` is pinned in QA-272 and QA-273 of `83-calendar-connection.md`). Only the usage line, the command names, the task ID form and the version option are pinned; the wording of each other description is not in a spec
$ tq --help
usage: tq <command> [options]
...
  --version <ANY>
...
  add <ANY>
  dup <ANY>
  list <ANY>
  ID <ANY>
  done <ANY>
  undo <ANY>
  rm <ANY>
  restore <ANY>
  purge <ANY>
  when <ANY>
  watch <ANY>
  calendar connect a Google calendar for your tasks, or disconnect it
[exit 0]
$ tq -h
usage: tq <command> [options]
...
  watch <ANY>
  calendar connect a Google calendar for your tasks, or disconnect it
[exit 0]

## QA-183 when given an option is a usage error that ends with the due-time hint [when, args, errors]
- origin: R-31, polish-cli-wording (due-preview, "Option given to preview")
$ tq when -p high
! usage: tq when [-h] words [words ...]
! tq when: error: unrecognized arguments: -p
! tq when: give only the words of a due time, for example: tq when tomorrow 9am.
[exit 2]
$ tq list
No tasks.

## QA-184 A priority number with a leading zero is read, and zero is refused [priority, add, errors]
- origin: R-31, polish-cli-wording (task-priority, "A priority number may have leading zeros")
$ tq add call -p 01
added #1  call  [high]
$ tq add call -p 00
! tq: Unknown priority '00'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq list
#1  high  -  call

## QA-185 A -p with no value, or a dash word after it, is a usage error that ends with the priority hint [add, priority, args, errors]
- origin: R-31, polish-cli-wording (task-priority, "Priority option without a value" and "Dash word after the priority option"; task-capture, "A priority attached to its option is a dash word")
$ tq add call -p
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: argument -p/--priority: expected one argument
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call -p -hot
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: argument -p/--priority: expected one argument
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call --priority -hot
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: argument -p/--priority: expected one argument
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq list
No tasks.

## QA-186 Several tasks in the bin, or not in it, are named by one hint each [done, undo, purge, rm, list, errors]
- origin: R-31, polish-cli-wording (task-completion, "One hint names every task in the bin"; task-purge, "One hint names every task not in the bin")
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq purge --yes 2 1
! tq: Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1
[exit 1]
$ tq list
#1  -  -  first
#2  -  -  second
$ tq rm 1 2
removed #1  first  (restore with: tq restore 1)
removed #2  second  (restore with: tq restore 2)
$ tq done 1 2
! tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2
[exit 1]
$ tq list --bin
#<ANY>  -  <TIME>  <ANY>
#<ANY>  -  <TIME>  <ANY>

## QA-187 add's title prompt ended with no text stores nothing and says a title is required [add, errors]
- origin: R-31, polish-cli-wording (task-capture, "An ended or interrupted title prompt stores nothing"; program-help, "Title ended without a line end" is not covered: the runner cannot end the input after typed text). The first block is the input ended at the prompt by the runner (no standard input); the second is Ctrl-D typed at the start of the prompt's line on a terminal
$ tq add
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
No tasks.
@tty
@stdin \x04
$ tq add
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
No tasks.

## QA-188 A purge answer with spaces around yes erases at a terminal [purge]
- origin: R-31, polish-cli-wording (task-purge, "Purge accepts yes with spaces around it")
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@stdin \x20\x20yes\x20\x20
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>
erased #1  buy milk
$ tq list --bin
Nothing in the bin.

## QA-193 A piped title is added, and the prompt's line is ended on standard error [add, list]
- origin: B-102, close-spec-gaps (program-help "Piped title answer ends the prompt's line"; task-capture "Ask for a missing title"): `printf 'call mom\n' | tq add`. The line end itself is checked by QA-194, which prints a line after the prompt; this scenario checks the stored task and the confirmation.
@stdin call mom
$ tq add
! Title: <ANY>
added #1  call mom
$ tq list
#1  -  -  call mom

## QA-194 An empty piped title: the error starts on its own line, and nothing is added [add, errors, list]
- origin: B-102, close-spec-gaps (program-help "Piped empty title answer puts the error on its own line"; task-capture "Prompt answered with an empty line"): `printf '\n' | tq add`
@stdin
$ tq add
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
No tasks.

## QA-195 An apostrophe in an unknown priority is quoted in single quotes [priority, add, errors]
- origin: B-102, close-spec-gaps (task-priority "Unknown priority with an apostrophe quoted like any other"; program-help "A typed value in a message is quoted in single quotes")
$ tq add call dentist -p "don't"
! tq: Unknown priority 'don't'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq list
No tasks.

## QA-196 An apostrophe in a task ID is quoted in single quotes for done [done, errors, list]
- origin: B-102, close-spec-gaps (task-completion "Text that is not an ID refused", now quoted in single quotes; program-help "A typed value in a message is quoted in single quotes")
$ tq add buy milk
added #1  buy milk
$ tq done "don't"
! usage: <ANY>
! tq done: error: argument ID: 'don't' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq list
#1  -  -  buy milk

## QA-197 An apostrophe in a due time is quoted in single quotes [due, add, errors]
- origin: B-102, close-spec-gaps (program-help "A typed value in a message is quoted in single quotes"; task-capture "Reject unrecognized due formats")
$ tq add call --due "don't"
! tq: Unrecognized due time 'don't'. <ANY>
[exit 1]
$ tq list
No tasks.

## QA-198 An abbreviated option is refused with status 2 for purge and watch [purge, watch, args, errors]
- origin: close-spec-gaps (task-purge "Abbreviated option refused by purge"; task-reminders "Watch refuses an abbreviated option"); the same watch refusal is also checked by QA-119
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq purge --ye 1
! usage: <ANY>
! tq purge: error: unrecognized arguments: --ye
[exit 2]
$ tq list --bin
#1  -  <TIME>  buy milk
$ tq watch --onc
! usage: <ANY>
! tq watch: error: unrecognized arguments: --onc
[exit 2]
