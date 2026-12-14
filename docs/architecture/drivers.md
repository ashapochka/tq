# Drivers

What every architecture decision and technology comparison is judged against. A
driver is a need of this project, not a preference. Each line says where it was
recorded. Change a driver by editing this file in the same change that needs it.

## Quality attributes

In rough order of weight:

- **Data safety.** A crash or interrupt leaves a task whole or absent, never half
  written, and two terminals may write at the same time (add-task-command).
- **Readable for the reviewer.** The user reviews the Python code and is not a
  low-level specialist, so plain code beats clever code (`CLAUDE.md`).
- **Predictable behavior.** The same input always gives the same answer; ambiguous
  input is refused, not guessed (flexible-due-input).
- **Testable without the machine.** The clock, the time zone and the data
  directory are injected or pinned, so tests do not depend on where they run
  (add-task-command, `CLAUDE.md`).
- **Fast start.** `tq watch --once` runs from a shell prompt hook, so start-up time
  matters; it was measured at about 28 to 43 ms under WSL (add-task-command,
  flexible-due-input; B-07), and the hook at about 38 ms (add-task-notifications, ADR-14).
- **Recoverable by default.** Nothing a single everyday command does is
  unrecoverable: `undo` takes back `done`, and `restore` takes back `rm`. The one
  irreversible command, `purge`, erases only tasks already in the bin, lists them and
  asks first, unless `--yes` is given, and refuses to read an answer that does not come
  from a terminal (add-done-and-rm; reopen-and-purge, ADR-24). A reschedule
  (`tq 3 --due …`, `--due none`) is taken back by giving the old due time again while
  that time is still ahead; the old due time of a task already past it is not kept, so
  that reschedule cannot be taken back (reschedule-and-duplicate, a trade-off for `add`'s
  refusal of past times, accepted by the user at its G2; RK-20).
- **Reaches the user on time.** A task that comes due is reminded once for each due time it is given, while the user
  works in a terminal: by `tq watch` in a pane, by the prompt hook, or by a Windows
  notification (add-task-notifications, ADR-14).
- **Diagnosable after the fact.** When the user asks for it (`TQ_TRACE`), what a command did,
  how it ended and where it failed can be read afterwards, by the user or an AI agent,
  without running it again and without the task's text (ADR-48; B-220). It weighs below
  every product attribute, those listed after the team's below included, and above the
  team's (the user at add-agent-logging's G1, 2026-12-14).
- **Team turnaround.** The agent team takes a change from G1 to G2 within the minutes
  and cost estimated at its PROPOSE, and its QA passes stay short, so the user's waits
  and costs stay predictable. It weighs less than every product attribute above (L-46)
  (the user at speed-up-qa's G1, answering the architect's F-01; B-117; accepted at
  speed-up-qa's G2, 2026-12-02).
- **Reusable team core.** The agent team's core (its agents, skills, team tools and record
  formats) can be copied to another project and run there with only the adapter rewritten
  (the profile, the map, the commands, the rules, the hook scripts and the specs); no core
  file names this project (ADR-17). It weighs with team turnaround, below every product
  attribute (L-46) (the user at lessons-into-skills' G1, B-121; separate-team-core).
- **Private by default.** Secrets and the user's personal data stay on the machine and out
  of the repository, logs and reports (RK-21, RK-41; add-security-architect).
- **Shows tasks in the user's calendar.** The user asked to see their tasks in their Google
  Calendar (B-166, 2026-12-08): tq pushes the open tasks that have a due time, one way, into
  a calendar it creates, only when the user runs the push, and the titles and due times are
  the only personal data that leave the machine (ADR-47; investigate-google-calendar). It
  weighs below every attribute above: no integration would score higher on them, and the
  user's request is what pays for it (the stack evaluation's F-01).

## Quality scenarios

Measurable forms of the quality attributes above, for evaluations and decisions (ADR-21).
Each has six parts (source, stimulus, artifact, environment, response, measure) and a
rating of importance and difficulty, each H, M or L. A scenario refines an attribute
above and never adds a driver; change one in the change that needs it. A measure that
has not been confirmed says "assumed".

### QS-01 An interrupted write leaves a task whole or absent
- attribute: data safety
- source: the operating system or the user
- stimulus: the process is killed or the machine loses power during a command that writes
- artifact: the task database
- environment: normal operation
- response: the next command opens the database; every task is as before the command or as after it
- measure: no half-written task and no unreadable database, for any interruption point
- rating: H/M
- origin: add-task-command

### QS-02 Two terminals write at the same time
- attribute: data safety
- source: the user, in two terminals
- stimulus: two commands write to the database at the same moment
- artifact: the task database
- environment: normal operation
- response: both writes are stored, or one waits and then fails with a message
- measure: no lost or mixed task; a refused write says so and exits non-zero
- rating: H/M
- origin: add-task-command

### QS-03 The reviewer understands a change from its diff
- attribute: readable for the reviewer
- source: the user, who reviews the code and is not a low-level specialist
- stimulus: a change's diff is reviewed
- artifact: the source modules the change touches
- environment: review before acceptance
- response: each changed function is understood without tracing other modules
- measure: modules at 200 lines or less and functions within the conventions' limit; no lint or type suppression without a written reason
- rating: H/M
- origin: `CLAUDE.md`

### QS-04 The same input gives the same answer
- attribute: predictable behavior
- source: the user
- stimulus: a command runs twice with the same input, clock and data
- artifact: the command-line program
- environment: normal operation
- response: the same output both times; ambiguous input is refused, not guessed
- measure: identical output; every ambiguous input exits non-zero with a message
- rating: H/L
- origin: flexible-due-input

### QS-05 Tests pass on any machine
- attribute: testable without the machine
- source: a developer or the gates
- stimulus: the test suite runs under another time zone and data directory
- artifact: the test suite
- environment: any development machine
- response: the same results as on the author's machine
- measure: the full suite passes under any `TZ`; no test opens the real data directory, and no test writes to the real state home (an autouse fixture pins `XDG_STATE_HOME` and clears `TQ_TRACE`; add-agent-logging)
- rating: H/L
- origin: add-task-command, `CLAUDE.md`

### QS-06 A shell prompt hook stays fast
- attribute: fast start
- source: the user's shell
- stimulus: a shell prompt runs a read-only command at every prompt
- artifact: the command-line program
- environment: WSL, warm file cache
- response: the output appears without a noticeable pause
- measure: start-up of about 50 ms or less (assumed target; measured 28 to 43 ms, B-07; `tq list` on an empty database, installed command, 50 runs: median 31 ms and p95 33 to 38 ms before route-external-reads-through-storage, median 37 ms and p95 40 to 43 ms after it, the configuration read at every start, ADR-22; ADR-14's spike, 2026-11-29: `tq list` median 37.7 and 38.3 ms, p95 40.3 and 40.4 ms; the prompt hook `tq watch --once` with nothing due, 20 tasks, installed from add-task-notifications: median 37.8 and 37.9 ms, p95 40.5 and 40.7 ms; check-hook-startup, 2026-12-02, installed from 79bde9f, 20 tasks, 20 warm-up runs: `watch --once` median 42.8 to 44.3 ms over 4 rounds of 50, p95 47.0 to 47.5 ms; `tq list`, 5 tasks: median 39.6 ms, p95 41.0 ms)
- rating: M/M
- origin: add-task-command, flexible-due-input

### QS-07 A removed task can be brought back
- attribute: recoverable by default
- source: the user
- stimulus: the user removes the wrong task
- artifact: the task database
- environment: normal operation
- response: one command brings the task back as it was
- measure: a removed task is restored by one command, and a task done by mistake is put back by `undo`; the one irreversible command, `purge`, erases only tasks in the bin and asks first unless given `--yes`, and refuses without a terminal; a reschedule of a task already past its due time loses that due time (reschedule-and-duplicate)
- rating: H/L
- origin: add-done-and-rm

### QS-08 A due task reaches the user once and on time
- attribute: reaches the user on time
- source: the clock
- stimulus: a task's due time passes while the user works in a terminal
- artifact: `tq watch`, its prompt-hook form `tq watch --once`, and `--toast`
- environment: WSL, `tq watch` running in a pane or the hook in the shell's start-up file
- response: one reminder for each due time, in one channel; a task done, in the bin or with no due time is never reminded
- measure: within one watch interval (30 s) of the due time, plus about 0.45 s with `--toast` (assumed target; ADR-14)
- rating: H/M
- origin: add-task-notifications

### QS-09 A change reaches G2 within its estimated minutes
- attribute: team turnaround
- source: the user, approving a proposal at G1
- stimulus: a planned change with a PROPOSE estimate is approved at G1
- artifact: the change lifecycle: the Lead, its agents, the gates and the QA passes
- environment: normal lifecycle operation, the user answering at G1 and G2 only; a fast-lane fix (no G1, no estimate) is not counted
- response: the acceptance report is written, and the change's actual minutes from G1 to that report go into `docs/team/estimates.md`
- measure: actual minutes at or under the upper bound of the estimate for at least 80% of the changes in a retro window (assumed target); measured over the 26 rows of `docs/team/estimates.md` that have an estimate (add-architecture-method-skills to choose-notification-channel): 20 of 26 at or under (77%), the 6 over are close-qa-runner-gaps 239 (30-75), add-workflow-script 68 (20-50), settle-database-failures 115 (40-80), slim-test-layers 62 (25-60), improve-qa-runner 195 (45-90) and close-spec-gaps 75 (25-55); the last 7 rows: 6 of 7; median actual 58.5 min (by size: small 12, medium 35, large 67.5); source: `docs/team/estimates.md`, columns Estimate min and Actual min; tracked as the KPI `turnaround` of the KPI record (`docs/team/kpis.md`), per window in the analytics notebook and per change at G2 (B-117)
- rating: M/M
- origin: speed-up-qa (the user's answer to the architect's F-01, B-117; accepted at its G2, 2026-12-02)

### QS-10 A change costs no more than its estimate
- attribute: team turnaround
- source: the user, approving a proposal at G1
- stimulus: a planned change with a PROPOSE estimate is approved at G1
- artifact: the change lifecycle: the Lead's session and every agent run charged to the change
- environment: normal lifecycle operation; costs at list-price equivalents; a fast-lane fix is not counted
- response: the change's cost is harvested into the cost ledger (`records/team/agent-runs.csv`) and its total goes into `docs/team/estimates.md`
- measure: actual USD at or under the upper bound of the estimate for at least 90% of the changes in a retro window (assumed target); measured over the same 26 rows: 24 of 26 at or under (92%), the 2 over are settle-add-and-due-behavior 33.92 (16-27) and add-workflow-script 30.30 (15-25); the last 7 rows: 7 of 7; source: `docs/team/estimates.md`, columns Estimate USD and Actual USD, the agents' part from `uv run python scripts/team/agent_costs.py report --change NAME`, the Lead's part as its acceptance report apportions it; tracked as the KPI `cost` of the KPI record (`docs/team/kpis.md`), per window in the analytics notebook and per change at G2 (B-117)
- rating: M/L
- origin: speed-up-qa (the user's answer to the architect's F-01, B-117; accepted at its G2, 2026-12-02)

### QS-11 A change's QA passes stay short
- attribute: team turnaround
- source: the Lead, through the workflow script's `qa-start` and `qa-end` or a fixes pass
- stimulus: a change's scripted QA pass runs the pack the change selects, and the QA engineer covers the brief's gaps
- artifact: the QA runner, the scenario pack and its areas (`qa/scenarios/`, `qa/areas.json`), and the QA engineer's run
- environment: WSL; a change that does not select the slow set, or one that does (ADR-28, rule 6)
- response: every selected scenario reports its result, and no scenario outside the slow set waits on the real clock
- measure: a pack without the slow set in 150 s or less, with it in 290 s or less (assumed targets, ADR-28's desk arithmetic), and the QA engineer's run within its 20-minute time box (L-40); measured before speed-up-qa (R-07, `records/team/retro/R-07/`, from session transcripts): a full pass 747 s, of which 610 s in seven real-clock scenarios, median scenario 0.2 s; 17 scripted passes, median 9 min; 5 QA engineer runs, median 16.3 min, 3 of 5 within the box (overruns 24.3 and 64 min); measured at speed-up-qa: the pack without the slow set, 199 scenarios in 189 s; source: the runner's last line (`in <s> s`), copied into `qa/LOG.md`'s scripted-pass line for `qa-start`'s pass and into the acceptance report's QA line for the packs of `qa-end` and `fixes` (the Lead's runs, which the run log does not hold), and the acceptance report's QA line for the QA engineer's minutes; tracked as the KPIs `qa-pack` (the median `qa-end` pass, whose kind in the time records is `qa pack`) and `qa-engineer` of the KPI record (`docs/team/kpis.md`), per window in the analytics notebook and per change at G2 (B-117)
- rating: M/M
- origin: speed-up-qa (the user's answer to the architect's F-01, B-117; accepted at its G2, 2026-12-02)

### QS-12 A wait reaches the user's phone
- attribute: team turnaround
- source: the Lead, or Claude Code's `Notification` hook
- stimulus: the team stops for the user at a wait point (an interview, a gate, a grooming's plan brief, an escalation, a permission prompt, an idle session)
- artifact: the notifier, Telegram's bot channel and the user's phone (ADR-27, ADR-29)
- environment: WSL with network access; the phone with Telegram's battery setting "Unrestricted"; Telegram Desktop open or closed
- response: a notice with the wait's kind and, from the Lead, a brief arrives on the phone with sound, and on the desktop as a toast
- measure: on the phone within about a minute (assumed target, ADR-27 item 4); measured at build-notifier's G2 demo
- rating: M/M
- origin: build-notifier (the architect's F-04 at its `/architect decide`; accepted at its G2, 2026-12-02)

### QS-13 Unattended work that dies or hangs is reported
- attribute: team turnaround
- source: a dead session, a closed terminal, a stopped WSL, a sleeping machine or a hung run
- stimulus: the pings stop while the team works unattended
- artifact: the watchdog, the `PostToolUse` activity marker and the healthchecks.io check (ADR-29)
- environment: a watchdog started at the user's go-ahead; the check's period 5 minutes and grace 5 to 10
- response: healthchecks.io alerts the user through Telegram and email; nothing alerts while the team waits for the user
- measure: a dead session alerted within about 15 minutes of the last ping, a hang within about 50 minutes of the last tool call, no alert while waiting (assumed targets, ADR-29 rule 6); measured at build-notifier's G2 demo
- rating: M/M
- origin: build-notifier (the architect's F-04 at its `/architect decide`; accepted at its G2, 2026-12-02)

### QS-14 The Lead's share of the team's cost stays within its target per kind of change
- attribute: team turnaround
- source: the user
- stimulus: a retro window closes
- artifact: the Lead's session and what it delegates (ADR-34)
- environment: a window of changes run by the Lead with its makers, checkers and the drafter
- response: the two lead-share KPIs are computed per change, from the estimates record's actual cost less the agents' cost in the cost ledger (`docs/team/kpis.md`)
- measure: at or under 70% for team changes and 40% for other changes (the user's targets at the grooming after R-10, B-162, 2026-12-09; before them one target of 50%, B-125); at this change: 80% and 60% in the newest window, so not yet met
- rating: M/M
- origin: delegate-lead-drafting (the architect's F-06 at its `/architect decide`; accepted at its G2, 2026-12-04)

### QS-15 A copy of the team core needs no edit to a core file
- attribute: reusable team core
- source: the user
- stimulus: the team core is copied to another project
- artifact: the core files: the agents, the skills, the team tools and the team record formats, known by the map's `team core` key (ADR-17, ADR-20, ADR-30, ADR-37, ADR-38)
- environment: a new project whose adapter (the profile, the map, the commands, the rules, the hook scripts and the specs) is rewritten for it
- response: the team runs a change there with the core files unchanged; every project fact a core file needs comes through the profile or a map key
- measure: zero core files edited for the copy, checked on every gate run: no core file names a project term taken from the profile, and every core citation of a location names a key in the map (ADR-37, FT-2); the check covers the entries the map's `team core` key carries: the agents, the skills, the carried records, the core scripts and their tests (ADR-38, ADR-39; the literal-path rule over all but the records with entries and the tests); the copy itself is `scripts/team/copy_core.py`, checked by FT-H on every gate run (ADR-41); the first real copy is the field check (assumed until then)
- rating: M/M
- origin: separate-team-core (B-121, the user at lessons-into-skills' G1, 2026-12-02; the measure chosen at separate-team-core's PROPOSE interview, 2026-12-05)

### QS-16 A phase step after a compaction waits for its phase file
- attribute: team process
- source: the Lead's own session
- stimulus: the Lead takes a guarded step of a lifecycle phase whose file it has not read whole in the session (after a compaction, a resume, or never)
- artifact: the phase guard and the change lifecycle's phase files (ADR-42)
- environment: a project that wires the phase guard, during any change
- response: the hook denies the step and names the phase file to read, or the gate still open
- measure: every step in the guard's step table, in one hook call (about 0.03 s), checked on every gate run by the guard's tests
- rating: M/M
- origin: split-change-lifecycle (the architect's design review, F-07; accepted at its G2, 2026-12-08)

### QS-17 A secret in a file a commit could carry fails the gate
- attribute: private by default
- source: a change
- stimulus: a token-shaped secret is in a file a commit could carry
- artifact: the secret scan gate (ADR-46)
- environment: a gate run before the commit
- response: the gate fails and names the path, the line and the rule, never the value
- measure: a secret of a shape the scanner's rules know fails the gate, and a scan takes under 5 s (1.56 s on 2026-12-11, 1,341 files)
- rating: H/L
- origin: add-security-architect (B-172)

### QS-18 A calendar push with no network or a refused sign-in changes nothing
- attribute: shows tasks in the user's calendar
- source: the user
- stimulus: `tq calendar sync` runs with no network, a timeout, or a refresh token Google refuses
- artifact: the calendar push (ADR-47)
- environment: normal operation, the credentials file in place
- response: one line naming the next step, exit status 1, and the task database unchanged
- measure: assumed: every such failure gives exactly one line and status 1, and the database file's content is byte-equal before and after
- rating: H/M
- origin: investigate-google-calendar (B-166)

### QS-19 No Google secret appears in what tq prints
- attribute: private by default
- source: the user, or a failure
- stimulus: a calendar command runs, succeeds or fails, a traceback included
- artifact: the calendar commands and storage's network and credentials modules (ADR-47)
- environment: normal operation, and every failure path
- response: no token, authorization code, PKCE verifier or client secret appears in standard output, standard error, an error message or a traceback
- measure: assumed: tests that run each command and failure with fake secrets find none of them in any output, nor in the trace those runs write with `TQ_TRACE=1` (ADR-48)
- rating: H/M
- origin: investigate-google-calendar (B-166; security review of 2026-12-14)

### QS-20 A failed command can be diagnosed from its trace
- attribute: diagnosable after the fact
- source: the user, or an AI agent helping them
- stimulus: a command run with `TQ_TRACE=1` is refused, fails in storage or crashes
- artifact: the trace (`tq.domain.trace`, `tq.storage.trace_file`, `tq.service.tracing`; ADR-48)
- environment: normal operation, and every failure path
- response: one line names the command, its option names and task IDs, the data folder, the exit status and the error's kind, message, cause and frames, and holds no title or option value; the command's output and exit status are as without the trace
- measure: assumed: the command-trace scenarios pass
- rating: M/L
- origin: add-agent-logging (B-220)

## Constraints

- Runtime uses the Python standard library only; development tools are not
  runtime dependencies (add-task-command).
- Python 3.13 or newer (`pyproject.toml`; raised from 3.10 for `tomllib`, then to 3.13,
  the Python the gates run on, ADR-22).
- Runs mainly under WSL; the data file must be on the Linux filesystem, not under
  `/mnt` (add-task-command).
- One user, one machine, one local SQLite file (add-task-command, add-task-list).
- Behavior is defined by the specs under `openspec/specs/`; code and tests follow
  them (add-task-command).
- Modules stay at 200 lines or less (split-oversized-modules).

## Out of scope

- Several users or several machines sharing tasks, and any network service. The
  design assumes a personal task list on one machine (add-task-list). One exception: the
  outgoing HTTPS calls to Google's sign-in service and Calendar API that `tq calendar`
  makes when the user runs it (ADR-47; investigate-google-calendar). Nothing listens for a
  connection, except `tq calendar connect`'s one-request listener on `127.0.0.1`, closed
  when connect ends (ADR-49). No other command touches the network.
- Windows-native operation: the supported environment is Linux, including WSL.
- A graphical interface.
