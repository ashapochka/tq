# Tasks

Every group serves the change's backlog items: B-37, B-38, B-39, B-41, B-43. Groups follow
the design's grouping rule: by who turns the tests green. Group 1 is made green by the Lead
(guard and gate scripts, ADR-19), group 2 by the software engineer, group 3 by the Lead
(docs, agents, skills, configuration).

## 1. Lead commands and maker moves (guard and gate scripts)

- [x] 1.1 Tests (test engineer), one run, in `tests/unit/test_run_gates.py`,
  `tests/unit/test_lane_fingerprint.py`, `tests/unit/test_guard_makers.py`,
  `tests/unit/test_claude_guard.py` and `tests/unit/test_maker_lanes.py`, from design parts 1,
  2 and 4:
  - `run_gates`: `GATES` equals the profile's Gates in order; with fake gates, `uv sync`'s
    stand-in runs first and alone, a failing first gate marks the rest `skip`, the others run
    in parallel (two gates that each wait for the other's marker file both pass), the report
    lines, summaries (last line; pytest's `TOTAL` after ` | `), the failure tail of 30 lines,
    the total line, log files, exit 0, 1 and 2.
  - `lane_fingerprint`: in a throwaway git repository, `save` then `check` is unchanged;
    edits outside the lane show as `modified`, `added`, `removed`; edits inside the lane do
    not; a new `.venv/**/*.pth`, `sitecustomize.py` or `usercustomize.py` shows as `added`;
    protected scripts are guarded for `code`; `restore` deletes added files and brings back
    the rest; exit statuses and the messages for an existing or missing fingerprint.
  - guard: `test-bash` and `code-bash` allow what `maker-bash` allowed; both allow
    `uv run python scripts/run_gates.py` with no options and deny it with any; `git mv`,
    `git rm` (`-q`, `-r`, `-f`, `--`) and plain `rm` are allowed only when every path is in
    the maker's own lane and not a protected script; `-r` on a lane root, another option, a
    path in the other lane, or a shell operator is denied; each maker's hook names its own
    mode; `maker-bash` no longer exists.
  See each fail for the stated reason (no module, unknown mode). Run:
  `uv run pytest tests/unit/test_run_gates.py tests/unit/test_lane_fingerprint.py tests/unit/test_guard_makers.py tests/unit/test_claude_guard.py tests/unit/test_maker_lanes.py`.
- [x] 1.2 Write `scripts/run_gates.py`, `scripts/lane_fingerprint.py`, `scripts/guard_moves.py`;
  change `scripts/guard_makers.py` (modes, `PROTECTED_SCRIPTS`, the gate command) and the two
  maker agents' hook lines; add the three scripts to the profile's guard and gate scripts
  (Lead, `tdd-red-green`). Makes 1.1 pass at 100% branch coverage. Run:
  `uv run pytest --cov` on the files of 1.1, `uv run mypy`, ruff.

## 1b. The real-database guard's fallback (Lead; user request in BUILD)

- [x] 1b.1 Tests (test engineer) in `tests/unit/test_claude_guard.py` (or the guard_shell
  tests where `runs_tq_without_sandbox` is tested), from design part 4b: an unsplittable
  command that runs `tq` as a command word (at a line start, after `;`, `&&`, `|`, `(`, a
  backtick or `$(`, with a path prefix, after assignments) still asks; `tq.cli` and
  `python -m tq` still ask; an unsplittable command that names `tq` only in a path, in
  `tqdm`, or later in a line does not ask; a multi-line heredoc with an apostrophe and
  `src/tq/` paths does not ask. See the new non-ask cases fail. Run:
  `uv run pytest tests/unit/test_claude_guard.py`.
- [x] 1b.2 Change `scripts/guard_shell.py` (Lead, protected). Makes 1b.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 2. Review diff and the cost report's first call (software engineer)

- [x] 2.1 Tests (test engineer) in `tests/unit/test_review_diff.py` and
  `tests/unit/test_agent_costs.py`, from design parts 3 and 8:
  - `review_diff`: in a throwaway repository, `full` writes the diff of tracked changes and
    new files against the base, leaves out `openspec/changes`, writes the tree id, and
    prints `wrote <out>: <n> files, +<a> -<d>`; `since` writes only changes after the
    snapshot; the real index is unchanged after both; exit 2 for an unknown base, a missing
    snapshot and a malformed one.
  - `agent_costs.py report --run <id>` prints `First call: <n> tokens of context.` from the
    transcript (input plus cache-read plus cache-write of the first assistant message), and
    `First call: unknown (transcript not found).` without one.
  See them fail. Run: `uv run pytest tests/unit/test_review_diff.py tests/unit/test_agent_costs.py`.
- [x] 2.2 Write `scripts/review_diff.py`; add `first_call_tokens` to
  `scripts/team_lib/transcripts.py` and the line to `scripts/agent_costs.py` (software
  engineer). Makes 2.1 pass. Run: `uv run python scripts/run_gates.py`.

## 3. Reviews, lifecycle, lessons record and docs (Lead)

- [x] 3.1 Tests (test engineer) in `tests/unit/test_team_docs.py` and
  `tests/unit/test_team_profile.py`, from design parts 5, 6 and 7 and ADR-20's fitness test:
  - the `code-reviewer`, `spec-reviewer`, `ux-reviewer` and `solution-architect` agents list
    `diff-first-reading`, and the roster's Skills table says so;
  - the profile's Paths has the `watched at G2` key and every path under it exists;
  - the lessons record: `L-nn` headings unique and increasing; fields in order; status
    patterns; no `trial until R-nn` at or before the last `R-nn` heading of the retro log;
    every `applied in` path exists; every `adapter` line has `on a new project:`; the file is
    among the core files of the project-term check. Each rule has a sample that breaks it;
  - the roster guardrail (G1 answer 1): every checker except the QA engineer defaults to opus
    or above, in the roster table and the agent files, with a sample roster that breaks it.
  See them fail (no skill, no key, no record). Run:
  `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py`.
- [x] 3.2 Write `.claude/skills/diff-first-reading/SKILL.md`; edit the four reviewer agents
  (skill, reading sections, rule remits); the `change-lifecycle` skill (design part 6 and 7);
  `.claude/commands/deliver.md` (allowed scripts) and `.claude/commands/architect.md`
  (diff-first `review`); `openspec/config.yaml` (design and tasks rules);
  `docs/team/profile.md` (Scripts, watched paths); `docs/team/roster.md` (opening lines,
  Skills table, the reviewers guardrail as answered at G1); `docs/team/lessons.md` (seed
  entries, design part 7); `STRUCTURE.md` (Lead). Makes 3.1 pass. Run:
  `uv run python scripts/run_gates.py`.
- [x] 3.3 Prompt audit (ADR-13, ADR-17) on the new skill, the four agents, the two maker
  agents' hook lines and the lifecycle, briefed diff-first (design part 5); apply the fixes;
  rerun the gates.

## 3b. Fixes from VERIFY (design, "Fixes from VERIFY")

- [x] 3b.1 Tests (test engineer) for F-01 to F-07: in `tests/unit/test_guard_makers.py`
  (glob paths denied; stdlib names in `scripts/` denied for `code-write` and `code-bash`
  moves; the folder-holding-a-protected-script case through `move_allowed`),
  `tests/unit/test_claude_guard.py` (wrapped `tq` still asks), `tests/unit/test_run_gates.py`
  (a gate that cannot start), `tests/unit/test_lane_fingerprint.py` (an unreadable file at
  `save`; outside a git repository), `tests/unit/test_review_diff.py` (a force-added ignored
  file), and the import order of `tests/unit/test_review_diff.py`. See them fail.
- [x] 3b.2 Lead: `guard_moves.py`, `guard_shell.py`, `guard_makers.py`, `run_gates.py`,
  `lane_fingerprint.py` (F-01 to F-05, F-09). Software engineer: `review_diff.py` (F-06).
  Run: `uv run python scripts/run_gates.py`.
- [x] 3b.3 Fixes pass: the code reviewer and the prompt audit on the diff since the review
  snapshot, with the findings fixed.

## 4. Verify

- [x] 4.1 Code review on the change's diff (`code-reviewer`), written with
  `review_diff.py full`; triage; the proposed mutations; the fixes pass on
  `review_diff.py since`.
- [x] 4.2 `/architect review speed-up-change-turnaround`, which stops by itself when nothing
  structural changed, and its report if it ran.
- [x] 4.3 `/qa speed-up-change-turnaround`: scripted pass and an exact report. `tq` is
  unchanged.
- [x] 4.4 Harvest; `report --change`, `work --change`, and `report --run` for this session
  (with its first call). Record the R-03 baseline numbers from design part 7 in
  `acceptance.md`.
- [x] 4.5 Write `acceptance.md`, including the maker edits to watched paths.
