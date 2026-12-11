# Design: apply-retro-12-proposals

## Context

- B-200, B-201, B-202, B-203, B-204, B-205, B-212. Tooling (team core); no product behavior,
  no spec, no subject matter expert.
- Source: the proposals of `records/team/retro/R-12/performance-review.md` that name B-200 to
  B-205 (accepted at the grooming of 2026-12-11), and B-212 (the Lead's process finding in
  accept-one-digit-date-parts).
- Each decision below is one edit by the Lead at BUILD: a file, an anchor, an exact `Old:`
  text that occurs once in the file now, and the `New:` text. The proposals' line numbers
  are stale, so each Old text is the anchor. Every file stays far under the 500-line limit of
  `skill-authoring` (the limit for a skill body; the agent files and the profile are shorter
  still); each Dn gives the lines now and after.
- The proposals that name B-199 are done (accept-rtk-prefix, commit 53bfeab) and are out of
  scope.
- **Moot since accept-rtk-prefix.** `without_rtk` (`scripts/guard_shell.py`) drops one `rtk` or
  `rtk bypass` at the start of a command, or right after `uv run`, and `maker_allows`
  (`scripts/guard_makers.py`) and the QA check (`scripts/claude_guard.py`) judge the command
  that is left. So `uv run rtk pytest` is no longer denied, and the test-engineer proposal's
  table row for it and its "never add `rtk`" sentence (B-200) would be untrue: both are left
  out. The devops engineer's `rtk recall` is still denied (an `rtk` subcommand stays an unknown
  command), so D2 keeps one sentence about it.
- **Reading choices.** (1) The profile has no section named "fitting"; the module size limit
  goes in Build and environment (the profile's test fixes its sections). (2) The test
  engineer's "third kind that passes by design" is not added: `build.md` step 2 and
  `tdd-red-green` allow two kinds only (prompt audit, F-01; see D1). (3) D5 states that the
  spec-authoring rules load on their own, as the proposal says; the Lead checks that at BUILD
  by reading a spec file in a fresh run.

## Decisions

### D1 The test engineer names the wrong result each test rules out (B-200)

File: `.claude/agents/test-engineer.md`. R-12 proposal: test-engineer, first (extend step 2)
and second (the `Not run` line; the table row and sentence are moot). Reason: 3 major
test-weakness findings in 3 of the window's 10 changes (assertions that could not fail), each
found by the code review and a mutation pass, none by the red check. Lines now 114, after 122.

(a) Step 2.

Old:

```
Two kinds pass by design: a boundary guard, and a
   test for a coverage gap or a weak test the Lead passed you. Report each as such, with
   the line it guards or covers.
```

New:

```
Two kinds pass by design: a boundary guard, and a test for a coverage gap or a weak test the
   Lead passed you. Report each as such, with the line it guards or covers. For every test,
   name the wrong result that would make it fail (`rules out
   <wrong result>`: a missing row, a wrong lane, a reason that fits a neighbour too). If
   you cannot name one for an assertion, that assertion cannot fail: list it under
   Doubts, and do not count its test as red or as a guard. When you rewrite a test, list
   each case the old test held and where the new one holds it, so a dropped case shows.
```

Audit finding F-01: the third kind ("passes: keeps <result>") contradicted `build.md` step 2 and
`tdd-red-green`, which allow two kinds only, and no R-12 evidence defines it; it is dropped
here and from the Tests line.

(b) The report's Tests line.

Old:

```
- **Tests**: one line per new or changed test, `node id | expected failure (quoted from
  the run), or "passes: boundary guard" / "passes: covers <path:line>" | scenario, rule
  or finding it checks`.
```

New:

```
- **Tests**: one line per new or changed test, `node id | expected failure (quoted from
  the run), or "passes: boundary guard" / "passes: covers <path:line>" | scenario, rule or
  finding it checks | rules out <wrong result>`. For a
  rewritten test, add one line for each old case and where it is now held.
```

(c) Doubts.

Old:

```
`findings-format` finding with category `spec-doubt`. Do not guess around it, and write
  no test for that scenario until the Lead answers.
```

New:

```
`findings-format` finding with category `spec-doubt`. Do not guess around it, and write
  no test for that scenario until the Lead answers. List here too each assertion you
  cannot pair with a wrong result it rules out (step 2), as a `findings-format` finding
  with category `test-weakness`; its Tests line ends `| rules out: none (Doubts)`.
```

Audit finding F-05: the Doubts finding had no category and its Tests line no fixed ending.

(d) A `Not run` line.

Old:

```
- The exact counts of the last run (passed, failed, errors).
```

New:

```
- The exact counts of the last run (passed, failed, errors).
- **Not run**: each test or check you wrote but could not run, with the reason (a denied
  command, for one), or "none".
```

### D2 The devops engineer's denied forms, step 1 and the size limit (B-201)

Files: `.claude/agents/devops-engineer.md` and `docs/team/profile.md`. R-12 proposals:
devops-engineer, first (denied forms, rerun narrowed, no search outside the repository),
second (step 1) and third (the limit in the profile). Reason: about 9 calls in the two long
add-code-metrics runs went to denied forms and 3 to searches outside the repository; step 1
says to confirm red where `tdd-red-green` says the Lead does; one run failed the size-limit
test late. The limit and its test: `MAX_MODULE_LINES = 200` in
`tests/shared/unit/test_architecture.py`, checked by `test_modules_stay_within_the_size_limit`
(the source) and `test_scripts_stay_within_the_size_limit` (every script). Lines now: agent
170, profile 84; after: agent 179, profile 85.

(a) Table rows, after the `sed` row.

Old:

```
| `sed -n 10,40p scripts/example.py` | the Read tool, with `offset` and `limit` |
```

New:

```
| `sed -n 10,40p scripts/example.py` | the Read tool, with `offset` and `limit` |
| `uv run ruff check --no-cache scripts; uv run mypy` | `uv run ruff check --no-cache scripts` |
| `uv run python -m pytest tests/tooling/unit/test_example.py -q` | `uv run pytest tests/tooling/unit/test_example.py -q --tb=line -rf` |
```

(At BUILD, `tests/shared/unit/test_maker_commands_shared.py` refused a heredoc row and a
two-command replacement cell: each cell must be one backticked command, checked against the
guard, and only "the Read tool" may stand in prose. The heredoc rule and "one command per
call" moved into (b).)

(b) The rerun and search rule.

Old:

```
You never run the product command itself. Run each command as one plain command from the
project directory, with no pipes, redirects, `&&`, `;`, `$` or parentheses outside a
search's single-quoted pattern.
```

New:

```
You never run the product command itself. Run each command as one plain command from the
project directory, with no pipes, redirects, `&&`, `;`, `$` or parentheses outside a
search's single-quoted pattern: one command per call. Write a file with the Write tool
and change one with the Edit tool, never with a heredoc. Run no `rtk` subcommand (`rtk recall` is denied); one
`rtk` or `rtk bypass` that a hook puts in front of an allowed command is dropped before
the check. When output is truncated, rerun the same command narrowed (one path, `-k`,
`--tb=line`), not a wider one. Never search outside the project directory: what you need
is in it, or in a file your brief names by its path, which you read with the Read tool.
```

Audit finding F-08: "nothing you need is there" left a brief's out-of-tree path unreadable.

(c) Step 1 agrees with `tdd-red-green`.

Old:

```
1. Run the failing tests and confirm they fail as stated, as
   `uv run pytest <the red tests> -q --tb=line -rf`. A test that does not is a
   `test-dispute` (below); write no code for it.
```

New:

```
1. The Lead has confirmed red (`tdd-red-green`, Who does which step). Run the failing
   tests once, as `uv run pytest <the red tests> -q --tb=line -rf`, to start from their
   state. A test that passes, or fails for another reason than the brief states, is a
   `test-dispute` (below); write no code for it.
```

(d) Step 4 points to the profile.

Old:

```
names, duplication, docstrings, size limits.
```

New:

```
names, duplication, docstrings, and the size limit (profile: Build and environment):
   check that each file you changed stays within it before the gate.
```

(e) The profile, Build and environment, after the dev-dependencies bullet.

Old:

```
- dev dependencies: the `dev` group, changed with `uv add --dev NAME` and `uv remove --dev NAME`
```

New:

```
- dev dependencies: the `dev` group, changed with `uv add --dev NAME` and `uv remove --dev NAME`
- module size limit: 200 lines for each module of the source (map: source) and each script (map: scripts), set as `MAX_MODULE_LINES` in `tests/shared/unit/test_architecture.py` and checked there by `test_modules_stay_within_the_size_limit` and `test_scripts_stay_within_the_size_limit`; the gate fails above it, so split a module by job before it grows past
```

### D3 The QA engineer reads a scenario back and a message against its input (B-202)

File: `.claude/agents/qa-engineer.md`, step 4. R-12 proposals: qa-engineer, first and second.
Reason: in abf719b350739b00d a stray line from a Write failed one scenario six times and
three blind edits followed; QA-240 pinned the `25/11` refusal, untrue for that input. Lines
now 122, after 128.

Old:

```
command printed. Run them by ID to confirm each passes.
```

New:

```
command printed. Read each message a scenario pins against the input it gives: if the
   message is untrue for that input (it names a reason that does not hold), do not pin the
   untrue text: log it as a defect (step 5), with a scenario tagged as known for that
   defect (step 5) that pins what the specs or docs promise for that input; when they
   promise nothing for it, log an observation. Run them by ID to confirm each passes, or
   reports KNOWN for one tagged as known. When a new scenario fails,
   read its file back (the Read tool) before you edit it: a stray line from a write shows
   there, and a blind edit repeats the failure.
```

Audit finding F-03: "do not pin it; log an observation" left a wrong message with no defect
logged. The audit rerun's F-01: such a scenario reports KNOWN, not a pass, and step 5 spells
its tag; the step now says both.

### D4 The code reviewer's profile read, and assertions that tell neighbours apart (B-203)

Files: `.claude/agents/code-reviewer.md` and `.claude/skills/review-checklist/SKILL.md`. R-12
proposals: code-reviewer, first and second. Reason: none of 3 sampled runs read the profile,
which loses nothing when the project instructions repeat its reviewer line; a guard test
checked only a word every denial shares, and a wrong-lane reason passed (CR-A-F01). Lines
now: agent 66, skill 53; after: 68 and 55.

(a) The profile read.

Old:

```
- The project profile's Product section (`docs/team/profile.md`) and the locations of the source and the tests (map: source, tests), not all of
  either; the project instructions are already in your context; the conventions
  (map: conventions) whose `paths:` match a file the diff touches.
```

New:

```
- The project profile's Product section (`docs/team/profile.md`): it says who reads the
  code and what style they want. Skip it when the project instructions in your context
  already say that. The locations of the source and the tests (map: source, tests), not
  all of either. The project instructions are already in your context. The conventions
  (map: conventions) whose `paths:` match a file the diff touches.
```

(b) `review-checklist`, Tests, after the first bullet.

Old:

```
- Can each new assertion fail? Propose a mutation where in doubt (`mutation-spot-check`).
```

New:

```
- Can each new assertion fail? Propose a mutation where in doubt (`mutation-spot-check`).
- Does an assertion on a message or a reason tell its case apart from the cases next to it?
  A check that finds only a word every case shares passes for the wrong reason as well;
  pin the part that differs.
```

### D5 The spec reviewer reads a delta in a sequence (B-204)

File: `.claude/agents/spec-reviewer.md`. R-12 proposal: spec-reviewer, first. Reason: the
delta run aec5a48c43a780f18 read four touched main specs in full (about 74k characters) and
never looked at the headings of the other 11. Lines now 67, after 76.

Old:

```
Before reviewing, read the project profile (`docs/team/profile.md`), the spec-authoring
rules (map: spec-authoring rules), and, for an all-specs review, every spec in full. For one change's
delta specs, read the delta in full as `diff-first-reading` says, then the Purpose and the
requirement headings of every main spec, and a main-spec requirement in full when its
heading suggests an overlap or the same term. Judge
against those rules and `spec-writing`; do not restate them.
```

New:

```
Before reviewing, read the project profile (`docs/team/profile.md`). The spec-authoring
rules (map: spec-authoring rules) load on their own when you read a spec or a change
file; read them yourself only when they are not in your context. For an all-specs
review, read every spec in full. For one change's delta specs, go in this order:

1. Find the change's files with Glob (map: changes in progress).
2. Read the delta in full, as `diff-first-reading` says.
3. Run one Grep over the main specs (map: specs) for the Purpose and requirement
   headings (the pattern `^## Purpose|^### Requirement:`, with `-A 2` and `head_limit` 0, so
   that no heading is cut off), and read no
   other part of a main spec yet.
4. Read a main-spec requirement in full only where the delta touches it, or where a
   heading suggests an overlap or the same term (Read with `offset` and `limit`).

Judge against those rules and `spec-writing`; do not restate them.
```

Audit finding F-02: the Grep default limit could cut off headings of a long spec list.

### D6 A message is true for every input that reaches it (B-204)

File: `.claude/skills/cli-ux-heuristics/SKILL.md`, message-clarity. R-12 proposal: ux-reviewer,
first. Reason: the `25/11` refusal, untrue for that input, entered the product on 2026-12-02
and stayed until a code review. Lines now 45, after 49.

Old:

```
- The same thing has the same name everywhere: in messages, help and docs.
```

New:

```
- The same thing has the same name everywhere: in messages, help and docs.
- A message is true for every input that reaches it. When it states a reason, name the
  edge inputs that reach the same message (from the specs' scenarios and the code path
  that prints it) and check the reason against each: a reason that fits one input and not
  another is a finding.
```

Audit finding F-07: "try the edge inputs" did not say where the inputs come from.

### D7 The prompt audit reads the guard that enforces a moved step (B-204)

File: `.claude/skills/prompt-audit/SKILL.md`. R-12 proposal: prompt-auditor, first. Reason:
the audit of choose-what-to-start opened no guard script, and B-188 stopped the first picked
run at its first archive. Lines now 69, after 73.

(a) The reading paragraph.

Old:

```
Read the diff first, then each file it touches where a finding needs context: the other
instructions of the same agent or skill, the skills an agent names, the files a step
cites, and the test or script that reads a format the instruction describes.
```

New:

```
Read the diff first, then each file it touches where a finding needs context: the other
instructions of the same agent or skill, the skills an agent names, the files a step
cites, and the test or script that reads a format the instruction describes.
When a changed instruction moves, adds or removes a step that a guard hook enforces (a
hook that denies a command or a write), read that guard's script too, and check that the
step still passes it.
```

(b) The `unfollowable-step` category.

Old:

```
give), or a reference to a file, script, option, heading or skill that does not exist.
  Check the reference; do not assume it.
```

New:

```
give), a step that a guard hook denies for that agent (a command form or a write the
  hook refuses), or a reference to a file, script, option, heading or skill that does not
  exist. Check the reference and the guard; do not assume either.
```

### D8 The drafter's search tools and record reads (B-204)

File: `.claude/agents/drafter.md`, What you read, last bullet. R-12 proposal: drafter, first.
Reason: no Grep or Glob call in two runs, four denied Bash searches in one, and a 135,890-byte
record file read whole after its rows were grepped. Lines now 106, after 109.

Old:

```
- Read further only for a reason you can state, and list each widening in your report's
  `Widened` line. Read each file once; use `grep -n` to find a region, then read only that
  region.
```

New:

```
- Read further only for a reason you can state, and list each widening in your report's
  `Widened` line. Read each file once. Search with the Grep and Glob tools where your
  session offers them; otherwise with one plain search command as the table below gives
  it (a single-quoted pattern, no pipe). Read a region with the Read tool's `offset` and
  `limit`, and of a record file (a CSV, the ledger, the retro log) only the rows the brief
  names, found by a search, never the whole file. When a command form is denied, do not
  retry it: use the form the table below gives.
```

The table keeps its Bash `grep` row: the fix drafter of this change reported that its
session offered no Grep tool (an agent with Bash may get no Grep or Glob tool in this
harness), so "Grep and Glob, not Bash" was unfollowable; the first round's text said so, and
the F-04 fix that sent the table's row to the Grep tool was not applied.

(b) The lane list's search bullet.

Old:

```
- one read-only search command: `grep`, `find` (without `-exec`, `-delete` or
  `-fprint`), `ls`, `cat`, `head`, `tail` (without `-f`) or `wc`, with every shell
  character of a pattern inside single quotes;
```

New:

```
- one read-only search command (the Grep and Glob tools first, where your session offers
  them; What you read): `grep`, `find` (without `-exec`, `-delete` or `-fprint`), `ls`,
  `cat`, `head`, `tail` (without `-f`) or `wc`, with every shell character of a pattern
  inside single quotes;
```

Audit finding F-04: the lane list sent the drafter to Bash `grep`, against the Grep and Glob
rule of (a); fixed with "where your session offers them" in both places.

### D9 The reason for the file-tool rule, queued edits and ticks (B-205)

File: `.claude/skills/change-lifecycle/SKILL.md`, Starting a change, second bullet. R-12
proposal: lead, first. Reason: session 62deaec2 made 0 Edit calls in 156 and about 20 shell
edits, one patch stopping partway. Lines now 221, after 224.

Old:

```
- Edit files with the file tools, not shell heredocs: a guard may ask the user about a
  command it cannot read, and every question makes the team wait (L-20).
```

New:

```
- Edit files with the file tools (Edit, Write), not shell heredocs or scripted patches
  (L-20). Two reasons: a guard may ask the user about a command it cannot read, and every
  question makes the team wait; and a scripted patch can stop partway and leave a file
  half-edited. Queue an edit as an old/new pair (the exact old text, the new text), apply
  each with Edit, and tick a task with Edit too, not with a script.
```

### D10 A class for every process finding, and the small acceptance report (B-205)

File: `.claude/skills/change-lifecycle/accept.md`. R-12 proposals: lead, second (the class;
its line 63 is now the Findings template's line 37) and fourth (the small report). Reason:
the `rtk` conflict was recorded as a process finding with no class and recurred in
raise-python-floor three times; the Lead's own report for add-code-metrics had wrong counts.
The brief for the report's sections stays with the drafter for any change not sized small.
Lines now 77, after 83.

(a) The small report.

Old:

```
check the rest against the saved outputs:
```

New:

```
check the rest against the saved outputs. When the change's plan row is sized small, you
may write every section yourself, without a drafter run, checking each count (the gate
lines, the QA results, the `report` task's tables) against the saved output it comes
from:
```

(b) The class.

Old:

```
product command a devops run made, with its reason (ADR-31 rule 7), or "Reinstalls: none">
```

New:

```
product command a devops run made, with its reason (ADR-31 rule 7), or "Reinstalls: none";
every process finding names where it went (beside its `findings-format` class): a new
backlog item (its ID), a line under Decisions for you, or the ID of the existing item it
repeats>
```

Audit finding F-09: "takes a class" clashed with the `findings-format` class of a finding.

### D11 The timer is the role's box, one per box, stopped with TaskStop (B-205)

File: `.claude/skills/change-lifecycle/agents.md`, Starting agents, the time-box bullet. R-12
proposal: lead, third. Reason: box timers of 1200 s and 900 s for 10-minute boxes, and 36 of
the window's 42 stale timers in one session that stopped them by pattern kill. Lines now 126,
after 128.

Old:

```
- Time-box every run (L-40). Start each agent in the background (the Agent tool's
  background option) and, in the same message, a timer: a background shell command
  `sleep <seconds>`, whose end wakes you while the agent still runs; stop the timer as soon
  as its run reports (L-55).
```

New:

```
- Time-box every run (L-40). Start each agent in the background (the Agent tool's
  background option) and, in the same message, a timer: a background shell command
  `sleep <seconds>`, with <seconds> the role's box below (never longer), one timer per
  distinct box for the runs you start in the same message, whose end wakes you while an
  agent still runs; stop a timer when the last run it times has reported (L-55), with
  TaskStop on its task id, never by killing a process by its name or pattern.
```

Audit finding F-06: "when runs overlap" and "as soon as its run reports" left a shared timer
stopped while another run it times still ran.

### D12 Test-weakness findings count against the maker at the retro (B-205)

File: `.claude/skills/team-retro/SKILL.md`, step 1 (the gathering's brief). Source: the
test-engineer compare's "Seen in passing". Reason: the gathering's "Makers: no findings" left
out the test-weakness findings that the acceptance reports hold against the test lane. Lines
now 155, after 156.

Old:

```
possible escape, quoted, from the `acceptance.md` of each change since the last retro
   (step 2), the KPI and
```

New:

```
possible escape, quoted, from the `acceptance.md` of each change since the last retro
   (step 2), counting each test-weakness finding against the maker whose tests it names
   (a maker's row is not "no findings" while an acceptance report holds one), the KPI and
```

### D13 No G1 notice in a picked run (B-212)

File: `.claude/skills/change-lifecycle/propose.md`, step 7. Source: the Lead's process finding
in accept-one-digit-date-parts. Reason: the Lead sent a `G1: accept-one-digit-date-parts`
notice after passing G1 under L-73; the phase guard recorded a G1 and held the test engineer
until the user typed "apply". The rule is one line in the skill, not a guard change (roster,
Standing authorizations: the Lead passes G1 in a picked run). Lines now 168, after 170.

Old:

```
7. End with the **G1 brief**, and stop:
```

New:

```
7. End with the **G1 brief**, and stop for the user's answer. In a run the user picked
   (L-73; roster, Standing authorizations) the Lead passes G1 itself: it shows the brief,
   sends no G1 notice (the phase guard reads a sent G1 notice as a G1 that waits for the
   user's "apply") and goes on to BUILD without stopping:
```

## Interview

The interview of 2026-12-11 for the run of four changes chosen that day: accept-one-digit-date-parts,
classify-wrapped-calls, apply-retro-12-proposals and add-security-architect. The user's answers:

1. Spending cap: none (1a).
2. Push each change as it closes (2a).
3. Mixed digit widths are accepted: `2027-01-5` is 5 Jan 2027 (3a).
4. The one-digit form is named in the forms list too, not only the README (4b); its wording
   (10a): `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25
   09:00 or 2027.1.31 9:00), ...`; the four-digit-year refusal stays as it is.
5. add-security-architect's standards: OWASP ASVS, the OWASP Top 10, CWE Top 25, the OWASP Top
   10 for LLM applications, NIST SSDF and LINDDUN (5b).
6. Cadence: a full review at every retro, plus a focused review before any change that adds
   network access, a secret or a new dependency, for example B-166 or B-142 at their PROPOSE
   (6a).
7. Exercises: read-only threat models and red-team reading of the agents, hooks and skills,
   plus product probes on a throwaway database in the scratchpad; never the real database, no
   network attacks, no pushes (7a).
8. Authority (8b, detail 11a): a blocker from its review of a change holds that change's G2
   until fixed or the user waives it, also in a picked run (the Lead may not accept it under
   L-73; the run stops and asks); the phase guard refuses the archive while `acceptance.md`
   lists an open security blocker; a blocker from a retro review becomes a backlog item placed
   first in the plan.
9. Tier and scanner (9b, detail 12a): opus / medium; a secret scanner joins the gates in this
   change, chosen by `/stack` between gitleaks and detect-secrets (installable with uv); the
   gate scans tracked files every run; the first review scans the whole git history once.

This change is the third of that run. It asked no question: the review's proposals and the
backlog items decide it.

## Test strategy

- No unit, behavior or end-to-end test: only agent, skill and profile text changes. The one
  test that reads the profile (`tests/shared/unit/test_structure_map_shared.py`) checks its
  sections and the paths it names, which D2 keeps (the new bullet names a path that is in the
  map).
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100%
  branch coverage of `src/` and `scripts/` unchanged, traceability,
  `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass over every edited file. No code: no
  `code-reviewer` run and no mutations.
- **Evals:** none; each edit is a few rules or steps (`skill-authoring`, Which files this
  covers).
- **Package tree:** unchanged.
- **Abstractions:** none new.

## Estimate

Medium (23 edits in 15 files, 7 backlog items; no code, no tests), kind team: $16-35 and
55-110 min from G1 to G2, the plan row's figures after B-212 joined (the grooming's $14-30
and 45-90 min plus B-212's $2-5 and 10-20 min). Comparables: tune-team-skills (3 skill
edits, small), add-root-cause-method ($6.08, 13 min) and offload-light-lane-verify ($3.47,
13 min), each a few skill lines with a prompt audit; this change has about five times their
edits, and the audit reads all of them.

## Risks

None above low. The agent files edited here run their old text for the rest of this session
(L-37): the prompt auditor that checks them loads the edited `prompt-audit` skill but its own
agent file is unchanged; the edits take effect for the agents from the next session, and
the acceptance report says so. Each edit is a few lines of text, reversible with one revert.
