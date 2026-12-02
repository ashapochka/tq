# Tasks

Backlog items: every group serves B-112. Two test-engineer runs: run A for groups 1 and 3
(7 files), run B for group 2 (it reuses run A's fake server). Two software-engineer runs,
one per group 1 and 2 (group 2's code needs group 1's). The Lead makes group 3 green
(configuration and records) and does group 4.

## 1. The notifier's library (test engineer run A, then software engineer)

- [x] 1.1 Tests, as design.md D1, D2, D4 and D6 say.
  - Tests: `tests/support/fake_http.py` (new: a local server that records each request's
    method, path, headers and body, answers with queued status and body, or never answers);
    `tests/unit/notify/test_notify_settings.py` (new: `config_path` and `state_folder` for
    unset, empty, relative and absolute variables; `load_settings`' five refusals in their
    order and wording, the owner case by a monkeypatched `os.getuid`; defaults and optional
    keys; `write_template`'s text, mode `0600`, folder mode `0700`, and its refusal);
    `tests/unit/notify/test_notify_telegram.py` (new: `notice_text`'s escaping of `<id>`, `&`
    and quotes, the 4096 cut with `\n[cut]` and no split entity, the empty body;
    `send_message`'s request (path, JSON body, header), success, `ok: false`, a non-JSON HTTP
    error, the timeout against a server that never answers, no connection, a malformed
    `api_base`, the 429 retry once with its `retry_after` (capped at 30, default 1) and the
    second 429; no message, `__cause__` or `__context__` holds the token or the URL);
    `tests/unit/notify/test_notify_toast.py` (new: `show_toast` with the fake
    `powershell.exe`: arguments, the XML's title, first 10 lines and dismiss action; the four
    failures); `tests/unit/notify/test_notify_heartbeat.py` (new: `check_id`, `ping`'s GET,
    `pause`'s POST path and `X-Api-Key` header, the missing `api_key`, failures worded with
    `healthchecks.io`; D10's fitness test 5, no notifier module imports `tq`).
  - Reuse: `install_fake_powershell` and `notification_of` of
    `tests/support/fake_powershell.py`; the `utc_time_zone` fixture of
    `tests/unit/conftest.py` (autouse).
  - Design: D1, D2, D4, D6, D10, Signatures, Test strategy.
  - Signatures: `notify_lib.settings.NotifierError`; `notify_lib.settings.Settings`;
    `config_path(environ: Mapping[str, str], home: Path) -> Path`; `state_folder(environ:
    Mapping[str, str], home: Path) -> Path`; `load_settings(path: Path) -> Settings`;
    `write_template(path: Path) -> None`; `notify_lib.web.request(url: str, *, data: bytes |
    None, headers: Mapping[str, str], timeout: float, service: str) -> tuple[int, bytes]`;
    `notify_lib.telegram.MAX_LENGTH`; `notice_text(title: str, body: str) -> str`;
    `send_message(settings: Settings, text: str, sleep: Callable[[float], None] =
    time.sleep) -> None`; `notify_lib.toast.show_toast(title: str, body: str, search_path:
    str | None, timeout_seconds: float) -> None`; `notify_lib.heartbeat.check_id(ping_url:
    str) -> str`; `ping(settings: Settings) -> None`; `pause(settings: Settings) -> None`.
  - Red: each test fails on the missing `notify_lib` package or name.
  - Run: `uv run pytest tests/unit/notify/test_notify_settings.py
    tests/unit/notify/test_notify_telegram.py tests/unit/notify/test_notify_toast.py
    tests/unit/notify/test_notify_heartbeat.py -q --tb=line -rf`.
- [x] 1.2 Code (software engineer): makes 1.1 pass.
  - Code: `scripts/notify_lib/__init__.py`, `settings.py`, `web.py`, `telegram.py`,
    `toast.py`, `heartbeat.py` (all new).
  - Design: D1, D2, D4, D6, Package tree, Signatures.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. The watchdog and the command line (test engineer run B, then software engineer)

- [x] 2.1 Tests, as design.md D3, D5 and D6 say.
  - Tests: `tests/unit/notify/test_notify_watchdog.py` (new: `find_session` on a fake
    `/proc` tree: nearest `claude` ancestor, none, the start pid itself not counted, an
    unreadable entry; `watch_loop` with injected `alive`, `ping`, `now`, `sleep`, `say`: pings
    each period, stops when the session is gone with its line and the pid file removed, no
    ping after `idle_minutes` of no activity with its line said once, `activity again;
    pinging` once, a failed ping said and the loop going on; `stop_watchdog`: a live pid
    signalled, waited for and returned, one that does not stop within 15 s refused, a stale
    file removed and `None`, no file `None`; D10's fitness tests 1 and 4);
    `tests/unit/notify/test_notify_cli.py` (new: `scripts/notify.py` as a subprocess with
    `XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `HOME` and `PATH` pinned: `send` with `--text` and
    `--file`, its lines and statuses, the toast warning, `last-notice` written, a running
    watchdog stopped before the check is paused (D10's fitness test 3); `hook` for each `notification_type`, the silent
    exit without settings, the idle skip within 15 minutes, no hook stopping the watchdog (D11.3), the fixed body
    with no `message` text, the escaped project name; `watch`'s
    refusals (no `ping_url`, no session, one already running) and a short real run (a
    fraction-of-a-second `watch.period_seconds`) ended by `SIGTERM` with the pid file removed;
    `stop`'s lines and statuses; `init`'s line and refusal; usage errors exit 2; a
    token-shaped fake token, built at run time, absent from every run's output and error).
  - Reuse: `tests/support/fake_http.py` and `tests/support/fake_powershell.py`; the settings
    file builders of `tests/unit/notify/test_notify_settings.py` (move a shared one to
    `tests/support/` rather than copy it).
  - Design: D3, D5, D6, D10, Signatures, Test strategy.
  - Signatures: `notify_lib.watchdog.find_session(pid: int, proc: Path = Path("/proc")) ->
    int | None`; `watch_loop(settings: Settings, state: Path, session: int, *, alive:
    Callable[[int], bool], ping: Callable[[], None], now: Callable[[], float], sleep:
    Callable[[float], None], say: Callable[[str], None]) -> None`; `stop_watchdog(state:
    Path) -> int | None`; `notify.main(argv: Sequence[str] | None = None, environ:
    Mapping[str, str] | None = None, stdin: TextIO | None = None) -> int`.
  - Red: each test fails on the missing `notify_lib.watchdog` module or `scripts/notify.py`.
  - Run: `uv run pytest tests/unit/notify/test_notify_watchdog.py
    tests/unit/notify/test_notify_cli.py -q --tb=line -rf`.
- [x] 2.2 Code (software engineer): makes 2.1 pass.
  - Code: `scripts/notify_lib/watchdog.py` and `scripts/notify.py` (new); a new module in
    `scripts/notify_lib/` where a file would pass 200 lines.
  - Design: D3, D5, D6, Package tree, Signatures.
  - Signatures: as 2.1.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The project settings and the records (test engineer run A, then Lead)

- [x] 3.1 Tests, as design.md D7 and the Test strategy say (written in run A).
  - Tests: `tests/unit/test_no_secrets.py` (new: no tracked or untracked, not ignored, file
    holds `\d+:[A-Za-z0-9_-]{35}`; the checker shown to find a sample first);
    `tests/unit/test_claude_settings.py` (new: `.claude/settings.json` holds the
    `Notification` hook running `scripts/notify.py hook`, the `PostToolUse` hook touching
    `agent-team/activity` under the state folder, and `Read` and `Edit` deny rules for
    `~/.config/agent-team/notifier.toml`; the paths agree with `config_path` and
    `state_folder` for an environment without the XDG variables).
  - Reuse: `tracked_files()` of `tests/unit/test_qa_files.py` (move it to `tests/support/`
    if needed); `ROOT` of `tests/support/team_files.py`.
  - Design: D7, Test strategy.
  - Red: `test_claude_settings.py` fails on the empty settings; `test_no_secrets.py` passes
    on today's tree by design (a boundary guard; the Lead proves it by mutation: a planted
    token-shaped line in an untracked file).
  - Run: `uv run pytest tests/unit/test_no_secrets.py tests/unit/test_claude_settings.py
    -q --tb=line -rf`.
- [x] 3.2 Lead: `.claude/settings.json` as D7. Makes 3.1 pass. Run:
  `uv run python scripts/run_gates.py`.
- [x] 3.3 Lead: `.claude/skills/change-lifecycle/SKILL.md` (D8), `docs/team/profile.md` and
  `STRUCTURE.md` (D9). Run: `uv run python scripts/run_gates.py`.
- [x] 3.4 Lead: ADR-29 and its index row (proposed until G2), RK-21's mitigation and the new
  register entry (proposed until G2), `BACKLOG.md`, `PLAN.md`. Run:
  `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 `/qa build-notifier` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 4.2 `/architect review build-notifier` (it stops by itself when nothing structural
  changed), and its report if it ran.
- [x] 4.3 A `code-reviewer` pass on the change's diff, a `prompt-auditor` pass on the edited
  skill, profile and settings, and the triaged findings.
- [x] 4.4 The G2 demo with the user's real bot and check: `init`, a `send`, the
  `Notification` hook on a permission prompt, `watch` with an alert after a killed session,
  and the measured arrival times (ADR-27's spike).
