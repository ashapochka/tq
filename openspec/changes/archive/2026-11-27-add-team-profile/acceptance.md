# Acceptance: add-team-profile

## Outcome

- **The team is reusable.** The five agents and the nine skills name no project fact, so they can be copied unchanged to another OpenSpec + Claude Code project. Moving it means rewriting only the adapter: the profile, the commands, `CLAUDE.md`, the rules and the specs (ADR-17).
- **One profile.** `docs/team/profile.md` holds every project fact the team needs: product, safe running, gates, paths, scripts and test layers. A test checks that each path and script it names exists.
- **Shared procedures.** Eight new skills hold them: findings format, spec writing, red-green testing, mutation checks, the review checklist, exploratory testing, architecture decisions and docs sync. Agents load them through `skills:`.
- **One findings shape.** Every reviewer reports in it, with QA's crash, wrong and rough mapped to blocker, major and minor, so the acceptance report needs no conversion.
- Nothing in `tq` changed.

## Demo

The generic QA engineer ran a full QA session from the profile alone (run R-04):

- it named its runner, files and black-box rule;
- it ran the pack: 54 scenarios, 50 passed, 4 known, 0 failed;
- it explored combined storage failures and added QA-053 and QA-054;
- it reported "no contradictions" in its instructions.

The rewritten code reviewer produced its report in the new findings format without any conversion.

## Gates

- `ruff check` / `ruff format --check` (`--no-cache`): clean.
- `mypy`: no issues in 28 source files.
- `pytest --cov`: **1401 passed**, 0 failed; branch coverage **100.00%**.
- `check_traceability.py`: OK. `openspec validate --all --strict`: 8 passed.
- Architecture structural trigger: none (nothing changed under `src`).
- QA: scripted 3 of 3; full pack 54 scenarios, 50 passed, 4 known, 0 failed; defects 4 open, 0 blocking.
- Mutations: 5 proposed by the code review. 4 were caught after the fixes. The fifth survived for a different reason than predicted, so its sample was tightened; it is now caught. 0 survive.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect `decide` ADR-17 | opus / medium | draft + 5 gaps | 5 | 0 | 0 | 0 |
| prompt audit (general-purpose stand-in, per ADR-13) | opus / medium | 14 + 14 flags | 14 + 6 flags | 0 | 0 | 8 flags (agreeing duplicates, judgment calls) |
| code-reviewer (generic, first run) | opus / high | 11 + 2 seen in passing | 12 | 0 | 0 | 1 |
| qa-engineer (generic, smoke) | sonnet / high | 0 defects, 5 clarity notes | 0 | 2 (into B-20) | 0 | 3 |

## Findings

**Architect (ADR-17 draft).** Five gaps in the proposal were settled:

- the QA hook names an adapter script, so `hooks:` is exempt;
- team tooling is core;
- the profile gets the source and test paths;
- the findings format keeps blocker, major and minor, with the QA mapping;
- the project-term test fails when the term set is empty.

**Prompt audit, auto-fixed:**

- platform facts and adapter paths are gone from the stack evaluator;
- the profile now names the decision format, the spec-authoring rules and the architecture tests, and the core points at them;
- the QA engineer uses the project's own charters again;
- QA's findings fields are adapted to black-box testing;
- "always include keeping the current choice" is reconciled with "No alternatives were recorded.";
- docs-sync now speaks to reviewers as well as makers;
- the defect-ID pointer goes to the QA format;
- the profile is read at the start of every change;
- backlog paths are gone from the core;
- the mutation cleanup covers scripts;
- the "label a hypothesis" rule is restored;
- "the human reviewer" is clarified;
- project ADR numbers and history are gone from the core;
- "six agents" corrected to five.

**Prompt audit, dismissed flags:** agreeing duplicates the guide says to leave, the `uv run` in the cost commands (core tooling), the gates repeated in the profile (they agree), and the profile's imperative safety lines (they match the agents).

**Code review, auto-fixed:**

- F-01: the "skills carry no tools" check could never fail. It now has its own checker and a breaking sample.
- F-02: a profile path, `qa/scratch/`, was missing on a fresh checkout. The folder is now tracked with `.gitkeep`.
- F-03: the QA severity mapping is now checked as pairs.
- F-04: the `hooks:` exemption is limited to frontmatter and has a positive sample.
- F-05: a Scripts entry without a script is now reported.
- F-06: the block-list `skills:` form is rejected.
- F-07: shared helpers moved to `tests/support/team_files.py`.
- F-08: a simpler whole-word pattern, with a comment saying why.
- F-09: the findings-format check now reads the report section too.
- F-10: design, tasks, proposal and the profile header now describe what was built.
- F-11: the run-log heading format is now in `qa/README.md`.
- Seen in passing: "Gherkin" was project-specific in the core. It now points to the profile's Test layers.

**Code review, dismissed:** the two hard-wrap lines (cosmetic).

**QA clarity notes:**

- The runner prints nothing for a wrongly headed scratch scenario, and the agent cannot list the scenario files: both **backlog**, added to B-20.
- Dismissed: the indirect link to the QA format (works as is); the README package tree is user docs (allowed); one wasted call that was the agent's own mistake.

## Decisions for you

1. **ADR-17 (proposed), "The agent team is a reusable core plus a project adapter".** I recommend accepting it. The QA engineer and the code reviewer both did their jobs from the profile on their first generic runs, and the tests keep the core free of project terms. "accept" accepts it.

## Team cost

API list-price equivalents, from `agent_costs.py report --change add-team-profile`:

| Agent | Model | Effort | Runs | Cost |
|---|---|---|---|---|
| prompt audit (general-purpose) | opus | medium | 1 | 2.01 |
| code-reviewer | opus | high | 1 | 1.55 |
| solution-architect | opus | medium | 1 | 0.45 |
| qa-engineer | sonnet | high | 1 | 0.29 |
| **Agents** | | | 4 | **4.30** |

**Lead** (this session, opus / high): 37.28 in total, about 8.60 since the last report. That covers closing fix-database-errors and building this change. The Lead is about two thirds of the spend.

## Tier changes

None since the last report.

Reply "accept", or say what to change.
