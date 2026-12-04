# Tasks

Backlog items: groups 1 to 3 serve B-128. Two test-engineer runs: run A for group 1 (5
files), run B for group 2 (3 files). The Lead makes group 1 green (the guard scripts, the
agent, skill and record files are outside every maker's lane); the devops engineer makes
group 2 green. The drafter cannot run before a new session (L-37): this change's drafting
used general-purpose stand-ins.

## 1. The draft lane, the drafter and the team records (test engineer run A, then Lead)

- [x] 1.1 Tests for the guard, as design.md D2 says.
  - Tests: `tests/unit/test_guard_draft.py` (new: `draft-write` allowed under
    `openspec/changes/<name>/`, in a new subfolder of it, and on `BACKLOG.md`, `PLAN.md`,
    `docs/team/estimates.md` and `docs/team/retro-log.md`; denied under
    `openspec/changes/archive/`, on the archive folder, on `openspec/changes` itself, on
    `openspec/specs/`, `README.md`, `scripts/`, `tests/`, `src/tq/` and
    `.claude/settings.json`, through `..`, on a relative path, and through a symlink that
    points into the archive or out of the lane; `draft-bash` allows read-only git, one
    read-only search, `report`, `work`, `kpis` and `measures` of the agent costs script
    with each allowed option, and `openspec list`, `show` and `validate` with theirs; it
    denies `harvest`, no action, `agent_costs.py --repo`, `openspec archive`,
    `openspec show --store`, a pipe or `&&` after an allowed command, a move, `rm`, the gate
    command, `tq` and `curl`; the two reasons word for word; the file is 200 lines or
    fewer); `tests/unit/test_guard_makers.py` (`PROTECTED_SCRIPTS` ends with
    `scripts/guard_draft.py`; the ops lane denies it; the file is 200 lines or fewer);
    `tests/unit/test_claude_guard.py` (`decide` through the hook's JSON for `draft-write`
    and `draft-bash`, one allow and one deny each, the deny with its reason).
  - Reuse: the helpers and fixtures already in `tests/unit/test_guard_makers.py` and
    `tests/unit/test_claude_guard.py`; `tests/support/hook_payloads.py` (`PROJECT`, `bash()`,
    `write()`).
  - Design: D2, Signatures, Test strategy.
  - Signatures: `guard_draft.draft_allows(mode: str, tool_input: dict[str, object], project:
    Path) -> bool`; `guard_draft.draft_path_allowed(file_path: object, project: Path) ->
    bool`; `guard_draft.draft_command_allowed(command: object) -> bool`;
    `guard_draft.DRAFT_MODES`, `DRAFT_ROOTS`, `DRAFT_EXCLUDED`, `DRAFT_FILES`,
    `DRAFT_COMMANDS`, `DRAFT_REASONS`; `guard_makers.PROTECTED_SCRIPTS`;
    `claude_guard.decide(mode: str, payload: object, project: Path) -> Decision`.
  - Red: `guard_draft` is missing; the draft modes are unknown (`ask`); `PROTECTED_SCRIPTS`
    does not end with `guard_draft.py`.
  - Run: `uv run pytest tests/unit/test_guard_draft.py tests/unit/test_guard_makers.py
    tests/unit/test_claude_guard.py -q --tb=line -rf`.
- [x] 1.2 Tests for the lanes and the team records, as design.md D1, D3 and D4 say.
  - Tests: `tests/unit/test_maker_lanes.py` (`LANES` gains `drafter` with `draft-write` and
    `draft-bash`; a new test checks that `DRAFT_ROOTS + DRAFT_FILES` equal, as a set, the
    profile's `changes in progress`, `backlog`, `work plan`, `estimates record` and `retro
    log` paths, and `DRAFT_EXCLUDED` equals the `archived changes` path; the guard scripts
    line equals `PROTECTED_SCRIPTS` with `guard_draft.py` last; the drafter is fenced with
    its own modes and its hook commands start with the project guard; `guard_draft.py`
    imports only the standard library and the other guard scripts, with the existing sample
    that breaks it); `tests/unit/test_team_docs.py` (the roster's Roles table has a
    `Drafter` row naming `drafter`; its Skills row equals the agent file's `skills:` line;
    the RASI table has a `Drafter` column with `R` in "Proposal and spec delta" and
    "Backlog hygiene", `S` in the four rows of D4 and `–` in the others; `change-lifecycle`
    and `team-retro` name the `drafter`; the existing roster-and-guardrails test covers the
    tier row and "four makers" once the files agree).
  - Reuse: the roster and frontmatter readers in `tests/unit/test_team_docs.py`;
    `profile_line`, `profile_paths`, `makers` and `maker_problems` in
    `tests/unit/test_maker_lanes.py`.
  - Design: D1, D3, D4, Test strategy.
  - Signatures: none new (the tests read files).
  - Red: the roster has no such rows or column; the profile has no `retro log` path; the
    drafter's agent file is missing.
  - Run: `uv run pytest tests/unit/test_maker_lanes.py tests/unit/test_team_docs.py -q
    --tb=line -rf`.
- [x] 1.3 Code (Lead, `tdd-red-green`): the draft lane in the guard; makes 1.1 and the guard
  tests of 1.2 pass.
  - Code: `scripts/guard_draft.py` (new: constants, `draft_allows`, `draft_path_allowed`,
    `draft_command_allowed`), `scripts/claude_guard.py` (routes the two modes, docstring),
    `scripts/guard_makers.py` (`PROTECTED_SCRIPTS` gains a plain item; at most 200
    lines, a helper moved to `scripts/guard_shell.py` if needed, D2).
  - Design: D2.
  - Run: `uv run python scripts/run_gates.py`.
- [x] 1.4 The agent (Lead): `.claude/agents/drafter.md` (new, D1). Makes the fenced-maker
  tests of 1.2 pass.
- [x] 1.5 The roster (Lead, D4): `docs/team/roster.md` (Roles, Skills, RASI, Tiers,
  Guardrails). Makes the roster tests of 1.2 pass.
- [x] 1.6 The profile (Lead, D3): `docs/team/profile.md` (the `retro log` path, the draft
  files line, the guard scripts and guard roles lines, the lanes sentence, the watched line,
  the agent costs line with `measures`, the review diff line with `--with-changes`). Makes
  the profile tests of 1.2 pass.
- [x] 1.7 The lifecycle skill's delegation (Lead, D7): `.claude/skills/change-lifecycle/SKILL.md`,
  Starting agents: the "Delegate the reading, measuring and drafting" bullet (the `drafter`,
  the snapshot before each run, no edit of the draft lane during it, the diff since the
  snapshot after it, the delta spec's name check) and the "Work in parallel" bullet (the
  scheduling sentence of D7, and "to draft its records," removed).
- [x] 1.8 The lifecycle skill's phases (Lead, D7): PROPOSE step 3; G2 (the saved outputs and
  the five sections the `drafter` drafts); CLOSE steps 2, 3 and 5.
- [x] 1.9 The retro skill (Lead, D7): `.claude/skills/team-retro/SKILL.md`, step 1 (the
  Lead's record-writing commands first, then the `drafter` with `report`, `work`, `kpis`
  and `measures`) and step 6 (the retro-log entry). Makes the `team-retro` check of 1.2
  pass.
- [x] 1.10 The records (Lead, D8): `STRUCTURE.md`; one amendment note each in ADR-19's and
  ADR-31's Consequences; `docs/team/lessons.md` (L-61's `applied in`).
- [x] 1.11 Decisions and records (Lead): ADR-34 stays `proposed` (filed and indexed; check
  it against the final design); RK-32, RK-33 and RK-34 and the line for RK-31's mitigation
  go in the acceptance report's decisions until G2. Run: `uv run python scripts/run_gates.py`.

## 2. The review diff and `measures` (test engineer run B, then devops engineer)

- [x] 2.1 Tests for `--with-changes`, as design.md D5 says.
  - Tests: `tests/unit/test_review_diff.py` (with `--with-changes`, `full` and `since` keep
    a new and an edited file under `openspec/changes/<name>/` in the diff and the counts,
    also with `-- PATH`; without it, both leave them out as today; the snapshot holds the
    same tree either way; the flag is accepted before `--`; `pathspec` and `write_diff`
    with `with_changes`).
  - Reuse: the `repo` and `run` fixtures and the helpers already in
    `tests/unit/test_review_diff.py`.
  - Design: D5, Test strategy.
  - Signatures: `review_diff.pathspec(paths: Sequence[str], with_changes: bool = False) ->
    tuple[str, ...]`; `review_diff.write_diff(project: Path, old: str, new: str, out: Path,
    paths: Sequence[str] = (), with_changes: bool = False) -> tuple[int, int, int]`;
    `review_diff.main(argv: Sequence[str] | None = None) -> int`.
  - Red: `--with-changes` is an unknown option (exit 2).
  - Run: `uv run pytest tests/unit/test_review_diff.py -q --tb=line -rf`.
- [x] 2.2 Tests for the measures' definitions, as design.md D6 says.
  - Tests: `tests/unit/team/test_lead_measures.py` (new), one test per definition, with
    small hand-built transcripts (in the test, or under `tests/fixtures/`): a call counted
    once per `tool_use` id; `is_read_call` for each tool name, the `mcp__codegraph__`
    prefix, each leading word with `cd <dir> &&`, `NAME=value` and `rtk` in front, `sed -n`
    against `sed -i`, `git`'s five read subcommands against `git commit`, and a `Bash`
    that is not a read; work ended by a notification, by a stop and open to the session's
    last timestamp, for an `Agent` start and a background `Bash` start (task id read from
    the start's result), and a timer and the watchdog that are not work; a user message
    (string content) against a tool result (list content); a wait, no wait with no work
    running, no wait with a user message inside the gap, no wait at a gap of exactly 120 s;
    a silent stretch and none at exactly 300 s, between lines that hold a `text` block; a
    stale timer (notified with no work running), and none when it was stopped or work was
    running; an unreadable line and a line without a timestamp skipped.
  - Reuse: none (the first test file for the module); the line builders are local helpers
    of this file.
  - Design: D6, Test strategy.
  - Signatures: `lead_measures.SessionMeasures`; `lead_measures.read_lines(path: Path) ->
    list[dict[str, object]]`; `lead_measures.is_read_call(name: str, tool_input: dict[str,
    object]) -> bool`; `lead_measures.measure_session(session_id: str, lines:
    list[dict[str, object]]) -> SessionMeasures | None`.
  - Red: `lead_measures` is missing.
  - Run: `uv run pytest tests/unit/team/test_lead_measures.py -q --tb=line -rf`.
- [x] 2.3 Tests for the measures' output, as design.md D6 says.
  - Tests: `tests/unit/team/test_lead_measures.py` (the same file): `format_table` gives
    the header with the columns exactly as D6 lists them, a row (the session's first 8
    characters, `Start` as `YYYY-MM-DD HH:MM` in UTC, minutes with one decimal, `Read %` a
    whole number, halves up), and the `Total:` line exactly; the rows are ordered by first
    timestamp; `select_sessions` keeps a session when it has an assistant line on or after
    `--since` and measures the whole session, does not read subagent files, and gives `[]`
    for an unknown `--session` and for a missing transcript folder; `print_report` prints
    `No Lead session in the window.` and returns 0 for an empty window, an unknown
    `--session` and a missing folder.
  - Reuse: the builders of 2.2.
  - Design: D6.
  - Signatures: `lead_measures.select_sessions(project: Path, since: str | None, session:
    str | None) -> list[SessionMeasures]`; `lead_measures.format_table(rows:
    list[SessionMeasures]) -> str`; `lead_measures.print_report(project: Path, since: str |
    None, session: str | None) -> int`.
  - Red: as 2.2.
  - Run: as 2.2.
- [x] 2.4 Tests for the subcommand's arguments, as design.md D6 says.
  - Tests: `tests/unit/test_agent_costs.py`: `measures` parses with `--since` and
    `--session`; `main(["measures", ...])` with `--home` on a throwaway transcript folder
    prints the table; `measures --since 2026-13-01` is a usage error (exit 2, as for the
    other actions); `agent_costs.py` is 200 lines or fewer.
  - Reuse: the argument and `--home` helpers already in `tests/unit/test_agent_costs.py`.
  - Design: D6.
  - Signatures: `agent_costs.parse(argv: list[str]) -> argparse.Namespace`;
    `agent_costs.main(argv: list[str]) -> int`.
  - Red: `measures` is not one of the actions' choices (exit 2).
  - Run: `uv run pytest tests/unit/test_agent_costs.py -q --tb=line -rf`.
- [x] 2.5 Code (devops engineer, `tdd-red-green`): `--with-changes`; makes 2.1 pass.
  - Code: `scripts/review_diff.py` (docstring usage lines, `pathspec`, `write_diff`, `run`,
    `parse`).
  - Design: D5.
  - Run: `uv run python scripts/run_gates.py`.
- [x] 2.6 Code (devops engineer, `tdd-red-green`): the measures module; makes 2.2 and 2.3
  pass.
  - Code: `scripts/team_lib/lead_measures.py` (new).
  - Design: D6.
  - Run: `uv run python scripts/run_gates.py`.
- [x] 2.7 Code (devops engineer, `tdd-red-green`): the subcommand; makes 2.4 pass, with
  `agent_costs.py` kept within 200 lines.
  - Code: `scripts/agent_costs.py`.
  - Design: D6.
  - Run: `uv run python scripts/run_gates.py`.

## 3. Integration checks (Lead, after group 2)

- [x] 3.1 Run `measures` once on this repository's real transcripts (`uv run python
  scripts/agent_costs.py measures --since 2026-12-01`, a read-only command) and check one
  session's calls and read share by hand against the transcript; check `measures --session
  <unknown id>` prints `No Lead session in the window.`.
- [x] 3.2 Run the snapshot diff once on a real edit: `review_diff.py full HEAD <scratch>/pre.diff
  <scratch>/before.snap --with-changes`, change a file under `openspec/changes/` and a new
  file, then `since <scratch>/before.snap <scratch>/after.diff --with-changes`: both show
  in the diff, and the real index is untouched. Revert the edit.
- [x] 3.3 The `verify` task; `code-reviewer` on the diff; `/architect review
  delegate-lead-drafting` if it prints a `TRIGGER`; the `prompt-auditor` on the agent,
  skill and team-record edits; `/spec-review calibrate` after the prompt audit's fixes if
  `diff-first-reading` was touched (it is not planned); no UX review (no user-visible
  product text); triage by the findings policy. The Lead reads the fingerprints of group
  2's devops run (`sha256sum -c`, `check ops`) before it trusts the green report.
- [x] 3.4 `/qa delegate-lead-drafting`: the product is unchanged, so the QA pack only, with
  its exact results.
- [x] 3.5 The acceptance report (`acceptance.md`) with the gates, reviews, costs and the
  estimate against the actuals. It says that the drafter's first run is in the next change's
  session (L-37), that its edit takes effect from then, and that this change's own drafting
  used general-purpose stand-ins.
