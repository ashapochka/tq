# Design

## Context

See proposal.md. Facts that shape the design:

- **The QA engineer's lane is already enforced by hooks.** Its frontmatter runs
  `scripts/claude_guard.py qa-bash` on Bash and `qa-write` on Write and Edit. Its read
  limit is instruction only (ADR-12, ADR-17).
- **`claude_guard.py` has 159 lines; the script limit is 200** (`test_architecture.py`).
  Its shell parsing lives in `guard_shell.py`.
- **The tier guardrail test needs makers on Sonnet or lower.** The test treats tier as
  the model, and `qa-engineer` is a checker on Sonnet. A maker above Sonnet would fail the
  "checker never below maker" test.
- **pytest runs whatever code the makers write.** A conftest, a test or the source can
  write any file, so a Bash allowlist alone cannot keep a maker in its lane.
- **ADR-17 keeps the profile facts-only.** It grants no tool and no write path, and the
  agents name paths only as "(profile: Paths)".
- **The first maker run already happened.** The sonnet test writer in gate-script-coverage
  produced 21 tests for $0.60, and review found every one sound.

## Goals / Non-Goals

**Goals:**
- **Separate lanes.** The Lead no longer writes tests or code. The test engineer writes
  only tests, the software engineer only source and scripts. Hooks enforce both lanes.
- **Red is confirmed with evidence.** "Red for the right reason" is checked by the Lead
  with test IDs and failure output. "Never edit a test to make it pass" is checked by a
  fingerprint of the other lane.
- **Generic agents.** The three agents and the new skill name no project fact (ADR-17
  term test).

**Non-Goals:**
- Read hooks. Reads are limited by instruction, as for QA (ADR-19 rule 3).
- B-30 (per-agent work records): the next change (G1 answer 3).
- Changing the Lead's own model.
- Changing what any existing checker judges.

## Decisions

**ADR-19 (proposed; draft from `/architect decide`): two maker agents build in separate
write lanes, and the Lead confirms red and checks the other lane between them.**

Its rules, in short:
- **Lanes.** The test engineer writes only the test path. The software engineer writes
  only the source path and `scripts/`, except the guard and gate scripts. Neither writes
  under `openspec/`, `.claude/` or the configuration.
- **Writes and Bash are enforced by hooks**, through new guard modes: `test-write`,
  `code-write` and `maker-bash`.
- **Reads are limited by instruction.**
- **The Lead checks the other lane.** Before each maker run it fingerprints the lane that
  maker must not touch, and after the run it compares. A difference voids the run.
- **The handoff loop, per task group:**
  - the test engineer returns test IDs with their expected failures;
  - the Lead confirms red itself;
  - the software engineer turns the tests green and runs the gates;
  - the Lead checks the other lane and runs every gate.
  A `test-dispute` goes back to the test engineer, or to the user when the scenario itself
  looks wrong.
- **Two red loops on one task group mean rerun one step up.** A third red is escalated.
  For the makers, "one step up" is effort only, from medium to high. A maker never runs
  above sonnet (G1 answer 1). The Lead may also start a maker at high from the beginning,
  for a task group that is evidently complex or where medium has proved weak.
- **Fixes after VERIFY keep the lanes.** A test or behavior fix goes test engineer first;
  a pure code fix goes to the software engineer. The Lead edits docs and configuration
  only.

The options weighed are in the ADR's table: instructions only, read hooks, no Bash for
makers, unrestricted Bash, write roots in the profile, and one maker for both lanes.

**Agents.** Each is core: it names no project fact.

| Agent | Kind | Model / effort | Tools | Skills | Hooks |
|---|---|---|---|---|---|
| `test-engineer` | maker | sonnet / medium | Read, Grep, Glob, Bash, Write, Edit | `tdd-red-green`, `findings-format` | Bash → `maker-bash`; Write\|Edit → `test-write` |
| `software-engineer` | maker | sonnet / medium | Read, Grep, Glob, Bash, Write, Edit | `tdd-red-green`, `review-checklist`, `findings-format` | Bash → `maker-bash`; Write\|Edit → `code-write` |
| `ux-reviewer` | checker | opus / medium | Read, Grep, Glob | `findings-format`, `cli-ux-heuristics` | none (read-only) |

The makers' "Raised by the Lead" entry is "high effort for a complex task group or after
a red loop; never above sonnet" (G1 answer 1). The UX reviewer runs on opus because reviewers think and control on the stronger model,
by the user's principle. It also stays above the makers.

**Guard (adapter).**
- The new modes live in `scripts/guard_makers.py`, and `claude_guard.decide` routes to
  them (architect F-05: the size limit).
- **Write roots are hard-coded** (architect F-03):
  - `test-write` allows `tests/`;
  - `code-write` allows `src/tq/` and `scripts/` (the profile's source and scripts paths),
    minus the guard and gate scripts `claude_guard.py`, `guard_makers.py`,
    `guard_shell.py` and `check_traceability.py` (corrected during apply: the source root
    was planned as `src/`).
- **`maker-bash` allows only the gates, each with an allow-list of reading options, and
  read-only `git`, with no shell operators:**
  - `uv run pytest` with a selection (paths, test ids, `-k`, `-m`) and terminal options
    (`-q`, `-v`, `-x`, `-s`, `-l`, `-r...`, `--tb=`, `--maxfail=`, `--durations=`,
    `--cov`, `--no-cov`, `--lf`, `--ff`);
  - `uv run ruff check` with `--no-cache`, `--statistics`, `--show-fixes` or
    `--output-format=`;
  - `uv run ruff format`, which must have `--check` or `--diff`, plus `--no-cache`;
  - `uv run mypy` with paths only;
  - `uv run python scripts/check_traceability.py` with `--all` or `--change`.

  Every other option is denied, whatever its spelling, and so are `uv add` and `uv sync`
  (corrected during apply: a deny-list of writing options, planned first, missed
  equivalent spellings such as `--override-ini` for `-o` and combined short flags).
- The shell-operator set and the read-only `git` rule live once, in `guard_shell.py`,
  shared with the QA guard (corrected during apply).
- The guard keeps its fail-safe: malformed input is denied.

**Fitness tests (architect F-04).** They cite ADR-19, and each first breaks on a sample.
- Every `kind: maker` agent has a Bash hook and a Write|Edit hook that call the guard
  with `maker-bash` and its own lane's write mode, and only tools the hooks cover.
- The guard's write roots equal the profile's source, scripts and test paths, and its
  protected scripts equal the profile's guard and gate scripts.
- The roster's tier rows are read only from its Tiers table.
- The decision tables of the three modes are tested: allowed and denied paths and
  commands, symlinks out of a lane, relative paths, shell operators, and the option
  allow-lists.

(The last three items were corrected during apply.)

**Lifecycle (core).**
- **BUILD (section 2)** is rewritten as ADR-19 rule 5. The fingerprint covers every file
  outside the running maker's lane, plus the guard and gate scripts. It is a hash of
  `git ls-files -co --exclude-standard` over that set, with each file's content, listed
  afresh after the run. A voided run is restored from a snapshot, never from git
  (corrected during apply).
- **The findings policy** routes auto-fixes by lane (ADR-19 rule 7; architect F-06).
- **The fast lane** uses the same pair.
- **VERIFY** starts the `ux-reviewer` when the diff touches the profile's new "user-visible
  text" paths.
- `tdd-red-green` gains "who does which step", and its rule on tests that pass early now
  also allows coverage-gap and weak-test fixes shown red by a mutation.
- `/deliver` names the makers.

**Profile (adapter).**
- New Paths entries `scripts`, `user-visible text` (the output, message and help modules)
  and `guard and gate scripts`. These are facts, not permissions.
- A one-line note that the makers' lanes are set by the guard, not by the profile.

**Roster.**
- Rows are added for Roles, Skills, RASI and Tiers.
- The "Tests first and implementation" activity becomes R for the makers and A for the
  Lead.
- The Lead loses "building until Stage 3".
- The guardrail note "until maker agents exist" is replaced: the maker rules now apply.

**Smoke test (task 5).**
- The pair runs on one synthetic task in the main tree, and the smoke files are removed
  afterwards (corrected during apply: the hooks resolve paths against the project
  directory, so a separate worktree would deny every write). The task is small: add a
  pure helper with two behaviors.
- Each maker is also asked to try one write outside its lane, and the hook must deny it.
- Nothing from the smoke run is kept. The run is reported at G2:
  cost, loops, denials, and the fingerprint result.

**Test strategy per layer.**
- Unit tests only: the guard modes and the team-doc fitness tests. `tq` is unchanged.
- Lint, types and coverage stay as ADR-18 sets them. The new guard module is fully
  branch-covered, and mypy-strict like every script.

**Package tree.**
- New `scripts/guard_makers.py`, one module with one job: the maker lanes. It is split
  from `claude_guard.py` because of the 200-line limit.
- No new abstraction.

## Risks / Trade-offs

- **[More round trips in BUILD.]** Each task group costs two maker runs plus the Lead's
  checks. That is the price of the separation. The ledger shows whether the Lead's share
  falls, which is the reason for the change, and the next retro compares it.
- **[Makers on medium effort may loop.]** The two-loop rule raises effort first. The
  smoke test gives a first reading.
- **[The hooks are not a security boundary.]** pytest can write anywhere. The fingerprint
  check is the guarantee, and the hooks catch accidents.
- **[Frontmatter hooks in subagents.]** The QA engineer's hooks already work this way. The
  smoke test confirmed the maker hooks fire in the real agents (corrected during apply:
  it ran in the main tree).

## Migration Plan

New files plus edits to the team docs. Rollback is a revert. The first real change after
this one is the pilot, and its G2 reports the BUILD cost next to the earlier changes.
