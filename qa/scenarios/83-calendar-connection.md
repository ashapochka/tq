# The calendar command (connect-google-calendar)

Written in R-85 for the change connect-google-calendar (B-215): the `calendar` command's
usage, its refusals that need no network, and the disconnect that does nothing when tq
is not connected. The spec's exact texts are pinned where it gives them; the wording of
descriptions the spec does not give is `<ANY>`.

Not in this file, and why: the sign-in scenarios (a pasted address with a wrong `state`, a
browser redirect, the link's host and scope, a reconnect, a revocation) need a Google
client file on disk. The runner has no directive that writes a file, so a fake desktop
client cannot be made here, and a stored client cannot be made either. Those scenarios
wait for a runner directive that writes a file in the throwaway folder. No scenario here
reaches Google: every connect below is refused before the listener opens or any request
is made. The runner's own data home is throwaway, so no credentials file exists at the
start of any scenario here.

Client files used: `/etc/passwd` (a regular file that is not JSON, present on Linux) and
`/` (a folder). A missing path is `/nonexistent-qa-client/missing-client.json`.

## QA-271 Calendar without connect or disconnect is refused [calendar, errors]
- origin: change connect-google-calendar, specs program-help (requirement "The command list names the calendar command", scenario "Calendar without connect or disconnect is refused"); the message is the spec's exact text
$ tq calendar
! tq: calendar needs connect or disconnect. Try 'tq calendar --help'.
[exit 2]
$ tq calendar foo
! tq: unknown calendar command 'foo'. Try 'tq calendar --help'.
[exit 2]

## QA-272 tq calendar --help and -h list the subcommands and exit 0 [calendar, args]
- origin: change connect-google-calendar, specs program-help (requirement "The command list names the calendar command", scenario "The command list names calendar"); the usage line starts `usage: tq calendar`, and the two subcommands are the spec's `connect [--client-file PATH]` and `disconnect`. The descriptions are not in the spec, so they are `<ANY>`
$ tq calendar --help
usage: tq calendar <ANY>
...
  connect [--client-file PATH] <ANY>
  disconnect <ANY>
[exit 0]
$ tq calendar -h
usage: tq calendar <ANY>
...
  connect [--client-file PATH] <ANY>
  disconnect <ANY>
[exit 0]

## QA-273 tq calendar connect and disconnect print their help and change nothing [calendar, args]
- origin: change connect-google-calendar, specs program-help (requirement "Help is printed on standard output", whose every command accepts `--help` and prints its help on standard output with status 0, whatever its other options; the `--client-file` value is not read when `--help` is given). The help texts are not in the calendar spec, so only the usage lines, the `--client-file PATH` option and `-h, --help` are pinned. The last command shows that the help changed nothing: no sign-in is stored
$ tq calendar connect --help
usage: tq calendar connect <ANY>
...
  -h, --help <ANY>
  --client-file PATH <ANY>
...
[exit 0]
$ tq calendar connect --client-file /etc/passwd --help
usage: tq calendar connect <ANY>
...
  --client-file PATH <ANY>
...
[exit 0]
$ tq calendar disconnect --help
usage: tq calendar disconnect <ANY>
...
  -h, --help <ANY>
[exit 0]
$ tq calendar disconnect
tq is not connected to Google Calendar; nothing to do.
[exit 0]

## QA-274 Disconnect when not connected prints one line and exits 0 [calendar]
- origin: change connect-google-calendar, specs calendar-connection (requirement "Disconnect keeps the sign-in it cannot end and does nothing when not connected", scenario "Disconnect when not connected does nothing": no credentials file, the spec's exact line, exit 0). The second run shows that nothing is created or changed by the first
$ tq calendar disconnect
tq is not connected to Google Calendar; nothing to do.
[exit 0]
$ tq calendar disconnect
tq is not connected to Google Calendar; nothing to do.
[exit 0]

## QA-275 Connect with no client file and nothing stored is refused [calendar, errors]
- origin: change connect-google-calendar, specs calendar-connection (requirement "Connect takes the client from the downloaded client file", scenario "A first connect without a client file is refused": the spec's exact line, exit 1, no credentials file, no request to Google). The disconnect after it shows that no credentials file was made
$ tq calendar connect
! tq: tq has no Google client yet. Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.
[exit 1]
$ tq calendar disconnect
tq is not connected to Google Calendar; nothing to do.
[exit 0]

## QA-276 A client file that does not exist is refused, and its path is not printed [calendar, errors]
- origin: change connect-google-calendar, specs calendar-connection (requirement "A client file that cannot be used is refused", scenario "A client file that does not exist is refused": the spec's exact line; the path appears in no output, which the exact line shows)
$ tq calendar connect --client-file /nonexistent-qa-client/missing-client.json
! tq: The client file cannot be read: No such file or directory.
[exit 1]

## QA-277 A folder given as the client file is refused [calendar, errors]
- origin: change connect-google-calendar, specs calendar-connection (requirement "A client file that cannot be used is refused", scenario "A folder given as the client file is refused": the spec's exact line, exit 1)
$ tq calendar connect --client-file /
! tq: The client file is not a regular file; give the downloaded file itself.
[exit 1]

## QA-278 A file that is not a Google client file is refused without printing it [calendar, errors]
- origin: change connect-google-calendar, specs calendar-connection (requirement "A client file that cannot be used is refused", scenario "A file that is not a Google client file is refused": the spec's exact line for text that is not JSON, exit 1). `/etc/passwd` is a regular text file, so its lines are not printed; the output shows only the refusal
$ tq calendar connect --client-file /etc/passwd
! tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console.
[exit 1]

## QA-279 A missing value or an unknown option for connect is a usage error [calendar, args, errors]
- origin: change connect-google-calendar, specs program-help (requirement "The command list names the calendar command", scenario "A calendar connect with a missing or unknown option is refused": the last line of standard error is the spec's exact text, exit 2, standard output empty). The usage line before it is the usage error every command prints
$ tq calendar connect --client-file
! usage: tq calendar connect [-h] [--client-file PATH]
! tq calendar connect: error: argument --client-file: expected one argument
[exit 2]
$ tq calendar connect --foo
! usage: tq calendar connect [-h] [--client-file PATH]
! tq calendar connect: error: unrecognized arguments: --foo
[exit 2]
