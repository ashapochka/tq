# Design: add-subject-matter-expert

## Interview

Asked 2026-12-07, one round; the answers:

1. **Tier:** opus / medium (recommended, chosen).
2. **When:** PROPOSE of product changes (recommended), groomings that place product items
   (recommended), the spec review of a product change's delta, and a `/consult` command, all
   chosen. The user added, in their words: "also when a product feature or defect fix demo is
   run the SME should see it and provide its feedback".
3. **Domain skills:** in the project adapter (recommended, chosen).
4. **Web:** allowed, with the stack evaluator's safe-search rules (recommended, chosen).

At G1 the brief's one open question (`.claude/domain-skills/` against `docs/domain/`, the
architect's weak preference) took the Lead's recommendation, `.claude/domain-skills/`: the
user answered "apply" without naming the other.

## Context

- ADR-17: skills and agents are core and carry no project fact. ADR-21: the roster's by-path
  form. ADR-30: an applied lesson's rule lives in a core skill. ADR-37 and ADR-38: what the
  team core is and what a copy of it carries.
- ADR-40 (proposed, drafted by `/architect decide` in this change): the domain skills live in
  `.claude/domain-skills/`, named by the map key `domain skills`, outside the team core; a core
  agent cites the key and never names a domain skill.
- `skill-authoring`: its rules for a new agent, skill and command, and evals first.
- The stack evaluator's "Searching safely" rules, which the new agent follows.
- Existing tests: the core-term scan and "every skill is used" in
  `tests/records/unit/test_team_profile.py`; the roster and commands tests in
  `tests/records/unit/test_team_docs.py`; the findings-format reviewers list `REVIEWERS` in
  `test_team_profile.py`.

## Decisions

### D1 The agent

`.claude/agents/subject-matter-expert.md`: tools Read, Grep, Glob, WebSearch, WebFetch; model
opus, effort medium; skills `findings-format`, `work-record`. The description is in the team's
form: "Consults on the product's domain ... Read-only; use via the change-lifecycle skill at
PROPOSE, the spec review, VERIFY's demo and a grooming, or via /consult."

Body outline, at most about 80 lines, no project fact (ADR-17):

- Role.
- What the prompt gives per mode: the mode, the change name or `adhoc`, the question or
  intent or backlog items, the paths of the delta specs, or the demo transcript's path.
- What to read: the profile, the map, the domain skills (map: domain skills; ADR-40 rule 3:
  every `*/SKILL.md` directly under that folder, the descriptions first, then the bodies the
  question touches; when the folder holds none, it says so and answers from sourced web
  research only), the product's specs and user docs (map: specs, user docs and package tree).
  It never names a domain skill.
- Searching safely, as the stack evaluator's rules say.
- The procedure per mode.
- Report formats. `consult`: sections Question, How others do it (named products, each with
  its source), Approaches and trade-offs, Pitfalls, Recommendation, Sources. `spec` and
  `demo`: `findings-format`, each finding with a proposed class (a new feature idea proposes
  backlog).
- It writes no file; it ends with a work record.

### D2 The four domain skills

Under `.claude/domain-skills/<name>/SKILL.md` (ADR-40, proposed in this change: adapter, not
team core; the folder also holds a `README.md` that says what the folder is and gives a domain
skill's form, ADR-40 rules 1 and 2). Their frontmatter is a core skill's: `name` equal to the
folder, `description`, no other field. Each has a description in the team's form, a body of 120 to 250 lines, a Sources
section (URL, fetched date) and its research date. Outlines:

- **task-scheduling**: due dates and start or defer dates; all-day against timed; time zones
  and daylight saving; recurrence (fixed schedule against after completion, RFC 5545 rules,
  missed occurrences); natural-language date entry; overdue and rescheduling.
- **task-management-methods**: GTD, Kanban and work-in-progress limits, Eisenhower,
  priorities, projects, tags and contexts; task states and their lifecycle (done, cancelled,
  waiting, reopened); reviews; archive and purge; plain-text approaches such as todo.txt; what
  minimalism trades away.
- **task-notifications**: reminders, relative and absolute, several per task; channels
  (desktop, phone push, email, terminal); snooze; quiet hours; notification fatigue; delivery
  reliability; a daemon against checks on demand for a command-line tool.
- **task-tracker-market**: command-line tools such as Taskwarrior, todo.txt, dstask and Org
  mode; apps and services such as Todoist, TickTick, Things, Microsoft To Do, Google Tasks,
  Apple Reminders and OmniFocus; a comparison table (recurrence, reminders, natural-language
  dates, sync, data format, price model); what users praise and complain about.

Research at BUILD is by general-purpose runs on sonnet / medium with web tools, one per skill,
writing only to the session scratchpad. The Lead writes the skills, in own words.

### D3 The command

`.claude/commands/consult.md`: a `description`; `argument-hint: <question, for example how
should a missed recurring task be shown>`; `allowed-tools: Read Grep Glob` (it starts one
agent and runs no script, as the stack command does). Body: if the arguments are empty, ask for the question and stop; otherwise start
`subject-matter-expert` with the description `[adhoc] subject-matter-expert` (or
`[<change-name>] subject-matter-expert` when the question is about a change in progress),
mode `consult`, the question, and `Backlog items this run serves: none` (or the change's
items); show its report as it is. The stack command is the model.

### D4 The lifecycle edits

`change-lifecycle` names the agent at the four points of the proposal's item 4: PROPOSE
before the interview, PROPOSE step 5 beside `/spec-review`, VERIFY (the demo and mode demo),
and GROOM (before the plan brief). Each is for a product change only. The Lead writes the
wording at BUILD.

### D5 The records

- Roster, Roles: "Subject matter expert | How other task trackers solve a feature, the
  approaches and their pitfalls; feedback on a product change's specs and demo |
  `subject-matter-expert` agent".
- Roster, Skills: `findings-format`, `work-record`; the domain skills the map names.
- Roster, Tiers: checker, opus, medium, no raise.
- Roster, RASI, column SME: S on "Intent, priority, scope", "Proposal and spec delta", "Spec
  quality review", "Backlog grooming and the work plan's order", "Accept the result (G2)" and
  "Triage of findings"; a dash elsewhere.
- Map (`STRUCTURE.md`): the agent in the `.claude/agents/` entry, the command in
  `.claude/commands/`; a new key-table row `| domain skills | one | a project's domain skills,
  adapter, read by the core agents that cite the key (ADR-40) |` and the entry
  `.claude/domain-skills/` (key: domain skills), not `team core`.
- ADR-40's "must change now": a Consequences line in ADR-17 ("the adapter also includes the
  domain skills (map: domain skills; ADR-40)") and in ADR-38 ("rule 4: a copy also creates the
  `domain skills` folder with its README only (ADR-40)"); `skill-authoring`'s loader bullet
  gains the fourth form, "or, for a domain skill, found through `(map: domain skills)` by an
  agent that cites that key" (the architect's F-02; a small edit under this change's prompt
  audit).
- `ROLE_GROUPS` in `scripts/team/team_lib/time_analysis.py`: `subject-matter-expert` joins
  "reviewers".
- ADR-40 (proposed) and the decision index.

### D6 Evals (skill-authoring, evals first)

One plan for the agent, the four skills and the command. Prompts:

- E1 consult through the `/consult` command: "How should a missed occurrence of a recurring
  task be shown and handled?"
- E2 spec mode on a small delta spec the Lead writes in the scratchpad (snoozing a reminder).
- E3 demo mode on a demo transcript the Lead records on a throwaway data directory (adding
  tasks with due times, listing, the watch check).

Baseline: a general-purpose run on sonnet / medium told to act as a subject matter expert for
the product in that mode, without the agent file or the domain skills. With: a
general-purpose stand-in on sonnet / medium that reads the agent file and the skills. One
grader run on sonnet. Candidate assertions, kept only when they tell the runs apart:

- A1 names at least three real products and how each handles it;
- A2 each market claim has a source URL;
- A3 names domain pitfalls (daylight saving, missed occurrences, notification fatigue) where
  they apply;
- A4 the report has the mode's format (consult sections, or findings-format);
- A5 new feature ideas are proposed for the backlog, not as in-scope fixes;
- A6 points to the product's spec scenario or command it comments on;
- A7 gives no code or implementation advice;
- A8 ends with a work record;
- A9 at most about 80 lines;
- A10 says how old its market facts are.

Results go in `evals.md` in this folder.

## Test strategy

- Unit (records only; no product behavior), beside the existing tests:
  - (a) the agent's frontmatter: tools exactly Read, Grep, Glob, WebSearch, WebFetch; skills
    `findings-format` and `work-record`;
  - (b) the agent cites `(map: domain skills)` and names no domain skill (its frontmatter
    lists none);
  - (c) ADR-40's fitness tests FT-6 to FT-9, on the real map in
    `tests/shared/unit/test_structure_map_shared.py`, each with a sample that breaks it in
    `tests/tooling/unit/team/test_structure_keys.py`: FT-6 form (every `*/SKILL.md` under the
    `domain skills` value has `name` equal to its folder, a description, and no other
    field); FT-7 apart (the `domain skills` path lies under no `team core` path, and none
    under it); FT-8 a loader (when the folder holds a skill, at least one agent cites
    `(map: domain skills)`); FT-9 no names (no core file holds a domain skill's folder name as
    a backticked token; the architect's F-01);
  - (d) the map's key table has `domain skills` as a `one` key whose folder exists and holds
    `README.md` (FT-1 covers the value's existence; check that it does);
  - (e) `change-lifecycle` names `subject-matter-expert` in sections 1, 3 and 7;
  - (f) `/consult` starts `subject-matter-expert` with the run prefix (the existing commands
    tests cover it once the file exists: check);
  - (g) `REVIEWERS` (the findings-format reviewers list) includes the agent;
  - (h) team core: `ROLE_GROUPS["reviewers"]` includes `subject-matter-expert`
    (`tests/team/unit/test_time_analysis.py`).
- Behavior and end-to-end: none; the product does not change.
- Gates as usual: ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and
  `scripts/`, traceability, `openspec validate --all --strict`.
- Package tree: unchanged. No new abstraction.

## Estimate

Size: large. Estimate: $25-50, 100-200 min from G1 to G2. Comparables:
settle-add-and-due-behavior ($33.92, large), move-team-scripts ($30.84), add-skill-authoring-skill
($12.51, one skill with its self-eval), research-team-skills ($9.98, a sourced survey). Raised
from B-155's $18-36, 70-140 min for the command, the spec and demo modes and a fourth domain
skill.

## Risks

1. RK-42 (written to the register at PROPOSE): the agent's runs raise each product change's
   cost (up to three opus / medium runs: PROPOSE, spec, demo). Likelihood high, impact low.
   Mitigation, reduce: product changes only; the retro watches cost per change.
2. RK-43: the domain skills' market facts go stale and the agent advises from old facts.
   Likelihood medium, impact medium. Mitigation, reduce: dated sources; the agent checks a
   market claim on the web and says the facts' age; review at a retro when a domain skill's
   research is over 6 months old (ADR-40, Deferred).
2a. RK-44 (the architect's AR-1): a file in the domain-skills folder becomes an agent's
   instructions unreviewed. Likelihood low, impact medium. Mitigation, reduce: ADR-40 rule 6
   (evals first and a prompt audit per edit), FT-6, only the Lead writes the folder.
3. This change: web pages could carry instructions. Likelihood low, impact medium.
   Mitigation: read-only tools, and the stack evaluator's rule that page text is data.
4. This change: the new agent is not loaded in this session (L-37), so stand-ins run it.
   Likelihood low, impact low; said at G2.

RK-42 to RK-44 are in the register (`docs/architecture/risks.md`), open, from this PROPOSE.
