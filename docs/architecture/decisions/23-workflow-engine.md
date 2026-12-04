# ADR-23 The workflow's scripted steps run as named tasks in one repository script; the Lead still starts the agents
- status: accepted
- date: 2026-11-28
- origin: choose-workflow-engine

## Context

- **The question.** Which local engine, if any, should run the repository's gates and the
  lifecycle's scripted steps, so that the Lead (the coordinator) makes fewer calls per
  change? It is judged at two levels: level 1 runs the scripted steps only; level 2 also
  starts agents headlessly and chains a lifecycle phase. The user chose to compare both
  levels and to stay local, with no remote CI (the PROPOSE interview of
  choose-workflow-engine). B-66 records the request: "minimalistic, proferably installed as
  a project dependency, easily configured, started and controlled by you (ai)".
- **Why now.** At retro R-04 the Lead was about 68% of the team's cost ($47.36 of $69.84 over
  four changes, $11.84 per change), with 92 to 177 calls per change and a median call of
  150,000 to 240,000 tokens; "the next lever is fewer Lead calls per change"
  (`docs/team/retro-log.md`, R-04).
- **The Lead's scripted calls, counted.** In the transcripts of the four Lead sessions of
  R-04, the Bash calls that ran a repository script or a test were 25 of 59 (use-sqlite-error-
  codes), 50 of 99 (fix-lead-commands), 37 of 97 (improve-review-tooling) and 56 of 122
  (close-qa-runner-gaps): about 30% of all Lead calls. Of the 168 in all: 56 fingerprint
  runs, 62 test runs (red runs and checks), 34 gate runs, 29 QA runner runs, 24 cost-script
  runs, 21 review diffs and 10 architecture-candidate runs (one call may run several). The
  stack evaluator had estimated about 20 to 25 per change from the lifecycle text; the count
  is about twice that.
- **Facts from the repository.** The scripts already report in a machine-readable way:
  `run_gates.py` prints one line per gate and a total, with exit 0, 1 or 2;
  `lane_fingerprint.py` exits 0, 1 or 2; `review_diff.py` prints `wrote <out>: <n> files, +a
  -d`; `agent_costs.py` has documented exit codes. A new file in `scripts/` is in the software
  engineer's write lane unless `PROTECTED_SCRIPTS` lists it (`scripts/guard_makers.py`).
  Harvest counts every subagent transcript as an agent run, attributed to a change by its
  `[change]` description prefix (otherwise `adhoc`); a top-level session transcript counts
  as a Lead session (`scripts/team_lib/transcripts.py`).
- **External facts** (the stack evaluator's sources, fetched 2026-11-28):
  - `claude -p` exits non-zero on failure; `--output-format json` returns `result`,
    `session_id` and `total_cost_usd`; `--agent <name>` runs the session as that subagent,
    and its frontmatter hooks fire in that mode (one source: the subagents page); a `-p` run
    denies a call that needs approval instead of asking (one source: the headless page).
  - Claude Code dynamic workflows are JavaScript scripts with no shell access of their own
    and no input during a run (one source: the workflows page).
  - poethepoet 0.49.0 (MIT, configured in `pyproject.toml`, depends on `pyyaml`); a sequence
    stops at the first failing subtask (one source: its docs). rust-just 1.59.0, go-task-bin
    3.54.0 (a third-party repackaging), doit 0.37.0, taskipy 1.14.1 (last release 26 Nov
    2024), claude-agent-sdk 0.2.189 (no named-agent option in its Python reference).
  - Not verified: whether an agent's `effort` and `skills` apply under `--agent`; whether a
    workflow agent runs its agent's hooks; invoke and nox were not researched.
- **Drivers and weights** (the evaluator's judgment): minimal and readable for the reviewer
  (3), Lead calls saved per change (3), level 2's guarantees: the maker lanes, the Lead's red
  confirmation and the two user gates (3, level 2 only), AI-controlled with machine-readable
  results (2), runs the existing scripts unchanged (2), configured in a file readable in a
  diff (1). A development dependency or a repository script, never a runtime dependency
  (ADR-01), and local under WSL are pass or fail.

## Decision

1. **Level 1 is adopted through no engine.** One standard-library script in `scripts/` runs
   named step sequences: a table of steps, each a list of argument vectors calling the
   existing scripts unchanged. It prints one line per step (status, time, a short summary)
   and a total, the report format `run_gates.py` already uses, and stops with a non-zero
   exit at the first step whose result is not the expected one. A step can expect failure:
   the red run passes only when every red test id fails, and it prints each id with its
   failure line, not one summary, so that the Lead can compare each failure with its stated
   reason (ADR-19). A changed fingerprint, or a red id that passes, stops the sequence.
2. **The step names follow the lifecycle**, for example a step after a red run (check the
   test lane, run the red test ids expecting each to fail, save the code lane), a step after
   a green run (check the code lane, run the gates), the VERIFY preparation (review diff and architecture
   candidates), the QA runner's pass and defect check, and the G2 report (harvest, reports,
   work records, watched paths). The adoption change fixes the names and the exact output
   in its design.
3. **The script is a guard script:** it is added to `PROTECTED_SCRIPTS` and the profile's
   guard list, so the software engineer cannot edit the sequence that checks its own lane.
4. **The Lead still starts every agent through the Agent tool. Level 2 is not adopted
   now.** The Lead still confirms red itself and reads each fingerprint result, and G1 and
   G2 are unchanged (ADR-15, ADR-19).
5. This record changes no lifecycle rule, guard or tier; adoption is its own change.

What would change it: poethepoet instead of the script if configuration in a file is
preferred over Python code (the driver "configured in a file readable in a diff" weighted
above "minimal and readable for the reviewer"); level 2 if, after level 1, BUILD still takes
more Lead calls per task group than level 1's floor of four (two agent starts and two steps)
and a spike confirms hooks, effort and skills under `claude -p --agent` and a harvest that
attributes headless sessions.

## Options considered

Level 1 (scripted steps only); each driver scored 0 to 3 and weighted as in Context.

| Option | Weighted score | Why not chosen, or why chosen |
|---|---|---|
| Keep: the Lead runs each script | 20 | Nothing to learn, but no call saved |
| **No engine: one standard-library script in `scripts/`** | **29** | Chosen: Python the reviewer already reads; the steps match the lifecycle with their arguments and stop on a changed fingerprint; held to mypy strict, 100% branch coverage and 200 lines |
| poethepoet (`[tool.poe.tasks]`) | 25 | A small TOML configuration and sequences that stop on failure, but no per-step summary of its own and arguments reach a sequence only through `$POE_EXTRA_ARGS`; a dependency plus `pyyaml` |
| just (rust-just wheel) | 22 | A language of its own with shell-quoting rules; exit status only |
| go-task (go-task-bin) | 22 | YAML with templated variables, more than needed; a third-party repackaging |
| doit | 21 | A task graph and up-to-date checks this workflow does not need; its JSON reporter's fields are undocumented |
| taskipy | 20 | No release since 26 Nov 2024; shell-string sequences |
| Claude Code dynamic workflows | 12 | The script cannot run commands, so every scripted step would cost an agent run |

Screened out: GNU make (a system package, not uv-managed), Prefect, Dagster and Airflow
(services, heavy), remote CI (out of scope).

Level 2 (also starting agents), with the guarantees driver added.

| Option | Weighted score | Why not chosen |
|---|---|---|
| Keep: the Lead starts agents with the Agent tool | 29 | Chosen for now: every guarantee holds by design |
| The script plus `claude -p --agent <maker> --output-format json`, stopping at red | 35 | Highest, but its lead comes from calls saved, about 4 to 6 more per change than level 1 (about $0.25 to $0.6); harvest would count headless sessions as Lead sessions, permission prompts become denials, and the hooks under `--agent` rest on one source |
| poethepoet or just running `claude -p` | 27 | Branching on a JSON result needs a script anyway |
| A dynamic workflow per phase | 23 | The fingerprint check and red run would be done by agents, not by a script with an exit status; hooks under a workflow agent unverified |
| A Python Agent SDK script | 26 | A large dependency tree and no named-agent option, so the lanes would be defined a second time |

## Consequences

- **Easier:** fewer Lead calls per change. The evaluator estimated 9 to 14 from the lifecycle
  text; with the counted 25 to 56 scripted calls per change, fusing them into one step per
  lifecycle point could save about 12 to 28 calls, about $0.7 to $2.7 per change at $0.057
  to $0.098 per Lead call (an estimate; the adoption change measures it). One place lists the
  order of the scripted steps, so the lifecycle can name tasks instead of command lines. No
  new dependency; ADR-01 is untouched.
- **Harder:** a new script to keep at 100% branch coverage, mypy strict and 200 lines, with
  its subprocess calls stubbed in tests. The lifecycle skill, the QA command and the
  profile's Scripts section change with it, which needs a prompt audit. The Lead may need an
  allow rule for the new command, a settings change only the user can ask for (`CLAUDE.md`).
- **Must change in the adoption change:** `PROTECTED_SCRIPTS` and the profile's guard list
  (with `tests/tooling/unit/test_maker_lanes.py`, which pins the profile's list to
  `PROTECTED_SCRIPTS`, and `tests/tooling/unit/test_guard_makers.py`), the profile's Scripts section,
  the BUILD, VERIFY, G2 and CLOSE steps of `change-lifecycle` and `.claude/commands/qa.md`.
  Under ADR-17 the script is adapter: the core skill names its tasks only through the
  profile. Its sequences also run core team tooling (`scripts/agent_costs.py`), so the
  adoption change says which side a sequence that mixes both belongs to.
- **Deferred, level 2:** comes back when, after level 1, a retro shows BUILD still above level
  1's floor of four Lead calls per task group. Before it is adopted, a later record settles harvest's
  attribution of headless sessions, the risk of a maker running outside the Lead's view, and
  how the Lead's red confirmation (ADR-19) and the run time boxes (L-40) carry over, after a
  spike: `claude -p --agent test-engineer --output-format json --max-budget-usd 1` on a
  throwaway branch and data directory, on a trivial task that also tries one write outside
  its lane.
- **Rule 3 amended by ADR-31 (add-devops-engineer, 2026-12-02):** the workflow scripts are
  check scripts in the devops engineer's lane, watched at G2; the software engineer still
  cannot edit them, since the code lane's fingerprint covers all of `scripts/`.
- **Level 2 decided in ADR-35 (decide-engine-level-2, 2026-12-04):** it stays
  deferred; ADR-35 records the spike, declines a Claude Code workflow per task group, and
  sets the conditions and the comeback for `claude -p --agent`.
