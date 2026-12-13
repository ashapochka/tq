# Proposal

## Why

Nothing in the team looks at the project's security or privacy. The gates check style, types,
tests and traceability. No agent asks whether a secret is about to be committed, whether an
agent could be talked out of its lane by text it reads, or whether a new dependency or
network call brings a risk. The project is public and the real database holds the user's
personal tasks. B-172 asks for a security architect. At the interview of 2026-12-11 the user
chose the standards (OWASP ASVS and Top 10, CWE Top 25, the OWASP Top 10 for LLM
applications, NIST SSDF, LINDDUN), the cadence (a full review at every retro, a focused one
at PROPOSE), the authority (a blocker holds G2) and a secret scanner in the gates. The
`/stack` choice and a spike settled the scanner: gitleaks from a pinned wheel.

## What Changes

- **A `security-architect` agent** (a checker, opus / medium, tools Read, Grep and Glob) and
  its core skill `security-review`. It reviews in two modes: `full` (the whole project) and
  `focused` (one change at PROPOSE). It runs nothing: it proposes probes in its report, and
  the Lead has a scratchpad agent run them.
- **A secret scan in the gates**: `scripts/secret_scan.py` runs a pinned gitleaks over the
  files a commit could carry (about 1.5 s), and over the whole git history with `--history`.
  The dev dependency is `nogoo9-gitleaks==8.30.1.post3`. `tests/shared/unit/test_no_secrets.py`
  stays beside it.
- **Where the reviews run**: a focused review at PROPOSE of a change that adds a dependency,
  an outgoing connection or listening socket, or a credential; a full review as a new step 7
  of every retro.
- **Authority**: a blocker from a focused review holds that change's G2 until fixed or
  waived by the user, also in a picked run. `acceptance.md` lists it, and the phase guard
  refuses `openspec archive` while it is open. A blocker from a retro review becomes a
  backlog item placed first in the plan.
- **A review record** per review: `docs/reviews/security/<date>-<scope>.md`, checked by a
  records test.
- **Team records**: the roster, `docs/team/kpis.md`, the profile, `STRUCTURE.md`,
  `CLAUDE.md`, `drivers.md` (a new quality attribute and QS-17), ADR-46, an amendment to
  ADR-42 and risks RK-53, RK-21 and RK-41.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling and procedure; `tq` and its specs do not change
(`skip_specs: true`).

## Impact

- Backlog: B-172.
- Decision: ADR-46 "Scan for secrets with gitleaks from a pinned wheel" (drafted for the
  Lead); ADR-42 gains an amendment line for the guard's new refusal.
- Group 1, secret scan and gate (test engineer, then devops engineer):
  `tests/tooling/unit/test_secret_scan.py` (new), `tests/tooling/unit/test_run_gates.py`;
  `scripts/secret_scan.py` (new), `scripts/run_gates.py`, `pyproject.toml`, `uv.lock`.
- Group 2, guard and records tests (test engineer, then the Lead):
  `tests/tooling/unit/test_guard_phase.py`, new `tests/records/unit/test_security_reviews.py`,
  `tests/records/unit/test_team_docs.py`;
  `scripts/guard_phase.py` (or a helper module beside it).
- Group 3, the Lead: new `.claude/skills/security-review/SKILL.md` (and `standards.md` if
  needed), new `.claude/agents/security-architect.md`, the evals record
  `openspec/changes/add-security-architect/evals.md`, `.claude/skills/change-lifecycle/`
  (`propose.md`, `accept.md`, `groom.md`, `agents.md`), `.claude/skills/team-retro/SKILL.md`,
  `docs/team/roster.md`, `docs/team/kpis.md`, `docs/team/profile.md`, `STRUCTURE.md`,
  `CLAUDE.md`, `docs/architecture/drivers.md`, `docs/architecture/README.md`, ADR-46,
  ADR-42, `docs/architecture/risks.md`.
- Group 4, integration (the Lead, at VERIFY): the history scan, the first focused review
  `docs/reviews/security/2026-12-11-add-security-architect.md`, the prompt audit, the code
  review, mutations, the QA smoke.
- The gates grow by one step (`uv run python scripts/secret_scan.py`, about 1.5 s).
- Not changed: the product, its specs, the archives, the retro log, the lessons record.

## Assumptions

- The new agent loads only in a new session, so this change's first review is run by a
  stand-in at VERIFY.
- The history scan runs once, at that review, and its result line goes into the record.
- A review's time box is `other` (20 min); the agent has no row of its own in the time
  boxes.
