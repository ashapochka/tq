# Proposal

## Why

The solution architect reviews conformance and drafts decisions, but it has no written
method for the harder questions (B-29):

- **Evaluating trade-offs.** An audit rates health dimensions, but nothing ties a
  structure to the quality drivers it serves or names where two drivers pull against each
  other. ATAM does this with measurable quality scenarios, sensitivity and trade-off
  points, and risks and non-risks.
- **Designing from drivers.** A `decide` run drafts an ADR from a question; ADD gives it a
  repeatable path from drivers to a design concept and its decision.
- **Describing structure.** Audits describe modules ad hoc. C4 (fixed zoom levels) and
  Views and Beyond (views with their rationale) give a shared frame.
- **Estimating a change.** The G1 brief's `Size: small | medium | large` is a guess, and
  nothing compares it with what the change really cost.
- **Keeping risks.** A risk found at PROPOSE or in an audit has no home unless it becomes a
  backlog item, and none is rated by likelihood and impact.

`docs/architecture/drivers.md` lists the quality attributes as prose bullets with no
measurable response, so an evaluation has nothing stable to cite.

The user-level `architecture-writer` agent and `arch-docs` skill (outside this
repository) already use ATAM, ADD and Views and Beyond for a full written report with
diagrams. The team core cannot rely on them, because a copied core does not carry the
user's home folder (ADR-17).

At retro R-02 the user decided that the method skills load only for the architect's
`audit` and `decide`, not for `review`, so a routine review does not grow. At this
change's G1 the user narrowed that: `review` also reads the evaluation and
risk-assessment skills (lessons record, L-27); views and design stay out of it.

## What Changes

- **Five core skills** (no project facts, no tools, ADR-17), each short enough to read in
  one go:
  - `architecture-evaluation`: ATAM: utility tree from quality scenarios, approaches mapped
    to scenarios, sensitivity points, trade-off points, risks and non-risks, risk themes;
  - `architecture-design`: ADD: drivers in, iterate (element, design concepts,
    instantiation, decision, analysis), decision out;
  - `architecture-views`: C4 levels and Views and Beyond view types, in text, with a view
    packet's parts;
  - `effort-estimation`: size from counted drivers, a cost and G1-to-G2 time range from
    comparable past changes, and the comparison with the actuals at G2;
  - `risk-assessment`: a risk statement, likelihood and impact on a three-level scale,
    exposure, mitigation kinds, owner, review trigger and status.
  They use the `architecture-writer`'s vocabulary (six-part quality scenarios, a utility
  tree rated H/M/L, sensitivity, trade-off, risk and non-risk ids), so its full report and
  the architect's audits agree, but they name neither it nor `arch-docs`.
- **The architect reads them by mode.** Its frontmatter `skills:` list is unchanged; its
  body says which skill files to read for `audit` (evaluation, views, risk assessment) and
  for `decide` (design, evaluation) and for `review` (evaluation, risk assessment). A
  team test checks both
  sides.
- **The Lead estimates and rates risks at PROPOSE.** The lifecycle's PROPOSE step uses
  `effort-estimation` and `risk-assessment`; the G1 brief's Size line gains a cost and time
  range and a Risks line; G2's Team cost section compares the estimate with the actuals;
  CLOSE appends the change to an estimates record.
- **Quality scenarios in the drivers.** `docs/architecture/drivers.md` gains a
  `## Quality scenarios` section: `QS-nn` entries in six parts (source, stimulus, artifact,
  environment, response, response measure), rated importance and difficulty H/M/L, each
  with its origin. The draft list is in the design for the user to correct.
- **A risk register.** New `docs/architecture/risks.md`: `RK-nn` entries with status,
  likelihood, impact, mitigation, owner, review trigger and links. The Lead adds a change's
  lasting risks at PROPOSE; the architect's audit reviews the register and proposes
  updates; only the Lead writes it.
- **An estimates record.** New `docs/team/estimates.md`: one row per change with its
  counted drivers, estimated and actual cost and time; seeded with the actuals of the
  changes archived under the lifecycle.
- **A trial audit.** At VERIFY, `/architect audit` runs once with the new skills on the
  architect's default tier (opus / medium), is logged as health-log entry H-02, and seeds
  the risk register with the risks it reports; the user accepts or drops each at G2.
- Format tests for the three records and for the mode-loaded skills.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` does not change, so the change sets `skip_specs: true`.

## Assumptions

- The interview's answers (design, "Interview") settle the scope; everything below is the
  Lead's assumption.
- Risk ids are `RK-nn` and quality-scenario ids `QS-nn`, not the writer's `R-n` and
  `QA-n`: here `R-nn` are retros and `QA-nnn` are QA scenarios.
- The audit stays on the default tier for the trial; the roster's fable / xhigh raise for
  `audit` is unchanged and stays for a pre-release audit.
- The estimates record is a team record next to the cost ledger (ADR-15), so it needs no
  decision of its own; where team records live is B-45's question.
- No skill adds a tool: the architect stays Read, Grep and Glob, and the estimate is read
  from the estimates record, so no script changes.
- The new practices (estimate and compare; mode-loaded skills) enter the lessons record as
  trials until retro R-03.

## Impact

- New: five skills under `.claude/skills/`; `docs/architecture/risks.md`;
  `docs/team/estimates.md`; format tests in `tests/unit/test_arch_docs.py`,
  `tests/unit/test_team_docs.py` and `tests/unit/test_team_profile.py`.
- Changed: `.claude/agents/solution-architect.md` (method skills by mode; the audit
  reviews the register and cites quality scenarios); `.claude/skills/change-lifecycle/SKILL.md`
  (PROPOSE, G1 brief, G2 Team cost, CLOSE); `.claude/commands/architect.md` (accepted audit
  risks go to the register); `docs/architecture/drivers.md`; `docs/architecture/health-log.md`
  (H-02 from the trial); `docs/team/roster.md` (Skills table); `docs/team/profile.md`
  (Paths); `docs/team/lessons.md` (two trials; the uncommitted L-26 entry and its lifecycle
  edit are committed with this change); `STRUCTURE.md`; `docs/architecture/README.md`.
- Prompt audit: required, because agent, skill and command files and team records change
  (ADR-13, ADR-17).
- Decision: ADR-21 is drafted by `/architect decide`: the architect's method records
  (quality scenarios, risk register) and skills read by mode. It extends ADR-13 and ADR-17
  and contradicts no accepted decision.
- Backlog: completes B-29. B-40 (merge the profile's Paths with `STRUCTURE.md`) has its
  trigger fire again, because this change edits both (G1 question). B-45 relates (where the
  estimates record belongs) and is not triggered.
