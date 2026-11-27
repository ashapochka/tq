# Design

## Interview

Asked at PROPOSE (L-26), two rounds, 2026-11-27. Every answer took the recommended option.

| Question | Answer |
|---|---|
| How to split the six methods into skills | Five: `architecture-evaluation` (ATAM), `architecture-design` (ADD), `architecture-views` (C4 and Views and Beyond together), `effort-estimation`, `risk-assessment` |
| What the estimate becomes | Size (small, medium, large) from counted drivers, plus a cost and G1-to-G2 time range from comparable past changes; G2 compares the estimate with the actuals |
| Where the risk register lives | New `docs/architecture/risks.md`; the Lead adds a change's risks at PROPOSE, the architect's audit reviews it and proposes updates, only the Lead writes it |
| How the method skills load only for `audit` and `decide` (R-02) | Read by path per mode, named in the architect's body; frontmatter unchanged; ADR-17 extended |
| Where the quality scenarios come from | A new `## Quality scenarios` section in `docs/architecture/drivers.md`, drafted now (section 5) |
| How to reuse `architecture-writer` and `arch-docs` | Same vocabulary, no link: the core skills stand alone; the architect stays read-only and text-only |
| A trial run | One `/architect audit` at the default tier (opus / medium) at VERIFY, logged as H-02, seeding the register |
| At G1: which modes read which skills | The user: `review` also reads `architecture-evaluation` and `risk-assessment`, as `decide` and `audit` do (L-27); views and design stay out of `review` |

## 1. The five skills

Core skills (ADR-17): frontmatter `name` and `description` only, no `allowed-tools`, no
project terms (the profile's term check covers them). Each is at most about 80 lines, so
one read is cheap. Ids follow the `architecture-writer` vocabulary, except quality
scenarios (`QS-nn`) and register risks (`RK-nn`), because `QA-` and `R-` ids mean QA
scenarios and retros in many team records. Every skill says where its facts come from as
"(profile: Paths)", never a path of this project.

### `architecture-evaluation`

```
---
name: architecture-evaluation
description: How to evaluate an architecture against its quality scenarios, in the manner of ATAM - utility tree, approaches mapped to scenarios, sensitivity and trade-off points, risks, non-risks and risk themes. Use for an architecture audit, when weighing a decision's options, and when a review weighs a change against the scenarios it touches.
---
```

Sections, in order:
- **Inputs**: the quality scenarios and constraints of the drivers file (profile: Paths),
  by id; the accepted decisions; never invent a scenario during an evaluation: a missing
  one is a finding that proposes it.
- **Utility tree**: attribute, then scenario ids with their (importance, difficulty)
  rating; evaluate the H/H and H/M scenarios first, and say which were not evaluated.
- **Approaches against scenarios**: a table, scenario id, the approaches (patterns,
  decisions) that serve it, the evidence (file and line, test, decision), the analysis.
- **Sensitivity points** (`S-n`): a property of one element that one quality depends on.
- **Trade-off points** (`T-n`): a sensitivity point for two qualities that pull apart;
  name both scenario ids.
- **Risks and non-risks** (`AR-n` within one report, `N-n`): a risk is a decision or gap
  that may make a scenario fail; a non-risk is a decision that safely serves one. Each
  cites its scenario. A risk worth keeping becomes a proposed register entry in the
  `risk-assessment` form.
- **Risk themes**: risks grouped by a common cause, each tied to the drivers it threatens.
- **Limits**: a desk evaluation reads code and records; it does not measure. A measure it
  could not check is "not verified", never assumed met.

### `architecture-design`

```
---
name: architecture-design
description: How to design from drivers, in the manner of attribute-driven design (ADD) - choose the drivers an iteration serves, the element to refine, the design concepts, their instantiation and the decision to record. Use when drafting an architecture decision.
---
```

Sections: **Inputs** (the question, the drivers by id: quality scenarios, constraints,
concerns; the accepted decisions it touches); **One iteration** (1 goal: the drivers this
iteration serves; 2 the element to refine; 3 candidate design concepts: patterns, tactics,
existing technology, each tied to a driver; 4 instantiate: responsibilities and
interfaces of the elements the concept creates or changes; 5 analyse against the drivers
with `architecture-evaluation`; 6 record the decision with `architecture-decisions`);
**Keep it small** (one iteration per decision; a question that needs several is split and
says so); **What not to do** (no concept without a driver; keeping the current design is
always a candidate).

### `architecture-views`

```
---
name: architecture-views
description: How to describe a system's structure in text by C4 zoom levels (context, containers, components, code) and by Views and Beyond view types (module, component-and-connector, allocation, data), each with its element catalog and rationale. Use when an audit or a decision describes or compares structure.
---
```

Sections: **C4 levels** (what each level shows and for whom; stop at the level the
question needs; a one-process command-line program has one container); **View types**
(module: decomposition, uses, layers; component-and-connector: runtime elements and
connectors; allocation: deployment, install footprint; data: entities, ownership,
lifecycle); **A view packet** (primary presentation as a short list or table, element
catalog with responsibilities and interfaces, rationale citing drivers and decisions,
what the view leaves out); **Placing a finding** (name the view and level a structural
finding belongs to); **Text only** (no diagram tooling assumed; a table or an indented
list is the presentation).

### `effort-estimation`

```
---
name: effort-estimation
description: How the Lead estimates a change at PROPOSE - size from counted drivers, a cost and time range from comparable past changes in the estimates record - and compares the estimate with the actuals at acceptance. Use when proposing a change and when writing its acceptance report.
---
```

Sections:
- **Count the drivers** from the tasks and the design: task groups, maker runs (one per
  test-engineer run and per software-engineer group), files to change or add, scenarios
  added or changed, new public functions, reviewers expected (code, architecture, UX,
  prompt audit, QA), risks rated high.
- **Size**: small when at most 1 task group, at most 5 files and no new scenario family
  or decision; large when 4 or more task groups, or more than 20 files, or a decision draft
  plus a guard or gate script change; medium otherwise.
- **Range**: take the three changes in the estimates record (profile: Paths) closest in
  size and drivers; the cost range is their lowest to highest actual cost, widened by the
  agents this change adds or drops (the cost ledger's per-run figures); the time range the
  same way. With fewer than three comparable changes, say so and widen the range by half.
- **Record**: in the design, `## Estimate` with the counts, the size, the range and the
  comparable changes by name; in the G1 brief, the Size line.
- **Clock**: note the time (`date +%H:%M` or the session's timestamps) when the user
  approves at G1 and when the acceptance report is shown.
- **Compare at acceptance**: actual cost is the change's agent cost plus the Lead's
  session total; actual time is the minutes from approval to the acceptance report. Say
  whether each actual fell inside the range, and name the driver that most explains a
  miss. At CLOSE, append the row to the estimates record.
- **Limits**: an estimate from a few changes is a range, not a promise; the record
  calibrates it.

### `risk-assessment`

```
---
name: risk-assessment
description: How to state, rate and keep a risk - condition and consequence, likelihood and impact on a three-level scale, mitigation, owner, review trigger and status - in the team's risk register. Use when proposing a change, in an architecture audit, and when a review finds a risk that outlives the change.
---
```

Sections:
- **A risk statement**: "If <condition>, then <consequence> for <driver or user>". A risk
  is uncertain; a known defect is a finding, not a risk.
- **Likelihood**: low (no sign it will happen within the next few changes), medium (it
  could happen in the next few changes), high (it is expected without action).
- **Impact**: low (an inconvenience the next change absorbs), medium (a driver's measure
  is missed or a change must be redone), high (data loss, a broken guarantee, or work the
  user must redo).
- **Exposure**: rank by impact, then likelihood; high/high first. Only medium or higher
  exposure goes into the G1 brief's Risks line.
- **Mitigation**: avoid, reduce, transfer or accept, with the concrete action (a test, a
  decision, a backlog item) and its owner (a role).
- **Review trigger**: the event that makes someone look again, like a backlog trigger.
- **Status**: open, mitigating, accepted, closed, realized; a realized risk links the
  defect or finding it became.
- **The register** (profile: Paths): entries are added and changed only by the Lead; an
  agent proposes an entry in the register's format. A risk that ends with its change stays
  in that change's design.

## 2. The solution architect reads the method skills by mode

`.claude/agents/solution-architect.md`, frontmatter unchanged. Edits:

- **What you read first**, a new bullet after the first:
  "In every mode, also the quality scenarios in the drivers file and the risk register
  (profile: Paths)."
- A new section after **What you read first**:

```
## Method skills by mode

Your frontmatter skills load for every run. The method skills are read only in the modes
that use them. Read them before you start:

- `review`: `.claude/skills/architecture-evaluation/SKILL.md`,
  `.claude/skills/risk-assessment/SKILL.md`;
- `audit`: `.claude/skills/architecture-evaluation/SKILL.md`,
  `.claude/skills/architecture-views/SKILL.md`, `.claude/skills/risk-assessment/SKILL.md`;
- `decide`: `.claude/skills/architecture-design/SKILL.md`,
  `.claude/skills/architecture-evaluation/SKILL.md`.

Say in the report's first line which of them you read.
```

- **Modes, review**, appended: "Then weigh the change against the quality scenarios its
  changed files touch, as `architecture-evaluation` says (only those scenarios: a review
  does not rebuild the utility tree): name each sensitivity or trade-off point the change
  creates or moves, and give each risk that outlives the change as a proposed register
  entry (`risk-assessment`), or say there is none. Say whether the change affects an
  open register entry."
- **Modes, audit**, appended: "After the health table, add an evaluation as
  `architecture-evaluation` describes, starting from the quality scenarios, and a register
  review: for each register entry, keep, change or close it with a reason, and give each
  new risk as a proposed entry in the register's format (`risk-assessment`)."
- **Modes, decide**, appended: "Work as `architecture-design` describes: name the
  drivers the decision serves by id, and judge each option against them with
  `architecture-evaluation` (sensitivity and trade-off points)."
- **What to look for**, `structural-risk`: "(audit only): headroom against limits, growth
  since the last audit, and risks for the register."

## 3. The lifecycle (`.claude/skills/change-lifecycle/SKILL.md`)

- **PROPOSE**, a new step after step 3 (the later steps renumber):
  "4. Estimate the change with `effort-estimation` and rate its risks with
  `risk-assessment`: put both in the design (`## Estimate`, `## Risks`), and add each risk
  that outlives the change to the risk register (profile: Paths)."
- **G1 brief**, the Size line becomes three lines:

```
Size: small | medium | large      Estimate: $<low>-<high>, <low>-<high> min from G1 to G2
Risks: <RK-nn or "this change">, <likelihood>/<impact>, <one line> each; or "None above low"
Escalated findings so far: <none | list>
```

- **G2, Team cost**, a third paragraph: "<then the estimate against the actuals, as
  `effort-estimation` says: size, cost and time, each inside or outside its range>".
- **CLOSE**, step 3 becomes: "Harvest with the agent costs script (profile: Scripts), and
  append the change's row to the estimates record (profile: Paths)."; step 5 lists the
  estimates record and the risk register with what is committed.

## 4. The architect command (`.claude/commands/architect.md`)

Step 5, the "after an accepted audit" bullet gains: "write each accepted new risk to
`docs/architecture/risks.md` with the next `RK` number, and apply each accepted change to an
entry; `uv run pytest tests/unit/test_arch_docs.py` checks the register." The rest is
unchanged.

## 5. Quality scenarios (`docs/architecture/drivers.md`)

A new section after `## Quality attributes`, before `## Constraints`:

```
## Quality scenarios

Measurable forms of the quality attributes above, for evaluations and decisions. Each
has six parts and a rating (importance/difficulty, H, M or L). Change one in the change
that needs it.

### QS-01 An interrupted write leaves a task whole or absent
- attribute: data safety
- source: the operating system or the user
- stimulus: the process is killed or the machine loses power during a command that writes
- artifact: the task database
- environment: normal operation
- response: the next command opens the database; every task is as before the command or as after it
- measure: no half-written task and no unreadable database, for any interruption point
- rating: H/M
- origin: add-task-command
```

The other drafts, same nine fields (shown here in short):

| Id | Title | Attribute | Stimulus → response | Measure | Rating | Origin |
|---|---|---|---|---|---|---|
| QS-02 | Two terminals write at the same time | data safety | two commands write at once → both are stored, or one waits and then fails with a message | no lost or mixed task; a refused write says so and exits non-zero | H/M | add-task-command |
| QS-03 | The reviewer understands a change from its diff | readable for the reviewer | the user, not a low-level specialist, reviews a change → each changed function is understood without tracing other modules | modules at 200 lines or less, functions within the conventions' limit; no suppression without a written reason | H/M | `CLAUDE.md` |
| QS-04 | The same input gives the same answer | predictable behavior | a command runs twice with the same input, clock and data → same output; ambiguous input is refused | identical output; every ambiguous input exits non-zero with a message, none is guessed | H/L | flexible-due-input |
| QS-05 | Tests pass on any machine | testable without the machine | the suite runs under another time zone and data directory → same results | the full suite passes under any `TZ`; no test opens the real data directory | H/L | add-task-command, `CLAUDE.md` |
| QS-06 | A shell prompt hook stays fast | fast start | a shell prompt runs a read-only command at every prompt → output appears without a noticeable pause | start-up of about 50 ms or less under WSL (assumed target; measured 28 to 43 ms, B-07) | M/M | add-task-command, flexible-due-input |
| QS-07 | A removed task can be brought back | recoverable by default | the user removes the wrong task → one command brings it back | a removed task is restored by one command; the one irreversible command asks first; completing has no undo until B-16 (corrected during apply, trial audit A-F01) | H/L | add-done-and-rm |

Checks (`tests/unit/test_arch_docs.py`): the section exists in `DRIVER_SECTIONS` order
(Quality attributes, Quality scenarios, Constraints, Out of scope) with content; each
entry's heading is `### QS-nn <title>`, numbered from 01 without gaps; it has the nine
fields in the order above, each non-empty; `rating` matches `^[HML]/[HML]$`.

## 6. The risk register (`docs/architecture/risks.md`)

```
# Risk register

Risks that outlive the change that found them, rated as the `risk-assessment` skill
describes. The Lead adds and changes entries: from a change's design at PROPOSE, and from
an accepted architecture audit. Agents propose entries; they never write this file.
Newest last; an entry is closed, never deleted.

## RK-01 <title>
- status: open
- likelihood: medium
- impact: high
- since: 2026-11-27, <origin: a change name or H-nn>
- statement: If <condition>, then <consequence> for <driver or user>.
- mitigation: <avoid | reduce | transfer | accept>: <action>
- owner: <role>
- review: <trigger>
- links: <QS-nn, ADR-nn, B-nn, H-nn, comma separated, or "none">
```

Checks (`tests/unit/test_arch_docs.py`): the first line is `# Risk register`; entries are
`## RK-nn <title>`, numbered from 01 without gaps; the nine fields in that order, non-empty;
`status` is one of open, mitigating, accepted, closed, realized; `likelihood` and `impact`
are low, medium or high; `since` starts with a valid date and a comma; `statement` starts
with "If " and contains ", then "; `mitigation` starts with avoid, reduce, transfer or
accept and a colon; each link names an existing quality scenario, decision file, backlog
item or health-log entry, or is `none`. A register with no entries is valid (the file
ends after the introduction).

## 7. The estimates record (`docs/team/estimates.md`)

```
# Estimates

One row per change archived under the lifecycle: the estimate made at PROPOSE and the
actuals from its acceptance report, as the `effort-estimation` skill describes. Costs are
USD list-price equivalents (agents plus the Lead's session); minutes are from G1 approval
to the acceptance report. A dash means not recorded.

| Change | Archived | Size | Groups | Files | Estimate USD | Actual USD | Estimate min | Actual min |
|---|---|---|---|---|---|---|---|---|
```

Seed rows: every change in `openspec/changes/archive/` that has an `acceptance.md`, in
archive order; Size and the estimate columns are `–` (no estimate was made), Groups and
Files are counted from its tasks and diff, actuals are taken from its acceptance report
(`–` where it has none).

Checks (`tests/unit/test_team_docs.py`): first line `# Estimates`; the header row exactly
as above; each row has nine cells; Change names an archived change with an
`acceptance.md`, each at most once, in archive order; Archived is a date; Size is small,
medium, large or `–`; Groups and Files are whole numbers or `–`; an estimate is
`<a>-<b>` with a ≤ b, or `–`; an actual is a number or `–`; every archived change with
an `acceptance.md` has a row. At CLOSE, the row is appended after `openspec archive` and
before the archive commit, as the backlog's Done move already is (split-cli-service-store:
`test_backlog.py` needs the archive to exist first).

## 8. The team checks for mode-loaded skills (`tests/unit/test_team_profile.py`)

- `skills_read_by_path(text: str) -> list[str]`: the names `<n>` of every
  `.claude/skills/<n>/SKILL.md` in an agent's body, in order of first appearance.
- `test_agents_name_only_existing_skills_and_every_skill_is_used` also counts a skill
  as used when an agent's body names it by path, and every path names an existing skill.
- New: the solution architect's body names `architecture-evaluation`,
  `architecture-views`, `risk-assessment` and `architecture-design` by path, and its
  frontmatter lists none of them (they load only in the modes that read them); no agent's
  frontmatter lists any of the three `architecture-*` method skills.
- New (ADR-21 rule 5, architect finding F-02): no skill that any agent names by path has
  `allowed-tools`; red first on a sample skill text that has the field.
- New: the lifecycle names `effort-estimation` and `risk-assessment`, and its G1 brief
  has the `Estimate:` and `Risks:` labels.
- The profile's Paths has the keys `risk register` and `estimates record`; the existing
  test checks that both paths exist.

## 9. Other records

- `docs/team/profile.md`, Paths: `risk register: docs/architecture/risks.md` after the
  architecture health log; `estimates record: docs/team/estimates.md` after the team folder.
- `docs/team/roster.md`, Skills: the Lead row gains `effort-estimation` and
  `risk-assessment`; the `solution-architect` row gains "; by mode: `architecture-evaluation`,
  `risk-assessment` (review); `architecture-evaluation`, `architecture-views`,
  `risk-assessment` (audit); `architecture-design`, `architecture-evaluation` (decide)".
- `STRUCTURE.md`: both new files in the record table and the `docs/` lines.
- `docs/team/lessons.md`: L-27 (the user's G1 correction, written at G1); L-28 "Estimate
  from counted drivers and compare at G2" and L-29 "Load method skills only in the modes
  that need them", kind `practice`, status `trial until R-03`, with this change as
  evidence and the files above as "applied in".
- `docs/architecture/README.md`: the ADR-21 row; `docs/architecture/health-log.md`: H-02
  after the trial audit is accepted.

## Package tree and layers

No source change: `src/tq/` and `scripts/` are untouched, so the layering and the
package tree in `README.md` do not change. No new abstraction.

## Test strategy

- Unit only: format checks of team and architecture records, in the existing unit
  files. They are written red first by the test engineer (a missing section, a missing
  file, an unused skill), and the Lead's records turn them green.
- Behavior and end-to-end: none, because `tq` does not change; the existing suites run
  unchanged in the gates.
- Lint and types: ruff (`--no-cache`) and mypy strict cover the test files; branch
  coverage stays at 100% of `src/` and `scripts/` (unchanged code).
- The trial audit is the check that the skills work as instructions; the prompt audit
  checks their wording.

## ADR candidates

- ADR-21 (drafted at PROPOSE with `/architect decide`): the architect's method records
  (quality scenarios in the drivers, a risk register) and skills read by mode. Extends
  ADR-13 and ADR-17.
- Not an ADR: the estimates record (a team record next to the cost ledger, ADR-15) and
  the G1 and G2 lines (lifecycle procedure).

## Estimate

Made with the method this change adds, by hand, before the skill exists.

- Drivers: 2 task groups (one test-engineer run; the Lead makes both green), 0
  software-engineer runs; about 17 files (5 skills, 3 new or rewritten records, 6 edited
  team and architecture files, 3 test files); no scenario; no public function in `src/`;
  one decision draft; reviewers: code, prompt audit, trial audit, QA (no product change),
  architecture review (likely no trigger).
- Size: medium.
- Comparable: speed-up-change-turnaround (larger: scripts and guards), add-work-records,
  add-team-profile. Fewer than three with recorded G1-to-G2 times, so the time range is
  widened.
- Range: $12-20 (agents about $5-7, of which the prompt audit and the trial audit about
  $3; the Lead about $8-13), 45-90 min from G1 to G2.

## Risks

| Risk | L/I | Mitigation |
|---|---|---|
| The method skills make the architect's runs, now every review too, slower and dearer | medium/medium | reduce: skills of about 80 lines; a review weighs only the scenarios its files touch; the trial audit's and the reviews' costs are reported at G2 and compared at R-03 (L-29) |
| The architect ignores a mode instruction to read a skill file | low/medium | reduce: it names the skills it read in its first line; the trial audit shows it |
| Estimates from a handful of changes are wide or wrong | high/low | accept: the record calibrates them; reviewed at R-03 (L-28) |
| The drafted quality scenarios misstate a driver's measure | medium/medium | reduce: the user reviews them at G1; QS-06's target is marked assumed |

None of these outlives the change beyond the two lessons trials, so none goes to the
register now; the trial audit seeds it.

## Corrected during apply (VERIFY findings)

- Register sources (code review F-02, prompt audit F-01 to F-03): parts 4 and 6 named
  audits only. After L-27, entries come from a change's design at PROPOSE and from an
  accepted architecture review or audit. An entry the user drops at G1 is removed; review
  and audit entries are listed under "Decisions for you" at G2 and written at CLOSE step 1.
  ADR-21 rule 3, the command's step 5, the register's introduction and `STRUCTURE.md` say so.
- Estimates order (code review F-01): "in archive order" meant the order the changes were
  archived, which sorted folder names do not give (same-day names sort alphabetically).
  Rows follow the archive commits; the check is that Archived dates never decrease, that
  each row's Archived date equals its change name's date prefix, each change at most once,
  and every archived change with an `acceptance.md` has a row.
- Method skills in frontmatter (code review F-03): the all-agents check covers all four
  method skills, `risk-assessment` included, as ADR-21 rule 4 says.
- Decide reading (prompt audit F-04): the architect reads, for `decide`, its prompt's list,
  what it cites, and the files its definition names for that mode; the command's decide
  list adds the risk register.
- Interview and gates (prompt audit F-05): the lifecycle's opening says the user is asked in
  the PROPOSE interview, at G1 and G2, and for escalations. `CLAUDE.md` still says "only at
  G1 and G2"; it is the user's file, so the matching edit is a G2 decision.
- Report first line (F-06), exposure levels (F-07), counting as the estimates record does
  and "no new requirement in a delta spec" (F-08), fast lane with no estimate (F-09), L-29
  reads the mode from the acceptance reports (F-10), a generic container sentence (F-11),
  live register entries are those not closed or realized (F-12), when a review counts a
  scenario as touched (F-13), L-27's adapter place (F-14): all from the prompt audit.
- QS-07 (trial audit A-F01): narrowed to removing a task; completing has no undo until B-16.
