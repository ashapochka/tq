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
- measure: the full suite passes under any `TZ`; no test opens the real data directory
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

## Constraints

- Runtime uses the Python standard library only; development tools are not
  runtime dependencies (add-task-command).
- Python 3.11 or newer (`pyproject.toml`; raised from 3.10 for `tomllib`, ADR-22).
- Runs mainly under WSL; the data file must be on the Linux filesystem, not under
  `/mnt` (add-task-command).
- One user, one machine, one local SQLite file (add-task-command, add-task-list).
- Behavior is defined by the specs under `openspec/specs/`; code and tests follow
  them (add-task-command).
- Modules stay at 200 lines or less (split-oversized-modules).

## Out of scope

- Several users or several machines sharing tasks, and any network service. The
  design assumes a personal task list on one machine (add-task-list).
- Windows-native operation: the supported environment is Linux, including WSL.
- A graphical interface.
