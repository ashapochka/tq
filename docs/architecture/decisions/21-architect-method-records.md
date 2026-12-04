# ADR-21 The architect keeps quality scenarios and a risk register, and reads its method skills by mode
- status: accepted
- date: 2026-11-27
- origin: add-architecture-method-skills

## Context

- The drivers file lists six quality attributes as prose bullets with no measurable
  response (`docs/architecture/drivers.md`, "Quality attributes"), so an evaluation or a
  decision has no stable, citable target. Only one bullet has a figure: "measured at about
  28 to 43 ms under WSL" for fast start.
- A risk found at PROPOSE or in an audit has no home unless it becomes a backlog item, and
  none is rated by likelihood and impact (add-architecture-method-skills proposal, "Why").
  The decision log (ADR-13) has a drivers file and a health log, but no record of open risks.
- The user-level architecture-writer agent and arch-docs skill already use ATAM, ADD and
  Views and Beyond. The core cannot depend on them, because a copied core does not carry
  the user's home folder (ADR-17; proposal, "Why").
- Skills in an agent's frontmatter `skills:` list load on every run (ADR-17). At retro R-02
  the user decided that the method skills load only for the architect's `audit` and
  `decide`, not for `review`, so a routine review does not grow (proposal, "Why"). At this
  change's G1 the user narrowed that: a review also reads the evaluation and
  risk-assessment skills (lessons record, L-27).
- ADR-17's guardrails mention only `skills:` skills: "A skill given through `skills:` has
  no `allowed-tools`", and "An edit to a skill named in an agent's `skills:` list counts as
  an edit to that agent and needs a prompt audit". Its consequences test that "every
  `skills:` entry names an existing skill and every skill is used".
- Ids `R-nn` and `QA-nnn` already mean retros and QA scenarios in the team records
  (proposal, "Assumptions").

This record extends ADR-13 and ADR-17 and changes none of their sentences.

## Decision

1. **Quality scenarios.** The drivers file has a `## Quality scenarios` section between
   Quality attributes and Constraints. Each entry is `### QS-nn <title>` with nine fields
   in this order: attribute, source, stimulus, artifact, environment, response, measure,
   rating (importance/difficulty, each H, M or L), origin. A scenario refines an
   attribute already in the file and never adds a new driver. It changes in the change
   that needs it, like any driver. A measure that has not been confirmed says "assumed".
2. **Risk register.** `docs/architecture/risks.md` keeps the risks that outlive the change
   that found them, as `## RK-nn <title>` entries with nine fields: status, likelihood,
   impact, since, statement, mitigation, owner, review, links. Risks that end with their
   change stay in that change's design.
3. **Who writes the register.** Only the main session (the Lead) writes it: from a change's
   design at PROPOSE, and from an accepted architecture review or audit. Agents propose
   entries in the register's format. An entry added at PROPOSE stands or falls with the
   user's answer at G1 (one the user drops is removed, never committed), and an entry
   from a review or audit with the answer at G2, where the acceptance report lists it, or,
   outside a change, with the user's decision on the report. A
   committed entry is closed, never deleted.
4. **Skills read by mode.** A core agent may name a skill by its path
   (`.claude/skills/<name>/SKILL.md`) in its body, together with the modes that read it,
   instead of listing it in `skills:`. Use this for a skill that only some modes need.
   For the solution architect: `review` reads architecture-evaluation and
   risk-assessment, weighing only the quality scenarios the change touches; `audit` reads
   architecture-evaluation, architecture-views and risk-assessment; `decide` reads
   architecture-design and architecture-evaluation. The method skills are not listed in
   any agent's `skills:`.
5. **ADR-17's guardrails cover skills read by path too.** Such a skill has no
   `allowed-tools`. Reading it does not widen the agent's tools: the architect stays Read,
   Grep and Glob. An edit to it counts as an edit to every agent that names it, and needs a
   prompt audit. A skill counts as used when an agent names it by path.
6. **Ids.** Quality scenarios are `QS-nn` and register risks are `RK-nn`. Within one
   evaluation report the ids are `AR-n` (risk), `N-n` (non-risk), `S-n` (sensitivity
   point) and `T-n` (trade-off point). Otherwise the vocabulary follows the user-level
   architecture writer, but no core file names that writer.

Out of reach: the estimates record and the G1 and G2 estimate lines (lifecycle procedure
next to the cost ledger, ADR-15); where team records live (B-45); the architect's tiers
(roster); and any change to `tq`.

## Options considered

| Option | Why not |
|---|---|
| Keep the current choice: prose drivers, risks only as backlog items or in a design, skills only through `skills:` | An evaluation has no measurable target to cite; a risk has no rating and no review trigger after its change ends; adding the method skills to `skills:` makes every review load them, against R-02 |
| Preload the method skills through the architect's `skills:` list | Each review would load views and design too, which only audits and decisions use; R-02 rejected preloading, and the user's G1 answer adds only evaluation and risk assessment to reviews |
| Keep reviews free of method skills (R-02 as decided) | The user's G1 answer: a change's effect on the quality scenarios and its lasting risks are judged when the change is made, not only at the next audit |
| Put the method in the `/architect` command's prompt for each mode | Commands are adapter (ADR-17), so a copied core would lose the method, and the method would be rewritten per project |
| A separate agent for audit and decide, with the method skills in its `skills:` | A second architect definition with the same tools and inputs, needing its own prompt audits (ADR-13) and duplicating the conformance rules both apply; the split ADR-13 made (architect and stack evaluator) was justified by different tools, which this one would not have |
| Depend on the user-level architecture writer and arch-docs skill | A copied core does not carry the user's home folder (ADR-17) |
| Quality scenarios in a file of their own | They refine the attributes in the drivers file, and ADR-13 names one drivers file; a second file would split one record of what decisions are judged against |
| Risks as backlog items of a "risk" kind | The backlog tracks postponed work with a trigger. A risk also needs a likelihood, an impact, a mitigation and a status that can be "accepted" without any work |

## Consequences

- Easier: an audit's evaluation and a decision's options cite `QS-nn` by id. A lasting
  risk has an owner and a review trigger. A review sees a change's effect on the quality
  scenarios and its lasting risks when the change is made.
- Costlier: every architecture review reads two more skills and weighs the touched
  scenarios; views and design stay out of reviews.
- Harder: an instruction to read a file is not enforced. An agent can skip a skill read by
  path, and a test can check only that the path is named. The architect says in its first
  line which skills it read, and the trial audit shows whether it does.
- Each run spends one Read per method skill. Its cost is compared at R-03 (lessons trial
  L-29).
- Tests now, in `tests/records/unit/test_arch_docs.py`: the drivers' section order and the
  `QS-nn` entry format; the register's format, its statuses, ratings and links that
  resolve.
- Tests now, in `tests/records/unit/test_team_profile.py`: a skill named by path exists and counts
  as used; the architect names the four method skills by path and no agent lists them in
  `skills:`; no skill named by path has `allowed-tools` (rule 5).
- Records that change now: the profile's Paths gains the risk register; the roster's
  Skills table shows the by-mode skills; `STRUCTURE.md` and the architecture README list
  the register.
- Deferred: whether other agents use skills read by mode is decided at R-03, from the
  L-29 trial. The quality scenarios' assumed measures (QS-06) are confirmed when a change
  measures them.
