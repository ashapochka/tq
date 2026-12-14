# Risk register

Risks that outlive the change that found them, rated as the `risk-assessment` skill
describes (ADR-21). The Lead adds and changes entries: from a change's design at PROPOSE,
and from an accepted architecture audit or review. Agents propose entries; they never
write this file. Newest last; an entry is closed, never deleted.

Each entry is `## RK-nn <title>` with the fields status (open, mitigating, accepted,
closed, realized), likelihood and impact (low, medium, high), since (`YYYY-MM-DD, <origin>`),
statement (`If <condition>, then <consequence> for <driver or user>.`), mitigation
(`avoid`, `reduce`, `transfer` or `accept`, a colon, the action), owner (a role), review
(the trigger to look again) and links (`QS-nn`, `ADR-nn`, `B-nn`, `H-nn`, or `none`).
A closed entry adds commits (`<hash>[, <hash>]`, full 40-character hashes), the commits
that closed it (L-30). An entry closed without a commit of work, by an audit or a retro,
says `without a commit` in its mitigation and needs no commits line.
`tests/records/unit/test_arch_docs.py` checks the format.

## RK-01 Start-up of the prompt hook creeps toward QS-06's limit
- status: mitigating
- likelihood: medium
- impact: medium
- since: 2026-11-27, H-02
- statement: If modules are added to the start-up path while no one re-measures start-up, then a prompt hook built for B-07 misses QS-06's 50 ms for the user at every prompt.
- mitigation: reduce: a start-up import test in `tests/shared/unit/test_architecture_rules.py` keeps `importlib.metadata` off ordinary commands (settle-add-and-due-behavior); run ADR-14's spike step 1 (installed command, 50 runs, median and p95) before deciding ADR-14, and record the figure in QS-06's measure; route-external-reads-through-storage measured `tq list` at median 31 ms before and 37 ms after adding the configuration read (p95 up to 43 ms, QS-06); importing `tomllib` costs about 1.4 ms of it, and a Python constants module generated at build time is the fallback if the prompt hook needs the time back (ADR-22, Options); ADR-14's spike measured `tq list` at a median of 37.7 to 38.3 ms; the hook `tq watch --once` reads before it locks and creates and migrates nothing, and measured a median of 37.8 and 37.9 ms (p95 40.5 and 40.7 ms, add-task-notifications); the toast is imported only with `--toast`, which the start-up import test checks; above 45 ms, lazy-import `cli.capture`; 2026-12-01, polish-cli-wording: trigger checked: watch --once median 62 ms (HEAD 71 ms), unchanged by this change; above 45 ms before it; 2026-12-01, reschedule-and-duplicate: trigger checked (`cli.schedule` joins the start-up path): `watch --once` started from the source tree with the venv's Python, 50 runs interleaved with HEAD, median 39.7 ms (HEAD 40.2 ms), p95 43.6 ms (HEAD 43.0 ms), unchanged by this change; the installed command is still to be measured (B-103); 2026-12-02, close-spec-gaps: trigger checked, `domain.quoting` joins the start-up path, no new extension import (`unicodedata` was already loaded); 2026-12-02, check-hook-startup (B-103): the installed command (`uv tool install` of HEAD 79bde9f into a throwaway tool folder), ADR-14's method with these settings, to be used by every re-measure: 20 tasks, nothing due, 20 warm-up runs, rounds of 50, each round's median against 45 ms (p95 the 48th of 50): `watch --once` median 42.8, 43.3, 43.2 and 44.3 ms, p95 47.0 to 47.5 ms; `tq list` median 39.6 ms, p95 41.0 ms (5 tasks); a first series with 5 tasks and 3 warm-up runs read 45.4 ms in its first round and fell to 41.7 ms by the fifth, so 3 warm-ups were too few; through `uv run` the same hook reads a median of 55.4 ms, so the 62 and 71 ms of polish-cli-wording were most likely `uv run`'s own start-up; under `-X importtime` (median of 9 runs) `tq.cli` takes 27.0 ms, of which `tq.cli.capture` 18.0 ms (the spike: 30 and 21.7 ms), so the rise since the spike (37.8 to about 43 ms) is not in `tq.cli`'s imports and its cause is not identified; the cut ready above 45 ms is `cli.capture` imported only for `add` and `when`; likelihood raised to medium: the rounds sit 0.7 to 2.2 ms under the trigger; 2026-12-02, polish-task-id-form: trigger checked (`cli.command_parser` joins the path), the same method: `watch --once` round medians 42.4 to 42.8 ms, HEAD 41.7 and 42.6 ms in the same sitting, unchanged; 2026-12-13, refine-due-time-refusal: trigger checked, `tq.domain.due.plain_words` joins the start-up path, no new extension import; 2026-12-14, add-agent-logging: trigger checked, `tq.service.tracing` joins the start-up path but loads `json` and `tq.domain.trace` only when `TQ_TRACE` asks; a fitness test keeps both off `tq list` and `watch --once` with tracing off; the run id reads `os.urandom`, already loaded; 2026-12-14, connect-google-calendar: a new start-up check (ADR-49 rule 10) keeps `socket`, `select` and `selectors`, beside `urllib.request`, `http.client` and `ssl`, off `tq list` and `tq watch --once`; `cli/calendar.py` imports its service modules only inside its handler, and the `calendar_` and `google_` storage modules load only then; `cli.calendar`, `render.calendar_text`, `domain.calendar_client` and `domain.calendar_errors` join every command's start-up path; no extension module: `termios` loads inside `flush_terminal` only, and `domain.calendar_auth` (with `hashlib`, `base64` and `urllib.parse`, about 3.3 ms measured when a helper of the render module pulled it in) stays off the path; the start-up check watches `termios` and `hashlib`
- owner: solution architect
- review: when the installed `tq watch --once` measures above 45 ms median, or a change adds an import on its path
- links: QS-06, QS-08, ADR-01, ADR-14, ADR-22, B-07

## RK-02 Storage failures are recognized from SQLite's message text
- status: closed
- likelihood: low
- impact: medium
- since: 2026-11-27, H-02
- statement: If a Python or SQLite upgrade changes the wording of a lock, read-only or not-a-database error, then the user gets a traceback instead of QS-02's one-line refusal.
- mitigation: accept: the real-lock and read-only tests fail on the new version before release; switch to error codes when the Python floor allows; closed by use-sqlite-error-codes, which recognizes the conditions by SQLite's primary result code
- owner: solution architect
- review: when `requires-python` rises to 3.11 or later, or a failure test breaks after an upgrade
- links: QS-02, ADR-16, ADR-02, B-65
- commits: 271ad18841ce478bd86db511757cd80b78d19ff1

## RK-03 The unknown-time-zone check may warn about a valid TZ
- status: open
- likelihood: low
- impact: medium
- since: 2026-11-27, settle-add-and-due-behavior
- statement: If `TZ` holds a form the C library accepts but the check does not recognize, or Python cannot read the system's zone files, then the user gets a false warning line on every command.
- mitigation: reduce: accept zone names, a leading `:`, absolute paths and POSIX offset rules; stay silent when no zone database is found; one unit test per accepted form
- owner: Lead
- review: when a user or QA reports a warning for a TZ that works, or after a Python or WSL distribution upgrade
- links: QS-04, ADR-22, B-21

## RK-04 Dash-digit due values rely on a private argparse attribute
- status: accepted
- likelihood: low
- impact: medium
- since: 2026-11-27, settle-add-and-due-behavior
- statement: If a Python upgrade renames or changes argparse's private `_negative_number_matcher`, or changes its wording `ignored explicit argument %r` that `CommandParser.error` matches, then `--due -1h` and `tq when -1h` are read as options again and the user gets a misleading usage error, or a flag's value is shown in argparse's quotes rather than through `quoted()` (still escaped), against QS-04.
- mitigation: accept: `tests/product/unit/test_cli_dash_words.py` runs the real command line and fails on the new version before release; replace with a pre-pass in `cli/capture_parsers.py` if it does; trigger checked at route-external-reads-through-storage: the floor rose to 3.11 and `tests/product/unit/test_cli_dash_words.py` passes under the gate interpreter; trigger checked at raise-python-floor: the floor rose to 3.13 and `tests/product/unit/test_cli_dash_words.py` passes under the gate interpreter; the program-help scenario "Value given to a flag quoted in single quotes" fails if argparse's wording changes (polish-task-id-form, `cli/command_parser.py`)
- owner: solution architect
- review: when `requires-python` rises, or `tests/product/unit/test_cli_dash_words.py` or the program-help scenario "Value given to a flag quoted in single quotes" fails after a Python upgrade
- links: QS-04, ADR-01

## RK-05 A missing or damaged packaged configuration file disables every command
- status: open
- likelihood: low
- impact: medium
- since: 2026-11-27, route-external-reads-through-storage
- statement: If an installed tq lacks `config.toml` or it is edited badly, then every command, `--help` and `--version` included, exits 1 for the user until tq is reinstalled.
- mitigation: reduce: the e2e run uses the built and installed command with the file in place; the one-line message names the file and says to reinstall; the file is product data, not a user settings file (ADR-22)
- owner: Lead
- review: when the build backend, the package layout or the install method changes, or a user reports the message
- links: QS-04, ADR-22, ADR-01

## RK-06 The real-data guard knows a fixed list of ways one command runs another
- status: closed
- likelihood: low
- impact: high
- since: 2026-11-27, fix-lead-commands
- statement: If an agent runs `tq` through a command runner the guard does not list (such as `parallel`, `watch`, `env -S` or `ssh localhost`), then the guard lets it through and the run opens, and may upgrade, the user's real task database.
- mitigation: reduce: the guard reads wrappers, shells' `-c`, `eval`, `python -c`, `xargs`, `timeout`, `find -exec` and command substitutions (fix-lead-commands); CLAUDE.md's rule and the throwaway data directory are the real protection, the guard catches accidents; closed by fix-red-ids-and-qa-commands: the user turned the real-data hook off (L-47), the rule in `CLAUDE.md` (every product run names an absolute data home) replaces it, and the unhooked code goes in B-91
- owner: Lead
- review: when a session shows a new way of running a command, or after any near miss against the real database
- links: ADR-19, B-46
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
## RK-07 The workflow script's red step reads pytest's summary format
- status: open
- likelihood: low
- impact: medium
- since: 2026-11-28, add-workflow-script
- statement: If a pytest upgrade changes the `-rA` short-summary lines, then the workflow script's `red` task reports correct red tests as missing or unexpected, or reads a wrong outcome that the Lead relies on to confirm red, for the maker lanes' check (ADR-19).
- mitigation: reduce: one unit test runs the real pytest through the red step and fails on a format change; the detail lines show pytest's own text and the step's log keeps the full output
- owner: Lead
- review: when `pytest` is upgraded in `uv.lock`
- links: ADR-19, ADR-23, B-72

## RK-08 Gate time grows with every change
- status: open
- likelihood: high
- impact: medium
- since: 2026-11-28, review-test-suite
- statement: If each change keeps adding about 200 tests and 3 s to a serial suite, then the gate passes 90 s within about a dozen changes, and makers and the Lead overrun their time boxes, for the lifecycle's turnaround.
- mitigation: reduce: parallel workers in the gate command (ADR-26 step 1, done in speed-up-test-suite: 66.7 s to about 15 s); area sets by `run_gates.py --changed` for the makers and `green` (ADR-36, done in split-test-sets: product only 25.2 s, tooling only 30.2 s, records only 5.3 s against about 46 s); lowest-layer assignment (B-75)
- owner: solution architect
- review: when the gate's pytest line exceeds 60 s, a maker run overruns on the gate, or a set's `--changed` median passes 30 s
- links: ADR-18, ADR-36, B-67, QS-09

## RK-09 The real-data guard relies on Claude Code applying a hook's rewritten command
- status: closed
- likelihood: low
- impact: high
- since: 2026-11-29, fix-red-ids-and-qa-commands
- statement: If a Claude Code release stops applying a `PreToolUse` hook's `updatedInput` when the hook gives no permission decision, then a command that runs `tq` without a data directory runs unchanged and without a question, and opens, and may upgrade, the user's real task database.
- mitigation: reduce: the guard's tests pin the answer's shape as the hooks reference gives it (2026-11-29); each acceptance report's demo runs the product once through the live hook and shows the test data home it used; the Lead reads Claude Code's release notes for hook changes at each retro; closed by fix-red-ids-and-qa-commands: the user turned the real-data hook off (L-47), so no hook relies on `updatedInput`
- owner: Lead
- review: at every retro, and when Claude Code's release notes mention `PreToolUse`, `updatedInput` or hook output
- links: B-89
- commits: 6f1ba0e482cddb1bc8b3286fc9f3155cd0058fee
## RK-10 An erased task's ID can return if a migration rebuilds the tasks table
- status: open
- likelihood: low
- impact: medium
- since: 2026-11-29, reopen-and-purge
- statement: If a migration recreates or copies the tasks table, then SQLite's sequence restarts at the highest remaining ID and a new task can take an erased task's ID, against ADR-24 rule 1 for the user.
- mitigation: avoid: ADR-06's add-only migrations; the scenario "A purged task's ID is not given again" erases the highest ID and must stay green through any migration test
- owner: solution architect
- review: when a migration recreates, renames or copies the tasks table
- links: QS-07, ADR-24, ADR-06

## RK-11 Erased text may stay readable in the database file
- status: accepted
- likelihood: medium
- impact: low
- since: 2026-11-29, reopen-and-purge
- statement: If a task holding private text is purged with a plain delete, then its text can stay in the database file's free pages and in the write-ahead log until they are overwritten, for the user who purged it to remove that text.
- mitigation: accept: the user chose a plain delete at G1 of reopen-and-purge; ADR-24 names scrubbing as out of reach; `PRAGMA secure_delete` is the known reduction if the user asks
- owner: solution architect
- review: when the user asks for scrubbing, or the threat model changes (a shared machine, backups)
- links: QS-07, ADR-24, B-15

## RK-12 The presentation modules have no room left, so new texts land outside them
- status: closed
- likelihood: high
- impact: low
- since: 2026-11-29, reopen-and-purge
- statement: If `render.py` (198/200) and `cli/parsers.py` (195/200) stay at the limit, then each new text or parser is put wherever there is room, and a reviewer can no longer tell where a command's wording lives, against QS-03 for the user who reviews the code.
- mitigation: reduce: ADR-25 says where a single command's texts go; split `render.py` by job before polish-cli-wording (plan row 19); closed by polish-cli-wording, which made `render.py` the package `render/` (`table`, `results`, `hints`) and moved add's and when's parsers to `cli/capture_parsers.py`
- owner: solution architect
- review: the PROPOSE of the next change that adds user-visible text or a parser
- links: QS-03, ADR-16, ADR-25
- commits: dd2d857b07344c67851669b572e5933800a1dea8

## RK-13 The Windows toast depends on WSL interop and Windows PowerShell's WinRT call
- status: accepted
- likelihood: medium
- impact: low
- since: 2026-11-29, add-task-notifications
- statement: If a Windows or WSL update breaks interop or Windows PowerShell 5.1's WinRT toast call, then `tq watch --toast` shows no desktop notification, against QS-08 for the user who relies on it.
- mitigation: accept: `--toast` is opt-in; the terminal line is printed first and still carries the reminder; a failure is reported once per run on standard error; the program's output is not captured (ADR-14)
- owner: solution architect
- review: when the user or QA reports the toast missing, or after a Windows or WSL upgrade
- links: QS-08, ADR-14, B-07

## RK-14 At-most-once delivery can lose a reminder
- status: accepted
- likelihood: low
- impact: medium
- since: 2026-11-29, add-task-notifications
- statement: If `tq watch` is killed, or its reader goes away, between the claim's commit and the print, then that task is never reminded, against QS-08 for the user.
- mitigation: accept: at most once was chosen over at least once so that `watch` and the prompt hook never both remind one task (ADR-14, rule 6); a closed pipe exits 141 after counting its reminders
- owner: solution architect
- review: when a user reports a missed reminder, or a change adds a channel that must deliver every reminder
- links: QS-08, ADR-14

## RK-15 The claim's SQL restates the domain's rule for an active task
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-11-29, add-task-notifications
- statement: If the domain's rule for an active task changes and the claim's SQL predicate does not, then done or removed tasks are reminded, or active ones are not, against QS-08 for the user.
- mitigation: reduce: a storage test compares the predicate with the domain's state rule for every combination of states, and the check, the select and the mark share one predicate (`_DUE` in `storage/reminders.py`)
- owner: solution architect
- review: when a change adds a task state or changes what counts as active
- links: QS-08, ADR-14, ADR-24

## RK-16 The prompt hook is silent on a database not yet upgraded
- status: accepted
- likelihood: medium
- impact: low
- since: 2026-11-29, add-task-notifications
- statement: If tq is upgraded to a new schema and no other command has run since, then `tq watch --once` reminds nothing until one does, against QS-08 for the user.
- mitigation: accept: the hook never migrates (ADR-14, rule 4); the README says to run any command once after an upgrade and to restart `watch`; a database from a newer tq is refused (D-12)
- owner: solution architect
- review: when a change raises the schema version, or a user reports reminders missing after an upgrade
- links: QS-08, ADR-14, ADR-06

## RK-17 Parallel workers expose tests that share state or time bounds
- status: open
- likelihood: medium
- impact: medium
- since: 2026-11-30, speed-up-test-suite
- statement: If a test depends on a shared file, process or wall-clock bound that holds only when tests run one at a time, then the gate fails at random under `--numprocesses=auto`, and makers and the Lead rerun it or overrun their time boxes, against QS-05 for the lifecycle's turnaround.
- mitigation: reduce: speed-up-test-suite ran the gate three times under workers and fixed the one flaky test it found (a pipe race); the shortened waits bound by a handshake where the test allows it; every data home is in its own tmp_path; a flaky test is fixed, never retried (`.claude/rules/testing.md`); its first event (B-100, tidy-test-support) was a test that inherited an ignored SIGINT from its runner, now started with the default disposition
- owner: solution architect
- review: when a gate run fails and passes on rerun with no change, or when pytest-xdist, pytest-cov or coverage is upgraded in `uv.lock`
- links: QS-05, QS-09, ADR-18, ADR-26, ADR-36, B-78, B-79, B-137

## RK-18 The storage failure messages have no room left
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-01, polish-cli-wording
- statement: If `storage/failures.py` (195/200 lines) must take another failure class or message, then the new text lands in another storage module or the file is split under time pressure, and a reviewer can no longer tell where a storage failure's wording lives, against QS-03 for the user who reviews the code.
- mitigation: reduce: split `storage/failures.py` by job (data location and folder failures apart from database-file and locking failures) before the next change that adds a storage failure message
- owner: solution architect
- review: the PROPOSE of the next change that adds a storage failure or its message
- links: QS-03, ADR-16, ADR-04

## RK-19 Crowded modules get split during BUILD, under time pressure
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-01, reschedule-and-duplicate
- statement: If a change adds code to a module already near its 200-line limit, in `src/` or `scripts/` (notebook-analytics split `agent_costs.py`, `times.py` and `run_notebooks.py` mid-BUILD; `storage/task_changes.py` 190, `cli/parsers.py` 196 (polish-task-id-form), `domain/errors.py` 180 (refine-due-time-refusal); RK-12 and RK-18 are earlier cases) and its design does not plan the split, then the module is split mid-BUILD by a maker under its time box, the design is amended after G1 and the split's shape is chosen in a hurry, against QS-03 for the user who reviews the code.
- mitigation: reduce: the design of every change names each module it touches above 85% of its limit and plans that module's split by job as its first task group
- owner: solution architect
- review: the PROPOSE of every change that touches a module above 170 lines, in `src/` or `scripts/`
- links: QS-03, ADR-04

## RK-20 An overdue task rescheduled by mistake loses its old due time
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-01, reschedule-and-duplicate
- statement: If the user reschedules a task already past its due time, or gives it `--due none`, by mistake, then its old due time cannot be given back, because `--due` refuses past times as `add` does, against "Recoverable by default" for the user.
- mitigation: transfer: the user accepted the trade-off at reschedule-and-duplicate's G2; the drivers and ADR-14 record it
- owner: solution architect
- review: the first report of a lost due time, or the next change to how `--due` is read
- links: QS-07, ADR-14

## RK-21 The notice channel's secret leaks
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-02, choose-notification-channel
- statement: If the bot token, the chat ID, the ping URL or a healthchecks.io API key reaches the repository, a transcript or a log, then whoever holds it can send the user messages in the team's name, read the briefs, or hide an outage from the user.
- mitigation: reduce: ADR-27 keeps the token, chat ID, ping URL and healthchecks.io's full-access API key (it can change or delete the account's checks; ADR-29) in one TOML file, `$XDG_CONFIG_HOME/agent-team/notifier.toml` (default `~/.config`), mode `0600`, which the notifier refuses when any group or others bit is set or another user owns it, never on a command line, in an environment variable or in a log; the token sits in Telegram's request URL, so no error carries the URL and none chains to an exception that does; the `Notification` hook never forwards its message text, which can quote a command; the project settings deny the Read and Edit tools on the file's default path, which reduces accidental reads only, since a shell command is not covered; build-notifier tests that the notifier never echoes the token and that the repository holds no token-shaped string (`tests/shared/unit/test_no_secrets.py`), with `XDG_CONFIG_HOME` pinned in its fixtures; the secret scan gate (gitleaks over the files a commit could carry, ADR-46) fails on a token-shaped string before the commit, and the security architect's reviews (full at every retro, focused at PROPOSE of a change that adds network access, a secret or a dependency) read the flows that hold a secret; tq's own Google Calendar secret (ADR-47) is a separate file with its own risk, RK-54, and both secret gates know Google's client-secret and refresh-token shapes since investigate-google-calendar; 2026-12-14, connect-google-calendar: that file now exists (`storage/calendar_credentials.py`: owner-only, opened with `O_NOFOLLOW`, checked with `fstat`), and its deny rules are the user's settings (ADR-49 rule 9); the notifier's own file is unchanged
- owner: Lead
- review: at build-notifier's PROPOSE, and when the secret's home changes
- links: ADR-27, ADR-29, ADR-47, B-109, B-112

## RK-22 The QA fake clock falls out of step with how tq reads the time
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-02, speed-up-qa
- statement: If `tq` gains a clock read the shim does not shift (a new call besides `datetime.now`), then the scenarios that use `@advance` or `@clock` (ADR-43) pass while proving nothing about the time they claim to move, and a time defect reaches the user unseen by QA.
- mitigation: reduce: ADR-28's fitness tests: every clock read in `src/tq` goes through the calls the shim replaces (`tests/support/clock_reads.py`), and a real install of `tq` under the shim sees a due time pass; the slow set (QA-127, QA-153) still runs on the real clock when the files that read it change
- owner: Lead
- review: when a change adds a clock read to `src/tq` or edits `scripts/qa_lib/clock_shim.py`
- links: ADR-28, QS-11, B-110

## RK-23 The watchdog cannot find or follow the session's process
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-02, build-notifier
- statement: If a Claude Code update renames its process or changes how the Bash tool starts background commands, then the watchdog follows the wrong process or dies with the Bash call, and the user gets false alarms or unattended work goes unwatched.
- mitigation: reduce: the G2 demo checks the lookup and that a background watchdog outlives its Bash call; the lookup is one function tested on a fake `/proc`; `watch` refuses to start, and says so, when no session process is found
- owner: Lead
- review: after a Claude Code update, or at the first false alarm or missed alert
- links: ADR-29, ADR-27, B-112

## RK-24 Unattended work goes unwatched when the watchdog is not started
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-02, build-notifier
- statement: If the Lead does not start the watchdog when a request starts unattended work, or the user answers a permission prompt and walks away before a watchdog runs, then a session that dies or hangs is never alerted, and the user's wait grows unseen.
- mitigation: reduce: the lifecycle skill and the project instructions name the start (L-58); G2 says whether a watchdog ran; with no watchdog running, the idle hook's notice still reaches the user when the session stops; a started watchdog's hang rule catches an unanswered prompt
- owner: Lead
- review: the first retro after build-notifier
- links: ADR-29, QS-09, B-112

## RK-25 Lessons written into widely loaded skills grow every agent's context
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-02, lessons-into-skills
- statement: If each retro and CLOSE writes new lessons into skills that many roles load (`findings-format`, named by 8 of 9 agents; `change-lifecycle`, read by the Lead in every change), then every run of those agents and every prompt audit grows with each retro, against QS-10 for the user who pays for the team.
- mitigation: reduce: ADR-30 rule 1 puts a lesson in the narrowest skill its acting roles load; the retro lists each edited skill's line count beside the last retro's, and splits by kind of work a skill whose growth raised its loaders' cost per run; the phase guard holds a phase's steps until its file is read, so a split skill's phase files are read when their phase starts (ADR-42)
- owner: Lead
- review: at every retro
- links: QS-10, ADR-30, ADR-17, ADR-20, ADR-42, B-107

## RK-26 A devops run edits the scripts that check it
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-12-02, add-devops-engineer
- statement: If a devops run changes a check script or the gate settings in `pyproject.toml`, then the Lead's `green --lane ops` check of that run is made by the changed code, and a weakened check passes unseen, against the specs-first constraint and QS-09 for the user who accepts the change.
- mitigation: reduce: the check-inputs sums checked with `sha256sum -c --strict` before the green report is trusted (ADR-31 rule 5); the check scripts' tests in the test lane at full branch coverage; the check scripts carry the map's `watched at G2` key (ADR-37) and are read by the code review
- owner: Lead
- review: at the first ops run whose sums fail for a file its group did not name, and at every retro until three changes have used the devops engineer
- links: QS-09, ADR-31, ADR-19, ADR-23, B-106

## RK-27 An environment start-up file changes unseen in a devops run
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-12-02, add-devops-engineer
- statement: If a devops run's sync or dependency change writes or plants a `.venv` start-up file that the ops lane does not guard, then it becomes the baseline of every later fingerprint save, for every lane, against QS-05 for the user who runs the gates.
- mitigation: reduce: `check ops` prints the start-up changes on a line of their own, the Lead matches each with a sync the run reported and restores or escalates the rest (ADR-31 rule 6); the other two lanes still guard these files
- owner: Lead
- review: at the first environment line the Lead cannot explain, or a uv upgrade that changes how it writes start-up files
- links: QS-05, ADR-31, ADR-19, B-38, B-106

## RK-28 A reinstall puts an unaccepted build in the user's hands
- status: mitigating
- likelihood: low
- impact: high
- since: 2026-12-02, add-devops-engineer
- statement: If a devops run reinstalls the product command from a tree the user has not accepted, then the user's next `tq` may upgrade the real database's schema to one the accepted `tq` refuses, since migrations only add (ADR-06), for the user's real tasks.
- mitigation: reduce: the reinstall runs only on the brief's allowance, which the Lead gives only on a tree that passed the gates or for an install diagnosis, and every reinstall is named in the acceptance report or the light lane's commit message (ADR-31 rule 7)
- owner: Lead
- review: at the first reinstall a brief allows before G2, or a change that raises the schema version
- links: ADR-31, ADR-06, B-106

## RK-29 A Jupyter upgrade breaks or slows the gate's notebook run
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-03, notebook-analytics
- statement: If an upgrade of nbclient, ipykernel, pyzmq or matplotlib in the lock makes the kernel print a warning, start slowly or fail to start, then the gate fails or slows for a reason outside the code, for the team's turnaround.
- mitigation: reduce: the lock pins the versions; the runner names the cell and the stderr line of a failure; the kernel tests are spread over several test files so the gate's workers share them; the gate's pytest growth is measured at notebook-analytics' G2 (median of 3 runs against the parent commit), and at each retro the kernel tests' sum in the test times record against the last retro's (27.0 s at notebook-analytics), each against ADR-33's 5 s of growth
- owner: devops engineer
- review: a lock upgrade, or a gate run that fails in a kernel test (`tests/tooling/unit/test_notebooks.py`, the runner's tests) with no code change
- links: ADR-33, ADR-26, B-114

## RK-30 The notebook kernel resolves to an interpreter outside the project
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-03, notebook-analytics
- statement: If a `python3` kernel spec outranks the virtual environment's (a user's `ipykernel install --user` with `JUPYTER_PREFER_ENV_PATH` turned off, or a system-wide spec), then the runner starts another interpreter, and the gate fails or a retro commits charts drawn by other library versions, against QS-05.
- mitigation: reduce: Jupyter prefers the environment's spec inside a virtual environment (checked at notebook-analytics: the spec resolves to `.venv/share/jupyter/kernels/python3`, and jupyter_client runs its `python` as the runner's interpreter); a runner test asserts that a cell's `sys.executable` is the runner's
- owner: devops engineer
- review: a notebook run that fails at the import of `team_charts` or matplotlib, or a new machine
- links: ADR-33, QS-05, B-114

## RK-31 KPIs computed from approximate records steer a retro wrong
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-03, add-team-kpis
- statement: If the team steers by KPIs computed from approximate records (Lead calls attributed by the latest `[name]` prefix, the Lead's share by archive day, one time box per role), then a KPI reads met or not met for the wrong reason and a retro places a fix on a false signal, against QS-09 and QS-10 for the user who pays for the team.
- mitigation: reduce: the KPI record (`docs/team/kpis.md`) states each measure's approximation; a retro reads a KPI not met against the acceptance reports before it places a fix (`team-retro`); `measures` skips the transcript lines it cannot read, with fixture tests (delegate-lead-drafting)
- owner: Lead
- review: at every retro
- links: QS-09, QS-10, QS-11, B-117, B-124

## RK-32 A drafted delta spec changes the contract the Lead decided
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-03, delegate-lead-drafting
- statement: If the drafter adds, drops or weakens a requirement or scenario that the Lead's brief did not decide, and the Lead's diff review misses it, then G1 approves a contract nobody chose, against the specs-first constraint for the user who approves it.
- mitigation: reduce: the Lead's brief lists the requirement and scenario names, and the Lead checks that the delta's names equal it (ADR-34 rule 4); the spec reviewer runs on every delta before its tests; G1 shows the scenario list
- owner: Lead
- review: at R-09, and at the first spec-review finding or G1 correction traced to drafted text
- links: QS-10, ADR-34, ADR-19, B-128

## RK-33 The Lead's share does not fall because briefing and review replace drafting
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-03, delegate-lead-drafting
- statement: If the Lead's briefs carry most of the text and its reviews re-read whole files, then drafter runs add cost without cutting the Lead's calls, and the lead-share KPI stays near 70%, against QS-10 for the user who pays for the team.
- mitigation: reduce: briefs give decisions, not text (ADR-34 rule 3); the Lead reviews one diff since a snapshot (rule 4); R-09 measures L-61 (the Lead's share, its calls per change, the share of its calls that read or search) against R-08
- owner: Lead
- review: at R-09
- links: QS-10, ADR-34, B-128, B-125

## RK-34 A drafter run overlaps a run that reads or guards its files
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-03, delegate-lead-drafting
- statement: If the Lead starts a drafter run while a maker, a gate run or a QA pass runs, then a half-written record turns that run's gate red, or a fingerprint restore wipes the drafter's work, against QS-09 for the user who waits on the change.
- mitigation: avoid: ADR-34 rule 5 keeps drafter runs apart from maker runs, gate runs and QA passes; the makers' fingerprints keep guarding the draft lane, so an overlap shows as a fingerprint difference, not as a silent write
- owner: Lead
- review: at the first maker gate failure traced to a draft-lane file, and at R-09
- links: QS-09, ADR-34, ADR-19

## RK-35 A test's area folder does not match the files it reads
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-12-04, move-tests-into-areas
- statement: If a test reads files of an area other than the folder it lies in (a tooling test reading `BACKLOG.md`, `qa/` or `docs/team/`), then a change that touches only those files does not select its set, and a broken record passes the makers' runs and `green` and first fails at VERIFY, costing a redo of a task group, for QS-09.
- mitigation: reduce: done in split-test-sets: the two-area tests moved to `tests/shared` (ADR-36 decision 6), the import half is checked by FT-8, review owns file reads, subprocesses and imports through `tests/support/`; VERIFY's full gate stays the backstop (ADR-36 decision 7)
- owner: solution architect
- review: when a VERIFY gate fails in a test whose set the changed files did not select
- links: ADR-36, ADR-26, QS-09, B-98

## RK-36 A narrowed run fails on coverage the full gate meets
- status: open
- likelihood: low
- impact: low
- since: 2026-12-05, split-test-sets
- statement: If a line of `src/tq` or `scripts` is covered only by another set's tests, then a `--changed` run fails on the coverage floor where the full gate passes, and a maker chases a false red or removes a needed line, for the lifecycle's turnaround.
- mitigation: reduce: each set reached 100% on its own at split-test-sets; the makers' step 3 and the `green` task check a coverage-only failure with one plain run first (ADR-36 Consequences)
- owner: solution architect
- review: when a `--changed` run fails on coverage alone
- links: ADR-36, ADR-18, B-98

## RK-37 A key tag the map reader cannot parse drops a path from what the team watches
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-05, separate-team-core
- statement: If an entry's key tag in `STRUCTURE.md` is mistyped or written in another form, then its path silently leaves that key's value, and a maker's edit to a watched check file is missing from the G2 report, against QS-09 for the user who accepts the change.
- mitigation: reduce: ADR-37's FT-1 fails on any line with a key tag that does not parse, and on a count mismatch; `flow.py report` exits 2 when "watched at G2" is empty; the minimum watched set is asserted in `tests/shared/unit/test_structure_map_shared.py`
- owner: solution architect
- review: when a G2 report lists no watched edit for a change that touched a check or guard script, or when the tag grammar changes
- links: ADR-37, ADR-17, ADR-31, QS-09, B-45

## RK-38 A copy's carried estimates rows count in the new project's first KPI windows
- status: closed
- likelihood: medium
- impact: low
- since: 2026-12-05, move-team-records
- statement: If a copy carries the estimates record's rows and nothing marks where they end, then the new project's turnaround and cost KPIs and its PROPOSE estimates draw on another product's changes for its first windows, against QS-09 and QS-10 for the user who steers by them.
- mitigation: reduce: ADR-38 rule 8 defers the boundary to the copy script, built at the first real copy; until then the adopting project's first retro reviews the carried rows with the lessons (ADR-20 point 6); closed by add-team-adoption-skill: the copy appends the `copy boundary` row and the one estimates reader counts only the rows after it (ADR-41 rules 6-7)
- owner: solution architect
- review: at the first real copy of the team core
- links: QS-09, QS-10, QS-15, ADR-38, ADR-20, ADR-41, B-45
- commits: 40853f7462a6b884f527c84e55d56775520fa83c

## RK-39 Two flat import roots collide or shadow a standard-library module
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-12-05, move-team-scripts
- statement: If a module or package directly under `scripts/team/` takes the name of one under `scripts/` or of a standard-library module, then whichever root comes first on `sys.path` wins and a script imports the wrong code, a silent wrong result or a confusing import error against QS-03 for the user who reads the scripts.
- mitigation: reduce: FT-B fails on any shared top-level name of the two roots, and the move guard refuses a maker's move or delete that would shadow a module or package of either root or the standard library (ADR-39 rule 2)
- owner: devops engineer
- review: when a third import root is proposed, or when FT-B or the move guard refuses a name
- links: QS-03, QS-15, ADR-39, ADR-31, B-139

## RK-40 A renamed profile Scripts label silently drops a command kind from the Lead-call measures
- status: mitigating
- likelihood: low
- impact: medium
- since: 2026-12-05, move-team-scripts
- statement: If a project profile's Scripts label is renamed or its line stops naming a script, then the harvest classifies none of that script's calls and the Lead-call measures and KPIs undercount them, against QS-09 for the user who steers by them.
- mitigation: reduce: the harvest prints one warning per missing label on standard error and goes on (ADR-39 rule 4); FT-F checks that every label the kinds read is a Scripts label of the real profile naming an existing script
- owner: Lead
- review: at each retro's harvest, and when a profile's Scripts section changes
- links: QS-09, QS-15, ADR-39, B-139

## RK-41 A later commit publishes a secret or real task data
- status: open
- likelihood: low
- impact: high
- since: 2026-12-07, publish-on-github
- statement: If a commit adds a secret or real task data while the repository is public on GitHub, then the next push publishes it beyond recall for the user.
- mitigation: reduce: `.gitignore` covers the data files (`*.db`), `.env` and the local settings; the notifier secret lives outside the repository (ADR-27, RK-21); `tests/shared/unit/test_no_secrets.py` fails on a tracked file holding a Telegram bot token, a GitHub token, an Anthropic or OpenAI-style key, an AWS access key, a private key or a healthchecks.io ping URL (publish-on-github's D1 patterns); the code reviewer's security check reads each change's and each light-lane fix's diff, while the Lead's direct commits (rituals, records) rely on that test and on the secret scan gate (gitleaks over the files a commit could carry, ADR-46); the security architect's reviews (full at every retro, focused at PROPOSE of a change that adds network access, a secret or a dependency) read for a secret or personal data about to be committed; every push waits for the user's request
- owner: Lead
- review: when a change adds a configuration, credential or data file, or the notifier's secret home changes
- links: ADR-27, B-113

## RK-42 The subject matter expert's runs raise each product change's cost
- status: open
- likelihood: high
- impact: low
- since: 2026-12-07, add-subject-matter-expert
- statement: If every product change starts the subject matter expert at PROPOSE, at the spec review and on the demo, then each product change costs up to three more opus / medium runs, against QS-10's cost per change for the user.
- mitigation: reduce: the lifecycle starts it for product changes only (their delta specs or code touch the product's specs or source), never for tooling changes; the retro reads its runs in the cost ledger beside the cost-per-change KPI
- owner: Lead
- review: at each retro, and when a product change's cost rises above its estimate with the expert's runs as a cause
- links: QS-10, B-155

## RK-43 The domain skills' market facts go stale
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-07, add-subject-matter-expert
- statement: If the domain skills' sourced facts about other task trackers age while products change, then the subject matter expert advises from outdated facts and a proposal copies a feature or a pitfall that no longer holds, for the user who decides on that advice.
- mitigation: reduce: each domain skill carries its research date and sources with their fetch dates; the expert says how old its facts are and checks a market claim on the web before it relies on it; a refresh rule is deferred by ADR-40 until the first answer found resting on an outdated source
- owner: Lead
- review: at a retro when a domain skill's research is over 6 months old, or when an expert answer is found resting on an outdated source
- links: ADR-40, B-155

## RK-44 A file in the domain-skills folder becomes an agent's instructions unreviewed
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-07, add-subject-matter-expert
- statement: If a file is added to or edited in the map's `domain skills` folder outside a change's prompt audit, then every agent that reads the key follows it as a skill, and its advice to the team rests on unreviewed or injected text, against QS-15's reusable, audited core for the user who acts on that advice.
- mitigation: reduce: ADR-40 rule 6 (evals first and a prompt audit per edit); FT-6 (form, no tools); only the Lead writes the folder
- owner: solution architect
- review: when a second agent cites `(map: domain skills)`, or when a domain-skill edit lands without an audit
- links: QS-15, ADR-40, ADR-17, ADR-13, B-155

## RK-45 A forced copy replaces an adopted project's own records
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-07, add-team-adoption-skill
- statement: If the Lead re-copies the core into a project that already has the team, with `--force`, then that project's own profile, map, lessons and estimates are replaced by the source's, against QS-15's reusable core for the user who keeps that project's history.
- mitigation: reduce: the refusal names the conflicts; `--force` lists each replaced path; the `team-adoption` skill says to commit the target first and restore from git what it must keep (ADR-41)
- owner: solution architect
- review: at the first re-copy into an adopted project
- links: QS-15, ADR-41, B-158

## RK-46 A copied core runs without the map, profile and term checks
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-07, add-team-adoption-skill
- statement: If an adopting project does not port the checks that keep the core reusable (the map, profile and term checks are adapter tests), then a stale map key or a project fact in a core file goes unnoticed there, against QS-15 for the user who copies the core onward.
- mitigation: reduce: the `team-adoption` skill's step 5 says to port them; B-157 decides which travel with the core
- owner: solution architect
- review: at the adopting project's first gate run, or a second adoption
- links: QS-15, ADR-39, ADR-41, B-157

## RK-47 The Lead acts on a phase from memory without reading its phase file
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-08, split-change-lifecycle
- statement: If the Lead starts a phase of `change-lifecycle` from what it remembers instead of reading the phase's file, as a compaction or a long session invites, then it skips a step the core no longer holds (a fingerprint check, a commits line, a notice), against QS-09 for the user who accepts the change.
- mitigation: reduce: the core's Phase files table and reading rule, a test that keeps the rule in the core, and the phase guard, a hook that holds a phase's steps until its file is read in the session (ADR-42, L-69); at R-10 the two sessions since the split read every phase file they ran, again after a compaction, and the guard missed one verify run chained after other commands (B-159), so the likelihood went from medium to low; at R-11 settle-guard-prompt-words (B-159) made the guard expand a verify task's variables, and no acceptance report of the window records a phase step taken without its file read
- owner: Lead
- review: at retro R-12
- links: QS-09, ADR-42, B-146, B-149

## RK-48 The phase guard's step table drifts from how the phase files run each step
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-08, split-change-lifecycle
- statement: If a workflow task, a command or a notice title a phase file uses is renamed or added and the phase guard's step table (`scripts/guard_phase_steps.py`) is not, then that step goes unheld without a sign, against QS-09 for the user who accepts the change.
- mitigation: reduce: ADR-42's fitness test (a) keeps the table's phase files equal to the core's Phase files table, and L-69's note tells a new project to keep the step table equal to how the process skill runs each step
- owner: Lead
- review: when a workflow task or a phase file's commands change
- links: QS-09, ADR-42, B-146

## RK-49 The Lead accepts a change in a chosen run that the user would have rejected
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-09, choose-what-to-start
- statement: If the Lead passes G1 and G2 of a change in a run the user chose at a bare start and decides a question the user would have decided otherwise, then that change is committed, archived and maybe pushed before the user sees it, and undoing it costs a new change, for the user, who reviews it only afterwards.
- mitigation: reduce: the run's first interview asks every chosen change's questions, any escalation that is not reversible or reaches outside the run stops it, each decision the Lead takes alone is listed under `Decisions made for you`, and the user sets the push in that interview (L-73); the three earlier runs (L-51, L-53, L-70) had no decision reversed
- owner: Lead
- review: at retro R-11, and when a user reverses a decision listed under `Decisions made for you`
- links: B-173

## RK-50 The performance review's cost and proposals grow the harness faster than the product
- status: open
- likelihood: medium
- impact: medium
- since: 2026-12-09, add-performance-review
- statement: If each retro's performance review costs more than its findings save and raises more harness proposals than the groomings can place within the harness budget, then the team spends its time and money on itself instead of on `tq`, against the user's rule that the product comes first (L-46).
- mitigation: reduce: only agents that ran in 4 or more changes of the window are reviewed, each from a sample of at most 5 condensed runs, and retros come every 10 changes; the first cycle measures the review's cost, and its proposals go through the grooming, where the harness budget applies
- owner: Lead
- review: at the first review cycle, and at each grooming that places review proposals
- links: B-156

## RK-51 A performance review record quotes private text from a session transcript
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-09, add-performance-review
- statement: If a reviewer quotes a condensed trajectory's text (a command, a path outside the repository, a task the user typed) in the review record, then that text is published in the public repository, for the user, whose private details it may hold.
- mitigation: reduce: the evidence packs stay in the session scratchpad; the `performance-review` skill tells the reviewer to cite runs and call numbers and to quote no transcript text beyond tool names and repository paths; the prompt audit of the skill checks the rule, and the Lead reads each record before its commit
- owner: Lead
- review: at the first review cycle's record
- links: B-156

## RK-52 The unmaintained metrics tool breaks on a newer Python and the trend loses its method
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-10, add-code-metrics
- statement: If radon, with no release since 2023-03, fails or warns on a Python the project moves to, then the code metrics stop at CLOSE or change their method, for the retro, whose trends lose comparability across that step.
- mitigation: reduce: the trial of 2026-12-10 ran radon on 3.11, 3.13 and 3.14 without error; each row records the Python, radon and coverage versions, so a step from an upgrade shows; ADR-44 names the fallback (lizard and pygount) and its trigger
- owner: Lead
- review: at each Python upgrade of the project's environment, and at each retro
- links: B-186, ADR-44

## RK-53 The third-party gitleaks wheel ships a changed binary or downloads one
- status: open
- likelihood: low
- impact: high
- since: 2026-12-11, add-security-architect
- statement: If the `nogoo9-gitleaks` wheel, kept by one maintainer with no named author, ships a binary other than the official gitleaks release, or its wrapper downloads one, then every gate run executes untrusted code on the user's machine with access to the working tree.
- mitigation: reduce: `uv.lock` pins the wheel's hash; the secret scan checks the bundled binary's sha256 against the official v8.30.1 release before every run and calls the binary directly, never the wrapper's console script; the spike of 2026-12-11 found the bundled binary byte-identical to the official one
- owner: Lead
- review: at a gitleaks upgrade, when upstream gitleaks publishes its own PyPI package, or at Betterleaks 1.0 (upstream gitleaks is feature-frozen)
- links: B-172, ADR-46

## RK-54 The Google refresh token leaks
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-14, investigate-google-calendar
- statement: If the Google Calendar credentials file's refresh token and client secret reach the repository, a transcript or a log, then whoever holds them can read, change and delete the events in tq's calendar until the user revokes access, against "private by default".
- mitigation: reduce: ADR-47 rule 4; the scope `calendar.app.created` limits the token to the calendar tq created; the file is `0600` in tq's data folder, opened with `O_NOFOLLOW` and checked with `fstat`, refused when any group or others bit is set or another user owns it; no token, code, verifier or client secret appears in output, errors or tracebacks (QS-19); the secret scan gate and `tests/shared/unit/test_no_secrets.py` know Google's client-secret and refresh-token shapes; Read, Edit and Bash deny rules on `google-calendar.json*` and `client_secret*.json`, written as patterns anchored at the filesystem root (ADR-49 rule 9; the Bash rules are best effort, since they match a command's text); agents never run `tq calendar` commands unless the user asks, and the test data home is never connected (profile "Running safely" and `CLAUDE.md` "Safety"); `tq calendar disconnect` revokes the token first, then rewrites the file without the token and keeps the client (ADR-49 rule 8), so the client secret stays on disk by design; a reconnect leaves the old token at Google, since revoking it would also end the new one (ADR-49 rule 7); the README says not to share the data folder whole
- owner: Lead
- review: at connect-google-calendar's PROPOSE, and when the credentials file's home or format changes
- links: ADR-47, B-166, B-215, ADR-46

## RK-55 Google's client rules force a weekly reconnect or block the owner
- status: open
- likelihood: high
- impact: medium
- since: 2026-12-14, investigate-google-calendar
- statement: If the user's desktop OAuth client stays in Testing, or Google blocks its owner at the unverified-app screen after publishing, then the refresh token ends every 7 days and `tq calendar sync` refuses weekly, for the user who relies on the calendar view.
- mitigation: accept: for now, the spike of 2026-12-14 found that an Internal client refuses a personal Gmail account (`org_internal`), and the user chose to keep their External client in Testing at this stage, so the 7-day expiry Google documents is expected (not yet observed); reduce: the refusal names `tq calendar connect` as the next step, the README explains publishing In production, and Google's "Personal mode" route is the named fallback if publishing blocks the owner
- owner: solution architect
- review: when the user publishes the client In production, at the first refused sync, and when Google changes its OAuth policy for unverified apps
- links: ADR-47, B-166, B-215

## RK-56 tq's push overwrites or removes what the user did in Google
- status: open
- likelihood: medium
- impact: low
- since: 2026-12-14, investigate-google-calendar
- statement: If the user moves, edits or deletes a tq event in Google Calendar, then the next sync puts it back as tq has it, against "predictable behavior" for a user who expects the change to stick.
- mitigation: transfer: the connect text and the README say that tq wins over edits made in Google (a one-way push, the user's answer 1a); events tq did not create are left alone (answer 4a)
- owner: solution architect
- review: at the first report of a lost calendar edit, or a request for two-way sync
- links: ADR-47, B-166, B-215, QS-04

## RK-57 A shared trace carries what the user typed into a refused or crashing command
- status: open
- likelihood: low
- impact: medium
- since: 2026-12-14, add-agent-logging
- statement: If the user pastes the trace file into a bug report or hands it to an agent that shares it, then a task title or due value quoted in a refusal or crash message leaves the machine, against the privacy the trace's allowlist gives its other fields.
- mitigation: accept: the trace is opt-in (`TQ_TRACE`) and owner-only (mode 600); the command's words are kept only as option names, task IDs and a count (the user's answer 5); refusal and crash messages are kept by the user's answers 3 and 4; the README says to read a trace before sharing it
- owner: solution architect
- review: when connect-google-calendar (B-215) lands, since its crashes are traced from its first day; when sync-google-calendar (B-224) adds HTTP details to the trace; or at the first report of a shared trace that held a title
- links: B-220, ADR-47

## RK-58 A sign-in address reaches the shell or its history
- status: open
- likelihood: low
- impact: low
- since: 2026-12-14, connect-google-calendar
- statement: If the user finishes pasting the redirect address just as the browser's redirect wins, then the pasted line, with a used authorization code, is read by the shell after tq exits and lands in its history, against "private by default".
- mitigation: reduce: the cli flushes pending terminal input when the listener wins (ADR-49 rule 3e); the code is single-use and bound to a PKCE verifier held only in memory
- owner: solution architect
- review: at connect-google-calendar's security review, and at the first report of an address in a shell history
- links: QS-19, ADR-49, ADR-47, B-215
