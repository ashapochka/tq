# Acceptance: add-team-kpis

## Outcome

The team now measures itself against targets. `docs/team/kpis.md` holds seven KPIs, each
with its measure, unit, target and what it is grounded on: turnaround (QS-09), cost per
change (QS-10), escaped defects, QA pack time and QA engineer time (QS-11), the Lead's
share of cost (a trend until B-125 sets a target), and time-box overruns (L-40). It also
holds each role's time box, which the lifecycle now reads from there. A target or a box
changes in that file, not in code.

- The analytics notebook opens with a KPI section, rendered as a table in Jupyter Lab: a
  line summing up the newest window, one column per window of 8 changes (oldest first,
  the newest marked), each cell the value with ✓ met or a bold ✗ not met, and a legend.
  Below it, three outlier tables (agent runs, tests, QA scenarios at 3× their median or
  more, with readable test names and the QA scenarios' titles), which each retro reviews
  and places one or two fixes for (B-124). Their look was reviewed by the UX reviewer
  after your first look at G2.
- Every acceptance report from now on shows its change's KPI lines, printed by
  `agent_costs.py kpis` through the `report` task (`--g1`). This report's are under Team
  cost.
- From D-14 on, each defect says which change it got past (`escaped`), and the harvest
  copies the defect log into `docs/team/defects.csv` for the KPIs.
- The time records now see through the `rtk` command wrapper, and the `qa-end` pack has
  its own kind (`qa pack`), so the QA pack KPI reads the pack's time alone.

## Demo

The notebook's KPI section on the real records, as Jupyter Lab renders it (its Markdown;
run by `scripts/run_notebooks.py`, served by Jupyter Lab for your look):

```
**Newest window, changes 34-41:** 3 met, 2 not met (QA pack time, QA engineer time), 1 without data, 1 trend.

| KPI | Target | 1 (1 change) | 2-9 | 10-17 | 18-25 | 26-33 | 34-41 (newest) |
|---|---|---:|---:|---:|---:|---:|---:|
| Turnaround | ≥ 80% | - | - | 88% ✓ | **75% ✗** | **62% ✗** | 100% ✓ |
| Cost per change | ≥ 90% | - | - | **88% ✗** | **88% ✗** | 100% ✓ | 100% ✓ |
| Escaped defects | 0 defects | - | - | - | - | - | - |
| QA pack time | ≤ 150 s | - | - | - | 34 s ✓ | **543 s ✗** | **174 s ✗** |
| QA engineer time | ≤ 20 min | - | 4.6 min ✓ | 11.9 min ✓ | **23.8 min ✗** | **109.2 min ✗** | **63.9 min ✗** |
| Lead's share of cost | trend | 0% | 68% | 72% | 70% | 69% | 70% |
| Time-box overruns | ≤ 10% | 0% ✓ | 0% ✓ | 6% ✓ | 3% ✓ | 2% ✓ | 1% ✓ |

✓ met, ✗ not met, - no data; trend: no target yet. Each column is a window of 8 changes of the estimates record, counted from 1, oldest first.
```

Its outlier tables name, among others, the 63.9-minute QA engineer run of
split-due-expressions, the notebook-runner kernel tests (8.60 s, 5.64 s) and the lock e2e
tests (5.18 s, 4.10 s), and the real-clock QA scenarios QA-127 (75.52 s) and QA-153
(65.38 s): the outliers B-124 asked the retros to work down. Escaped defects read `-` until
the first defect from D-14 on carries the field.

`agent_costs.py kpis` refuses a G1 after G2 (no product command was run; the KPI command
reads only the team's records):

```
$ uv run python scripts/agent_costs.py kpis --change x --run y --g1 2026-12-03T23:00Z
kpis: G1 2026-12-03T23:00:00+00:00 is after G2 2026-12-03T14:13:14.357924+00:00
$ echo $?
2
```

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.50ms
ok    ruff check              0.2s  All checks passed!
ok    ruff format --check     0.1s  795 files already formatted
ok    mypy                    0.4s  Success: no issues found in 142 source files
ok    pytest --cov           39.8s  4888 passed in 38.78s | TOTAL 6251 0 1534 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

QA: the scripted pass (`qa-start --change`) selected smoke only, 3 of 3 passed; the QA
engineer (haiku, 0.6 min) logged run R-43 with no defect and no scenario (no `tq` behavior
changed). The pack: `qa-end` 205 of 205 passed in 123 s; the three `fixes` passes 205 of 205
in 123 s, 119 s and 127 s; `--check-defects` 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 11 (3 major, 8 minor) | 11 | 0 | 0 | 0 |
| prompt-auditor (3 runs) | opus / high | 11 (1 major, 10 minor) | 11 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 13 (2 major, 11 minor) | 13 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 2 observations (doc wording) | 2 | 0 | 0 | 0 |
| test-engineer (8 runs) | sonnet / low | 2 spec-doubts (minor) | 0 | 0 | 0 | 2 |
| devops-engineer (7 runs) | sonnet / medium | 1 test-dispute (major), 1 gap | 2 | 0 | 0 | 0 |
| Lead | opus / high | 3 (minor) | 2 | 1 | 0 | 0 |
| You, at G2 | - | 3 (the notebook) | 3 | 0 | 0 | 0 |

No architecture review: the candidates script printed no TRIGGER. No UX review of `tq`'s
text: the diff touches none of its text paths. The notebook's UX review ran after your look
at G2 (L-60).

## Findings

Round 1:
- code-reviewer F-01 correctness | major: the test outliers were always `none`, the real
  record's median being 0 (most tests time at `0.000`). Fixed: the median of the values
  above 0, shared by the outliers and the headings (also the Lead's F-L1, from the first
  real notebook run).
- code-reviewer F-02 correctness | major: an `escaped` written as the dated archive name
  passed the check but was never counted. Fixed: the harvest strips the date;
  `qa/README.md` says "the change's name without its date".
- code-reviewer F-03 test-weakness | major: the default-G1 role filter was untested.
  Fixed: an earlier spec-reviewer row; the mutation (drop the filter) now fails, run by the
  Lead.
- code-reviewer F-04 error-path | minor: a malformed `start` gave a traceback; a G1 after
  G2 gave a negative "met". Fixed: exit 3 and a usage error.
- code-reviewer F-05 contract-drift | minor: windows before the field read `0 defects met`.
  Fixed: `-` until a defect carries `escaped`; the notebook and the record say so.
- code-reviewer F-06 readability | minor: `1 defects`, `of 1 runs`. Fixed.
- code-reviewer F-07 test-weakness | minor: the tie-by-label rule untested. Fixed; the
  mutation now fails, run by the Lead.
- code-reviewer F-08 rule-violation | minor: `agent_kpis.py` reached past `team_lib.kpis`.
  Fixed.
- code-reviewer F-09 docs-sync | minor: tasks, proposal and profile missed the split
  modules and `--g2`. Fixed.
- code-reviewer, seen in passing: QS-11 allows 290 s with the slow set. Fixed: noted in the
  KPI record's measure notes.
- prompt-auditor F-01 unfollowable-step | major: the retro's commit step left out the KPI
  record. Fixed. F-02 to F-05 | minor (the fast lane's `--g1`, the newest column, L-40's
  applied-in lines, QA leaves `escaped` out): fixed. Seen in passing (no test of the real
  record): a test added.
- qa-engineer observations (QA leaving `escaped` out, an overlong line): fixed with the
  prompt audit's F-05.
- devops-engineer F-01 test-dispute | major: `test_outliers_are_at_most_top` assumed a
  low median against D4. Returned to the test engineer, who fixed its input (the test
  departed from the design, not the design from intent).
- devops-engineer gap: the outlier heading showed the median of all values. Fixed (one
  test, one code run).

Round 2 (minor only, fixed with no third review; each test fix proven by a mutation):
- code-reviewer F-01 contract-drift | minor (and the Lead's F-L2): a G1 after a defaulted G2
  slipped past. Fixed: the resolved times are compared, `kpis: G1 ... is after G2 ...`,
  exit 2.
- code-reviewer F-02 test-weakness | minor: G1 equal to G2 untested. Fixed; the mutation
  (`>` to `>=`) fails the new test, run by the Lead.
- prompt-auditor F-01 ambiguous-instruction | minor: the profile did not say what `--g2`
  takes. Fixed.
- Lead F-L3 correctness | minor: a Lead command wrapped in `rtk bypass` or `rtk` got no
  kind in the time records, so most of this session's gate, QA and check runs went
  unrecorded (the QA pack line first read "no qa-end pass"). Fixed in every kind rule;
  the re-harvest re-kinded the session's calls.

After your look at G2 (the KPI table showed as raw Markdown, the outliers as uneven text,
and the notebook was answered with pasted output instead of a link):
- You: show a notebook as a running Jupyter Lab link (L-59): served with `uv run --with
  jupyterlab` (no change to the lock), checked in the server's kernel, recorded in
  `CLAUDE.md` and the notebooks' README. Jupyter Lab, on your open, saved the notebook's
  metadata and left a checkpoints folder: the run restored the file, and the server now
  keeps its checkpoints in the scratchpad.
- You: review a notebook's look with the UX reviewer (L-60): the VERIFY step and the UX
  reviewer's brief now cover notebooks. Its findings:
  - ux-reviewer F-01, F-02 output-shape | major: the KPI table and the outliers printed as
    raw text. Fixed: `team_lib.markdown.Markdown` renders both as Markdown; the outliers
    are three tables (agent runs, tests, QA scenarios).
  - ux-reviewer F-03 to F-09 | minor: QA titles and areas, readable test names and files,
    ✓ and a bold ✗, `≥`/`≤` targets, a summary of the newest window, the stub window's
    heading, a link to the suite-time bars, `≤ 20 min` and `0 defects` (also in G2's KPI
    lines). Fixed.
  - ux-reviewer rerun F-01 to F-04 | minor: the copy wording, the captions' bold and
    period, the intro's "at most 5", the areas joined by commas. Fixed, with no third
    review.
- prompt-auditor (third run, on the late instruction edits) F-01 to F-05 | minor: the UX
  reviewer's brief for a notebook, "the notebook rules" undefined, the `CLAUDE.md` line's
  check and link, serving in the background, the notebooks path named in a core skill.
  Fixed (the UX reviewer's agent file and the profile's text paths now name notebook
  reviews).

Dismissed:
- test-engineer F-01 and F-02 spec-doubt | minor: both readings were what the design says
  (the `-` median keeps its unit; the Lead's share line with a target). Confirmed as
  written.

Backlog:
- Lead: B-126, a notebook-runner test that failed once on a stray separator line and passed
  on the rerun (notebook-analytics' test, untouched here; small, $2-5).

Process:
- The first test-engineer time box was started at 20 minutes, not 10; stopped and
  restarted at 10 within a minute. Minor process finding, no overrun.
- The Lead forgot to place B-126 in the plan, and a devops gate run failed on it. Minor
  process finding, fixed.
- No UX review of the notebook ran before G2 (L-60), and the notebook was shown as pasted
  output (L-59): process findings from your look, both now in the procedure.
- Every run stayed within its time box (0 of 23 over).
- The watchdog ran for every unattended stretch; no notice failed (interview, G1 and G2 sent).
- Reinstalls: none.

## Maker edits to watched paths

Changed (`git diff --stat HEAD`, watched paths): `scripts/agent_costs.py` (+43 -33),
`scripts/flow.py` (the `report` task's `--g1` and its `change KPIs` step, read by the
Lead as ADR-31 rule 5 asks), `scripts/team_lib/harvest.py` (the defects record),
`scripts/team_lib/kinds.py` (`qa pack`, the `rtk` wrapper), `scripts/team_lib/time_analysis.py`
(the QA group), `tests/unit/test_flow.py`, `tests/unit/test_notebooks.py`,
`tests/unit/test_qa_files.py` (the `escaped` check). New: `scripts/team_lib/kpi_lines.py`,
`kpi_measure.py`, `kpi_outliers.py`, `kpi_records.py`, `kpis.py`; and
`markdown.py`; and `scripts/agent_args.py`, `scripts/agent_kpis.py`, which this report adds to the watched
paths (they are `agent_costs.py`'s, split for size). No gate test was loosened.

## Decisions for you

- **RK-31** (new in the register at PROPOSE): KPIs computed from approximate records
  could steer a retro wrong; medium/low; mitigation: the KPI record states each measure's
  approximation, and the retro reads a KPI not met against the acceptance reports first.
  I recommend accepting it as written: "accept" keeps it open in the register.

No proposed ADR. No other decision.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 4,084,687 | 2.58 | 1.29 |
| devops-engineer | claude-sonnet-5-5 | medium | 7 | 6,223,328 | 2.08 | 0.30 |
| prompt-auditor | claude-opus-5-5 | high | 3 | 2,025,890 | 1.95 | 0.65 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 262,348 | 0.01 | 0.01 |
| test-engineer | claude-sonnet-5-5 | low | 8 | 5,777,444 | 2.41 | 0.30 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 338,681 | 0.79 | 0.40 |

- **Agents:** $9.81 over 23 runs, each with a work record.
- **Lead session:** $18.34, covering PROPOSE and everything since. Its first call held
  45,989 tokens of context.

The change's KPIs (the `report` task's `change KPIs` step, `--g1 2026-12-03T13:25Z`):

```
KPIs of add-team-kpis (targets: docs/team/kpis.md)
- Turnaround: 90 min from G1, estimate 45-95: met
- Cost per change: $28.16 (agents $9.81, Lead session $18.34), estimate $18-34: met
- Escaped defects: counted at retros, once found
- QA pack time: 124 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.6 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 65% (trend)
- Time-box overruns: 0%, 0 of 23 runs: met (≤ 10%)
```

Estimate against actuals:
- **Size:** large, as estimated: 3 task groups (the third from your look at G2), about
  40 files.
- **Cost:** $28.16, inside $18-34. The first G2 stood at $20.05; the notebook's
  presentation round added $8.11.
- **Time:** 90 minutes from G1 (13:25 UTC) to this report (14:54 UTC), inside 45-95; the
  first G2 came at 47 minutes.

## Tier changes

None.

Reply "accept", or say what to change.
