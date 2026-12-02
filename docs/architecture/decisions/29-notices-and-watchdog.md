# ADR-29 Notices come from the Lead at each wait point and from a Claude Code hook; the watchdog lives and dies with the session and pings only while the team works unattended
- status: accepted
- date: 2026-12-02
- origin: build-notifier

The solution architect drafted this record (`/architect decide`, 2026-12-02); the Lead
simplified its state handling (Options considered, the last row) before G1.

## Context

- **The question.** How the team's notices are triggered, and when and from where the
  healthchecks.io watchdog pings. build-notifier (B-112) builds both, and ADR-27 left them
  to it: its Consequences say "The heartbeat raises false alarms when the machine sleeps or
  the user stops work: build-notifier needs a rule" and "The watchdog's host must outlive
  the terminal … build-notifier starts it from something that outlives the terminal".
- **This record extends ADR-27.** Its Parts A to C stand: the Telegram bot, the
  healthchecks.io check (a 5-minute period, a grace of 5 to 10), the owner-only secret file.
  It replaces one item of ADR-27's Consequences, the watchdog's host that outlives the
  terminal, with the spike step that tests it, and decides the false-alarm rule ADR-27 left
  open. Superseding ADR-27 as a whole would mark Parts A and C superseded while they stand,
  and B-116's trigger cites Part A.
- **The user's answers** (build-notifier, PROPOSE interview, 2026-12-02):
  - *Spike:* build first against a fake channel; the bot, the check and the secret file
    come at G2, and the demo sends the first real notice.
  - *Triggers:* the Lead calls the notifier with a short brief at each wait point; a Claude
    Code `Notification` hook sends a generic notice when the session waits on a permission
    prompt or sits idle (a settings change the user approved).
  - *Watchdog rule:* ping only while the team works unattended, from the user's go-ahead
    until a notice says the team waits; pause the check through healthchecks.io's API (a
    second secret, its API key).
  - *Host:* with the session, in WSL: a background process that pings while the Claude Code
    session's process lives and ends with it. No Windows scheduled task.
  - *Hang check:* a `PostToolUse` hook touches a file on every tool call, the agents'
    included; after 30 minutes without one, the watchdog stops pinging.
  - *Secret file:* a permission rule in the project settings denies the agents reading or
    editing it.
- **Facts.** `.claude/settings.json` held no hook before this change. ADR-17 puts hook
  commands and settings in the adapter. The gates require 100% branch coverage of
  `scripts/` and strict mypy (ADR-18). From healthchecks.io's API documentation, not
  verified (ADR-27 already lists the pause API as not verified): `POST
  /api/v3/checks/<uuid>/pause` with an `X-Api-Key` header pauses a check, which needs a
  full-access key; a paused check returns to "up" at its next ping unless its manual-resume
  option is set [H3].
- **Hypotheses the G2 demo settles:** project-settings `PostToolUse` hooks fire for the
  agents' tool calls; a command started in the background from the Bash tool outlives that
  call; the session's process is found by walking `/proc` to a process named `claude`; the
  `Notification` hook's input names its kind; whether `idle_prompt` fires while a
  background agent or command runs (rule 3 holds either way).
- **Drivers.** Team turnaround (QS-09; B-109: "the user often misses the moment the team
  needs them"); readable for the reviewer (QS-03); testable without the machine (QS-05). No
  product scenario is touched.

## Decision

1. **Two notice paths, one sender.** Both go through the one notifier script, which follows
   ADR-27 Part A (escaping, the 4096-character cut, timeouts, the token never printed).
   - (a) The Lead sends a notice with a short brief before it stops for the user: the
     PROPOSE interview, G1, G2, the grooming's plan brief, an escalation, a request to start
     the next change in a new session. The lifecycle skill names these points and cites the
     notifier through the profile (ADR-17).
   - (b) A `Notification` hook in `.claude/settings.json` sends a generic notice for
     permission prompts, questions and idle waits: its kind and the project's folder name,
     never the hook's message text, which can quote a command.
2. **Working is a running watchdog.** The Lead starts the watchdog as a background command
   whenever a request of the user's starts work that runs without them: a lifecycle
   go-ahead, "start next" or its like, a fix to make, any long task; and it ends that work
   with a notice, whether it finished, waits at a gate or is blocked (the user at G1: "if I
   asked for a long running task and it finishes or stucks I should be notified"). While it runs, the team works unattended;
   when it is stopped, the team waits. Its pid file, the activity marker and the time of the
   last notice live in a state folder outside the repository, `$XDG_STATE_HOME/agent-team/`
   (`~/.local/state` when the variable is unset, empty or relative, as ADR-27 item 3 reads
   `XDG_CONFIG_HOME`). No secret goes there. One watchdog runs at a time.
3. **Waiting starts with every Lead notice, never with a hook.** The notifier's send stops
   the watchdog and then pauses the check, so the Lead cannot do one without the other. No
   hook notice stops it. Claude Code may report an idle session while background agents
   and timers still work, which is how the lifecycle waits, so the `idle_prompt` hook stays
   silent while a watchdog runs: that work ends with the Lead's own notice, and if the
   Lead forgets it, the hang rule alerts. With no watchdog running, the idle hook sends its
   notice. Permission prompts and questions leave the watchdog running too, since no hook
   fires when they are answered and nothing would start it again; an unanswered prompt is
   reported by the hang rule as a second signal. (The prompt auditor's F-01 at
   build-notifier's VERIFY changed this rule from "the idle hook stops the watchdog".)
4. **No ping after the pause.** Stopping sends `SIGTERM` to the watchdog and waits until its
   process has exited (at most 15 seconds) before the pause request goes out. Only the stop
   pauses; the watchdog never does.
5. **The watchdog pings when both hold**, checked every 5 minutes (ADR-27 Part B): the
   session's process is alive, and the activity marker is younger than 30 minutes. When the
   session's process is gone, it exits without a ping and without a pause: a session that
   dies while working is the alarm.
6. **The watchdog lives with the session, in WSL** (replacing ADR-27's "outlive the
   terminal" item). It records the nearest ancestor process named `claude` and exits with
   it. A closed terminal, a stopped WSL, a sleeping machine or a crashed watchdog stop the
   pings while working; with ADR-27's period of 5 and grace of up to 10 minutes, the user is
   alerted about 15 minutes after the last ping. A hang is alerted about 40 to 50 minutes
   after the last tool call (30 + up to 5 + 5 + up to 10). Nothing alerts while the team
   waits, so a sleeping machine or a user who stopped work raises no alarm.
7. **The activity marker** is touched by a `PostToolUse` hook in `.claude/settings.json`
   (a plain `touch`); the watchdog reads only its modification time.
8. **Secrets** stay as ADR-27 Part C says. The file gains healthchecks.io's full-access API
   key, used only by the pause; the check's id is the last part of the ping URL. The
   project settings deny the Read and Edit tools on the file's default path; this reduces
   accidental reads only, since a shell command is not covered (RK-21).
9. **Testable without the machine (QS-05).** The watchdog's loop takes its clock, sleep,
   pinger, session check and output as arguments; the tests pin `XDG_CONFIG_HOME`,
   `XDG_STATE_HOME` and `HOME` to temporary folders, use a local fake server for Telegram and
   healthchecks.io, and a fake `powershell.exe`. No test reaches a real service.

Not decided here: replies from the phone (B-115); several sessions working at once (one
user, one machine, one check); sending healthchecks.io's `/fail` on a hang (a tuning step if
the hang alert proves too slow in use).

## Options considered

| Option | Why not, or why chosen |
|---|---|
| Keep ADR-27's consequence: a watchdog that outlives the terminal (a Windows scheduled task, or WSL kept running) | It must then tell a dead session from a waiting one by itself, and one that keeps pinging after the session dies hides the death it is for. A scheduled task needs `powershell.exe` and setup on the Windows side, which the user declined |
| **A session-bound background watchdog, a live or paused check (chosen)** | The outside service is what outlives everything, so the watchdog's death is the alarm. Sensitive to the session lookup and to the background command surviving the Bash call (the G2 demo) |
| Ping from the `PostToolUse` hook itself, at most every 5 minutes, no background process | Simpler, and it ends with the session by construction; but not what the user chose, it puts a secret read and a network call on every tool call, and a dead session is detected only as late as a hang |
| Every notice pauses, the permission and question hooks included | Matches "a notice says the team waits" literally, but nothing starts the watchdog again after a prompt is answered, so the rest of the unattended work goes unwatched |
| The watchdog pauses on its next tick instead of the stop | No race, but the pause comes up to 5 minutes late; a terminal closed in that window means no pause and a false alarm |
| A state file (working or waiting) and a lock around read-and-ping and around state-and-pause (the architect's draft) | Closes the ping-after-pause race too, but adds a state file, a lock and a start command; waiting for the stopped watchdog's exit gives the same order with one process as the only state, which reads more plainly (QS-03) |
| Supersede ADR-27 as a whole, or edit its consequence in place | Parts A to C are unchanged; `.claude/rules/adr.md` forbids rewriting a record into its opposite |

## Consequences

- **Easier.** An alert has one meaning: unattended work died or hung. Waits, nights and a
  sleeping machine raise nothing. No component on the Windows side. The watchdog needs no
  shutdown path of its own besides `SIGTERM`.
- **Harder.**
  - A full-access API key is a new secret: it can change or delete the account's checks
    (RK-21).
  - A crashed watchdog while working gives a false alarm; accepted, since watching is lost.
  - A Lead that forgets to start the watchdog leaves unattended work unwatched, with no
    signal (RK-24).
  - The session lookup depends on Claude Code's process name (RK-23).
  - A `SIGTERM` that lands while a ping is on the wire leaves a window of milliseconds in
    which that ping could reach healthchecks.io after the pause; accepted.
  - A single tool call longer than 30 minutes (a long command, or an agent run whose own
    tool calls do not reach the marker) trips the hang rule while work goes on; accepted:
    the lifecycle's time boxes keep runs far shorter (the code reviewer, build-notifier).
  - Two `watch` starts at the same moment could both pass the "already runs" check; one
    Lead starts the watchdog once per go-ahead, so this is accepted.
  - One watchdog serves every session: the state folder is shared, so with two team
    sessions at once one session's watchdog silences the other's idle notice, and the
    other's `send` stops it and pauses the check. Accepted at build-notifier's G2 as a
    stated limit, one team session at a time, until B-120 (the code reviewer's round 2,
    F-02).
  - A pid file left by an unclean end (a stopped WSL, a killed process) can name another
    process after a restart; a pid counts as the watchdog only when its command line is
    the notifier's `watch` (the code reviewer, build-notifier).
- **Must change with this record, in build-notifier.**
  - ADR-27 gains a dated line at the end of its Consequences pointing here; the item
    itself stays as written.
  - ADR-27's spike step "close every terminal and see whether the watchdog keeps pinging"
    becomes, in the G2 demo: while working, close every terminal and time the alert; while
    waiting, close them and see none come; a pause then a ping shows the check up again; a
    background watchdog survives the Bash call; the lookup finds the session; an agent's
    tool call touches the marker.
  - The profile names the notifier, the secret file and the state folder;
    `.claude/settings.json` gains the two hooks and the deny rules; the lifecycle skill
    names the wait points and the watchdog's start; RK-21's mitigation names the API key
    and the limit of the deny rules.
- **Fitness tests** (each citing ADR-29):
  1. the watchdog's module never refers to the pause (syntax tree), shown first to fail on
     a sample that does;
  2. `.claude/settings.json` holds a `PostToolUse` hook that touches the marker, a
     `Notification` hook that runs the notifier, and Read and Edit deny rules for the
     secret file's default path;
  3. a stop waits for the watchdog's exit before the pause (fakes that record the order);
  4. with the session gone, the watchdog exits without a ping or a pause;
  5. no notifier module imports the product (ADR-17).
  What these cannot see: that the Lead actually starts the watchdog and sends the notices
  (left to review and the G2 demo).
