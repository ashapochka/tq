# Architecture

How the project's architecture is recorded and checked. The package tree and each
module's job are in the `README.md` at the repository root ("Architecture"); this
folder holds the *why*.

- `decisions/`: one record per decision that outlives a single change (an ADR). The
  index below lists them. Fields and sections are described in
  `.claude/rules/adr.md`; a unit test keeps the index equal to the files.
- `drivers.md`: the needs every decision and technology comparison is judged by,
  with measurable quality scenarios (`QS-nn`, ADR-21).
- `risks.md`: the risk register: risks that outlive the change that found them,
  rated by likelihood and impact (`RK-nn`, ADR-21).
- `health-log.md`: one entry per architecture audit.
- `.audited`: the archived changes covered by the last audit.

Dates are when a decision was recorded. The first twelve records were written
afterwards from the archived designs, the rule files and the README, so they carry
the date of the change that recorded them, and list only the alternatives that were
actually recorded.

## Working with it

- `/architect review [<change-name> | since <rev>]`: conformance of a change or a
  range of revisions against the accepted decisions and the rules. Worth running
  when `scripts/architecture_candidates.py` prints a `TRIGGER` line.
- `/architect audit`: the health of the whole application, on request.
- `/architect decide <question>`: an ADR draft for a question or a finding.
- `/stack <question>`: compare technologies against `drivers.md`, with sources.

The agents only propose. After you decide, the main session writes the record and
updates the index; a decision that changes is superseded by a new record, never
rewritten.

## Decisions

| ID | Title | Status | Date |
|---|---|---|---|
| [ADR-01](decisions/01-python-stdlib-only.md) | Python with no runtime dependencies, managed with uv | accepted | 2026-11-24 |
| [ADR-02](decisions/02-sqlite-wal.md) | SQLite in WAL mode, one explicit transaction per change | accepted | 2026-11-24 |
| [ADR-03](decisions/03-utc-epoch-times.md) | Times are stored as UTC seconds and shown in local time | accepted | 2026-11-24 |
| [ADR-04](decisions/04-layered-package.md) | A layered package with dependencies pointing inward only | accepted | 2026-11-24 |
| [ADR-05](decisions/05-spec-first.md) | Specs are the contract; tests come first, in three layers | superseded | 2026-11-24 |
| [ADR-06](decisions/06-schema-versioning.md) | The schema version lives in the database; migrations only add | accepted | 2026-11-24 |
| [ADR-07](decisions/07-ids-and-bin.md) | IDs are never reused and removing a task moves it to a bin | superseded | 2026-11-25 |
| [ADR-08](decisions/08-independent-timestamps.md) | Done and removed are independent timestamps | accepted | 2026-11-25 |
| [ADR-09](decisions/09-pure-due-parser.md) | Due-time parsing is a pure function with an injected clock | accepted | 2026-11-24 |
| [ADR-10](decisions/10-data-directory.md) | The data directory follows XDG and refuses /mnt | accepted | 2026-11-24 |
| [ADR-11](decisions/11-guidance-split.md) | Project guidance is split between CLAUDE.md and path-scoped rules | accepted | 2026-11-24 |
| [ADR-12](decisions/12-advisory-agents.md) | Review and QA agents are advisory, and QA is black-box | accepted | 2026-11-25 |
| [ADR-13](decisions/13-architecture-decision-log.md) | Architecture decisions are recorded as ADRs and reviewed by advisory agents | accepted | 2026-11-26 |
| [ADR-14](decisions/14-due-task-reminders.md) | Reminders for due tasks: one claim step in storage that reads before it locks, delivered by `tq watch`, its one-shot form in a prompt hook, and an opt-in Windows toast | accepted | 2026-11-29 |
| [ADR-15](decisions/15-team-lifecycle.md) | A Lead runs each change between two user gates, and agent tiers move by rule within guardrails | accepted | 2026-11-26 |
| [ADR-16](decisions/16-error-wording.md) | Error messages do not depend on the command; command-line hints are added in `cli` | accepted | 2026-11-26 |
| [ADR-17](decisions/17-reusable-team.md) | The agent team is a reusable core plus a project adapter | accepted | 2026-11-26 |
| [ADR-18](decisions/18-full-branch-coverage.md) | Specs are the contract; tests come first, in three layers; the product and its scripts are fully branch-covered and type-checked | accepted | 2026-11-27 |
| [ADR-19](decisions/19-maker-lanes.md) | Two maker agents build in separate write lanes, and the Lead confirms red and checks the other lane between them | accepted | 2026-11-27 |
| [ADR-20](decisions/20-lessons-record.md) | What the team learns is kept in one core record, with its evidence and where it is applied, and the retro keeps it current | accepted | 2026-11-27 |
| [ADR-21](decisions/21-architect-method-records.md) | The architect keeps quality scenarios and a risk register, and reads its method skills by mode | accepted | 2026-11-27 |
| [ADR-22](decisions/22-surroundings-through-storage.md) | Only storage reads the process's surroundings; the configuration is one packaged file read into a Settings value; Python 3.13 is the floor | accepted | 2026-11-27 |
| [ADR-23](decisions/23-workflow-engine.md) | The workflow's scripted steps run as named tasks in one repository script; the Lead still starts the agents | accepted | 2026-11-28 |
| [ADR-24](decisions/24-purge-from-bin.md) | Purge erases tasks in the bin for good, after a question or --yes; IDs are never reused and rm still moves to the bin | accepted | 2026-11-29 |
| [ADR-25](decisions/25-command-texts-in-cli.md) | A command's own parser and texts may live in its `cli` module; texts shared by several commands stay in `render` | accepted | 2026-11-29 |
| [ADR-26](decisions/26-parallel-full-gate.md) | The gate runs every test on parallel workers; every gate run is a full run, and area test sets never stand in for it | superseded | 2026-11-30 |
| [ADR-27](decisions/27-notification-channel.md) | Notices to the phone go through a Telegram bot; healthchecks.io watches the machine; the secrets live in an owner-only file outside the repository | accepted | 2026-12-02 |
| [ADR-28](decisions/28-qa-fake-clock.md) | The QA runner shifts its own install's wall clock with a standard-library shim; only scenarios about the real clock wait on it | accepted | 2026-12-02 |
| [ADR-29](decisions/29-notices-and-watchdog.md) | Notices come from the Lead at each wait point and from a Claude Code hook; the watchdog lives and dies with the session and pings only while the team works unattended | accepted | 2026-12-02 |
| [ADR-30](decisions/30-lessons-in-skills.md) | An applied lesson's rule lives in a core skill, unless the user's authority, a check or an always-on safety rule holds it | accepted | 2026-12-02 |
| [ADR-31](decisions/31-devops-lane.md) | A third maker, the devops engineer, writes the tooling lane; the Lead keeps the guard scripts | accepted | 2026-12-02 |
| [ADR-32](decisions/32-qa-busy-timeout.md) | The QA runner's own install waits 2 seconds for a busy database; the shipped 5-second wait is checked end to end | accepted | 2026-12-03 |
| [ADR-33](decisions/33-analytics-notebooks.md) | The team's analytics are Jupyter notebooks run by nbclient, with matplotlib PNG charts and cleaned outputs committed at retros | accepted | 2026-12-03 |
| [ADR-34](decisions/34-drafter-lane.md) | A fourth maker, the drafter, writes the change folders and the team's planning records from content the Lead decides | accepted | 2026-12-03 |
| [ADR-35](decisions/35-engine-level-2.md) | Level 2 of the workflow engine stays deferred: the Lead still starts every maker, and an engine that starts makers must meet four conditions recorded here | accepted | 2026-12-04 |
| [ADR-36](decisions/36-opt-in-test-sets.md) | A plain gate run stays full; `--changed` runs only the test sets the working tree's changes select, for the makers and `green`; VERIFY and `fixes` run the full gate | accepted | 2026-12-05 |
| [ADR-37](decisions/37-one-repository-map.md) | The repository map is the one place that says where things live; agents read it by named keys | accepted | 2026-12-05 |
| [ADR-38](decisions/38-team-core-copy.md) | A copy of the team core carries its formats, its lessons and its estimates; the run records live apart in `records/team/` and a copy starts them empty | accepted | 2026-12-05 |
| [ADR-39](decisions/39-team-core-scripts-folder.md) | The team core's scripts live in `scripts/team/` as a second flat import root that imports nothing of the adapter; its tests live in a fifth test area, `tests/team/`; both carry `team core` | accepted | 2026-12-05 |
| [ADR-40](decisions/40-domain-skills-adapter.md) | A project's domain skills are adapter: they live in their own folder, named by the map's `domain skills` key, and a core agent finds them through it | accepted | 2026-12-07 |
| [ADR-41](decisions/41-core-copy-command.md) | A core command copies the team core by its map key, writes the adapter's skeletons from the source's own map and profile, and marks where the carried estimates rows end with a `copy boundary` row that the one estimates reader honours | accepted | 2026-12-07 |
| [ADR-42](decisions/42-phase-guard.md) | A hook, the phase guard, holds each lifecycle step until the Lead has read its phase file in the session and the gate before it has passed; only the user's own prompt lifts it | accepted | 2026-12-08 |
| [ADR-43](decisions/43-qa-exact-clock.md) | The QA runner can pin its own install's wall clock to an exact instant with `@clock`; the clock then runs at the real rate | accepted | 2026-12-09 |
| [ADR-44](decisions/44-code-metrics-tools.md) | Code metrics come from radon's JSON reports and from coverage.py's JSON report of the gate's own data file, one dated row per area at every CLOSE | accepted | 2026-12-10 |
| [ADR-45](decisions/45-traceability-during-removal.md) | The traceability gate skips a main-spec scenario whose requirement a checked live change removes | accepted | 2026-12-11 |
| [ADR-46](decisions/46-secret-scan-with-gitleaks.md) | Scan for secrets with gitleaks from a pinned wheel | accepted | 2026-12-11 |
| [ADR-47](decisions/47-google-calendar-push.md) | Google Calendar: a one-way push into a calendar tq creates, through the Calendar REST API on urllib, authorized by OAuth for installed apps with PKCE and a pasted redirect address, the refresh token in an owner-only file in tq's data folder | accepted | 2026-12-14 |
| [ADR-48](decisions/48-command-trace.md) | An opt-in trace for agents: TQ_TRACE switches on JSON lines in the XDG state home, an allowlist of fields plus the error the user saw, built by a pure domain function, written by storage, and loaded only when switched on | accepted | 2026-12-14 |
| [ADR-49](decisions/49-calendar-sign-in-listener.md) | Calendar sign-in: a one-request loopback listener on a plain socket, raced against the pasted address by one `select` in storage; ADR-47 rules 2, 3, 4 and 9 amended | accepted | 2026-12-14 |
