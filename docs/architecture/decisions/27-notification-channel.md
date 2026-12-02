# ADR-27 Notices to the phone go through a Telegram bot; healthchecks.io watches the machine; the secrets live in an owner-only file outside the repository
- status: accepted
- date: 2026-12-02
- origin: choose-notification-channel

## Context

- **The question.** The team's scripts must tell the user, on an Android phone and on the
  Windows desktop, that their input is needed (B-109). Three parts: (A) which channel
  carries the notices; (B) which outside service alerts the user when the machine stops
  checking in, for the failures the machine cannot report itself; (C) where the channel's
  secret lives and how a script reads it. The Windows toast with sound (ADR-14's
  mechanism) is settled and outside the question. build-notifier (B-112) builds on this
  record.
- **The user's answers** (PROPOSE interview, recorded in the change's design): Android;
  Telegram, email, WhatsApp and Signal already in use, a push app only if those work poorly
  or need too much effort; a small one-time cost is acceptable; a third-party relay is
  acceptable, the briefs holding no secrets; on the desktop a toast plus the channel's own
  desktop app; notices only for now, replies later (B-115); failures through a watchdog on
  the machine plus an outside heartbeat.
- **The current choice.** The terminal is the only signal. Nothing reaches the phone and
  nothing watches the machine from outside.
- **Decisions that bind this one.** ADR-01: no new dependency (it covers `tq`'s run time;
  the notifier is a team script and keeps to it in spirit). ADR-17: the team core stays
  reusable, so the channel, its address and the secret's location are adapter settings.
  ADR-22: Python 3.11 is the floor, so `tomllib` is in the standard library. RK-21: the
  channel's secret could leak.
- **Weights** (the evaluator's judgment, 1 to 5): reliability (delivered within about a
  minute, a failed send gives an error) 5; draws attention (sound on the phone, no
  battery-optimization traps) 5; sendable by a standard-library script with a stable API
  and terms 5; setup effort, the user's existing apps first 4; reach into a Windows
  desktop app 3; cost 2; message content 2; privacy 1; replies 1. Reusability is met
  equally by every option (Decision, item 5) and is not scored. The maximum is 140.
- **Facts the decision rests on** (sources at the end):
  - Telegram's Bot API is plain HTTPS (`https://api.telegram.org/bot<token>/sendMessage`);
    every reply carries `ok`, a failure `ok: false` with `error_code` and `description`;
    messages up to 4096 characters with HTML formatting and links; `getUpdates` long-polls
    for incoming messages; release 10.5 of 2026-11-22 [T1]. About one message a second per
    chat [T2]. Bots may message users who granted permission, which `/start` does [T3].
  - Telegram on Android: delays are reported, and the usual fix is the one-time
    "Unrestricted" battery setting [T4, T6]; Android may delay push messages under Doze
    [A1]. Whether phone notices are held back while Telegram Desktop is active is disputed
    on Telegram's tracker [T5]. These are weak sources.
  - Email through Gmail needs 2-Step Verification and an app password, which Google calls
    "not recommended", which some account types cannot have, and which a password change
    revokes [G1]; a failure after the server accepts the mail is not seen by the sender.
  - WhatsApp's Cloud API needs a Meta business portfolio, a payment method and templates
    outside a 24-hour window, and charges per message [W1].
  - Signal has no official bot API; `signal-cli` is unofficial and needs its own number or
    a linked device [S1, S2].
  - ntfy publishes with one HTTP POST, but on the free server the topic name is the only
    protection [N1, N2]; without "instant delivery" (a permanent notification) the Play
    build's messages "may arrive with a significant delay" [N3]; its desktop is a browser
    web app [N4].
  - Pushover costs $4.99 once per platform; its API returns `status: 1` or 4xx with
    `errors`; priority 1 always sounds, priority 2 repeats until acknowledged; the desktop
    client is a browser app with its own licence [P1-P3].
  - healthchecks.io's free plan monitors 20 checks with no card; its integrations include
    Telegram and email; a ping is one request to `https://hc-ping.com/<uuid>`; an alert goes
    out after the period plus the grace time; the software is BSD-3 and can be self-hosted
    [H1-H5].

### Sources

All accessed 2026-12-02 by the stack evaluator; most pages show no date.

- [T1] Telegram Bot API, https://core.telegram.org/bots/api (Bot API 10.5, 2026-11-22)
- [T2] Telegram Bots FAQ, https://core.telegram.org/bots/faq
- [T3] Telegram Bot Platform Developer Terms, https://telegram.org/tos/bot-developers
- [T4] Telegram bug tracker, Android notification delays, https://bugs.telegram.org/c/40870 and https://bugs.telegram.org/c/10379 (user reports)
- [T5] Telegram bug tracker, mobile notices while the desktop is active, https://bugs.telegram.org/c/1672 (open since 2021)
- [T6] A third-party guide to Telegram notices on Android, https://www.needsomefun.net/fix-telegram-notifications-not-working-android/ (a hint only)
- [A1] Android developers, Doze and App Standby, https://developer.android.com/training/monitoring-device-state/doze-standby
- [G1] Google Account Help, app passwords, https://support.google.com/accounts/answer/185833
- [W1] Meta, pricing on the WhatsApp Business Platform, https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md
- [S1] signal-cli, https://github.com/AsamK/signal-cli
- [S2] A third-party Signal channel guide, https://docs.openclaw.ai/channels/signal
- [N1] ntfy publishing, https://docs.ntfy.sh/publish/
- [N2] ntfy FAQ, https://docs.ntfy.sh/faq/
- [N3] ntfy on Android, https://docs.ntfy.sh/subscribe/phone/
- [N4] ntfy web app, https://docs.ntfy.sh/subscribe/web/
- [P1] Pushover pricing, https://pushover.net/pricing
- [P2] Pushover message API, https://pushover.net/api
- [P3] Pushover for desktop, https://pushover.net/clients/desktop
- [H1] healthchecks.io pricing, https://healthchecks.io/pricing/
- [H2] healthchecks.io, https://healthchecks.io/
- [H3] healthchecks.io pinging API, https://healthchecks.io/docs/http_api/
- [H4] healthchecks.io, configuring checks, https://healthchecks.io/docs/configuring_checks/
- [H5] healthchecks repository, https://github.com/healthchecks/healthchecks (BSD-3)
- [X1] Third-party comparisons of cron monitors, https://dev.to/quietpulse-social/best-free-cron-monitoring-tools-for-developers-in-2026-64b and https://cron-crew.pages.dev/blog/pillar-cron-monitoring-pricing-compared (2026)

## Decision

Confidence: medium. Telegram's protocol, cost and setup rest on primary sources; prompt
delivery on the user's phone, and the behavior while Telegram Desktop is active, rest on
weak or disputed sources, and the spike under Consequences settles them.

1. **Part A: the phone channel is a Telegram bot.** A bot the user creates with
   @BotFather sends `sendMessage` to the user's own chat: an HTTPS POST from
   `urllib.request` with a JSON body, HTML formatting and sound on. Every piece of
   text put into the message is escaped with `html.escape` (the briefs are full of
   `<id>` and `&`, which Telegram otherwise refuses with HTTP 400), and a message
   longer than 4096 characters is cut to fit with a marker, not refused. Every
   request has a timeout of about 10 seconds. Anything other than HTTP 200 with
   `ok: true` is a failed send, a timeout and a 429 included (a 429 is retried once,
   after its `retry_after`), reported with `error_code` and `description`, never with
   the request URL, which holds the token. The same message
   shows in Telegram Desktop on Windows. `ok: true` means Telegram accepted the message,
   not that it reached the phone.
2. **Part B: the outside heartbeat is a healthchecks.io check on the free plan.** The
   watchdog pings it every 5 minutes (a suggested period of 5 minutes and a grace of 5 to
   10), each ping with a timeout of about 10 seconds. Its alerts go through healthchecks.io's own Telegram integration, with email as a
   second integration, so the alert arrives even when the machine or the bot's token is
   what failed.
3. **Part C: the secrets live in one owner-only file outside the repository.** A TOML
   file under `$XDG_CONFIG_HOME` (`~/.config` when the variable is unset, empty or a
   relative path, as the XDG rules say), mode `0600`, holds the bot token, the chat ID,
   the ping URL (a secret too: whoever holds it can hide an outage) and, if
   build-notifier uses one, healthchecks.io's API key. The notifier reads it with
   `tomllib`, refuses it when any group or others bit is set (`st_mode & 0o077`) or
   when the user does not own it (`os.stat`), and never prints a value. The token never goes on a command line,
   into an environment variable or into a log. build-notifier names the file.
4. **What would change it.** Telegram and healthchecks.io are built first and used;
   the Pushover fallback waits in the backlog (B-116; the user at G2: "let the pushover
   fallback sit in the backlog, let's have the telegram part and healthchecks.io
   implemented first and see how well they work"). If, in the spike or in use, notices
   arrive later than about a minute, or silently, after the one-time Unrestricted battery
   setting, or are held back on the phone while Telegram Desktop is active with no setting
   to bring them back, B-116 moves Part A to **Pushover** ($4.99 for Android; the desktop
   licence only if its browser client is wanted). If the free plan of healthchecks.io
   lacks the Telegram integration, its alerts go by email. A switch is recorded as a new
   ADR that supersedes this one, never as an edit of it.
5. **Reusable (ADR-17).** The channel kind and the secret file's path are adapter settings
   (the profile, or an adapter settings file), not facts in the team core; everything
   personal (token, chat ID, ping URL) lives only in the secret file.

Not decided here: replies from the phone (B-115; `getUpdates` keeps that path open), the
desktop toast (ADR-14), and any channel for the product itself.

## Options considered

### Part A: the phone channel

Scores are the evaluator's judgments, 1 to 5; the total is the sum of score times weight.

| Option | Reliability ×5 | Attention ×5 | Reach ×3 | Setup ×4 | Cost ×2 | Script ×5 | Content ×2 | Privacy ×1 | Replies ×1 | Total /140 | Why not |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Keep current (terminal only) | 1 | 1 | 1 | 5 | 5 | 5 | 1 | 5 | 1 | 76 | Nothing reaches the phone: fails B-109's need |
| **Telegram bot** | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | **129** | Chosen |
| Email (SMTP, Gmail) | 3 | 2 | 4 | 3 | 5 | 5 | 5 | 3 | 3 | 100 | A failure after the server accepts is silent; mail draws little attention; an app password exposes the whole mailbox [G1] |
| WhatsApp (Cloud API) | 4 | 4 | 5 | 1 | 2 | 4 | 3 | 4 | 3 | 96 | Needs a business portfolio, a payment method and templates; charges per message [W1] |
| Signal (`signal-cli`) | 3 | 4 | 5 | 1 | 4 | 1 | 4 | 5 | 4 | 84 | No official API; a Java tool and a second number or linked device [S1, S2] |
| ntfy (ntfy.sh, Play build) | 3 | 4 | 2 | 3 | 5 | 5 | 4 | 3 | 3 | 102 | A new install; late delivery without a permanent notification [N3]; browser-only desktop [N4]; the topic name is the only protection [N2] |
| Pushover | 5 | 5 | 3 | 3 | 4 | 5 | 4 | 4 | 2 | 118 | A new install and about $10 for two platforms; browser-only desktop [P3]; no replies. The named fallback (Decision, item 4) |

Sensitivity: if the spike lowers Telegram's reliability and attention to 3 each, its total
falls to 119, one point above Pushover's 118, which is within the scores' precision;
Pushover's 5 against 3 on reliability, the driver the user stressed (B-109: "must be
reliable"), then decides. That is the trigger in Decision, item 4.

### Part B: the outside heartbeat

Weights: free tier fits ×3, alert channel ×3, ping is one HTTPS call ×2, longevity and
exit ×2, setup ×2; the maximum is 60.

| Option | Free fit ×3 | Alerts ×3 | Ping ×2 | Longevity ×2 | Setup ×2 | Total /60 | Why not |
|---|---|---|---|---|---|---|---|
| None | 5 | 1 | 5 | 1 | 5 | 40 | A machine that is offline or asleep is never reported |
| **healthchecks.io** | 5 | 5 | 5 | 4 | 4 | **56** | Chosen: 20 free checks, Telegram and email alerts, open source and self-hostable [H1-H5] |
| Cronitor | 4 | 3 | 5 | 4 | 4 | 47 | Free alerts by email or Slack only (third-party source) [X1] |
| Dead Man's Snitch | 2 | 3 | 5 | 4 | 4 | 41 | One free check, hourly at the shortest [X1] |
| Better Stack | 2 | 3 | 5 | 4 | 3 | 39 | Whether the free plan has heartbeats is disputed [X1] |

### Part C: the secret's home

| Option | Assessment |
|---|---|
| **An owner-only TOML file under `~/.config`, read with `tomllib`** | Chosen: standard library only, the path is a setting, the permissions are checked in code, nothing in the repository or on a command line |
| An environment variable exported from `~/.bashrc` | Every child process inherits it, the agent's shell included; one `env` puts it in a transcript |
| The Linux Secret Service (`secret-tool`, libsecret) | Needs a D-Bus keyring daemon, which a WSL session usually lacks (not verified), and a subprocess or the third-party `keyring` package |
| The Windows Credential Manager through WSL | Needs `powershell.exe` (about 0.3 s a launch, ADR-14) and a module to read a credential; too clever for the reviewer |
| `pass` with GPG | A new tool, and its passphrase agent is a trap for runs without a terminal |

## Consequences

- **Easier.** A notice is one standard-library HTTPS call: no new dependency, no business
  account, no cost. The same message shows on the phone and in Telegram Desktop. The
  heartbeat's alert does not depend on the machine or the bot's token. B-115 has a ready
  path in `getUpdates`.
- **Harder.**
  - The token sits in the request URL: no exception, traceback or log may print the URL
    (`urllib.error.HTTPError` carries it; build-notifier checks).
  - `ok: true` is not proof of delivery.
  - Bot chats are cloud chats, not end-to-end encrypted; acceptable, as the user said.
  - The heartbeat raises false alarms when the machine sleeps or the user stops work:
    build-notifier needs a rule (ping only while a session runs and pause the check at
    its end, which needs a second secret, healthchecks.io's API key; or quiet hours).
  - The watchdog's host must outlive the terminal: WSL 2 may stop its virtual machine
    soon after the last WSL process or terminal closes, which would silence the
    watchdog in the very "session dead" case it is for (not verified). build-notifier
    starts it from something that outlives the terminal (a Windows scheduled task, or
    WSL kept running), and its spike checks this.
  - The agents can read files in the home folder. A permission rule that denies reading
    the secret file is a settings change, so it is the user's choice at build-notifier.
- **Must change with this record, in build-notifier (B-112).** Tests on a fake channel: a
  failed send exits non-zero with an error line, a request that never answers included;
  a brief holding `<id>` and `&` is sent escaped, and one longer than 4096 characters is
  shortened, not refused; the token appears in no output, error or traceback; a file
  with any group or others bit, or owned by another user, is refused; no token-shaped
  string (`\d+:[A-Za-z0-9_-]{35}`) is in the repository. The test fixtures pin
  `XDG_CONFIG_HOME` to a temporary folder, so no test reads the real secret file or
  sends with the real token. RK-21's mitigation names the file and its
  check. The adapter gains the two settings.
- **Spike first** (about 30 minutes, on the user's machine and phone, at the start of
  build-notifier): create the bot, send `/start` and read the chat ID with `getUpdates`;
  send from WSL with `urllib` with Telegram Desktop closed, then open and active, then
  after the phone has idled with the screen off for 15 minutes or more, noting the arrival
  time and the sound; send with a bad token and see the 401 and its description; create
  the healthchecks.io check with the Telegram integration, stop pinging and time the alert;
  close every terminal and see whether the watchdog keeps pinging.
  A delay above about a minute, or silence that persists after the Unrestricted setting,
  is recorded for B-116 (Decision, item 4); build-notifier still builds the Telegram part.
- **Not verified by the evaluation:** Telegram's delivery time on this phone and the
  Desktop-active behavior [T5]; whether healthchecks.io's free plan includes the Telegram
  integration (the home page lists it; the pricing page ties only SMS, WhatsApp and calls
  to quotas) [H1, H2], its pause API and minimum period; how long WSL 2 keeps running
  after the last terminal closes; Pushover's reliability (the
  vendor's own claims); whether Gmail notifies for mail to oneself; the free tiers of
  Cronitor, Dead Man's Snitch and Better Stack (third-party sources only) [X1].
- 2026-12-02, build-notifier: ADR-29 settles the watchdog's host and false-alarm rule: the
  watchdog lives and dies with the session and pings only while the team works unattended,
  instead of a host that outlives the terminal; the spike ran as build-notifier's G2 demo.
