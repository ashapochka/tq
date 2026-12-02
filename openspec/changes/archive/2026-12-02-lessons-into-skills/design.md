# Design: lessons-into-skills

## Interview

Asked 2026-12-02, one round; the user took every recommendation:

- **Scope:** procedure into skills. Each lesson an agent follows as procedure moves into a
  core skill that loads when that work starts (existing ones, or a new one where none
  fits); the old place keeps a one-line pointer. Lessons enforced by code or configuration
  stay put with a stated reason.
- **Record:** keep `docs/team/lessons.md` as the evidence record; a new ADR amends ADR-20;
  the team-docs test checks that every applied lesson names a core skill or a stated reason.
- **Roster:** the roster keeps the user's tier and authorization decisions; only the retro
  procedure that applies them (the retro rules, what counts as an escape) moves to a skill
  loaded at the retro.

At G1 the user approved ("apply") and answered the two open questions:

- **Reuse as a driver** (the architect's F-04): "reusable team must be a quality driver to
  prepare for its separation and reuse within proper backlog item": B-121, placed with
  separate-team-core at CLOSE.
- **Audit at CLOSE and the retro** (ADR-30 rule 4): yes.

## Context

- ADR-20 point 1: the rule lives where it is applied; `lessons.md` holds the why and the
  evidence and points there. ADR-17: skills and agents are core and are copied unchanged;
  `CLAUDE.md`, rule files, commands, the profile and `PLAN.md` are adapter.
- Of the 58 entries, 35 already name a skill in `applied in`. The other 23 (the Lead's
  count of 2026-12-02): L-03, L-04, L-05, L-06, L-07 and L-51 (roster); L-08 and L-57
  (commands); L-10 (`.claude/rules/testing.md`); L-11 and L-12 (`CLAUDE.md`); L-13 (the
  profile); L-23, L-27, L-29, L-36 and L-52 (agent files and commands); L-25
  (`openspec/config.yaml`); L-41 (the maker guard); L-45 and L-47 (`CLAUDE.md` Safety and
  the profile); L-46 and L-48 (`PLAN.md`).
- An agent's `skills:` line loads those skills when it starts; the Lead loads
  `change-lifecycle` for every change (511 lines today) and other skills when their work
  starts. `CLAUDE.md` loads on every call of the Lead and every agent.
- The lessons record's check is `lessons_problems` in `tests/unit/test_team_docs.py`; the
  project-term check (`tests/unit/test_team_profile.py`) covers every skill, and a test
  there requires every skill to be listed by an agent or named in `change-lifecycle`.

## Decisions

### D1 Where each of the 23 lessons goes

ADR-30 rule 1: the narrowest existing skill that every role acting on the lesson loads
when that work starts; each actor's side in a skill that actor loads; the Lead's side in
`change-lifecycle` (or `team-retro` at the retro). Revised after the architect's draft
(F-02, F-03).

Into skills (14). The skill holds the rule in general words, with the lesson's number; the
old place keeps a one-line pointer naming the skill, or stays as it is when it is an
adapter line the record keeps with `on a new project`.

| Lesson | Into | What the old place keeps |
|---|---|---|
| L-07 an escape for a maker | new `team-retro` (Tier rules) | roster: Retro rules becomes a pointer (D2) |
| L-08 a decision draft's reading list | `change-lifecycle` (Starting agents: the Lead gives the list); `architecture-decisions` already says to read only what the list cites | `.claude/commands/architect.md` step 3 unchanged (adapter) |
| L-10 tests pin their environment | `tdd-red-green` (Rules) | `.claude/rules/testing.md` keeps the project's names (`TZ`, `XDG_DATA_HOME`) (adapter) |
| L-11 no suppression without a reason | `tdd-red-green` (Rules) and `review-checklist` (Rules and security) | `CLAUDE.md`: the pointer line (D5) |
| L-12 do not narrow specified behavior | `tdd-red-green` (Rules) and `change-lifecycle` (BUILD) | `CLAUDE.md`: the pointer line (D5) |
| L-13 a maker's lane includes moving and deleting | `change-lifecycle` (BUILD step 1, already there) | profile (guard roles) unchanged (adapter) |
| L-23 rule findings split by scope | `findings-format` (Rule findings by scope) | `code-reviewer` and `solution-architect`: their `rule-violation` line points to it |
| L-25 task ids are plain numbers | `change-lifecycle` (PROPOSE step 3) | `openspec/config.yaml` tasks rule unchanged (adapter) |
| L-27 the architect's review weighs quality and risk | `architecture-evaluation` (In a change review) | `solution-architect` review mode points to it; `architect.md` step 5 unchanged (adapter) |
| L-36 declined findings are not reported again | `spec-writing` (Reviewing specs) | `spec-reviewer`: its inputs paragraph points to it; `spec-review.md` unchanged (adapter) |
| L-46 the product first | `change-lifecycle` (GROOM step 5) | `PLAN.md` unchanged (adapter: the order it holds) |
| L-48 the plan short and readable | `change-lifecycle` (GROOM step 6) | `PLAN.md` "How the plan is kept" unchanged (adapter) |
| L-52 no open exploration unless asked | `exploratory-testing` (Scope of a run) | `qa-engineer` step 2 points to it; `qa.md` step 2 unchanged (adapter) |
| L-57 acceptance is the request to commit | `change-lifecycle` (Starting a change) | `spec-review.md` step 5 unchanged (an applied-in place) |

Outside skills (9), each with its reason in the new field (D3):

| Lesson | Reason | Why |
|---|---|---|
| L-03, L-04, L-05, L-06 | `authority` | the user's tier decisions; the roster's Tiers and Guardrails are the record, and `tests/unit/test_team_docs.py` checks them against the agent files |
| L-51 | `authority` | a standing authorization the user gave; the roster records it |
| L-29 | `enforced` | the method-skill tests of `tests/unit/test_team_profile.py` refuse an agent that lists a method skill in its frontmatter |
| L-41 | `enforced` | the maker guard allows the one search and refuses others (`scripts/guard_search.py`) |
| L-45, L-47 | `always-on` | the real-data rule must hold on every call of every session, before any skill loads; `CLAUDE.md` Safety and the profile hold it |

Exact texts added to skills:

- `tdd-red-green`, Rules, three bullets after "Never edit a scenario…":
  - "Do not narrow, drop or defer specified behavior to make a task fit; raise it (L-12)."
  - "A test is hermetic: it pins every input from its environment that the code reads,
    such as the time zone, the data and configuration folders and the clock, so it passes
    on any machine; the project's testing rules name them (L-10)."
  - "No lint or type-check suppression without a written reason (L-11)." (Corrected in
    VERIFY: "on the same line" tightened the lesson; the prompt audit found two suppressions
    whose reason sits on the line above.)
- `review-checklist`, Rules and security, a bullet: "A lint or type-check suppression
  without a written reason (L-11)."
- `findings-format`, a section before "Out of your lane": "## Rule findings by scope" —
  "A finding about a rule of the code inside one module (names, comments, tests, error
  wording) belongs to the code review; one about structure across modules (layers, module
  size, where things live, decisions) belongs to the architecture review. When your brief
  says no architecture review runs for the change, the code review reports both (L-23)."
- `spec-writing`, a section after "Checklist before review": "## Reviewing specs" — "When
  your brief gives a list of findings the user declined, do not report a finding with the
  same spec, requirement (or whole spec) and category as one of its entries. List each
  entry you skipped in one line under a `Known and accepted` heading after the findings
  (L-36)."
- `architecture-evaluation`, a section after "Utility tree": "## In a change review" —
  "Weigh only the scenarios the change touches. Name each sensitivity or trade-off point the
  change creates or moves, give each risk that outlives the change as a proposed register
  entry (`risk-assessment`) or say there is none, and say whether the change affects a
  register entry that is not closed or realized (L-27)."
- `exploratory-testing`, a section after "A charter per area": "## Scope of a run" —
  "Cover the gaps your brief names, each with a scenario or a pinned failure. Explore
  beyond them only when the brief asks for exploration: open exploration on the cheapest
  tier is too slow and too loose (L-52)."
- `change-lifecycle`, Starting agents, a sentence at the end of the "Give an agent the
  inputs…" bullet: "A decision draft's brief also gives a reading list (the files the
  question names, the decisions it extends, the quality drivers and the risk register) and
  says to read further only where those cite (L-08)."
- `change-lifecycle`, Starting a change, the corrections bullet gains: "Write its rule into
  the skill that loads when that work starts, or give the entry its `outside skills`
  reason (ADR-30)." And a bullet after it: "An acceptance is the request to commit (L-57):
  when the user accepts what they were asked to decide (G2's "accept", a grooming plan, a
  review's decisions), commit it in the same turn; G1's "apply" starts the build and commits
  nothing; push waits for its own request." (Named in VERIFY, the prompt audit's F-07; the
  same bullet's corrections sentence gained ADR-30 rule 4's audit, its F-01.)
- `change-lifecycle`, PROPOSE step 3, a sentence after the grouping sentence: "Number the
  groups 1, 2, 3 and the tasks 1.1, 1.2: plain numbers joined by dots, which the work
  records read (L-25)."
- `change-lifecycle`, BUILD, after "Do not stop to ask; stop only for an escalation.": "Do
  not narrow, drop or defer specified behavior to make a task fit; raise it (L-12)."
- `change-lifecycle`, CLOSE step 4 becomes: "Record in the lessons record every workflow
  correction the user gave during this change that is not there yet (ADR-20), with its
  rule written into its skill (ADR-30). When that edits a skill after VERIFY, run the
  `prompt-auditor` on that skill's diff before the commit, and fix what it finds (ADR-30
  rule 4)."
- `change-lifecycle`, GROOM step 5, a sentence before the brief: "Put the product's changes
  before the harness's, and keep harness work within a budget; prefer deleting a harness
  part to adding one (L-46)."
- `change-lifecycle`, GROOM step 6, a sentence: "Keep the plan readable in a minute: a short
  summary first, the open work in order, and only the latest changes to the plan (L-48)."

The agent lines that point (exact):

- `code-reviewer` `rule-violation`: "code that breaks a project instruction or convention
  that no test checks. Quote the rule. Report the rules that are yours by `findings-format`
  (Rule findings by scope)." The "Out of your lane" sentence keeps its list but its
  parenthesis becomes "(solution-architect; see `rule-violation`)".
- `solution-architect` `rule-violation`: "code contradicts a convention that no test
  checks, such as the conventions' design-judgment rules. Quote the rule. Report the rules
  that are yours by `findings-format` (Rule findings by scope)."
- `solution-architect` review mode: "Then weigh the change as `architecture-evaluation`
  says (In a change review)." replaces the sentence from "Then weigh" to "or say there is
  none." The register sentence moves into the skill.
- `spec-reviewer`: "The list holds findings the user declined: treat it as `spec-writing`
  says (Reviewing specs)." replaces the two sentences from "The list holds" to "after the
  findings."
- `qa-engineer` step 2: "Cover the gaps the brief names, as `exploratory-testing` says
  (Scope of a run), working in the QA scratch space first, with the project's charters and
  corner-case classes (profile: Paths) when the brief asks for exploration."

### D2 The `team-retro` skill

A new core skill, `.claude/skills/team-retro/SKILL.md`, read by the Lead when the retro is
due (named by path in `change-lifecycle`, so `test_team_profile.py`'s "every skill is used"
test holds).

- Frontmatter: `name: team-retro`; `description: The agent team's retro - harvest the cost
  ledger, review each agent's runs, findings and escapes, apply the tier rules within the
  roster's guardrails, keep the lessons record, and end with a grooming. Use when the retro
  is due or the user asks for one.`
- Body: "# Team retro", then "## When" (the due rule, as the Rituals table states it, with a
  pointer back to it), "## Steps" (today's LEARN steps 1 to 7, moved word for word except
  that step 3 reads "Apply the tier rules below", and step 4 adds: "Write each new lesson's
  rule into its skill (ADR-30) and run the `prompt-auditor` on that skill's diff before the
  commit; a tier move needs no audit (ADR-30 rule 4)."), "## Tier rules" (the roster's five
  bullets and the closing guardrail line, moved word for word, the escape bullet with
  "(L-07)").
- `change-lifecycle` section 6 keeps its heading and becomes: "Due when 8 or more archived
  changes are not listed in `docs/team/.retro`. Run it as `.claude/skills/team-retro/SKILL.md`
  says; it ends with a grooming (section 7)." The Rituals row's procedure cell names the
  skill.
- `docs/team/roster.md` "Retro rules" keeps its heading and becomes: "The retro (the
  `team-retro` skill) moves tiers by its tier rules, within the guardrails above; anything
  outside them is escalated to the user. Costs are API list-price equivalents from
  `prices.json`, not a bill." The Skills table's Lead row adds `team-retro`.

### D3 The lessons record's new field

Between `evidence` and `applied in`, an optional field (ADR-30 rule 3):

`- outside skills: <authority | enforced | always-on>: <why, one sentence>`

- `authority`: a tier, guardrail or standing authorization the user decided; the roster
  holds it, and the entry has a `core:` sub-item naming `docs/team/roster.md`.
- `enforced`: a test, guard, hook or machine-read configuration refuses a violation; the
  why names that file, in backticks, and it is not a Markdown file.
- `always-on`: the rule must hold on every call, before any skill loads; the entry has an
  `adapter:` sub-item naming the project instructions (profile: Paths).

An entry whose status is `applied` or `trial until R-nn` names a core skill in `applied in`
(a `core:` sub-item whose path is `.claude/skills/<name>/SKILL.md`) or gives `outside
skills`, not both. A retired entry needs neither. The format note at the top of
`lessons.md` gains the field and the rule, and the sentence "the rule itself lives where it
is applied" becomes "the rule itself lives in a core skill, or where the `outside skills`
field says (ADR-30)".

### D4 The check (test engineer, `tests/unit/test_team_docs.py`)

`lessons_problems` gains a keyword parameter and these rules; the messages are exact
(`{head}` is `L-nn`):

- Signature: `lessons_problems(text: str, last_retro: int, root: Path, *, instructions:
  str) -> list[str]`; `instructions` is the project-instructions path relative to `root`.
  The real record's test reads it from the profile's `- project instructions: `<path>``
  line (`docs/team/profile.md`), so the checker itself names no project file.

1. Fields are `kind, status, since, evidence`, optionally `outside skills`, then `applied
   in`; otherwise: `{head}: fields must be kind, status, since, evidence, optionally outside
   skills, then applied in, in this order`.
2. `outside skills` must match `(authority|enforced|always-on): \S.*`; otherwise:
   `{head}: outside skills must be authority, enforced or always-on, then ': <why>'`.
3. An applied or trial entry with no core skill and no `outside skills`: `{head}: an applied
   lesson needs a core skill in applied in, or outside skills`.
4. An entry with a core skill and `outside skills`: `{head}: outside skills is given, but a
   core skill applies the lesson`.
5. `authority` without a `core:` sub-item whose path is `docs/team/roster.md`: `{head}: an
   authority lesson needs a core sub-item naming the roster`.
6. `enforced` whose why names, in backticks, no existing file under `root` (a relative
   path) that does not end in `.md` (corrected during apply: a directory or an absolute
   path is refused, the code reviewer's F-04): `{head}: an enforced lesson's why must name an existing checking file in
   backticks, not a Markdown file`.
7. `always-on` without an `adapter:` sub-item whose path is `instructions`: `{head}: an
   always-on lesson needs an adapter sub-item naming the project instructions`.

A core skill is a `core:` sub-item whose first backticked path matches
`\.claude/skills/[a-z0-9-]+/SKILL\.md`. Rules 2 and 4 to 7 apply to any status; rule 3 to
`applied` and `trial until R-nn` only.

`GOOD_LESSONS` and `lessons_root` change so the good sample still has no problems: the
fixture's tree gains `.claude/skills/x/SKILL.md`, `docs/team/roster.md`, `check.py` and
`instructions.md`; L-01 names the skill; L-03 gives `outside skills: enforced: …` naming
`check.py`; a third entry gives `authority` with the roster, and a fourth `always-on` with
an adapter line naming `instructions.md`. Each new rule gets a sample that breaks it in
`test_each_lessons_rule_has_a_sample_that_breaks_it`. A retired entry with neither passes
(the existing retired-entry test). The real record's test then fails until the Lead's
edits (D1, D3): red for the right reason.

### D5 `CLAUDE.md`

The "Lessons learned" section becomes one line: "What the team learned lives in the skills
that apply it; its evidence is in `docs/team/lessons.md` (ADR-20, ADR-30)." L-09's
`applied in` drops its `CLAUDE.md` line (`spec-writing` holds it); L-11 and L-12 point to
`tdd-red-green`.

### D6 The decision

ADR-30, drafted by `/architect decide` at PROPOSE (one run, 28 tool calls), `proposed`
until G2: an applied lesson's rule lives in a core skill, unless the user's authority, a
check or an always-on safety rule holds it. Its rules: (1) the narrowest skill every acting
role loads, each actor's side where that actor loads it; (2) the old place keeps a pointer;
(3) three reasons, in the `outside skills` field; (4) a lesson written at G2's answer, CLOSE
or the retro has its skill diff prompt-audited before the commit; (5) the `team-retro`
skill; (6) ADR-20's other points hold. ADR-20 stays `accepted` with a line under
Consequences: "Point 1 and the fitness test amended by ADR-30 (lessons-into-skills)."

The architect's findings, triaged at PROPOSE:

- F-01 (major, undocumented-decision): a lesson written into a skill at CLOSE or the retro
  skips VERIFY's prompt audit, which ADR-17 requires for an agent's skill. Adopted as ADR-30
  rule 4 (CLOSE step 4, `team-retro` step 4); listed at G1 because it adds a prompt-audit
  run (about $0.6-1.1) to every CLOSE or retro that records a lesson.
- F-02 (minor): L-36, L-08, L-11 and L-12 went to skills their acting role does not load,
  or to one every role loads. Adopted (D1).
- F-03 (minor): L-25 is not enforced (no check refuses `1b`). Adopted: its rule goes into
  `change-lifecycle` PROPOSE step 3 (D1).
- F-04 (minor, low confidence): no quality driver states the reuse intent. A question for
  the user at G1.
- Proposed register entry RK-25 (medium/low): lessons written into widely loaded skills grow
  every agent's context; mitigation: rule 1's narrowest skill, and the retro lists each
  edited skill's line count beside the last retro's. "Accept" at G2 writes it.

## Test strategy

- Unit: `tests/unit/test_team_docs.py` (D4), the only test file. The existing tests of
  `test_team_profile.py` (project terms in core files, every skill used, skill frontmatter)
  and `test_team_docs.py` (roster against agents, entry points name the lifecycle) cover the
  new skill and the edited files without change.
- Behavior and end-to-end: none; `tq` does not change.
- Lint and types: ruff (`--no-cache`) and mypy strict on the edited test file; coverage
  stays at 100% of branches of `src/` and `scripts/` (no code changes).

## Estimate

Drivers: 2 groups (one test-engineer run on one test file; the Lead's edits); about 20
files edited (7 skills with the new one, 4 agents, roster, lessons record with 23 entries
and its format note, `CLAUDE.md`, the testing rule, ADR-30 with ADR-20's amendment and the
index, `PLAN.md`, `BACKLOG.md`); reviewers: code (the test diff), prompt audit (7 skills, 4
agents, the roster, the lessons record, `CLAUDE.md`: the costliest run), QA (the product is
unchanged: the pack), no UX (no user-visible text path), architecture review only if the
candidates script triggers; one decision draft. Comparable: fix-lead-commands (large, 3
groups, 26 files, $17.85, 24 min), improve-review-tooling (large, 3 groups, 26 files,
$15.32, 18 min), speed-up-change-turnaround (5 groups, 39 files, $19.52) and build-notifier
(large, $23.56, 62 min). The Lead's text edits are the bulk, and a prompt audit with a
rerun is likely.

Size: large. Estimate: $22-42, 60-120 min from G1 to G2 (the plan said $26-47, 75-130).

## Risks

- This change: moving a rule changes its meaning or drops a condition (an "unless" lost
  between two files). Likelihood medium, impact medium: a weaker rule acts silently.
  Mitigation: D1 gives every added text exactly; the prompt audit reads the diff for
  contradictions and lost conditions; the moved retro text is word for word.
- This change: a rule that left `CLAUDE.md` (L-11, L-12) no longer reaches the Lead when it
  edits a guard or gate script without loading `tdd-red-green`. Likelihood low, impact low:
  the lifecycle sends the Lead's own building through `tdd-red-green` (BUILD), and the gates
  catch a suppression without a reason only partly. Review: the next retro looks for a
  suppression without a reason.
- RK-25 (proposed by the architect, medium/low): skills grow with every retro, and a lesson
  in a widely loaded skill grows every loader's context (D6).
