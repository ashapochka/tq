# Proposal

## Why

The user often misses the moment the team needs them, and time is lost while the team waits
in a terminal nobody is looking at (B-109). choose-notification-channel settled the channel
(ADR-27): a Telegram bot for the phone and Telegram Desktop, a Windows toast on the desktop,
a healthchecks.io check that alerts when the machine stops checking in, and the secrets in
an owner-only TOML file outside the repository. This change builds it (B-112).

## What Changes

- **A notifier script** (`scripts/notify.py` with `scripts/notify_lib/`, standard library
  only): `send` shows a Windows toast and sends a Telegram message with a title and a short
  brief; every text is HTML-escaped and cut to Telegram's 4096 characters with a marker;
  every request has a timeout; a failed send exits non-zero with one error line that never
  holds the token or the request URL.
- **The secret file**: `$XDG_CONFIG_HOME/agent-team/notifier.toml` (`~/.config` when the
  variable is unset, empty or relative), read with `tomllib`, refused when any group or
  others bit is set or another user owns it. `init` writes an empty template with mode
  `0600` for the user to fill in. A permission rule in the project settings denies the
  agents reading or editing it (the user, at the interview).
- **Notices at every wait point**: the change lifecycle has the Lead send a notice with a
  short brief before it stops for the user (the PROPOSE interview, G1, G2, the grooming
  brief, an escalation, a request to start the next session). A `Notification` hook in the
  project settings sends a generic notice when the session waits on a permission prompt or
  sits idle, unless a notice went out in the last 15 minutes.
- **The watchdog**: `watch` runs in the background from the user's go-ahead ("apply",
  "accept", "approve", a fix to make) and pings the healthchecks.io check every 5 minutes
  while the Claude Code session's process is alive and a tool call happened in the last 30
  minutes (a `PostToolUse` hook touches an activity file). A notice that says the team waits
  stops it and pauses the check through healthchecks.io's API; the next ping resumes it. So
  an alert means the work died, hung, or the machine slept while the team worked.
- **The adapter**: the profile names the notifier, the secret file and the state folder
  (ADR-17); ADR-29 records the trigger and the watchdog's rule, amending ADR-27's consequence
  that the watchdog outlives the terminal.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The notifier is team tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-112
- Related, not completed: B-115 (replies from the phone) and B-116 (the Pushover fallback),
  parked until the notices have been used.
- Decision: ADR-29 (drafted by `/architect decide`), extending ADR-27 and amending its
  watchdog consequence. ADR-27's other choices hold.
- Risks: RK-21's mitigation names the file, its checks and the deny rule; a new entry for
  the watchdog's false or missed alarms (design, Risks).
- Tests (test engineer): new `tests/unit/notify/` (`test_notify_settings.py`,
  `test_notify_telegram.py`, `test_notify_toast.py`, `test_notify_heartbeat.py`,
  `test_notify_watchdog.py`, `test_notify_cli.py`, `test_notify_hook.py`,
  `test_notify_watch.py`), new `tests/support/fake_http.py`, `notifier_files.py`,
  `notify_env.py` and `repo_files.py`, new `tests/unit/test_no_secrets.py` and
  `tests/unit/test_claude_settings.py`.
- Code (software engineer): new `scripts/notify.py` and `scripts/notify_lib/` (corrected during apply).
- Lead: `.claude/settings.json` (two hooks and the deny rule, as the user approved);
  `.claude/skills/change-lifecycle/SKILL.md` (notices and the watchdog); `docs/team/profile.md`;
  `STRUCTURE.md`; ADR-29 and the decision index; `docs/architecture/risks.md`; `BACKLOG.md`;
  `PLAN.md`.
- Not changed: the product, its specs, the gate command, the agents' files.

## Assumptions

- The user creates the bot, the chat and the healthchecks.io check (with its Telegram and
  email integrations) and fills in the secret file at G2; until then the build and its tests
  use a fake channel, and the G2 demo sends the first real notice (the spike ADR-27 asked
  for, moved to G2 by the user).
- The `Notification` hook's input carries `notification_type` (`permission_prompt`,
  `idle_prompt`, `elicitation_dialog`) and `message`; an input without the type gets the
  generic notice. Checked in the G2 demo.
- Hooks in the project settings also run for the agents' tool calls, so the activity file
  is fresh while only agents work. Checked in the G2 demo.
- One healthchecks.io check serves this project; two projects working at once with the
  same check are out of scope.
- In a session where the secret file is missing, the hook does nothing and says nothing;
  `send` and `watch` say the notifier is not set up and exit 1, and the work goes on.
- The Claude Code process is named `claude` in `/proc/<pid>/comm` (seen on this machine);
  the watchdog finds the session as its nearest ancestor of that name.
