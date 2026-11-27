# Tasks

Every group serves the change's backlog item: B-29. Both groups are made green by the
Lead (skills, agent, command and records are the Lead's lane, ADR-19); one test-engineer
run writes the red tests of both groups, because neither group's tests need the other's
records.

## 1. Architecture records: quality scenarios and the risk register

- [x] 1.1 Tests (test engineer) in `tests/unit/test_arch_docs.py`, from design parts 5
  and 6: `DRIVER_SECTIONS` gains `Quality scenarios` in its place; a quality-scenario
  checker (heading form and numbering, the nine fields in order, non-empty, the rating
  form) with a sample that breaks each rule; a register checker (title line, heading form
  and numbering, the nine fields in order, the status, likelihood, impact, since,
  statement and mitigation forms, links that resolve) with a sample that breaks each
  rule, and an empty register that passes; the real `drivers.md` and `risks.md` pass.
  Expected red: the real drivers file lacks the section; the register file is missing.
  Run: `uv run pytest tests/unit/test_arch_docs.py`.
- [x] 1.2 Lead: write the `## Quality scenarios` section (QS-01 to QS-07 as the design
  drafts them, with the user's G1 corrections) and `docs/architecture/risks.md` (the
  introduction, no entries yet). Makes 1.1 pass. Run the same command, then the gate
  command.

## 2. Method skills, the architect, the lifecycle and the estimates record

- [x] 2.1 Tests (test engineer), same run as 1.1, from design parts 7 and 8:
  - `tests/unit/test_team_profile.py`: `skills_read_by_path` on a sample; the "every
    skill is used" test counts skills named by path and rejects a path to a missing skill;
    the architect names the four method skills by path and lists none in frontmatter; no
    agent's frontmatter lists an `architecture-*` method skill; no skill named by path has
    `allowed-tools` (ADR-21 rule 5); the lifecycle names
    `effort-estimation` and `risk-assessment` and has the `Estimate:` and `Risks:` labels;
    the profile's Paths has `risk register` and `estimates record`.
  - `tests/unit/test_team_docs.py`: an estimates checker (title, exact header, nine
    cells, change names, order, size, numbers, ranges) with a sample that breaks each rule;
    the real record passes and has a row for every archived change with an
    `acceptance.md`.
  Expected red: the skills and the record do not exist; the architect and lifecycle lack
  the names; the profile lacks the keys. Run:
  `uv run pytest tests/unit/test_team_profile.py tests/unit/test_team_docs.py`.
- [x] 2.2 Lead: write the five skills (design part 1); edit the solution architect
  (part 2), the lifecycle (part 3), the architect command (part 4), the profile, roster,
  `STRUCTURE.md` and lessons record (part 9); write `docs/team/estimates.md` with its
  seed rows (part 7; the actuals from each acceptance report, gathered by a read-only
  search agent that returns only the figures, L-18). Makes 2.1 pass. Run the same command,
  then the gate command.

## 3. Integration checks

- [x] 3.1 Code review of the change's diff (`code-reviewer`), and the triaged findings.
- [x] 3.2 Prompt audit of the agent, skill, command and team-record edits (general-purpose
  on opus / high, read-only, diff-first), and the triaged findings.
- [x] 3.3 `/architect review add-architecture-method-skills` (it stops by itself when
  nothing structural changed), and its report if it ran.
- [x] 3.4 Trial `/architect audit` on the default tier with the new skills: its report,
  the health-log entry H-02 and the proposed register entries, for the user at G2.
- [x] 3.5 `/qa add-architecture-method-skills` (the product does not change), with its
  exact results.
- [x] 3.6 Mutations the code reviewer proposes, run by the Lead.
- [x] 3.7 ADR-21 is listed for the user at G2 (from `/architect decide` at PROPOSE, written to
  the decision log as `proposed` in group 1 with its index row, because the new records
  cite it).
