# Spec review: connect-google-calendar, 2026-12-14

- run: `[connect-google-calendar] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md`, `openspec/changes/connect-google-calendar/specs/program-help/spec.md`, `openspec/changes/connect-google-calendar/specs/command-trace/spec.md`, `openspec/specs/program-help/spec.md`, `openspec/specs/command-trace/spec.md`
- candidates: negative-only-outcome 0, implementation-term 21, terminology 0, sizes 1, archives-since-last-review 1

## Report

I reviewed the three delta specs of connect-google-calendar: calendar-connection (new, 7 requirements, 31 scenarios), the ADDED requirement in program-help and the ADDED requirement in command-trace. For the two main specs I read the Purpose, the requirement headings and the one command-trace requirement the delta touches. The delta is precise for a contract this large: most outcomes are exact messages and exit statuses, and no scenario is vacuous. The worst defect is a real contradiction with command-trace about `cause`. The other main defects are an undefined waiting prompt, and two failure cases a user is likely to hit that no scenario covers: a wrong `--client-file` path, and running `tq calendar disconnect` twice. One more requirement uses a phrase a test cannot decide ("while the new sign-in can reach it").

Most of the candidate script's implementation-term hits are not leaks, and I report none of them. `installed`, `web`, `auth_uri`, the scope, `S256`, `redirect_uri`, `invalid_grant` and `GOCSPX-` are parts of the Google client file the user downloads, or of the link and messages the user sees. They are the contract, not how it is built.

### F-01 overlap-or-contradiction | major | confidence high
- where: openspec/changes/connect-google-calendar/specs/command-trace/spec.md:4 and openspec/specs/command-trace/spec.md:131
- evidence: delta: "A refused one SHALL be traced with the line the user saw as the `error`'s `message`, with no `cause`"; main: "and, when the error came from another error, `cause` (its `kind` and `message`)"
- why: The main requirement applies to every refusal. Refusals such as "Google could not be reached ..." are likely caused by another error (a network or timeout error), so the main spec requires a `cause` and the delta forbids it. A test written from either requirement fails against code that obeys the other. The main storage-failure scenario ("with a `cause` whose `kind` and `message` are both non-empty") shows the main rule is tested.
- proposal: Make the exception explicit in one place. Either MODIFY the main requirement to "... `cause` ..., except for a `tq calendar` command, which never holds one", or have the delta state that it overrides the main `cause` rule for calendar commands, with a network-refusal scenario that checks there is no `cause`.

### F-02 ambiguous-wording | major | confidence high
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:47 and :54
- evidence: "and SHALL print the waiting prompt on standard error." / "standard error holds the waiting prompt, with `5 minutes` for the 300-second limit"
- why: The text of the waiting prompt is never given, so a test cannot check that standard error "holds the waiting prompt". The test engineer would have to make up the text, and the code would then be fitted to a guess. The re-ask line (line 29) is given word for word; the first prompt is not.
- proposal: Give the waiting prompt word for word in the requirement, for example `Waiting up to 5 minutes for the sign-in; or paste the address from the browser's address bar here: `, and assert that exact text in the scenario.

### F-03 coverage-gap | major | confidence high
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:57
- evidence: "It SHALL refuse a file that is a symbolic link, is not a regular file, cannot be read, is not JSON or is too large"
- why: No scenario covers "is not a regular file" or "cannot be read". The most likely user mistake is a mistyped or missing `--client-file` path (`~/Downloads/client_secret_....json` is long), and the same gap covers a folder or a file the user cannot read. The message, exit status, and the rule that the path is never printed are all left open for these cases.
- proposal: Add a scenario "A client file that does not exist is refused" with the exact `tq: ` line and exit status 1 and no credentials file. Then either add one for a folder given as the client file, or say in the requirement that these cases share that message.

### F-04 coverage-gap | major | confidence high
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:190 and :213-217
- evidence: "when not connected, exit with status 0 with one line." / "- **GIVEN** no credentials file exists"
- why: After a disconnect the credentials file still exists and holds the client but no refresh token (line 197). So running `tq calendar disconnect` twice, the most likely "same command twice" case, reaches a "not connected" state that no scenario covers. The only "not connected" scenario has no file at all. It is not stated whether the second disconnect prints the same line, keeps the client, or contacts Google.
- proposal: Add a scenario "A second disconnect does nothing": GIVEN the credentials file holds a client and no refresh token; THEN standard output is `tq is not connected to Google Calendar; nothing to do.`, the command exits with status 0, the fake Google's record is empty and the file still holds the client.

### F-05 ambiguous-wording | major | confidence medium
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:139
- evidence: "SHALL reuse the stored calendar while the new sign-in can reach it, SHALL create a new calendar and say so when it cannot"
- why: "can reach it" is not defined. The only scenario uses status 404 (line 150). A user who reconnects with a different Google account may get 403 or 404. A network failure or a 5xx during the check could also be read as "cannot reach", which would create a second `tq` calendar. Under the refusal requirement (line 98), that same case is a refused connect that changes nothing. A test cannot decide which answers create a new calendar and which refuse.
- proposal: State the rule by answer: "a new calendar when Google answers the check with 404 (or 404 and 403, whichever is intended); any other failure of the check is a refused connect". Add a scenario for one non-404 failure of the check that shows which path it takes.

### F-06 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:4 and :107-111
- evidence: "It SHALL ask again for an unusable pasted line" / "pastes an address whose `state` is not this sign-in's ... standard error is `tq: That address comes from another sign-in, so tq is not connected.`"
- why: A pasted address from another sign-in can fairly be called an "unusable pasted line", and requirement 1 says such a line is asked for again. The refusal scenario ends the command instead. The listener does the opposite for the same input: it ignores it and keeps waiting (line 32). The reader has to guess where "unusable" stops.
- proposal: Define "unusable" in requirement 1, for example "a line that is not an address of tq's listener with a `state` and a `code` or an `error`". Say there that an address with a wrong `state` ends the connect.

### F-07 coverage-gap | minor | confidence high
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:98
- evidence: "SHALL, when a connect is refused, make no change to the Google Calendar credentials file (it is unchanged, or still absent), SHALL close the listener"
- why: Every refusal scenario starts from a client with no refresh token, so none checks that a refused reconnect keeps the old refresh token and calendar ID. That case is common: a user who reconnects and declines needs to know they are still connected. "SHALL close the listener" is checked only in the timeout scenario (line 44), which belongs to another requirement. No scenario covers a Google error status other than the named ones (for example a 500 on the code exchange), even though the requirement allows "it MAY name the HTTP status".
- proposal: Add "A refused reconnect keeps the old sign-in": GIVEN the file holds a client, a refresh token and a calendar ID, and the redirect carries `error=access_denied`; THEN the file is unchanged and the listener's port is closed. Add one scenario for a 500 answer with its exact line.

### F-08 coverage-gap | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/program-help/spec.md:4
- evidence: "and SHALL print on standard output, for `tq calendar --help` or `tq calendar -h`, the subcommands `connect [--client-file PATH]` and `disconnect`"
- why: `tq calendar -h` is in the SHALL but in no scenario (line 7 runs only `--help`). Nothing says what `tq calendar connect --client-file` with no value, `tq calendar connect --foo` or `tq calendar disconnect extra` do. The main "unknown command or option" requirement covers only the first word, so a user's typo here has no specified message or status.
- proposal: Add `tq calendar -h` to the help scenario. Add a scenario for `tq calendar connect --client-file` with no value and for an unknown option after `connect`, with their standard error and exit status 2.

### F-09 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/command-trace/spec.md:4 and openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:98
- evidence: "The client secret, the refresh token, the sign-in code and the verifier SHALL appear in neither standard output, standard error nor the trace file." / "The line SHALL NOT hold Google's description text, a URL, the client file's path, a token, a code, a verifier or a secret"
- why: The rule about standard output and standard error is a calendar-connection behavior, but it sits in the command-trace spec, and calendar-connection states part of it again. Someone changing what connect prints would not look in command-trace. This is also a cohesion problem: command-trace takes on a job that is not tracing.
- proposal: Move the standard-output and standard-error part, and the parts of the "No secret of a sign-in reaches the output or the trace" scenario that check them, into calendar-connection. Keep only the trace-file part in command-trace.

### F-10 ambiguous-wording | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:57 and :79
- evidence: "is not JSON or is too large" / "a JSON file larger than the read limit"
- why: The read limit is never given, so neither the limit nor the limit plus one can be tested. "read that file once" also cannot be observed by any scenario.
- proposal: State the limit, for example "larger than 64 KiB", and test a file just over it. Drop "read that file once", or say what the user would notice.

### F-11 coverage-gap | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:164
- evidence: "that belongs to another user, that is a symbolic link, or that is damaged"
- why: "belongs to another user" has no scenario. A user can reach that case by running `sudo tq calendar connect` once. All the credentials refusals are shown on `connect` only, although the requirement covers any use, `disconnect` included.
- proposal: Add a scenario for a credentials file owned by another user (a test can fake the owner check), and one `tq calendar disconnect` run against a `644` file.

### F-12 terminology-drift | minor | confidence medium
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:4, :40, :54
- evidence: "wait up to 5 minutes" / "within the sign-in time limit" / "with `5 minutes` for the 300-second limit"
- why: One limit has three names. A test writer has to check that "the sign-in time limit" and "the 300-second limit" are the same 5 minutes.
- proposal: Name it once in requirement 1 ("the sign-in time limit, 5 minutes") and use that name everywhere.

### F-13 coverage-gap | minor | confidence low
- where: openspec/changes/connect-google-calendar/specs/calendar-connection/spec.md:6-12 and :47
- evidence: "the browser's redirect with the right `state` and a `code` arrives" / "before the link and before any request to Google"
- why: The page the browser shows after a successful sign-in is never given, although the declined page is (line 103), and the user sees both. "before any request to Google" has no scenario: the line-order check at line 52 cannot show that Google was not contacted first.
- proposal: Give the success page text in the first scenario. Add a check that the fake Google's record is empty when the link is printed, or drop the clause if it cannot be observed.

Known and accepted
- none (the list has no entries)

Widened to: nothing

## Work record
- backlog: B-215
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 minor, F-07 minor, F-08 minor, F-09 minor, F-10 minor, F-11 minor, F-12 minor, F-13 minor

## Decisions

- F-01: accepted, fixed in connect-google-calendar
- F-02: accepted, fixed in connect-google-calendar
- F-03: accepted, fixed in connect-google-calendar
- F-04: accepted, fixed in connect-google-calendar
- F-05: accepted, fixed in connect-google-calendar
- F-06: accepted, fixed in connect-google-calendar
- F-07: accepted, fixed in connect-google-calendar
- F-08: accepted, fixed in connect-google-calendar
- F-09: accepted, fixed in connect-google-calendar
- F-10: accepted, fixed in connect-google-calendar
- F-11: accepted, fixed in connect-google-calendar
- F-12: accepted, fixed in connect-google-calendar
- F-13: accepted, fixed in connect-google-calendar
