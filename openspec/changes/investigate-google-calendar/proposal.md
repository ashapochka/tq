# Proposal

## Why

The user wants their tasks in their Google Calendar (B-166). It would be tq's first network
access and its first secret, so it needs a decision before any code: whether tq connects at
all, in which direction, with which Google permission, and where the secret lives. Three
facts that decide the user's own setup are not known from sources: whether the Google Cloud
console lets a single-owner Desktop client be published In production (a client left in
Testing loses its refresh token every 7 days), what the unverified-app screen does at the
owner's sign-in, and what Google answers when an event ID is inserted a second time or
after a delete. The feature itself, connect-google-calendar (B-215), waits on this decision
and must be re-estimated on checked facts.

## What Changes

- **Research at PROPOSE** (done, reports kept in `research/`): the subject-matter expert
  (`research/expert-report.md`), the stack evaluation in five parts (`research/stack-report.md`:
  access, authorization, secret storage, WSL, testing) and the solution architect's ADR-47
  draft with a context view, three sequence diagrams and a module view
  (`research/architect-report.md`).
- **The user's choices** (interview in the design): a one-way push of open tasks that have a
  due time into one calendar tq creates, under the scope `calendar.app.created`; date-only
  tasks pushed as their stored 09:00 events; the user's own Desktop OAuth client set In
  production; events tq did not create left alone.
- **A spike on the user's machine, before G2** (about 45 minutes, the Lead with the user
  present): the console setup, then a throwaway script in the session scratchpad that runs
  the sign-in flow, tests event-ID behavior on a test calendar, and revokes the token. The
  results are recorded in the design.
- **A decision** (ADR-47) with its index row: `proposed` until G2, `accepted` at the user's
  "accept". Built from the architect's draft, the user's answers and the spike's facts.
- **Records:** `docs/architecture/drivers.md` (the need, QS-18, QS-19, "any network
  service" lifted for this one use); RK-21's mitigation naming ADR-47 (RK-54 to RK-56 are
  already in the register); B-215 rewritten and re-estimated; three new backlog items for
  what ADR-47 defers.
- **Google's secret shapes in the gates, before the spike** (the security review's F-03): the
  secret-scan gate and the tracked-files secret test learn Google's client-secret and
  refresh-token shapes, and `.gitignore` the console's download and the future credentials
  file.
- Building the feature is not part of this change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a decision only. `tq`'s behavior, its specs, code and tests are
unchanged (`skip_specs: true`).

## Impact

- Backlog: B-166 (completed by this change); B-215 (the feature, wave 29) is rewritten and
  re-estimated
- Decisions: a new `docs/architecture/decisions/47-*.md` (proposed) and its row in
  `docs/architecture/README.md` (`tests/records/unit/test_arch_docs.py` checks both). The
  user accepts it, keeps it proposed, or declines it at G2.
- Records: `docs/architecture/drivers.md`, `docs/architecture/risks.md` (RK-21; RK-54 to
  RK-56 written at PROPOSE), `BACKLOG.md`, `PLAN.md`.
- Accepted decisions it could contradict: ADR-01 (standard library only: the access uses
  `urllib.request`), ADR-22 (external reads through storage: the network and the credentials
  file are two new ones), ADR-10 (the data folder gains a file), ADR-27 (the secret's home,
  followed for the credentials file). The ADR states each consequence; the lines in ADR-22
  and ADR-10 come with B-215's code.
- Outside the repository: a Google Cloud project and a Desktop OAuth client on the user's
  account, which stay for connect-google-calendar, and during the spike a test calendar and
  a refresh token, deleted and revoked at its end. The spike handles a real refresh token
  (design Risks).
- No product code, spec, agent or skill changes. The security review's F-03 adds Google's
  secret shapes to the gates before the spike: `tests/shared/unit/test_no_secrets.py`,
  `scripts/secret_scan.py` with its test, and `.gitignore` (design D6). The deny rule for
  the credentials file (a settings change the user asked for) comes with B-215.
- Security review: `docs/reviews/security/2026-12-14-investigate-google-calendar.md`, no
  blocker, eight findings, all fixed in this change.
