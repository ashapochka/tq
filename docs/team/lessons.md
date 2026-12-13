# Team lessons

What the agent team has learned, why, and where each lesson is applied (ADR-20). This file
holds the reason and the evidence; the rule itself lives in a core skill, or where the
`outside skills` field says (ADR-30), and an entry points there without copying it. It is part of the team core and travels with it: on a new
project, each `adapter` line is a step for the new adapter, and that project's first retro
reviews every entry, because the evidence comes from here.

Format, checked by `tests/records/unit/test_team_docs.py`:

- Heading `## L-nn <title>`; numbers increase and are never reused.
- Fields in this order:
  - `kind`: `lesson`, `practice` or `user-correction`;
  - `status`: `applied`, `trial until R-nn`, or `retired at R-nn: <reason>`;
  - `since`: `YYYY-MM-DD, <source>` (a retro ID, a gate of a named change, or `inherited`);
  - `evidence`: figures or quotes with where they come from, readable without the retro log;
  - `outside skills` (optional): `<reason>: <why, one sentence>`, the reason one of
    `authority` (a tier, guardrail or standing authorization the user decided; the entry
    names `docs/team/roster.md` as a core place), `enforced` (a test, guard, hook or
    machine-read configuration refuses a violation; the why names that file's existing path
    in backticks, and it is not a Markdown file)
    or `always-on` (the rule must hold on every call, before any skill loads; the entry
    names the project instructions as an adapter place);
  - `applied in`: one sub-item per place, `core: <path> (<part>)` or
    `adapter: <path> (<part>); on a new project: <how to reproduce it, and measure it>`.
- An applied or trial entry names a core skill (`.claude/skills/<name>/SKILL.md`) in
  `applied in`, or gives `outside skills`, not both; a retired entry needs neither.
  A rule in a skill's phase or reference file is cited through that skill's `SKILL.md` and
  the section name the `SKILL.md` gives it, e.g. ``core: `.claude/skills/<name>/SKILL.md` (CLOSE step 5)``.
- An entry is added when the Lead acts on a retro observation, when the user corrects or
  sets the workflow (in the same turn, or right after the check of an open run that guards
  the file: a maker's fingerprint check or `qa-end`; and by that change's CLOSE at the latest), and for every practice
  a change introduces (as a trial). Tier moves, architecture decisions and product behavior
  are not entries. The retro reviews every trial that is due (`team-retro`).

## L-01 Start each change in a fresh Lead session
- kind: lesson
- status: applied
- since: 2026-11-27, R-02
- evidence: after moving from one long session to a fresh session per change, the Lead's share of the team's cost fell from 83% to 64%, to about 10 USD per change; in a long session every call re-reads everything earlier changes left in the context
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change)

## L-02 Measure the Lead's first call, and turn off what the project does not use
- kind: practice
- status: applied
- since: 2026-11-27, B-44 after R-02
- evidence: the Lead's first call read about 106,000 tokens before any work, against about 11,000 for a subagent, and every later call re-reads that prefix; most of it was user-level plugin, connector and skill listings unrelated to the project; turning those off for the project only cut the first call to 42,363 tokens (-60%), an estimated 1.5 to 2 USD per change
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change)
  - adapter: `docs/team/profile.md` (Scripts: agent costs, `report --run` prints the first call); on a new project: in the user's personal, git-ignored local settings, turn off synced plugins and skills and the hosted connectors the project does not use and hide unused skills, then start a fresh session and check the first call with the cost report; the team never writes these settings itself

## L-03 Checkers think on stronger models, makers build on cheaper ones
- kind: user-correction
- status: applied
- since: 2026-11-26, the user at add-team-lifecycle; confirmed at R-01
- evidence: the user's principle: the Lead, the reviewers and the architect judge and control, so they run on opus; the builders and QA do the daily work on sonnet; makers never go above sonnet
- outside skills: authority: the user's decision on the tiers of checkers and makers; the roster records it, and `tests/records/unit/test_team_docs.py` keeps the roster equal to the agent files
- applied in:
  - core: `docs/team/roster.md` (Tiers, Guardrails)

## L-04 Reviewers stay on the stronger models
- kind: user-correction
- status: applied
- since: 2026-11-27, the G1 of speed-up-change-turnaround
- evidence: the rule decided R-02's escalation (a UX reviewer trial one step down would have moved a reviewer from opus to sonnet, saving about 0.15 USD per change) but was written in no file; the user made it a guardrail: every checker except the QA engineer defaults to opus or above
- outside skills: authority: the user's decision on the reviewers' models; the roster records it, and `tests/records/unit/test_team_docs.py` keeps the roster equal to the agent files
- applied in:
  - core: `docs/team/roster.md` (Guardrails)

## L-05 No fable for code review or decision drafts
- kind: user-correction
- status: applied
- since: 2026-11-26, the user after add-team-lifecycle and fix-database-errors
- evidence: a decision draft on fable cost 4.16 USD and a code review on fable 3.62 USD, against about 0.6 and 0.9 on opus, and the user judged they added too little ("opus is enough"); fable stays a per-spawn raise for the architect's audit only
- outside skills: authority: the user's decision on fable for code review and decision drafts; the roster records it, and `tests/records/unit/test_team_docs.py` keeps the roster equal to the agent files
- applied in:
  - core: `docs/team/roster.md` (Tiers, Guardrails)

## L-06 The stack evaluator stays at high effort
- kind: lesson
- status: applied
- since: 2026-11-26, the first stack evaluation
- evidence: its one run at medium effort mis-added the totals of its own scoring table
- outside skills: authority: the user's decision on the stack evaluator's effort; the roster records it, and `tests/records/unit/test_team_docs.py` keeps the roster equal to the agent files
- applied in:
  - core: `docs/team/roster.md` (Tiers)

## L-07 A maker's escape is a defect found after acceptance
- kind: user-correction
- status: applied
- since: 2026-11-27, R-02
- evidence: the user's answer at R-02: a finding during build or verify is the designed check on a maker, not an escape; only a defect in its lane found after G2, by QA or the user, counts against its tier
- applied in:
  - core: `.claude/skills/team-retro/SKILL.md` (Tier rules: an escape for a maker)

## L-08 Give a decision draft a reading list
- kind: lesson
- status: applied
- since: 2026-11-26, add-team-lifecycle
- evidence: an architect decision draft with no reading list took 66 tool calls; with a list of the files the question names, the decisions it extends and the quality drivers, the draft of ADR-20 took 22
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents: a decision draft's brief gives a reading list)
  - adapter: `.claude/commands/architect.md` (step 3, decide); on a new project: the command that starts the architect's decide mode passes the same reading list

## L-09 A scenario whose outcome only says something is absent passes before the code exists
- kind: lesson
- status: applied
- since: 2026-11-24, inherited
- evidence: such a test is green before any code is written, so it proves nothing; adding one positive expectation makes it fail for the right reason
- applied in:
  - core: `.claude/skills/spec-writing/SKILL.md` (outcomes)

## L-10 Tests pin the time zone and the data directory
- kind: lesson
- status: applied
- since: 2026-11-24, inherited
- evidence: tests that read the machine's time zone or data directory passed on one machine and failed on another, and could touch the user's real data
- applied in:
  - core: `.claude/skills/tdd-red-green/SKILL.md` (Rules: a test is hermetic)
  - adapter: `.claude/rules/testing.md` (hermetic tests); on a new project: fixtures pin every environment input the product reads

## L-11 No lint or type suppression without a written reason
- kind: lesson
- status: applied
- since: 2026-11-24, inherited
- evidence: an unexplained suppression hides a real error and cannot be reviewed later
- applied in:
  - core: `.claude/skills/tdd-red-green/SKILL.md` (Rules: no suppression without a written reason)
  - core: `.claude/skills/review-checklist/SKILL.md` (Rules and security: a suppression without a reason)

## L-12 Do not narrow specified behavior to make a task fit; raise it
- kind: lesson
- status: applied
- since: 2026-11-24, inherited
- evidence: dropping or deferring part of a scenario silently changes the contract the user approved
- applied in:
  - core: `.claude/skills/tdd-red-green/SKILL.md` (Rules: do not narrow specified behavior)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (BUILD: do not narrow specified behavior)

## L-13 A maker's lane includes moving and deleting its own files
- kind: lesson
- status: applied
- since: 2026-11-27, split-cli-service-store
- evidence: the maker guard refused moves and deletes, so a module split stopped until the user deleted the old file by hand
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (BUILD step 1: a maker may move and delete files in its own lane)
  - adapter: `STRUCTURE.md`, the guard scripts' entries with their guard roles and the maker guard's Bash modes (map: guard scripts); on a new project: the maker guard allows moving and deleting files whose every path is inside the running maker's lane

## L-14 Reviews start from the diff
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: in add-work-records the code reviewer read six whole modules and a command for its first pass (878,028 tokens, 1.01 USD); baseline for R-03: code review 1.84 USD per change for two passes, architect 1.20 USD for two runs (split-cli-service-store); confirm if cost falls and accepted findings do not; R-03: the code reviewer's first pass cost 1.80, 0.86, 2.31 and 1.95 USD over changes of 39, 30, 75 and 116 files (0.046, 0.029, 0.031 and 0.017 USD per changed file, against 0.042 at the baseline), and its accepted findings held at 15, 8, 18 and 12 per change, with majors in every change; confirmed
- applied in:
  - core: `.claude/skills/diff-first-reading/SKILL.md`
  - core: `.claude/agents/code-reviewer.md` (What you read first)
  - core: `.claude/agents/solution-architect.md` (What you read first, review)
  - core: `.claude/agents/spec-reviewer.md` (delta specs)
  - core: `.claude/agents/ux-reviewer.md` (What you read)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY: every reviewer, the prompt audit)

## L-15 The fixes pass reviews the fix diff
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: the fixes pass cost as much as the first pass (0.92 and 0.92 USD in split-cli-service-store) although it had far less to review; it once found 2 new majors (add-builder-agents), so it stays, on the fix diff; R-03: the fixes pass cost 47%, 66%, 43% and 45% of the first pass (0.84 of 1.80, 0.57 of 0.86, 0.99 of 2.31, 0.88 of 1.95 USD), against 100% at the baseline, and in route-external-reads-through-storage it still found 2 new majors, regressions of the fix pass itself; confirmed
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY)
  - adapter: `docs/team/profile.md` (Scripts: review diff); on a new project: a command that writes the diff since the reviewed snapshot

## L-16 State signatures and exact output before the build starts
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: in add-work-records, 3 of 4 test-engineer groups went back once, with 9 spec-doubts about signatures, labels and output formats the design had not stated; each bounce costs a maker run, several Lead calls and wall-clock time; baseline for R-03: 3 of 4 groups bounced; R-03: spec-doubts per change fell to 5, 1, 2 and 1 (from 9), and test-engineer runs per task group were 3 for 5, 2 for 2, 7 for 5 (3 from scope added after G1 and from VERIFY fixes) and 4 for 6; confirmed
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (BUILD, design-ready check)
  - adapter: `openspec/config.yaml` (design rules); on a new project: the design template asks for signatures and exact output

## L-17 One command per Lead check
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: R-02: about 10 of the 27 minutes from G1 to G2 were the Lead working alone (gates one by one; listing, hashing and snapshotting the other lane around each maker run), and every step is a call that re-reads the Lead's whole context; baseline for R-03: Lead 9.42 USD over 116 calls, about 7.4 after the context trim; G1 to G2 27 minutes; R-03: Lead calls per changed file fell from 5.0 (116 for 23) to 4.2, 4.3, 3.2 and 1.8 (162, 128, 237 and 204 calls), and G1 to G2 took 21, 67 and 57 minutes for 30, 75 and 116 files (0.70, 0.89 and 0.49 minutes per file, against 1.17); confirmed
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (BUILD, VERIFY)
  - adapter: `docs/team/profile.md` (Scripts: gate command, lane fingerprint, review diff); on a new project: one command that runs every gate in parallel with a summary, one that saves, checks and restores the other lane, one that writes the review diff

## L-18 Keep conclusions in the Lead's context, not raw files
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: in split-cli-service-store about 20,000 tokens of whole modules and archived changes read during the proposal stayed in the Lead's context and were re-read on about 90 later calls; a search agent returns the conclusion instead; R-03: inconclusive: the Lead's first call held at about 43,000 tokens, but its median call read 232,000, 197,000, 311,000 and 272,000 tokens (baseline about 230,000) as changes grew to 75 and 116 files and two sessions also carried rituals; extended once: at R-04, compare the median call against changes of similar size; R-04: applied, its effect small but not negative: the median call read 150,000 tokens (17 files), 199,000 and 221,000 (26 files each) and 240,000 (54 files), against 232,000 (30 files) and 197,000 (39 files) at R-03 for changes of similar size, and 240,000 at 54 files sits below settle-add-and-due-behavior's 311,000 at 75; the first call held at 43,500 tokens in all four sessions; the median grows with the change's size, not with re-read files
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (INTAKE and PROPOSE)

## L-19 Record the user's workflow corrections in the core
- kind: user-correction
- status: applied
- since: 2026-11-27, the proposal of speed-up-change-turnaround
- evidence: the user: "remember my intent to shape a reusable team step by step, so make sure the lessons learnt, best practices, and workflow corrections are properly recorded to be reproduced"; before this, two lessons and one user rule were in no core file
- applied in:
  - core: `.claude/skills/team-retro/SKILL.md` (Steps, step 4)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: a correction's rule written into its skill; CLOSE step 4)
  - core: `docs/team/lessons.md`

## L-20 A guard asks only when the action is really risky
- kind: user-correction
- status: applied
- since: 2026-11-27, the BUILD of speed-up-change-turnaround
- evidence: the user: "stop asking me with pre tool use confirmations everytime"; the real-data guard asked whenever a command it could not split (any multi-line heredoc with an apostrophe) named the product anywhere, even inside a source path, so nearly every Lead edit made through the shell stopped for the user; each prompt makes the whole team wait
- applied in:
  - adapter: `docs/team/profile.md` (Scripts: the QA guard, whose agent modes allow or deny and never ask; only a mode it does not know asks); the real-data guard's fallback for a command that cannot be split was turned off (L-47) and deleted by delete-real-data-guard (B-91, 2026-11-30); on a new project: a guard's fail-safe matches the risky action itself (the product run as a command), not a word that also appears in paths
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: the Lead edits files with its file tools, not shell heredocs)

## L-21 Group tasks by who makes them green, and merge small groups
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: add-work-records ran 7 test-engineer and 5 software-engineer runs for 4 task groups, and each maker run costs the Lead a guard, a check and a red confirmation; in speed-up-change-turnaround one test-engineer run served three groups; baseline for R-03: maker runs per task group (add-work-records 12 for 4); R-03: maker runs per task group were 1.0 (5 for 5), 1.0 (2 for 2), 2.4 (12 for 5, 3 of them from scope added after G1 and VERIFY fixes) and 1.3 (8 for 6), against 3.0; confirmed
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (INTAKE and PROPOSE step 3; BUILD step 2)
  - adapter: `openspec/config.yaml` (tasks rules); on a new project: the tasks template states the grouping rule

## L-22 List every maker edit to the gate tests and lifecycle tools at G2
- kind: user-correction
- status: applied
- since: 2026-11-27, R-02
- evidence: the user at R-02 chose "visible, not protected": protecting the tests that police lanes, coverage and size limits would move that writing to the Lead, the costliest role, yet a maker could loosen them inside its own lane unseen
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (G2, Maker edits to watched paths)
  - adapter: `STRUCTURE.md` (map: watched at G2); on a new project: list the gate and fitness tests and the lifecycle tools inside the makers' lanes

## L-23 The code reviewer and the architect split rule findings by scope
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: R-02 saw one stale-rule finding reported by both; the code reviewer keeps rules about code inside a module, the architect rules about structure across modules, and the code reviewer keeps both when no architecture review runs; baseline for R-03: duplicate findings per change (R-02: 1 in 4 changes); R-03: no finding was reported by both in the two changes where both reviewed code (settle-add-and-due-behavior, route-external-reads-through-storage); the one duplicate in the window was between the code reviewer and the prompt audit (add-architecture-method-skills, ADR-21 rule 3), outside this split; confirmed
- applied in:
  - core: `.claude/skills/findings-format/SKILL.md` (Rule findings by scope)
  - core: `.claude/agents/code-reviewer.md` (rule-violation)
  - core: `.claude/agents/solution-architect.md` (What you read first: the lane; rule-violation)

## L-24 Audit prompt and team-record edits from their diff, read-only
- kind: practice
- status: applied
- since: 2026-11-27, speed-up-change-turnaround
- evidence: the prompt audit was the costliest single run at R-02 (2.62 and 1.65 USD) and had no written brief; in speed-up-change-turnaround it read a 624-line diff and raised 16 findings, 5 major; R-03: the prompt audit cost 1.12, 0.87, 0.70 and 0.62 USD per run (no run above 1.14) and still raised 26, 21, 11 and 7 findings with majors in every change; confirmed
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY, Prompt audit)

## L-25 Task ids are plain numbers
- kind: lesson
- status: applied
- since: 2026-11-27, the G2 of speed-up-change-turnaround
- evidence: the Lead numbered groups added during the build 1b and 3b; the work-record grammar reads only numbers joined by dots, so 4 of 11 agent runs lost their task link in the work records (their cost stayed in the ledger)
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 3: groups and tasks numbered with plain numbers)
  - adapter: `openspec/config.yaml` (tasks rules); on a new project: the tasks template numbers groups and tasks with plain numbers, matching the work-record grammar

## L-26 Interview the user when the intent really needs clarifying
- kind: user-correction
- status: applied
- since: 2026-11-27, after the G2 of speed-up-change-turnaround
- evidence: the user: "while working on B-29 proposal as well as other proposals don't be shy to ask me questions (interview me) when there is really need to clarify, it's a powerful tactic, which you should record and use as needed"; before this, the lifecycle allowed one message of blocking questions only, so intent the repository could not answer became the Lead's assumption
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (INTAKE and PROPOSE, step 2; the opening paragraph)
  - adapter: `CLAUDE.md` (Workflow, when to ask the user; the user's answer at the G2 of add-architecture-method-skills); on a new project: the project instructions name the PROPOSE interview with the two gates

## L-27 The architect's review also weighs quality and risk
- kind: user-correction
- status: applied
- since: 2026-11-27, the G1 of add-architecture-method-skills
- evidence: the user at G1: "make a change to use architecture evaluation and risk assessment skills for architect's reviews as well as decide and audit"; retro R-02 had kept every method skill out of `review` so that a routine review would not grow; a review now reads the evaluation and risk-assessment skills (not views or design), so a change's effect on the quality scenarios and its lasting risks are judged when the change is made, not only at the next audit
- applied in:
  - core: `.claude/skills/architecture-evaluation/SKILL.md` (In a change review)
  - core: `.claude/agents/solution-architect.md` (Method skills by mode; Modes, review)
  - adapter: `.claude/commands/architect.md` (step 5, register entries from a review or an audit); on a new project: the command writes accepted register entries from reviews as well as audits

## L-28 Estimate from counted drivers and compare at G2
- kind: practice
- status: applied
- since: 2026-11-27, the G1 of add-architecture-method-skills
- evidence: the G1 brief's size was a guess, and nothing compared it with what a change cost; the nine changes archived under the lifecycle cost 7.75 to 24.84 USD each (agents plus the Lead), and one recorded its G1-to-G2 time (27 min, split-cli-service-store); at R-03, count how many actuals fell inside their range; R-03: 3 of 6 actuals fell inside their ranges: cost inside for add-architecture-method-skills (15.49 in 12-20) and route-external-reads-through-storage (32.98 in 25-50), over for settle-add-and-due-behavior (33.92 against 16-27, scope added after G1); time inside once (67 in 60-120), under twice (21 against 45-90, 57 against 70-160); extended once: at R-04, with six recorded comparables, count again and check whether the time ranges still run high; R-04: applied for cost, 3 of 4 inside (use-sqlite-error-codes 7.12 in 7-13, improve-review-tooling 15.32 in 14-22, close-qa-runner-gaps 22.29 in 20-40) and one 0.15 below (fix-lead-commands 17.85 against 18-35), so 5 of 7 inside over two retros; the time ranges still ran high, 0 of 4 inside: under three times (14 against 25-60, 24 against 45-100, 18 against 20-45) and over once (239 against 30-75, about 78 min of it one stalled run); the recorded times are now 14 to 67 min without the stall, so ranges built from them come down by themselves, and a time an overrun inflated is now left out of a range
- applied in:
  - core: `.claude/skills/effort-estimation/SKILL.md` (Range, step 3: an overrun's time left out since R-04)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 4, the G1 brief, G2 Team cost, CLOSE step 3)
  - adapter: `docs/team/estimates.md`; on a new project: start the record empty, with the same header, and widen the first ranges by half until three changes are recorded

## L-29 Load method skills only in the modes that need them
- kind: practice
- status: applied
- since: 2026-11-27, the G1 of add-architecture-method-skills
- evidence: retro R-02 kept the architecture method skills out of the frontmatter so that every run would not load them; the user then added evaluation and risk assessment to reviews (L-27); at R-03, compare the architect's cost per run, taking each run's mode from the acceptance reports' Reviews rows, with the runs before this change (opus / medium, 0.59 USD per run over 9 runs, all modes together), and check that each report's first line names the skills it read; R-03: 6 of the 6 architect runs made under the rule named the skills they read in the first line, matching their Read calls (the one run without it built the rule); per run, decide cost 0.29 and 0.61, audit 1.62, a first review 1.00 and 1.19, a review rerun 0.48 and 0.67 USD: first reviews cost about twice the old 0.59 average, the price of L-27's evaluation and risk reading, which found a major in route-external-reads-through-storage; the per-mode loading keeps views and design out of reviews; confirmed
- outside skills: enforced: the method-skill tests of `tests/records/unit/test_team_profile.py` refuse an agent that lists a method skill in its frontmatter
- applied in:
  - core: `.claude/agents/solution-architect.md` (Method skills by mode)
  - adapter: `tests/records/unit/test_team_profile.py` (the method-skill tests); on a new project: keep the tests that the agent names its method skills by path, that none has `allowed-tools`, and that no agent's frontmatter lists them

## L-30 A closed item names the commits that closed it
- kind: user-correction
- status: applied
- since: 2026-11-27, the BUILD of settle-add-and-due-behavior
- evidence: the user: "make it a rule - when a backlog item, defect, or other similar item is moved to done, add a commit id/ids which made it done to this item"; before this, a Done item named only its archived change (`closed: change <name>`), so finding the code that closed it meant searching the history
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (CLOSE, step 2)
  - adapter: `BACKLOG.md` (the rules at the top); on a new project: the backlog's closing rule names the commits field, the phrase that exempts a no-work drop and the exempt list; measure: the format test refuses a sample Done item without the field
  - adapter: `qa/README.md` (the defect format); on a new project: the defect format has a commits field for fixed and verified defects; measure: the format test refuses a sample defect of an archived change without it
  - adapter: `docs/architecture/risks.md` (the entry format); on a new project: the register format has a commits field for closed entries and names the phrase `without a commit`; measure: the format test refuses a sample closed entry without either
  - adapter: `tests/records/unit/test_backlog.py`, `tests/tooling/unit/test_qa_files.py`, `tests/records/unit/test_arch_docs.py` (the commits checks); on a new project: each format test requires commits on every item closed after the rule (a defect once its change is archived), names the phrase that exempts a closure without work, and keeps an exempt list for those closed before; measure: the test fails on a closed item without commits

## L-31 Tell each agent which areas are relevant and which are not
- kind: practice
- status: applied
- since: 2026-11-27, the G2 of settle-add-and-due-behavior
- evidence: the user: "double check the agent properly localize their work (maybe you should hint agents when using them which areas of project are relevant and which are likely irrelevant to the task you give them"; a count of tool calls across the 22 runs of settle-add-and-due-behavior found no run straying into unrelated areas, but the test engineer's three main runs took 104, 122 and 112 calls, 43 to 47 of them reads, mostly finding the step libraries in `tests/support` and the source; the four review reruns briefed with "Relevant: … Not relevant: …" lines took 2 to 10 calls each; at R-04, compare the test engineer's calls and cost per run with these figures; R-04: applied: the test engineer's 11 runs in the four changes took 9 to 104 tool calls, median 38, with 2 to 32 reads (against 104 to 122 calls and 43 to 47 reads for the main runs before), and its cost per run fell from 0.95 to 0.50 USD; its one run of 104 calls wrote the first group of the five-group close-qa-runner-gaps
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents, the `Relevant: …` and `Not relevant: …` lines; written in improve-review-tooling)
  - adapter: `STRUCTURE.md`, the folders the briefs name; on a new project: the brief names the relevant and the irrelevant folders, and for a test-writing agent the feature file and step module of each capability; measure: tool calls per run before and after

## L-32 Keep an explicit work plan and take the next change from it
- kind: user-correction
- status: applied
- since: 2026-11-27, after the grooming at the close of settle-add-and-due-behavior
- evidence: the user: "make your suggested plan for work on backlog explicit and keep it up to date afterwards, it will be our working plan for the project"; before this, the order of work lived only in the Lead's memory notes and in a conversation, so a fresh session had to reconstruct it, and the backlog's triggers said when an item applies but not which change comes next
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (INTAKE and PROPOSE, step 1: the next change; CLOSE, step 5: update the plan)
  - adapter: `PLAN.md` (the plan and how it is kept); on a new project: a plan file of waves and planned changes, each naming its backlog items, with a status per change; measure: at each CLOSE every open backlog item appears exactly once in the plan
  - adapter: `CLAUDE.md` (Workflow, the plan line); on a new project: the project instructions point to the plan
  - adapter: `STRUCTURE.md` (map: work plan); on a new project: the map names the plan's path under the key `work plan` so the core skill can find it

## L-33 Grooming and plan keeping are named rituals with triggers
- kind: user-correction
- status: applied
- since: 2026-11-27, before route-external-reads-through-storage
- evidence: the user: "record the backlog grooming and the plan keeping as explicit parts of the workflow (project rituals)"; the grooming of 2026-11-27 (commits f8ed016ec2c38fd4d93003538f2fea4597ddcab5, 68d3efa7cd4f49633220acb9256c7b1c2c30ac1c) dropped 1 item and merged 18 into 6, but it ran from a conversation with no written procedure and no trigger, and its commit left a defect naming a merged item, which a gate run hidden behind a pipe let through; the retro was the only recurring step the lifecycle named
- applied in:
  - core: `.claude/skills/team-retro/SKILL.md` (Steps, step 9: a retro ends with a grooming)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Rituals; section 7, GROOM; CLOSE, the closing line)
  - core: `docs/team/roster.md` (RASI, backlog grooming and the work plan's order)
  - adapter: `CLAUDE.md` (Workflow, the rituals line); on a new project: the project instructions name the rituals and when the user is asked at a grooming; measure: at each retro, count the groomings run and whether each trigger in the Rituals table fired when due
  - adapter: `PLAN.md` (How the plan is kept); on a new project: the plan points to the Rituals table and section 7

## L-34 Rerun the scripted QA pass after review fixes that change code
- kind: practice
- status: applied
- since: 2026-11-27, the G2 of route-external-reads-through-storage
- evidence: settle-add-and-due-behavior added a check that refuses attached short options (`-p3`, `-phigh`, `-pp`) in its review fixes, after its last QA run (R-12: 75 of 75 passed); the next change's first scripted pass found QA-021 and QA-026 failing on code it had not touched; the user accepted the recommendation that VERIFY reruns the scripted pass after fixes; in route-external-reads-through-storage the reruns after two fix passes gave 79 of 79 both times; at R-04, count the scripted-pass failures that a later change finds on code it did not touch; R-04: applied: the first scripted pass of each of the four later changes found no failure on code it had not touched (QA runs R-14 to R-17: 79 of 79, 82 of 82, 82 of 82, 74 of 74), against 2 before the practice
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY, after the triage: the scripted QA rerun)

## L-35 Calibrate the spec reviewer when its instructions change
- kind: practice
- status: applied
- since: 2026-11-28, the PROPOSE of improve-review-tooling
- evidence: the spec reviewer was calibrated once, when it was built (add-spec-review-agent, 2026-11-24), and its instructions changed several times after that with no new calibration; the bar was never written down (B-09: three low-confidence findings on the clean fixture, a working bar of "no high or medium findings"); the user chose at PROPOSE to write the bar into the key and run it in this change and on every edit of the reviewer's instructions; at R-05, count the calibrations run, their cost and any that failed; R-05: extended once to R-06: no change of the window edited the spec reviewer's files, so no calibration was due or run; the trial's only calibrations are improve-review-tooling's (R-04); R-06: no change of the window edited the spec reviewer's files, so none was due again; the rule costs nothing until those files change, and its only runs (improve-review-tooling: four passes and one failure, K-5 missed, fixed and recalibrated) caught a real gap; kept as the check on every edit
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY, Calibration)
  - adapter: `.claude/commands/spec-review.md` (step 6, calibrate) and `docs/reviews/spec-review/calibration-key.md` (the planted defects and the bar); on a new project: a seeded fixture with one planted defect per rubric category, a clean companion, and a key the reviewer never sees; measure: the result line of each calibration report

## L-36 Record declined spec-review findings and keep every report
- kind: practice
- status: applied
- since: 2026-11-28, the PROPOSE of improve-review-tooling
- evidence: spec-review reports were returned in chat only, so a declined finding was reported again at every review (B-08) and no review could be read later (B-13); the candidate script's `no-failure-scenario` heuristic flagged 37 of 68 requirements and the reviewer dismissed nearly all, so the user dropped it at PROPOSE; at R-05, count the findings per spec review and how many repeat an earlier declined one; R-05: applied: both whole-spec reviews of 2026-11-28 were saved with their decisions (14 findings, then 6), and the second repeated none of the first's 14, which it read through the saved report; the known-and-accepted list stayed empty, since every finding was deferred into the backlog, not declined
- applied in:
  - core: `.claude/skills/spec-writing/SKILL.md` (Reviewing specs: the list of declined findings)
  - core: `.claude/agents/spec-reviewer.md` (the known-and-accepted list in its inputs)
  - adapter: `.claude/commands/spec-review.md` (steps 3 and 4), `openspec/spec-review-accepted.md` (the list) and `docs/reviews/spec-review/` (the reports); on a new project: a list keyed by spec, requirement and category with a quote that a test checks still stands, and one saved report per review with its decisions; measure: repeated findings per review

## L-37 A recurring review gets its own read-only agent and skill
- kind: practice
- status: applied
- since: 2026-11-28, the PROPOSE of improve-review-tooling
- evidence: the prompt audit ran as a general-purpose agent on opus / high in 11 changes ($0.46-2.62 per change, 3-21 findings each, nearly all auto-fixed, majors in most), with its brief retyped from the lifecycle every time, its tools not limited and no roster row (B-60); the user chose a `prompt-auditor` agent with Read, Grep and Glob only and a `prompt-audit` skill; agent definitions are not reloaded at once: in add-builder-agents a new agent could not be started by its name, and in this change the edited spec reviewer ran its old text in both calibration runs (its transcripts hold the old coverage-gap line, not the new one) while the new prompt auditor became available only later in the session, so such a run is a stand-in that reads the agent's file, its skills and its tools line; a maker or the QA engineer has no stand-in, since its lane is enforced by hooks in its own frontmatter (the prompt audit's F-01); at R-05, compare the cost per run and the findings per change with these figures; R-05: applied: the `prompt-auditor` ran in add-workflow-script and tune-test-engineer-briefs, 4 runs, $2.79 ($0.70 a run, $1.06-1.73 a change, inside the stand-in's $0.46-2.62), with 9 and 6 findings (2 and 3 majors), inside the stand-in's 3 to 21; in tune-test-engineer-briefs the edited makers again ran their old text, as this lesson says
- applied in:
  - core: `.claude/agents/prompt-auditor.md` and `.claude/skills/prompt-audit/SKILL.md` (the agent and its rubric)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents, the stand-in; VERIFY, Prompt audit)
  - core: `docs/team/roster.md` (Roles, Skills, RASI and Tiers rows)

## L-38 Fix minor findings before acceptance; ask only on serious doubt or real severity
- kind: user-correction
- status: applied
- since: 2026-11-28, the G2 of improve-review-tooling
- evidence: the user, answering the G2 of improve-review-tooling, which asked whether to fix 9 minor second-round findings first or put them in the backlog: "fix then accept and make it rule that minor issues are typically fixed before acceptance, ask about them only if there is a serious doubt on whether and how to fix, or they are truly major or critical"; before this, the lifecycle sent a second round of findings to G2 as it was, and nice-to-have findings went to the backlog
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY, the second round; Findings policy, minor findings are fixed before G2)
  - adapter: `CLAUDE.md` (Workflow, the findings line); on a new project: the project instructions say that minor findings are fixed before acceptance; measure: at each retro, count the minor findings listed in G2 as open or deferred (target none, except those belonging to another change)

## L-39 Every open backlog item and every planned change carries an estimate
- kind: user-correction
- status: applied
- since: 2026-11-28, the grooming of that day
- evidence: the user, asking for the grooming of 2026-11-28: "groom the backlog and update the plan, both in the backlog and in the plan start setting estimates for the items (size, cost, time) - that's a rule"; before this, a change was estimated only at PROPOSE (L-28), so the plan's order was chosen without knowing what each change would cost, and the 15 open items carried no size at all
- applied in:
  - core: `.claude/skills/effort-estimation/SKILL.md` (Estimate a backlog item or a planned change)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 4, the plan row; Findings policy, the backlog row; CLOSE step 5; section 7, steps 4 to 6)
  - adapter: `BACKLOG.md` (the format's estimate line) and `tests/records/unit/test_backlog.py`; on a new project: every open item has an `estimate` line of size, cost range and time range, checked by the backlog's format test
  - adapter: `PLAN.md` (How the plan is kept; the Size, Cost USD and Time min columns) and `tests/records/unit/test_plan.py`; on a new project: every planned change in the plan shows a size, a cost range and a time range, checked by the plan's test; measure: at each retro, count how many changes' actuals fell inside the plan's estimate made at grooming, beside the one made at PROPOSE
  - adapter: `CLAUDE.md` (Workflow, the backlog line); on a new project: the project instructions say a new backlog item gets a trigger and an estimate

## L-40 Time-box every agent run and chase an overrun's cause
- kind: user-correction
- status: applied
- since: 2026-11-28, the VERIFY phase of close-qa-runner-gaps
- evidence: close-qa-runner-gaps was estimated at 30-75 min from G1 to G2 and had used about 230 min by the end of its fix round; one resumed test-engineer run for a one-line import fix reported 4 tool uses but about 78 minutes of wall time, and the Lead only waited for it; the user asked "what's taking so long this time", then: "make it a rule to keep work of the subagents time boxed, if it takes more than expected, proactively find and try to fix the reason"; the cost ledger records no run durations, so the first time boxes are per-role defaults (10 min for makers and reviewers, 20 for QA, about twice the runs of that change: makers 2-5 min, reviewers 1-6, QA 12); R-04 measured the 51 runs of the four changes from their transcripts' first and last timestamps: test engineer 0.4 to 11.3 min (its larger groups 7 to 11), software engineer 0.9 to 4.2, checkers 0.3 to 6.1, QA 2.3 to 11.9; the one overrun was the stalled 82-min test-engineer run above, before the rule; the test engineer's box became 15 min, the others stay; R-05 measured the four later changes: test engineer 0.6 to 2.9 min, software engineer 6.4, checkers 1.0 to 6.5 on a change's diff, QA 1.4 to 2; the one overrun was a code review of a whole test area (1,637 lines, review-test-suite), 13.5 min against 10, with no hung command or question; a whole-area review or audit now gets the 20-min box, the other figures stay; R-06 measured the eight changes' 127 runs: test engineer median 1.0 min (longest 6.1), software engineer 1.7 (3.2), checkers on a diff medians 0.9 to 2.8 (longest 6.2), QA median 14.1 with two overruns, 23.8 min (add-task-notifications: three loop scenarios waiting on real due times) and about 109 min (improve-qa-runner: open exploration on haiku, L-52); the test engineer's box fell to 10 min like the other makers; QA keeps 20, since L-52 ends open exploration on haiku
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents, the time-box rule, which also lists every overrun with its cause in G2, and points to the per-role figures)
  - core: `docs/team/kpis.md` (Time boxes: the per-role figures, set at R-04 to R-06; a retro changes them there)
  - core: `.claude/skills/team-retro/SKILL.md` (Steps, step 2: count the overruns per role and set each role's time box)

## L-41 The makers may search read-only through their shell
- kind: user-correction
- status: applied
- since: 2026-11-28, the BUILD of add-workflow-script
- evidence: this Claude Code version has no Grep or Glob tool, so searching goes through Bash, and the maker guard allowed only the gates, read-only git and moves in the lane, and refused any command holding `|`, `(` or `$`, so a maker could not search at all and read whole files instead; at R-04 the test engineer's runs took 9 to 104 tool calls with 2 to 32 reads; the user: "it looks like test engineer is not permitted to use grep and glob due to bash denied to this agent. This makes the agent inefficient, likely the same is true about software engineer. That should be changed to make them more efficient"; at the G2 of add-workflow-script the Lead had left the QA engineer out (ADR-12, black-box), and the user: "by all means make all agent be able to search efficiently, there is no extra security risk, since all the agents are still the same claude code on my box"; so the QA engineer's shell gets the same one search, and its black-box rule stays an instruction (its Read tool was never hooked); the read-only reviewers have no Bash hook and keep their own search tools
- outside skills: enforced: the maker guard allows the one read-only search and refuses other commands (`scripts/guard_search.py`)
- applied in:
  - adapter: `scripts/guard_search.py` and `scripts/guard_makers.py` (the `test-bash` and `code-bash` modes); on a new project: let the maker modes allow one read-only search command (grep, find without actions, ls, cat, head, tail without -f, wc) with shell characters only inside single quotes; measure: tool calls and reads per maker run before and after
  - adapter: `docs/architecture/decisions/19-maker-lanes.md` (the dated amendment); on a new project: the lane decision states that the makers may search
  - core: `.claude/agents/test-engineer.md` and `.claude/agents/software-engineer.md` (the Bash paragraph: the one read-only search)
  - core: `.claude/agents/qa-engineer.md` (the hook paragraph: the one read-only search, never in the source or the tests)
  - adapter: `docs/team/profile.md` (Scripts, the QA guard: its `qa-bash` mode); on a new project: every agent whose shell is hooked gets the same one read-only search
  - adapter: `docs/architecture/decisions/12-advisory-agents.md` (the dated amendment); on a new project: the black-box decision says the QA agent may search outside the source and the tests

## L-42 Run the scripted steps through the workflow tasks
- kind: practice
- status: applied
- since: 2026-11-28, add-workflow-script
- evidence: at R-04 the Lead was 68% of the team's cost, and 25, 50, 37 and 56 of its 59 to 122 Bash calls per change ran a repository script or a test (fingerprint, pytest and gate calls per task group: 26, 17, 11 and 9); ADR-23 chose one standard-library script whose tasks (`red`, `green`, `verify`, `fixes`, `qa-start`, `qa-end`, `report`) do in one call what several calls did; at R-05, count the same calls per change and per task group, with level 1's floor at four Lead calls per task group (two agent starts, `red`, `green`), and feed B-73's trigger; R-05: extended once to R-06: the Lead's scripted Bash calls were 12 of 28 (choose-workflow-engine, no BUILD), 115 of 154 (add-workflow-script, which built the tasks and grew to 7 groups), 44 of 94 (review-test-suite) and 38 of 80 (tune-test-engineer-briefs), with 0, 30, 8 and 7 task calls; no change of the window ran a test-engineer and software-engineer pair with the tasks in place, so the per-group floor of four calls is still unmeasured, and B-73 waits for it; R-06: every change of the window used the tasks (`verify`, `fixes`, `qa-start`, `qa-end` and `report` at least once each; 4 to 17 task calls a change); the Lead's scripted Bash calls were 46 of 90, 73 of 160, 64 of 178, 46 of 121, 51 of 101, 30 of 61, 28 of 51 and 27 of 46 (fix-red-ids-and-qa-commands to improve-qa-runner), or 7.7 to 21 scripted calls per task group in the three changes with a maker pair, against the floor of four; the floor is not reached, so B-73's trigger fired and went to the grooming of R-06
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (BUILD steps 2 and 3, VERIFY's code review, architecture and fixes, the G2 report's watched paths and Team cost)
  - adapter: `docs/team/profile.md` (Scripts, workflow tasks: the script and its two helper modules, which are guard scripts); on a new project: one small script whose named tasks run that project's scripted steps, stopping at the first unexpected result, with a red step that expects failure and prints each failure line, named in the profile for the core skill; measure: the Lead's scripted calls per change before and after
  - adapter: `.claude/commands/qa.md` (steps 1 and 3: `qa-start` and `qa-end`); on a new project: the QA command brackets the QA agent's run with the baseline and the full pass

## L-43 The real-data guard reads Python code by its tokens, and the Lead edits with the file tools
- kind: user-correction
- status: applied
- since: 2026-11-28, the G2 of add-workflow-script
- evidence: in one session the real-data guard asked the user three times about Lead edits run as `python3 - <<'EOF'` whose string text named the product command in prose; the guard counted any word equal to the product command in Python code as running it; the Lead had been told before (L-20) to edit with the file tools, and the user: "please fix this, I dont want to constantly say yes where it should go by default"; now the product command in Python counts only as a name or at the start of a string, so prose that names it passes and a `subprocess.run([...])` of it still asks; the guard was turned off (L-47) and its code deleted by delete-real-data-guard (B-91, 2026-11-30), so the lesson lives on as the file-tools rule below
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: edit files with the file tools, not shell heredocs, L-20)

## L-44 Brief the makers with their files, sections and signatures, and cap a test-engineer run at about 8 test files
- kind: practice
- status: applied
- since: 2026-11-28, tune-test-engineer-briefs
- evidence: the review of the test suite (2026-11-28) found the test engineer's costly runs held 127k to 133k tokens of context before their first edit, against 21k to 33k for runs whose briefs named the files; one 37-file task group cost $3.55 and the 9 merged-group runs cost $7.75, 30% of the role's $25.58; the hook denied 26 commands in 6 runs with no replacement known; lint was not rerun before handing back, and a follow-up resumed a 300k-token run; at the PROPOSE interview the user extended the brief rule to the software engineer ("Both makers") and had the denied-command tables tested against the guard; at R-05, compare each maker's context before the first edit, tool calls, denied calls and cost per run with these figures, count the `Widened` lines, and feed B-84's trigger (denied calls per test-engineer run); R-05: extended once to R-06: the edited agent files load only from the next session (L-37), so the change's own test-engineer run used the old text, briefed the new way: about 28k tokens of context and 18 tool calls for one run, against the review's 127k-133k; R-06: the window's 49 test-engineer runs held a median of 25.8k tokens of context before their first edit (14.1k to 101.3k) and made a median of 20 tool calls; the 19 software-engineer runs 25.0k (14.0k to 57.3k) and 19; against the review's 127k-133k; the hook denied 49 test-engineer calls (1.0 a run; above one a run in add-task-notifications, slim-test-layers and tidy-test-support, so B-84's trigger fired), mostly chained reads, heredoc appends and `ruff` without the in-lane options, not B-84's two commands; 4 of 70 maker reports had a non-empty `Widened` line
- applied in:
  - core: `.claude/agents/test-engineer.md` and `.claude/agents/software-engineer.md` (What you read: the brief's lists and the `Widened` line; running only their own files; lint with the in-lane fixing options; the table of denied commands)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 3: each task group lists the lines the briefs copy, and the cap of about 8 test files per test-engineer run; BUILD steps 2 and 3: the `Tests:`, `Code:`, `Reuse:`, `Design:`, `Signatures:` and `Run:` lines; step 5: a follow-up goes to a fresh run; after the last group: the `Widened` lines)
  - core: `.claude/agents/qa-engineer.md` (the table of denied commands, fix-red-ids-and-qa-commands)
  - adapter: `tests/tooling/unit/test_maker_commands.py` and `STRUCTURE.md` (map: watched at G2); on a new project: test each hooked agent's denied-command table (the makers', the QA engineer's) against its guard; measure: context before the first edit, tool calls and denied calls per maker run, and denied calls per QA run, before and after

## L-45 The real-data guard sends the product to a test database instead of asking
- kind: user-correction
- status: applied
- since: 2026-11-29, the PROPOSE of fix-red-ids-and-qa-commands
- evidence: a third time after L-20 and L-43, the real-data guard asked the user about a Lead command that did not run the product (a `python -c` check whose strings began with the product command); each earlier fix narrowed what counts as a run, and the asks kept coming; the user: "I keep asking you to fix this hook so that it does not ask my permission everytime. Can you just create a separate database solely for testing purposes!?"; now a command the guard reads as running the product runs with the data home set to a dedicated test database, and the guard asks only when a command points the data home at the real one or unsets it
- outside skills: always-on: the real-data rule must hold on every call of every session, before any skill loads
- applied in:
  - adapter: `CLAUDE.md` (Safety) and `docs/team/profile.md` (Running safely): the test database every product run names; the guard that rewrote commands was turned off (L-47) and deleted by delete-real-data-guard (B-91, 2026-11-30); on a new project: a guard that protects real data sends the product to a test copy by default and asks only when a command reaches for the real data on purpose; measure: the guard's asks per session, and runs against the real data

## L-46 Keep the harness from crowding out the product
- kind: user-correction
- status: applied
- since: 2026-11-29, the VERIFY of fix-red-ids-and-qa-commands
- evidence: the user: "we are working productively but not on the product, for the last couple of days we are trying to fix the harness you are building, that is pure tech debt with the backlog of it growing and not giving us opportunity to get done with major tech debt issues and get back to new features and product fixes (and our product is extremely small to that matter), you should think and come up with a sound strategy on overcoming this stalemate"; on 2026-11-29 the source held 3,284 lines, the scripts 5,054 and the tests 24,527; about 3 of the last 14 archived changes touched the product; 31 backlog items were open; fix-red-ids-and-qa-commands grew from small to medium in one session, and its own review found two more guard holes; at R-06, compare the share of product changes and of the cost spent on them with these figures; R-06: 3 of the 8 archived changes since touched the product (reopen-and-purge, add-task-notifications, settle-database-failures), with $72.45 of the window's $148.82 (49%); wave 4's four testing changes ($61.97) ran by the user's order at the grooming of 2026-11-29; the source grew to 4,269 lines, the scripts fell to 4,834 (delete-real-data-guard removed about 1,200 lines with its tests) and the tests are 27,284; 16 backlog items are open, against 31; the plan's next three changes are product work
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (GROOM step 5: the product's changes first, harness work within a budget)
  - adapter: `PLAN.md` (the order of work: the product waves first, as the user ordered at the grooming of 2026-11-29); on a new project: cap the harness's share of the work and put the product first, and measure it as the share of changes and cost that reach the product

## L-47 No hook guards the real data; every product run names its data home
- kind: user-correction
- status: applied
- since: 2026-11-29, the VERIFY of fix-red-ids-and-qa-commands
- evidence: after L-45's rewrite, the widened real-data ask stopped the user again on the Lead's live check (a `printenv XDG_DATA_HOME` before a guarded product run, a mention of the data home that the new rule asks about); the user: "again the same issue! turn off that hook!!!"; the Lead emptied `.claude/settings.json`; the guard had asked wrongly five times across L-20, L-43, L-45 and this one, and each fix widened the parsing
- outside skills: always-on: the real-data rule must hold on every call of every session, before any skill loads
- applied in:
  - adapter: `CLAUDE.md` (Safety) and `docs/team/profile.md` (Running safely): every command that runs the product names an absolute data home in front of it; on a new project: protect the user's real data by a rule every product run follows (an explicit test data home), not by a hook that guesses from shell text, and measure: prompts per session and runs against the real data

## L-48 Keep the plan and the backlog short and easy for the user to analyze
- kind: user-correction
- status: applied
- since: 2026-11-29, the BUILD of reopen-and-purge
- evidence: the user: "after we are done with this item, groom the backlog and plan, move done items to Done bin, make sure both files up to date, conform to our strategy, easy to analyze by me"; on 2026-11-29 `PLAN.md` held 260 lines, about 110 of them in "Changes to this plan", and `BACKLOG.md` held 31 open items whose `why` lines ran to several hundred words; at R-06, ask the user whether the files read quickly and compare their sizes with these figures; R-06: `PLAN.md` holds 174 lines with a five-line summary first, and `BACKLOG.md` 16 open items in about 130 lines; the grooming brief of R-06 asked the user whether they read quickly; the user approved the brief, which recommended keeping the layout, without asking for a change
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (GROOM step 6: the plan readable in a minute)
  - adapter: `PLAN.md` (How the plan is kept: a short summary first, the open work in order, the history kept short); on a new project: keep the working plan readable by the user in a minute, with the decisions they need first, and measure it by asking at each grooming

## L-49 Park a low-priority backlog item instead of dropping it
- kind: user-correction
- status: applied
- since: 2026-11-29, the grooming after reopen-and-purge
- evidence: the Lead's grooming brief dropped six tooling items with no blocking trigger (B-40, B-48, B-73, B-84, B-90, B-92), by the course L-46 set; the user: "do not drop entirely the backlog items, just deprioritize (park) them, reorder waves ... make testing improvement items, which are not part of other waves into wave 4"
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (section 7, GROOM, step 2: drop only an item whose trigger can no longer fire or that later work settled; park the rest); on a new project: keep every deferred idea in the backlog, parked with a "comes back when", unless it can no longer apply

## L-50 Build a whole wave as one change and review it once (experiment)
- kind: user-correction
- status: applied
- since: 2026-11-29, the INTAKE of add-task-notifications
- evidence: the user: "as an experiment, lets do the entire wave 1 (not item by item), run reviewers (including architect) for the entire wave, also downgrade code reviewer model to sonnet high for this run (experimentally)"; wave 1 held decide-notifications (B-70, medium, $8-16, 20-45 min) and add-task-notifications (B-07, large, $22-40, 25-70 min), $30-56 and 45-115 min together as two changes; at R-06, compare this change's cost, time and escaped findings with the two rows' estimates, and the sonnet / high code review's accepted and escaped findings with the opus / high runs of the window; R-06: add-task-notifications cost $26.41 and took 78 min from G1 to G2, against $30-56 and 45-115 min for the two separate rows; nothing about it escaped (D-12 was found and fixed in its own VERIFY, and no later defect points at it); the sonnet / high code review raised 8 findings with 3 majors, all real, two found by no other reviewer, at $0.41 a run against opus / high's $0.79 to $1.02 a run in the window; one change is not enough to move a tier, so the default stays; folding a wave stays a choice the user makes at a grooming
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (section 7, GROOM, step 4: a wave folded into one change when the user asks)
  - adapter: `PLAN.md` (Done: add-task-notifications, one row for B-70 and B-07); on a new project: when the user asks, fold a wave's dependent changes into one OpenSpec change with one G1, one VERIFY (every reviewer and the architect over the whole diff) and one G2, and measure: cost and time against the sum of the separate estimates, and findings that escape the single review

## L-51 Run a whole wave unattended, with the Lead at the gates (experiment)
- kind: user-correction
- status: applied
- since: 2026-11-30, the INTAKE of speed-up-test-suite
- evidence: the user: "I want you to cover the entire wave 4 at one run while I am busy with something else. So first do a good interview if needed to ask me about anything relevent and then you will on wave 4 by yourself"; in the interview the user chose: the Lead approves G1 and accepts G2 of each change itself and closes it (commit, archive, commit); an escalation that is reversible and inside the wave takes the Lead's recommendation and is listed under "Decisions made for you"; the architect decides how the coverage gate holds when an area's test set is skipped (B-78); no spending cap; wave 4 held four changes estimated at $67-122 and 125-280 min; at R-06, compare the wave's cost, time and escaped findings with those estimates, and ask the user whether any decision the Lead made alone had to be undone; to reproduce on a new project: when the user asks for an unattended run, interview first, record which gates the Lead may pass alone and how escalations are handled, keep every acceptance report as if the user would read it, and measure decisions the user later reverses; R-06: wave 4 cost $61.97 (13.31, 12.16, 13.42 and 23.08) against $67-122, and its four G1-to-G2 spans took about 360 min against 125-280, over because of one QA run of about 109 min (L-52); nothing escaped any of the four so far; the Lead took 13 decisions alone, listed under `Decisions made for you`; the user corrected one practice during the run (L-52), and the grooming brief of R-06 asked whether any decision had to be undone; the user approved the brief without naming one; the authorization covered wave 4 only and has lapsed
- outside skills: authority: a standing authorization the user gave for one wave; the roster records it
- applied in:
  - core: `docs/team/roster.md` (Standing authorizations, the wave-4 entry)

## L-52 Do not give the QA engineer on haiku open exploration
- kind: user-correction
- status: applied
- since: 2026-11-30, the VERIFY of improve-qa-runner (wave 4, L-51)
- evidence: the user: "you seem to have given qa engineer the task of exploration during this run. It's too limited to do fast efficient explorations, you should not charge agents running on haiku with exploration tasks"; in wave 4 every QA brief asked the haiku QA engineer to explore: runs took 13 to 15 minutes in the first three changes, and R-30 (improve-qa-runner) took about 109 minutes and 242 tool calls against a 20-minute time box; the exploration also produced false leads the Lead had to check (R-28 said QA-017 would fail from 1 December; it had checked titles only since R-25) and grew the scripted pack from about 333 s to 541 s
- applied in:
  - core: `.claude/skills/exploratory-testing/SKILL.md` (Scope of a run)
  - core: `.claude/agents/qa-engineer.md` (What you do on each run, step 2: cover the gaps the brief names; explore only when the brief asks)
  - adapter: `.claude/commands/qa.md` (step 2: the Lead names the gaps to cover; no open exploration on haiku); on a new project: the QA command's brief names the gaps for a QA agent on the cheapest tier and asks for exploration only on a tier the roster raises it to; measure: the QA run's minutes and tool calls against its time box

## L-53 Run the rest of a wave unattended, with every PROPOSE question asked up front
- kind: user-correction
- status: applied
- since: 2026-12-01, the INTAKE of close-spec-gaps
- evidence: the user: "work on items 1 to 4 in order we agreed, autonomously, as I am going to sleep. Ask me any questions right away on all these items"; in one interview before the first change the user chose: the Lead passes G1 and G2 of close-spec-gaps, check-hook-startup, polish-task-id-form and split-due-expressions and closes each, as under L-51; after the fourth, retro R-07 and the grooming up to its plan brief, then stop; no spending cap; no push; and the product questions of all four changes (the prompt's line always ended before an error, a hint, with exit status 2, when a task ID comes before a command name, the first instant of an autumn overlap, and more lazy imports before recording a new RK-01 figure); the four changes are estimated at $51-98 and 90-210 min; to reproduce on a new project: when the user leaves several changes to an unattended run, ask every change's PROPOSE questions in the first interview, since no later answer will come; measure at R-07: cost and time against the estimates, questions that arose later and were decided by the Lead, and decisions the user reverses; on 2026-12-02 the user added to R-07's scope: "in the scope of R-07 analyze the time spends on different types of agents and activities and present as graphs. Choose the granularity levels to pinpoint the trends - where big pieces of time go during work on a change. Specifically show times to run tests and scenarios (by type of test, by area, the outliers)"; for the output the user chose SVG charts drawn with plain Python under `docs/team/retro/R-07/`, linked from the R-07 retro-log entry, and the same charts on one private artifact page; R-07: the four changes cost 57.91 against 51-98 and took 217 minutes against 90-210 (over by QA runs); nothing escaped; the Lead took 11 decisions alone, each listed under `Decisions made for you`; the authorization covered these four changes and has lapsed
- applied in:
  - core: `docs/team/roster.md` (Standing authorizations, the entry for the rest of wave 3)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 2: every question of an unattended run asked in the first interview)

## L-54 Work in parallel with the agents and explore ahead instead of idling
- kind: user-correction
- status: applied
- since: 2026-12-02, the VERIFY of polish-task-id-form (unattended run, L-53)
- evidence: the user asked "what are you doing while waiting on the other agents or test runs", and the Lead answered that it had mostly been waiting for notifications, since the QA guard forbids changes outside `qa/` while QA runs; the user then said: "in general try to parallelize work yours and agents, when idle do exploration for next changes and other research on the backlog to better estimate the scopes, sketch the plans and decisions, identify the interdependencies and boundaries"; in close-spec-gaps and polish-task-id-form each full QA pass took about 12 minutes and each review round about 4, during which the Lead mostly waited; to reproduce on a new project: while agents or long runs work, the Lead drafts in a scratch area what the running work does not guard; measure at R-08: the Lead's idle waits per change (from the transcripts' timestamps) and how often a draft made in a wait was used; R-08: the Lead's waits on running work were at most 3 to 4 minutes each from the trial on (8 to 9 before it), 10 to 26 minutes in all per session, cut by the status timer; one breach (close-spec-review-findings' P-1: the Lead edited `tasks.md` while three test-engineer runs worked), caught by the runs' fingerprint checks; waits went into backlog items, briefs and the next step's records (add-team-kpis' B-123 and B-124 were written during a prompt audit); the drafts themselves are not recorded, so how often one was used was not measured
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents: never idle while agents or long runs work)

## L-55 Stop each time box when its run reports
- kind: user-correction
- status: applied
- since: 2026-12-02, the VERIFY of speed-up-qa
- evidence: the Lead started a `sleep 600` timer with every agent run (L-40) but never stopped one when its run reported, so each one ran on and later woke the Lead with a "time box ended" notice for a run long finished, and the Lead answered each; the user said: "you seem to run time boxes without control that the agent you time boxed already finished and you are waiting on an empty time box for no reason"; to reproduce on a new project: when an agent run reports, stop its timer in the same turn (the harness's stop-task tool on the timer's shell ID); measure at R-08: stale time-box notices per change (from the transcripts); R-08: of the time boxes started in the window, 2 ran out on a run long finished, both in speed-up-qa's session that gave rise to the lesson; none of about 110 started in the later sessions ran out (each was stopped with the stop-task tool or `pkill -f "^sleep 600$"` when its run reported)
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents, the time-box rule: stop the timer when its run reports)

## L-56 Report a long run's status about every 3 minutes
- kind: user-correction
- status: applied
- since: 2026-12-02, the VERIFY of speed-up-qa
- evidence: during the review reruns of speed-up-qa the Lead went quiet for minutes at a time while agents, gate runs and QA packs worked, and the user saw nothing until a run reported; the user said: "also when you run long-running tasks make sure to regularly reports their statuses"; to reproduce on a new project: keep one short status timer (`sleep 180` in the background) for all the work in flight, and when it ends post one line (what runs, for how long, what comes next) and start the next, stopping it when the last run ends; measure at R-08: the longest silent stretch per change while a run works (from the transcripts); R-08: silent stretches of over 5 minutes while work ran were 8, 10 and 14 minutes before the lesson; after it, one of 6 minutes (build-notifier, a 5-minute foreground command), and every other gap over 5 minutes between the Lead's lines was a wait for the user (an interview) or a session's end
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents, the time-box rule: a status line about every 3 minutes)

## L-57 The user's acceptance is the request to commit
- kind: user-correction
- status: applied
- since: 2026-12-02, the whole-spec review after speed-up-qa
- evidence: the user accepted the review's 8 findings as proposed, and the Lead recorded the decisions and B-119 but left them uncommitted and asked whether to commit, since the project instructions say to commit only on request outside the lifecycle's "accept"; the user said: "commit then groom (for the future, typically, my acceptance means also you should commit)"; to reproduce on a new project: when the user accepts a result the Lead asked them to decide (review decisions, a grooming's plan, a record), commit what that acceptance settles in the same turn; pushing waited for the user until L-64; measure at R-08: questions of the form "should I commit?" after an acceptance (from the transcripts)
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: an acceptance is the request to commit)
  - core: `.claude/commands/spec-review.md` (step 5: commit when the user accepts the decisions)

## L-58 Watch every long request, and say when it ends
- kind: user-correction
- status: applied
- since: 2026-12-02, the G1 of build-notifier
- evidence: the G1 brief of build-notifier proposed starting the watchdog at "apply", "accept", "approve" and a fix to make; the user answered: "apply, but make sure the watchdog is also started on start next and equivalent, Overall, if I asked for a long running task and it finishes or stucks I should be notified"; to reproduce on a new project: when a request of the user's starts work that will run without them (a lifecycle go-ahead, "start next", or any long task), start the watchdog first, and end that work with a notice whether it finished, waits at a gate or is blocked; the idle hook and the watchdog's hang rule catch a notice the Lead forgets; measure at R-08: long requests that ended without a notice, and alerts that came while the team was working (from the transcripts and healthchecks.io's log)
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change, Notices)
  - adapter: `CLAUDE.md` (Workflow, Notices); on a new project: one line in the project instructions so the rule holds outside the lifecycle too

## L-59 Show a notebook as a running server, linked for the host's browser
- kind: user-correction
- status: applied
- since: 2026-12-03, the G2 of add-team-kpis
- evidence: asked "give me the notebook with current kpi values before acceptance", the Lead re-ran the notebook and pasted its KPI table into the terminal; the user answered: "when I am asking to show me the notebook that means you provide the link to it running using the notebook kernel, so I could open it correctly in my browser on the host (windows)"; to reproduce on a new project: when the user asks to see a notebook, refresh it, start a notebook server on the project's environment in the background, check that the page answers and the notebook runs in the server's kernel, and give the link with its token; measure at R-08: requests to see a notebook answered without a link
- outside skills: always-on: a request to see a notebook can come at any time, outside every skill
- applied in:
  - adapter: `CLAUDE.md` (Workflow); on a new project: one line in the project instructions naming the command that serves the notebooks
  - adapter: `notebooks/README.md` (Open it); on a new project: the serve command with the address the user's browser reaches

## L-60 Review a notebook's look with the UX reviewer before showing it
- kind: user-correction
- status: applied
- since: 2026-12-03, the G2 of add-team-kpis
- evidence: add-team-kpis put a KPI table and an outlier list into the analytics notebook as printed text, and no UX review ran (the UX rule covered only the product's text paths); opened in Jupyter Lab, the table showed as raw Markdown and the outliers as lines of uneven length; the user: "the KPI section shows a broken table (markdown table output is not formatted into proper table), the output in outliers is almost unreadable (visualization is not thought out well, just textual output of different length, hard to read). you should use UX reviewer to make the notebook look good and visually appealing when you put new stuff into it"; to reproduce on a new project: when a change adds or changes what a notebook shows, run the UX reviewer on the rendered sections before G2; measure at R-08: notebook changes accepted without a UX review, and presentation complaints at G2
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (VERIFY, UX)

## L-61 Delegate the reading, measuring and drafting; the Lead judges
- kind: user-correction
- status: applied
- since: 2026-12-03, the grooming after retro R-08
- evidence: retro R-08 took the Lead 64 minutes and 153 calls with no agent: 53 calls read and searched records and transcripts, and a transcript-measuring script was rewritten four times in the Lead's context; in the window the Lead was 70% of the cost (69% to 73% in every window since R-02) while three makers worked, because a Lead call re-reads a context of about 220,000 tokens on opus (add-team-kpis' session: 564 calls, of them 121 reads, 45 edits and 84 timers, stops and workflow steps; notebook-analytics': 872 calls), about ten times a sonnet agent's call; the user: "explain, why despite introducing additional makers agents and having full scale team under your command, you still spend 70% by yourself. I asked you previously to delegate work, but you seem to be greedy to do it yourself"; to reproduce on a new project: the Lead hands every gathering of figures, reading across many files and first draft of a record to an agent on a cheaper tier with a brief that names what to return, and keeps the judgments; measure at R-09: the Lead's share of cost, its calls per change, and the share of its calls that read or search; R-09: applied: the drafter ran 33 times in the window and took the gatherings, PROPOSE drafts and CLOSE bookkeeping; the Lead's share fell from 68% to 64% (the target, at most 50%, still not met; B-141 measures it by phase for B-129's check at R-10); its read share stayed at 21% (3,411 calls over 13 sessions); R-10: applied, the target still not met: the drafter ran 37 times and the Lead's share rose to 68% (KPI window 51-58), read share 21% (2,413 calls over 12 sessions); by phase (B-141's `measures`), VERIFY held about 36% of the Lead's cost, BUILD 21%, PROPOSE 12%, rituals 12%, G2 9% and CLOSE 9%: wave 12's changes edited skill text, which no maker lane writes, so the Lead made the review and prompt-audit fix rounds and ran the mutation checks in its own context (check-skill-standard's acceptance: four mutation rounds); B-161 places a fix; B-129's count (ADR-35 rule 4) came to 6.0 pooled, 1.7 to 10.5 per change, median 8, after rule 4's VERIFY marker stopped working (the drafter's PROPOSE snapshot is now a change's first `review diff` row), so it was counted from the red check to the first full gate
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents: delegate the reading, measuring and drafting)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting agents: work in parallel)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 1: a wider question)
  - core: `.claude/skills/team-retro/SKILL.md` (step 1: the gathering goes to one agent)
  - core: `.claude/agents/drafter.md` (the drafter, an agent that drafts in place in its lane; ADR-34)
  - core: `scripts/team/team_lib/lead_measures.py` (the agent costs script's `measures`: the Lead's transcript measures for R-09)

## L-62 Run the rest of wave 7 unattended, with a due grooming up to its plan brief
- kind: user-correction
- status: applied
- since: 2026-12-04, the INTAKE of close-spec-review-findings-2
- evidence: the user: "work on wave 7 except the last item (test sets) unattended. If any interview needed do it before work"; in one interview before the first change the user chose: the Lead passes G1 and G2 of close-spec-review-findings-2, show-red-import-error, trim-review-diff and warn-unread-transcripts and closes each, as under L-53; no spending cap; no push; a grooming that falls due during or after the run is run up to its plan brief, which stays the user's; close-spec-review-findings-2 needed no product question, since the findings were accepted as proposed at the spec review and probes on a throwaway data directory showed the product already behaves as each proposal says; the four changes are estimated at $20-43 and 70-155 min; to reproduce on a new project: as L-53, and probe the product before the interview so that its questions are only those the code does not answer; measure at R-09: cost and time against the estimates, questions that arose later and were decided by the Lead, and decisions the user reverses
- applied in:
  - core: `docs/team/roster.md` (Standing authorizations, the entry for the rest of wave 7)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (PROPOSE step 2: the product probed before the first interview of an unattended run)

## L-63 A location a copy may change is read from the map, not written in code
- kind: user-correction
- status: applied
- since: 2026-12-05, G2 of move-team-records
- evidence: at G2 the Lead reported the two record folders as constants in `scripts/team_lib/records.py`, tied to the map by a test, and gave as the reason that scripts should not depend on a Markdown file; the user: "How reusable is that to put [paths] into the Python file? It's not quite reusable, right? So it's better to have [paths] in a config file"; the Lead found its reason weak (`lane_ops.py` and `flow_steps.py` already read the map at run time) and proposed the map itself as that configuration, since a separate file would name the same paths twice; the user chose to do it in the change before accepting; the architect's draft had rejected run-time reading, and the interview's split option had asked for it; to reproduce on a new project: when a decision fixes where the team's records or files live, read the place from the map's key at run time; measure at R-09: core scripts that write a project path
- applied in:
  - core: `.claude/skills/architecture-decisions/SKILL.md` (The record: a location a copy may lay out differently is read from its map key)
  - adapter: `docs/architecture/decisions/38-team-core-copy.md` (rule 5: the map's `run records` and `team folder` keys name the folders); on a new project: the decision that places the team's records names their map keys

## L-64 The user's acceptance is also the request to push
- kind: user-correction
- status: applied
- since: 2026-12-07, G2 of publish-on-github
- evidence: the project went public on GitHub in publish-on-github (24e7191, the first push), and its G2 report asked whether to push the CLOSE commits, since L-57 made an acceptance the request to commit but left push for its own request; the user answered: "accept and push. in the future push by default when accepted"; to reproduce on a new project: once the repository has a remote, push after the commits an acceptance asks for; measure at R-10: an acceptance whose commits stayed unpushed at the end of its turn; R-10: applied: the window's ten acceptances (eight G2 closes and the groomings 2139613 and 33e2bb4) are all on `origin/main`, and at the retro nothing stood ahead of the remote; the timing inside each turn was not measured
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: an acceptance is the request to commit and push)
  - core: `.claude/skills/change-lifecycle/SKILL.md` (CLOSE: push after step 6)
  - adapter: `.claude/commands/spec-review.md` (step 5: commit and push when the user accepts the decisions); on a new project: the review command commits and pushes the decisions the user accepts
  - adapter: `CLAUDE.md` (Workflow: after an acceptance, commit and push); on a new project: the project instructions say that an acceptance is also the request to push, once the repository has a remote
  - core: `docs/team/roster.md` (Standing authorizations: push after an acceptance)

## L-65 A backlog or plan edit the user asks for is committed and pushed
- kind: user-correction
- status: applied
- since: 2026-12-07, after publish-on-github's CLOSE
- evidence: the user asked for a new backlog item (B-143, research best-of-breed skills). The Lead added it to the backlog and the plan, left both uncommitted because an added item is not an acceptance (L-64), and asked whether to commit and push. The user answered: "when you add or modify an item in the backlog and/or plan on my request, by default commit and push it". To reproduce on a new project: commit and push a requested backlog or plan edit in the same turn, those files alone. Measure at R-10: a requested backlog or plan edit left uncommitted at the end of its turn. R-10: applied: the five requested edits of the window (af8798e, 5968f68, 019ea61, bf67b06, a321241) were committed and pushed, and no backlog or plan edit stood uncommitted at the retro
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change: a backlog or plan edit the user asks for is committed and pushed)
  - core: `docs/team/roster.md` (Standing authorizations: commit and push a requested backlog or plan edit)
  - adapter: `CLAUDE.md` (Workflow, Backlog: a requested edit is committed and pushed); on a new project: the project instructions' backlog rule says a requested backlog or plan edit is committed and pushed in the same turn

## L-66 Run light-lane wave 9 unattended, pushing each commit, up to a grooming's plan brief
- kind: user-correction
- status: applied
- since: 2026-12-07, the INTAKE of keep-tests-off-real-records
- evidence: the user: "run wave 9 by yourself"; in one interview before the first fix the user chose: the Lead makes and commits the three light-lane fixes keep-tests-off-real-records (B-140), fix-kernel-test-timeouts (B-137) and print-retro-figures (B-141) in plan order, with no spending cap, then runs the grooming that falls due (no planned change left) up to its plan brief, which stays the user's; each commit is pushed as it lands, although a light-lane commit is not an acceptance (L-64); B-137's fix may cost the full gate any time that makes the kernel tests reliable, reported at the end; the three are estimated at $10-22 and 60-120 min; to reproduce on a new project: as L-62, and settle in the first interview whether the run pushes and how much gate time a fix may cost; measure at R-10: cost and time against the estimates, questions that arose later and were decided by the Lead, the gate time B-137 added, and decisions the user reverses; R-10: the three fixes cost $17.85 (agents $7.53, the Lead's session $10.32) against $10-22 and took about 81 minutes against 60-120 (71af161); the Lead decided two questions alone (b458765: the 300 s start-up timeout, and accepting the timeout test's extra gate time); B-137 added about 5 s to the gate's pytest; the user reversed nothing; the authorization covered wave 9 and has lapsed
- outside skills: authority: the user's standing authorization for this one unattended run, which the roster records
- applied in:
  - core: `docs/team/roster.md` (Standing authorizations, the entry for wave 9)

## L-67 Keep the plan and the backlog readable: finished waves leave, history is trimmed, open items follow the plan
- kind: user-correction
- status: applied
- since: 2026-12-07, after research-team-skills' CLOSE and the whole-spec review
- evidence: the user: "explain me why plan MD and backlog MD look outdated ... I can see old items not moved to done and old waves present"; the files held every new item, but six finished waves (41 done rows) stood above the open waves, the plan's Done table had not grown since 2026-12-04, "Changes to this plan" ran to about 118 lines against L-48, and parked items stood between planned ones in the backlog's open list; no step said when a finished wave leaves the plan. The user chose to tidy both files now and to add the step to CLOSE; to reproduce on a new project: at every CLOSE, move a finished wave's rows to the plan's Done table, trim the plan's history to the latest day, and keep open items in the plan's order; measure at R-10: a CLOSE that leaves a finished wave in the plan, or the plan's history longer than one day's entries; R-10: applied: the six CLOSEs after the lesson (c06b98e to 8fd774a) left no finished wave in the plan and one day of history each; the three before it (71af161, 4591417, 5924b66) left four to six finished waves and five days
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (CLOSE step 5 and the light lane: a finished wave moves to the Done table, "Changes to this plan" is trimmed and the open items follow the plan's order; GROOM step 6 the same)
  - adapter: `PLAN.md` ("How the plan is kept": a finished wave's rows move to the Done table; the history keeps the latest day's entries); on a new project: the work plan's own rules say the same
  - adapter: `BACKLOG.md` (header: open items stand in the plan's order); on a new project: the backlog's header says the same

## L-68 Update the user on the team's KPIs now and then
- kind: user-correction
- status: applied
- since: 2026-12-07, add-skill-authoring-skill's VERIFY
- evidence: the user, while asking for a performance review of every agent tied to the KPIs (B-156): "By the way, do not forget to update me on our KPIs now and then"; the KPIs were shown per change at G2 and per window only at retros (the analytics notebook), so a stretch of changes between retros passed with no window figures; to reproduce on a new project: end every CLOSE's message with the newest window's KPI line, each KPI not met with its cause, and any KPI that crossed its target since the window before; measure at R-10: a CLOSE whose message has no KPI update; R-10: applied: each of the five CLOSEs after the lesson (add-skill-authoring-skill to check-skill-standard) gave the KPI update in its message, by the session transcripts
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (CLOSE: end the message to the user with a KPI update)

## L-69 Never skip a phase or a phase file's read unless the user asks, and enforce it with a hook
- kind: user-correction
- status: applied
- since: 2026-12-08, split-change-lifecycle's G1
- evidence: the user, approving split-change-lifecycle at G1: "make sure the lead never skips a phase nor reading the phase file (unless explicitly asked by me), see if it can be enforced by a hook or another strong means"; the split moves each phase's steps out of the always-loaded core, and RK-47 rates the Lead acting on a phase from memory medium/medium; to reproduce on a new project: keep the reading rule in the process skill's core and port the phase guard, a hook that holds a phase's steps until its file is read in the session (again after a compaction) and a gate's steps until the phase before it has passed, with the user's own words as the only override; measure at R-10: the phase guard's denials per change, and any phase step taken without its file read; R-10: applied: split-change-lifecycle had three denials, each as designed (its acceptance and the transcript), and check-skill-standard none; both sessions read every phase file they ran, again after the compaction; the guard missed one verify run chained after other commands (check-skill-standard F-P1), which B-159 holds
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Phase files: the reading rule, the phase guard and the user's override)
  - adapter: `.claude/settings.json` (the four hooks that run the phase guard, profile: Scripts; ADR-42); on a new project: port the guard and its hooks with the guard scripts, and keep its step table equal to how the process skill runs each step

## L-70 Run the rest of wave 12 unattended, pushing each accepted change
- kind: user-correction
- status: applied
- since: 2026-12-08, the INTAKE of calibrate-estimates
- evidence: the user: "do the rest of wave 12 by yourself"; in one interview before the first change the user chose: the Lead passes G1 and G2 of calibrate-estimates (B-148), offload-verify-checks (B-161), tune-team-skills (B-150, B-151, B-152) and research-debugging-skill (B-153), closes each and pushes it (L-64), with no spending cap; a reversible escalation inside these four takes the Lead's recommendation under `Decisions made for you`; calibrate-estimates gets a script that prints the estimate misses and the bias ratio (a devops task group); offload-verify-checks runs the mutation checks on a general-purpose agent on sonnet in an isolated worktree, no new agent file, and the user added: "based on the actual executions later on assess the need to introduce an agent or move the model down"; research-debugging-skill's proposals go to the backlog under "Not yet placed", and a grooming that falls due runs up to its plan brief and stops; the four are estimated at $19-40 and 90-180 min; to reproduce on a new project: as L-62 and L-66; measure at R-11: cost and time against the estimates, questions the Lead decided alone, and decisions the user reverses; R-11: the four changes' agents cost $8.18 and their one Lead session (f5ebfe23, which also held the grooming's tail and the whole-spec review) $18.09, about $26 against $19-40; G1 to G2 took 54 minutes in all against 90-180 (about 71 minutes of wall clock); the Lead decided 9 reversible questions alone under `Decisions made for you`; the user reversed none; the authorization covered wave 12 and has lapsed
- outside skills: authority: the user's standing authorization for this one unattended run, which the roster records
- applied in:
  - core: `docs/team/roster.md` (Standing authorizations, the entry for the rest of wave 12)

## L-71 Brief the user in, and keep what decides in full colour
- kind: user-correction
- status: applied
- since: 2026-12-08, during the unattended run of wave 12 (B-164); applied by improve-user-interviews, 2026-12-09
- evidence: the user: "when you are asking about a specific backlog item, risk, adr, etc. provide a short summary of it and the context (brief me in) ... when applicable, provide quick examples along with the options ... when you see deeper clarification could be of use to you, don't hesitate to make a multi turn interview ... the text of descriptions of the options is too dark, too blured (I have [an eye condition])"; the question tool shows an option's description dim and the team cannot set its colour; in the interview of 2026-12-09 (itself written this way) the user chose key words in the labels, plain chat questions for long options, and examples in the question text, and declined help with a Claude Code theme
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change, Asking the user; INTAKE and PROPOSE step 2 and the G1 brief's Open questions; G2, Decisions for you; GROOM step 5, the plan brief's Questions)
  - core: `.claude/skills/team-adoption/SKILL.md` (the profile's round of questions)

## L-72 A light-lane fix with nothing for the user is closed and pushed unasked
- kind: user-correction
- status: applied
- since: 2026-12-09, after settle-guard-prompt-words (B-159)
- evidence: settle-guard-prompt-words, a light-lane fix, ended with the gates passed and every finding fixed or dismissed; its close commit and push were sent as one shell call, and the auto-mode check denied the call, push included, since no acceptance had asked for a push (L-64); the Lead committed the close and left the push to the user, who said "push", then: "for light lane, when accept is not expected from me, push and close yourself by default. if the hook prevents it, fix it. but do not make this exception too loose!"; the denial came from Claude Code's auto-mode check, not a project hook; the fix is the user's standing authorization written in the project instructions, the process skill and the roster, with its limits, and no permission rule (whether the auto-mode check then lets such a push through is a hypothesis until one goes through unasked); to reproduce on a new project: write the rule where the auto-mode check and the Lead both read it (the project instructions), bounded to a light-lane fix that ends with nothing for the user, a plain push of its own commits, no force and no other branch or remote; measure at R-11: a light-lane fix left unpushed at the end of its turn with nothing for the user, a light-lane push made while something waited for the user, and an auto-mode denial of such a push; R-11: the one light-lane fix after the lesson, write-qa-log-heading, was closed and pushed unasked in its own turn (`95b102c..216741a`) with nothing waiting for the user, and the auto-mode check let the push through, so the hypothesis held once; no fix was left unpushed and no push was made while something waited; the two denials of the window came before the rule was written (settle-guard-prompt-words' close, and the lesson's own commit)
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Rituals, Light lane: the close and the push; Starting a change, the push bullet)
  - core: `docs/team/roster.md` (Standing authorizations: push a light-lane fix with nothing for the user)
  - adapter: `CLAUDE.md` (Workflow: the light-lane exception to "commit or push only on request"); on a new project: write the same bounded exception into its project instructions, where the auto-mode check reads it

## L-73 A start that names no change shows the plan's choice; several picks run unattended
- kind: user-correction
- status: applied
- since: 2026-12-09, the PROPOSE of choose-what-to-start (B-173)
- evidence: the user, during qa-exact-clock's VERIFY: "if I prompt like start <name of the next item> start work on it just like now, but if I prompt simply start or start next or similar, provide me with a multi-choice page to select, what to start next (one or more items), the items on the page must be sorted as in plan, with the default set to the next item in the plan, and the items must hold name, description, estimates to support my selection"; in the interview of 2026-12-09 the user chose a numbered list in chat text over the question tool's dialog (which holds 4 options, with their details dim) and an artifact page (which cannot send the choice back), the parked items listed and selectable after the plan's rows, and several picks run fully unattended as the runs of L-51, L-53 and L-70 were, rather than a queue that still stops at each gate; the Lead took from those runs the handling of escalations, of rituals that fall due and of items not yet placed; the evals' baseline on the old text took the plan's `next` row at a bare "start" with no list, and planned a stop at G1 for a run of picks; at G2 the user chose that a pick made while another change is in progress sets that change's row back to `planned`, its change folder kept ("1a accept"); to reproduce on a new project: write the choice where the process skill's INTAKE is read, and the run's authorization in the roster and the project instructions, bounded to the picks of one run; measure at R-11: bare starts answered without the list, runs whose picks ran out of the list's order, and decisions the user reversed after a run (RK-49); R-11: the one bare "start" after the change (2026-12-09, the retro's session) was answered with the numbered list, the due retro named above it, and a `Start: adhoc` notice; no run was picked yet, so the run's measures carry to R-12; R-12 (window 2026-12-09 to 2026-12-11): 7 bare starts, 6 answered with the numbered list and a numeric pick (one start interrupted before the list), two runs of 5 changes each ran unattended to their last CLOSE; runs out of the list's order: the pick "5-9" of the morning of 2026-12-11 and "start 9" on 2026-12-09, both the user's own order; no decision reversed after a run
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Phase files, the INTAKE and PROPOSE row; INTAKE and PROPOSE: Choosing what to start, and step 1; CLOSE: the picked run; Rituals; Starting a change, the fresh session and Notices)
  - core: `docs/team/roster.md` (Standing authorizations: a run the user picks at a start that names no change)
  - adapter: `CLAUDE.md` (Workflow: the Lead's acceptance in a picked run commits and pushes as its interview said; Notices); on a new project: write the same bounded rule into its project instructions, where the auto-mode check reads it, and measure it as above

## L-74 Retros every 10 changes, each with a performance review of the agents and the Lead
- kind: user-correction
- status: applied
- since: 2026-12-09, the PROPOSE of add-performance-review (B-156)
- evidence: in the interview the user made the performance review a step of every retro and added: "also let's run retros every 10 changes instead of 8 to balance on extra cost and time"; then chose the KPI windows of 10 changes too, so a retro covers one window; the cadence was 4 until 2026-11-29 and 8 since; to reproduce on a new project: when a recurring ritual gains a costly step, widen its interval in the same change and keep the KPI windows equal to it; measure at the first retro with a review: the review's cost (`report --change retro-nn`) against the retro's own, and whether 10 changes still give each reviewed agent 4 or more changes of runs; R-12, the first retro with a review: the review cost $10.78 in 17 agent runs (9 performance-reviewer runs $8.77, 8 self-evaluations $2.01; `report --change retro-12`), 3.4% of the window's $319.70; 10 changes gave 8 roles 4 or more changes of runs, so 9 subjects with the Lead
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Rituals, the retro row; 6. LEARN)
  - core: `.claude/skills/team-retro/SKILL.md` (when it is due; step 6, the performance review)
  - core: `scripts/team/team_lib/estimate_bias.py` (`WINDOW = 10`, the KPI table's and `bias`'s window)

## L-75 A tool the stack evaluator picks is tried on the project, beside its fallback, before the proposal relies on it
- kind: user-correction
- status: applied
- since: 2026-12-10, the PROPOSE of add-code-metrics (B-186)
- evidence: the stack evaluator recommended radon with medium confidence (last release 2023-03, documented to Python 3.12) and a spike; asked to choose, the user answered: "option 1 but doublecheck with its fallback on the actual runs to determine if it works ok. also you may look at the non-python options for these tools, which can be installed locally or system wide. The reliable quality of metrics with reasonable speed of execution is a priority"; the trial (a scratchpad agent, 6.5 min) ran six tools on the whole tree and on two old trees against a count of our own, and found what the desk comparison could not: scc's blank lines far off, tokei's newest release without a binary, radon's output not byte-stable, and the project's complexity gate counting far less than the standard definition; to reproduce on a new project: when a change adopts a tool, run the pick and its fallback on the project in the scratchpad before the proposal is drafted, and measure whether the trial changed the pick or the design
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (1. INTAKE and PROPOSE, step 2 in its `propose.md`: a tool the change adopts)

## L-76 Every product command carries its absolute data directory inline; a mid-run notice restarts the watchdog
- kind: lesson
- status: applied
- since: 2026-12-13, the VERIFY of refine-due-time-refusal
- evidence: re-recording the demo, the Lead chained `sed -i ... && cd $S && export XDG_DATA_HOME=...; <loop of product commands>`; the no-op `sed` failed, so the `export` never ran and the 10 commands after the `;` ran on the user's real database: one task added (`#5 demo`), nine refusals and reads; the Lead escalated, and on the user's answer ("b, then continue") ran the product's remove command on that task once, leaving the task in the bin; the project instructions already showed the inline form, which no failure upstream can strip; the same escalation notice stopped the watchdog while the QA engineer and a mutation run still worked, until the user's answer; at G2 the user accepted the lesson and its rule (decision 2); to reproduce on a new project: write the inline-path rule where the demo step is read, and measure at the next retro: product commands run without an inline data path in the Lead's transcripts, and unattended stretches without a watchdog
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (3. VERIFY, the Demo bullet in its `verify.md`; Starting a change, Notices)
