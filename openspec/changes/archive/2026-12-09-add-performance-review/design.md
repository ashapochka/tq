# Design: add-performance-review

## Interview

Asked 2026-12-09:

- **Cadence:** a step of every retro, no ritual of its own.
- **Retro size:** retros move from every 8 to every 10 archived changes, to balance the
  review's extra cost and time (the user's addition).
- **KPI windows:** the KPI table and `bias` become 10 changes too, so each retro reads
  exactly one window.
- **Scope per retro:** each agent that ran in 4 or more changes of the window, plus the
  Lead.
- **Trajectories:** a sample of about 5 runs per reviewed agent (its costliest, its
  longest, each overrun, one median run), each condensed by a script to one line per tool
  call; never whole transcripts.
- **Self-evaluation:** one run of each reviewed agent at review time, on its own tier, from
  the same evidence pack.
- **Judge:** the reviewer, blind first; then, given the self-evaluation, it compares and
  proposes. One reviewer agent does both (continued, not a third run).
- **The Lead:** the reviewer judges it from the `measures` tables and 2-3 condensed
  stretches of its costliest phases; the Lead running the retro writes the Lead's
  self-evaluation from the same pack.
- **KPIs:** owners for today's team KPIs, plus new per-agent KPIs: findings kept
  (checkers), runs per task group (makers), overruns per role, cost per run per role.
- **Targets of the new KPIs:** start as `-` (trends); the first cycle's baseline gives
  proposed targets at the grooming after it.
- **Computation:** the new KPIs are computed by a script, not by hand.
- **Proposals:** become backlog items with estimates, placed at the retro's grooming, which
  the user approves.

## Context

- The retro (`team-retro`) has 7 steps: 1 refresh and read the records, 2 per-agent
  figures, 3 tier rules, 4 the lessons record, 5 the Lead's share and skills, 6 the
  retro-log entry and commit, 7 the grooming. The trigger is "8 or more archived changes
  not in the retros-covered record" (`team-retro/SKILL.md:14`, the Rituals table of
  `change-lifecycle/SKILL.md:63`, and its section 6 at line 208).
- `scripts/team/team_lib/estimate_bias.py` holds `WINDOW = 8`; the KPI table, `bias` and
  the notebook read it.
- `docs/team/kpis.md` has a KPI table (Key, KPI, Measure, Unit, Target, Grounded on) and a
  time-box table; `team_lib.kpi_records` reads both. The Lead's share has the two rows
  `lead-share-team` and `lead-share-other`.
- The agent costs script (`scripts/team/agent_costs.py`, with `agent_args.py`,
  `agent_kpis.py`) has the actions `harvest`, `report`, `work`, `kpis`, `measures`, `bias`.
  `team_lib.transcripts` reads session transcripts; `team_lib.lead_work.tool_calls` pairs
  each `tool_use` with its `tool_result`; `team_lib.lead_phases` splits the Lead's calls
  into phases.
- Each change's `acceptance.md` has a `## Reviews` table with, per checker, the Findings
  and Dismissed columns.
- The work records (`records/team/work-records.csv`) have a `tasks` column (`1.2`, ...).
- The retro material folder (map: retro material) holds each retro's own material.

## Decisions

### D1 Cadence: every 10 changes

The retro trigger becomes "10 or more archived changes not listed in the retros-covered
record". Edit every place that says 8 for the retro or for a KPI window:

- `.claude/skills/team-retro/SKILL.md` (line 14),
- `.claude/skills/change-lifecycle/SKILL.md` (the Rituals row, line 63; section 6, line
  208; not line 64, the whole-spec review's own 8),
- `docs/team/kpis.md` (line 5, the window),
- `docs/team/profile.md` (the `bias` description, "per window of 8 changes"),
- `notebooks/README.md` (line 14, "a column per window of 8 changes"),
- `scripts/team/agent_costs.py` (its `bias` help or docstring, if it names 8) and
  `tests/team/unit/test_agent_costs_bias.py` (the window in its expectations),
- `docs/team/roster.md` and `.claude/skills/effort-estimation/SKILL.md` if either names the
  window or the retro's count (the implementer greps `\b8\b` in each and checks the
  sense).

History stays: the archives, the retro log, the lessons record, the reviews and `qa/LOG.md`.
The Rituals row records the user's choice of 2026-12-09 beside the earlier "(2026-11-29; it
was 4)".

### D2 Window 10

`scripts/team/team_lib/estimate_bias.py`: `WINDOW = 8` becomes `WINDOW = 10`. Every user
follows: the KPI table (`kpis.table`'s `size`), `bias`, the notebook's `WINDOW`. The legend
line of the KPI table, which names the size, follows from the constant. Past windows are
recomputed from the records, so their columns change; no record is edited.

### D3 The KPI record

`docs/team/kpis.md` (the Lead's):

- The KPI table gains a last column `Owner`, header `| Key | KPI | Measure | Unit | Target |
  Grounded on | Owner |`. Owners: `turnaround` and `cost`: Lead; `escapes`:
  code-reviewer, qa-engineer; `qa-pack` and `qa-engineer`: qa-engineer; `lead-share-team`
  and `lead-share-other`: Lead; `overruns`: every agent, for its own runs (written `every
  agent`).
- A new table `## Agent KPIs` follows the time boxes' table, with the header `| Key | KPI |
  Measure | Unit | Target | Roles |`:

| Key | KPI | Measure | Unit | Target | Roles |
|---|---|---|---|---|---|
| findings-kept | Findings kept | the share of a checker's findings not dismissed | % | - | checkers |
| runs-per-group | Runs per task group | the runs of a maker over the task groups it served | runs | - | makers |
| role-overruns | Role overruns | the runs of a role longer than its time box | % | - | every role |
| cost-per-run | Cost per run | the median cost of a role's runs | $ | - | every role |

- "How each is measured" gains four lines:
  - `findings-kept`: from the `## Reviews` table of each window change's `acceptance.md`,
    per checker (the Agent cell's leading role name, its first run of lowercase letters,
    digits and hyphens, so `prompt-auditor round 1` and `solution-architect decide (1
    run)` count for their roles; changed at VERIFY): the Findings column's leading number is its findings, the Dismissed
    column's leading number is those dismissed; a `-` counts as none; kept = (findings -
    dismissed) / findings, none when the checker raised none.
  - `runs-per-group`: from the work records' `tasks` column, a task `1.2` serves group 1; a
    maker's runs of the window divided by the distinct (change, group) pairs it served; a
    run with no task counts in neither. `kpi_measure.Records` gains a last field `work:
    list[Row]` (the work records' rows, default empty), which the `roles` action reads from
    the work records (the existing hidden `--records` option; a second option for the same
    file was dropped at VERIFY). A run is linked to its work row by its run id; a run with no work row counts in neither number.
  - Errors (VERIFY): an Agent KPIs table without one of the four keys:
    `ValueError("<path>: no agent KPI '<key>'")`; a Reviews table without a `Findings` or
    `Dismissed` column: `ValueError("<file>: the Reviews table has no '<column>' column")`;
    a Reviews row with fewer cells than its header: `ValueError("<file>: a Reviews row has
    fewer cells than its header")`; each reaches the user as `cannot read the records for
    the roles: <error>`, exit 3.
  - Roles (changed during BUILD, after a run on the real records misclassified the QA
    engineer as a maker and counted a QA row's dismissed observations): each agent KPI
    applies only to the roles its Roles cell names, comma-separated, or to every role
    when the cell is `every role`; a role it does not name shows `-`. The record names
    the checkers for `findings-kept` and the makers with task groups (test, software and
    devops engineer) for `runs-per-group`. In `findings-kept`, a row's dismissed count is
    taken at most up to its findings. `show` writes `$` as `$0.27` (two decimals) and
    `runs` with one decimal and always plural (`1.8 runs`, `1.0 runs`).
  - `role-overruns`: the percent of a role's runs of the window whose minutes exceed the
    role's time box (the run times, the `other` box for a role with none).
  - `cost-per-run`: the median cost of a role's runs of the window (the cost ledger),
    in dollars.
- Targets `-` for all four; the first cycle's baseline gives proposed targets at the
  grooming after it.

`team_lib.kpi_records` reads the new table, following the KPI table's pattern: new
`AGENT_HEADER = ["Key", "KPI", "Measure", "Unit", "Target", "Roles"]`, `AGENT_KEYS =
("findings-kept", "runs-per-group", "role-overruns", "cost-per-run")`, and `read_agent_kpis(path:
Path) -> list[Target]` (same `Target` and the same refusal messages with `expected 6`
cells; unknown key reason `unknown agent KPI key '<key>'`; no table: `<path>: no agent KPI
table`). `UNITS` gains `$` and `runs`. The reader of the KPI table accepts the 7-cell header
with `Owner`: its cell count becomes 7 (`<k> cells, expected 7`). `Target` gains a last
field `owner: str = ""`, which holds the KPI table's Owner cell and the agent table's
Roles cell as written, so one reader shape serves both tables and the existing
constructions stay valid.

### D4 The per-role KPI script

A new action of the agent costs script:

```
uv run python scripts/team/agent_costs.py roles [--window N]
```

It prints one Markdown table for the newest window (`--window N`: N windows back, 0 the
newest, default 0): the line above the table, `**Newest window, changes <a>-<b>:** <k>
roles with runs.` (`**Window, changes <a>-<b>:** <k> roles with runs.` for an older one;
`1 role with runs.` for one), a blank line, then `| Role | Runs | Findings kept | Runs per
group | Role overruns | Cost per run |` and `|---|---:|---:|---:|---:|---:|` (the number
columns right-aligned, as the KPI table's), one row per role that has a run in the window, in the order of the KPI record's
time-box table (the `boxes` dict) and then, for roles it does not list, alphabetically, with `-` in a
cell where a KPI does not apply to the role (findings-kept for a non-checker, runs-per-group
for a non-maker). A cell is `show(unit, value)` and, with a target, followed by ` ✓` or `**
... ✗**` as `kpis.table` does; a trend shows the value alone. Under the table, after a
blank line, the legend: the marks part, then a space and the tail (changed at VERIFY, the
UX review's rounds 1 and 2). When an agent KPI has a target, the marks part is
`✓ met, ✗ not met, - does not apply to the role (its Roles cell in the KPI record) or no
data; trend: no target yet.`; when none has one, the line above ends `<k> roles with runs;
every KPI is a trend (no target yet).` (`1 role with runs; ...` for one) and the marks part
is the first line below. The tail is the second:

```
`-` does not apply to the role (its Roles cell in the KPI record) or no data.
Rows follow the KPI record's time-box table, then the other roles by name; a role with no run in the window is left out; overruns count against the role's time box, or `other`'s for a role the KPI record does not list.
```

The KPI table's legend (`kpis.table`) ends `...
counted from 1, oldest first; the oldest may hold fewer.` (its F-04). A `--window` beyond the
windows: `roles: no window <n>`, exit 2. A record that cannot be read: `cannot read the
records for the roles: <error>`, exit 3.

Signatures (`scripts/team/team_lib/role_kpis.py`):

```python
def role_measures(records: Records, changes: list[Estimate], boxes: dict[str, int],
                  reviews: dict[str, list[tuple[str, int, int]]]) -> dict[str, dict[str, float | None]]
def role_table(records: Records, targets: list[Target], boxes: dict[str, int],
               reviews: ..., size: int, back: int) -> list[str]
def findings_counts(acceptance_text: str) -> list[tuple[str, int, int]]   # (checker, findings, dismissed)
```

Each module stays under the scripts' 200-line limit: `findings_counts` and the reading of
the acceptance files go in `scripts/team/team_lib/review_counts.py`; the measures and the
table in `role_kpis.py`; the action's wiring in `scripts/team/agent_kpis.py` (or a new
`agent_roles.py` if that passes the limit, as add-team-kpis split its code).

The analytics notebook (`notebooks/team-analytics.ipynb`, the Lead's lane) gains a code
cell in its KPI section: `markdown.Markdown(role_kpis.role_table(...))` with a markdown
cell naming it.

### D5 The trajectory condenser

A new action:

```
uv run python scripts/team/agent_costs.py trajectory RUN_ID [--out FILE]
uv run python scripts/team/agent_costs.py trajectory --session ID --from TIME --to TIME [--out FILE]
```

`RUN_ID` is an agent run of the run records; `--session`, `--from`, `--to` (ISO times with
a zone, as `kpis`) name a stretch of a Lead session. It prints, or writes to `--out`:

1. one line per tool call: `<n> <m> min <tool> <target> <size> <status>[ repeat]`, with `n`
   the call's index from 1, `m` the minutes since the first record of the stretch (`:.1f`),
   `tool` the tool name, `target` a short target (a file path, the first 80 characters of
   a command, a pattern; a newline in it becomes a space), `size` the result's characters,
   `status` `ok` or `error`, and ` repeat` when the same tool with exactly the same input
   (all its parameters) came earlier in the run, so a Grep listing files and then reading
   their content, or a file read in pages, is not a repeat (changed at G2, the user's
   choice); a call with no input is never a repeat; for Grep and Glob the printed target
   is the pattern, then a space and the path when the call names one;
2. between calls, the text blocks of the assistant's lines (never a user line's), one line each, `  > <text>` cut to 200
   characters (with `...` after the cut);
3. a closing summary: `Summary: <n> calls (<tool> <k>, ...), <r> repeats, <e> errors, <m>
   min`.

It reads transcripts through `team_lib.transcripts`, pairing `tool_use` with `tool_result`
as `lead_work.tool_calls` does; the results are paired over the whole file, and only the
lines printed are cut to `start`..`end`, so the last call of a stretch keeps its result's
size and status even when the result came after `end`. An unknown run: `trajectory: no run <id>`, exit 2; a
transcript that is gone: `trajectory: the transcript of <id> is gone`, exit 3; without
`RUN_ID` and without all three of `--session`, `--from`, `--to`: `parser.error("trajectory
needs RUN_ID or --session, --from and --to")`, exit 2. A ledger that cannot be read: `cannot read the ledger: <error>`,
exit 3. An `--out` file that cannot be written: `cannot write
<path>: <error>`, exit 3.

Signature (`scripts/team/team_lib/trajectory.py`): `condense(path: Path, start: datetime |
None = None, end: datetime | None = None) -> list[str]`, over one transcript file (an agent
run's, or a Lead session's cut to the records whose `timestamp` lies from `start` to `end`,
both included); the action finds the file (`transcript_of`, in `team_lib/transcripts.py`, for a run, the
session file for `--session`) and wires it.

### D6 The sampler

A new action `sample --since DATE` (`YYYY-MM-DD`, the retro's window start):

```
uv run python scripts/team/agent_costs.py sample --since DATE
```

It reads only the runs dated DATE or later: the subjects, the picks, the costs and the
changes all come from them, except a retro's own runs (change `retro-` and digits, the name step 6 gives them), which
are never picked. A change here is a run's change name other than `adhoc`, `session` and
a retro's name. (Changed at G2, the user's choice: the transcript reader attributes only
names that start with a lowercase letter or a digit, so a retro's runs are named
`[retro-nn] <role>`, not `[R-nn]`.) It prints, per role that ran in 4 or more
changes since DATE, in the roster's order: `###
<role>` and up to 5 lines `<run-id> <why> <change> <cost> <minutes>`, with `why` one of
`costliest`, `longest`, `overrun`, `median`; the picks are the costliest run (the cost
ledger), the longest run (the run times), each run over its time box, and one run at the
median cost; a run picked for two reasons is listed once with `why` joined by `+`; when
more than 5, the overruns are cut to the longest first. For the Lead: `### lead` and the 3
costliest phase stretches from `lead_phases`: `<session> <from> <to> <change> <phase>
<cost>`. A role under 4 changes is left out; when no role reaches 4, it prints `sample: no role
ran in 4 or more changes since <date>` and still prints `### lead` with its stretches (the
Lead is always a subject), exit 0. Without `--since`: `parser.error("sample needs --since DATE")`, exit 2. A record that cannot be read: `cannot read the records for the sample: <error>`, exit 3.

Signatures (`scripts/team/team_lib/sampler.py`; `Row` is `team_lib.csvfile.Row`):
`subjects(runs: list[Row], since: str, minimum: int = 4) -> list[str]`; `picks(runs:
list[Row], times: list[Row], role: str, boxes: dict[str, int], top: int = 5) ->
list[tuple[str, str]]` (run id, why); `Stretch(session: str, start: datetime, end:
datetime, change: str, phase: str, cost: float | None)`, a frozen dataclass;
`lead_stretches(project: Path, since: str, top: int = 3, *, prices: dict[str, ModelPrice],
rules: Rules) -> list[Stretch]` (the prices as `pricing.load_prices` returns them and
the kind rules as `kinds.kind_rules` returns them, which `measures` loads from `--prices`
and `--profile` too), the costliest
(session, change, phase) stretches of the Lead sessions since `since`, the phases marked as
`measures` marks them (`team_lib.lead_phases`: the G1 and G2 notices), each stretch running
from its first call to its last; a stretch whose cost is unknown sorts last. Today
`lead_phases` keeps only totals per (change, phase) (`PhaseRow`), so the devops engineer
extends it to also record each stretch's session and first and last call times, without
changing `measures`' output.

The retro's Lead runs `sample`, then `trajectory` for each pick, into a scratch folder:
the evidence pack (D8). (Changed at VERIFY: the drafter's guard allows neither action nor
a scratch folder, and commands that write files are the Lead's, `change-lifecycle`,
Starting agents.)

### D7 The agent and its skill

Agent `.claude/agents/performance-reviewer.md`: a checker on opus / high (checkers stay on
the stronger models, roster Guardrails), tools Read, Grep and Glob only (the Lead runs the
scripts, VERIFY; the reviewer reads the pack). Its frontmatter loads
`performance-review`, `findings-format` and `work-record`. It writes nothing and returns
text.

Skill `.claude/skills/performance-review/SKILL.md` (core, no project facts):

- **The evidence pack:** the run and cost records of the subject, its per-agent KPIs and the
  team KPIs it owns (from `roles` and the KPI table), the findings against its work, the
  escapes, and the condensed trajectories (about 5 runs for an agent; 2-3 stretches for the
  Lead, with the `measures` tables).
- **The evaluation:** the KPIs the subject owns against their targets and their trend;
  strengths; weak sides; gaps in its skills; trajectory glitches, each cited by run and
  line: wrong turns, detours, repeated or wasted calls, missed shortcuts.
- **Two modes:** `evaluate` (blind: it has not seen the self-evaluation) and `compare`
  (given the self-evaluation: where the two agree and differ, and its judgement of
  each difference). `compare` continues the `evaluate` run.
- **The proposals:** each a finding in `findings-format`, with its target file (the agent's
  file, a skill, a script, or a new skill) and an estimate (size, cost, time).
- **The self-evaluation brief**, `.claude/skills/performance-review/self-evaluation.md`:
  read by path by every reviewed agent when the Lead starts it in mode `self-evaluation`
  (the same pack, the agent's own words on the same headings; it writes nothing and returns
  text). Kept in its own file so the reviewer's skill does not carry it, and the reviewed
  agents do not load the reviewer's rules (ADR-40, loaders).

Written evals first with `skill-authoring`: `evals.md` in the change folder (3 prompts,
one per kind of file: the skill, the self-evaluation brief, the agent; assertions;
baseline without the skill; results table; what the grading changed). The runs use a cheaper
tier (sonnet) than the writing.

### D8 The retro step

In `team-retro/SKILL.md`, a new step 6 after step 5 (the Lead's share and skills):

1. Pick the subjects: from `sample --since <window start>`, each role with 4 or more
   changes, and the Lead.
2. Build the pack yourself in a scratch folder: `roles` and `roles --window 1`, the KPI
   table, and `trajectory` for each pick; the subject's runs, cost, findings and escapes
   from step 1's figures, and its row of the previous retro-log entry for the window before.
3. Start the reviewer in `evaluate` for each subject, and each subject agent in
   `self-evaluation`, in parallel; each reads the same pack.
4. Continue each reviewer in `compare` with its subject's self-evaluation. Write the Lead's
   own self-evaluation from the pack (the reviewer judges the Lead as for an agent).
5. Triage the proposals by the findings policy (`change-lifecycle`, Findings policy) into
   backlog items with estimates, unplaced until the grooming.
6. Have the drafter write the review record (below).

The old steps 6 (the retro-log entry and commit) and 7 (the grooming) become 7 and 8. Every
citation of them follows (found with `grep -rnE 'team-retro.{0,40}step'`; history is left):

- `.claude/skills/team-retro/SKILL.md`: its own "step 6" in step 1 (the notebook charts),
  and steps 6 and 7 themselves; steps 1 to 5 keep their numbers, so its other "(step N)"
  references hold;
- `.claude/skills/change-lifecycle/agents.md:62` (`team-retro` step 6 becomes 7);
- `.claude/skills/change-lifecycle/groom.md:50, 61` (`team-retro`, step 5: unchanged);
- `.claude/skills/skill-authoring/SKILL.md:29` (step 5: unchanged);
- `.claude/skills/effort-estimation/SKILL.md:45` (step 2: unchanged);
- `docs/team/profile.md` (step 2: unchanged), `notebooks/README.md:43` (step 1: unchanged);
- the retro-log entry's list of what step 6 commits moves to step 7; the entry gains a
  line for the review record.

The implementer greps again for `step 6` and `step 7` near `team-retro` before finishing.

**The review record:** one file per cycle, `records/team/retro/R-nn/performance-review.md`
(map: retro material, beside each retro's other material: a core skill names the key, so
no new map key or placeholder folder is needed; moved there during BUILD from
`docs/reviews/performance/`), written by the Lead from a drafter's draft (the folder lies
outside the drafter's lane), with
`# Performance review R-nn (<date>)` and, per subject, a section `## <subject>` holding
`### Evidence`, `### Evaluation`, `### Self-evaluation`, `### Judgement` and `### Proposals`
(each proposal one list line naming its backlog ID; a subject with no accepted proposal
has the single line `- none (<why>)`, since an evaluation without proposals is a valid
result, D7). A records test checks its sections: every `##` section has the five `###`
headings in this order, each non-empty, no other heading, and under `### Proposals` a line
naming a `B-nn` or the `- none (...)` line (changed at VERIFY: the record refused a subject
without proposals); the title's R-nn names its folder.

### D9 Team records

- `docs/team/roster.md`: a role row for `performance-reviewer`, a Skills row for
  `performance-review`, a RASI column for the reviewer and a "Performance review" activity
  row, a Tiers row (opus / high).
- `STRUCTURE.md`: the agent in the agents entry, the review record in the retro material entry,
  each new module, test and fixture.
- `docs/team/profile.md`: the agent costs script's Scripts line gains `roles`,
  `trajectory` and `sample`, and the window of 10.
- `README.md`: only if it lists the team's agents (the implementer checks).
- The new agent and skill are part of the team core (map: team core), so `copy_core`
  carries them: check whether its list names agents and skills one by one or by folder;
  edit it and its test only if it lists them.

## Test strategy

- Unit only: team tooling, no behavior or end-to-end layer (as add-team-kpis).
- `tests/team/unit/test_agent_costs_bias.py`: the window is 10 (a record of 12 changes
  gives a window of 10 and one of 2).
- `tests/team/unit/test_kpi_records.py`: `read_agent_kpis` (rows, `-`, each refusal, no
  table), the Owner column (7 cells; a 6-cell row refused).
- `tests/team/unit/test_kpis.py`: the table's window heading and legend at 10.
- `tests/team/unit/test_role_kpis.py`: `findings_counts` on a sample `## Reviews` table (a
  `-` counts none, `2 (1 minor)` counts 2); each measure on rows built in the test; the
  table's exact lines; `-` for a non-applicable cell; the `--window` error.
- `tests/team/unit/test_trajectory.py`: a transcript built with the helpers: one line per
  call, the minutes, the 80-character target, the `repeat` mark, an error result, a text
  block cut at 200, the summary; the stretch by `--from` and `--to`; the three errors.
- `tests/team/unit/test_sample.py`: `subjects` at 3 and 4 changes, each `why`, a double
  pick joined by `+`, the cap of 5, the Lead's 3 stretches, the empty line.
- `tests/team/unit/test_agent_costs.py`: the three actions' options and errors.
- `tests/records/unit/test_performance_review_records.py`: a records test, self-contained
  like the other records tests (a test in `tests/team/` reads no file outside it and
  `tmp_path`, `.claude/rules/testing.md`): `review_problems(text: str) -> list[str]` defined
  in the module, on sample records (good, and one breaking sample per rule); the real records (`records/team/retro/*/performance-review.md`, none yet) pass when
  it is empty or absent (no placeholder file: the folder appears with the first record at
  the first cycle). The test passes on creation by design: the Lead proves it can fail with
  one mutation of the fixture (`mutation-spot-check`), and the red task takes it as
  `--passing` beside group 2's failing tests.
- Tools: ruff (`--no-cache`), mypy strict on `scripts/`, 100% branch coverage of `scripts/`
  (ADR-18). No new dependency.
- Skills and the agent: the evals (`evals.md`), then the prompt audit.

## Package tree

```
.claude/
  agents/performance-reviewer.md          (new, the Lead's; D7)
  skills/performance-review/SKILL.md      (new, D7)
  skills/performance-review/self-evaluation.md   (new, D7)
records/team/retro/R-nn/performance-review.md   (from the first cycle; D8)
scripts/team/
  agent_costs.py                          the actions roles, trajectory, sample (D4-D6)
  agent_kpis.py                           the roles action (D4)
  agent_trace.py                          (new) the trajectory and sample actions (D5, D6)
  agent_report.py                         (new) report and work, moved out of agent_costs.py (size)
  agent_args.py                           the new actions' options and their usage errors
  team_lib/
    estimate_bias.py                      WINDOW = 10 (D2)
    kpi_records.py                        Owner column, read_agent_kpis (D3)
    review_counts.py                      (new, D4: findings_counts)
    role_kpis.py                          (new, D4: role_measures, role_table)
    trajectory.py                         (new, D5: condense)
    sampler.py                            (new, D6: subjects, picks, Stretch, lead_stretches)
    transcripts.py                        transcript_of, moved from agent_costs.py (corrected during apply)
    run_content.py                        (new) Found and WRITE_TOOLS, out of transcripts.py (size)
    stretches.py                          (new) Stretch and extend, out of lead_phases.py (size)
    lead_phases.py                        each stretch's session and times (D6)
    lead_measures.py                      read_window made public, for sampler
    kpi_measure.py                        Records.work; show's $ and runs (D3)
tests/team/unit/
  test_role_kpis.py  test_trajectory.py  test_sample.py  test_agent_costs_trajectory.py   (new)
tests/records/unit/test_performance_review_records.py   (new)
tests/team/fixtures/team-records/         kpis.md gains Owner and Agent KPIs; a sample acceptance.md
```

New abstractions and their second use: `condense` is used by `trajectory` for agent runs
and for Lead stretches; `role_table` by `roles` and the notebook; `team_lib` imports only
the standard library and itself.

## Estimate

- Counts: 3 task groups and a Lead group (4), maker runs 4 (two test-engineer, two
  devops-engineer), about 32 files (9 scripts, 9 tests and fixtures, 14 skills, agent,
  records and notebook), no scenario, about 12 new public names, reviewers: code, prompt
  audit, QA pack, architecture if `TRIGGER`; the skill's evals (baseline and with-skill
  runs on sonnet); no decision draft; no risk rated high.
- Size: large (4 groups, more than 20 files).
- Kind: `other`. The maker lanes (the scripts under `scripts/team/` and their tests) hold
  slightly more of the files than the Lead's lane, and a tie is `other` anyway.
- Comparables: add-devops-engineer (a new agent, 3 groups, 47 files: $26.06, 34 min),
  add-team-kpis (the KPI scripts, 3 groups, 51 files: $28.16, 90 min), notebook-analytics
  (4 groups, 70 files: $36.72, 95 min). Cost $26-37, widened by about $5 for the evals'
  runs: $26-42; time 34-95 min, widened by 15 for the evals: 34-110 min.
- Correction (the estimates record's line, set by calibrate-estimates): cost x0.66, time
  x0.50.
- Range: **$17-28, 15-55 min** from G1 to G2.
- Each review cycle then costs its own runs at every retro: about $15-35 by the interview's
  figures (a reviewer run on opus / high per subject, one self-evaluation per agent), to be
  measured at the first cycle.

## Risks

- RK-50 (new, outlives the change): the review's cost per retro and the proposals it
  raises grow the harness faster than the product. Likelihood medium, impact medium.
  Mitigation: only agents with 4 or more changes, a sample of at most 5 runs, retros every
  10 changes; the first cycle measures the cost, and its proposals go through the
  grooming, whose harness budget applies (L-46). Owner: Lead. Review: at the first cycle.
- RK-51 (new, outlives the change): a review record in the public repository quotes
  private text from a session transcript (a path, a task the user typed, a personal
  detail). Likelihood low, impact medium. Mitigation: the packs stay in the session
  scratchpad; the skill tells the reviewer to cite runs and call numbers and to quote no
  transcript text beyond tool names and repository paths; the prompt audit checks that
  rule. Owner: Lead. Review: at the first cycle's record.
- This change: the condenser reads Claude Code's internal transcript format, which may
  change without notice (as the harvest already does). Low / low: its tests pin the
  format read, and a change shows as a failed `trajectory`, not a wrong figure.
- This change: windows of 10 recompute the past KPI columns and the `bias` output, so R-12
  compares with R-11's figures across a different window. Low / low: the retro log keeps
  R-11's table as it was.
