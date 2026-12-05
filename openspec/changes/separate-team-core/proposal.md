# Proposal

## Why

The team core (the agents, the skills, the team tools and the record formats, ADR-17) is meant
to be copied to another project with no edit to a core file, but nothing says so as a quality
and nothing checks it; and where things live is written twice.

- The profile's Paths section (47 keyed lines, `docs/team/profile.md:36-82`) and `STRUCTURE.md`
  describe the same paths, so every new file is described twice and the two can drift (B-40,
  merged into B-45). Seven parsers read the Paths, each with its own grammar, and the one
  script that reads the profile, `flow.py report`, silently lists no watched edits when its
  line is renamed (ADR-37, Context).
- The user made the reusable team core a quality driver (B-121): QS-15, with a measure that is
  a check on every gate run.
- A spec-review report of the second review of a day ends `-2`, and a change name can end in a
  number too: `2026-12-04-close-spec-review-findings-2.md` had to be titled with another scope
  (B-133).

At the PROPOSE interview (2026-12-05) the user chose one map, `STRUCTURE.md`, carrying the
named keys the agents read, and split the physical move of the team records and the core
scripts into a following change, move-team-core (B-45).

## What Changes

1. **The quality driver** (design D1): QS-15 and the attribute "Reusable team core" in
   `docs/architecture/drivers.md`; one Consequences line citing QS-15 in each of ADR-17,
   ADR-20 and ADR-30.
2. **One map** (D2): `STRUCTURE.md` gets a `## Keys` table and a key tag on each entry
   (ADR-37); sub-entries for paths deeper than the map's depth.
3. **One reader** (D3, D4): `scripts/team_lib/repo_map.py`, `map_keys`; the `report` task of
   `scripts/flow.py` reads the watched paths through it and fails with a message when the
   map lacks them. `flow_steps.watched_paths` goes.
4. **The profile** (D5): the Paths section goes; seven fixed sections remain, and its opening
   says that the map holds where things live.
5. **The citations** (D6): 81 citations of the profile's Paths in 21 core files become
   `(map: KEY)`; one prompt audit over their diff.
6. **The tests fold** (D7): seven parsers become one reader; the real-repository checks of the
   map and the profile move to `tests/shared/`.
7. **Report names** (D8, B-133): a second report of a day and scope ends `-r2`, `-r3`; the nine
   numbered reports are renamed.
8. **A new decision**, ADR-37 (proposed, already written): the map is the one place that says
   where things live, read by named keys. It amends ADR-17 and ADR-30.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and documentation change (`skip_specs: true`): `tq` and its specs do
not change.

## Impact

- Backlog: B-121, B-133, B-138. Risks: RK-37 (new, in the register).
- Decisions: ADR-37 (proposed; accepted by the user's answer at a gate, ADR-15); ADR-17,
  ADR-20, ADR-30 get one Consequences line each.
- Tests (test engineer, three runs, one per group, in order): `tests/tooling/unit/team/test_repo_map.py`
  (new); `tests/tooling/unit/test_flow.py`; `tests/shared/unit/test_structure_map_shared.py`,
  `tests/shared/unit/test_team_docs_shared.py` (new); `tests/support/structure_checks.py`,
  `tests/support/profile_checks.py`, `tests/support/maker_checks.py`;
  `tests/records/unit/test_team_profile.py`, `test_team_docs.py`,
  `test_spec_review_records.py`; `tests/shared/unit/test_team_profile_shared.py` (deleted),
  `test_maker_lanes_shared.py`, `test_lane_ops_shared.py`, `test_flow_shared.py`;
  `tests/tooling/unit/test_maker_lanes.py`.
- Devops engineer: `scripts/team_lib/repo_map.py` (new), `scripts/flow.py`,
  `scripts/flow_steps.py`.
- Lead: `STRUCTURE.md`, `docs/team/profile.md`, the citations in 21 agent and skill files,
  ADR-17, ADR-20, ADR-30, ADR-37, `docs/architecture/drivers.md` and `risks.md` (RK-26's
  mitigation text), the guard docstrings of `scripts/guard_makers.py` and
  `scripts/guard_draft.py`, the nine report renames in `docs/reviews/spec-review/` (with
  `git mv`), the retitle of `2026-12-04-close-spec-review-findings-2.md`, step 4 of
  `.claude/commands/spec-review.md`, `BACKLOG.md`, `PLAN.md`.
- B-138 is new: the one-map part of B-45. B-45 is revised and goes to the next change,
  move-team-core.
- Out of scope: the physical move of the team records to `records/team/` and of the core
  scripts to `scripts/team/` (move-team-core, B-45); QS-15's stricter check over the core
  scripts and record formats (ADR-37 rule 9); what a copy carries.
- Not changed: the product and its specs.

## Assumptions

- The profile's Paths section has 47 keys today; 46 stay (the "guard roles" prose is dropped
  as a key, ADR-37 rule 5).
- The counts of ADR-37's Context hold: 81 citations in 21 core files, about 65 watched paths.
- The map grows from about 155 to about 215 lines and the profile shrinks from about 129 to
  about 80 (ADR-37 Consequences, estimated).
- move-team-core edits map entries only, not skills, because the skills cite keys (ADR-37
  Consequences).
