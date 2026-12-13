# Agent team roster

Who does what in a change, which model and effort each agent runs on, and the
rules for changing that. The procedure itself is the `change-lifecycle` skill
(`.claude/skills/change-lifecycle/SKILL.md`); the reasons are ADR-15 and ADR-17. What the
team has learned, with its evidence, is in `lessons.md` (ADR-20).

## Roles

| Role | Responsibility | Form |
|---|---|---|
| Product owner | Intent, priority, scope cuts, acceptance | The user; the Lead prepares each decision |
| Lead | Sequencing, handoffs, backlog, triage, status, escalation; confirms red and checks the other lane between makers; docs and configuration | The main session |
| Analyst | Turns intent into observable scenarios | A Lead hat |
| Spec reviewer | Vacuous scenarios, leaks, overlap, wording | `spec-reviewer` agent |
| Solution architect | Conformance to ADRs and rules, audits, ADR drafts | `solution-architect` agent |
| Stack evaluator | Technology comparison with sourced evidence | `stack-evaluator` agent |
| Code reviewer | Correctness, error paths, contract drift, weak tests, readability | `code-reviewer` agent |
| QA engineer | Black-box scripted and exploratory testing, defect log | `qa-engineer` agent |
| Test engineer | Red tests from scenarios and tasks, in the test lane only | `test-engineer` agent (maker) |
| Software engineer | Smallest code to green, in the source lane only | `software-engineer` agent (maker) |
| Devops engineer | Build, dependencies, install and environment, the gate and workflow scripts, in its lane only; on call for environment trouble | `devops-engineer` agent (maker) |
| Drafter | Reading, gathering figures, first drafts of the change's planning files, acceptance-report sections and the bookkeeping records, in the draft lane only | `drafter` agent (maker) |
| UX reviewer | Wording, help, errors, prompts, exit codes | `ux-reviewer` agent |
| Prompt auditor | Contradictions, unfollowable steps, core leaks and format drift in the team's instructions | `prompt-auditor` agent |
| Subject matter expert | How other products in the market solve a feature, the approaches and their pitfalls; findings on a product change's delta specs and demo | `subject-matter-expert` agent |
| Performance reviewer | At each retro, each agent's and the Lead's performance from the evidence (KPIs, findings, escapes, condensed trajectories), blind first and then against the subject's self-evaluation; proposed changes to its file, skills or scripts | `performance-reviewer` agent |
| Security architect | Security and privacy: a full review at every retro, a focused review at PROPOSE of a change that adds network access, a secret or a dependency; read-only; its blocker holds the change's G2 | `security-architect` agent |
| Tech writer | Docs in sync with the code | Definition-of-done item |
| Process coach | Retro on cost, value and escaped defects | The retro procedure in the skill |

## Skills

Procedures live in skills (`.claude/skills/`), project facts in the profile
(`profile.md`) and where things live in the map (`STRUCTURE.md`, ADR-37); agents name their skills in frontmatter (ADR-17), or by path in their body
for a skill only some modes read (ADR-21). Every agent ends its
report with a `work-record`, which the agent costs script's `harvest` collects (profile: Scripts).

| Role | Skills |
|---|---|
| Lead | `change-lifecycle`, `team-retro`, `spec-writing`, `tdd-red-green`, `review-checklist`, `mutation-spot-check`, `findings-format`, `docs-sync`, `effort-estimation`, `risk-assessment` |
| `test-engineer` | `tdd-red-green`, `findings-format`, `work-record` |
| `software-engineer` | `tdd-red-green`, `review-checklist`, `findings-format`, `work-record` |
| `devops-engineer` | `tdd-red-green`, `review-checklist`, `findings-format`, `build-and-environment`, `work-record` |
| `drafter` | `spec-writing`, `work-record`; read by path when drafting a skill, agent or command file: `skill-authoring` |
| `ux-reviewer` | `findings-format`, `cli-ux-heuristics`, `diff-first-reading`, `work-record` |
| `code-reviewer` | `findings-format`, `review-checklist`, `mutation-spot-check`, `docs-sync`, `diff-first-reading`, `work-record` |
| `spec-reviewer` | `findings-format`, `spec-writing`, `diff-first-reading`, `work-record` |
| `solution-architect` | `findings-format`, `architecture-decisions`, `diff-first-reading`, `work-record`; by mode (read by path, ADR-21): `architecture-evaluation`, `risk-assessment` (review); `architecture-evaluation`, `architecture-views`, `risk-assessment` (audit); `architecture-design`, `architecture-evaluation` (decide) |
| `stack-evaluator` | `architecture-decisions`, `work-record` |
| `qa-engineer` | `findings-format`, `exploratory-testing`, `work-record` |
| `prompt-auditor` | `findings-format`, `prompt-audit`, `diff-first-reading`, `skill-authoring`, `work-record` |
| `performance-reviewer` | `performance-review`, `findings-format`, `work-record`; the reviewed agents read `performance-review`'s `self-evaluation.md` by path in mode `self-evaluation`; read by path for each proposal's estimate: `effort-estimation` |
| `subject-matter-expert` | `findings-format`, `work-record`; every domain skill (map: domain skills), read through the key, never named (ADR-40) |
| `security-architect` | `findings-format`, `security-review`, `diff-first-reading`, `work-record` |

## RASI

R does it, A is accountable (one per row), S supports, I is informed.

| Activity | User | Lead | SpecRev | Arch | CodeRev | QA | TestEng | SwEng | DevOps | Drafter | UX | PromptAud | SME | PerfRev | SecArch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Intent, priority, scope | A | R | – | S | – | – | – | – | – | – | – | – | S | – | – |
| Backlog hygiene | I | A | – | S | – | S | – | – | – | R | – | – | – | – | – |
| Backlog grooming and the work plan's order | A | R | – | – | – | – | – | – | – | S | – | – | S | – | – |
| Proposal and spec delta | I | A | – | S | – | – | – | – | – | R | – | – | S | – | S |
| Spec quality review | I | A | R | – | – | – | – | – | – | – | – | – | S | – | – |
| Technology or ADR decision | A | S | – | R | – | – | – | – | – | – | – | – | – | – | – |
| Approve the proposal (G1) | A/R | S | I | I | – | – | – | – | – | – | – | – | – | – | – |
| Red tests (scenarios, coverage gaps, review fixes) | I | A | – | – | – | – | R | I | – | – | – | – | – | – | – |
| Code to green | I | A | – | S | – | – | S | R | – | – | – | – | – | – | – |
| Scripts, build and environment to green | I | A | – | S | – | – | S | – | R | – | – | – | – | – | – |
| Code review | I | A | – | – | R | – | – | – | – | – | – | – | – | – | – |
| Wording and CLI review | I | A | – | – | – | – | – | – | – | – | R | – | – | – | – |
| Prompt audit of instruction edits | I | A | – | – | – | – | – | – | – | – | – | R | – | – | – |
| Structural check | I | A | – | R | – | – | – | – | – | – | – | – | – | – | – |
| Security review | I | A | – | – | – | – | – | – | – | – | – | – | – | – | R |
| Exploratory QA and defects | I | A | – | – | – | R | – | – | – | – | – | – | – | – | – |
| Triage of findings | S | A/R | S | S | S | S | S | S | S | – | S | S | S | – | S |
| Accept the result (G2) | A/R | S | – | – | – | S | – | – | – | S | – | – | S | – | – |
| Commit and archive | A | R | – | I | – | I | – | – | – | S | – | – | – | – | – |
| Retro and tier changes | I | A/R | S | S | S | S | S | S | S | S | S | S | S | S | S |
| Performance review of the agents and the Lead | I | A | S | S | S | S | S | S | S | S | S | S | S | R | S |

## Tiers

Tier order: haiku < sonnet < opus < fable. A *checker* judges work; a *maker*
produces it. The Lead (main session) is set by the user; today opus / high.

| Agent | Kind | Model | Effort | Raised by the Lead |
|---|---|---|---|---|
| `spec-reviewer` | checker | opus | medium | – |
| `code-reviewer` | checker | opus | high | – (no fable raise: the user's decision of 2026-11-26); not eligible for a medium trial at R-01 (accepted majors) |
| `solution-architect` | checker | opus | medium | fable / xhigh for `audit` only; `decide` stays at the default with a reading list |
| `stack-evaluator` | checker | opus | high | – (stays high: its one medium run mis-added its score totals) |
| `qa-engineer` | checker | haiku | high | opus for a pre-release audit; haiku / high from the grooming after retro R-03 (the user's decision of 2026-11-27), confirmed at R-04 (four changes, nothing escaped) |
| `test-engineer` | maker | sonnet | low | medium, then high, for a complex task group or after a red loop; never above sonnet (the user's decision of 2026-11-27); low from the grooming after retro R-04 (the user's decision of 2026-11-28, instead of haiku), confirmed at R-05 (two changes, nothing escaped, no red loop from a test that departed from its scenario) |
| `software-engineer` | maker | sonnet | medium | high for a complex task group or after a red loop; never above sonnet (the user's decision of 2026-11-27) |
| `devops-engineer` | maker | sonnet | medium | high for a complex task group or after a red loop; never above sonnet (the user's decision at the PROPOSE of add-devops-engineer, 2026-12-02) |
| `drafter` | maker | sonnet | medium | high for a long brief or after a rework; never above sonnet (the user's decision at delegate-lead-drafting's G2, 2026-12-04; ADR-34 rule 7) |
| `ux-reviewer` | checker | opus | medium | – |
| `prompt-auditor` | checker | opus | high | – |
| `subject-matter-expert` | checker | opus | medium | – |
| `performance-reviewer` | checker | opus | high | – (approved with the proposal at the G1 of add-performance-review, 2026-12-09) |
| `security-architect` | checker | opus | medium | – (the user's interview answer 9b, 2026-12-11) |

## Guardrails

- A checker's default tier is never below a maker's. The four makers (test, software and devops engineer, and the drafter) stay on sonnet
  (never above, by the user's decisions of 2026-11-27 and, for the devops engineer,
  2026-12-02, and for the drafter, 2026-12-04, ADR-34 rule 7); a move that puts a checker below a maker
  is escalated. The `test-engineer` runs on sonnet / low, below the medium floor
  of the retro's tier rules (`team-retro`, One step): the user's decision at the grooming after R-04 (2026-11-28), in place of
  a move to haiku, confirmed at R-05. The `qa-engineer` is the one user-approved exception: sonnet at the G1 of
  add-team-lifecycle, confirmed at R-01; haiku from the grooming after R-03 (the user's
  decision of 2026-11-27, an experiment below the makers), confirmed at R-04.
- Every checker except the `qa-engineer` defaults to opus or above: reviewers stay on the
  stronger models (the user's decision at the G1 of speed-up-change-turnaround,
  2026-11-27). The QA engineer's tier is the approved exception above.
- No agent defaults to fable; fable is a per-spawn raise for the cases above.
- Raise effort before the model; lower the model only after effort.
- A maker still red after two gate loops on one task group is rerun one step up (effort,
  to high); still red after that, the Lead escalates (ADR-19).
- The team docs test (map: team docs test) keeps this table equal to the agent files and
  checks the first two rules.

## Retro rules

The retro (the `team-retro` skill, `.claude/skills/team-retro/SKILL.md`) moves tiers by its
tier rules, within the guardrails above; anything outside them is escalated to the user.
Costs are API list-price equivalents from `prices.json`, not a bill.

## Standing authorizations

Approved by the user on 2026-11-26:

- After the user accepts a change (G2), commit, archive and commit without a further request.
- Fix in-scope review findings without asking; escalate the rest.
- Change agent tiers within the guardrails by the retro rules.

Approved by the user on 2026-11-30, for wave 4 only (L-51):

- The Lead approves G1 and accepts G2 of each wave-4 change itself, against a full
  acceptance report, and closes it. For wave-4 changes this replaces the stops after the G1
  brief and the acceptance report, and the "shown" condition of CLOSE (`change-lifecycle`):
  the Lead writes the G1 brief and `acceptance.md` as usual, ends `acceptance.md` with the
  line `Accepted by the Lead under L-51.`, and closes. The Lead's acceptance also accepts
  the change's proposed ADRs and register entries, as "accept" does.
- An escalation that is reversible and inside the wave takes the Lead's recommendation and
  is listed in the acceptance report under a `## Decisions made for you` section, right
  after `## Decisions for you`, each with the recommendation taken and why. Any other
  escalation stops the run: the Lead shows it with its recommendation (under
  `## Decisions for you` in that change's acceptance report once one is written; otherwise
  in a short message naming the change and its phase) and waits for the user.

Approved by the user on 2026-12-01, for the rest of wave 3 only (L-53): close-spec-gaps,
check-hook-startup, polish-task-id-form and split-due-expressions:

- The two wave-4 rules above apply to these four changes, with `Accepted by the Lead under
  L-53.` as the last line of `acceptance.md`. No spending cap.
- After the fourth CLOSE the Lead runs retro R-07 and the grooming up to its plan brief,
  then stops: the plan brief is the user's.
- R-07 also analyzes where the time goes, as charts (L-53's evidence has the user's words
  and the output the user chose). Time per agent role and per lifecycle activity of each
  change comes from the run transcripts' timestamps; test times from one timed suite run
  (`pytest --durations=0`, grouped by test layer and by area: the folder or capability a
  test file belongs to). The QA runner records no time per scenario and is not changed for
  the retro: a timing script in the scratchpad drives the QA runner (profile: Scripts) and its library
  and times each scenario, grouped by QA area (map: QA areas); if that is not workable, one runner run per
  area minus the time of a one-scenario run (the install). The slowest items of each group
  are named as outliers; the granularity is the Lead's choice, whatever shows where the
  large blocks of time go. The charts are SVG files drawn with plain Python (no new
  dependency) in the retro material (map: retro material), linked from the R-07 entry of
  the retro log (map: retro log), and the same charts on one private page made with the Artifact
  tool, whose link is in the Lead's final message of the run; if that tool is not
  available in the session, the message says so and links the SVG files.
- A grooming that falls due before the fourth CLOSE (any Rituals trigger: 3 or more items
  under "Not yet placed", or no `planned` change left once split-due-expressions is
  `next`) waits until then; the new items stay under "Not yet placed". R-07 runs after the
  fourth CLOSE although fewer than 8 archives wait for it.
- At PROPOSE the Lead does not interview: it copies the answers of the interview of
  2026-12-01 (L-53's evidence; close-spec-gaps' design, "Interview") into the change's
  design under "Interview". A question that arises later takes the Lead's recommendation
  when it is reversible and inside these four changes, and is listed under `## Decisions
  made for you` with the recommendation taken and why; any other question stops the run as
  an escalation does.

Approved by the user on 2026-12-04, for the rest of wave 7 but split-test-sets (L-62):
close-spec-review-findings-2, show-red-import-error, trim-review-diff and
warn-unread-transcripts:

- The two wave-4 rules above apply to these four changes, with `Accepted by the Lead under
  L-62.` as the last line of `acceptance.md` (the three light-lane fixes need no report:
  their commit messages name L-62 and end with a `Decisions made for you:` list, `none`
  when empty). No spending cap.
- A grooming that falls due during the run (3 or more items under "Not yet placed") waits
  until the fourth change is committed (warn-unread-transcripts' light-lane commit). Then
  the Lead runs one `harvest` and reports the four changes' cost and time against their
  estimates (close-spec-review-findings-2 with `report --change`, the three light-lane
  fixes with `work --item` for B-122, B-127 and B-130): in the grooming's plan brief when
  a grooming is due, which the Lead runs up to that brief and stops (the plan brief is the
  user's); otherwise in a closing notice, and stops.
- At PROPOSE the Lead does not interview: the interview of 2026-12-04 (L-62's evidence)
  goes into close-spec-review-findings-2's design under "Interview". A question that arises
  later is handled as for the rest of wave 3 above.

Approved by the user on 2026-12-07 (L-64):

- After an acceptance (G2's "accept", a grooming plan, a review's decisions), push the
  commits it asked for to the remote.
- After adding or changing a backlog item or the work plan at the user's request, commit
  those files and push (L-65). Any other push stays on request only, but for a light-lane
  fix that ends with nothing for the user (L-72).

Approved by the user on 2026-12-09 (L-72):

- A light-lane fix that ends with nothing for the user is committed, closed and pushed
  without a request, as the light lane says (`change-lifecycle`, Rituals): a plain push of
  the current branch to its remote that carries only the fix's commits and its close
  commit; no force push, no other branch or remote. A fast-lane fix or a change still
  waits for G2's "accept".

Approved by the user on 2026-12-07, for light-lane wave 9 (L-66): keep-tests-off-real-records,
fix-kernel-test-timeouts and print-retro-figures:

- The Lead makes, commits and closes each fix in plan order, as the light lane says
  (`change-lifecycle`); each commit message names L-66 and ends with a `Decisions made for
  you:` list, `none` when empty. No spending cap.
- Each commit is pushed to the remote as it lands, the closing records commit included.
- B-137's fix may add to the full gate's time whatever makes the kernel tests reliable;
  the Lead reports the growth (median of 3 runs) at the end.
- After the third commit the Lead runs one `harvest`, then the grooming that falls due up
  to its plan brief, which reports the three fixes' cost and time against their estimates
  (`work --item` for B-140, B-137 and B-141), and stops: the plan brief is the user's.
- A question that arises later takes the Lead's recommendation when it is reversible and
  inside these three fixes, and is listed under `Decisions made for you`; any other stops
  the run as an escalation does.

Approved by the user on 2026-12-08, for the rest of wave 12 (L-70): calibrate-estimates,
offload-verify-checks, tune-team-skills and research-debugging-skill:

- The two wave-4 rules above apply to these four changes, with `Accepted by the Lead under
  L-70.` as the last line of `acceptance.md`. No spending cap. Each change is pushed after
  its CLOSE (L-64).
- At PROPOSE the Lead does not interview: the interview of 2026-12-08 (L-70's evidence)
  goes into each change's design under "Interview". A question that arises later is
  handled as for the rest of wave 3 above.
- research-debugging-skill's proposals become backlog items under "Not yet placed". A
  grooming that falls due runs, after the fourth CLOSE, up to its plan brief and stops: the
  plan brief is the user's. Otherwise the run ends with a closing notice.

Approved by the user on 2026-12-09, for every run the user chooses at a start that names
no change, by picking several changes (L-73; `change-lifecycle`, Choosing what to start):

- The two wave-4 rules above apply to each picked change, with `Accepted by the Lead under
  L-73.` as the last line of `acceptance.md`.
- The spending cap and whether each accepted change is pushed after its CLOSE are the
  answers of the run's first interview; the cap is checked as `change-lifecycle`
  (Choosing what to start) says.
- A question that arises after the run's interview is handled as for the rest of wave 3
  above.
- A change whose security review left an open blocker stops the run for the user: the Lead
  writes no `Accepted by the Lead under L-73.` line, sends the `G2: <change-name>` notice
  and waits until the blocker is fixed or the user waives it (add-security-architect, B-172).
  The run stops there, so the authorization lapses (the last bullet below) and the run's
  later changes start only on the user's answer.
- The authorization lapses when the run's last change closes, or when the run stops.
