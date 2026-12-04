# ADR-34 A fourth maker, the drafter, writes the change folders and the team's planning records from content the Lead decides
- status: accepted
- date: 2026-12-03
- origin: delegate-lead-drafting

## Context

- **The question.** Who reads, gathers and writes the first drafts of a change's records
  (proposal, delta specs, design, tasks, acceptance-report sections) and the team's
  planning records (backlog, plan, estimates, retro log)? And how is that writer fenced?
- **What forces it now.** The Lead was 70% of the team's cost at retro R-08, and 69% to
  73% in every window since R-02 (`docs/team/lessons.md`, L-61). The user set the Lead's
  share target to at most 50% (`docs/team/kpis.md`, lead-share; B-125) and asked the Lead
  to delegate (L-61, trial until R-09; B-128). A Lead call re-reads about 220,000 tokens on
  opus, about ten times a sonnet agent's call (L-61). Of add-team-kpis' 564 Lead calls,
  121 were reads (L-61).
- **Today's lanes** (ADR-19 rule 1, ADR-31 rule 1): three makers write `tests/`,
  `src/tq/`, and `scripts/` plus the build files. "The Lead keeps docs, configuration,
  agent and skill files, the guard scripts and every spec edit." Hooks catch accidents.
  The Lead's fingerprint of everything outside a maker's lane is the structural check,
  because the test run executes the makers' code (ADR-19 rule 4).
- **The gates read every file the drafter would write:** `tests/records/unit/test_backlog.py`,
  `tests/records/unit/test_plan.py`, `tests/records/unit/test_team_docs.py` (`retro-log.md`,
  `estimates.md`), `openspec validate --all --strict` and `check_traceability.py` (the
  change folders). Makers run the gates inside their runs (ADR-19 rule 5c).
- **The review-diff tool leaves `openspec/changes` out of every diff**
  (`scripts/review_diff.py`, docstring). `git diff` does not show untracked files.
- **`scripts/guard_makers.py` is at 200 of 200 lines.**
- **The givens, settled by the user at this change's PROPOSE interview:**
  - a fenced lane in the repository, over drafts in the session scratchpad only and over
    an unfenced agent;
  - the drafter drafts delta specs too, from the requirement and scenario list the Lead
    decides;
  - one agent does both the reading and gathering and the drafting.
- **Drivers:**
  - QS-14 (the Lead's share of cost), QS-10, then QS-09.
  - Protected: the constraint that the specs define behavior and code and tests follow
    them, and ADR-19 rule 4.
- **Hypothesis, not measured:** that the Lead's brief plus its review of the diff costs
  less than its drafting today. L-61's measure at R-09 decides it.

## Decision

1. **A fourth maker, one lane.**

   | Lane | Maker | Writes |
   |---|---|---|
   | `draft` | drafter | under `openspec/changes/` except `openspec/changes/archive/`; `BACKLOG.md`; `PLAN.md`; `docs/team/estimates.md`; `docs/team/retro-log.md` |

   It never writes the main specs (`openspec/specs/`), the archive, decisions, the drivers
   or the risk register, `lessons.md`, `kpis.md`, agent or skill files, the profile,
   configuration, tests, source or scripts. It never deletes or moves a file.
2. **Enforcement** (amends ADR-19 rule 2 and ADR-31 rule 2):
   - Two hook modes, `draft-write` and `draft-bash`, in a new guard script,
     `scripts/guard_draft.py`, which joins the guard scripts (`PROTECTED_SCRIPTS`, the
     profile's guard list). `claude_guard.decide` routes to it.
   - `draft-write` resolves the real path and allows only the lane in rule 1.
   - `draft-bash` allows, as one plain command without shell operators:
     - read-only git;
     - one read-only search (`guard_search`, L-41);
     - `uv run python scripts/agent_costs.py` with `report`, `work`, `kpis` or `measures`
       and an allow-list of their options;
     - `openspec list`, `show` and `validate` with an allow-list of their options.
   - It allows no gate but `openspec validate` (a read-only check of what it drafted), no
     gate command, no move or delete, no ruff, no `harvest` and no `tq`.
   - The roots stay in the guard (ADR-17). A test checks that they equal the profile's
     paths, and the profile gains a `retro log` path.
3. **What the Lead decides and what the drafter does.** The Lead's brief gives:
   - the decisions: scope, the requirement and scenario list, triage classes, estimates,
     and the plan's order;
   - the figures to gather;
   - the files to write.

   The drafter reads, gathers and writes from that. It returns the files it wrote and its
   open questions. Anything the brief does not decide is reported as a question, never
   chosen. The Lead stays accountable for every record. The spec reviewer and G1 are
   unchanged.
4. **The Lead's review of a drafter run.**
   - Before the run, the Lead snapshots the whole working tree as a tree id, new files
     and the change folders included.
   - After the run, it reads the diff since that snapshot, the change folders included.
   - The Lead does not edit the draft lane while a drafter runs.
   - For a delta spec, the Lead checks that its requirement and scenario names equal the
     brief's list.
5. **Scheduling.**
   - A drafter run does not overlap a maker run (makers run the gates), a gate run or
     workflow step, or a QA pass.
   - It may overlap a read-only checker run whose brief reads none of the files the drafter
     writes.
   - The makers' fingerprints are unchanged: they keep guarding the draft lane.
6. **No fingerprint for the drafter's own run.** It can run no code it can write. The hook
   fences its writes, and rule 4's diff shows any write outside the lane.
7. **Tier.** `kind: maker`, sonnet / medium. Effort is raised by the retro's rules. It never runs
   above sonnet: the user's decision at this change's G2 (2026-12-04), recorded in the roster.
8. **Amended:** ADR-19 rule 1 and ADR-31 rule 1. The Lead no longer writes every spec edit
   itself: the drafter drafts delta specs, and the Lead decides them and is accountable for
   them. The roster's RASI, roles, skills, tiers and guardrails follow.

Out of reach:

- The hooks catch accidents, not intent (ADR-12, ADR-19).
- Whether a draft says what the Lead decided is left to rule 4's review, the spec
  reviewer and G1. No test can see it.
- This record does not decide which records later changes delegate.

## Options considered

| Option | Why not |
|---|---|
| Keep the current choice: the Lead reads, gathers and drafts everything | The Lead stays at about 70% of cost against the 50% target (L-61, `kpis.md`). The user asked the Lead to delegate |
| Drafts in the session scratchpad only; the Lead copies them in | A copy can only replace whole files. For records the Lead also edits during the change (backlog, plan, estimates), that overwrites its edits or makes it re-type an edit. Its review reads a separate file, not a diff against the current record. The user chose the fenced lane at PROPOSE |
| An unfenced general-purpose agent | Nothing keeps it out of the source, tests, specs, settings or the real database (only `CLAUDE.md`'s always-on rule). ADR-19's fingerprint covers makers, not it. The user rejected it at PROPOSE |
| The fenced lane, allowed to overlap maker runs, with the makers' fingerprints leaving the draft lane out | Makers run the gates inside their runs, and every file in the draft lane is read by a gate. A half-written draft turns a maker's gate red and counts toward ADR-19 rule 6's rerun. Leaving the change's delta specs and tasks out of the test and code fingerprints drops ADR-19 rule 4's check on scenario edits made through a test run |
| The fenced lane with its own lane fingerprint instead of a diff review | It guards against writes made by running code, and the drafter runs none it can write (rule 6). It would still need rule 4's diff to show what the run wrote |
| Two agents: a cheaper gatherer and a drafter | The user chose one agent at PROPOSE. It also means one more handoff and one more brief for the Lead |
| The drafter drafts everything except delta specs | The user chose that it drafts delta specs too, from the Lead's requirement and scenario list. The specs are among the longest drafts the Lead writes |

## Consequences

- **Easier:**
  - The Lead stops reading many files and re-typing drafts. It writes decisions and reads
    one diff per run (L-61).
  - Retro gathering becomes one agent run (`measures`, B-128).
- **Harder:**
  - Each drafter run costs a brief, a snapshot and a diff review.
  - Drafting cannot run while makers run, so it moves to PROPOSE, VERIFY after the gates,
    CLOSE and the retro.
  - A delta drafted by a cheaper model needs the Lead's scenario-list check (rule 4).
- **Trade-offs accepted:**
  - Cost (QS-14, QS-10) over the Lead writing the contract text itself (RK-32).
  - Gate stability and ADR-19 rule 4 over the wall-clock time of overlapping makers
    (rule 5).
- **Changed with this record:**
  - scripts: new `scripts/guard_draft.py`, `scripts/claude_guard.py` (routing, docstring),
    `scripts/guard_makers.py` (`PROTECTED_SCRIPTS`), `scripts/review_diff.py` (an option
    that keeps `openspec/changes`, ops lane), `scripts/agent_costs.py` (`measures`, ops
    lane);
  - the agent `drafter` (new) and its skills;
  - the lifecycle (PROPOSE, VERIFY, CLOSE, Starting agents) and `team-retro`;
  - the roster: role, skills, RASI, tiers and guardrails ("four makers");
  - the profile: guard scripts, guard roles, a retro log path, the lanes sentence;
  - the drivers: QS-14;
  - `STRUCTURE.md`;
  - amendment notes in ADR-19's and ADR-31's Consequences.
- **Fitness tests:**
  - `test_guard_draft.py`: allowed and denied paths, including the archive, `openspec/specs`,
    `..` and symlinks; denied commands, including `harvest`, `openspec archive`, the
    gates, `tq` and shell operators.
  - `test_maker_lanes.py`: draft roots equal the profile's paths; the archive is excluded;
    `guard_draft.py` is in `PROTECTED_SCRIPTS` and in the profile's guard list; the
    drafter's hooks run `python3` with the two modes.
  - `test_team_docs.py`: the roster row equals the frontmatter, kind maker.
  - No test can see rules 3 to 5 (procedure). The retro checks them.
- **Deferred:** overlapping maker runs (the fourth option). The trigger is a retro where the
  Lead's waits for drafter runs that rule 5 kept apart from maker runs are a named
  outlier of the change's minutes.
