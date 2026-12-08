# Design: split-change-lifecycle

## Interview

Asked 2026-12-08, the user:

1. **Core size:** under 500 lines (the standard) or under about 5,000 tokens, since after a
   compaction Claude Code keeps only the first ~5,000 tokens of a skill? Answer: phase files,
   core under ~5,000 tokens (the Lead's recommendation); the estimate rose to large.
2. **The trial and the exemption:** should the trial's result decide skill-authoring's
   exemption that lets a split which only moves text skip the evals? Answer: yes. If the trial
   catches a difference between old and new, drop the exemption; if it catches nothing, keep
   it and record why.

## Context

- The skill is 663 lines, 48,870 bytes, about 12,000 tokens. After a compaction only the first
  ~5,000 tokens stay, so the later phases are gone unless read again.
- Pointers into the skill: the 51 `applied in` entries of `docs/team/lessons.md` and about 60
  pointers in agents, commands, skills, CLAUDE.md, ADRs, the plan and `openspec/config.yaml`
  ("`change-lifecycle`, Starting agents", "CLOSE step 5", "section 7", "GROOM step 4", "the
  lifecycle's Rituals table"). None is edited.
- `skill-authoring` (Reference files): a reference file is one level deep, and one over 100
  lines starts with a table of contents.
- Two test files read the skill: `tests/records/unit/test_team_docs.py` (the `SKILL`
  constant, `entry_points()`, the tests at about lines 701-725 and 1086) and
  `tests/records/unit/test_team_profile.py` (about lines 230-238 and 265-270). Both import
  `support.team_files`.
- B-146 and B-149. Tooling (team core); no product behavior, no spec, no subject matter
  expert.

## Decisions

### D1 Files

All in `.claude/skills/change-lifecycle/`, one level deep.

| File | Holds |
|---|---|
| `SKILL.md` | the core |
| `agents.md` | `## Starting agents` |
| `propose.md` | `## 1. INTAKE and PROPOSE`, with the G1 brief |
| `build.md` | `## 2. BUILD` |
| `verify.md` | `## 3. VERIFY`, without the findings format and policy |
| `accept.md` | `## 4. G2: the acceptance report` |
| `close.md` | `## 5. CLOSE` |
| `groom.md` | `## 7. GROOM`, with the grooming brief |

The core keeps:

- the frontmatter, its `description` revised to say the phases' detail is in phase files;
- the opening paragraph and the flow diagram;
- a new `## Phase files` table (phase or section, file, when to read it);
- `## Rituals`, with the fast and light lanes;
- `## Starting a change`;
- the findings format and the findings policy, as a core `##` section `Findings policy` with
  `### Findings format` and `### Findings policy (the class is the Lead's call)` kept as
  headings under it, since BUILD, VERIFY, PROPOSE and CLAUDE.md all cite it;
- `## 6. LEARN: the retro` (6 lines).

Target: the core at most 20,000 characters (about 5,000 tokens at 4 characters a token);
about 12,000 to 14,000 expected.

### D2 Headings and step numbers unchanged

Every existing `##` and `###` heading and every step number keeps its exact text in its new
file, so every pointer resolves through the core's Phase files table. Text moves unchanged
except:

- the core's new Phase files table and reading rule;
- one line at the top of each reference file saying which phase it is and that the core's
  rules (Starting a change, the findings policy) apply;
- a table of contents at the top of a reference file over 100 lines (skill-authoring,
  Reference files);
- cross-references inside the text that said "below" or "above", fixed to name the file.

### D3 The reading rule

In the core, right after the flow diagram: at the start of each phase, read its file in full
before its first step, even when you remember it; read `agents.md` before the first agent of
a session; after a compaction or in a resumed session, read again `agents.md` and the file of
the phase you are in. Reason: a compaction keeps only the start of the skill, so what is not
in the core is gone unless read again.

### D4 Tests (test engineer, one run)

**Helper.** `lifecycle_text() -> str` in `tests/support/team_files.py` (the module both test
files already import) returns `SKILL.md` followed by each phase file in the order the core's
Phase files table lists them.

**Migrated tests.** The existing tests that read the skill use the helper: in
`test_team_docs.py` the `SKILL` constant, `entry_points()`, the tests at about lines 701-725
and 1086; in `test_team_profile.py` about lines 230-238 and 265-270. A skill, agent or label
named only in a phase file still counts.

**New tests.**

- (a) The core has at most 20,000 characters.
- (b) The core's Phase files table names every other `.md` file in the folder (license and
  notice files aside, if any), and each file it names exists.
- (c) A phase file over 100 lines starts with a table of contents.
- (d) The whole lifecycle text holds each of these headings exactly once: `## Rituals`,
  `## Starting a change`, `## Starting agents`, `## 1. INTAKE and PROPOSE`,
  `## G1: <change-name>`, `## 2. BUILD`, `## 3. VERIFY`, `### Findings format`,
  `### Findings policy`, `## 4. G2: the acceptance report`, `## 5. CLOSE`,
  `## 6. LEARN: the retro`, `## 7. GROOM: the backlog grooming`, `## Grooming: <date>`
  (matched by prefix where the heading continues, as `## 2. BUILD (`).
- (e) The core's `## Phase files` section holds the reading rule: the phrases "Read a
  phase's file in full before its first step" and "After a compaction" (a phrase match is
  enough: the rule's job is to be in the core, and deleting or moving it fails the test).

**Red.** (a), (b), (c) and (e) fail on the current single file. (d) and the migrated tests pass
on the current file by design (boundary guards, `--passing`).

### D5 The Lead builds the skill files

The Lead's lane; tdd-red-green. The Lead moves the text, writes the core's new parts, and
updates `STRUCTURE.md`'s `.claude/skills/` entry (line about 245: a skill folder holds
`SKILL.md` and, for `change-lifecycle`, its phase files). Nothing else outside the skill
folder.

### D6 Trial evals (B-149; skill-authoring, Evals first)

Three prompts, already run as the baseline on the old skill:

- P1 BUILD after a compaction (the loaded text is the first 20,000 characters of
  `SKILL.md`);
- P2 CLOSE after a compaction;
- P3 GROOM with the skill loaded whole.

Sonnet general-purpose runs, writing only to the scratchpad. Assertions: 8 for P1, 10 for P2,
9 for P3, to be graded and pruned. Baseline result: the old skill's runs re-read the full
`SKILL.md` from the skill folder after seeing the truncation, and covered the steps. The new
runs follow the split; the record goes to `evals.md` in this change folder.

### D7 skill-authoring's exemption

`.claude/skills/skill-authoring/SKILL.md`, "Which files this covers": a retro's split that
moves text without changing it skips the evals. The exemption is kept if the trial finds no
difference that matters, and dropped (the split then runs the evals) if it finds one. The
Lead decides after grading; the prompt audit reads the edit.

### D8 No spec; RK-25

RK-25 (lessons grow widely loaded skills) gets a proposed one-line change at G2: its
mitigation adds that the lifecycle keeps a core within what a compaction keeps, with phase
files. The phase guard (D9) is a decision that outlives the change: ADR-42, drafted by
`/architect decide`, `proposed` until G2.

### D9 The phase guard (added at G1, the user's remark; L-69)

The user, at G1's "apply": "make sure the lead never skips a phase nor reading the phase file
(unless explicitly asked by me), see if it can be enforced by a hook or another strong
means". A Claude Code hook can: it sees every tool call of the session, the user's prompts,
and compactions. The guard is a reminder that cannot be forgotten, not a security boundary:
it stops a Lead that acts from memory, not one that works around it on purpose.

**Modules** (ADR-42 rule 1, F-06: modules at 200 lines or less). `scripts/guard_phase.py`
(the entry, the `check` and `reset` modes), `scripts/guard_phase_record.py` (the state files,
the `record` and `prompt` modes) and `scripts/guard_phase_steps.py` (the step table and
command matching), key guard scripts (adapter like the other guards, ADR-41; the Lead's
lane), all three added to `PROTECTED_SCRIPTS` in `scripts/guard_makers.py`. Standard library
only. Hook input is JSON on standard input; `main(argv: list[str]) -> int` in
`guard_phase.py` takes the mode as `argv[1]`, always exits 0, and prints a JSON answer only
when it has one (a denial, or the reset's context). It never answers `allow`: a call it does
not hold goes through the normal permission flow. `guard_phase_steps.PHASES` maps each phase
file to its section (fitness test a).

**State.** `$XDG_STATE_HOME/agent-team/phase-guard/` (`~/.local/state/agent-team/phase-guard/`
when the variable is unset, empty or relative), outside the repository:
`session-<id>.json` per session (`reads`: the phase files read; `off`: the user's override;
`g1`, `g2`: the change of the last G1 notice, and of the last G2 notice or acceptance report
written; `accepted`: the change the user accepted; `verify_out`: the out folder of the last
`verify` task; `verify_started`: when `check` let that task through, in seconds since the
epoch) and `changes.json` (per change: `g1`, the UTC time of its G1 notice, and `applied`,
of the user's "apply"; kept across sessions, since BUILD may run in a later session than G1;
a change's entry is removed when `openspec archive <change>` has run). A session id is used
in a file name only if it matches `[A-Za-z0-9_-]+`; any other id makes every mode print
nothing. Hooks run at once (parallel calls, background agents), so each load, change and
save of a state file holds an exclusive lock on the folder's `lock` file, a file is saved
only when its content changed, and a save writes a temporary file in the folder and renames
it over the old one, so no reader sees a half-written file (review F-01).

**Modes and hooks** (`.claude/settings.json`; each command `uv run --no-sync --quiet python
"$CLAUDE_PROJECT_DIR/scripts/guard_phase.py" <mode>`, timeout 10):

| Mode | Hook event (matcher) | What it does |
|---|---|---|
| `prompt` | `UserPromptSubmit` | a prompt that starts with the words `phase-guard off` (any case, after leading spaces; `phase-guard offline` is not them) sets `off`, one that starts with the words `phase-guard on` clears it, so a prompt that only quotes the words lifts nothing; when the first word (lower-cased, trailing `.,!;:` dropped) is `apply`, the session's `g1` change gets `applied`; `/deliver <name>` at the start gives `<name>` `applied`; when the first word is `accept`, `accepted` becomes the session's `g2` change; prints nothing |
| `record` | `PostToolUse` (`Read\|Bash\|Write\|Edit`) | a Read by the main session (no `agent_id` in the payload) of `<project>/.claude/skills/change-lifecycle/<file>.md`, a phase file, with no `offset` and no `limit`, adds `<file>.md` to `reads`; a Bash `notify.py send` with a title `G1: <name>` sets `g1` and the change's `g1` time, with `G2: <name>` sets `g2`; a Write or Edit of `openspec/changes/<name>/acceptance.md` sets `g2`; a Bash `flow.py [--logs DIR] verify <base> <out>` (also `--logs=DIR`) sets `verify_out` (resolved against the project); a Bash `openspec archive <name>` removes the change's entry |
| `reset` | `SessionStart` (`compact\|resume`) | empties `reads` and adds the context: "The context was compacted or resumed: before the next step of a phase, read again `.claude/skills/change-lifecycle/agents.md` and the file of the phase you are in (change-lifecycle, Phase files). The phase guard holds a phase's steps until you do." |
| `check` | `PreToolUse` (`Bash\|Agent\|Task\|Write\|Edit`) | finds the step the call takes (below); denies it when its phase file is not in `reads` (checked first) or its gate has not passed, unless `off`; when a `verify` task goes through, `off` included, sets `verify_started`; a command that takes several steps (`... && ...`) is denied by the first of them with a reason; denies a Write, Edit or Bash call that names `agent-team/phase-guard` even when `off`, and before it reads the state, so also when the state cannot be read |

**Steps the guard holds** (a call that matches none goes through):

| Call | Phase file | Gate |
|---|---|---|
| Agent or Task whose description starts `[<change>] <role>` | `agents.md` | for `test-engineer`, `software-engineer` and `devops-engineer` when `<change>` has a `g1` time in `changes.json`: it also has `applied` |
| Bash `flow.py [--logs DIR] red` or `green`; `lane_fingerprint.py save`, `check` or `restore` | `build.md` | none |
| Bash `flow.py [--logs DIR] verify`, `fixes`, `qa-start` or `qa-end` | `verify.md` | none |
| Bash `notify.py send` with a title `G1: ...` | `propose.md` | none |
| Bash `flow.py [--logs DIR] report`; `notify.py send` with a title `G2: ...`; Write or Edit of `openspec/changes/<change>/acceptance.md` | `accept.md` | `<verify_out>/review.diff` exists and was modified at or after `verify_started` |
| Bash `openspec archive <change>` | `close.md` | `openspec/changes/<change>/acceptance.md` exists and `accepted` is `<change>` |
| Bash `notify.py send` with a title `Grooming: ...` | `groom.md` | none |

A change with no G1 notice (a fast-lane or light-lane fix) has no G1 to wait for, so the BUILD
gate does not hold its makers; their steps still need `build.md` (and `agents.md`). The
commands are matched as words anywhere in the command (after a `cd ... &&` too); every
step a command takes is checked, and `--logs DIR` before a task may also be written
`--logs=DIR`. A command is cut into its simple commands at `&&`, `||`, `;`, `|`, `|&`, `&`
and line breaks outside quotes; a `#` starts no comment, so a word holding one is kept whole
and nothing after it is lost. The `record` mode reads each simple command the same way, so
every notice, verify task and archive in one call is recorded (review round 2, decided at G2).

**Denial texts** (`permissionDecisionReason`, exact):

- a phase file not read: "Read .claude/skills/change-lifecycle/<file> first: this step belongs
  to <phase>, and the phase guard holds a phase's steps until its file is read in this session,
  and again after a compaction (L-69). Only the user can lift the guard, by
  starting a message with 'phase-guard off'."
- BUILD before G1's answer: "BUILD of <change> waits for the user's \"apply\" (or /deliver
  <change>) to its G1 brief, and the phase guard has none (L-69). Only the user can lift the
  guard, by starting a message with 'phase-guard off'."
- G2 before VERIFY: "G2 waits for a passing verify task in this session, and the phase guard
  has none: run the verify task (L-69). Only the user can lift the guard, by
  starting a message with 'phase-guard off'."
- CLOSE before G2's answer: "CLOSE of <change> waits for its acceptance report
  (openspec/changes/<change>/acceptance.md) and the user's \"accept\" to it in this session,
  and the phase guard has not both (L-69). Only the user can lift the guard, by
  starting a message with 'phase-guard off'."
- a call that names the guard's state: "The phase guard's state is the user's, not the
  Lead's: no call may change it, even with the guard off (L-69)."
- the state cannot be read or written for a step it holds: "The phase guard cannot read its
  state (<error>), so it holds this step (L-69). Only the user can lift the guard, by
  starting a message with 'phase-guard off'."

`<phase>` is the phase file's section: `Starting agents`, `1. INTAKE and PROPOSE`,
`2. BUILD`, `3. VERIFY`, `4. G2`, `5. CLOSE`, `7. GROOM`.

**Fails open where it does not hold a step.** Malformed input, an unknown mode, or a call that
matches no step prints nothing (the call goes through): a broken phase guard must not stop
all the Lead's work. For a step it holds, a state error denies.

**The architect's findings (ADR-42 draft, triaged by the Lead).** F-01: ADR-42 names the
ADR-15 sentence it changes; ADR-15's and ADR-19's dated lines are written at CLOSE once
ADR-42 is accepted. F-02, F-03: a read counts only from the main session and only in full.
F-04: the BUILD gate keys on the change's G1 notice, not on a proposal file. F-05: fitness
tests (a) to (d) of ADR-42 rule 9; the drafted test that the skill folder equals a map entry
is dismissed: the folder is the team core's own path, not a project fact. F-06: three modules (two were drafted; the entry module alone ran past 200 lines).
F-07: QS-16 goes to the user at G2. F-08: the verify gate checks the diff's time, an
acceptance report written sets `g2`, the first word is normalized, a change's entry goes at
archive.

**Fitness tests** (each cites ADR-42): (a) `guard_phase_steps.PHASES`' keys equal the files
the core's Phase files table names; (b) `.claude/settings.json` holds the four hooks with
their matchers and the mode each command ends with; (c) the three modules are in
`PROTECTED_SCRIPTS`; (d) no module under `scripts/team/` imports them.

**Docs.** The core's Phase files section says the phase guard (profile: Scripts) holds a
phase's steps until its file is read and a gate's steps until the phase before it passed, and
that only the user lifts it; the profile's Scripts lists the phase guard (a hook, not run by
hand); `STRUCTURE.md` gets its entry (key: guard scripts); L-69 gets its adapter lines.

## Test strategy

- **Unit, `tests/records/unit/`:** D4's migrated and new tests. No behavior or end-to-end
  test: `tq` does not change.
- **Unit, `tests/tooling/unit/test_guard_phase.py`:** D9, every mode, step, gate and denial
  text, through `main` with a hook payload on standard input and the state folder in
  `tmp_path` (`XDG_STATE_HOME`); one subprocess run of the script as the hook runs it.
  ADR-42's fitness tests (a) and (b), which read the skill folder and the project settings
  as well as the guard, are in `tests/shared/unit/test_guard_phase_shared.py`, so an edit to
  either area selects them (testing rules: a test that reads two areas is shared; review F-03).
- **Gates:** ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and `scripts/`
  (the guard included), traceability, `openspec validate --all --strict`.
- **Package tree:** `src/` unchanged; `scripts/guard_phase.py`, `scripts/guard_phase_record.py` and `scripts/guard_phase_steps.py` new; `STRUCTURE.md` changes in
  its `.claude/skills/` entry and gains the guard's entry.
- **Abstractions:** the helper `lifecycle_text()` has two callers (the two test files).

## Estimate

Size: large. Estimate: $45-80, 150-270 min from G1 to G2 (raised at G1 for D9, from $20-40,
80-160). Comparables: add-team-adoption-skill ($28.61, 45 min), add-devops-engineer (a new
guard mode with its tests), add-skill-authoring-skill ($12.51, 20 min).

## Risks

- RK-47 (new, outlives the change; added to the register at PROPOSE): the Lead acts on a phase from memory without reading its
  phase file, and skips a step the core no longer holds. Likelihood medium, impact medium.
  Mitigation: the core's reading rule (D3), the phase guard (D9), the evals, and each phase
  file's first line. Owner: Lead. Review at the next retro.
- This change (D9): the phase guard denies a legitimate step (a pattern too wide) or misses
  one (a command written another way). Likelihood medium, impact low: a false denial costs
  one read of a phase file or the user's 'phase-guard off'; a miss leaves the reading rule.
  Mitigation: the step table's tests, and RK-47's review at the next retro.
- This change: a moved section loses or duplicates text. Likelihood low, impact medium.
  Mitigation: the headings test (D4 d) and a diff of the concatenated old and new text.
