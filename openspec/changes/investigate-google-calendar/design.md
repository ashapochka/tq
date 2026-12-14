# Design

## Context

B-166 asks whether and how tq shows the user's tasks in their Google Calendar. The change
is tq's first network access and first secret, and it needs the user's own Google Cloud
setup. This change decides; connect-google-calendar (B-215) builds. The decision is ADR-47,
drafted by the solution architect (`research/architect-report.md`) from the stack
evaluation (`research/stack-report.md`) and the expert's consult
(`research/expert-report.md`), updated here with the user's answers and the spike's facts.

## Interview

Before round 1 the user asked whether anything is hosted in Google Cloud and asked for the
architect's diagrams. The architect's report answered: no. A Cloud project and a Desktop
OAuth client are a free registration, and nothing is deployed or run there. It gave a
context view, three sequence diagrams and a module view (`research/architect-report.md`).

Asked 2026-12-14, two rounds.

Round 1, answers 1a, 2a, 3a, 4a:

- **1a Direction:** a one-way push of tq's open tasks that have a due time into one calendar
  tq creates, under the scope `calendar.app.created`. (Other options: b, show calendar
  events in tq through the secret iCal address; c, two-way sync.)
- **2a Date-only tasks:** pushed as their stored 09:00 timed events like any other, no new
  column. (b: remember "no time given" and push all-day events; c: remember it and push
  nothing.)
- **3a OAuth client:** the user creates their own Desktop OAuth client in Google Cloud and
  sets it In production. (b: left in Testing, reconnect every 7 days; c: no Google Cloud
  setup, so only direction b.)
- **4a Events tq did not create:** tq leaves them alone, recognized by its private extended
  property. (b: delete every event in tq's calendar without an open task.)

Round 2, answers 5a, 6a:

- **5a Setup spike:** it runs in this change, before G2, so ADR-47 is accepted on checked
  facts and B-215 is re-estimated on them. (b: as the first step of
  connect-google-calendar.)
- **6a Deny rule:** a Read and Edit deny rule for `~/.local/share/tq/google-calendar.json`,
  like the one for `notifier.toml`, is added as part of connect-google-calendar (a settings
  change the user asked for).

During the spike (2026-12-14): after Internal was refused (`org_internal`), the user made the
app External and chose publishing status Testing with themselves as a test user, and said:
"spike done in testing mode, will not go to production at this stage". Answer 3a's "set it
In production" therefore stays the documented path, and the user's own client stays in
Testing for now, with its refresh token expected to end every 7 days.

## Decisions

### D1 The research at PROPOSE

Three agents ran once each; their reports are kept in `research/`:

- the subject-matter expert (consult): `research/expert-report.md`;
- the stack evaluator (`/stack`, five parts: access, authorization, secret storage, WSL,
  testing): `research/stack-report.md`;
- the solution architect (`/architect decide`, the ADR-47 draft with the diagrams):
  `research/architect-report.md`.

Their findings and the Lead's triage:

- **Stack evaluator F-01 (major):** on the drivers as written no integration outscores
  every integration. The record adds the need and lifts "any network service" for this one
  use.
- **Stack evaluator F-02 (minor):** two facts are unverified. The spike settles them.
- **Architect F-01 (major):** start-up imports. A fitness test and lazy imports (ADR-47
  rule 9).
- **Architect F-02 (major):** the sync state. A stateless reconcile (rules 5 to 7).
- **Architect F-03, F-04, F-05 (minor):** room in modules near their limit, storage's
  boundary list, two settings (rules 8 and 10 and the consequence lines).

All are in scope of the ADR and settled by the draft (auto-fix: written into ADR-47). The
work they name in code goes to B-215.

The security architect's focused review (`docs/reviews/security/2026-12-14-investigate-google-calendar.md`,
no blocker; probe P1 run by a general-purpose agent on sonnet with fake values: gitleaks'
default rules catch a `client_secret = "GOCSPX-…"` line only through `generic-api-key` and
miss a `1//0…` refresh token) and the Lead's triage, every finding accepted and fixed in this
change:

- **F-01 (major), F-04 (minor):** the spike could leak secrets into the kept transcript, and
  reading "the first characters" of a secret shows it. D2's safety rules are rewritten.
- **F-02 (major):** the deny rule covers one path and two tools, while a second credentials
  file could sit in the test data home. ADR-47 rule 4 and B-215 take a glob deny rule for
  `**/google-calendar.json` on Read and Edit, a Bash deny for commands that name the file,
  the plain statement that the deny rule limits those tools only, the rule that agents never
  run `tq calendar connect`, `sync` or `disconnect` unless the user asks (as for the real
  database), and the rule that the test data home is never connected (the "test home gets
  its own calendar" benefit is dropped).
- **F-03 (major):** no gate knows Google's secret shapes, and real ones exist from the
  spike's console step on, in a public repository. D6 adds them before the spike.
- **F-05 to F-08 (minor):** ADR-47 takes them as rules: no redirect followed and the default
  verified TLS context, production URLs `https://` only (rule 2); open with `O_NOFOLLOW`
  and check owner and mode with `os.fstat` on the open descriptor, and a warning that the
  data folder now holds a secret (rule 4); `disconnect` revokes first and deletes the file
  only after the revocation succeeds, and says the titles stay in Google (rule 4); an
  autouse fixture that refuses any non-loopback `socket.connect` during the test suite, with
  a fitness test (Must change, built in B-215).

### D2 The spike

Task group 1, the Lead with the user present, about 45 minutes.

Steps:

1. **The user's console setup:** create the project, enable the Calendar API, set the
   consent screen (External) with the scope `calendar.app.created`, note the category the
   console shows it in (sensitive or not) and any billing prompt, create a Desktop client,
   and publish the app In production. Note whether "Publish app" is possible and what the
   unverified-app screen does at the owner's sign-in.
2. **The Lead's throwaway script**, in the session scratchpad, standard library only, never
   committed, never touching any tq database. It runs the paste flow with PKCE, exchanges
   the code, creates a test calendar `tq-spike`, inserts an event with a client-chosen
   base32hex ID twice and notes the second answer, deletes it, inserts it again and notes
   the answer (409 expected), updates the cancelled event back to `confirmed`, lists with
   `showDeleted=true` and a private extended property, and refreshes the access token. Then
   it deletes the test calendar and revokes the token.

Safety rules (security review F-01 and F-04, `docs/reviews/security/2026-12-14-investigate-google-calendar.md`):

- The user runs every step that reads input or touches a credential file in their own WSL
  terminal, outside Claude Code, never with the `!` prefix: output of a `!` command lands in
  the session's kept transcript.
- The script writes its results to one results file in the scratchpad, from an allow-list
  only: the HTTP status codes, and the `error` and `error.errors[].reason` fields of
  Calendar API answers. It never prints or writes an answer body from
  `oauth2.googleapis.com`, and it catches every exception at the top and prints only the
  exception's class name.
- The Lead reads only that results file, and never reads, cats or greps the credential files.
- The user types the client ID and secret into a scratchpad file themselves, never into the
  chat; the refresh token is written to a second scratchpad file. Both are created under
  `umask 077` (mode 0600) and deleted at the end; the client ID and secret stay in the
  Cloud console for connect-google-calendar.
- The revocation's status code is in the results file, and G2 states it (200 expected).

Results are recorded under "Spike results" below, each as a checked fact with the date. For
B-215's secret-scan shapes the script also writes whether the client secret starts with
Google's documented prefix `GOCSPX-` and the refresh token with `1//` (`true` or `false`),
and their lengths; no character of a real value is ever printed or committed.

### D3 What this change writes

- ADR-47 (from `research/architect-report.md`'s draft, updated with the user's answers and
  the spike's facts; status `proposed` until G2, `accepted` at the user's "accept") and its
  index row.
- `docs/architecture/drivers.md`: "any network service" lifted for this one outbound use;
  the quality attribute "Shows tasks in the user's calendar" (B-166); QS-18 (a sync with no
  network or a refused token exits 1 with one line and leaves the task database
  unchanged); QS-19 (no token, code or client secret appears in any output, error or
  traceback).
- The risk register: RK-54, RK-55 and RK-56 as the architect proposes them (written at
  PROPOSE), and RK-21's mitigation naming ADR-47.
- B-215 rewritten:
  - the scope corrected (undo and restore bring the event back; no title edit exists; purge
    removes nothing more);
  - the rest of ADR-47's "Must change" list that comes with code: the rules files, the
    fitness tests, the network-refusing test fixture (F-08), the README setup section, and
    consequence lines in ADR-22 and ADR-10 (the secret-scan shapes are no longer on it: D6
    adds them here);
  - the deny rule (answer 6a), as a glob with a Bash deny beside it (F-02);
  - re-estimated after the spike, with its plan row.
- New backlog items for what ADR-47 defers, each with a trigger and an estimate, left under
  the plan's "Not yet placed":
  - all-day events for date-only tasks;
  - showing calendar events in tq (direction b);
  - a smoother connect (a loopback listener and opening the browser).

### D4 Test strategy and gates

No product code or spec changes. The only tests written are D6's unit tests in
`tests/shared/unit/test_no_secrets.py` and `tests/tooling/unit/test_secret_scan.py`; the
behavior and end-to-end layers are unchanged. The records tests check the ADR, its index
row, the risks, the backlog and the plan:

```
uv run pytest tests/records/unit/test_arch_docs.py tests/records/unit/test_backlog.py tests/records/unit/test_plan.py -q --tb=line -rf
```

The full gate command is `uv run python scripts/run_gates.py`. Lint, types and the
coverage floor are unchanged. No package tree change, no new abstraction.

### D5 Reviews

- **Security architect:** a focused review at PROPOSE, since the change decides an outgoing
  connection and a secret, and its spike handles a real token.
- **Code review:** the `code-reviewer` on the diff at VERIFY.
- **Architecture:** the solution architect's review if `scripts/architecture_candidates.py`
  prints a TRIGGER. The ADR is itself the architecture output.
- **QA:** `/qa investigate-google-calendar` as a confirmation run, since the product is
  unchanged.
- **No UX review and no prompt audit** (no user-visible text or instruction file changes).
- **Probe P1b** (security review), after D6: a general-purpose agent on sonnet scans three
  throwaway trees with fake values (a bare `GOCSPX-…` value alone on a line, a bare `1//0…`
  value alone on a line, and a JSON file shaped like the console's download,
  `{"installed": {"client_secret": "<fake>"}}`) with `uv run python scripts/secret_scan.py
  --root <tree>`; each must give a finding.

### D6 Google's secret shapes in the gates, before the spike (security review F-03)

The spike's console step creates a real client secret that stays for B-215, so both gates
learn Google's shapes first, from Google's documented public prefixes (never from a real
value):

- `tests/shared/unit/test_no_secrets.py` gains two shapes in `SECRET_SHAPES`, each with a
  sample built at run time in `_samples()` (the file never holds one):
  `GOOGLE_CLIENT_SECRET = re.compile(r"GOCSPX-[A-Za-z0-9_-]{20,}")` and
  `GOOGLE_REFRESH_TOKEN = re.compile(r"\b1//[A-Za-z0-9_-]{40,}")` (widened from `1//0`
  after the spike, which confirmed only the `1//` prefix).
- `scripts/secret_scan.py` writes the same two shapes as rules beside gitleaks' default ones,
  so the gate also catches them in untracked files a commit could carry. The config it
  writes becomes exactly:

  ```
  [extend]
  useDefault = true

  [[rules]]
  id = "google-oauth-client-secret"
  description = "Google OAuth client secret"
  regex = '''GOCSPX-[A-Za-z0-9_-]{20,}'''

  [[rules]]
  id = "google-refresh-token"
  description = "Google OAuth refresh token"
  regex = '''\b1//[A-Za-z0-9_-]{40,}'''
  ```
- `tests/tooling/unit/test_secret_scan.py` gains tests, in the file's existing style, that
  the written config holds `useDefault = true` and both rules by ID, and that a scanned tree
  holding a bare fake client secret, a bare fake refresh token, or a console-shaped JSON
  file reports a leak with the matching rule ID.
- `.gitignore` gains `client_secret*.json` (the console's download) and
  `google-calendar.json` (B-215's credentials file).

Group 1 of the tasks: the test engineer writes both test files' changes, the devops engineer
makes `scripts/secret_scan.py` pass them, and the Lead edits `.gitignore`. No new public
function; the shapes are module constants.

## Spike results

Run 2026-12-14 by the user in their own console and WSL terminal; the Lead read only the
results file. Checked facts:

- **Console.** A project name needs more than four letters ("tq" was refused; the project
  is "tq-app"). Creating the project asked for billing details for Google's free trial
  (300 credits, which the console said do not charge the card). The scope
  `calendar.app.created` is listed as non-sensitive.
- **User type.** An Internal app refuses a personal Gmail account at sign-in: "Access
  blocked: tq can only be used within its organization", `Error 403: org_internal`.
  Internal needs a Google Workspace organization, so External is the only type for a
  personal account.
- **Publishing.** The user set the app to External, publishing status Testing, with
  themselves as a test user, and chose not to publish it In production at this stage. The
  console shows the cap of 100 users and no notice of the 7-day refresh-token expiry that
  Google's documentation sets for External apps in Testing ([G3]): that expiry is
  documented, not observed. Whether the owner can publish, and what the unverified-app
  screen shows them, stays unverified.
- **Sign-in.** In Testing no unverified-app screen blocked the test user. The paste flow
  worked: the `state` matched, the token endpoint answered 200 with a refresh token, and the
  granted scope was exactly `calendar.app.created`.
- **Shapes.** The client secret starts with `GOCSPX-` (35 characters in all); the refresh
  token starts with `1//` (127 characters). No character after the prefix was read, so the
  refresh-token shape is `1//` followed by at least 40 characters, not `1//0` (D6 widened,
  task 1.4).
- **Calendar API.** Refreshing the token: 200. Creating a secondary calendar: 200.
  Inserting an event with a client-chosen ID (`tq00042`, base32hex): 200; the same ID
  again: 409 `duplicate`. Deleting it: 204; inserting the same ID after the delete: 409
  `duplicate`, so a deleted event's ID stays taken. Reading it after the delete: 200 with
  status `cancelled`. Updating it with status `confirmed`: 200, `confirmed`. Listing with
  `showDeleted=true` and `privateExtendedProperty=tq_task=42`: 200, one event. Deleting the
  calendar: 204.
- **Clean-up.** Revoking the token: 200. Credential files left in the spike folder: none.
  The user deletes the downloaded client file from their Downloads folder; the project and
  the client stay for connect-google-calendar.

## Estimate

- Task groups 4: group 1 by the test engineer and the devops engineer (D6, added at the
  security review's triage), the rest the Lead's; maker runs 2; agent runs after G1: the
  P1b probe, the code reviewer, QA, possibly the architect.
- Files about 17: ADR-47, the decision index, `drivers.md`, `risks.md`, `BACKLOG.md`,
  `PLAN.md`, the security review record, `.gitignore`, `scripts/secret_scan.py`, its test
  and `test_no_secrets.py`, and the change's proposal, design, tasks, acceptance and the
  three research reports.
- Scenarios: none. A decision draft: yes. The spike adds about 45 minutes of the user's and
  the Lead's time.
- Comparables: choose-notification-channel ($4.68, 22 min), choose-workflow-engine ($7.99,
  14 min), decide-engine-level-2 ($7.87, 17 min). The research already ran at PROPOSE; the
  spike and the long ADR raise it, and D6's two maker runs with their red check add about
  $5-10 and 20-30 min.
- **Estimate: medium, $18-35, 70-130 min from G1 to G2.**
- **Kind: team** (most of the work is in the Lead's lane: the ADR and records), changed from
  the plan row's `other`.

## Risks

- **This change: the spike handles a real refresh token in a session whose transcript is
  kept.** Likelihood low, impact medium. Mitigation: the token is never printed, lives in a
  0600 scratchpad file, is revoked and deleted at the end, and its scope reaches only
  calendars tq created.
- **This change: the spike leaves a test calendar or a live token behind if interrupted.**
  Likelihood low, impact low. Mitigation: the last step deletes the calendar and revokes the
  token, and G2 states that it ran; the user can revoke at myaccount.google.com/permissions.
- **Outlives the change:** RK-54 (the Google refresh token leaks), RK-55 (Google's client
  rules force a weekly reconnect or block the owner) and RK-56 (tq's push overwrites or
  removes what the user did in Google), written to the register at PROPOSE
  (`research/architect-report.md`, Register review).
