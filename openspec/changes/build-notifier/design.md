# Design: build-notifier

## Interview

Asked 2026-12-02, two rounds (the earlier answers of choose-notification-channel stand:
Android, Telegram, a toast plus the channel's desktop app, notices only, a watchdog plus an
outside heartbeat):

- **Spike:** build first against a fake channel; the user creates the bot, the chat, the
  healthchecks.io check and the secret file at G2, and the demo sends the first real notice.
- **Trigger:** the Lead calls the notifier with a short brief at each wait point, plus a
  Claude Code `Notification` hook for permission prompts and idle waits (a settings change
  the user approved).
- **Watchdog rule:** ping only while the team works unattended, from the user's go-ahead
  until a notice says the team waits; pause the check through healthchecks.io's API (its API
  key is a second secret).
- **Watchdog host:** with the session, in WSL: a background process that pings while the
  Claude Code session's process lives and ends with it. No Windows scheduled task.
- **Hang check:** yes, 30 minutes without a tool call (a `PostToolUse` hook touches a file;
  the agents' calls count).
- **Secret file:** a permission rule in the project settings denies the agents reading or
  editing it.

At G1 the user approved ("apply") both open questions as recommended, and widened the second:
the watchdog also starts at "start next" and its like, and any long task the user asks for
ends with a notice when it finishes or is stuck (L-58; D8; `CLAUDE.md`).

## Context

- ADR-27 settled the channel (Telegram's `sendMessage` through `urllib`), the heartbeat
  (healthchecks.io) and the secret's home (an owner-only TOML file under
  `$XDG_CONFIG_HOME`), and listed the tests this change must have (its Consequences).
- ADR-14's Windows toast (`src/tq/storage/desktop.py`) is the desktop mechanism. The
  notifier is a team-core script (ADR-17) and must not import the product, so it has its own
  small toast module on the same mechanism (D4).
- Team scripts live in `scripts/`, the software engineer's lane; tests import them through
  `pythonpath = ["tests", "scripts"]`; every script module stays within 200 lines
  (`tests/unit/test_architecture.py`), and coverage is 100% of branches, subprocess runs
  included (ADR-18).
- The project settings `.claude/settings.json` are `{}` today; the maker and QA guards are
  hooks in the agents' frontmatter, which this change does not touch.

## Decisions

### D1 The secret file and the state folder

- The settings file is `<config>/agent-team/notifier.toml`, where `<config>` is
  `$XDG_CONFIG_HOME` when it is set to an absolute path, else `<home>/.config`. The state
  folder is `<state>/agent-team/`, where `<state>` is `$XDG_STATE_HOME` when absolute, else
  `<home>/.local/state`. The folder name `agent-team` is the core's, not this project's
  (ADR-17); the profile records both paths (D9).
- The file, as `init` writes it (mode `0600`, folder created with mode `0700`; an existing
  file is never overwritten):

  ```toml
  # The team notifier's settings and secrets (ADR-27). Keep this file mode 0600.
  # Never paste its values into a chat, a commit or a log.

  [telegram]
  bot_token = ""
  chat_id = ""

  [healthchecks]
  ping_url = ""
  api_key = ""

  [desktop]
  toast = true
  ```

- Optional keys, for the tests' fake servers and for tuning: `telegram.api_base` (default
  `https://api.telegram.org`), `healthchecks.api_base` (default `https://healthchecks.io`),
  `timeout_seconds` at the top level (default 10), `watch.period_seconds` (default 300),
  `watch.idle_minutes` (default 30).
- `load_settings` checks, in this order, and raises `NotifierError` with the reason:
  1. missing: `the notifier is not set up: <path> does not exist (run: notify.py init)`;
  2. another owner (`st_uid != os.getuid()`): `<path> is refused: it belongs to another user`;
  3. any group or others bit (`st_mode & 0o077`): `<path> is refused: group or others have
     access to it (run: chmod 600 <path>)`;
  4. not TOML: `<path> cannot be read: <the TOML error's message>`;
  5. `telegram.bot_token` or `telegram.chat_id` missing or empty: `<path> lacks
     telegram.bot_token` (the first missing key, `bot_token` before `chat_id`).
  Also refused (the software engineer's gap after group 1): a file that exists but cannot be
  read: `<path> cannot be read: <strerror>`; a non-number in `timeout_seconds`,
  `watch.period_seconds` or `watch.idle_minutes` (a TOML string, boolean, table or array):
  `<path> holds a non-number in <key>`, the key written as `watch.period_seconds`. Checked
  after step 4 and before step 5.
  The healthchecks keys are optional at load; `watch` needs `ping_url` and the pause needs
  `api_key` (D5, D6). No message ever holds a value from the file.

### D2 Telegram

- `notice_text(title, body)` returns `<b>` + escaped title + `</b>` + a blank line + the
  escaped body (`html.escape`, quotes included). When that is longer than 4096 characters,
  the body is cut so the whole, with the marker `\n[cut]` at its end, is at most 4096: the
  cut is made on the raw body, one character at a time, so no entity is split. An empty body
  gives the title alone.
- `send_message(settings, text)` POSTs JSON `{"chat_id": …, "text": …, "parse_mode":
  "HTML", "disable_web_page_preview": true}` to `<api_base>/bot<token>/sendMessage` with
  `Content-Type: application/json` and the settings' timeout. Success is HTTP 200 with
  `ok: true`. Everything else raises `NotifierError`:
  - a JSON answer with `ok: false` (any HTTP status): `Telegram answered <error_code>:
    <description>`;
  - another HTTP error: `Telegram answered HTTP <status>`;
  - a timeout: `Telegram did not answer within <timeout:g> seconds`;
  - no connection: `Telegram could not be reached: <the URLError's reason>`;
  - a 429 is retried once after its `parameters.retry_after` seconds (at most 30; 1 when
    absent), through an injected `sleep`; a second 429 is reported as above.
- The request URL holds the token: no message, and no exception that leaves the module,
  carries the URL. `urllib.error.HTTPError` and `ValueError` (a malformed `api_base`) are
  caught inside; `NotifierError` is raised `from None`, so no traceback chains to them.

### D3 The command line

`scripts/notify.py` with subcommands; every error line starts `notify: ` and goes to
standard error; exit status 0 on success, 1 on failure, 2 on a usage error (argparse).

- `send --title TITLE (--text TEXT | --file PATH)`: loads the settings; shows the toast
  when `desktop.toast` is true (a toast failure prints `notify: the desktop notice failed:
  <reason>` and does not change the status); sends the Telegram message; on success prints
  `notice sent`, records the time of the notice in the state folder (`last-notice`), then
  stops the watchdog (D6). On a Telegram failure: `notify: the notice was not sent:
  <reason>`, status 1, and the watchdog keeps running. A settings error: `notify:
  <reason>`, status 1.
- `hook`: reads the `Notification` hook's JSON from standard input (`message`,
  `notification_type`, `cwd`). It never fails the session: when the settings file is
  missing it exits 0 silently; any other failure prints its `notify:` line and exits 1
  (Claude Code shows it, the session goes on). By type:
  - `permission_prompt`: title `<project>: needs a permission`;
  - `idle_prompt`: skipped (exit 0, no output, no request) while a watchdog runs (its pid
    file names a live process): the team is working unattended, with agents or timers in
    the background, and the Lead ends that work with its own notice (the prompt auditor's
    F-01: Claude Code may report idle while background work runs); also skipped when
    `last-notice` is younger than 15 minutes; otherwise title `<project>: waits for you`.
    The hook never stops the watchdog or pauses the check;
  - `elicitation_dialog`: title `<project>: asks a question`;
  - no type: title `<project>: needs you`;
  - any other type: ignored, exit 0.
  `last-notice` is an empty file whose modification time is the time of the last notice
  that says the team waits (`send`'s, or the `idle_prompt` hook's; a permission prompt or a
  question does not touch it); it is younger than 15 minutes when `now - mtime < 900`.
  A watchdog that does not stop within 15 seconds is, for `send`, the warning
  `notify: watchdog <pid> did not stop within 15 seconds` (standard error), with no pause
  and the status unchanged; for `stop` it is that error and status 1.
  `<project>` is the last part of `cwd` (`claude` when absent), escaped like any brief. The
  body is always `Open the session to answer.`: the hook's `message` is never sent, since it
  can quote a command (ADR-29, rule 1b). No hook notice stops the watchdog (ADR-29, rule
  3): an idle wait while it runs is background work, and a permission prompt or a question
  is answered with no hook to start it again.
- Lines after a stop, for `send` (on standard output, after `notice sent`): when a watchdog
  was stopped, `watchdog <pid> stopped`, then `check paused` or the warning `notify: the
  check was not paused: <reason>` (standard error, status unchanged); nothing when none ran.
  The `hook` prints nothing on success, its warnings (a failed toast) on standard error, and exits 1
  after any warning or failure.
- Input errors: `--file` that cannot be read: `notify: cannot read <path>: <strerror>`,
  status 1; `--text` with `--file`, or neither: argparse's usage error, status 2; a hook
  input that is not a JSON object: `notify: the hook's input is not a JSON object`,
  status 1.
- `watch`: runs the watchdog in the foreground until the session ends or it is stopped
  (D5). The Lead starts it as a background command.
- `stop`: stops the watchdog and pauses the check (D6): prints `watchdog <pid> stopped`
  then `check paused`, or `no watchdog runs` (status 0, no pause).
- `init`: writes the template of D1 and prints `wrote <path>; fill in its values`; when the
  file exists: `notify: <path> already exists`, status 1.

### D4 The desktop toast

`notify_lib/toast.py` shows one toast through `powershell.exe` as ADR-14 does: the
constant script sent as `-EncodedCommand`, the toast XML (title, then the body, `scenario`
reminder, one dismiss action) as base64 on standard input, the program looked up on `PATH`,
the settings' timeout. The body shown is the first 10 lines of the brief. Failures raise
`NotifierError`: `powershell.exe was not found`, `powershell.exe did not finish within <t:g>
seconds`, `powershell.exe could not be started: <reason>`, `powershell.exe ended with
status <n>`. It duplicates about 40 lines of the product's toast: the core may not import
the product (ADR-17), and separate-team-core (B-45) keeps the two apart anyway.

### D5 The watchdog

- `watch` loads the settings; without `healthchecks.ping_url`: `notify: the heartbeat is
  not set up: <path> lacks healthchecks.ping_url`, status 1.
- It finds the session: walking up from its own parent through `/proc/<pid>/stat` (the
  fourth field is the parent) to the nearest process whose `/proc/<pid>/comm` is `claude`.
  None: `notify: no Claude Code session above this process`, status 1.
- One watchdog at a time: the state folder's `watchdog.pid` naming a live process gives
  `a watchdog already runs (pid <n>)`, status 0. Otherwise it writes its own pid, touches
  `activity` (so yesterday's file does not count as idle), prints `watching session <pid>;
  pinging every <n> s` (`<n>` is `period_seconds` formatted with `:g`), and loops (`<m>`
  below is `idle_minutes` with `:g`; `watchdog.pid` holds the pid's digits and a newline):
  1. the session's process is gone (`os.kill(pid, 0)` fails): print `the session ended;
     watchdog stopped`, remove `watchdog.pid`, status 0;
  2. `activity` is older than `idle_minutes`: no ping; print `no activity for <m> min; not
     pinging` once on entering that state;
  3. otherwise ping (`GET <ping_url>`, the settings' timeout); a failure prints `notify: the
     ping failed: <reason>` and the loop goes on. The reasons of the ping and the pause:
     `healthchecks.io answered HTTP <status>` (any answer but 2xx),
     `healthchecks.io did not answer within <timeout:g> seconds`,
     `healthchecks.io could not be reached: <the URLError's reason>`; after an idle spell, print `activity again; pinging` once;
  4. sleep `period_seconds`.
  On `SIGTERM` it removes `watchdog.pid` and exits 0.
- The loop is a plain function with injected `sleep`, `now`, `alive` and `ping`, so the unit
  tests run it without real time; the command line passes the real ones.
- The activity file is `<state>/agent-team/activity`, touched by the `PostToolUse` hook
  (D7) after every tool call, the agents' included.

### D6 Stopping and pausing

- `stop_watchdog(state)` sends `SIGTERM` to the pid in `watchdog.pid` when it is alive,
  waits until that process has exited (polling every 0.1 s, at most 15 s; still alive after
  that: `NotifierError("watchdog <pid> did not stop within 15 seconds")`, and no pause), and
  returns that pid; a stale or missing file returns `None` (and the stale file is removed).
  Waiting for the exit is what keeps a ping from landing after the pause (ADR-29, rule 4).
  The watchdog's `SIGTERM` handler raises `SystemExit(0)`, so it ends even mid-sleep.
- After a watchdog was stopped, `pause(settings)` POSTs to
  `<api_base>/api/v3/checks/<uuid>/pause` with the header `X-Api-Key: <api_key>` and the
  settings' timeout, `<uuid>` being the last path part of `ping_url`. Its failures print
  `notify: the check was not paused: <reason>` (no `api_key`: `<path> lacks
  healthchecks.api_key`); for `stop` that is status 1, for `send` and `hook` a warning only.
- A paused check resumes at its next ping, so the next `watch` un-pauses it by itself.

### D7 The project settings (Lead, as the user approved)

`.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Read(~/.config/agent-team/notifier.toml)",
      "Edit(~/.config/agent-team/notifier.toml)"
    ]
  },
  "hooks": {
    "Notification": [
      {"hooks": [{"type": "command", "timeout": 30,
        "command": "uv run --no-sync --quiet python \"$CLAUDE_PROJECT_DIR/scripts/notify.py\" hook"}]}
    ],
    "PostToolUse": [
      {"hooks": [{"type": "command", "timeout": 5,
        "command": "case \"$XDG_STATE_HOME\" in /*) d=\"$XDG_STATE_HOME/agent-team\" ;; *) d=\"$HOME/.local/state/agent-team\" ;; esac; mkdir -p \"$d\" && touch \"$d/activity\""}]}
    ]
  }
}
```

The deny rule covers the default path; a user who sets `XDG_CONFIG_HOME` widens it by
hand (the profile says so). It reduces, not removes, the risk: a shell command can still
read the file (RK-21).

### D8 The lifecycle's call sites (Lead)

`change-lifecycle` gains a "Notices" part under "Starting a change", in core words (the
notifier is "the notifier (profile: Scripts)"):

- Before stopping for the user (the PROPOSE interview's first question, the G1 brief, the G2
  report, the grooming's plan brief, an escalation, a request to start the next change in a
  new session), send a notice: title `<what>: <change-name>` (for example `G2:
  build-notifier`), and a brief of at most 5 lines: what the team needs and the
  recommendation. It also stops the watchdog.
- When a request of the user's starts work that runs without them ("apply", "accept",
  "approve", "start next" or its like, a fix to make, any long task), start the watchdog as
  a background command before the first step; and end that work with a notice, whether it
  finished, waits at a gate or is blocked (the user at G1, L-58). `CLAUDE.md` says the same
  for work outside the lifecycle.
- A notifier that is not set up, or a failed notice, is reported in one line and the work
  goes on; G2 lists failed notices under Findings as minor process findings.

### D9 The adapter and the records (Lead)

- Profile, Scripts: `- notifier: uv run python scripts/notify.py` with its subcommands.
  A new section `## Notices` (not Paths, whose paths must exist in the repository): the
  channel (a Telegram bot and a Windows toast, ADR-27), the heartbeat (healthchecks.io), the
  secret file, the state folder, and the deny rule's path.
- `STRUCTURE.md` names `scripts/notify.py`, `scripts/notify_lib/` and `tests/unit/notify/`.
- ADR-29 (from `/architect decide`, simplified by the Lead) as proposed until G2, with its
  index row; at CLOSE, ADR-27 gains the dated line ADR-29 names. RK-21's mitigation, RK-23
  and RK-24 (Risks), and QS-12 and QS-13 in `docs/architecture/drivers.md` (the architect's
  F-04: a wait reaches the phone within about a minute, with sound; while working, a dead
  session is alerted within about 15 minutes and a hang within about 50, and nothing alerts
  while waiting; both measures "assumed", rated M/M), all proposed until G2.

### D10 Fitness tests (ADR-29)

In `tests/unit/notify/`: (1) `notify_lib/watchdog.py` never refers to `pause` (syntax
tree), shown first to fail on a sample that does; (3) `send` and `stop` stop the watchdog
before the pause request (the fake server's request log and the watchdog's exit, in
order); (4) with the session gone, `watch_loop` returns without a ping; (5) no module of
`notify_lib` nor `scripts/notify.py` imports `tq` (syntax tree), shown first on a sample.
(2) is `tests/unit/test_claude_settings.py` (D7).

### D11 The review round's fixes (VERIFY)

The first review round (the code reviewer's F-01 to F-17, the prompt auditor's F-01)
changes these rules; where they differ from D1 to D10, D11 holds.

1. **Which pid is the watchdog** (code review F-01). A pid counts as a running watchdog only
   when `/proc/<pid>/cmdline` (NUL-separated) holds an argument ending in `notify.py` and
   the argument `watch`: `notify_lib.watchdog.is_watchdog(pid: int, proc: Path =
   Path("/proc")) -> bool` (False when unreadable). `stop_watchdog`, `watch`'s "already
   runs" check and the hook's check (item 3) use it instead of `pid_alive`; a pid file
   naming anything else is stale: removed, and no signal is sent.
2. **Protocol errors** (F-02). `web.request` also maps `http.client.HTTPException`
   (a bad status line, an incomplete read, a line too long) to `NotifierError("<service>
   could not be reached: <the exception's class name>")`, and reading an HTTP error's body
   is guarded the same way (an `OSError` there is worded as D2's timeout or no
   connection), all `from None`.
3. **The idle hook** (the prompt auditor's F-01, code review F-03). `idle_prompt` is
   skipped (exit 0, no output, no request) while a watchdog runs (item 1), and when no
   watchdog runs and `last-notice` is younger than 15 minutes; otherwise it sends `<project>:
   waits for you` and touches `last-notice`. No hook stops the watchdog or pauses the
   check. `watch` removes `last-notice` when it starts: a go-ahead ends the wait.
4. **The 15-minute boundary** (F-04): skipped at `now - mtime` of 899 s, sent at 901 s.
5. **The hook's input and the settings file's folder** (F-11). `hook` treats only a
   missing file (`FileNotFoundError`) as "not set up"; `load_settings` maps any other
   `OSError` from `stat` to `<path> cannot be read: <strerror>`.
6. **Numbers above zero** (F-12). `timeout_seconds`, `watch.period_seconds` and
   `watch.idle_minutes` must be finite and above zero: otherwise `<path> needs a number
   above zero in <key>` (checked after the non-number refusal).
7. **`stop` stops first** (F-13). `stop` stops the watchdog before it loads the settings;
   a settings error then is the pause failure `notify: the check was not paused: <reason>`,
   status 1 (after `watchdog <pid> stopped`). With no watchdog running it prints `no
   watchdog runs` and loads nothing.
8. **The ping warning on standard error** (F-10). `watch` prints a line from `watch_loop`
   that starts `notify: ` to standard error, every other line to standard output.
9. **A long title** (F-14). `notice_text` cuts the raw title to 256 characters before
   escaping it, so the whole stays within 4096. The body's cut is a plain loop: add each
   character's escaped length and stop before the one that would not fit (F-15).
10. **The hook's timeout** (F-08). The `Notification` hook's timeout is 90 seconds: a
    toast, a send, a 429 wait of at most 30 seconds and a second send fit in it.
11. **Tests** (F-04 to F-07, F-09, F-15, F-16): the boundaries of items 4 and D5's idle
    limit (exactly `idle_minutes * 60` old still pings, one second more does not); the
    activity hook's command run with `sh -c` in both branches of `XDG_STATE_HOME`; the
    malformed address's exact message; usage errors in-process; one subprocess `hook` run
    on real standard input; no patching of `__defaults__`; shared helpers in
    `tests/support/notify_env.py` (the clock patch, the sent text, the script path); the
    fake server shuts down promptly (a short poll interval), since each serial run of
    `tests/unit/notify` took about 28 s.

## Package tree

Corrected during apply (the code reviewer's F-17): the command line's handlers and the
notice delivery left `notify.py` to keep each file within 200 lines, and the tests split by
subcommand.

```
scripts/
  notify.py                the command line: parsing and main (D3)
  notify_lib/
    __init__.py
    commands.py            what send, hook, watch, stop and init do (D3, D5, D6)
    notice.py              deliver (toast, then Telegram), last-notice, stop then pause (D3, D6)
    settings.py            paths, the file's checks, Settings, NotifierError, the template (D1)
    telegram.py            notice_text, send_message (D2)
    web.py                 one HTTP request with a timeout, errors without the URL (D2, D5, D6)
    toast.py               the Windows toast (D4)
    heartbeat.py           ping, pause, check_id (D5, D6)
    watchdog.py            find_session, is_watchdog, watch_loop, stop_watchdog (D5, D6, D11)
tests/
  support/fake_http.py     a local HTTP server that records requests and answers as told
  support/notifier_files.py  the settings file's builder and a run-time fake token
  support/notify_env.py    the pinned environment, a stand-in watchdog, shared helpers
  support/repo_files.py    the repository's tracked files (moved from test_qa_files.py)
  unit/notify/             test_notify_settings.py, test_notify_telegram.py,
                           test_notify_toast.py, test_notify_heartbeat.py,
                           test_notify_watchdog.py, test_notify_cli.py (send, init, usage),
                           test_notify_hook.py, test_notify_watch.py (watch, stop)
  unit/test_no_secrets.py  no token-shaped string in the repository (ADR-27)
  unit/test_claude_settings.py  the hooks and the deny rule name the notifier's paths
```

Dependency rule: `notify_lib` imports only the standard library and itself; nothing in
`scripts/` or `src/` imports `notify_lib` except `scripts/notify.py`. `web.py` is the one new
abstraction: Telegram's send, the ping and the pause (three uses) share its timeout and its
URL-free errors.

## Signatures

- `notify_lib.settings.NotifierError(Exception)`: the message is the reason only, never a
  value from the settings file.
- `notify_lib.settings.Settings` (frozen dataclass): `path: Path`, `bot_token: str`,
  `chat_id: str`, `telegram_api: str`, `ping_url: str | None`, `api_key: str | None`,
  `checks_api: str`, `toast: bool`, `timeout_seconds: float`, `period_seconds: float`,
  `idle_minutes: float`.
- `notify_lib.settings.config_path(environ: Mapping[str, str], home: Path) -> Path`
- `notify_lib.settings.state_folder(environ: Mapping[str, str], home: Path) -> Path`
- `notify_lib.settings.load_settings(path: Path) -> Settings`
- `notify_lib.settings.write_template(path: Path) -> None` (raises `NotifierError` if it exists)
- `notify_lib.web.request(url: str, *, data: bytes | None, headers: Mapping[str, str],
  timeout: float, service: str) -> tuple[int, bytes]`: the status and body of any answer,
  HTTP errors included; raises `NotifierError` for a timeout, no connection or a malformed
  URL, worded as D2 with `service` as the name.
- `notify_lib.telegram.MAX_LENGTH = 4096`
- `notify_lib.telegram.notice_text(title: str, body: str) -> str`
- `notify_lib.telegram.send_message(settings: Settings, text: str, sleep: Callable[[float],
  None] = time.sleep) -> None`
- `notify_lib.toast.show_toast(title: str, body: str, search_path: str | None,
  timeout_seconds: float) -> None`
- `notify_lib.heartbeat.check_id(ping_url: str) -> str`
- `notify_lib.heartbeat.ping(settings: Settings) -> None`
- `notify_lib.heartbeat.pause(settings: Settings) -> None`
- `notify_lib.watchdog.find_session(pid: int, proc: Path = Path("/proc")) -> int | None`:
  the nearest ancestor of `pid` (not `pid` itself) named `claude`.
- `notify_lib.watchdog.watch_loop(settings: Settings, state: Path, session: int, *, alive:
  Callable[[int], bool], ping: Callable[[], None], now: Callable[[], float], sleep:
  Callable[[float], None], say: Callable[[str], None]) -> None`: returns when the session
  is gone.
- `notify_lib.watchdog.stop_watchdog(state: Path) -> int | None`
- `notify.main(argv: Sequence[str] | None = None, environ: Mapping[str, str] | None = None,
  stdin: TextIO | None = None) -> int`

## Test strategy

- Unit (`tests/unit/notify/`): each module against a fake: `tests/support/fake_http.py` (a
  `http.server` on `127.0.0.1` in a thread, answering each request with a queued status and
  body, or never answering, for the timeout) stands in for Telegram and healthchecks.io
  through the settings' `api_base` and `ping_url`; `tests/support/fake_powershell.py` for the
  toast; a fake `/proc` tree in `tmp_path` for `find_session`; injected clocks and sleeps for
  `watch_loop`. The command line runs in-process through `notify.main` for its exit statuses and
  lines (corrected during apply, F-17); as a subprocess only where a real process is the
  check (`.claude/rules/testing.md`): one run as a command, one `hook` on real standard
  input, and a real `watch` ended by `SIGTERM` (coverage counts it, ADR-18). Every test pins
  `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `HOME` to `tmp_path`, and `PATH` to a folder with
  only the fake `powershell.exe` (or none), so no test reads the real secret file, sends
  with a real token or shows a real toast (ADR-27).
- ADR-27's list, each a test: a failed send exits non-zero with an error line, a server that
  never answers included; a brief holding `<id>` and `&` is sent escaped; one longer than
  4096 characters is cut, not refused; the token appears in no output, error or traceback
  (a token-shaped fake token, built at run time, searched for in standard output and error
  of every failing run); a file with any group or others bit, or another owner, is refused
  (the owner case by a fake `os.getuid`); `tests/unit/test_no_secrets.py` searches the
  tracked and untracked, not ignored, files for `\d+:[A-Za-z0-9_-]{35}`, written
  `(?<!\d)(?<!sha)\d+:[A-Za-z0-9_-]{35}` so `uv.lock`'s `sha256:` digests do not match (the
  test engineer's F-01; a real token, also inside `bot<id>:<token>`, still does).
- `tests/unit/test_claude_settings.py`: the settings hold the two hooks and the deny rule,
  and the paths they name agree with `config_path` and `state_folder` for the default
  environment.
- Behavior and end-to-end: none; `tq` does not change.
- Lint and types: ruff (`--no-cache`) and mypy strict cover `scripts/` as before; coverage
  stays at 100% of branches of `src/` and `scripts/`; every module within 200 lines.

## Estimate

Drivers: 3 build groups (two test-engineer runs in parallel, two software-engineer runs, the
Lead's settings, skill and records); about 25 files (8 new script modules, 9 new test and
support files, settings, skill, profile, STRUCTURE, ADR and index, risks, backlog, plan);
about 16 new public names; reviewers: code, UX (no: no user-visible text path of the
product is touched), prompt audit (skill, profile, settings), QA (the product is unchanged:
the pack only); architecture review if the candidates script triggers; one decision draft.
Comparable: speed-up-qa (large, 5 groups, 55 files, $26.80, 63 min), add-task-notifications
(large, 3 groups, 52 files, $26.41, 78 min), improve-qa-runner (large, 3 groups, 27 files,
$23.08, 195 min). B-112's estimate was $18-34, 60-125 min before the interview added the
hook, the hang check and the pause.

Size: large. Estimate: $22-40, 70-140 min from G1 to G2.

## Risks

- RK-21 (open, low/medium): the secret leaks. This change carries its mitigation out: the
  file's checks, no URL in any error, the token-shape test, the deny rule. Its mitigation
  text is updated to name them.
  It also gains: the full-access API key; the deny rules cover the Read and Edit tools only,
  not shell commands (the architect's F-03); the hook never forwards its message text.
- RK-23 (new, the architect's draft): the watchdog cannot find or follow the session's
  process (a Claude Code update renames it, or a background command dies with its Bash
  call): false alarms, or unattended work unwatched. Medium/medium. Mitigation: the G2 demo
  checks the lookup and survival; the lookup is one function tested on a fake `/proc`;
  `watch` refuses to start without a session. Review: after a Claude Code update, or the
  first false alarm or missed alert.
- RK-24 (new, the architect's draft): unattended work goes unwatched when the Lead does not
  start the watchdog, or the user answers a permission prompt and walks away before a
  watchdog runs. Medium/low. Mitigation: the lifecycle names the start; G2 reports whether
  it ran; a started watchdog's hang rule catches an unanswered prompt. Review: the first
  retro after build-notifier.
- This change: Claude Code's `Notification` hook input or `PostToolUse` scope differs from
  the assumptions (proposal). Likelihood low, impact low: the generic notice covers a
  missing type; the G2 demo checks both.
- This change: the subprocess tests with a real local server and `SIGTERM` are slow or
  flaky under parallel workers. Likelihood low, impact low: the loop is tested in-process;
  the subprocess tests keep to one short `watch` run each with a period of a fraction of a
  second.
