# Design

## Context

B-109 asks for notices that tell the user, on the phone and the desktop, that the team
needs them, with a short brief. The grooming after R-07 split it: this change evaluates and
decides; build-notifier (B-112) builds the notifier, its call sites and the watchdog. The
evaluation runs through `/stack` (the `stack-evaluator` agent, opus / high, read-only with
web search), which returns a proposed ADR with an options table and a recommendation.

## Interview

Asked 2026-12-02, two rounds:

- **Phone platform:** Android.
- **Apps:** Telegram, email, WhatsApp or Signal; "I would install a push app only if other
  already available options work really poorly or require too much effort to use".
- **Cost:** a small one-time cost is acceptable (for example $5 per platform), if it scores
  best on reliability.
- **Privacy:** the briefs (change name, phase, the question, the options, the Lead's
  recommendation; no task data or secrets) may pass through a third-party server.
- **Desktop:** a Windows toast with sound plus the message in the channel's desktop app.
- **Replies:** notify only now; the ability to carry replies is weighed as a plus; replies
  from the phone are a backlog item (B-115).
- **Failures when the session is dead or the machine offline:** a watchdog on the machine
  sends what it can, plus an outside heartbeat service that alerts when the machine stops
  checking in.

## Decisions

### D1 The question and the drivers handed to `/stack`

The question, as the Lead passes it (with no preferred option, as the stack command says):

> Which channel should a development team's local scripts use to send short notices to
> one person's Android phone and Windows desktop when that person's input is needed, and
> which service should alert that person when the machine running the scripts stops
> checking in? Part A, the phone channel: compare a Telegram bot, email (SMTP), WhatsApp,
> Signal, and dedicated push apps (ntfy, Pushover). The person already uses Telegram,
> email, WhatsApp and Signal, and would install a push app only if those work poorly or
> need too much effort. Part B, the outside heartbeat: compare dead-man's-switch services
> that alert through the part A channel or email when expected pings stop, and "none".
> Part C, the secret's home: where the channel's token or password should live on a
> Linux (WSL) machine, outside the repository, and how a script reads it.

Drivers (from B-109's text, the interview and `docs/architecture/drivers.md`), weights
stated by the evaluator:

1. **Reliability:** a notice sent is delivered to the phone within about a minute, and a
   failed send is visible to the sender (an error status), not silent.
2. **Draws attention:** a phone notification with sound that the person sees promptly
   (Android: no battery-optimization traps the person must fix by hand, or a documented
   one-time setting).
3. **Reach:** the same message also shows in a desktop app on Windows; a Windows toast
   with sound is sent separately by an existing mechanism.
4. **Setup and use effort:** apps the person already has rank above a new install; few
   setup steps; no business account or verification process.
5. **Cost:** free, or a small one-time cost; no subscription.
6. **Sendable from a script:** an HTTPS or SMTP call from Python's standard library (no new
   dependency), started non-interactively under WSL (Linux), with a documented, stable API
   and terms that allow automated messages to oneself.
7. **Message content:** a few lines of plain text (a title and up to about ten lines);
   formatting and a link are a plus.
8. **Privacy:** a third-party relay is acceptable; the content holds no secrets.
9. **Replies (a plus, not required):** whether the channel could later carry the person's
   reply back to a script.
10. **Part B:** free tier enough for one machine with pings every few minutes; alerts by
    the part A channel or email; a ping is one HTTPS request.
11. **Part C:** the secret never enters the repository or a command line shown in logs;
    readable by a standard-library script; file permissions or the platform's credential
    store.
12. **Keeping the team core reusable** (ADR-17): the channel, its address and the secret's
    location are settings another project can change.

Not handed to the agent: this conversation, the Lead's opinions, project or personal
details.

### D2 What this change writes

- Before the reviews: `docs/architecture/decisions/27-notification-channel.md` as
  `proposed`, and its row in the index of `docs/architecture/README.md`, in the format
  `.claude/rules/adr.md` gives. At G2 "accept" accepts it (CLOSE step 1), or the user keeps
  it `proposed` while a spike runs (for example, sending one real test message). If the
  user declines it, the file and row are removed, and the question becomes a backlog item
  (kind `decision`) as the stack command says.
- B-112's estimate note names the chosen channel, heartbeat service and secret's home, and
  its estimate is revised if the choice changes the build's size (L-39).
- B-115 (added at this change's interview): replies from the phone.
- RK-21 in the risk register: the channel's secret leaks (Risks).
- B-109 moves to Done at CLOSE with this change's commit.

### D3 Test strategy and gates

No product code, test or spec changes, so no test is written: the unit, behavior and
end-to-end layers are unchanged. `tests/unit/test_arch_docs.py` checks the new ADR, its
index row and the risk entry; `tests/unit/test_backlog.py` and `tests/unit/test_plan.py`
check the records. Lint (ruff, with `--no-cache`), types (mypy strict) and the 100%
branch-coverage floor are unchanged and must still pass through the gate command. No
package tree change. No new abstraction.

### D4 Reviews

- **Code review:** the `code-reviewer` on the diff (ADR, index, records), as the lifecycle
  says.
- **Architecture:** the candidates script decides whether `/architect review` runs
  (expected: no TRIGGER, since no code moves). The proposed ADR is itself the architecture
  output.
- **QA:** `/qa choose-notification-channel` as a confirmation run, since the product is
  unchanged.
- **No UX review** (no user-visible text path) and **no prompt audit** (no agent, skill,
  command or instruction record is edited; the backlog and plan are not read as
  instructions).

## Estimate

- Task groups 2, all the Lead's; maker runs 0; one `stack-evaluator` run with web searches
  over three parts, then the code reviewer, QA and possibly the architect.
- Files about 9: the ADR, the decision index, `BACKLOG.md`, `PLAN.md`, the risk register,
  and the change's proposal, design, tasks and acceptance report.
- Scenarios: none. New public functions: none. A decision draft: yes. No guard or gate
  script.
- Size: **medium** (a decision draft rules out small).
- Comparables: choose-workflow-engine (medium, one `/stack` run, $7.99, 14 min);
  check-hook-startup (small, no code, $3.79, 10 min); use-sqlite-error-codes ($7.12, 14
  min). Three parts instead of one add about half an evaluator run. Fewer than three true
  comparables, so widened by half.
- **Estimate: medium, $7-14, 20-45 min from G1 to G2** (the plan row's $6-12, 20-40 min
  raised for the three parts).

## Risks

- **This change: sources may be stale or vendor-written.** Messenger terms (whether bots
  or automated messages to oneself are allowed, rate limits) and Android delivery
  behavior change often, and vendors describe their own reliability. Likelihood medium,
  impact low (the ADR is proposed, and the build starts with a real test message).
  Mitigation: the stack command requires sourced, dated evidence; G2 lists every claim the
  recommendation rests on that has a single source.
- **Outlives the change: the channel's secret leaks (RK-21).** If the bot token or mail
  password reaches the repository, a transcript or a log, then anyone holding it can send
  the user messages in the team's name or read the channel. Likelihood low, impact medium.
  Mitigation: reduce: the ADR names a home outside the repository with owner-only
  permissions and a read path that never prints it; build-notifier tests that the notifier
  never echoes it and that the repository holds no token pattern. Owner: Lead. Review: at
  build-notifier's PROPOSE, and when the secret's home changes.
