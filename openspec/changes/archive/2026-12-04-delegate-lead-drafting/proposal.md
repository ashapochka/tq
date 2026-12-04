# Proposal

## Why

The Lead was 70% of the team's cost at retro R-08. The user's target is at most 50%
(`docs/team/kpis.md`, B-125; QS-14), and L-61 asks the Lead to delegate reading, measuring
and drafting. Today the Lead hands a draft to a general-purpose agent that writes to the
session scratchpad, and then re-types each edit itself, so it pays twice: once for the
draft, once for the typing. The user's interview (design, Interview) settled the fix: one
agent on sonnet / medium in a fenced lane of the repository, so its drafts land where they
belong and the Lead only reads the diff. The Lead also has no measure of its own waiting
(waits, silent stretches, stale timers, read share), which L-61's trial needs at R-09.

## What Changes

- **A new agent `drafter`** (`.claude/agents/drafter.md`), a maker on sonnet / medium:
  - It gathers figures and reads across files, and returns what the brief names (tables,
    figures), never conclusions the brief did not ask for.
  - It drafts records in place, in its lane, from the content the Lead's brief decides. It
    adds no scope, and writes `TODO(lead): <question>` where the brief leaves a gap.
  - A draft for a file outside its lane (lessons, skills, ADRs, the roster) comes in its
    final report as text.
  - It ends with a work record.
- **The draft lane**, in a new guard script `scripts/guard_draft.py` (the Lead's lane: the
  guard scripts) that `scripts/claude_guard.py` routes to: the modes `draft-write` and
  `draft-bash`.
  - It writes under `openspec/changes/` except `openspec/changes/archive/`, and the single
    files `BACKLOG.md`, `PLAN.md`, `docs/team/estimates.md` and `docs/team/retro-log.md`.
  - Its shell allows only read-only git, one read-only search, the agent costs script's
    `report`, `work`, `kpis` and `measures` (never `harvest`), and `openspec list`,
    `openspec show` and `openspec validate`, each with an allow-list of options. No shell
    operators, no moves.
  - `scripts/guard_makers.py` changes by one entry in `PROTECTED_SCRIPTS`, and stays at 200
    lines.
- **The review of a drafter run** (the devops engineer's lane): `scripts/review_diff.py`
  gains `--with-changes` for `full` and `since`, which keeps `openspec/changes` in the diff.
  The Lead snapshots the working tree before each drafter run and reads the diff since the
  snapshot after it, change folders and new files included.
- **A `measures` subcommand** of the agent costs script (devops lane), its logic in a new
  module `scripts/team_lib/lead_measures.py` (a module of its own because `agent_costs.py`
  is at 192 of 200 lines): one Markdown table with a row per Lead session (calls, read
  share, waits, silent stretches, stale timers), read from the Lead's session transcripts.
  It gives the retro the figures L-61's trial is measured by.
- **The team records**:
  - the roster: a Drafter role, a Skills row, a `Drafter` RASI column (R for the drafter
    in "Proposal and spec delta" and "Backlog hygiene", the Lead keeping A) and a Tiers
    row; "The three makers" becomes four;
  - the profile: a `retro log` path, a draft lane line in Paths, `guard_draft.py` in the
    guard scripts and guard roles lines, and `measures` and `--with-changes` in the
    Scripts lines;
  - the lifecycle skill: the "Delegate the reading, measuring and drafting" bullet names
    the `drafter` and the Lead's snapshot-and-diff review; the "Work in parallel" bullet
    keeps a drafter run apart from maker runs, gate runs, workflow steps and QA passes;
    PROPOSE step 3, G2 and CLOSE steps 2, 3 and 5 hand their drafting to it;
  - the retro skill: step 1's gathering (after the Lead's own record-writing commands) and
    step 6's retro-log entry go to the `drafter`, and step 1 adds `measures`;
  - `STRUCTURE.md`, and one amendment note each in ADR-19's and ADR-31's Consequences
    and the lessons record (L-61's `applied in`).
- **A decision**: ADR-34 (proposed), `docs/architecture/decisions/34-drafter-lane.md`: A
  fourth maker, the drafter, writes the change folders and the team's planning records
  from content the Lead decides. Already filed and indexed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The drafter, its lane and `measures` are team tooling: this change has no delta
specs. `tq` and its specs do not change.

## Impact

- Backlog: B-128
- Decision: ADR-34 (proposed): the drafter lane. It amends ADR-19 and ADR-31 (rules 1 and
  2 of each).
- Drivers: QS-14 (added to `docs/architecture/drivers.md`), QS-10, QS-09.
- Risks: RK-32, RK-33 and RK-34 for the register at G2, and one line added to RK-31's
  mitigation for the transcript format (design, Risks).
- Related, not completed: B-125 (the Lead's share of cost, at most 50%); L-61's trial,
  measured at R-09.
- Tests (test engineer): `tests/unit/test_guard_draft.py` (new), `tests/unit/test_guard_makers.py`,
  `tests/unit/test_claude_guard.py`, `tests/unit/test_maker_lanes.py`,
  `tests/unit/test_team_docs.py`, `tests/unit/test_review_diff.py`,
  `tests/unit/team/test_lead_measures.py` (new), `tests/unit/test_agent_costs.py`.
- Lead (the guard scripts and the agent, skill and record files are outside every maker's
  lane): new `scripts/guard_draft.py`, `scripts/claude_guard.py`,
  `scripts/guard_makers.py`; new `.claude/agents/drafter.md`,
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/team-retro/SKILL.md`;
  `docs/team/roster.md`, `docs/team/profile.md`, `docs/team/lessons.md`, `STRUCTURE.md`,
  ADR-19 and ADR-31 (notes), ADR-34, `docs/architecture/risks.md`, `BACKLOG.md`, `PLAN.md`.
- Devops engineer: `scripts/review_diff.py`, `scripts/agent_costs.py`, new
  `scripts/team_lib/lead_measures.py`.
- Not changed: the product, its specs, `.claude/settings.json`, the other agents' files,
  `scripts/lane_fingerprint.py` (the makers' fingerprints keep guarding the draft lane),
  `README.md` (it does not list the agents).

## Assumptions

- The drafter's first run comes in the next change's session: an agent defined during a
  session is not loaded, and an agent with hooks has no stand-in (L-37). This change needs
  no run of it; its own drafting used general-purpose stand-ins that wrote to the
  scratchpad, under L-61's rule as it reads today, which this change's lifecycle edit
  replaces. G2 says so.
- The lanes catch accidents, not intent (ADR-19). The drafter can edit any change folder
  under `openspec/changes/`, not only the one its brief names; the Lead's diff since its
  snapshot after each run is the check.
- The drafter's drafts are read by the Lead before they count: it keeps every judgment
  (triage, tiers, lessons, estimates, what the user is asked).
- The transcript format is internal to Claude Code and may change: `measures` skips what
  it cannot read, as `transcripts.py` does.
- A drafter run does not overlap a maker run (makers run the gates inside their runs), a
  gate run or workflow step, or a QA pass, because those read and guard the draft files
  (ADR-34 rule 5).
