# Backlog

Everything deferred lives here, so nothing exists only in a conversation. This is
work to do later, not rules (those are in `CLAUDE.md` and `.claude/rules/`) and
not work in progress (that is an OpenSpec change). `PLAN.md` is the one-page index of these
items: which change each one goes to, in what order, and which are parked.

- Every open item has a **trigger**: the moment it should be picked up, never
  "someday". An item whose trigger never fires is dropped, with one line saying why.
- Every open item has an **estimate** (L-39): `- estimate: <size>, $<low>-<high>,
  <low>-<high> min`, size `small`, `medium` or `large`, the cost in USD and the time from
  G1 to G2, optionally followed by `; <note>`; how to make one is in
  `.claude/skills/effort-estimation/SKILL.md`. A closed item keeps it.
- Kinds: `spec`, `code`, `tooling`, `decision`, `feature`, `data`.
- IDs are never reused. Closing an item moves its block to Done with
  `closed: change <archived-change-name>` or `closed: dropped: <reason>`, and
  `commits: <hash>[, <hash>]` with the full 40-character hashes of the commits that did
  the work (L-30): a change's commits, or the commit of work done directly. Work done
  outside a change is committed first; the item moves to Done, with that hash, in a
  second commit. A dropped item needs one too, unless its reason says `no work in this repository`. Items closed before the rule are listed as exempt in
  `tests/records/unit/test_backlog.py`.
- Code comments that defer work are written `TODO(B-nn)` and name an open item.
- `tests/records/unit/test_backlog.py` checks this format.
- Open items stand in the plan's order: the planned items wave by wave and row by row, then the parked ones, then those not yet placed.

## Open

### B-231 Trace timing and local offset
- kind: spec
- trigger: the change add-trace-timing (wave 31 of the grooming plan of 2026-12-14)
- estimate: medium, $6-12, 25-45 min; three additions to the `command-trace` capability, each with its scenarios: a duration on every exit line (a second clock read; ADR-22's one clock read per run needs an amendment), a `start` line for long-running commands (sync, and watch, which already has one), and the local UTC offset (offset only, never the zone name)
- origin: split at the grooming of 2026-12-14 from B-226 (the start line or duration) and B-227 (the local offset), on the subject-matter expert's consult: these matter once calendar sync makes network calls and moves events across zones
- why: without them, the first sync failures (timeouts, slow servers, Ctrl-C mid-sync, a due time one zone off) leave no timing or offset in the trace
- added: 2026-12-14

### B-229 Accept TQ_TRACE=true and false, as git does
- kind: feature
- trigger: the first time someone sets `TQ_TRACE=true` (or `false`) and loses the trace of the run they wanted, or the change add-trace-timing (wave 31 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $2-5, 15-25 min; one scenario changed and one added in the `command-trace` capability (`true` in any case traces like `1`, `false` writes nothing silently like `0`), the README section and QA-262
- origin: add-agent-logging, the subject-matter expert's demo finding F-01, sent to the backlog by the user's plain "accept" at G2, 2026-12-14
- why: `GIT_TRACE` and `GIT_TRACE2` take `true` and `false`; today tq warns and writes nothing, and the warning already names the fix
- added: 2026-12-14

### B-236 Two connect texts: a stale pasted address asks again, and the program named once
- kind: feature
- trigger: before sync-google-calendar (the user's acceptance of connect-google-calendar, G2 item 3), or the change refine-calendar-connect (wave 32 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $5-10, 20-40 min; two scenarios of calendar-connection changed: "A pasted address from another sign-in is refused" (the code is refused and never sent, tq says the address belongs to an earlier sign-in, asks again and keeps waiting until the time limit), and the no-client refusal reads `tq: No Google client is set up yet. …` in place of `tq: tq has no Google client yet. …`
- origin: the subject-matter expert's demo review of connect-google-calendar, F-01 and a seen-in-passing note (2026-12-14)
- why: the browser path ignores a request with a wrong state and keeps waiting, but the same address pasted ends the connect, most likely from an error tab left open after a timed-out attempt; OAuth only requires the code to be refused (RFC 6749, 10.12); and "tq: tq" names the program twice
- added: 2026-12-14

### B-234 A QA runner directive that writes a file in the scenario's throwaway folder
- kind: tooling
- trigger: the QA pass of the change sync-google-calendar, or when a QA brief needs a client or credentials file, or the change add-qa-file-directive (wave 33 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $4-9, 20-40 min
- origin: QA run R-85
- why: the sign-in scenarios of calendar-connection cannot be QA'd black-box without a fake client file on disk; the behavior tests cover them
- added: 2026-12-14

### B-224 Sync tq's tasks to Google Calendar: the one-way push
- kind: feature
- trigger: the change sync-google-calendar (wave 34 of the grooming plan of 2026-12-14)
- estimate: medium, $23-52, 75-160 min; an ended sign-in (Google's `invalid_grant`, at most 7 days after consent in Testing) is told as "run tq calendar connect again" (the expert's grooming consult, 2026-12-14); the change also takes B-233 (`cli/calendar.py` split first); the sync part of B-215, split at the grooming of 2026-12-14 (answer 3a): `tq calendar sync`, ADR-47 rules 5 to 7 (the calendar tq creates, the listing with showDeleted, the stateless reconcile, the lifecycle results), the settings calendar_event_minutes and calendar_timeout_seconds, and the README's "what is sent" lines; the README must not suggest connect syncs anything; its spec says what a calendar error may put in the trace (`error.message`, `cause`): Google's error text can quote event titles, calendar IDs, URLs with tokens or e-mail addresses, which the trace's privacy promise does not cover today (grooming of 2026-12-14; RK-57)
- origin: grooming of 2026-12-14, split from B-215
- why: the subject-matter expert's consult: two smaller reviews, and the 7-day token expiry in Testing is checked on the user's account between connect and sync
- added: 2026-12-14

### B-233 Split cli/calendar.py: the sign-in wait's terminal side
- kind: code
- trigger: the PROPOSE of the change sync-google-calendar (B-224), or the change sync-google-calendar (wave 34 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $3-7, 15-30 min
- origin: the architecture review of connect-google-calendar, F-05
- why: the module is at about 199 of 200 lines and sync adds a subcommand; the rule that a command module imports only the shared cli modules needs a test change for a `cli/calendar_prompt.py`
- added: 2026-12-14

### B-235 A read-only `tq calendar status`
- kind: feature
- trigger: when sync-google-calendar is proposed, or when the user does not know whether tq is still connected, or the change add-calendar-status (wave 35 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $8-16, 30-60 min; shows connected or not, the calendar's name, and whether Google still accepts the sign-in (one token refresh), sending no task and changing nothing; a nonzero exit when not usable, and a hint when the app is likely in Testing
- origin: the subject-matter expert's demo review of connect-google-calendar, F-02 (2026-12-14)
- why: while the Google app is in Testing status, the sign-in ends every 7 days, and today the only probe is `tq calendar disconnect`, which ends a live sign-in; `gh auth status` and `gcloud auth list` report without changing anything
- added: 2026-12-14

### B-216 Tighten the specs' coverage: the whole-spec review of 2026-12-13
- kind: spec
- trigger: the change tighten-spec-coverage (wave 36 of the grooming plan of 2026-12-14)
- estimate: medium, $10-20, 40-80 min; F-01 scenarios for `+30m`, `+2d`, `in 1 day`, `in 30 minutes`, `in 2 weeks`; F-02 a full month name (`December 15 10:00`); F-03 purge's limit and usage errors before the terminal refusal; F-04 `watch --toast --once`; F-05 task-storage's wait rule extended to a command that creates or upgrades the database (or the task-list and task-purge references reworded); F-06 the installed-file failure requirement moved from program-help to failure-reporting, scenario names kept; F-07 due-expressions' "keep it in a form" reworded as an observable outcome; each new scenario with its Gherkin
- origin: spec review 2026-12-13 (docs/reviews/spec-review/2026-12-13-all.md), F-01 to F-07
- why: the review found SHALL clauses no scenario tests, a reference to a rule that does not exist, one misplaced requirement and one storage-flavoured phrase; the user accepted all seven as one change (answer 4a)
- added: 2026-12-13

### B-228 A test that fails when main's flush before the trace line is removed
- kind: code
- trigger: the change tighten-spec-coverage (wave 36 of the grooming plan of 2026-12-14), or the next change that touches `main` in `src/tq/cli/__init__.py` or the trace's exit statuses, whichever comes first
- estimate: small, $1-3, 10-20 min; one unit test in `tests/product/unit/test_cli.py` whose output stream accepts writes and raises `BrokenPipeError` only on `flush()`, asserting the re-raise and one trace line with `"exit":141` and no `error`; proven by deleting `sys.stdout.flush()` in `main`
- origin: add-agent-logging, code review round 2 F-01 (major test-weakness), sent to the backlog by the user's plain "accept" at G2, 2026-12-14
- why: the current test's stream fails on `write`, so it never reaches the flush that keeps `tq list | head -0` from being traced as exit 0; the behavior is right, only its guard is missing
- added: 2026-12-14

### B-214 The plan test refuses the plan a CLOSE writes when the last planned wave ends
- kind: tooling
- trigger: the change allow-plan-with-no-next (wave 37 of the grooming plan of 2026-12-14), or the next CLOSE that ends the plan's last planned wave, whichever comes first
- estimate: small, $2-5, 10-20 min; `tests/records/unit/test_plan.py` accepts a plan with no `next` or in-progress change when it has no planned row left and its status lines say a grooming is due, with a breaking sample for a plan that has planned rows but no `next`
- origin: the Lead, CLOSE of add-security-architect (2026-12-13)
- why: CLOSE step 5 must mark the last row done and can mark nothing `next` when no planned row is left; `test_the_real_plan_holds_every_open_item_once_and_one_next_change` then fails until the grooming that is due anyway rewrites the plan, so the CLOSE commit leaves the records gate failing for that stretch
- added: 2026-12-13

### B-213 Home-folder paths in the committed review records
- kind: tooling
- trigger: the change keep-home-paths-out-of-reviews (wave 37 of the grooming plan of 2026-12-14), or the next full security review (the retro's step 7), whichever comes first
- estimate: small, $2-5, 10-20 min; replace each home-folder path in `docs/reviews/` (about 12 in the spec-review records) with a path relative to the repository, and add a records test that refuses one
- origin: security-architect, focused review of add-security-architect (2026-12-11), F-07
- why: the repository is public, and a home-folder path names the user's account; new security records are written without one (the skill and the Lead's record step), but older spec-review records still hold them
- added: 2026-12-11

### B-115 Answer the team from the phone: replies to a notice reach the Lead
- kind: tooling
- trigger: parked at the grooming plan of 2026-12-03: the user's request
- estimate: large, $18-35, 60-120 min; a decision on which replies are safe to take remotely (an interview answer, "apply", "accept") and how a reply is authenticated and reaches a waiting or new session, then the receiver on the chosen channel (choose-notification-channel's ADR), with tests on a fake channel
- origin: the user, 2026-12-02, at the PROPOSE interview of choose-notification-channel
- why: the user chose "notify only now; replies as a backlog item": the notices stay one-way in choose-notification-channel and build-notifier, while the channel's ability to carry replies is weighed as a plus; replies touch the user gates (G1, G2), so they need their own safety design: only the user may answer, a reply must name the gate it answers, and an outward-facing step still waits for the user at the terminal
- added: 2026-12-02

### B-116 Switch the phone notices to Pushover if Telegram proves unreliable
- kind: tooling
- trigger: parked at the grooming plan of 2026-12-03: a Telegram notice is seen arriving late (more than about a minute), silently, after the Unrestricted battery setting, or held back on the phone while Telegram Desktop is active (ADR-27, Decision, item 4); the user at the grooming after R-08: the notices reach them
- estimate: medium, $8-16, 25-50 min; a new ADR that supersedes ADR-27's Part A, the sender switched to Pushover's message API (`urllib`, priority 1 so it always sounds), the user key and app token in ADR-27's secret file, healthchecks.io's alerts moved to Pushover or kept on email, and the fake-channel tests carried over
- origin: the user, 2026-12-02, at choose-notification-channel's G2
- why: the user accepted ADR-27 "with a note: let the pushover fallback sit in the backlog, let's have the telegram part and healthchecks.io implemented first and see how well they work"; Pushover scored second (118 of 140 against Telegram's 129), strongest on attention (priority 1 always sounds, priority 2 repeats until acknowledged) but a new install at $4.99 for Android, and the user prefers apps already in use
- added: 2026-12-02

### B-120 One watchdog per session: the notifier acts only on its own session's watchdog
- kind: tooling
- trigger: parked at the grooming plan of 2026-12-03: before the user runs two team sessions at once (no sessions overlapped in R-08's window)
- estimate: medium, $8-15, 30-60 min; `watch` records its session in the state folder (the pid file's second field, or one pid file per session), and the idle hook and `send` look up their own session (`find_session`) and skip or stop only that session's watchdog; ADR-29 rule 3 and its stated limit change with it
- origin: build-notifier, VERIFY (the code reviewer's round 2, F-02, major), accepted by the user at G2 as a stated limit, 2026-12-02
- why: the state folder `~/.local/state/agent-team/` is shared by every Claude Code session; with two team sessions at once, one session's watchdog keeps the other's idle notice silent, and the other's `send` stops the first one's watchdog and pauses the check, so unattended work goes unwatched
- added: 2026-12-02

### B-129 Re-spike and adopt level 2 of the workflow engine when ADR-35's comeback condition holds
- kind: decision
- trigger: ADR-35 rule 4 (a), as its note of 2026-12-09 reads it: a retro after R-09 shows the Lead's share of cost in other changes (`lead-share-other`) above 40% and the Lead's BUILD calls per maker task group at 6 or fewer (counted as ADR-35 rule 4 says); B-129 then runs the S1 re-spike, and its result (b) decides: skills loaded under `claude -p --agent` places the adoption change, otherwise B-129 is parked again with the Claude Code version tested, until (a) holds at a later retro on a newer Claude Code version
- estimate: small, $3-6, 15-30 min; the re-spike and an amendment; the adoption change after it (ADR-35 rule 3, points 1 to 4, and RK-35) is estimated when it is placed
- origin: decide-engine-level-2 (ADR-35), 2026-12-04
- why: the spike of 2026-12-04 (Claude Code 2.1.336) showed hooks fire under `--agent` but the agent's skills do not load and effort comes from the shell; level 2 would save about 2 Lead calls per maker task group (2 to 4% of the Lead's cost per change); ADR-35 keeps it deferred and records the four conditions an adoption must build
- added: 2026-12-04

### B-142 Run the gates on GitHub Actions
- kind: tooling
- trigger: the user's request, or the first outside contribution (pull request) to the public repository, whichever comes first; parked at the grooming of 2026-12-07 after light-lane wave 9 (L-49)
- estimate: small, $5-12, 20-40 min; a workflow that installs uv and the openspec CLI (npm) and runs the gate command on push and pull request; the notebook kernel tests may need jupyter in CI
- origin: the user, 2026-12-07, at publish-on-github's PROPOSE interview
- why: the user chose "not now" for CI when the repository goes public; today the gates run only locally
- added: 2026-12-07

### B-157 Decide which checks travel with the core
- kind: tooling
- trigger: the adopting project's first gate run, or a second project adopts the core, whichever comes first; parked at the grooming of 2026-12-07 (L-49)
- estimate: small, $4-8, 20-40 min; decide which of the map, profile and project-term checks move into the core's tests and port them
- origin: add-team-adoption-skill, PROPOSE, the architect's decision draft F-03 and ADR-41 "Deferred", 2026-12-07
- why: the map, profile and project-term checks live in `tests/shared/` and `tests/support/`, which do not travel, so a copy runs without them (RK-46, ADR-39 rule 10's first item); the team-adoption skill gives defaults for the first copy, and this item makes them a decision
- added: 2026-12-07

### B-158 Prune target files an earlier copy left
- kind: tooling
- trigger: a re-copy leaves a removed core file behind in a target project; parked at the grooming of 2026-12-07 (L-49)
- estimate: small, $2-5, 10-20 min; a listing or an option in the copy command, with its tests
- origin: add-team-adoption-skill, PROPOSE, the architect's decision draft F-03 and ADR-41 "Deferred", 2026-12-07
- why: the copy command never deletes a target file it does not write (ADR-41 rule 4), so a core file removed from the source stays in a project that copied it earlier
- added: 2026-12-07

### B-175 QA scenarios for the other exact-time rules `@clock` can now pin
- kind: tooling
- trigger: parked at the grooming of 2026-12-09: the next QA pass on a change that touches due times, rescheduling or the list's overdue marking
- estimate: small, $1-3, 5-10 min; a QA engineer run (haiku) that writes and runs by ID about three scenarios with `@clock`, inside another change's QA pass
- origin: qa-exact-clock, VERIFY (QA run R-64, observation 3), 2026-12-09
- why: B-134 named three rules; the QA engineer found more that `@clock` can now pin on the installed command: `tq dup "#01" --due today` and its rescheduling twin refused at exactly 09:00 (the refusal `qa/scenarios/73-close-spec-review-findings-4.md` says is not written), and the task-list rule "Due time exactly now marked overdue" (`tq list` at exactly a due time shows `(overdue)`)
- added: 2026-12-09

### B-184 Write the unknown-ID refusals as two Scenario Outlines
- kind: spec
- trigger: parked at CLOSE of review-test-parametrization, 2026-12-09: a change touches ID parsing or adds a command that takes IDs
- estimate: medium, $6-12, 20-40 min; about 13 "unknown ID" scenarios folded into 2 Scenario Outlines (AR-F02), with their Gherkin files and the traceability keys; a spec change, so it goes through PROPOSE
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-6)
- why: about 13 scenarios across the specs say the same refusal for an unknown ID and differ only in the command and the data; two Scenario Outlines would hold them with a row per case
- added: 2026-12-09

### B-185 An ids fitness test for the parametrized tests
- kind: tooling
- trigger: parked at CLOSE of review-test-parametrization, 2026-12-09: a failing test id in a gate log cannot be traced to its row without reading the table
- estimate: small, $3-6, 15-30 min; an AST check over the tests with a frozen allow-list of the parametrizations that lack an explicit id (AR-F05), with its own tests
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-8)
- why: `strict_parametrization_ids` (B-179) catches a duplicate id at collection, but not a row whose id is a poor name; a fitness test keeps the ids readable
- added: 2026-12-09

### B-191 Weigh a complexity cap by the standard definition beside ruff's C901
- kind: tooling
- trigger: parked at G1 of add-code-metrics, 2026-12-10: the first retro whose window holds 10 or more code metrics rows written at CLOSE
- estimate: small, $3-7, 10-25 min; a decision on the cap (radon's definition, its value, tests counted or not) and, if adopted, a check in the gate with its tests; widened by half (little to count)
- origin: add-code-metrics, the tools trial of 2026-12-10
- why: ruff's C901 (cap 8) counts no comprehensions, boolean operators, ternaries or asserts and folds nested functions into their parent, so a function under the cap can have a radon complexity of 27 (`scripts/team/team_lib/lead_measures.py`, `measure_session`); the code metrics' trend shows whether the gap matters
- added: 2026-12-10

### B-197 Let the user set a numeric date order, so `25/11` is read rather than refused
- kind: feature
- trigger: parked at the grooming of 2026-12-11 (answer 4a): the user asks for day-first or month-first date entry, or another feature needs a user settings file first; it would be tq's first user setting, so re-estimate it then
- estimate: medium, $8-16, 30-60 min; a setting for the order (day-first or month-first), its place among tq's settings (an ADR-22 question), the due-expressions requirement "Refuse numeric dates without a four-digit year first" changed to read such dates when the setting is given, the resolved date shown back as `add` and `when` already do, and its specs, tests and README; widened by half (little to count); medium-high when placed: the first user setting (expert, grooming of 2026-12-11)
- origin: subject-matter-expert, spec mode, explain-numeric-date-refusal (2026-12-11), F-02
- why: tq refuses day-first and month-first numeric dates for every user, so a user who always types `25/11` pays for it on every add; Taskwarrior reads typed dates by a date-format setting and dateparser has a date-order setting, while refusing stays the right default (no guessing). Weigh with it the demo check's F-03 (explain-numeric-date-refusal, 2026-12-11): when a refused date has one possible reading (`25/11`, where 25 is no month), show that reading as the suggested rewrite (`nov 25`) instead of the fixed example; it is no guess, but it would bring back a message per case
- added: 2026-12-11

### B-207 Accept the Hungarian year-first date, `2027. 01. 31.`, with its trailing dot and spaces
- kind: feature
- trigger: parked at the grooming plan of 2026-12-11: the user lifts the decision of 2026-12-11 (answer 3a) to refuse the spaced form, a real user or a QA pass types it, or tq gains a date-format setting (B-197); then merged into one change with any open B-208 work, since only the two together read the Korean `2027. 1. 31.`
- estimate: small, $4-9, 15-30 min; the due-expressions requirement "A due expression in no accepted form is refused with the forms listed" changed to read `YYYY. MM. DD.` and `YYYY.MM.DD.` (a user decision, since the grooming of 2026-12-11 chose to refuse both), the reader of year-first dates and the normalizer, with their Gherkin, unit tests, QA scenarios and README line
- origin: subject-matter-expert, spec mode, accept-dotted-year-dates (2026-12-11), F-01
- why: Hungary writes numeric dates as `yyyy. mm. dd.`, with a dot and a space after each part, so the two forms accept-dotted-year-dates refuses are exactly the Hungarian way; they read one way only, like `2027.01.31`; such a user is refused with the general list, which now shows `YYYY.MM.DD HH:MM` but does not say the trailing dot or the spaces were the problem; the Korean form `2027. 1. 31.` (CLDR's short pattern) needs this item and B-208 together, so a grooming weighs them as one (expert, demo mode, accept-dotted-year-dates, F-01)
- added: 2026-12-11

### B-217 No title advice after a due value given as one quoted argument
- kind: feature
- trigger: parked at PROPOSE of refine-due-time-refusal (2026-12-13, interview answer 3a): a user or a QA pass meets the title advice after a quoted due value that the plain-word rule does not catch, such as `--due "fri 5pm dentist"`
- estimate: small, $3-7, 15-30 min; the task-capture requirement "Title advice only when a plain word is left" gains the case of a due expression given as one quoted argument (one `--due` word that holds a space), `add` checks it beside the plain-word test, with its scenario, Gherkin and unit test
- origin: subject-matter-expert, consult mode, refine-due-time-refusal (2026-12-13), F-02
- why: a refused due text that came as one quoted argument cannot hold a misplaced title, since the user quoted it all as the due time, so the advice to put the title first points the wrong way whatever its words; the plain-word rule (refine-due-time-refusal) still gives it for `--due "fri 5pm dentist"`; tq can see the quoting in the words `add` receives
- added: 2026-12-13

### B-218 A partly read refusal names the first word that did not read, with the reason when known
- kind: feature
- trigger: parked at PROPOSE of refine-due-time-refusal (2026-12-13): a QA pass or the user reports a refusal whose broken part was hard to spot, or another change touches the partly read refusal
- estimate: small, $4-9, 15-30 min; the due-expressions error of a partly read due text names the first word that did not read (`'9:5'`), with the reason when one is known (`the minute takes two digits`), with its scenarios, Gherkin, unit tests and QA scenarios
- origin: subject-matter-expert, spec mode, refine-due-time-refusal (2026-12-13), F-03
- why: with the title advice gone after a broken time, the refusal says what did read (`Only '2027-03-05' reads as a due time.`) but not which word failed or why; Todoist highlights the words it read so the user sees where reading stopped
- added: 2026-12-13

### B-219 Title advice for a title whose every word holds a digit, such as `1:1` or `Q4`
- kind: feature
- trigger: parked at VERIFY of refine-due-time-refusal (2026-12-13): a user or a QA pass meets a refusal with no title advice where the leftover words were a title made of digit-bearing words, such as `tq add --due fri 10am 1:1` or `--due fri Q4`, or a later change works on the due-word parsing or the title advice
- estimate: small, $4-9, 15-30 min; a decision on how to tell a digit-bearing title word (`Q4`, `v2`, `2FA`, `1:1`) from the leftovers of a broken time (`T9:5Z`, `9:5pm`), the task-capture requirement "Title advice only when a plain word is left" changed to match, with its scenarios, Gherkin and unit tests; widened by half (the rule is a judgment)
- origin: subject-matter-expert, demo mode, refine-due-time-refusal (2026-12-13), F-01
- why: under the plain-word rule a title whose every word holds a digit gets no advice to put the title first, though the leftover words were the title; the old rule gave the advice there; Todoist keeps every word it does not read as the title
- added: 2026-12-13

### B-221 All-day events for date-only tasks in Google Calendar
- kind: feature
- trigger: the user asks for date-only tasks as all-day events (they chose 09:00 events for now, answer 2a of investigate-google-calendar), after sync-google-calendar
- estimate: medium, $10-20, 30-60 min; tq records that a due value gave no time (a new column, a migration that only adds, ADR-06), the due rules keep it, and the sync sends such a task as an all-day event; its specs, tests and README line
- origin: investigate-google-calendar's interview (2026-12-14, answer 2a chose 09:00 events for now) and ADR-47's Deferred table
- why: Todoist pushes date-only tasks as all-day events when the user opts in; tq stores a date-only due as 09:00 and cannot tell it from an explicit 09:00
- added: 2026-12-14

### B-222 Show Google Calendar events in tq, read-only (direction b)
- kind: feature
- trigger: the user wants their meetings shown in tq beside their tasks (parked at the grooming of 2026-12-14)
- estimate: large, $20-45, 60-120 min; a decision between the narrow read scope `calendar.events.owned.readonly` (a second consent) and the secret iCal address (a bearer URL for the whole calendar, an iCalendar parser with recurrence), the events shown in `tq list` or a command of their own, with specs, tests and a security review
- origin: investigate-google-calendar's interview (2026-12-14, answer 1a left direction b out) and ADR-47's Deferred table
- why: the expert's consult: direction b is a different feature from the push, an agenda in tq rather than tasks in the calendar
- added: 2026-12-14

### B-223 A smoother `tq calendar connect`: opening the browser
- kind: feature
- trigger: the printed link proves awkward to open in use or review, or the user asks for it
- estimate: small, $3-8, 15-30 min; the link opened through `storage/desktop.py` with PowerShell's `Start-Process` (ADR-14 rule 8). Narrowed by connect-google-calendar: the loopback listener, with the paste as its fallback, is built there (ADR-49), so the estimate drops it
- origin: ADR-47's Deferred table (investigate-google-calendar, 2026-12-14); narrowed by ADR-49 (connect-google-calendar, 2026-12-14)
- why: the link is printed and the user opens it by hand; opening it would save one manual step
- added: 2026-12-14

### B-225 Sync the calendar by itself: on a timer or after each command
- kind: feature
- trigger: the user finds their calendar stale because a sync was forgotten (ADR-47 keeps sync manual for now)
- estimate: medium, $10-25, 40-90 min; a scheduler or a hook after each command, and a decision on network calls outside `tq calendar sync` (ADR-47 rule 7)
- origin: the subject-matter expert's consult at the grooming of 2026-12-14
- why: Todoist users expect the calendar to stay current by itself; tq syncs only when `tq calendar sync` runs, so a forgotten sync leaves the calendar stale
- added: 2026-12-14

### B-226 More in the trace for an agent: the usage message and a session label
- kind: feature
- trigger: parked at the grooming of 2026-12-14: an agent troubleshooting tq from the trace (B-220) cannot tell which option a usage error refused, or cannot use its own `TQ_TRACE` path for its session
- estimate: small, $4-9, 15-30 min; two small additions to the `command-trace` capability, each with its scenarios: the usage message on a usage error's `error`, limited to the refused option name or with the typed value removed (never the raw argparse text, which may quote a word typed in place of a command; it needs a way out of `CommandParser.error`), and an optional session label from an environment variable the agent sets; split at the grooming of 2026-12-14: the start line or duration moved to B-231
- origin: the subject-matter expert's spec findings F-03 (in part), F-05 and F-06 on add-agent-logging, 2026-12-14
- why: git's trace2 records all three (the usage error with its message, a start event and `t_abs`, a parent session id); add-agent-logging keeps the first trace small and records a usage error by its kind only
- added: 2026-12-14

### B-227 Easier trace reading: where the trace goes and the IDs a command acted on
- kind: feature
- trigger: parked at the grooming of 2026-12-14: a session cannot find the trace or needs to link an `add` to a later command
- estimate: small, $4-9, 15-30 min; two small additions to the `command-trace` capability, each with its scenarios: tq shows the trace's location (beside the version, or on a failure while tracing), and a successful command's line records the task IDs it created or changed (capped, like the 30 frames); split at the grooming of 2026-12-14: the local offset moved to B-231
- origin: the subject-matter expert's demo findings F-03, F-04 and F-05 on add-agent-logging, 2026-12-14
- why: the demo had to list the state folder to find the trace; the line holds the IDs typed, not those acted on; `ts` is UTC while tq shows local due times (git's trace2 records none of the three, so this is the expert's judgment)
- added: 2026-12-14

### B-232 Reuse a reachable tq calendar on a first connect
- kind: feature
- trigger: parked at the grooming of 2026-12-14: comes back when a user meets a duplicate "tq" calendar after sync-google-calendar ships
- estimate: small, $4-9, 20-40 min; keep the calendar ID where it survives a damaged credentials file and try it first on a connect, else say an older "tq" calendar may still exist and should be deleted in Google
- origin: the subject-matter expert's spec pass of connect-google-calendar, 2026-12-14; restated at the grooming of 2026-12-14 on the expert's consult
- why: listing calendars needs a scope wider than `calendar.app.created` (Google's calendarList.list), so a lookup by name is out; the in-scope fix is to keep the calendar ID where it survives a damaged credentials file and try it first, else say an older "tq" calendar may still exist and should be deleted in Google; setting up again after a damaged or deleted credentials file creates a second "tq" calendar beside the old one, which before sync is empty and after sync keeps stale task titles
- added: 2026-12-14

## Done

### B-215 Connect tq to Google Calendar: connect and disconnect
- kind: feature
- trigger: the change connect-google-calendar (wave 30 of the grooming plan of 2026-12-14), after investigate-google-calendar's ADR-47
- estimate: medium, $15-35, 60-120 min; split at the grooming of 2026-12-14 (answer 3a; its single-change estimate of $35-75 ran past the largest change in the estimates record, $39.44); the sync is B-224, and this item writes its failure details into B-220's trace. Re-estimated at the end of investigate-google-calendar on the spike's facts (the stateless reconcile works: a deleted event's ID stays taken and an update to `confirmed` brings it back); a new capability spec, two commands with OAuth and HTTPS, and ADR-47's security rules. Scope (ADR-47): `tq calendar connect` and `disconnect`, which create the calendar tq uses and leave it empty; the push, the reconcile, the lifecycle results (add and dup add an event, a reschedule moves it, `--due none`, done and rm remove it, undo and restore bring it back, purge removes nothing more) and the `sync` command are B-224; the credentials file in the data folder with ADR-47 rule 4's checks (`O_NOFOLLOW`, `fstat`, revoke before delete); ADR-47's list for connect-google-calendar: the consequence lines in ADR-22 and ADR-10, the rules files, the fitness tests (no network module on the `watch --once` path, urllib in one module, the boundary list), the autouse fixture that refuses non-loopback connections, RK-21 and RK-01, the README setup section (a project name of more than four letters, the free-trial billing prompt, External not Internal, Testing or In production, not sharing the data folder whole); the deny rules for `**/google-calendar.json` on Read and Edit and a Bash deny (the user's answer 6a, widened by the security review's F-02); not two-way sync, recurrence, reminders on events, a calendar choice, all-day events (B-221), showing calendar events in tq (B-222) or a smoother connect (B-223); its spec says what a calendar error may put in the trace (`error.message`, `cause`): Google's error text can quote event titles, calendar IDs, URLs with tokens or e-mail addresses, which the trace's privacy promise does not cover today (grooming of 2026-12-14; RK-57)
- origin: subject-matter-expert, grooming consult (2026-12-13)
- why: B-166's feature part, split off so the investigation's decisions come first
- added: 2026-12-13
- closed: change connect-google-calendar
- commits: db841869e166bf524d92d0160f7fae1c34252ea4
- date: 2026-12-14

### B-230 QA verifies the fix of D-14 (a dash-led word traced as an option name)
- kind: code
- trigger: the next QA run, or the change connect-google-calendar (wave 30 of the grooming plan of 2026-12-14), whichever comes first
- estimate: small, $1-2, 2-5 min; QA-269 and QA-270 in the next QA run's pack, on the committed fix (332e788)
- origin: add-agent-logging CLOSE, 2026-12-14: D-14 was fixed in the working tree and passes its scenarios in R-84, but no QA run has seen the commit
- why: a defect counts as verified only when a QA run passes its scenario on the committed fix (the QA format)
- added: 2026-12-14
- closed: change connect-google-calendar
- commits: db841869e166bf524d92d0160f7fae1c34252ea4
- date: 2026-12-14

### B-220 Agent-friendly logging: traces and error details an AI agent can read to troubleshoot tq
- kind: feature
- trigger: the change add-agent-logging (wave 29 of the grooming plan of 2026-12-14)
- estimate: medium, $12-20, 45-75 min; narrowed at the grooming of 2026-12-14 (the user's answer 2a, the subject-matter expert's consult): an opt-in debug switch and an opt-in JSON-lines trace file (each command's outcome, an error's kind and details), an ADR on its location, format and privacy rule (no secret, token, code, verifier or request body; no task titles by default; ADR-47 rule 4), a second environment variable for the test fixtures to pin if the file lives under XDG_STATE_HOME; not rotation, an always-on mode or stable error codes
- origin: the user, 2026-12-14, during the PROPOSE of investigate-google-calendar
- why: the user's words: "add agent friendly logging to tq in order to have traces and error messages available to AI agents for troubleshooting"; today tq shows a user error as one line on standard error and leaves nothing behind, so an agent can only rerun the command to see what happened; placed before the calendar work (answer 1a) because ADR-47 turns every Google failure into one line, so the HTTP status and Google's reason are lost, and those failures often do not repeat on a rerun (the expert's consult of 2026-12-14)
- added: 2026-12-14
- closed: change 2026-12-14-add-agent-logging
- commits: 332e788973c332254d4a367939f64cf8682449e4
- date: 2026-12-14

### B-166 Investigate a Google Calendar integration and decide its direction
- kind: feature
- trigger: the change investigate-google-calendar (wave 28 of the grooming plan of 2026-12-13); the parked condition is fulfilled: the user asked to prioritize it at the grooming of 2026-12-13
- estimate: medium, $18-35, 70-130 min; re-estimated at PROPOSE of investigate-google-calendar for the setup spike and the two Google secret shapes the gates had to learn first (was $12-25, 40-80 min); an investigation with no specs: the `subject-matter-expert`, the `stack-evaluator` (Google Calendar API, OAuth 2.0 with a loopback redirect and PKCE on the standard library, token storage, WSL's loopback), the `solution-architect` for the ADR (first network access and first secret against ADR-01) and the `security-architect`'s focused review at PROPOSE (network access, a secret, maybe a dependency); it ends with the ADR and the user's choices: the direction (a: push tasks to a tq-owned Google calendar, one way; b: show calendar events in tq, e.g. from the private iCal address with no OAuth; c: two-way sync), whether date-only tasks (shown at 09:00) are pushed, and whether the user accepts creating their own Google Cloud OAuth client (a client left in Testing loses its refresh token after 7 days)
- origin: the user, 2026-12-08, during the unattended run of wave 12 (L-70)
- why: the user's words: "investigate and implement integration of tq with my google calendar, use SME, stack researcher, solution architect, UX reviewer to approach this piece of work"; it would be the product's first network access and first secret, so it needs a decision record (ADR-01 keeps the runtime to the standard library); split at the grooming of 2026-12-13 on the subject-matter-expert's advice (answer 1a); the feature is B-215
- added: 2026-12-08
- closed: change investigate-google-calendar
- commits: e73ec0f18d1e2ffab88f2645d184a46c6e7a911b
- date: 2026-12-14

### B-211 The title hint after a refused due text that was one quoted word
- kind: code
- trigger: the change refine-due-time-refusal (wave 27 of the grooming plan of 2026-12-13), or the next change to the due-text hints in `cli` or to `longest_valid_prefix`, or a QA pass or a user meets the hint on a quoted due value, whichever comes first
- estimate: small, $3-7, 15-30 min; the hint "Only '<prefix>' reads as a due time. If the rest is your title, put the title first, or write -- after the due time." is left out when the rest of the refused due text reads as a broken date or time (digits, `:` or `.`), e.g. `"2027-03-05 9:5"` or `"2027-03-05 9.05"`, and kept for `--due "tomorrow 9am call dentist"`; only `add` gives the hint; with its scenario, Gherkin and unit test
- origin: subject-matter-expert, demo mode, accept-one-digit-date-parts (2026-12-11), seen in passing
- why: `tq add demo --due "2027-03-05 9:5"` is refused and then told that the rest may be a title, though the user quoted the whole value as the due time; the hint points the wrong way; older than accept-one-digit-date-parts; the user chose the rule "the rest reads as a broken date or time" at the grooming of 2026-12-13 (answer 3a)
- added: 2026-12-11
- closed: change refine-due-time-refusal
- commits: c8c0ca8e796bae01838406cadc671345f71ec0e9
- date: 2026-12-13

### B-210 Say which parts of a due time may drop a leading zero, and keep refusing `9:5`
- kind: feature
- trigger: the change refine-due-time-refusal (wave 27 of the grooming plan of 2026-12-13)
- estimate: small, $3-7, 15-30 min; the due-expressions scenario "The accepted forms say leading zeros are optional" and the error's forms text say leading zeros are optional in the month, the day and the hour only, matching the README's "A minute always takes two digits"; its Gherkin, unit test and QA scenario
- origin: subject-matter-expert, demo mode, accept-one-digit-date-parts (2026-12-11), F-02
- why: the forms list now says "leading zeros optional" right after `HH:MM`, and Taskwarrior's `n` date-format letter takes a minute of one or two digits, so a user may type `9:5`; no standard needs it (ISO 8601 and RFC 3339 use two digits) and `9:5` could be misread as 9:50, so tq refuses it today; the user chose at the grooming of 2026-12-13 (answer 2a) to keep refusing a one-digit minute (ISO 8601 and RFC 3339 use two digits; `9:5` may be meant as 9:50) and to narrow the wording instead
- added: 2026-12-11
- closed: change refine-due-time-refusal
- commits: c8c0ca8e796bae01838406cadc671345f71ec0e9
- date: 2026-12-13

### B-172 Add a security architect who enforces a secure development lifecycle
- kind: tooling
- trigger: the change add-security-architect (wave 26 of the grooming plan of 2026-12-11), at the latest before B-166 (the product's first network access and first secret) or B-142 (outside contributions through CI) is proposed, whichever comes first
- estimate: large, $20-40, 55-110 min; a new checker agent (`security-architect`) and its skill (the standards and lists it works from, threat modeling, how it reports through findings-format), the review ritual in the process skill with its trigger, a security review record and its test, the first review of the whole project, each written evals first with skill-authoring; comparable B-156 (a new agent and a new ritual). Each review then costs its own run, to be measured at the first one
- origin: the user, 2026-12-09
- why: the user's words: a security architect "whose responsibility would be to regularly review the state of security and privacy on the project, find the vulnerabilities and advise on their fixes, work with different security and privacy standards and best practices as well as well known lists of vulnerabilities, perform exercises to find potential security glitches in the code, data, agent's rituals and definitions, etc. the primary intent is to enforce secure SDLC and harden the product in the process of development and delivery". Today security is one line of the code reviewer's checklist (`review-checklist`), and no one reviews the data (the real database, file permissions, what the records and the public repository expose) or the team itself (agent definitions, hooks, skills, prompts that read untrusted text). Open at PROPOSE: which standards and lists it works from (for example OWASP ASVS and Top 10, the OWASP Top 10 for LLM applications, CWE Top 25, NIST SSDF, a privacy method such as LINDDUN); the cadence (every N archives, before a change that adds a network, secret or dependency, or both) and how it relates to the retro and to B-156's performance review; what an exercise is (a threat model, an abuse-case session, a red-team pass on the agents' prompts and hooks) and what it may run safely (never the real database); whether it may block a change at G2 or only advises; its tier; whether a dependency or secret scanner joins the gates
- added: 2026-12-09
- closed: change 2026-12-13-add-security-architect
- commits: 297df978792caa883f9598024deb783a74053036
- date: 2026-12-13

### B-200 The test engineer names the wrong result each assertion rules out
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next test-weakness finding of major severity against the test lane, whichever comes first
- estimate: small, $3-6, 10-15 min; `.claude/agents/test-engineer.md` step 2 (a third kind that passes by design; `rules out <wrong result>` per test; rewritten tests list each old case), its denied-commands table row for the `rtk` form and a `Not run` report line
- origin: retro R-12 performance review, test-engineer F-01 (major) and F-02
- why: three major test-weakness findings in 3 of the window's 10 changes (place-show-and-watch-scenarios F-01: the running-watch check ran at 08:59, before any task was due; add-code-metrics F-03: `logical`, `mi_mean`, `mi_min` and the complexity mean could not fail; review-test-parametrization F-01: the pilot dropped the only empty-spec case), each found by the code review and a Lead-run mutation pass, none by the red check; the subject's self-evaluation reads none of them as its own
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-201 The devops engineer's denied forms, who confirms red, and the size limit
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next devops run that hits a denied form or the size-limit test, whichever comes first
- estimate: small, $3-6, 10-20 min; `.claude/agents/devops-engineer.md` table rows and step 1 (made to agree with `tdd-red-green`), the 200-line limit stated in `docs/team/profile.md`
- origin: retro R-12 performance review, devops-engineer F-01, F-02, F-04
- why: in the two long add-code-metrics runs about 9 calls went to denied forms (a heredoc edit, a semicolon, `uv run python -m`, `rtk recall`) and 3 to searches outside the repository; step 1 says to confirm red but in 3 of 3 sampled runs no test ran before the first edit, because `tdd-red-green` says the Lead confirms red; the 200-line limit (`MAX_MODULE_LINES`) is stated nowhere a maker reads, and one run failed the size-limit test, which cost 3 calls and a gate rerun
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-202 The QA engineer reads a failing new scenario back, and reads a pinned message against its input
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next QA run that edits a scenario it just wrote more than once, whichever comes first
- estimate: small, $2-5, 5-10 min; `.claude/agents/qa-engineer.md` step 4
- origin: retro R-12 performance review, qa-engineer F-01, F-02
- why: in abf719b350739b00d a Write left a stray closing-tag line, the runner failed QA-245 six times and the agent made three blind edits before reading the file (about 17 calls, 1.3 of the run's 3.4 min); QA-240 pinned the `25/11` refusal, untrue for that input, and only the code review's F-05 caught it, which took a whole change (explain-numeric-date-refusal)
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-203 The code reviewer's profile read, and assertions that tell neighbours apart
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next weak-assertion finding found outside a change review, whichever comes first
- estimate: small, $2-5, 5-15 min; `.claude/agents/code-reviewer.md:22` and `.claude/skills/review-checklist/SKILL.md` Tests
- origin: retro R-12 performance review, code-reviewer F-01, F-02
- why: none of 3 sampled runs read `docs/team/profile.md`, which the agent file lists first (no loss here, the project instructions repeat its reviewer line); guard tests checked only that a denial mentions "gates", so a wrong-lane reason passed all 3,830 tests (CR-A-F01, major), found by a dedicated test audit and not by the checklist question "Can each new assertion fail?"
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-204 Four checker and drafter lines from R-12
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next run of any of the four whose report shows the same gap, whichever comes first
- estimate: small, $3-7, 10-20 min; the spec reviewer's delta reading steps (`.claude/agents/spec-reviewer.md`), "a message is true for every input that reaches it" (`cli-ux-heuristics`), a step a guard hook denies as an unfollowable step (`prompt-audit`), the drafter's search tools and record reads (`.claude/agents/drafter.md`)
- origin: retro R-12 performance review, spec-reviewer F-01, ux-reviewer F-01, prompt-auditor F-01, drafter F-01
- why: the delta review aec5a48c43a780f18 read four touched main specs in full (about 74k characters) and none of the other 11; the `25/11` refusal, untrue for that input, entered the product on 2026-12-02 and stayed until a code review; the choose-what-to-start audit opened no guard script and B-188 stopped the first picked run at its first archive; the drafter made no Grep or Glob call in two runs, had four denied Bash searches in one, and read a 135,890-byte record file whole after grepping its rows
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-205 The Lead's edits, timers, process findings and small acceptance reports
- kind: tooling
- trigger: the change apply-retro-12-proposals (wave 25 of the grooming plan of 2026-12-11), or the next session with a shell-edit failure, a timer longer than its box, or a process finding seen a second time, whichever comes first
- estimate: small, $4-9, 15-30 min; `change-lifecycle` `SKILL.md` (L-20's reason, queued edits kept as old/new pairs, ticks with Edit), `accept.md` (every process finding takes a class; the Lead may write a small report's sections, checking each count), `agents.md` (a timer is the role's box, one per distinct box, stopped with TaskStop), and `team-retro` step 1's gathering (test-weakness findings counted against the maker whose tests they name)
- origin: retro R-12 performance review, lead F-01 to F-04, and the test-engineer compare's "Seen in passing"
- why: session 62deaec2 had 0 Edit calls in 156 and about 20 shell edits, one patch stopping partway (call 102); box timers of 1200 s and 900 s for 10-minute boxes, and 36 of the window's 42 stale timers in one session that stopped them by pattern kill; the `rtk` conflict was recorded as a process finding with no class and recurred in raise-python-floor x3; the Lead's own acceptance report for add-code-metrics had wrong counts; the gathering's "Makers: no findings" leaves out the test-weakness findings that the acceptance reports hold against the test lane
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-212 A G1 notice in a picked run holds BUILD until the user's "apply"
- kind: tooling
- trigger: the change apply-retro-12-proposals (it edits the Lead's lifecycle lines, B-205), or the next picked run whose Lead sends a G1 notice, whichever comes first
- estimate: small, $2-5, 10-20 min; either one line in `change-lifecycle` (`propose.md` step 7: in a picked run the Lead sends no G1 notice) or the phase guard's record step skipping the `g1` mark while the session's run is set, with a test
- origin: the Lead, accept-one-digit-date-parts (2026-12-11), a process finding
- why: in the run chosen on 2026-12-11 the Lead sent a `G1: accept-one-digit-date-parts` notice after passing G1 under L-73; the guard recorded a G1 and held the test engineer until the user typed "apply", so the unattended run stopped once for the user
- added: 2026-12-11
- closed: change 2026-12-11-apply-retro-12-proposals
- commits: 3824dc286148f01bdf3ba6e6dbd5b2c22126e2c5
- date: 2026-12-11

### B-209 Classify a call with `rtk` after `uv run` by the command it wraps
- kind: tooling
- trigger: the change classify-wrapped-calls (wave 24 of the grooming plan of 2026-12-11), or the next retro (its measures read the Lead's call kinds), or the next change to `scripts/team/team_lib/kinds.py`, whichever comes first
- estimate: small, $2-5, 10-20 min; `_simple_commands` in `scripts/team/team_lib/kinds.py` also drops an `rtk` or `rtk bypass` right after `uv run`, as `without_rtk` in `scripts/guard_shell.py` does, with a unit test per kind rule that meets it (pytest, ruff)
- origin: the Lead, accept-rtk-prefix (2026-12-11), from a probe of the `rtk` hook
- why: the hook writes `uv run pytest ...` as `uv run rtk pytest ...` and `uv run ruff ...` as `uv run rtk ruff ...`; `_WRAPPER` drops only a leading `rtk`, so these calls miss the pytest and ruff kinds in the Lead's call measures and the cost split's labels (there is no ruff kind rule, so a wrapped ruff call stays without a kind, as an unwrapped one does)
- added: 2026-12-11
- closed: dropped: done in the light lane as classify-wrapped-calls, not through an OpenSpec change; its fix is the commit below
- commits: e38c1951139ca1ab3408868d4cfd9120a6206f03
- date: 2026-12-11

### B-208 Accept a one-digit month and day in year-first numeric dates, `2027.1.31`, `2027-1-31`, `2027/1/31`
- kind: feature
- trigger: the change accept-one-digit-date-parts (wave 23 of the grooming plan of 2026-12-11), or a refusal of such a date shows up in QA or in use, or B-207 is taken up (both widen the same reader), whichever comes first
- estimate: small, $5-12, 20-35 min; the due-expressions requirements on year-first dates changed to allow one or two digits for the month and day with each of the three separators, the reader of year-first dates, with their Gherkin, unit tests, QA scenarios and README line
- origin: subject-matter-expert, spec mode, accept-dotted-year-dates (2026-12-11), F-02
- why: the casual dotted form in China, Korea and Mongolia leaves out leading zeros, so `2027.1.31` is how those writers most often type the date accept-dotted-year-dates now accepts; a year-first date reads one way only whatever its digits, and the due times already accept a one-digit hour; the Korean form `2027. 1. 31.` needs this item and B-207 together (expert, demo mode, accept-dotted-year-dates, F-01)
- added: 2026-12-11
- closed: change 2026-12-11-accept-one-digit-date-parts
- commits: 8c4898403afc0bfabff22fbc1261c6de8923b7e2
- date: 2026-12-11

### B-206 Time a resumed agent run by its working stretches, not from its first call to its last
- kind: tooling
- trigger: the change time-resumed-runs (wave 22 of the grooming plan of 2026-12-11), or the next retro whose overrun table holds a resumed run, whichever comes first
- estimate: small, $3-7, 15-25 min; the agent times harvest (`scripts/team/agent_costs.py` and its library) and its tests
- origin: retro R-12 outlier review
- why: the drafter's 55.78-minute overrun on R-11's day was a resumed run with about 44 minutes of waiting between briefs (gather.md); the time-box KPI counts the wait as work
- added: 2026-12-11
- closed: dropped: done in the light lane as time-resumed-runs, not through an OpenSpec change; its fix is the commit below
- commits: 5d6462492746fdb0a1583a4a24da1977ce3d54c1
- date: 2026-12-11

### B-199 Let the lane guards accept a leading `rtk` on a command they already allow
- kind: tooling
- trigger: the change accept-rtk-prefix (wave 22 of the grooming plan of 2026-12-11), or the next maker, QA or drafter run whose own check the Lead must run because the rewritten command was denied, whichever comes first
- estimate: small, $3-8, 10-20 min; the maker guard (`scripts/guard_makers.py`, matching by leading words) and the QA check (`scripts/claude_guard.py`, `_check_qa_bash`) strip one leading `rtk` before matching, as `scripts/team/team_lib/kinds.py` `_WRAPPER` does; `rtk` subcommands such as `recall` stay denied; a test per lane for an allowed prefixed form and a refused one
- origin: retro R-12 performance review, test-engineer F-03, devops-engineer F-03, qa-engineer F-03, lead F-05 and the Lead's self-evaluation
- why: a hook rewrites a maker's pytest or ruff command with an `rtk` prefix and the lane hook then denies the rewritten form: five maker or drafter runs in three changes (red-accepts-passing-only, place-show-and-watch-scenarios, raise-python-floor x3) could not run their own checks and the Lead ran them; the QA engineer's allowed read-only commands failed the same way in about 8 calls over 2 of 3 sampled runs; `scripts/guard_makers.py` matches by leading words (lines 88-97) and `scripts/claude_guard.py` has no `rtk` case. It widens what a guard accepts, so it waits for the user's go-ahead (L-02). The user gave the go-ahead at the grooming of 2026-12-11.
- added: 2026-12-11
- closed: dropped: done in the light lane as accept-rtk-prefix, not through an OpenSpec change; its fix is the commit below, built for all three guards (makers, QA, drafter), an `rtk` or `rtk bypass` at the start or right after `uv run` (the hook writes `uv run rtk pytest`), with the search check hardened against ripgrep's and fd's options that run a program
- commits: 53bfeab566cc0042ec115e38623464f60b90bb9d
- date: 2026-12-11

### B-198 Accept a year-first date written with dots, `2027.01.31`
- kind: feature
- trigger: the change accept-dotted-year-dates (wave 21 of the grooming plan of 2026-12-11), or a user or a QA pass meets the general refusal after typing a year-first date with dots, or B-197 is groomed (both touch the numeric date rules), whichever comes first
- estimate: small, $3-7, 15-30 min; `YYYY.MM.DD` read as `YYYY-MM-DD` beside the `-` and `/` forms, the due-expressions requirement "Additional numeric date and separator forms" and "A due expression in no accepted form is refused" (its `2027.01.31` sentence and scenario) changed, with their Gherkin, unit tests, QA scenarios and README line
- origin: subject-matter-expert, demo mode, explain-numeric-date-refusal (2026-12-11), F-02 (and F-01, the surprise it answers)
- why: the refusal of `03.04.2026` now says a numeric date must start with a four-digit year; a user who follows it with dots, as many European users write dates, gets the general list of accepted forms instead, which does not say the separator was the problem; a date that starts with a four-digit year reads one way only, so accepting dots brings back no guessing (`2027/01/31` is already accepted). The user chose at the grooming of 2026-12-11 to accept it (a trailing dot and the spaced form `2027. 01. 31.` stay refused); the change replaces the scenario 'Year-first date with dots is in no accepted form'.
- added: 2026-12-11
- closed: change accept-dotted-year-dates
- commits: 7324647245be0b2001b9375465cdd604ffbc849f
- date: 2026-12-11

### B-190 Check the scripts on the Python floor the project names
- kind: tooling
- trigger: the change raise-python-floor (wave 20 of the grooming plan of 2026-12-10), or the next fix whose code behaves differently on Python 3.11 and the gate's Python, whichever comes first
- estimate: small, $2-4, 10-15 min; the user chose at the grooming of 2026-12-10 to raise the floor: `requires-python = ">=3.13"`, mypy's `python_version = "3.13"`, a dated line in ADR-22, and the README's install line if it names a Python; comparables B-171's review round
- origin: red-accepts-passing-only (B-171), code-reviewer F-01, 2026-12-10
- why: `requires-python = ">=3.11"` (ADR-22) and mypy checks against 3.11, but every gate runs on the `.venv`'s 3.13; B-171's first fix (`nargs="*"`) passed the full gate and broke `flow.py red` on 3.11 (argparse's bpo-15112: ids after an option rejected), found only by review and a run on 3.11.18
- added: 2026-12-10
- closed: dropped: done in the light lane as raise-python-floor, not through an OpenSpec change; its fix is the commit below
- commits: ef5def8f7832f5ce9329d8e47c7f9f415b3b59b7
- date: 2026-12-11

### B-178 Take the light lane's VERIFY work off the Lead
- kind: tooling
- trigger: the change offload-light-lane-verify (wave 19 of the grooming plan of 2026-12-09)
- estimate: small, $4-8, 10-20 min; the light lane's code review mutations run on VERIFY's sonnet worktree runner (offload-verify-checks, B-161) and its fix rounds go to the lane's maker in one run, written into the light-lane rule of the process skill with a prompt audit; comparables offload-verify-checks and add-root-cause-method
- origin: retro R-11, 2026-12-09
- why: the Lead's share in other changes has never met its 40% target; at R-11 the light-lane fixes spent most of the Lead's cost in VERIFY (write-qa-log-heading 104 calls, $4.61 of its $5.85 session; settle-guard-prompt-words 78 calls, $3.79; split-lead-share-kpi 55 calls, $3.03), and the ledger shows no mutation-runner run for them: the light lane skips VERIFY's phase file, so the Lead ran the reviewer's mutations and the fix rounds in its own context
- added: 2026-12-09
- closed: change 2026-12-11-offload-light-lane-verify
- commits: 094d7a9d9ec7833aa318e7ab71d8226ec00b6519
- date: 2026-12-11

### B-167 tdd-red-green: a short method for finding a defect's cause when it is not plain
- kind: tooling
- trigger: the change add-root-cause-method (wave 19 of the grooming plan of 2026-12-09)
- estimate: small, $5-10, 5-10 min; one section of a skill and a prompt audit; comparables check-skill-standard ($6.84, 14 min), offload-verify-checks ($11.33, 8 min) and tune-team-skills ($15.18, 8 min), corrected by x0.66 and x0.50; includes B-168's edit to `exploratory-testing`, which costs the same range
- origin: research-debugging-skill, 2026-12-08
- why: no team file gives a method for finding a defect's cause (research.md, Comparison: ideas 3, 5, 6 and 8 nowhere, and idea 2's no-fix-before-cause half); add to `tdd-red-green` a short section "When the cause is not plain", a clause each: if no reliable red can be built, stop and report; no fix before a run confirms the cause; 3 to 5 hypotheses that can be proved false, each probe tied to a prediction, one change at a time; tagged probes removed after the fix; `git bisect run` for a regression (125 skips) and halving the test set for a polluting test; after the fix, run the original reproduction again and record the confirmed cause in the commit; after 3 failed fixes, stop and report instead of a fourth (ideas from Pocock's `diagnosing-bugs` and superpowers' `systematic-debugging`, both MIT). A whole debugging skill was not proposed (research.md, rank 3): reconsider it when a retro finds a defect fix that took more than 3 attempts; merged from B-168 (exploratory-testing: shrink a repro by halves, and report how often a flaky one fails): `exploratory-testing`'s Reproduce minimally shrinks a repro by hand (research.md, Comparison, idea 4), and idea 1 is only partly there ("Run it twice"): nothing says how to report a repro that fails in only some runs; add: drop half the input or steps and keep the half that still fails, and report such a repro with how often it failed in how many runs (ideas from Zeller's delta debugging, paraphrased, and Pocock's feedback loop, MIT)
- added: 2026-12-08
- closed: change 2026-12-11-add-root-cause-method
- commits: 510b4ab4f6dd46cb17cd5cb7af92ddc4cf51197f
- date: 2026-12-11

### B-194 Give the ID form's unknown-ID scenario the requirement that states it
- kind: spec
- trigger: the change place-show-and-watch-scenarios (wave 19 of the grooming plan of 2026-12-10), or the next change that modifies task-show's "Show tasks by ID" or "An unknown ID in the task ID form is named without leading zeros" for another reason, whichever comes first
- estimate: small, $2-5, 10-20 min; OpenSpec refuses a MODIFIED block that drops a scenario, so the move needs "Show tasks by ID" REMOVED and ADDED again, or its text to name the unknown-ID refusal within the 500 characters of `--strict`; with the Gherkin comment in `task_show.feature`
- origin: spec-review 2026-12-10 (`docs/reviews/spec-review/2026-12-10-regroup-spec-requirements.md`), F-03
- why: "Unknown ID refused by the ID form" sits under "Show tasks by ID", whose text says nothing of unknown IDs, while "An unknown ID in the task ID form is named without leading zeros" owns that message; task-rescheduling's pointer "as task-show says" so has two places to land, and an edit to one can drift from the other
- added: 2026-12-10
- closed: change 2026-12-11-place-show-and-watch-scenarios
- commits: b142683064261e21a6a8c9ec891479f72629eb4d
- date: 2026-12-11

### B-195 A scenario for a running `tq watch` whose reader goes away
- kind: spec
- trigger: the change place-show-and-watch-scenarios (wave 19 of the grooming plan of 2026-12-10), or the next change that touches `watch`'s loop or its output, whichever comes first
- estimate: small, $3-7, 15-30 min; a scenario under task-reminders' "A watch cut off by a closed pipe has counted its reminders" with its Gherkin and test; the loop notices a closed pipe only at its next write, so the scenario must say when (a second reminder, or the next check's output), checked against tq first
- origin: spec-review 2026-12-10 (`docs/reviews/spec-review/2026-12-10-regroup-spec-requirements.md`), F-06
- why: the requirement covers `watch`, but its one scenario runs `tq watch --once`; a user who pipes the running `tq watch` into `head` and quits it meets a path no scenario checks
- added: 2026-12-10
- closed: change 2026-12-11-place-show-and-watch-scenarios
- commits: b142683064261e21a6a8c9ec891479f72629eb4d
- date: 2026-12-11

### B-196 Say why a numeric date like `25/11` is refused, without calling it ambiguous
- kind: spec
- trigger: the change explain-numeric-date-refusal (wave 19 of the grooming plan of 2026-12-10), or the next change that touches due-expressions' refusals or their messages, whichever comes first
- estimate: small, $3-7, 15-30 min; a new error text in due-expressions' "Reject ambiguous numeric dates" (and its name), its four scenarios and their Gherkin, the message at `src/tq/domain/due/dates.py`, the QA scenarios QA-024 and QA-240, and the README line; one message for every case, stating the rule (the expert's consult at the grooming of 2026-12-10), with an example no refused input can be read as, for example `tq: '25/11': a numeric date needs its year first. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.` (today's `2026-04-03 or apr 3` reads as one guess at `3/4`); the UX reviewer sets the final wording
- origin: code review of clarify-spec-wording (2026-12-10), F-05
- why: tq refuses every numeric date that does not start with a four-digit year, but its error says the date "could be day-month or month-day", which is untrue for `25/11` (25 is no month); the README now says such dates are refused even where only one order makes sense
- added: 2026-12-10
- closed: change 2026-12-11-explain-numeric-date-refusal
- commits: 53facc5b7b89c7a560e3d5282fd34807f7c953b8
- date: 2026-12-11

### B-189 Make the notebook-runner kernel tests survive a parallel full gate
- kind: tooling
- trigger: the change fix-notebook-kernel-flake (wave 20 of the grooming plan of 2026-12-10), or the next full gate that fails on a `test_run_notebooks*` test with "Kernel died before replying to kernel_info", whichever comes first
- estimate: small, $2-5, 15-30 min; find why a kernel start dies under `--numprocesses=auto` (a start timeout, a shared runtime folder or port), then fix the test harness or the runner's start; comparables the earlier kernel-test fixes in the estimates record
- origin: VERIFY of add-performance-review, 2026-12-09 (the Lead's gate runs)
- why: `tests/team/unit/test_run_notebooks_stderr.py::test_a_stderr_output_is_named_with_its_first_line` and a `test_run_notebooks` kernel test each failed once in a full parallel gate run ("cannot start the kernel: Kernel died before replying to kernel_info") and passed alone and on the rerun; a flaky gate costs a rerun and hides a real failure. Seen again on 2026-12-10 (guard-accepts-picked-run's first full gate): `test_run_notebooks_options.py`'s `test_no_name_runs_every_notebook_of_the_folder_in_sorted_order` and `test_a_relative_records_folder_reaches_the_kernel_as_an_absolute_path`, the same message; the next two full gates passed, so its trigger has fired and the next grooming places it. Seen again on 2026-12-10 (kpis-missing-change-hint's `--changed` gate, pytest 317 s against about 30 s): `test_run_notebooks_stderr.py`'s `test_the_font_cache_message_is_dropped_and_not_a_failure` and `test_the_summary_counts_the_failed_notebooks_and_the_exit_is_one`, a new message, "cannot start the kernel: Kernel didn't respond in 300 seconds" (a start that hung the whole kernel timeout); the next full gate passed. Seen again on 2026-12-10 (regroup-spec-requirements' `fixes` gate): every test passed, but coverage missed `scripts/team/team_lib/review_counts.py:86` (a change with no `acceptance.md`), a line only the team-analytics notebook's kernel run reaches; the next plain gate passed at 100%. A unit test for that branch would end the gate's dependence on the kernel's coverage. Seen again on 2026-12-10 (the grooming's gate after clarify-spec-wording): the same `review_counts.py:86` miss, 99.98%; the rerun passed at 100%.
- added: 2026-12-09
- closed: dropped: done in the light lane as fix-notebook-kernel-flake, not through an OpenSpec change; its fix is the commit below (no single cause proven; the kernel tests take turns under an fcntl lock in the system temp folder, at no measurable gate cost; a unit test now reaches review_counts.py:86)
- commits: ecc88826c21fe7cecac866aa0b7310bf9a6ad8af
- date: 2026-12-11

### B-183 Tidy the due-time tests
- kind: tooling
- trigger: the change tidy-due-tests (wave 20 of the grooming plan of 2026-12-09)
- estimate: small, $2-5, 10-20 min; about 25 lines and 3 to 11 cases fewer
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-5)
- why: CR-C-F04, F05, F07 and F08; CR-C-F06 and AR-F07 only with their mutations
- added: 2026-12-09
- closed: dropped: done in the light lane as tidy-due-tests, not through an OpenSpec change; its fix is the commit below (16 cases fewer: the due error tables merged with exact messages, 8 am/pm rows dropped with their mutations, and AR-F07's shut-folder e2e test cut from 8 runs to 3; the (watch, data folder shut) row stays, the only e2e row a missing search-permission check in `paths.py` fails)
- commits: 415208b549a7953fdaf8069db454b30a224641bd
- date: 2026-12-11

### B-182 Tidy the records tests with one broken-sample helper
- kind: tooling
- trigger: the change tidy-records-tests (wave 20 of the grooming plan of 2026-12-09)
- estimate: small, $3-6, 10-20 min; about 25 lines fewer
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-4)
- why: CR-B-F05 to F07 and AR-F04's `broken()` helper in `tests/support/samples.py`, which fails a row whose replacement did not change the sample
- added: 2026-12-09
- closed: dropped: done in the light lane as tidy-records-tests, not through an OpenSpec change; its fix is the commit below (the structure-map and plan tables merged with no drops, the no-next-change test asserting the whole list, `broken(good, old, new)` shared by the records tables; `test_configuration_copies.py` keeps its dict-editing `broken`)
- commits: 08fc09e299aabc04684206c0a28fb0eb3a35c81d
- date: 2026-12-11

### B-181 Merge Gherkin step functions that have equal bodies
- kind: tooling
- trigger: the change merge-equal-steps (wave 20 of the grooming plan of 2026-12-09)
- estimate: small, $3-6, 10-20 min; about 50 lines fewer, 47 step functions to about 20
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-3)
- why: AR-F03: Gherkin step functions with equal bodies share one function with stacked decorators, every step text kept
- added: 2026-12-09
- closed: dropped: done in the light lane as merge-equal-steps, not through an OpenSpec change; its fix is the commit below (16 of the 20 groups merged, 297 step functions to 274; the other four groups differ in a value and stay apart: the empty-input steps, the past and usage status steps, the escape steps of `done` and `list`, and the not-a-database and busy steps, so a later suite review need not count them again)
- commits: fba7e491fecc0546af15fea71a816465f4f0f120
- date: 2026-12-11

### B-180 Tidy the team-times tests
- kind: tooling
- trigger: the change tidy-team-times-tests (wave 20 of the grooming plan of 2026-12-09)
- estimate: small, $4-8, 15-25 min; about 165 lines fewer
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-2)
- why: CR-C-F01 (move 25 `kind_of` rows to `test_kinds.py`, drop 43), CR-C-F02 and F03 helpers
- added: 2026-12-09
- closed: dropped: done in the light lane as tidy-team-times-tests, not through an OpenSpec change; its fix is the commit below (the `kind_of` rows moved to `test_kinds.py` or dropped with their mutations, the team-times setup shared, a separator row added)
- commits: 9a6efba4bdde29a84612972f2f173cd42a229780
- date: 2026-12-11

### B-193 Clarify six spec wordings of the 2026-12-10 spec review
- kind: spec
- trigger: the change clarify-spec-wording (wave 19, right after regroup-spec-requirements)
- estimate: small, $5-12, 20-40 min; check each against tq's behavior on a throwaway data directory first; F-01 (`25/11` and the day/month rule) and F-02 (`feb 29` without a year) may add a due-expressions scenario each, F-05 a `list --bin` lock scenario, each with its Gherkin and test; F-06 to F-08 are wording only (task-rescheduling, task-purge)
- origin: spec-review 2026-12-10 (`docs/reviews/spec-review/2026-12-10-all.md`), F-01, F-02, F-05, F-06, F-07 and F-08, accepted by the user
- why: a test engineer could write a test from these wordings that disagrees with the code, or none at all
- added: 2026-12-10
- closed: change 2026-12-10-clarify-spec-wording
- commits: 04ef225ca3e0ca22674ca2341084bd1705313fe5
- date: 2026-12-10

### B-170 Give each spec requirement one home: the unknown-ID message, the upgrade guarantees, the closed pipe
- kind: spec
- trigger: the change regroup-spec-requirements (wave 19 of the grooming plan of 2026-12-09)
- estimate: small, $4-9, 10-20 min; B-132 goes in the same change; requirements moved with their scenarios, their Gherkin feature files and the traceability keys, no behavior change
- origin: spec-review 2026-12-08 (`docs/reviews/spec-review/2026-12-08-all.md`), F-09, F-10 and F-11, all accepted by the user
- why: F-09: rescheduling and task-show both define the unknown-ID refusal of `tq <ID>... --due`, so a change to one must be made twice; one requirement should own it and the other point to it. F-10: the upgrade guarantees sit in task-completion ("Tasks from before completion and removal existed stay active") and task-priority ("Existing data survives the upgrade"); task-storage is their natural home. F-11: failure-reporting does five jobs; "A closed output pipe ends quietly" belongs in program-help next to the interrupt requirement, which also shortens failure-reporting's Purpose (B-132 moves the rest)
- added: 2026-12-08
- closed: change 2026-12-10-regroup-spec-requirements
- commits: dce8aef868e872fb6710a00ee6b3e11ee723be67
- date: 2026-12-10

### B-132 Move the pipe, time-zone and configuration-file rules out of failure-reporting
- kind: spec
- trigger: the change regroup-spec-requirements (wave 19 of the grooming plan of 2026-12-09), or the user asks, whichever comes first
- estimate: small, $4-9, 10-20 min; with B-170; three requirements moved with their scenarios, their Gherkin feature files and the traceability keys, no behavior change
- origin: spec-review 2026-12-04 (`docs/reviews/spec-review/2026-12-04-all.md`), F-13 (minor, cohesion) deferred by the user
- why: failure-reporting holds the closed-pipe rule, the unknown time zone and the damaged configuration file besides storage failures; move "A closed output pipe ends quietly" and "A damaged configuration file is reported in one line" to program-help and "An unknown time zone is reported" to due-expressions
- added: 2026-12-04
- closed: change 2026-12-10-regroup-spec-requirements
- commits: dce8aef868e872fb6710a00ee6b3e11ee723be67
- date: 2026-12-10

### B-192 Give three split rules of the 2026-12-10 spec review one home: `-h` in task-show, the SHALL of `watch --once`, the signal exits
- kind: spec
- trigger: the change regroup-spec-requirements (wave 19), with B-170 and B-132
- estimate: small, $1-2, 5-10 min; added to regroup-spec-requirements: task-show points to program-help for `--help` and `-h`; task-reminders' "One quick check for a shell prompt" states that `watch --once` creates nothing; the closed pipe (141) moves beside the interrupt (130), which B-170 already plans
- origin: spec-review 2026-12-10 (`docs/reviews/spec-review/2026-12-10-all.md`), F-03, F-04 and F-09, accepted by the user
- why: a reader of one spec alone takes these rules the wrong way or cannot find their SHALL
- added: 2026-12-10
- closed: change 2026-12-10-regroup-spec-requirements
- commits: dce8aef868e872fb6710a00ee6b3e11ee723be67
- date: 2026-12-10

### B-186 Compute standard code metrics regularly with standard analysis tools
- kind: tooling
- trigger: the change add-code-metrics (wave 18 of the grooming plan of 2026-12-09)
- estimate: medium, $8-16, 25-50 min; the `stack-evaluator` picks the tools (for example radon or lizard for size and cyclomatic complexity, maintainability index; coverage.py's own totals), added as dev dependencies; a metrics script in the scripts lane that writes one dated row per run to a record under `records/team/` (lines of code, files, functions, complexity mean and maximum, branch coverage, per area: `src/`, `scripts/`, `tests/`), with its tests; a ritual cadence (at each retro, like the suite times) and its place in the retro's figures; comparables print-retro-figures and the suite-times script
- origin: the user, 2026-12-09, during the run charge-own-session-share then tidy-guard-tests
- why: the user asked to "regularly compute standard code metrics (LOC, complexity, number of files, % of coverage, etc.) using standard code analysis/metric computation tools", so growth and complexity show as trends rather than one-off reads
- added: 2026-12-09
- closed: change 2026-12-10-add-code-metrics
- commits: f7a665213796d5d3953090cd1fa4003c2ed119e8
- date: 2026-12-10

### B-187 `kpis`: say when a session never names the change, and test the plural unpriced suffix
- kind: tooling
- trigger: the change kpis-missing-change-hint (wave 17 of the grooming plan of 2026-12-09)
- estimate: small, $2-4, 10-20 min; `kpis` adds a hint to its `Lead:` line when the session's transcript holds no row of the change (a misspelled name, or a resumed G2 session that never names it), now a silent `$0.00`; one test of the `<n> phase rows with an unpriced response` wording (two unpriced phases of one change need G1 or red-check markers in the fixture); comparables this fix's own rounds
- origin: charge-own-session-share's audits (prompt-auditor, seen in passing; devops-engineer, a gap in another lane)
- why: the naming rule (`change-lifecycle`, Starting a change, Notices) makes a session that never names its change rare, but when it happens the change's actual cost reads $0 with no warning; and a mutation of the plural wording survives
- added: 2026-12-09
- closed: dropped: done in the light lane as kpis-missing-change-hint, not through an OpenSpec change; its fix is the commit below (the `Lead:` line says when the session never names the change; the plural unpriced note has its test)
- commits: 51db9e2505261c7a0ae5826ec35962f3f6080f25
- date: 2026-12-10

### B-176 The watch end-to-end test timed out once under a slow parallel run
- kind: code
- trigger: the change fix-watch-e2e-timeout (wave 17 of the grooming plan of 2026-12-09), or a second time this test fails in a gate run, whichever comes first
- estimate: small, $3-6, 10-20 min; read the test's waits and give the stop step the same margin as the start line, or a clear wait on the process; comparables fix-kernel-test-timeouts and fix-racy-review-diff-test
- origin: choose-what-to-start, VERIFY, 2026-12-09
- why: in one full gate run of choose-what-to-start (pytest took 46 s against the usual 33 s), `tests/product/e2e/test_watch_e2e.py::test_watch_says_how_to_stop_and_ends_with_status_0_on_ctrl_c` failed with `subprocess.TimeoutExpired` after 20 seconds, waiting for the installed `tq watch` to end after its start line; the change touched no product code, the test passed alone (5 passed in 1.21 s) and the next full gate passed (6217 passed); a test that fails under load makes a gate fail for no code reason (RK-17)
- added: 2026-12-09
- closed: dropped: done in the light lane as fix-watch-e2e-timeout, not through an OpenSpec change; its fix is the commit below (the stop wait gets the 60 s hang guard of every other end-to-end wait on `tq`; the review found nothing in `watch`'s Ctrl-C path that holds the process up)
- commits: 20745dd2277c2c37ff3a797134f7d6bcfa057dba
- date: 2026-12-10

### B-174 A failing QA scenario run by ID shows what differed
- kind: tooling
- trigger: the change show-qa-fail-diff (wave 17 of the grooming plan of 2026-12-09)
- estimate: small, $3-6, 10-20 min; the runner prints, for a failed scenario, the command, the expected and actual lines and the exit status (or the path of a log holding them), with its runner tests; `qa/README.md` says what a FAIL prints; comparables B-159 and B-160 (light-lane fixes)
- origin: qa-exact-clock, VERIFY (QA run R-64, observation 1, rough), 2026-12-09
- why: run by ID, a failing scenario prints only the summary (`3 scenarios: 2 passed, 0 known, 1 failed`), so the QA engineer replayed it with `--explore` to see what differed; the README does not say what a FAIL prints
- added: 2026-12-09
- closed: dropped: done in the light lane as show-qa-fail-diff, not through an OpenSpec change; its fix is the commit below (a FAIL on a command's output shows that stream's expected and actual lines and the exit status; the README says what a FAIL prints). The "only the summary" premise did not hold: a FAIL already printed its first difference on one line
- commits: 4eadbe4bfc7c49103f927d0d2fff129366abff53
- date: 2026-12-10

### B-171 Let the red task take only tests that pass by design
- kind: tooling
- trigger: the change red-accepts-passing-only (wave 17 of the grooming plan of 2026-12-09), or the next change whose tests all pass on the current code (a spec change for behavior that already works), whichever comes first
- estimate: small, $2-4, 10-20 min; a light-lane fix: a failing test, then `flow.py red` accepts a run whose ids are all `--passing` (the positional ids become optional when `--passing` gives at least one); comparables B-159 and B-160
- origin: close-spec-review-findings-4, BUILD step 2, 2026-12-08
- why: every test of close-spec-review-findings-4 passes on the current code by design, so `flow.py red ... @FILE` with only `--passing=` lines stopped at argparse (`the following arguments are required: ids`); the Lead ran the fingerprint check and the tests by hand instead, outside the workflow task's record
- added: 2026-12-08
- closed: dropped: done in the light lane as red-accepts-passing-only, not through an OpenSpec change; its fix is the commit below (the red ids are `parse_known_args` leftovers, so a run of `--passing` ids alone is accepted on Python 3.11 too; a run with no id at all is a usage error)
- commits: 053abfbb11d91380270cc556994b0aa7f434075b
- date: 2026-12-10

### B-188 Let the phase guard accept a picked run's change on the Lead's L-73 acceptance
- kind: tooling
- trigger: the change guard-accepts-picked-run (wave 17 of the grooming plan of 2026-12-09), or the next picked run that ends in a change, whichever comes first
- estimate: small, $2-5, 10-25 min; light lane (the guard scripts are the Lead's lane)
- origin: CLOSE of tidy-guard-tests, 2026-12-09
- why: the run rules and the guard disagree, so an unattended run cannot finish without the user. `scripts/guard_phase.py` opens CLOSE only on the user's own "accept" typed in the session (`guard_phase_record.py`), so a picked run (L-73), whose Lead accepts each change, stops at its first archive; it stopped tidy-guard-tests' CLOSE on 2026-12-09 until the user typed "accept". Let the guard open CLOSE when the change's acceptance.md ends with "Accepted by the Lead under L-73." and the session runs a picked run (or have the run's start record it), with a test for each
- added: 2026-12-09
- closed: dropped: done in the light lane as guard-accepts-picked-run, not through an OpenSpec change; its fix is the commit below (after a `Start` notice, a reply of two or more numbers alone picks a run, and in a run the phase guard opens CLOSE on the report's last line "Accepted by the Lead under L-73."; ADR-42 note of 2026-12-10)
- commits: 4ef6017a49c92686341523038d4221858b7e1c47
- date: 2026-12-10

### B-156 Add a performance review of every agent and skill, with a performance reviewer agent
- kind: tooling
- trigger: the change add-performance-review (wave 16 of the grooming plan of 2026-12-09)
- estimate: large, $20-40, 55-110 min; a new checker agent (`performance-reviewer`) and its skill, a self-evaluation brief every agent answers, the review record and its test, the cycle in the process skill, each written evals first with skill-authoring; comparables add-team-kpis and lessons-into-skills, raised for a new agent and a new ritual, and again on 2026-12-09 for the trajectory evaluation (a script that condenses a run's transcript, with its tests). Each review cycle then costs its own runs (one reviewer and one self-evaluation per agent and for the Lead), to be measured at the first cycle
- origin: add-skill-authoring-skill, VERIFY, the user's request, 2026-12-07
- why: the agents and skills must improve in cycles from evidence of how they perform: their gaps, strong and weak sides. A new `performance-reviewer` agent reviews every agent, the Lead included, and every skill systematically, about every 10 changes per agent. Each review has two sides: the reviewer evaluates the agent and its skills from the records, and the agent evaluates its own performance and its skills; the two evaluations are then compared and judged. Both rest on objective evidence over the period: the run and cost records, the mistakes and escapes, the findings against its work, the gaps found. The result is proposed changes: to the agent's definition or its skills, a new skill, or the scripts it runs. It is tied to the team's KPIs (`docs/team/kpis.md`): an agent may own some KPIs, and its review weighs how those KPIs moved over its period (the user, restating the request the same day). The review also evaluates each agent's trajectories, the session transcripts of its runs (the steps, tool calls and reasoning that led to its results), to uncover how it reasons and comes to its results, so that glitches and inefficiencies in those trajectories (wrong turns, detours, repeated or wasted calls, missed shortcuts) are found and addressed (the user, 2026-12-09). Open at PROPOSE: which trajectories are read (every run of the period or a sample per agent) and by what (a script that condenses a transcript first, so the reviewer does not read whole transcripts);  which agent owns which KPI, and whether new per-agent KPIs are needed; how it relates to the retro (`team-retro` already reviews each agent's runs, findings and escapes every 8 archives) and to B-151 (skill costs at the retro); who judges the two evaluations (the Lead, or a third run); how the Lead, which is the main session, is reviewed and answers; the period per agent when agents run at different rates; the reviewer's tier
- added: 2026-12-07
- closed: change 2026-12-09-add-performance-review
- commits: 3e2f40dd92665e3cad5b1653b28524e41104212b
- date: 2026-12-09

### B-179 Assert the whole guard decision in the guard tests and add the data-driven test rule
- kind: tooling
- trigger: the change tidy-guard-tests (wave 15 of the grooming plan of 2026-12-09)
- estimate: small, $5-11, 15-35 min; about 95 lines and 35 cases fewer
- origin: review-test-parametrization (docs/reviews/test-suite/2026-12-09.md, P-1 and P-7)
- why: P-1: assert the whole guard Decision through an `assert_denied(mode, command)` helper (fixes CR-A-F01, major: a wrong-lane reason passes every test; mutation `scripts/claude_guard.py:85` survived 3,830 tests), repair or drop the 12 rows denied for the wrong reason (CR-A-F02), CR-A-F03, F07-F10; P-1b and P-1c declined. With it, P-7: a "Data-driven tests" bullet in `.claude/rules/testing.md` from the appendix's two rule texts, with the narrow ids reading the user accepted at G2 (a row of one short string or number needs no explicit id; every other row carries one), and `strict_parametrization_ids = true` in pytest's options
- added: 2026-12-09
- closed: change 2026-12-09-tidy-guard-tests
- commits: c8d225795228aa9850d376f3e2f420b11b8698d3
- date: 2026-12-09

### B-177 Charge each change only its own part of a shared Lead session
- kind: tooling
- trigger: the change charge-own-session-share (wave 14 of the grooming plan of 2026-12-09), or before the first picked run of several changes (L-73), whichever comes first
- estimate: small, $3-6, 10-20 min; the change's actual Lead cost and its Lead's share taken from `measures`' per-phase rows of that change (its PROPOSE to CLOSE) instead of the whole session, where `report --run` and the estimates record and the KPIs read it; comparables print-retro-figures and split-lead-share-kpi
- origin: retro R-11, 2026-12-09
- why: wave 12's four changes ran in one Lead session (f5ebfe23, $18.09) and each change's actual took the whole session: offload-verify-checks $11.33, tune-team-skills $15.18, research-debugging-skill $18.09 against estimates of $4-9, with Lead shares of 87-92%; the newest window's cost KPI fell to 38% and the team Lead-share KPI to 83% largely from this; a picked run of several changes (L-73) runs them all in one session, so every run would repeat it
- added: 2026-12-09
- closed: dropped: done in the light lane as charge-own-session-share, not through an OpenSpec change; its fix is the commit below (`kpis` charges a change its own part of the session, from its rows of the per-phase split, and says so on a `Lead:` line; the whole session when the transcript is gone; the Lead names the change with the watchdog's description)
- commits: 2cf7f36c2f3654c83b1ac1c688ec5084edac8f0f
- date: 2026-12-09

### B-165 Review the tests for parametrization: fewer tests to maintain through data-driven tests
- kind: tooling
- trigger: the change review-test-parametrization (wave 17 of the grooming plan of 2026-12-09)
- estimate: medium, $7-17, 10-20 min; a review only (findings and a proposal, like review-test-suite), with the `solution-architect`, the `code-reviewer` and the `stack-evaluator` over about 200 test files; comparables review-test-suite ($22.03, 35 min) and research-team-skills ($9.98, 18 min), widened for three reviewers, then corrected by x0.66 and x0.50 (the estimates record's `Correction` line); the rewrite it proposes is a later change with its own estimate
- origin: the user, 2026-12-08, during the unattended run of wave 12 (L-70)
- why: the user's words: "review the tests to determine whether and how it is possible to reduce the number of tests (code) to maintain by more actively using test parametrization and esp. data driven tests (e.g. if you have three tests mostly different in terms of against of which specific data test the same functionality, we should prefer to replace them with one test parametrized with three data rows). use solution architect and code reviewer to do this review, but also use stack evaluator to check for best practices on the internet"; for example, `tests/records/unit/test_spec_review_records.py` holds many tests that each break one field of a sample and expect one problem line, which one parametrized test with a row per case could hold
- added: 2026-12-08
- closed: change 2026-12-09-review-test-parametrization
- commits: 2722b05809dc7a18966794431c4c2e06259ae52e
- date: 2026-12-09

### B-163 Assess the mutation runs: a dedicated agent or a cheaper model
- kind: tooling
- trigger: parked at the grooming of 2026-12-08: retro R-11, from the mutation runs offload-verify-checks (B-161) starts
- estimate: small, $2-5, 10-20 min; a look at the runs' cost, minutes and results at the retro, and an agent file or a model line if the runs call for one
- origin: the interview before the unattended run of wave 12, the user's words, 2026-12-08 (L-70)
- why: offload-verify-checks moves VERIFY's mutation checks to a general-purpose agent on sonnet in an isolated worktree, with no agent file of its own; the user: "based on the actual executions later on assess the need to introduce an agent or move the model down"
- added: 2026-12-08
- closed: dropped: settled at retro R-11: the mutation runner stays a sonnet general-purpose run with no agent file and no model change (the user's answer 2a at the grooming of 2026-12-09; 4 runs, $0.67, 20 of 20 mutations caught); no work in this repository
- date: 2026-12-09

### B-173 A bare "start" offers a choice of what to start next
- kind: tooling
- trigger: the change choose-what-to-start (wave 14 of the grooming plan of 2026-12-09)
- estimate: small, $4-8, 10-20 min; an edit to the lifecycle's Starting a change (and the INTAKE step that takes the plan's `next` row), written evals first with skill-authoring, a prompt audit, and the page or question it shows; comparables improve-user-interviews and check-skill-standard
- origin: the user, 2026-12-09, during qa-exact-clock's VERIFY
- why: the user's words: "if I prompt like start <name of the next item> start work on it just like now, but if I prompt simply start or start next or similar, provide me with a multi-choice page to select, what to start next (one or more items), the items on the page must be sorted as in plan, with the default set to the next item in the plan, and the items must hold name, description, estimates to support my selection". So "start <change-name>" keeps today's behavior; a bare "start", "start next" or the like shows a multiple-choice list of the plan's changes not done, in the plan's order, the plan's `next` row chosen by default, each with its name, what it gives, size, cost and time. Choosing more than one starts an unattended run of those changes in the plan's order, whose questions are all asked in the first interview (L-53). Open at PROPOSE: what the "page" is (the question tool's multiple choice, which shows at most 4 options, or an artifact page, or numbered chat text as Asking the user allows when options need more than a label, L-71); whether parked items appear; how the choice of several items is recorded in the plan
- added: 2026-12-09
- closed: change 2026-12-09-choose-what-to-start
- commits: d4aae82c3eedc88d2c5da8290d12c9e0f7c3b5ef
- date: 2026-12-09

### B-134 The QA runner sets the clock to an exact instant
- kind: tooling
- trigger: the change qa-exact-clock (wave 14 of the grooming plan of 2026-12-08)
- estimate: small, $3-5, 10-20 min; an absolute clock directive (for example `@clock 2026-11-24 09:00`) beside `@advance N` in the fake-clock shim and `qa/README.md`, with its runner tests; a devops-engineer fix like speed-up-qa's shim (ADR-28)
- origin: close-spec-review-findings-2, VERIFY (QA run R-46, observation 1, medium), 2026-12-04
- why: `@advance N` only moves forward from the real time, so the QA engineer could not pin `today` refused at exactly 09:00, `midnight` read at 08:00, or `watch --once` at exactly a due time on the installed command; those rules are covered by the behavior tests only
- added: 2026-12-04
- closed: change qa-exact-clock
- commits: 958d3a1f7cea9d8347f673243ae769fe7298fc4d
- date: 2026-12-09

### B-160 Have the workflow write the QA run log's heading, not the QA engineer
- kind: tooling
- trigger: the change write-qa-log-heading (wave 13 of the grooming plan of 2026-12-08), or the next QA run-log heading that fails the run-log check, or the next change that edits the QA workflow tasks (`flow.py` `qa-start` and `qa-end`) or that check, whichever comes first
- estimate: small, $2-4, 10-20 min; a light-lane fix: a failing test, then the workflow writes (or checks before the report) the run's heading line; comparables B-159 and check-skill-standard
- origin: retro R-10, 2026-12-08
- why: the QA engineer's run-log heading broke the run-log check in three changes in a row (R-52 in close-spec-review-findings-3, R-55 in add-team-adoption-skill, R-56 in split-change-lifecycle): free text after `commit:`. Each time a later gate run caught it and the Lead fixed it. A heading the workflow writes cannot drift
- added: 2026-12-08
- closed: dropped: done in the light lane as write-qa-log-heading, not through an OpenSpec change; its fix is the commit below (`flow.py qa-start` writes the heading with `qa_run.py --log-heading`, `qa-end` checks the log with `--check-log`, which also fails on a heading without a `- scope:` line; the regex and check moved to `scripts/qa_lib/run_log.py`)
- commits: 396b6747f68dc213b79af38db5357b338d46bcae
- date: 2026-12-09

### B-159 Settle whose words the phase guard's prompt hook reads, and which subagent calls it counts
- kind: tooling
- trigger: the change settle-guard-prompt-words (wave 13 of the grooming plan of 2026-12-08), or the next change that edits the phase guard, or the next retro, whichever comes first
- estimate: small, $2-4, 10-20 min; a check of the hook payloads, then a fix with its tests
- origin: split-change-lifecycle, CLOSE, 2026-12-08
- why: in that change's session, a subagent's report that quoted the lift words reached the guard's prompt hook as if the user wrote it and lifted the guard (before the fix that reads the words only at the start of a prompt); the same path could carry "accept". Hypotheses H1 (whether a subagent's tool calls count as the Lead's session) and H2 (whether a resumed session keeps its id) are still open; and the user's "fix the three findings then accept" was not counted as an "accept", since only a first word "accept" is; and in check-skill-standard's session, a verify task run chained after other commands in one shell call was not recorded by the guard, so G2 stayed held until a standalone rerun (2026-12-08)
- added: 2026-12-08
- closed: dropped: done in the light lane as settle-guard-prompt-words, not through an OpenSpec change; its fix is the commit below ("accept" and "apply" count anywhere in a prompt but in a question or after a negation, the user's choice; harness messages starting with "<" record nothing; a subagent's call (agent_id) records nothing, H1 settled; a verify task's shell variables expand; H2 stays open, failing toward a false denial; ADR-42 rule 4 note)
- commits: e2f708a88c3022f406e82b73ec99a0cb34c27544
- date: 2026-12-09

### B-162 Measure the Lead's share of cost per kind of change: 70% for team improvements, 40% for the rest
- kind: tooling
- trigger: the change split-lead-share-kpi (wave 13 of the grooming plan of 2026-12-08), before retro R-11 at the latest
- estimate: small, $4-8, 15-30 min; a light-lane fix: a kind per change (team improvement, or product and other) where the KPI reads its changes, the lead-share KPI's measure and target split in two in the KPI record (`docs/team/kpis.md`), `scripts/team/team_lib/kpi_measure.py` and `kpi_lines.py` and the analytics notebook showing both rows, with tests; comparable print-retro-figures (about $10.6 with the Lead's part)
- origin: the grooming after retro R-10, the user's request, 2026-12-08
- why: the user: "change KPI for Lead percentage to account for changes where the Lead has put up the major affort by necessity (e.g. team improvements) - so for such let's say the KPI is 70%, for the rest is 40% (e.g. product or other changes where agents play major roles and proper delegation is a must)". One target of at most 50% mixes changes whose work only the Lead may do (skill, agent and team-record edits outside every maker's lane; R-10: VERIFY held about 36% of the Lead's cost in wave 12's skill changes) with changes where makers do the work and delegation must hold. Open at the fix: where a change's kind is recorded (a column of the estimates record, or the kind of its backlog items) and how a change of both kinds counts
- added: 2026-12-08
- closed: dropped: done in the light lane as split-lead-share-kpi, not through an OpenSpec change; its fix is the commit below (a Kind per change, `team` or `other`, in the plan and the estimates record, backfilled; the lead-share KPI split into lead-share-team <= 70% and lead-share-other <= 40%, measured per change; ADR-35 rule 4 (a) reads lead-share-other)
- commits: fcd9210832eb78590498366afe7fd58b9205ad3e
- date: 2026-12-09

### B-164 Better interviews and questions for the user: brief in, examples, follow-ups, readable options
- kind: tooling
- trigger: the change improve-user-interviews (wave 13 of the grooming plan of 2026-12-08)
- estimate: small, $5-10, 5-15 min; an edit to the interview step of `change-lifecycle` (PROPOSE step 2) and to every other place the Lead asks the user (gates, grooming brief, escalations), with its prompt audit; the readability part may be a theme setting the user picks, not a team file
- origin: the user, 2026-12-08, during the unattended run of wave 12 (L-70)
- why: the user's words: "improve quality of the interviews and separate questions for me - 1. when you are asking about a specific backlog item, risk, adr, etc. provide a short summary of it and the context (brief me in) to remind me about the subject of the interview or a question instead of relying purely on my own memory, 2. when applicable, provide quick examples along with the options you propose for my choice (e.g. description of the choice, which you do, includes or followed by a specific example of the input or output or how it will work etc.), 3. when you see deeper clarification could be of use to you, don't hesitate to make a multi turn interview (e.g. like decision tree or extra questions), and finally, the text of descriptions of the options is too dark, too blured (I have [an eye condition]), try to make them more readable (color-wise)"; the question tool shows each option's description in a dim colour that the team cannot set; the fix may put what matters in the question and the option labels (shown in full colour) and offer the user a higher-contrast Claude Code theme (`/theme`)
- added: 2026-12-08
- closed: change 2026-12-09-improve-user-interviews
- commits: 6299365138c8d3139ea8b6306da65ca10d3cab53
- date: 2026-12-09

### B-169 Close the whole-spec review's findings of 2026-12-08: scenarios for behavior that already works
- kind: spec
- trigger: the change close-spec-review-findings-4 (wave 13 of the grooming plan of 2026-12-08)
- estimate: medium, $7-12, 10-25 min; F-01 to F-08 and F-12 (nine findings: three major, six minor), about a dozen new scenarios and their tests, and the ID notation unified in six requirements; comparables close-spec-review-findings ($13.62), close-spec-review-findings-2 ($12.69) and close-spec-review-findings-3, corrected by x0.66 and x0.50
- origin: spec-review 2026-12-08 (`docs/reviews/spec-review/2026-12-08-all.md`), F-01 to F-08 and F-12, all accepted by the user
- why: probes showed `tq` already behaves well in F-01 to F-03, so the change specifies current behavior. F-01: the task ID form has no scenario for an ID of 4400 digits (past the runtime's limit for reading a number from text), alone or with `--due`; F-02: `dup` has no clause or scenario for ID 0, leading zeros, a 20-digit or a 4400-digit ID; F-03: nothing says what the error ends with when a due time is followed by other words in rescheduling and `dup` (title advice or none, as `when` settles it); F-04: `dup` has no scenario for a repeated `--due` or for the ID written as a number in its example; F-05: purge's usage errors and `Nothing erased.` are quoted without their full line and prefix; F-06: rescheduling's example of a time does not say whether a repeated ID shows once; F-07: purge's scenarios do not check that an unknown ID or an empty bin answers without waiting for the write lock; F-08: no scenario checks that titles line up when one show command prints tasks of different states; F-12: the ID notation is written `"#3"` in `dup` and show but `#3` in the other four requirements
- added: 2026-12-08
- closed: change 2026-12-09-close-spec-review-findings-4
- commits: 796ea018f137998814874f400365c13b1c755264
- date: 2026-12-09

### B-168 exploratory-testing: shrink a repro by halves, and report how often a flaky one fails
- kind: tooling
- trigger: the next grooming places it (research-debugging-skill's proposal, rank 2); one change with B-167 is cheaper
- estimate: small, $5-10, 5-10 min; same comparables and correction as B-167; one change with B-167 costs the same range
- origin: research-debugging-skill, 2026-12-08
- why: `exploratory-testing`'s Reproduce minimally shrinks a repro by hand (research.md, Comparison, idea 4), and idea 1 is only partly there ("Run it twice"): nothing says how to report a repro that fails in only some runs; add: drop half the input or steps and keep the half that still fails, and report such a repro with how often it failed in how many runs (ideas from Zeller's delta debugging, paraphrased, and Pocock's feedback loop, MIT)
- added: 2026-12-08
- closed: dropped: merged into B-167 at grooming; no work in this repository
- date: 2026-12-08

### B-153 Research a debugging skill for finding a defect's root cause
- kind: tooling
- trigger: the change research-debugging-skill (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $4-8, 15-30 min; one research area, compared with research-team-skills ($9.98 for two)
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: the fast lane fixes defects and `build-and-environment` covers environment trouble, but nothing covers finding a code defect's root cause (reproduce, narrow, hypothesis, confirm); superpowers publishes a systematic-debugging skill (MIT); research-team-skills did not survey this task, so research it before adopting anything
- added: 2026-12-07
- closed: change 2026-12-08-research-debugging-skill
- commits: 09c8582ff13ccaed95583317ce9543b9787490ed
- date: 2026-12-08

### B-150 tdd-red-green: a test never replaces the code's own internals
- kind: tooling
- trigger: the change tune-team-skills (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $3-6, 15-30 min; one skill edit with its prompt audit
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 5 (research.md, Proposal): the project's rules say which outside inputs a test pins but not that a test goes through the public interface and never replaces the code's own internals; Matt Pocock's tdd skill (MIT) makes it a rule
- added: 2026-12-07
- closed: change 2026-12-08-tune-team-skills
- commits: 9aa1b1c8a121426c3c66043c80b71f6b532545a6
- date: 2026-12-08

### B-151 team-retro step 5: record each skill's context cost and the skills never used
- kind: tooling
- trigger: the change tune-team-skills (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $2-4, 10-20 min; one skill edit with its prompt audit
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 6 (research.md, Proposal): every listed skill costs context on every turn (Claude Code skills docs); step 5 counts lines, but no record shows which skills go unused; the user runs `/skill-doctor` and the retro records each skill's context cost and the skills never invoked, as evidence for pruning
- added: 2026-12-07
- closed: change 2026-12-08-tune-team-skills
- commits: 9aa1b1c8a121426c3c66043c80b71f6b532545a6
- date: 2026-12-08

### B-152 exploratory-testing: add the SFDPOT heuristic
- kind: tooling
- trigger: the change tune-team-skills (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $2-4, 10-20 min; one skill edit with its prompt audit
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 7 (research.md, Proposal): testland's exploratory-testing (MIT) gives a heuristic the project skill lacks (structure, function, data, platform, operations, time); add it to "Heuristics for corner cases" and keep the haiku QA engineer's named-gaps limit (L-52)
- added: 2026-12-07
- closed: change 2026-12-08-tune-team-skills
- commits: 9aa1b1c8a121426c3c66043c80b71f6b532545a6
- date: 2026-12-08

### B-161 Take VERIFY's mutation checks and the fix drafts of skill text off the Lead
- kind: tooling
- trigger: the change offload-verify-checks (wave 12 of the grooming plan of 2026-12-08)
- estimate: small, $4-8, 20-40 min; edits to the lifecycle's VERIFY file and the mutation-spot-check skill, with a prompt audit; comparables check-skill-standard ($6.84) and tune-team-skills
- origin: retro R-10, 2026-12-08
- why: the Lead's share was 68% in R-10's window (target at most 50%), and VERIFY held about 36% of the Lead's cost, its largest phase. The Lead ran the mutation checks itself (check-skill-standard: four rounds) and wrote the fixes for review and prompt-audit findings on skill text, since no maker lane writes skills. Each Lead call re-reads a context of about 200,000 tokens on opus. A sonnet run in an isolated worktree can run a mutation and report whether a test caught it; the drafter can return a finding's fix text for the Lead to apply (agents.md already lets a draft for a file outside its lane come as text)
- added: 2026-12-08
- closed: change 2026-12-08-offload-verify-checks
- commits: a6b854c284526507e7821badd9bbe2ada8d5a13b
- date: 2026-12-08

### B-148 Calibrate the estimates against their bias at each retro
- kind: tooling
- trigger: the change calibrate-estimates (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $4-8, 20-40 min; edits to `effort-estimation` and `team-retro`
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 3 (research.md, Proposal): of 42 estimated changes, cost fell below its range 21 times, inside 19 and above 2; time fell below 20 times, inside 16 and above 6, so the ranges run high; at each retro count the misses and the median ratio of actual to the range's middle, and shift the next ranges when the bias holds (idea from progressive-estimation, MIT)
- added: 2026-12-07
- closed: change 2026-12-08-calibrate-estimates
- commits: 1345abc195c532032b81a9d98ca4a4576bfc3beb
- date: 2026-12-08

### B-147 Extend the skill test with the standard's size and description limits
- kind: tooling
- trigger: the change check-skill-standard (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2); must land after B-146
- estimate: small, $3-6, 15-30 min; one test extended and `prompt-audit` and `mutation-spot-check` edited
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 2 (research.md, Proposal): the existing check misses the standard's size and description points (description at most 1,024 characters, no XML tags, body at most 500 lines, references one level deep); it would have caught rank 1's size; `mutation-spot-check`'s description says what but not when. Lands after B-146 or the check fails on `change-lifecycle`
- added: 2026-12-07
- closed: change check-skill-standard
- commits: 113adf6163a996b4d71ca35c4c8ae0f257191b66
- date: 2026-12-08

### B-146 Split change-lifecycle under the standard's size
- kind: tooling
- trigger: the change split-change-lifecycle (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: medium, $10-20, 40-80 min; comparables lessons-into-skills ($13.87), add-architecture-method-skills ($15.49); two tests read its sections
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 1 (research.md, Proposal): the skill is 619 lines and about 11,000 tokens, twice the standard's body (agentskills.io); after compaction Claude Code keeps only its first 5,000 tokens, which end in INTAKE, so a long Lead session loses BUILD to CLOSE. Keep the core flow under 500 lines and move the G2 report template, CLOSE, LEARN, GROOM and the findings policy's detail to reference files one level deep
- added: 2026-12-07
- closed: change split-change-lifecycle
- commits: 4d657a2f8cf986d8e8324208022ac18ed27ac9c5
- date: 2026-12-08

### B-149 Trial evals first for a rewritten skill, on B-146's split
- kind: tooling
- trigger: the change split-change-lifecycle (with B-146; wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: small, $3-8, 15-30 min; added on top of B-146's estimate, as a trial inside split-change-lifecycle
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: research rank 4 (research.md, Proposal): all the skill-authoring sources agree that skills are tested against a baseline; for B-146, run 3 realistic Lead prompts against the old and the new skill, keeping only assertions that tell them apart; keep it as a rule for skill rewrites only if it catches something
- added: 2026-12-07
- closed: change split-change-lifecycle
- commits: 4d657a2f8cf986d8e8324208022ac18ed27ac9c5
- date: 2026-12-08

### B-145 Add a skill for adopting the team in a new project
- kind: tooling
- trigger: the change add-team-adoption-skill (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: medium, $8-16, 30-60 min; one new skill with its test and prompt audit, like B-144
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: ADR-38 says what a copy of the team core carries and ADR-17 that another project rewrites the adapter (profile, commands), but no skill walks a new project through it: copy the core, write the profile and the map, start the records (which carried rows to keep, where the KPI windows start), run the first gates and the first retro. Found in the repository, not in the outside research. ADR-40 (add-subject-matter-expert) adds a step: a copy starts `.claude/domain-skills/` with its README only, and the new project writes its own domain skills, evals first, before the subject matter expert has any. The user's high priority; best after B-144 so it follows the same rules
- added: 2026-12-07
- closed: change add-team-adoption-skill
- commits: 40853f7462a6b884f527c84e55d56775520fa83c
- date: 2026-12-07

### B-155 Add a subject matter expert agent for the product's domain
- kind: tooling
- trigger: the change add-subject-matter-expert (wave 12 of the plan of 2026-12-07, row 49, right after add-skill-authoring-skill; set by the user during add-skill-authoring-skill's PROPOSE)
- estimate: large, $25-50, 100-200 min; raised at PROPOSE, 2026-12-07, from $18-36, 70-140 min (the user added a /consult command, a spec-review mode and a demo-feedback mode, and a fourth domain skill); one new agent, a command and 4 domain skills, each written evals first with the new skill-authoring skill, plus a sourced market survey; comparables settle-add-and-due-behavior ($33.92, large), move-team-scripts ($30.84), research-team-skills ($9.98, a sourced survey) and add-skill-authoring-skill ($12.51)
- origin: add-skill-authoring-skill, PROPOSE, the user's request, 2026-12-07
- why: a new agent, `subject-matter-expert` (SME), consults on the product's features, so the team can ask an expert before it proposes or reviews one. It is the first real test of skill-authoring: the agent and its skills are written evals first. Its skills cover scheduling, task management and task notifications, the approaches to them, and the applications and services on the market, from sourced research. The user's constraint: the agent is reusable (team core, no project facts, ADR-17), while its skills may be specific to one project in the future, so the agent reads its domain skills from the project (the profile or the map names them) rather than listing a fixed set. Open at PROPOSE: the agent's tier, which phases start it (PROPOSE, the spec review, a grooming), and whether the domain skills sit in the core or the adapter
- added: 2026-12-07
- closed: change add-subject-matter-expert
- commits: 4d25dad5647e364bb67797a02652b26a26128a23
- date: 2026-12-07

### B-144 Add a skill for writing skills, agents and commands
- kind: tooling
- trigger: the change add-skill-authoring-skill (wave 12 of the plan of 2026-12-07, set by the user at research-team-skills' G2)
- estimate: medium, $8-16, 30-60 min; one new skill with its test and prompt audit, comparable to add-architecture-method-skills ($15.49) and lessons-into-skills ($13.87) at the low end
- origin: research-team-skills, G2, the user's choice, 2026-12-07
- why: the team improves itself by editing skills and agents (ADR-30) but no skill tells the writer how; `prompt-audit` only checks an edit afterwards. The skill holds the standard's rules (name, a description saying what and when, under 500 lines, references one level deep), the evals-first method (old against new on a few real prompts) and the same rules for agent and command files; adapted from Anthropic's skill-creator (Apache-2.0) and plugin-dev (MIT); it travels with the team core. The user's top priority
- added: 2026-12-07
- closed: change add-skill-authoring-skill
- commits: 95de7420ebdc32022e29abe22b708733a67153d2
- date: 2026-12-07

### B-154 Close the findings of the whole-spec review of 2026-12-07
- kind: spec
- trigger: the change close-spec-review-findings-3 (wave 11 of the plan of 2026-12-07, placed first by the user after the whole-spec review)
- estimate: medium, $12-26, 30-75 min; ten minor findings across eight specs, about nine new scenarios and their tests; comparables close-spec-review-findings ($13.62) and close-spec-review-findings-2 ($12.69)
- origin: spec-review 2026-12-07 (`docs/reviews/spec-review/2026-12-07-all.md`), F-01 to F-10, all accepted by the user
- why: the review found two contradictions between specs (help after `add`'s `--`; `watch`'s exit status on a refused data location), one ambiguous rule (a due expression that swallows the title), six missing scenarios (several unknown IDs and repeated IDs in the show form, the data location refused before the title prompt, a removed due time not reminded, plain `watch` creating the database, a time of day equal to now) and one terminology drift ("due-time expression"); F-01, F-02 and F-08 each need a wording choice at the change's PROPOSE interview
- added: 2026-12-07
- closed: change close-spec-review-findings-3
- commits: 7d21c0a89f639022c1d0bd0ecb5f4b335da31f7f
- date: 2026-12-07

### B-143 Research best-of-breed skills and propose which to add or modify in the team
- kind: tooling
- trigger: the change research-team-skills (wave 10 of the grooming plan of 2026-12-07), or the user's request, whichever comes first
- estimate: medium, $10-20, 45-90 min; two research areas for the `stack-evaluator` (opus / high), one run each and started together. The first covers skills that create, review, manage and improve skills. The second covers skills for the tasks the Lead and the agents do: specs, test-first, code and architecture review, QA, CLI UX, estimation, retros and drafting. Each run returns a sourced table of candidates, not an ADR. A `drafter` run compares the candidates with the project's 20 skills, 5 commands and 11 agents. The Lead then writes the summary and the proposal for the user. Comparables: choose-notification-channel ($4.68, one question) and decide-engine-level-2 ($7.87); this item has two areas and about 36 files to compare
- origin: the user, 2026-12-07, after publish-on-github's CLOSE
- why: the user wants the team skills' quality raised from outside evidence. The research finds best-of-breed skills: they follow the skill standard and its best practices, are useful and relevant to this team's work, and are well defined, preferably recommended by the leading practitioners and vendors (Anthropic first). The Lead compares them with what the project already has, summarizes the comparison for the user and proposes which skills to add or modify. The proposal is the user's to decide; any adoption is a later change. A skill edit gets the prompt audit as usual (ADR-30 rule 4)
- added: 2026-12-07
- closed: change research-team-skills
- commits: 7bc0630662d385c9ffd5109070576e105ab96c66
- date: 2026-12-07

### B-141 Print the retro's figures from the scripts: the suite's sums and the Lead's cost per phase
- kind: tooling
- trigger: the change print-retro-figures (wave 9 of the grooming plan of 2026-12-07), or before retro R-10, or the next change to `scripts/suite_times.py` or the agent costs script's `measures`, whichever comes first
- estimate: small, $4-9, 25-50 min
- origin: retro R-09, outlier review (B-124), 2026-12-07
- why: at R-09 the Lead's share was 64% (target at most 50%) and nothing shows which phase of a change (PROPOSE, BUILD, VERIFY, G2, CLOSE, rituals) holds the Lead's calls, so neither the retro nor B-129's comeback (ADR-35 rule 4 a, checked at R-10) can tell where to cut; and the gathering drafter could not sum the test times record by layer or the kernel tests (its lane runs no python or awk), so the Lead did; `suite_times.py tests` prints the sum by layer and the kernel tests' sum (map: kernel tests) after it writes the record, and `measures` gives the Lead's calls and cost per phase per change, from the lifecycle's notices or the gate times in the session
- added: 2026-12-07
- closed: dropped: done in the light lane as print-retro-figures, not through an OpenSpec change; its fix is the commit below (`suite_times.py tests` prints the sums by layer and the kernel tests' sum; `measures` prints the Lead's calls and cost per phase per change)
- commits: ccb5a56f37689d11de352d718d7d51cb2e93e825
- date: 2026-12-07

### B-137 Two notebook-kernel tests fail under the full gate's load
- kind: tooling
- trigger: the change fix-kernel-test-timeouts (wave 9 of the grooming plan of 2026-12-07), or the next gate run that fails in `tests/team/unit/test_run_notebooks_kernel.py` with "Kernel didn't respond in 60 seconds", or the next change to `scripts/team/run_notebooks.py` or its tests, whichever comes first
- estimate: small, $3-7, 15-30 min; find why the kernel start waits past nbclient's 60 s under the parallel suite (worker count, a startup timeout the test can set, or one kernel start shared by the module's tests), then fix it in the test or the runner by lane; a test that fails at random is fixed, never rerun (RK-17)
- origin: split-test-sets, BUILD and VERIFY (the Lead's finding L-F01, minor), 2026-12-05
- why: `test_a_font_cache_line_with_another_line_in_one_write_names_the_other_line` and `test_the_kernel_runs_the_interpreter_of_the_runner` failed once each in two of about eight gate runs on 2026-12-05 (one run took 102 s against about 47 s), with "Kernel didn't respond in 60 seconds"; they pass alone; the fix belongs to the notebook runner's tests, outside this change; on 2026-12-05 during move-team-scripts, `tests/team/unit/test_run_notebooks_stderr.py::test_a_stderr_output_is_named_with_its_first_line` failed once under the parallel `--changed` gate and passed alone and on rerun, and `tests/team/unit/test_run_notebooks_passing.py` did the same in the group 3 full gate
- added: 2026-12-05
- closed: dropped: done in the light lane as fix-kernel-test-timeouts, not through an OpenSpec change; its fix is the commit below (the notebook runner waits up to 300 s for a kernel to start; five clean full gates)
- commits: b458765725e7fa7635e8ed424d90bbcb06078816
- date: 2026-12-07

### B-140 Keep tests from writing the real run records
- kind: tooling
- trigger: the change keep-tests-off-real-records (wave 9 of the grooming plan of 2026-12-07), or the next change that touches a script writing a run record, or the next retro, whichever comes first
- estimate: small, $3-6, 20-40 min
- origin: move-team-records, G2 amendment, 2026-12-05
- why: during a devops run two tests of `scripts/suite_times.py` wrote their samples over the real `records/team/test-times.csv` and `qa-times.csv`, because an intermediate code version bypassed the helper the tests replace (`records.default_records`); the lane fingerprint caught it; a guard (for example a session fixture that fails a test which changes a file under `records/` or `docs/`, or `TEAM_RECORDS` set for every tooling test) would catch it at the test
- added: 2026-12-05
- closed: dropped: done in the light lane as keep-tests-off-real-records, not through an OpenSpec change; its fix is the commit below (autouse guards fail a test that changes a file under records/ or docs/)
- commits: fc5d6ae978bc001ad757f5f890ca4b518eb6ea9e
- date: 2026-12-07

### B-113 Rename the project folder to `tq` and publish the repository on GitHub
- kind: tooling
- trigger: the change publish-on-github (wave 8 of the grooming plan of 2026-12-03), or the user's request to publish, whichever comes first
- estimate: medium, $8-18, 30-60 min; a pre-publication check (no secret, no real task data, no personal path or address in the files or the history; the user's email in commits is the user's call), the license and the visibility (public or private) decided with the user, `gh repo create` and the first push on the user's go-ahead, then the folder rename and what it moves (the Claude project folder and its memory and transcripts, which the agent-costs script finds by the repository's path)
- origin: the user, 2026-12-02, after the grooming after R-07
- why: the user asked to "rename project dir to tq and publish it on github"; the folder is still named after the OpenSpec trial (`openspectest`) and the repository has no remote; publishing is outward-facing and cannot be taken back once pushed, so every step that sends something out waits for the user's confirmation at the time; `scripts/team/team_lib/transcripts.py` derives the session folder from the repository's path (`~/.claude/projects/-home-asher-prj-openspectest`), so a rename must move or link that folder or the cost ledger loses its history
- added: 2026-12-02
- closed: change publish-on-github
- commits: 24e71916b656f65199a5539c0181b4c411d915c5, ab3aca09abe6a69a3fb5fcc75bde2eb1346567e3
- date: 2026-12-07

### B-139 Move the clean-core team scripts to scripts/team/
- kind: tooling
- trigger: the change move-team-scripts (wave 8, split from move-team-core at its PROPOSE, 2026-12-05)
- estimate: large, $24-44, 65-130 min; raised at move-team-records' CLOSE for the three carried points
- origin: move-team-core, PROPOSE interview, 2026-12-05
- why: the user's choice of the clean core (team_lib, the notifier with notify_lib, agent_costs, agent_args, agent_kpis, run_notebooks, team_charts, review_notebook) and the split; the inventory's figures (4,674 lines of clean core; imports by flat module name through `pythonpath = ["tests", "scripts"]`, so a moved script loses its imports unless the path changes); the mixed scripts (guards, lane fingerprint, flow tasks, run_gates, review_diff, suite_times) stay in `scripts/` until a later change makes them read the map; carried from move-team-records: `scripts/arch_lib/decisions.py` now imports `team_lib`, so the move takes that import along; the guard scripts still write their roots (ADR-38 rule 5, kept equal to the map by a test): decide whether they read the map; `agent_args.hidden_paths()` still writes `qa/DEFECTS.md` and `PLAN.md`: read them from map keys (`PLAN.md` has none yet) (code review F-05)
- added: 2026-12-05
- closed: change 2026-12-07-move-team-scripts
- commits: 080cfcef976500a1916d2b0fbb7b3762cb71b647
- date: 2026-12-07

### B-45 Move the team records and the core team scripts apart from this project's files, with what a copy carries
- kind: decision
- trigger: the change move-team-records (wave 8, split from move-team-core at its PROPOSE, 2026-12-05), or the first copy of the team core to another project, or packaging it as a plugin, whichever comes first
- estimate: large, $20-38, 50-110 min; move-team-records only, the scripts part (B-139) estimated apart; the user split it from separate-team-core at its PROPOSE interview (2026-12-05) and again at move-team-core's (2026-12-05)
- origin: `/architect decide` for speed-up-change-turnaround (F-02), 2026-11-27
- why: ADR-17 puts per-project records in the core (the cost ledger, the work records, `.retro`, the retro log) and says the core is copied unchanged, so a copy would bring this project's runs and retros along; the retro log already names the product, and the project-term check covers only agents, skills and (from ADR-20) the lessons record; decide which `docs/team` files are copied and which start empty, in a record that names the ADR-17 sentence it changes; merged from B-40 (One place to describe the repository's structure: merge the profile's paths with `STRUCTURE.md`): `docs/team/profile.md` (Paths, Scripts) and `STRUCTURE.md` both describe where things live, so every new file is described twice and they can drift (add-work-records had to add the work records and the cost script to both); the user likes the `STRUCTURE.md` format and wants one source; keep ADR-17's split: the reusable team core names no project facts and reads them through the profile, so the merged source must still give the agents named keys (source, tests, specs, user-visible text, guard and gate scripts, scripts by role) that `tests/records/unit/test_team_profile.py` and the maker guard can check; options include the profile pointing into `STRUCTURE.md` by named anchors, `STRUCTURE.md` carrying the named keys itself and the profile keeping only product, gates and safety, or one generated from the other; decide with `/architect decide` (it changes ADR-17's adapter), then fold the test of each into one; the one-map part of the B-40 merge moved to B-138 (ADR-37, separate-team-core); the user's decisions at separate-team-core's PROPOSE interview (2026-12-05): the records (cost ledger, work, time and defects records, suite times, retro log, `.retro`, `retro/`) move to `records/team/` at the root, the core team scripts to `scripts/team/`, and the profile stays at `docs/team/profile.md`; a copy carries the formats (roster, prices, KPI record) and also the lessons record and the estimates record with their entries, and starts the run records empty; QS-15's check then covers the core scripts and the record formats (ADR-37's deferred stricter form: no core file names a map key's value outside the core's folders), with the project-term set limited to the product's scripts; split at move-team-core's PROPOSE (2026-12-05): the scripts part moved to B-139
- added: 2026-11-27
- closed: change 2026-12-05-move-team-records
- commits: 33a24d2f20239383aef3d7636f1a5f63046355ef
- date: 2026-12-05

### B-138 One map: STRUCTURE.md carries the named keys the agents read
- kind: decision
- trigger: the change separate-team-core (wave 8 of the grooming plan of 2026-12-03)
- estimate: large, $24-44, 60-120 min; together with B-121 and B-133 the change's whole estimate
- origin: separate-team-core, PROPOSE interview, 2026-12-05
- why: the profile's Paths and `STRUCTURE.md` both say where things live, so every new file is described twice and the two can drift (B-40's why, carried from B-45); the user chose at the interview that `STRUCTURE.md` carries the keys on its entries and the profile keeps product, safety, gates, script commands, build, notices and test layers (ADR-37)
- added: 2026-12-05
- closed: change separate-team-core
- commits: 51cd43e0cd3e6d1e4087827817f0bb7f762a54a0
- date: 2026-12-05

### B-133 A spec-review report can name a change whose name ends in a number
- kind: tooling
- trigger: the change separate-team-core (wave 8, the grooming of 2026-12-04 after move-tests-into-areas), or the next change whose name ends in `-<number>` gets a spec review, whichever comes first
- estimate: small, $2-5, 10-20 min; a report-number suffix that cannot be part of a change name (for example `-r2`), in `tests/records/unit/test_spec_review_records.py`'s `REPORT_NAME` and the spec-review command's step 4, with the existing reports renamed if any uses the old suffix
- origin: close-spec-review-findings-2, BUILD (the gate), 2026-12-04
- why: the report-name rule reads a trailing `-2` as the second report of a day, so `2026-12-04-close-spec-review-findings-2.md` had to be titled with the scope `close-spec-review-findings`; its `run:` line still names the real change
- added: 2026-12-04
- closed: change separate-team-core
- commits: 51cd43e0cd3e6d1e4087827817f0bb7f762a54a0
- date: 2026-12-05

### B-121 Make the reusable team a quality driver, with a scenario and a measure, before the core is separated
- kind: decision
- trigger: the change separate-team-core (wave 8 of the grooming plan of 2026-12-03), as its first step (placed at the CLOSE of lessons-into-skills), or the first copy of the team core to another project, whichever comes first
- estimate: small, $4-9, 15-30 min; one quality attribute in `docs/architecture/drivers.md` with one quality attribute scenario (source, stimulus, artifact, environment, response, measure, rating), such as "every applied lesson names a core skill or one of ADR-30's reasons, and a copied core's first retro confirms or retires every entry"; ADR-17, ADR-20 and ADR-30 cite it; comparable to choose-notification-channel ($4.68)
- origin: lessons-into-skills, G1 (the architect's F-04 of the ADR-30 draft), the user's decision, 2026-12-02
- why: the user's answer at G1: "reusable team must be a quality driver to prepare for its separation and reuse within proper backlog item"; today no driver or scenario states the reuse intent, so ADR-17, ADR-20 and ADR-30 can be judged only against team turnaround (QS-09, QS-10), and an audit cannot measure whether reuse holds
- added: 2026-12-02
- closed: change separate-team-core
- commits: 51cd43e0cd3e6d1e4087827817f0bb7f762a54a0
- date: 2026-12-05

### B-98 Area test sets for the makers' gate runs and the `green` task, with a full gate at VERIFY (ADR-26 step 2)
- kind: tooling
- trigger: the change split-test-sets (wave 7 of the grooming plan of 2026-12-03), or parked at speed-up-test-suite (L-49); comes back when the gate's pytest line is above 30 s as the median of 3 runs, or a time box overruns on the gate (ADR-26, decision 3), whichever comes first
- estimate: medium, $18-34, 50-100 min; a set selector from the changed files beside `scripts/flow_steps.py`, a set option for the makers' gate runs and `green`, a full gate step in `verify`, ADR-26 rule 2 amended; the files are already in area folders (move-tests-into-areas), plus the area-rule decision and moving about a dozen record-reading checks (RK-35)
- origin: speed-up-test-suite, architect decide (B-78, F-02), 2026-11-30
- why: the user asked for test sets that run only when their own area changes (B-78, 2026-11-29); ADR-26 adopted parallel workers first (66.7 s to about 15 s) and set this step's trigger; merged from architect F-02 (product tests import `qa_lib.old_database`): put `test_old_database.py` in the shared set and map `scripts/qa_lib/old_database.py` to the product set too; the user at PROPOSE, 2026-12-04: top-level area folders, and the makers' gate runs use the sets too; move-tests-into-areas (dc47419) moved the files; the area rule for a test that reads two areas (RK-35, solution-architect F-01 major, the user's acceptance 2026-12-04) is decided at this change's PROPOSE, the Lead recommending to move the few checks that run script code against the real records into `records` or `shared` (option a)
- added: 2026-11-30
- closed: change split-test-sets
- commits: 709038034bf535ad47ce0bc8ce087d0f316b0cfc
- date: 2026-12-05

### B-136 A review-diff test fails now and then on a same-size edit git does not see
- kind: tooling
- trigger: the light-lane change fix-racy-review-diff-test (wave 7, the grooming of 2026-12-04 after move-tests-into-areas), or the test fails a second time, whichever comes first
- estimate: small, $1-3, 5-15 min; the test's edit changes the file's size (for example `abc` to `abcd`), so git's index cannot take the changed file for unchanged; a test-engineer light-lane fix
- origin: move-tests-into-areas, VERIFY (the Lead's final gate run), 2026-12-04
- why: `tests/tooling/unit/test_review_diff.py::test_a_changed_text_notebook_without_a_final_newline_is_counted` (trim-review-diff, 22008f8) failed once in the gate with `0 files, +0 -0` against `1 files, +1 -1`, then passed alone and in two full runs: it rewrites `abc` as `abd`, the same size, likely within the same second as its commit, so git can treat the file as clean (racy git); a gate that fails for no code reason costs a rerun each time (like B-126)
- added: 2026-12-04
- closed: dropped: done in the light lane as fix-racy-review-diff-test, not through an OpenSpec change; its fix is the commit below (both review-diff tests that rewrote a committed file at the same size now change its size)
- commits: 6f51d99eb2d0b8541a48844cead02d3a28367adc
- date: 2026-12-04

### B-135 The architecture trigger fires only for a change to the dependencies
- kind: tooling
- trigger: the light-lane change narrow-architecture-trigger (wave 7, the grooming of 2026-12-04 after move-tests-into-areas), or a second change whose `verify` prints this trigger for a `pyproject.toml` edit outside its dependency tables, whichever comes first
- estimate: small, $2-5, 10-20 min; the structural trigger reads only `[project] dependencies`, `[project.optional-dependencies]` and `[dependency-groups]` of `pyproject.toml` (and `uv.lock`), with a fixture test each way; a devops-engineer light-lane fix
- origin: move-tests-into-areas, VERIFY (solution-architect review, seen in passing), 2026-12-04
- why: `scripts/architecture_candidates.py` printed `TRIGGER: dependency change in pyproject.toml` for a hunk that changed only `[tool.pytest.ini_options]` (marker texts and `bdd_features_base_dir`), so the lifecycle started an architecture review that the trigger did not call for
- added: 2026-12-04
- closed: dropped: done in the light lane as narrow-architecture-trigger, not through an OpenSpec change; its fix is the commit below (the trigger compares `project.dependencies`, `project.optional-dependencies`, `project.requires-python` and `dependency-groups` of pyproject.toml's old and new text, parsed with tomllib, a text that is not TOML or whose `project` is not a table counting as changed; a uv.lock change alone does not trigger, the user's decision of 2026-12-04)
- commits: 3338d720f9079df162ae24c30463bfefcc82d145
- date: 2026-12-04

### B-122 The red verdict shows the import error of a module that fails at import
- kind: tooling
- trigger: the change show-red-import-error (light lane, wave 7 of the grooming plan of 2026-12-03), or the next change that edits `scripts/flow_red.py`, or the next red run whose collection error the Lead has to look up in the log, whichever comes first
- estimate: small, $2-5, 10-20 min; read the first `E   ` line of the module's collection error from pytest's output and put it in the module's `ERROR` detail line, with its test; comparable to the round-2 fixes of fix-red-and-guard-commands
- origin: shorten-lock-waits, BUILD (the Lead's red check), 2026-12-03
- why: pytest's `-rA` summary line for a collection error carries no message (`ERROR tests/unit/qa/test_fake_clock.py`), so the red task's verdict shows a red module without the reason; the Lead read the `ImportError` from the step's log to confirm it was red for the right reason
- added: 2026-12-03
- closed: dropped: done in the light lane as show-red-import-error, not through an OpenSpec change; its fix is the commit below (the red verdict shows a module's collection error, a syntax error's own line included)
- commits: e2197c3f45d1b1ea5a9b1b83c4b000b1acef918f
- date: 2026-12-04

### B-127 The review diff leaves out the notebooks' outputs
- kind: tooling
- trigger: the change trim-review-diff (light lane, wave 7 of the grooming plan of 2026-12-03), or the next change that edits a notebook in `notebooks/` or `scripts/review_diff.py`, whichever comes first
- estimate: small, $3-6, 15-30 min; the review-diff command writes each changed `.ipynb` with its outputs stripped (cell sources and output types only, the images replaced by a one-line marker), with tests; a light-lane fix in the devops engineer's lane, comparable to fix-red-and-guard-commands ($2.09 in agents)
- origin: retro R-08's outlier review (B-124), 2026-12-03
- why: the code reviewer's runs cost $1.24 at notebook-analytics and $1.29 at add-team-kpis, against B-90's target of $0.80 a run ($0.48 to $0.64 on the light-lane changes); both diffs carried `notebooks/team-analytics.ipynb` with its base64 chart images (add-team-kpis' commit: 1.26 MB of diff text for that file), which `scripts/review_diff.py` includes as it does every path outside `openspec/changes`; the UX reviewer already judges the rendered notebook (L-60), so the code reviewer needs only the cells' code
- added: 2026-12-03
- closed: dropped: done in the light lane as trim-review-diff, not through an OpenSpec change; its fix is the commit below (the review diff writes each changed notebook as its cells' text with each output on one line)
- commits: 22008f80bb3de49d18f5405909930674b7dce093
- date: 2026-12-04

### B-130 Harvest warns about agent transcripts it does not read
- kind: tooling
- trigger: the change warn-unread-transcripts (wave 7 of the grooming plan of 2026-12-04), or the next change that touches `scripts/team/team_lib/transcripts.py`, or B-129's re-spike, whichever comes first
- estimate: small, $3-6, 15-30 min; a warning line in harvest per transcript under `*/subagents/workflows/` and per top-level session with an `agent-setting` line, a fixture test for each; counts nothing differently
- origin: decide-engine-level-2, solution-architect decide F-01 (minor), 2026-12-04
- why: harvest globs `*/subagents/agent-*.jsonl` only (`scripts/team/team_lib/transcripts.py:189`), so a Claude Code workflow's agents (`<session>/subagents/workflows/<run>/agent-<id>.jsonl`) are skipped without notice, and a headless `claude -p --agent` session in the project folder would count as a Lead session; both distort QS-10 and QS-14's measures, and this change's spike cost was added by hand
- added: 2026-12-04
- closed: dropped: done in the light lane as warn-unread-transcripts, not through an OpenSpec change; its fix is the commit below (harvest prints a line per workflow agent run it skips and per headless session it counts as a Lead session)
- commits: 5af06a9b51cb628a385a3bf4eccee341dab3464e
- date: 2026-12-04

### B-131 Fix the findings of the whole-spec review of 2026-12-04
- kind: spec
- trigger: the change close-spec-review-findings-2 (wave 7 of the grooming plan of 2026-12-04), or the next change that edits the failure-reporting, task-capture, task-show, due-expressions, task-storage, task-reminders, task-rescheduling, task-list or task-purge spec, whichever comes first
- estimate: medium, $12-26, 30-75 min; like close-spec-review-findings ($13.62, 27 min) and close-spec-gaps ($18.80, 75 min): spec text and scenarios across about nine specs with their Gherkin and tests; F-02, F-03, F-06 and F-12 may need product code if a probe shows the code behaves otherwise
- origin: spec-review 2026-12-04 (`docs/reviews/spec-review/2026-12-04-all.md`), F-01 to F-12 accepted by the user as proposed
- why: F-01 (major): failure-reporting's Purpose says an `add` cut off at the title prompt stores nothing, against its rule and scenario; reword it. F-02 (major): failure-reporting's closed-pipe rule leaves out `dup` and the `--due` rescheduling form; add both with a scenario each. F-03 (major): task-capture does not say what `add --due` with no due words does; make it a usage error, status 2, with a scenario. F-04: task-show has no rule or scenarios for ID 0 or leading zeros in the task ID form. F-05: due-expressions leaves exactly 09:00 undecided between "already passed" and "in the past or now"; say which and add a scenario. F-06: failure-reporting states no lock wait of five seconds and no scenario for a lock released in time. F-07: task-storage's interrupted-add scenario is not decidable ("at any point", "still work"); make it concrete. F-08: task-reminders says "came due before" the check, against its Purpose's "at or after"; write "at or before". F-09: task-rescheduling has no scenario for a bin task before a done task. F-10: task-list, task-purge and task-show say "current schema"; reword as a database this version of `tq` has already opened. F-11: task-capture and neighbours call the words after `--due` an expression, a value and words; use "due expression". F-12: due-expressions has no scenario for the word `midnight`.
- added: 2026-12-04
- closed: change close-spec-review-findings-2
- commits: d7f8de313364469868e216c7390228597ac203f9
- date: 2026-12-04

### B-73 Decide level 2 of ADR-23: an engine that also starts agents headlessly
- kind: decision
- trigger: the change decide-engine-level-2 (wave 7 of the grooming plan of 2026-12-03), or parked at the grooming after R-06 (L-49; its R-06 condition fired: 7.7 to 21 scripted Lead calls per task group, VERIFY included); comes back at retro R-07 if the Lead's share of the cost is still above 65%, whichever comes first
- estimate: medium, $8-16, 20-45 min; a spike and a decision, like choose-workflow-engine
- origin: choose-workflow-engine (ADR-23, deferred), 2026-11-28
- why: starting makers with `claude -p --agent <maker> --output-format json` and chaining a phase would save about 4 to 6 more Lead calls per change (the stack evaluator's estimate, about $0.25 to $0.6), but harvest counts a headless session as a Lead session (`scripts/team/team_lib/transcripts.py`), permission prompts become denials, and that frontmatter hooks fire under `--agent` rests on one source; spike first on a throwaway branch and data directory (`--max-budget-usd 1`, a trivial task that also tries one write outside its lane): does the hook deny it, do `effort` and `skills` apply, is `total_cost_usd` present, where does the transcript land; then record how the Lead's red confirmation (ADR-19), the time boxes (L-40) and the risk of a maker running outside the Lead's view carry over; the outcome is ADR-35: level 2 stays deferred, its comeback is B-129
- added: 2026-11-28
- closed: change decide-engine-level-2
- commits: 0d59c7ae00ae948dac8e42f0bcdfa3b7e37860a5
- date: 2026-12-04

### B-126 A notebook-runner test fails now and then on a stray separator line in its captured output
- kind: tooling
- trigger: the change move-tests-into-areas (wave 7, split from split-test-sets at its PROPOSE on 2026-12-04), or the test fails a second time, whichever comes first
- estimate: small, $2-5, 10-20 min; find what prints the `-----` line into the runner's captured output (a kernel or coverage message on a parallel worker) and make the test read the runner's summary line, not the last line
- origin: the Lead, 2026-12-03, at add-team-kpis' VERIFY (the `green` gate run after the devops fix run)
- why: `tests/unit/team/test_run_notebooks_options.py::test_no_name_runs_every_notebook_of_the_folder_in_sorted_order` failed once with `assert '------------...' == 'notebooks run: 2, failed: 0'` (the last captured line was a separator, not the summary), then passed on an immediate rerun of the gate with no change; the test and the runner are notebook-analytics' (B-114), untouched by add-team-kpis; a gate that fails for no code reason costs a rerun each time; at its close, the summary is read from stdout only; the source of the separator line was not found, so the item comes back if the test fails that way again (a new item then)
- added: 2026-12-03
- closed: change move-tests-into-areas
- commits: dc474192ae9ce557012a44aa9030fd96ab7b6db6
- date: 2026-12-04

### B-123 Fewer kernel starts in the notebook runner's tests
- kind: tooling
- trigger: the change move-tests-into-areas (wave 7, split from split-test-sets at its PROPOSE on 2026-12-04), or the next change that edits the runner's tests (`tests/team/unit/test_run_notebooks*.py`) or `scripts/team/run_notebooks.py`, or a retro's kernel-test sum grows by more than 5 s (team-retro step 1), or B-124 picks the gate's time as an outlier, whichever comes first
- estimate: small, $3-6, 15-30 min; run each group of failing fixtures in one runner call per module fixture (one kernel per notebook, but fewer calls and fewer waits), share the passing runs, and re-measure the gate's median against the parent
- origin: notebook-analytics, G2 (decision 2, the user's acceptance of a 7.0 s growth), 2026-12-03
- why: the gate's `pytest --cov` median grew by 7.0 s at notebook-analytics (32.3 s to 39.4 s) against ADR-33's 5 s; the runner's kernel tests start about 12 kernels (27.0 s serial), already spread over 7 files
- added: 2026-12-03
- closed: change move-tests-into-areas
- commits: dc474192ae9ce557012a44aa9030fd96ab7b6db6
- date: 2026-12-04

### B-128 Delegate the Lead's drafting and bookkeeping to a drafting agent
- kind: tooling
- trigger: the change delegate-lead-drafting (wave 7 of the grooming plan of 2026-12-03), or a retro whose newest KPI window shows the Lead's share above 50% while the change waits, whichever comes first
- estimate: large, $20-38, 45-100 min; revised at PROPOSE, 2026-12-03, as the user chose a fenced lane in the repository (ADR-34); a drafting agent on sonnet, the `drafter`, a fourth maker whose lane is the change folders, `BACKLOG.md`, `PLAN.md`, the estimates record and the retro log (`scripts/guard_draft.py`), for the reading, gathering, PROPOSE drafts (delta specs included), the acceptance report's sections and CLOSE bookkeeping, with the Lead's review of a snapshot diff; the retro's transcript measures as `agent_costs.py measures`
- origin: the user, 2026-12-03, at the grooming after retro R-08 (L-61)
- why: the Lead was 70% of the cost at R-08 (69% to 73% in every window since R-02) while three makers worked: a Lead call re-reads about 220,000 tokens on opus, and the Lead keeps all drafting and bookkeeping (add-team-kpis' session: 564 calls, 121 of them reads); the user set the Lead's share target to 50% at this grooming and asked the Lead to delegate
- added: 2026-12-03
- closed: change delegate-lead-drafting
- commits: af925a7b9ae176b9d24c8d39532c14da9310a40e
- date: 2026-12-04

### B-124 Optimize the outliers of the team's cost and time, gradually
- kind: tooling
- trigger: the change add-team-kpis (wave 7 of the grooming plan of 2026-12-03), which puts the outlier review into the retro's KPI report; then retro R-08 (its step 1 reads the notebook's charts) and every retro after it
- estimate: small, $2-5, 15-30 min; per retro, to pick the outliers and place one or two fixes; each fix is its own backlog item with its own estimate
- origin: the user, 2026-12-03, at notebook-analytics' G2 ("there are obvious outliers to the resource/time spend shown on the charts, these should be gradually optimized")
- why: the first refresh of `notebooks/team-analytics.ipynb` shows clear outliers in where the cost and the time go: for example, QA passes and fixes runs (about 119 min) and reviewers (about 98 min) above the makers (about 78 min) over the last 8 changes, a few slow tests (the lock e2e tests, the kernel tests), and the slow QA areas (`due`, `real-clock`, `list`); at each retro, name the largest outliers, find their cause from the records, and place one or two fixes in the plan, so the team's turnaround and cost come down step by step rather than in one change
- added: 2026-12-03
- closed: change add-team-kpis
- commits: 618092a549030689510f39b5240223c6a62b9214
- date: 2026-12-03

### B-117 Introduce KPIs for the project's development, grounded on quality attribute scenarios
- kind: tooling
- trigger: the change add-team-kpis (wave 7 of the grooming plan of 2026-12-02, after the whole-spec review), or the user asks for the KPIs, or the first retro after speed-up-qa's team-turnaround quality attribute scenarios are accepted in `docs/architecture/drivers.md`, whichever comes first
- estimate: medium, $8-18, 30-60 min; a short set of KPIs (turnaround, cost per change, escaped defects, QA pass time) with their source in the cost ledger, the estimates record and the QA run log, each grounded where it can be on a quality attribute scenario, and a report of them at retros, likely with B-114's notebooks
- origin: the user, 2026-12-02, at speed-up-qa's G1
- why: the user, answering the architect's finding that no driver measures the team's turnaround: "let the architect propose a QA scenario (s) on team turn around measures. Later on we will introduce KPI for the project development and some of them should be grounded on QAS"; folded in from the architect's F-02 at speed-up-qa: the cost ledger (`docs/team/agent-runs.csv`) has no run duration, so a QA-engineer-minutes KPI and the time-box overruns (L-40) can be read only from acceptance reports' free text; `agent_costs.py harvest` could add a `minutes` column from each run transcript's first and last message time, and until then each acceptance report states `QA engineer: N min`
- added: 2026-12-02
- closed: change add-team-kpis
- commits: 618092a549030689510f39b5240223c6a62b9214
- date: 2026-12-03

### B-114 The team's stats and analytics as executable Jupyter notebooks
- kind: tooling
- trigger: the change notebook-analytics (wave 7 of the grooming plan of 2026-12-02); before the next retro (R-08) at the latest, since a retro is where the reports are used
- estimate: large, $28-48, 60-130 min; revised at PROPOSE, 2026-12-03 (all eight R-07 charts and a measuring command, the user at the interview); a decision first (`/stack` and an ADR: Jupyter and a plotting library as dev dependencies only, the product staying standard-library at run time; outputs stripped before commit or kept; how a gate executes the notebooks), then notebooks that read the committed records (`docs/team/agent-runs.csv`, `work-records.csv`, `estimates.md`, the transcripts) through `scripts/team/team_lib`, and the R-07 time analysis rebuilt as one; may split into a decision change and a build change
- origin: the user, 2026-12-02, after the grooming after R-07
- why: the user asked to "make all project stats and analytics reports and charts into executable jupyter notebooks to improve both visualization and reproducability"; today the cost and work reports are text tables from `scripts/agent_costs.py`, the estimates are a hand-kept table, and R-07's charts were drawn by one-off scripts, now kept in `docs/team/retro/R-07/scripts/` with a README (their data files stayed in that session's scratchpad); notebooks put the data, the code and the charts in one place anyone can execute again; open points: where notebooks live (a `notebooks/` folder outside the coverage gate, or under `docs/team/`), whether they join the gates (executed with a fixed data snapshot) or stay a retro tool, and which existing text reports they replace
- added: 2026-12-02
- closed: change notebook-analytics
- commits: 7303a706a907424a4d0449047f021ed1b5e07451
- date: 2026-12-03

### B-118 Shorten the busy-database scenarios' real lock waits
- kind: tooling
- trigger: the change shorten-lock-waits (light lane, wave 6 of the grooming plan of 2026-12-02, after the whole-spec review), or QS-11's pack target (150 s without the slow set) is judged at the next retro and missed, or the next change that edits `qa/scenarios/30-storage.md` or `67-task-id-form.md`, whichever comes first
- estimate: small, $3-8, 15-30 min; measure each scenario's time (the runner could print the slowest few), then shorten or merge the `@lock 6` steps where a lock just past `tq`'s busy timeout still shows the refusal, without weakening what each checks
- origin: speed-up-qa, VERIFY (the Lead's measurement), 2026-12-02
- why: after ADR-28 the pack without the slow set took 189 s and 181 s against the assumed 150 s of QS-11; about 24 `@lock 6` steps in the storage and task-ID scenarios (real seconds, which the fake clock cannot move: they wait out or exceed `tq`'s busy timeout) account for most of the rest; the median scenario takes 0.2 s
- added: 2026-12-02
- closed: dropped: done in the light lane as shorten-lock-waits, not through an OpenSpec change; its fix is the commit below (the runner's own install waits 2 s, the 20 steps hold `@lock 3`, ADR-32 proposed; the pack takes 126-130 s)
- commits: c6a02af0363aaeecfedb2976b6055f861bba5ef8
- date: 2026-12-03

### B-94 The workflow `red` task takes parametrized test ids and reports a collection error as red
- kind: tooling
- trigger: the change fix-red-and-guard-commands (light lane, wave 6 of the grooming plan of 2026-12-02); its R-06 condition fired at close-spec-gaps (a red run met a module that failed at import)
- estimate: small, $4-8, 10-25 min; `scripts/flow_red.py` and its tests (a guard and gate script: the Lead's lane)
- origin: add-task-notifications, BUILD, 2026-11-29 (a process finding at G2)
- why: in add-task-notifications the Lead checked failures by hand four times: a node id such as `test_x[= -1-watch_interval_seconds]` is split by the shell into several arguments, and a test module that fails at collection (a new module not written yet, the usual red for a new module) aborts the whole red run, so every other id reads "no test ran"; read the ids from a file or quote them, and count a collection error with the expected import failure as red for each id of that module
- added: 2026-11-29
- closed: dropped: done in the light lane as fix-red-and-guard-commands, not through an OpenSpec change; its fix is the commit below (ids from `@FILE`; a module that fails at import is red and is given by its path, since pytest cannot run a node id inside it)
- commits: 25a544e2a0d7b0d2cfbdbca643e6236da8cb1b8c
- date: 2026-12-02

### B-84 Allow `git ls-files` and `pytest --collect-only` in the maker guard
- kind: tooling
- trigger: the change fix-red-and-guard-commands (light lane, wave 6 of the grooming plan of 2026-12-02), or parked at the grooming after R-06 (L-49; its trigger fired at about one denied call per test-engineer run, but the denied forms were chained reads, heredoc appends and `ruff` without the in-lane options, not this item's two commands); comes back when a change's test-engineer runs average more than two denied calls each, whichever comes first
- estimate: small, $2-5, 10-20 min; a guard script change (Lead lane) and its tests
- origin: review-test-suite (TE-F04, question Q2; the user: not now), 2026-11-28
- why: the hook denied 26 Bash calls in six test-engineer runs; B-74 first gives the agent working replacements, and widening a security guard is worth it only if denials stay
- added: 2026-11-28
- closed: dropped: done in the light lane as fix-red-and-guard-commands, not through an OpenSpec change; its fix is the commit below
- commits: 25a544e2a0d7b0d2cfbdbca643e6236da8cb1b8c
- date: 2026-12-02

### B-106 A devops engineer on the team: its agent definition and skill
- kind: tooling
- trigger: the change add-devops-engineer (wave 5 of the grooming plan of 2026-12-02); its PROPOSE interview settles an advisory role or its own write lane
- estimate: medium, $10-20, 30-60 min; one agent file, one skill, the roster row and tier, the lane and its guard if it writes, and the team-docs test; comparable to tune-test-engineer-briefs ($8.46) and improve-review-tooling ($15.32)
- origin: the user, 2026-12-01, during the INTAKE of close-spec-gaps
- why: the user asked to "work on the skill and agent definition of a devops engineer"; the team has no role for the build, packaging, install and environment work (uv, the installed `tq`, WSL, the gate and workflow scripts), which the Lead does today; settle at PROPOSE what the role owns, its write lane, its tier and which phase starts it
- added: 2026-12-01
- closed: change 2026-12-02-add-devops-engineer
- commits: 5914d7e175b4c1520f3ede9aa7d20bfef9812333
- date: 2026-12-02

### B-90 The code reviewer reads far more than the diff it reviews
- kind: tooling
- trigger: the change add-devops-engineer (wave 5 of the grooming plan of 2026-12-02), or parked at the grooming after R-06 (L-49; R-06 measured $0.79 to $1.02 per code-review run, $0.86 on average, under the $1.02 that raised it); comes back when a change's code reviews average above $1.20 a run, whichever comes first
- estimate: small, $3-6, 15-30 min; the reviewer's brief and agent file (what to read, when to widen), measured against its runs
- origin: fix-red-ids-and-qa-commands, G2 (the user), 2026-11-29
- why: the user: "it looks like code reviewer still reaches for far more content that it actually needs to review (still inefficient localization instructions or diffs?)"; in this change its two runs used 1,167,721 tokens ($2.05, $1.02 per run), against 441,679 for the prompt auditor's two runs, and each listed several widenings (whole files, other tests) beyond the diff; find whether the brief, the diff (full files instead of hunks) or the agent file's reading rules cause it
- added: 2026-11-29
- closed: change 2026-12-02-add-devops-engineer
- commits: 5914d7e175b4c1520f3ede9aa7d20bfef9812333
- date: 2026-12-02

### B-107 Turn the lessons record into skills, the natural way for the team to learn
- kind: tooling
- trigger: the change lessons-into-skills (wave 5 of the grooming plan of 2026-12-02); it may split into a decision change and a build change at its PROPOSE
- estimate: large, $20-40, 60-120 min; 53 lessons to sort into existing skills, new skills or records only, the `applied in` lines and ADR-20's format updated, and `tests/unit/test_team_docs.py`; comparable to fix-lead-commands ($17.85) and improve-qa-runner ($23.08); may be split into two changes at the grooming
- origin: the user, 2026-12-01, during the INTAKE of close-spec-gaps
- why: the user asked to "convert lessons to skills (which is a natural way to learn)"; today a lesson lives in `docs/team/lessons.md` with its evidence and is applied in agent, skill and command files (ADR-20), so an agent learns it only where it was copied; a lesson written as, or into, a skill loads when the work it is about starts; settle at PROPOSE which lessons become skills, what stays as evidence, and whether ADR-20 changes (an ADR)
- added: 2026-12-01
- closed: change 2026-12-02-lessons-into-skills
- commits: bbd6615cdc29d708fa0a28da7f8c5cb9df2a54e6
- date: 2026-12-02

### B-112 Build the notifier the user chose: phone and desktop notices at every point the team waits
- kind: tooling
- trigger: the change build-notifier (wave 5 of the grooming plan of 2026-12-02), after choose-notification-channel's ADR
- estimate: large, $18-34, 60-125 min; revised at choose-notification-channel from $16-30, 50-110 min for ADR-27's added work (escaping and length, timeouts, the file check, the watchdog's host outliving the terminal); ADR-27's choices: a Telegram bot through `urllib` (the Pushover fallback is B-116, not part of this build), a healthchecks.io check pinged by the watchdog, the token, chat ID and ping URL in an owner-only TOML file under `$XDG_CONFIG_HOME` (default `~/.config`); first the user's 30-minute spike (ADR-27, Consequences; the user's time, not in the range), then the notifier script (standard library, every text escaped and cut to 4096 characters, every request with a timeout, the token never printed, a file with any group or others bit or another owner refused, `XDG_CONFIG_HOME` pinned in the tests), the lifecycle's call sites (interview, G1, G2, grooming brief, escalations, a request to clear the session or start the next change), the watchdog with its false-alarm rule (ping only while a session runs, or quiet hours) started from a host that outlives the terminal, the two adapter settings, and tests on a fake channel; the user decides there whether a permission rule denies the agents reading the secret file
- origin: split from B-109 at the grooming of 2026-12-02 (the backlog research: a decision change, then a build change)
- why: B-109's build half: the user often misses the moment the team needs them, and time is wasted; the channel and the secret's home come from choose-notification-channel's ADR
- added: 2026-12-02
- closed: change 2026-12-02-build-notifier
- commits: 1d1c5b504fafd840f373603a30a9a910c7dc89f8
- date: 2026-12-02

### B-119 Fix the findings of the whole-spec review of 2026-12-02
- kind: spec
- trigger: the change close-spec-review-findings (wave 5 of the grooming plan of 2026-12-02, after the whole-spec review), or the next change that edits the due-expressions, task-storage, task-completion, task-removal, task-purge, failure-reporting, task-capture or task-show spec, whichever comes first
- estimate: medium, $14-28, 45-90 min; like close-spec-gaps ($18.80, 75 min): spec text and scenarios across about ten specs with their Gherkin and tests, no product code expected (the Lead's probes of 2026-12-02 found the code already behaves as each proposal says)
- origin: spec-review 2026-12-02 (`docs/reviews/spec-review/2026-12-02-all.md`), accepted by the user as proposed
- why: F-01 (major): a full date in the past without a time of day (`--due 2020-01-01`) falls under no requirement, because "A due time must be in the future" excludes every date-only input and "Default time for date-only input" covers only today; narrow the exclusion and add a scenario (today `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.`, status 1); F-02: task-storage's "on the first run the system SHALL create the data location" sits in the crash requirement and contradicts `watch --once` and the configuration-file failure creating nothing; move it to "Tasks are kept in the data location" and say which commands create it (`list`, `when` and `--help` do today); F-03: due-expressions' "Impossible calendar value" belongs under "A date or time outside the calendar or the clock lists the accepted forms" and should check the `is not a real date and time.` line; F-04: for `done`, `undo`, `rm`, `restore` and `purge`, specify several unknown IDs (today one line, `tq: There is no task #7. There is no task #8.`) and that unknown IDs are refused before tasks in the bin or not in it (today `tq done 2 7` with #2 in the bin names only #7); F-05: write the exit status (1 or 2) where it is known instead of "non-zero", at least where the requirement's own scenarios pin it; F-06: move the reminder counting of a watch cut off by a closed pipe from failure-reporting into task-reminders; F-07: task-capture defines the due time in the confirmation twice (line 10 and "Confirmation names the interpreted due time"), keep the second; F-08: task-show's Purpose names only showing tasks, not the task ID form, its ID limit and the command-name hint
- added: 2026-12-02
- closed: change 2026-12-02-close-spec-review-findings
- commits: bca907c7007e38c96132ad7fffbdae182dac4abb
- date: 2026-12-02

### B-40 One place to describe the repository's structure: merge the profile's paths with `STRUCTURE.md`
- kind: decision
- trigger: the next grooming, which places it in the plan (the user, at the grooming of 2026-12-02), or parked at the grooming of 2026-11-29 (L-49); comes back when a change has to edit both `docs/team/profile.md`'s Paths and `STRUCTURE.md` for the same path, whichever comes first
- estimate: medium, $12-22, 25-50 min
- origin: user request during add-work-records, 2026-11-27
- why: `docs/team/profile.md` (Paths, Scripts) and `STRUCTURE.md` both describe where things live, so every new file is described twice and they can drift (add-work-records had to add the work records and the cost script to both); the user likes the `STRUCTURE.md` format and wants one source; keep ADR-17's split: the reusable team core names no project facts and reads them through the profile, so the merged source must still give the agents named keys (source, tests, specs, user-visible text, guard and gate scripts, scripts by role) that `tests/unit/test_team_profile.py` and the maker guard can check; options include the profile pointing into `STRUCTURE.md` by named anchors, `STRUCTURE.md` carrying the named keys itself and the profile keeping only product, gates and safety, or one generated from the other; decide with `/architect decide` (it changes ADR-17's adapter), then fold the test of each into one
- added: 2026-11-27
- closed: dropped: merged into B-45 at grooming; no work in this repository
- date: 2026-12-02

### B-109 Notify the user, on the phone and the desktop, when the team needs them
- kind: tooling
- trigger: the change choose-notification-channel (wave 5 of the grooming plan of 2026-12-02); the user rates it important
- estimate: large, $20-40, 60-150 min; a `/stack` comparison of channels (a messenger bot such as Telegram, a push service such as ntfy or Pushover, email) against reliability, phone and desktop reach and setup cost, then an ADR, the notifier script with its secret kept out of the repository, the hooks or lifecycle steps that call it, and tests with a fake channel; may split into a decision change and a build change at the grooming
- origin: the user, 2026-12-02, during polish-task-id-form
- why: the user said: "explore, select and implement the notification tool, which the AI would use to notify me that my involvement is needed such as: answer interview, clear the session, start next change, approve/apply/accept, look at the found issue or a malfunction (e.g. claude API is unreacheable, connection broken, a dangerous activity is identified etc.); notification should come to my phone and also draw my attention on the desktop, it should contain enough information to brief me on the subject before I come to the AI terminal; the notification channel must b reliable, and ideally use a messenger, maybe email... this item is important since currently I often miss the time I am needed by AI and time is wasted"; so a notification carries a short brief (what is asked, which change and phase, the options and the Lead's recommendation), reaches the phone and the desktop, and is sent at every point where the team waits for the user: the PROPOSE interview, G1, G2, a grooming's plan brief, an escalation, a request to clear the session or start the next change, and a failure the team cannot fix itself (the API unreachable, a broken connection, a dangerous action stopped by a guard); the sending must not need the Claude session to be alive for the failure cases
- added: 2026-12-02
- closed: change 2026-12-02-choose-notification-channel
- commits: 64e061955dc82c895e2eaa74eefbf97b71d1f687
- date: 2026-12-02

### B-110 Cut QA's wall time: no full pack of the QA engineer's own, and the real-time scenarios off the default pass
- kind: tooling
- trigger: the change speed-up-qa (wave 5 of the grooming plan of 2026-12-02)
- estimate: large, $20-38, 70-140 min; with B-111, at PROPOSE of speed-up-qa (the fake clock and slow set combined, and B-101's two runner extras kept in, the user); before: medium, $14-29, 45-90 min; with B-101 and B-111, a decision first on the clock (a test-only clock hook in the product, or a clock-faking tool), then the qa-engineer agent file and the `/qa` command (the QA engineer runs the gaps' scenarios by ID; `qa-end` runs the pack), and in the QA runner a slow set or a fake clock for the scenarios that wait on real time, with its tests
- origin: retro R-07, 2026-12-02 (the time analysis)
- why: in the six changes of R-07 the QA engineer's runs took 135 of 403 G1-to-G2 minutes and the scripted passes 113 (17 passes, median 9 min); the QA engineer ran the whole pack itself, which `qa-end` runs again (split-due-expressions: two full passes and a 64-minute run against a 20-minute box); seven scenarios that wait on real time (QA-191, QA-127, QA-128, QA-153, QA-174, QA-129, QA-175: the watch loop, overdue marking, lock waits) take 610 of a full pass's 747 seconds, the median scenario 0.2 s; running them only when the watch, due or storage area changes, or on a fake clock, would take a pass from about 12.5 to about 2.5 minutes; merged from B-101 (Let QA move the clock for the installed `tq`, and set `XDG_DATA_HOME` values): B-92's 60-second cap on one command makes the watch-loop scenarios (QA-127 to QA-129, about 3.5 minutes of the pack) and QA-153 (65 s) wait on real due times; the installed `tq` reads the real clock, so a runner directive cannot move it without a product hook or a tool that fakes time for a process; `@env XDG_DATA_HOME` values (empty, relative) stay refused because they touch the data-home safety rule (L-47), although the runner's `HOME` is a sandbox; added at improve-qa-runner (QA run R-30): the toast's title and text are not visible to a scenario (the fake `powershell.exe` could echo its input where the runner can read it), expected output cannot name a run of n digits (QA-171 to QA-173 check `#<ANY>`), and QA-174 and QA-175 wait 62 s each on the real clock
- added: 2026-12-02
- closed: change 2026-12-02-speed-up-qa
- commits: d36eb0711937b18713054a9729202021d70f3bc7
- date: 2026-12-02

### B-111 The scripted QA pass selects too much for test-only and spec-only changes
- kind: tooling
- trigger: the change speed-up-qa (wave 5 of the grooming plan of 2026-12-02)
- estimate: small, $4-9, 15-30 min; `qa/areas.json`'s rules for specs and new modules, the selection in `scripts/qa_lib`, and their tests
- origin: retro R-07, 2026-12-02 (the time analysis)
- why: a new source module not yet in `qa/areas.json` (close-spec-gaps' `quoting.py`) and any spec change make the pass run every scenario, so split-due-expressions, which changed no product code, ran all 200 scenarios three times; a delta's capabilities could select their areas through `capabilities`, and a new module could be refused at the gate until it is mapped
- added: 2026-12-02
- closed: change 2026-12-02-speed-up-qa
- commits: d36eb0711937b18713054a9729202021d70f3bc7
- date: 2026-12-02

### B-101 Let QA move the clock for the installed `tq`, and set `XDG_DATA_HOME` values
- kind: tooling
- trigger: parked at improve-qa-runner and again at the grooming after R-06 (L-49); comes back when the QA scripted pass takes more than 12 minutes, or a QA run reports the data-home cases as not covered again
- estimate: medium, $10-20, 30-60 min; needs a decision first (a test-only clock hook in the product, or a clock-faking tool such as libfaketime)
- origin: improve-qa-runner, 2026-11-30 (split from B-92)
- why: B-92's 60-second cap on one command makes the watch-loop scenarios (QA-127 to QA-129, about 3.5 minutes of the pack) and QA-153 (65 s) wait on real due times; the installed `tq` reads the real clock, so a runner directive cannot move it without a product hook or a tool that fakes time for a process; `@env XDG_DATA_HOME` values (empty, relative) stay refused because they touch the data-home safety rule (L-47), although the runner's `HOME` is a sandbox; added at improve-qa-runner (QA run R-30): the toast's title and text are not visible to a scenario (the fake `powershell.exe` could echo its input where the runner can read it), expected output cannot name a run of n digits (QA-171 to QA-173 check `#<ANY>`), and QA-174 and QA-175 wait 62 s each on the real clock
- added: 2026-11-30
- closed: dropped: merged into B-110 at grooming; no work in this repository
- date: 2026-12-02

### B-01 The due-expression capability: split task-capture, settle the wording, move the time-zone scenario, decide the autumn overlap
- kind: spec
- trigger: the change split-due-expressions (wave 3 of the grooming plan of 2026-11-30), or before adding or changing any due-time form, whichever comes first
- estimate: large, $28-50, 30-80 min; raised at the grooming after R-06 for the storage split (F-04 of 2026-11-30)
- origin: spec-review 2026-11-24 (cohesion)
- why: 14 of its 22 requirements are due-expression grammar, shared with `tq when`; a grammar change edits the 320-line add spec; the whole-spec review of 2026-11-27 (F-05) found it again at 340 lines and also proposed moving "Durable and atomic storage" next to failure-reporting; the user chose to keep it in the backlog rather than split during the B-21 + B-19 + B-31 change; merged from B-02 (Settle store and due-input wording across the specs): the store is called storage, task database and data location; the typed due text is called due value and due expression; merged from B-55 (Move the time-zone-change scenario to task-list): task-capture's "Due time keeps its meaning when the time zone changes" checks `tq list` output, which task-list owns; the date format ("adding the year only when it is not the current year") is also stated three times (confirmation, list, `when`); move the scenario under task-list and consider one shared statement of the format; merged from B-58 (Say which instant a repeated local time means (the autumn daylight-saving overlap)): settle-add-and-due-behavior specifies the spring gap (a skipped time moves forward) but not the autumn overlap: `2027-10-31 02:30` in Europe/Berlin happens twice, and no scenario says whether the first or the second instant is stored; decide, then add a requirement and a scenario; the whole-spec review of 2026-11-28 (`docs/reviews/spec-review/2026-11-28-all.md`, accepted by the user and deferred here): F-01 found the split again at 489 lines (29 requirements, about 17 of them grammar), with the list of what moves and what stays in task-capture; F-07 found the due-time display format stated three times again, and task-capture's "Display times in local time" overlapping task-list's "Show due times in local time"; F-09: "An offset of zero is read like any other time that is not in the future" but its scenario expects "must be in the future" while past dates get "is in the past", so make the two agree or say the zero offset has its own message; F-12: "Future absolute due time", "Slash separated year-first date", "T separator between date and time" and "One-digit hour" set no local date and turn false after 5 March 2027, so give each a GIVEN date; F-13: "accepted forms" against "accepted due formats", and "storage" against "the task database"; the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`, deferred here at the grooming after R-06): F-02 found the undated 2027 scenarios again; F-04 found task-capture at 527 lines (31 requirements) doing three jobs and proposed, besides the due-expression capability, moving "Tasks are kept in the data location" and "Stored tasks survive interrupts and crashes" into a storage capability that every command shares, leaving task-capture the `add` command line and its confirmation; F-06: task-capture's Purpose names neither the data location nor the shared grammar, moot once the spec is split
- added: 2026-11-24
- closed: change 2026-12-02-split-due-expressions
- commits: 5be8f01d735a682cc53c1eedf04e679ef969f48e
- date: 2026-12-02

### B-105 Hint the command when a task ID comes first: `tq 3 done`
- kind: feature
- trigger: the change polish-task-id-form (wave 3 of the grooming plan of 2026-12-01), or the first user report of typing `tq 3 done` (or another command after an ID), or the next change to the task ID form, whichever comes first
- estimate: small, $4-9, 15-30 min; a task-show scenario and one extra usage line, built as `format_dash_title_hint` builds add's
- origin: UX review of reschedule-and-duplicate, 2026-12-01 (F-04, minor)
- why: now that a command can start with task IDs, `tq 3 done` gives `argument ID: 'done' is not a task ID. Write the number, like 3 or #3.`, which tells the user to write a number they wrote and does not point to the command they meant; when a word after the IDs is a command name, a last line such as `tq: to run done on these tasks, write: tq done 3` would; it is new user-visible text no scenario states, so it needs a spec change
- added: 2026-12-01
- closed: change 2026-12-02-polish-task-id-form
- commits: f93b586b9fcd3307ed2f3958976874ad15d15827
- date: 2026-12-02

### B-104 Reads that take the write lock: `tq 3` and purge's listing wait for a busy database where `tq list` does not
- kind: code
- trigger: the change polish-task-id-form (wave 3 of the grooming plan of 2026-12-01), or the next change that touches `storage/connection.py` or `TaskStore.find`, or a defect of `tq <ID>` failing as busy, whichever comes first
- estimate: small, $3-8, 10-25 min; a read-only transaction helper in `connection.py` (deferred `BEGIN`), used by `find` and `erasure.bin_tasks`, with a storage test under another connection's write lock
- origin: code review of reschedule-and-duplicate, 2026-12-01 (F-05, minor, a hypothesis)
- why: `TaskStore.find` reads the named tasks inside `transaction()`, which is `BEGIN IMMEDIATE`, so the read-only `tq 3` waits for, and can fail on, another program's write lock, while `tq list` reads without one; `erasure.bin_tasks` (purge's listing) does the same; a deferred read transaction gives `load_tasks`'s chunked reads one snapshot without the lock
- added: 2026-12-01
- closed: change 2026-12-02-polish-task-id-form
- commits: f93b586b9fcd3307ed2f3958976874ad15d15827
- date: 2026-12-02

### B-108 The parser's own lines: `unrecognized arguments:` prints control characters raw, `ignored explicit argument` quotes with `repr`
- kind: code
- trigger: the change polish-task-id-form (wave 3 of the grooming plan of 2026-12-01, placed at the CLOSE of close-spec-gaps: it touches the command line's usage errors), or the first report of a garbled terminal after a mistyped option, whichever comes first
- estimate: small, $3-8, 10-25 min; one requirement sentence and a scenario in program-help, the parsers' `error` calls in `cli/` escaping each listed word with `quoted`'s rule but no quotes
- origin: code and UX reviews of close-spec-gaps, 2026-12-02 (seen in passing, and F-01's last bullet)
- why: close-spec-gaps made every message of `tq` that names a typed value escape its control characters (`quoted`), but the command-line parser's own `unrecognized arguments: <words>` line (`tq purge --ye 1`, `tq add`'s `unrecognized arguments:` at `cli/capture_parsers.py:141`) lists the words as given, so `tq list $'\x1b[2J'` still sends an escape sequence to the terminal; the spec now says the parser's own wording keeps its form, so escaping them needs a spec sentence and a scenario; and argparse's `argument --done: ignored explicit argument "don't"` (`tq list --done="don't"`, any store-true option given a value) quotes with `%r`, double quotes for an apostrophe (code review rerun of close-spec-gaps, F-01); a `cli/` override of the parser's `error` could route both through `quoted`
- added: 2026-12-02
- closed: change 2026-12-02-polish-task-id-form
- commits: f93b586b9fcd3307ed2f3958976874ad15d15827
- date: 2026-12-02

### B-103 Start-up of `tq watch --once` is above RK-01's 45 ms trigger: re-measure the installed command and decide
- kind: decision
- trigger: the change check-hook-startup (wave 3 of the grooming plan of 2026-12-01)
- estimate: small, $3-8, 10-25 min; ADR-14's spike method (installed command, 50 runs, median and p95), then RK-01's planned answer (lazy-import `cli.capture`) or a new threshold
- origin: G2 of polish-cli-wording, 2026-12-01 (RK-01)
- why: the Lead's check during polish-cli-wording measured `tq watch --once` at a median of 62 ms in the working tree and 71 ms at HEAD, by a quicker method than ADR-14's spike (which measured 37.8 ms at add-task-notifications); both are above RK-01's 45 ms trigger and near QS-06's 50 ms for the prompt hook (B-07), so either the method differs or start-up grew in the changes since; measure the installed command as the spike did, and lazy-import `cli.capture` if the median is above 45 ms
- added: 2026-12-01
- closed: change 2026-12-02-check-hook-startup
- commits: 4221ef1b1dd32e81ed448f3c39f4becbeeb7cedd
- date: 2026-12-02

### B-102 Two small wording leftovers of polish-cli-wording: the piped empty title answer and the priority refusal's quotes
- kind: spec
- trigger: the change close-spec-gaps (wave 3 of the grooming plan of 2026-11-30), placed at the CLOSE of polish-cli-wording
- estimate: small, $2-5, 5-15 min; one requirement sentence and a scenario each, or a decision to keep
- origin: QA run R-31 (observation 1) and the G2 of polish-cli-wording, 2026-12-01
- why: (1) `printf '\n' | tq add` writes `Title: tq: A title is required.` on one line of standard error: the spec ends the prompt's line only when the input has no line end, and a terminal's echo hides it, but a piped answer leaves the error on the prompt's line; decide whether the prompt's line is always ended; (2) the priority refusal quotes the word with Python's repr (`Unknown priority "don't"`, `'urgent'` otherwise), unlike the other messages' single quotes
- added: 2026-12-01
- closed: change 2026-12-02-close-spec-gaps
- commits: 3415732e50bac9e236387ff8ab83e9348bfa417b
- date: 2026-12-02

### B-69 Spec gaps from the whole-spec review of 2026-11-28: view tie order, duplicated rules, error messages
- kind: spec
- trigger: the change close-spec-gaps (wave 3 of the grooming plan of 2026-11-30), or the next change that edits the task-list, task-capture or task-priority spec, whichever comes first (it fired at reopen-and-purge, which edited task-capture; the grooming of 2026-11-29 kept it in close-spec-gaps by the user's wave order)
- estimate: medium, $10-20, 20-45 min; raised at the grooming after R-06 (F-05, F-08, F-12, F-13 of 2026-11-30)
- origin: spec-review 2026-11-28 (`docs/reviews/spec-review/2026-11-28-all.md`), accepted by the user and deferred
- why: F-02 (major, coverage gap): task-list's done and bin views order "most recently completed first and then highest ID first" (and the same for removal), but the tie-break is never exercised, though every `tq done 1 2` or `tq rm 1 2` hits it; add one scenario per view; F-08: when the priority shows in the confirmation is defined in both task-capture ("followed by `  [<priority>]` when the priority is not medium") and task-priority; keep it in task-priority; F-10: the empty prompt answer is defined under both "Prompt for a missing title" and "Reject an empty title"; keep it under the second; F-11: "Impossible calendar value", "Priority number out of range" and "Priority option without a value" check only the exit status, though their requirements say the error lists the accepted forms or values; add the message to each, and say which error `-p` without a value gives; added at the grooming after R-06 from the whole-spec review of 2026-11-30 (`docs/reviews/spec-review/2026-11-30-all.md`; its F-03 and F-07 repeat F-11 and F-02 above): F-05, task-removal's Purpose says purge erases only after a confirmation, but `--yes` erases without one; F-08, purge says nothing about abbreviated options and watch has no scenario for one (both are refused today: `tq purge --ye 1` and `tq watch --onc` exit 2), so add scenarios such as `tq purge --ye 1` refused with the bin unchanged; F-12, `done`'s requirement lacks "Text that is not a task ID, and no ID at all, are usage errors", and its scenarios and rm's and restore's "No ID given" allow any non-zero status where undo and rm pin 2; F-13, failure-reporting names the key `project.version` and an undefined "configuration file of the installed `tq`": name the observable and define the file once in user terms; and F-02's task-list scenario "Titles line up" adds a 2027 due time with no local date set
- added: 2026-11-28
- closed: change 2026-12-02-close-spec-gaps
- commits: 3415732e50bac9e236387ff8ab83e9348bfa417b
- date: 2026-12-02

### B-95 Reschedule a task with `tq <id> --due <value>`, and duplicate one with `tq dup <id> --due <value>`
- kind: feature
- estimate: large, $25-45, 50-100 min; one or two capabilities (a new command, a bare-ID command form, a due change and a copy in storage, help); comparable to reopen-and-purge (two commands, $28.87, 65 min); after B-93, since `cli/parsers.py` has no room (RK-12)
- closed: change 2026-12-01-reschedule-and-duplicate
- commits: f5a7eb308932b9611be55d47bd4a3877a5f3955c
- date: 2026-12-01

### B-93 Split `render.py` and `cli/parsers.py` by job before the next wording change
- kind: code
- estimate: small, $4-8, 10-25 min; a move of functions into one or two new presentation modules, with the README tree and the layer tests
- closed: change 2026-12-01-polish-cli-wording
- commits: dd2d857b07344c67851669b572e5933800a1dea8
- date: 2026-12-01

### B-61 Polish the command-line wording that settle-add-and-due-behavior moved or touched
- kind: spec
- estimate: medium, $15-28, 30-60 min; raised at the grooming after R-06 (F-09 of 2026-11-30, the data-folder wording)
- closed: change 2026-12-01-polish-cli-wording
- commits: dd2d857b07344c67851669b572e5933800a1dea8
- date: 2026-12-01

### B-63 Five minor points from the fixes-pass code review of settle-add-and-due-behavior
- kind: code
- estimate: medium, $8-15, 15-35 min
- closed: change 2026-12-01-polish-cli-wording
- commits: dd2d857b07344c67851669b572e5933800a1dea8
- date: 2026-12-01

### B-86 Command-level spec gaps: `tq --help`, an unknown command, and `tq when` with no words
- kind: spec
- estimate: small, $5-10, 15-30 min; raised at the grooming after R-06 (F-01 of 2026-11-30, per-command `--help`)
- closed: change 2026-12-01-polish-cli-wording
- commits: dd2d857b07344c67851669b572e5933800a1dea8
- date: 2026-12-01

### B-99 Settle three small wording and documentation gaps QA found: `-p 01`, a weekday with a date, and `tq when -p`
- kind: spec
- estimate: small, $2-4, 5-10 min; one README line, one usage hint, and a decision on `-p 01`
- closed: change 2026-12-01-polish-cli-wording
- commits: dd2d857b07344c67851669b572e5933800a1dea8
- date: 2026-12-01

### B-92 Give the QA runner a pseudo-terminal, a many-task database and long-ID tokens
- kind: tooling
- estimate: medium, $10-18, 30-60 min; runner directives in `scripts/qa_lib/` and their tests, with `qa/README.md`; raised at add-task-notifications for the fake `powershell.exe` directive, and at settle-database-failures for four storage directives
- closed: change 2026-11-30-improve-qa-runner
- commits: 20d1b1fe0fd182091fcd5c140e0b40db223227f5
- date: 2026-11-30

### B-77 Shared test support: a CLI runner, one git-repository helper, the QA fakes and the hook payloads
- kind: tooling
- estimate: medium, $6-12, 15-30 min; a refactoring of test helpers
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-48 Layer tests check the allowed edges, not a list of forbidden imports
- kind: tooling
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-96 Point the `/mnt` tests at a location the user cannot create
- kind: tooling
- estimate: small, $2-5, 5-15 min; one constant in `tests/support/steps_common.py` and the tests that use it
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-100 Find why `tq watch` once did not end within 20 s of Ctrl-C in the gate
- kind: code
- estimate: small, $3-6, 10-25 min; a stress run under workers, then a fix in the test or a defect for the product
- closed: change 2026-11-30-tidy-test-support
- commits: 441ca93066b97701dbdc2d40376aa2eeaf0b7ffa
- date: 2026-11-30

### B-75 Assign each check to the lowest layer that can make it, and cut the duplicated end-to-end tests
- kind: tooling
- estimate: large, $12-22, 25-50 min; a rule change and 73 test cuts, each proven by a mutation
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-82 Trim the guard tables: values checked twice and cases that cannot fail on their rule
- kind: tooling
- estimate: medium, $5-10, 15-30 min; watched test files
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-83 Make the weak guard and sandbox tests able to fail
- kind: tooling
- estimate: small, $2-4, 10-20 min
- closed: change 2026-11-30-slim-test-layers
- commits: 5b4a18d8ab2b149e09f9c9173b3d2a79f1483b65
- date: 2026-11-30

### B-78 Run the gate's pytest faster: parallel workers (pytest-xdist, development only) and test sets that run only when their own area changes
- kind: decision
- estimate: large, $14-26, 30-60 min; `/architect decide`, then adoption; the area sets add the test layout move and per-area coverage
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-79 Shorten the tests' real waits, keeping each check
- kind: tooling
- estimate: medium, $5-10, 15-30 min; test edits with a mutation each
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-80 Test a script through `main(argv)` in-process, with one subprocess test per script
- kind: tooling
- estimate: medium, $6-12, 15-30 min; a rule in `testing.md` and three watched test files
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-81 Small cuts in the QA and workflow tests
- kind: tooling
- estimate: small, $1-3, 5-15 min
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-97 QA verifies the fix of D-13 (a newer database under another program's write lock)
- kind: code
- estimate: small, $1-2, 2-5 min; one scenario (QA-149) in the next QA run's pack
- closed: change 2026-11-30-speed-up-test-suite
- commits: 1b93b3f78a327df2b18507ad6390d4ba390b375f
- date: 2026-11-30

### B-68 Give a damaged task database its own scenario and advice
- kind: spec
- estimate: medium, $11-20, 25-50 min; done with B-71 and B-85 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-71 Decide whether a reader waits for another program's write lock
- kind: spec
- estimate: small, $5-16, 10-45 min; done with B-68 and B-85 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-85 The data location and its `/mnt` refusal: define the term, name the stream, cover every command, update the Purpose
- kind: spec
- estimate: small, $4-8, 10-25 min; done with B-68 and B-71 as one change
- closed: change 2026-11-30-settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- date: 2026-11-30

### B-91 Delete the real-data guard that no hook runs
- kind: tooling
- estimate: medium, $6-12, 20-40 min; about 1,190 lines removed (scripts and tests)
- closed: dropped: done in the light lane as delete-real-data-guard, not through an OpenSpec change; its fix is the commit below
- commits: 9df6c09e9bb0cdc4d681cd350356cc2506383795
- date: 2026-11-30

### B-70 Decide terminal notifications: run ADR-14's start-up spike, then accept or revise ADR-14
- kind: decision
- estimate: medium, $8-16, 20-45 min; done with B-07 as one change (L-50)
- closed: change 2026-11-30-add-task-notifications
- commits: f072391d5f715a10832a3d76142df51de9868819
- date: 2026-11-30

### B-07 Terminal notifications: prompt hook and `tq watch`
- kind: feature
- estimate: large, $30-52, 60-120 min; the whole wave with B-70 (L-50)
- closed: change 2026-11-30-add-task-notifications
- commits: f072391d5f715a10832a3d76142df51de9868819
- date: 2026-11-30

### B-16 Reopen a done task
- kind: feature
- estimate: medium, $10-18, 20-45 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-15 `purge`: delete from the bin for good
- kind: feature
- estimate: medium, $12-22, 25-50 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-49 Task-state transition rules belong in the domain
- kind: code
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-62 One way to add a task in the service
- kind: code
- estimate: small, $5-11, 10-30 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-52 Spec gaps in removal, completion and priority
- kind: spec
- estimate: medium, $15-28, 30-60 min
- closed: change 2026-11-29-reopen-and-purge
- commits: 5c87601a10e11b218945ca205536ab505695eb03
- date: 2026-11-29

### B-87 The red task cannot match a parametrized test id that holds a space
- kind: tooling
- estimate: small, $2-5, 10-20 min; a fix to the red judge's reading of pytest's summary, with its test
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-88 Give the QA engineer a table of the commands its hook denies, with replacements
- kind: tooling
- estimate: small, $2-4, 10-15 min; a table in the QA agent file, and the `qa-bash` mode in `tests/unit/test_maker_commands.py`
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-89 The real-data guard runs the product against a test database instead of asking
- kind: tooling
- estimate: small, $3-6, 10-20 min; the real-database mode rewrites the command instead of asking, asks only for the real data home, with its tests and the safety docs
- closed: change 2026-11-29-fix-red-ids-and-qa-commands
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
- date: 2026-11-29

### B-74 Brief the test engineer with the files, design sections and signatures it needs
- kind: tooling
- estimate: medium, $6-12, 20-45 min; instruction files only, with a prompt audit
- closed: change 2026-11-29-tune-test-engineer-briefs
- commits: 59cb5f327dee1298fedc76e92032cee583bdc4ce
- date: 2026-11-29

### B-76 Cap a test-engineer run at about 8 test files and split a mechanical migration by layer
- kind: tooling
- estimate: small, $2-5, 10-20 min; a grouping rule in the lifecycle
- closed: change 2026-11-29-tune-test-engineer-briefs
- commits: 59cb5f327dee1298fedc76e92032cee583bdc4ce
- date: 2026-11-29

### B-67 Review the test suite and the test engineer's work to cut testing time, test count and cost without losing quality or coverage
- kind: tooling
- estimate: medium, $12-24, 30-60 min
- closed: change 2026-11-28-review-test-suite
- commits: 2829b78c9c9aa7e7d917bb77ea822f9a2d107da8
- date: 2026-11-28

### B-72 Adopt ADR-23: run the lifecycle's scripted steps as named tasks in one guard script
- kind: tooling
- closed: change 2026-11-28-add-workflow-script
- commits: 12a08b8ff9fadedd1c771819bccea24e12f55617
- date: 2026-11-28

### B-66 Choose a lightweight CI/CD engine that runs the team's workflow instead of the Lead
- kind: decision
- closed: change 2026-11-28-choose-workflow-engine
- commits: 875a64f962db5ad056f2fb858797059ce572a2e7
- date: 2026-11-28

### B-20 Close the QA runner's gaps: lock holding (verifies D-09), the data path and `/mnt`, sandbox imports
- kind: tooling
- closed: change 2026-11-28-close-qa-runner-gaps
- commits: 3b401039d73941a8d952d083fed05d2042d22185
- date: 2026-11-28

### B-11 Spec-review tooling: the noisy heuristic, a known-and-accepted list, the calibration bar, saved reports
- kind: tooling
- closed: change 2026-11-28-improve-review-tooling
- commits: 46cdd6a3b6414af6b6c7c74c0ec91847d2411498
- date: 2026-11-28

### B-60 Decide whether the prompt audit gets its own agent and skills
- kind: decision
- closed: change 2026-11-28-improve-review-tooling
- commits: 46cdd6a3b6414af6b6c7c74c0ec91847d2411498
- date: 2026-11-28

### B-46 Fix the Lead's commands: review-diff path filter, small script fixes, half-done harvest, estimates test, backlog listing, guard false positives
- kind: tooling
- closed: change 2026-11-28-fix-lead-commands
- commits: c1faaaba4cea20a0ac2879a70b8891278edf2101
- date: 2026-11-28

### B-36 Every outstanding defect names its backlog item
- kind: tooling
- closed: change 2026-11-28-fix-lead-commands
- commits: c1faaaba4cea20a0ac2879a70b8891278edf2101
- date: 2026-11-28

### B-65 Recognize storage failures by SQLite's error codes once Python 3.11 is the floor
- kind: code
- closed: change 2026-11-27-use-sqlite-error-codes
- commits: 271ad18841ce478bd86db511757cd80b78d19ff1
- date: 2026-11-27

### B-64 Route every read of external persistent data through storage, and keep the version in one configuration file
- kind: decision
- closed: change 2026-11-27-route-external-reads-through-storage
- commits: 2698bda2497845d958f8ab2736890ab24a662752
- date: 2026-11-27

### B-59 The version number lives in one configuration file and is substituted everywhere
- kind: tooling
- closed: dropped: merged into B-64 at grooming, by the user's choice; no work in this repository
- date: 2026-11-27

### B-04 A formatter hook
- kind: decision
- closed: dropped: its trigger never fired in 15 archives: the format gate catches drift and every maker runs the gates; no work in this repository (grooming 2026-11-27)
- date: 2026-11-27

### B-02 Settle store and due-input wording across the specs
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-55 Move the time-zone-change scenario to task-list
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-58 Say which instant a repeated local time means (the autumn daylight-saving overlap)
- kind: spec
- closed: dropped: merged into B-01 at grooming; no work in this repository
- date: 2026-11-27

### B-53 Say what a multi-ID `done`, `rm` or `restore` does when some tasks are already in that state
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-54 One owner for ID non-reuse, and what `list --bin` shows of a removed task
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-57 task-priority's Purpose names reminders, which no spec defines
- kind: spec
- closed: dropped: merged into B-52 at grooming; no work in this repository
- date: 2026-11-27

### B-35 QA-verify the fix of D-09 (a write lock held past the busy timeout)
- kind: tooling
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-32 The QA sandbox imports test helpers from `tests/support`
- kind: code
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-56 The `/mnt` refusal for every command, in the failure-reporting format
- kind: spec
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-50 Say that the data directory follows `XDG_DATA_HOME` only when it is absolute
- kind: decision
- closed: dropped: merged into B-20 at grooming; no work in this repository
- date: 2026-11-27

### B-08 A "known and accepted" list for the spec reviewer
- kind: tooling
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-09 Decide the pass bar for the clean calibration fixture
- kind: tooling
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-13 Save spec-review reports in the repository
- kind: decision
- closed: dropped: merged into B-11 at grooming; no work in this repository
- date: 2026-11-27

### B-47 Four small fixes to the Lead's new commands, from the fixes-pass review
- kind: code
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-42 A failed records write after a successful ledger write leaves harvest half done
- kind: code
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-51 Pin the estimates checker's date guards with an exact-list test
- kind: tooling
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-14 A listing script for the backlog
- kind: tooling
- closed: dropped: merged into B-46 at grooming; no work in this repository
- date: 2026-11-27

### B-03 Decide what `--due today 8am` does after 8am, then add a scenario
- kind: spec
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-19 Fix the open QA defects D-04, D-05, D-06 and D-10
- kind: code
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-21 Decide on the QA observations
- kind: decision
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-31 Say what `tq add` does when its output is closed
- kind: spec
- closed: change 2026-11-27-settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2
- date: 2026-11-27

### B-29 Architecture skills for the solution architect: ATAM, ADD, C4, Views and Beyond, effort estimation, risk assessment
- kind: tooling
- closed: change add-architecture-method-skills
- date: 2026-11-27

### B-37 Keep the gate and fitness tests out of the test engineer's reach, or make their changes visible
- kind: decision
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-38 The maker fingerprint does not cover ignored paths such as the virtual environment
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-39 Shorten a change's turn-around: delegation, parallel work and other optimizations
- kind: decision
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-41 Reviews start from the diff and widen only as needed
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-43 Makers cannot delete or rename a file in their own lane
- kind: tooling
- closed: change speed-up-change-turnaround
- date: 2026-11-27

### B-44 Trim the Lead's fixed context: turn off plugins and connectors this project does not use
- kind: tooling
- closed: dropped: done directly, not through a change; the user applied the trim to the personal `.claude/settings.local.json` (claude.ai plugins, skills and connectors off; 9 unused user skills off; 16 bundled skills user-invocable only), and the first call of fresh session 086fcbe2 measured 42,363 tokens against about 106,000 before (-60%)
- date: 2026-11-27

### B-23 Plan one split for `cli`, `service` and `task_store`
- kind: code
- closed: change 2026-11-27-split-cli-service-store
- date: 2026-11-27

### B-17 `cli/__init__.py` is at the module size limit again
- kind: code
- closed: change 2026-11-27-split-cli-service-store
- date: 2026-11-27

### B-30 Agents report the work they did per backlog item
- kind: tooling
- closed: change 2026-11-27-add-work-records
- date: 2026-11-27

### B-33 A map of the repository: what lives where
- kind: tooling
- closed: change 2026-11-27-add-repository-map
- date: 2026-11-27

### B-28 Stage 3 of the agent team: engineer, test engineer and UX reviewer agents
- kind: tooling
- closed: change 2026-11-27-add-builder-agents
- date: 2026-11-27

### B-34 Confirm the maker hooks fire in a real maker run
- kind: tooling
- closed: dropped: verified in the add-builder-agents smoke run once the new agents registered mid-session (test-write, code-write and maker-bash each denied a real agent's out-of-lane attempt)
- date: 2026-11-27

### B-26 Put `scripts/` under the coverage gate
- kind: tooling
- closed: change 2026-11-27-gate-script-coverage
- date: 2026-11-27

### B-27 Stage 2 of the agent team: a project profile and reusable skills
- kind: tooling
- closed: change 2026-11-27-add-team-profile
- date: 2026-11-27

### B-18 Fix the traceback family found by the QA runs
- kind: code
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-22 Turn the remaining design rules into fitness tests
- kind: tooling
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-24 Decide where user-facing error wording lives
- kind: decision
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-25 Correct the README Architecture prose
- kind: code
- closed: change 2026-11-26-fix-database-errors
- date: 2026-11-26

### B-05 Real task #1 is stored at 09:00 UTC, which shows 11:00 Kyiv
- kind: data
- closed: dropped: re-added as #2 for Thu 26 Nov 09:00 Kyiv on 2026-11-25, after the 25 Nov time had passed; #1 stays until B-06
- date: 2026-11-25

### B-12 `cli.py` and `task_store.py` are over the module size limit
- kind: code
- closed: change split-oversized-modules
- date: 2026-11-25

### B-06 `done`, `rm` (to a bin) and `restore`
- kind: feature
- closed: change add-done-and-rm
- date: 2026-11-25

### B-10 Run `/doctor prompt-audit` on the spec-review agent, its command and the CLAUDE.md edits
- kind: tooling
- closed: dropped: done directly, not through a change; the audit ran on 2026-11-25 and its fixes are commit 19ba6fd
- date: 2026-11-25

### B-125 Set a target for the Lead's share of the team's cost
- kind: tooling
- trigger: the retro after the KPI record has shown the Lead's share for two retro windows (R-09 at the earliest), or the user asks, whichever comes first
- estimate: small, $2-5, 10-20 min; read the share's trend in the analytics notebook's KPI section, propose a harder number than the trend to the user at the retro's grooming, and write it into the KPI record's target cell (a record edit, no code)
- origin: the user, 2026-12-03, at add-team-kpis' PROPOSE interview
- why: the user, asked what the Lead's share of cost (about 67% at R-07) should be judged against: "trend for now but let's shoot for a harder number in the future"; add-team-kpis shows the share as a trend without a target
- added: 2026-12-03
- closed: dropped: done directly at the grooming after retro R-08, not through an OpenSpec change: the user set the target, at most 50%, earlier than its trigger ("lets set it aggressively to 50%"); the KPI record's lead-share row is the commit below
- commits: 78c032655f87c707aa54b702197de44ffd1c623f
- date: 2026-12-03
