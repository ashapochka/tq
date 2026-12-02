# Acceptance: choose-notification-channel

## Outcome

There is now a decision on how the team will reach you when it needs you; nothing in `tq`
changes. ADR-27 (proposed) chooses:

- **Phone: a Telegram bot.** A bot you create sends a short brief to your own chat; the
  same message shows in Telegram Desktop, next to the Windows toast you already get. One
  standard-library HTTPS call, free, no business account; a failed send is reported with
  Telegram's error, never with the token. It scored 129 of 140, ahead of Pushover (118),
  ntfy (102), email (100), WhatsApp (96) and Signal (84).
- **Outside heartbeat: healthchecks.io, free plan.** The watchdog pings it every 5
  minutes; if the pings stop (the PC offline, asleep, or the session dead), it alerts you
  through its own Telegram integration, with email as a second route.
- **The secret's home: one owner-only file** (`~/.config/...`, mode 0600) holding the bot
  token, chat ID and ping URL, read by the notifier, which refuses the file if anyone else
  can read or write it, or another user owns it, and never prints a value.
- **The fallback:** if a 30-minute spike on your phone (the first step of build-notifier)
  shows Telegram notices arriving late or silently after the one-time "Unrestricted"
  battery setting, or held back on the phone while Telegram Desktop is open, the phone
  channel moves to Pushover ($4.99 once for Android).

build-notifier (B-112) builds it; its estimate note now names these choices. Replies from
the phone are B-115.

## Demo

No product change, so there is no `tq` transcript. The decision's evidence is the options
tables in ADR-27; the claims that rest on weak or single sources:

- Telegram's delivery time on Android and the one-time battery fix: user reports on
  Telegram's tracker and a third-party guide only [T4, T6].
- Whether phone notices are held back while Telegram Desktop is active: disputed on the
  tracker [T5].
- Whether healthchecks.io's free plan includes the Telegram integration: its home page
  lists it, its pricing page does not say [H1, H2].
- Pushover's reliability: the vendor's own claims [P1-P3].
- Cronitor's, Dead Man's Snitch's and Better Stack's free tiers: third-party comparisons [X1].

The spike settles the first three before any code is written.

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.39ms
ok    ruff check              0.2s  All checks passed!
ok    ruff format --check     0.2s  656 files already formatted
ok    mypy                    0.3s  Success: no issues found in 107 source files
ok    pytest --cov           28.2s  3827 passed in 27.29s | TOTAL 4404 0 1060 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| stack-evaluator | opus / high | 0 (the proposed record) | – | – | – | – |
| code-reviewer | opus / high | 11 (1 major, 10 minor) | 11 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | – | – | – | – |

No architecture review (no TRIGGER), no UX review (no user-visible text path), no prompt
audit (no instruction file edited). QA (run R-36): the scripted pass selected the 3 smoke
scenarios, 3 passed; `qa-end`'s whole pack 201 of 201 passed; defect check 0 open, 0
blocking. The fixes changed no code, so neither the reviewer nor QA ran again.

## Findings

All from the code reviewer, every one fixed in ADR-27 and the records (auto-fix):

- F-01 correctness, major: HTML formatting fails with HTTP 400 on a brief holding `<` or
  `&` (`tq <id> --due <value>`), and a brief over 4096 characters is refused. Fixed: every
  text is escaped with `html.escape` and cut to 4096 characters with a marker; tests named.
- F-02 error-path, minor: no timeout (a half-open network hangs the Lead), 429 unhandled.
  Fixed: about 10 s on every request and ping; a timeout or 429 is a failed send, a 429
  retried once after `retry_after`.
- F-03 security, minor: only *readable* files were refused, so a group-writable file could
  be swapped. Fixed: refused when any group or others bit is set or another user owns it.
- F-04 correctness, minor: empty or relative `XDG_CONFIG_HOME`, and tests that could read
  the real secret file. Fixed: falls back to `~/.config`; fixtures pin it.
- F-05 correctness, minor: WSL 2 may stop after the last terminal closes and silence the
  watchdog. Fixed: listed under Harder, as not verified, and as a spike step.
- F-06 correctness, minor: "119, level with 118" was not a tie. Reworded.
- F-07 rule-violation, minor: a built-in switch to Pushover would rewrite the record.
  Fixed: a switch is a new ADR that supersedes this one.
- F-08 correctness, minor: the plan's totals missed row 15's new estimate. Fixed.
- F-09 correctness, minor: RK-21 named a password (email, not chosen) and missed the chat
  ID, ping URL and API key. Fixed.
- F-10 contract-drift, minor: B-112's range was not rechecked against the added work.
  Revised from $16-30, 50-110 min to $18-34, 60-125 min, with PLAN row 17 and the totals.
- F-11 rule-violation, minor: a fifth `## Sources` section. Moved under Context as
  `### Sources`.

The reviewer's note in passing: "Not yet placed" now holds 3 items (B-113, B-114, B-115),
so a grooming is due after this CLOSE; it will run then.

No run passed its time box (stack evaluator 5.1 min of 20, code reviewer 3.1 of 10, QA
engineer 0.5 of 20).

## Maker edits to watched paths

None: no maker ran.

## Decisions for you

- **ADR-27 (proposed): accept, or keep it proposed until the spike.** I recommend
  accepting it now because the decision already names its fallback and the condition that
  triggers it, and the spike needs your phone and your bot, so it is the first step of
  build-notifier either way; keeping it proposed adds a status change with no new
  information until then.
- **RK-21 (new, low/medium):** entered at PROPOSE as the lifecycle requires; "accept"
  keeps it as written.

## Team cost

Agent cost, change choose-notification-channel (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 560,259 | 0.75 | 0.75 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 146,037 | 0.01 | 0.01 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 655,310 | 0.93 | 0.93 |

Total 1.69 over 3 runs

Lead session (PROPOSE included): 1 run, 5,752,601 tokens, $2.99. First call: 42,912 tokens
of context (under 50,000).

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-109 | code-reviewer | 1 | 0.75 | - | 11 (1 major, 10 minor) | 0 |
| B-109 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-109 | stack-evaluator | 1 | 0.93 | - | - | 0 |

Every run has a work record.

Estimate against actuals: size medium (as estimated); cost $4.68 (agents $1.69, Lead
$2.99) against $7-14, below the range: the evaluator and reviewer ran once each and the
fixes needed no rerun; time 22 min from G1 (10:42 UTC) to this report against 20-45 min,
inside the range, about 13 of them the whole QA pack in `qa-end`.

## Tier changes

None.

Reply "accept", or say what to change.

## The user's answer

2026-12-02: "accept with a note: let the pushover fallback sit in the backlog, let's have
the telegram part and healthchecks.io implemented first and see how well they work".
ADR-27 accepted, its Decision item 4 pointing the fallback at the new backlog item B-116;
RK-21 kept as written.
