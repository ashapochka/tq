# Proposal

## Why

The user often misses the moment the team needs them, and time is wasted (B-109): an
interview question, a gate (G1, G2), a grooming's plan brief, an escalation, a request to
clear the session or start the next change, or a failure the team cannot fix itself (the
API unreachable, a broken connection, a dangerous action stopped by a guard). Today the
only signal is the terminal. The user asked for notices that reach the phone and draw
attention on the desktop, carry enough of a brief to decide before coming back to the
terminal, and come over a reliable channel, ideally a messenger. The grooming after R-07
split B-109 into this decision and a build (B-112, build-notifier).

## What Changes

- **A technology evaluation (`/stack`)** against the drivers in design D1, in three parts:
  - **The phone channel:** a Telegram bot, email, WhatsApp, Signal, and the push apps
    (ntfy, Pushover), the last only as a fallback if the messenger and email options work
    poorly or need too much effort (the user's answer at the interview).
  - **The outside heartbeat:** a service that alerts the user when the machine stops
    checking in, for the failures the machine cannot report itself (offline, or the
    session dead).
  - **The secret's home:** where the channel's token or password lives, outside the
    repository, and how the notifier reads it.
- **A proposed ADR** (ADR-27) with the options table, the recommendation and the
  consequences for build-notifier. The desktop half is settled by the interview: a Windows
  toast with sound (the mechanism ADR-14 already uses) plus the channel's own desktop app.
- **Backlog and plan:** B-112 (build-notifier) gets the ADR's choices in its estimate
  note; B-115 (replies from the phone, the user's "later") is added. Building the notifier
  is not part of this change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a decision only. `tq`'s behavior, its specs, code and tests are
unchanged.

## Impact

- Backlog: B-109 (completed by this change)
- Decisions: a new proposed `docs/architecture/decisions/27-notification-channel.md` and
  its row in `docs/architecture/README.md` (`tests/unit/test_arch_docs.py` checks both).
  The user accepts it, keeps it proposed, or declines it at G2.
- Records: `BACKLOG.md` (B-109 closed at CLOSE, B-112's estimate note, B-115 added),
  `PLAN.md`, `docs/architecture/risks.md` (RK-21, the channel's secret).
- Accepted decisions it could contradict: ADR-01 (standard library only at run time: the
  notifier is a team script, not part of `tq`, and should still need no new dependency),
  ADR-14 (the toast mechanism, reused for the desktop), ADR-17 (the team core stays
  reusable: the channel and secret's home must be settings, not facts in core files). The
  ADR states each consequence; none is changed by this change.
- No code, test, spec, agent, skill or configuration file changes.
