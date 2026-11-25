# Tasks

## 1. Safety first: the guard and the hook (tests first)

- [x] 1.1 Write `tests/unit/test_claude_guard.py`: the decision table in design.md for the `real-database` mode (ask versus allow, including the false-positive cases), the `qa-bash` allowlist (allowed: `uv run python scripts/qa_run.py ...` and read-only git; denied: anything with `;`, `&&`, `|`, `>`, backticks or `$(`, any direct `tq`, `sqlite3`, `rm`, `python3 -c`), the `qa-write` mode (allowed only under `qa/`, resolved against the project directory, `..` and symlinks rejected), malformed input and an internal error (must answer `ask` for the project hook and `deny` for the agent hooks, never allow). Run `uv run pytest tests/unit/test_claude_guard.py` and confirm it fails because `scripts/claude_guard.py` does not exist.
- [x] 1.2 Implement `scripts/claude_guard.py` (standard library, answers in the documented JSON; may use a small module beside it to stay under 200 lines). Run the tests until they pass; mutation-check: make the project mode allow `uv run tq list`, make `qa-bash` allow `;`, make `qa-write` accept `qa/../src/x`; confirm a named test fails for each; restore.
- [x] 1.3 (wired, not yet live: the file is only loaded after a restart; see the report) Create `.claude/settings.json` with the `PreToolUse` Bash hook (`python3 "$CLAUDE_PROJECT_DIR/scripts/claude_guard.py" real-database`). Verify by feeding the script a Bash payload on stdin, and in the live session with a harmless probe (`tq --help`, which should prompt; decline it or approve it, it touches no data) and `XDG_DATA_HOME=$(mktemp -d) tq --help` (no prompt). Report what happened.

## 2. The runner (tests first)

- [x] 2.1 Write the unit tests for the transcript parser and matcher (`$`, `!`, `[exit N]`, `<TIME>`, `<ANY>`, `...`, directives, `@known`), for the sandbox (fresh data directory per scenario, `HOME` and `TZ` set, the real home refused, `@db v1|v2|corrupt` and `@readonly` set up correctly, `@parallel` runs commands at once), for selection from a plain list of paths and `areas.json`, for `--check-defects`, and for the run summary (PASS, FAIL, KNOWN, FIXED?). Confirm they fail for the right reason (modules missing).
- [x] 2.2 Implement the runner and its modules and `scripts/qa_run.py` (`--all`, `--since REV`, `--ids`, `--explore FILE` which prints actual output without asserting, `--check-defects`, `--tq PATH` to test a given executable). Run the tests; mutation-check: let the sandbox pass `XDG_DATA_HOME` through unchanged, make `@known` failures count as failures, make `<TIME>` match anything; confirm each is caught; restore.
- [x] 2.3 Extend the size test in `tests/unit/test_architecture.py` to `scripts/` (200 lines) and make the new scripts pass it. Run `uv run pytest tests/unit/test_architecture.py`.

## 3. The files and their format tests

- [x] 3.1 Write `tests/unit/test_qa_files.py`: `qa/DEFECTS.md` format (fields, unique IDs, severity and status values, scenario exists, `@known` consistent with status, `fixed-in` names an archived change, `deferred` names an open backlog item), `qa/areas.json` (valid, every scenario tag is a known area), scenario files (unique IDs, every scenario has at least one tag, heading format), `qa/LOG.md` entry headings. Run with an empty `qa/` and confirm it fails for the right reason.
- [x] 3.2 Create `qa/README.md`, `qa/charters.md` (the corner-case classes and session ideas), `qa/areas.json`, an empty `qa/DEFECTS.md` and `qa/LOG.md` with their headers, and add `qa/scratch/` to `.gitignore`. Run the format tests until they pass.

## 4. The agent and the routine

- [x] 4.1 Write `.claude/agents/qa-engineer.md` (tools, model, body and the agent-scoped `hooks:` for Bash and Write/Edit) and `.claude/commands/qa.md` (`/qa [change-name | all]`: select and run Tier 1, start the agent with the selection and results, check that only `qa/` changed, show its report). Verify the frontmatter against the documentation fields quoted in design.md.
- [x] 4.2 Add the routine: a `CLAUDE.md` bullet (stay under 60 lines), a `rules.tasks` line and an `operations.archive.guidance` line in `openspec/config.yaml`. Verify with `openspec instructions tasks --change add-qa-engineer --json` and `openspec instructions archive --change add-qa-engineer --json` that the new lines show.

## 5. The first run (dogfooding)

- [x] 5.1 Restart is required for the new agent to register; if it is not registered, run it through a general-purpose agent that follows its body, as was done for spec-reviewer, and say so. Run `/qa all`: the agent writes the initial pack (every user-facing command, the realistic sessions, the fault classes) and logs defects. Verify: D-01 to D-05 from the exploration are logged with exact repros, each with a `@known` scenario; the format tests pass; `uv run python scripts/qa_run.py --all` reports every other scenario PASS and the known ones KNOWN; and `git status` shows only `qa/` changed by the agent.
- [x] 5.2 Review the pack: remove any scenario that duplicates an end-to-end test without adding something, and confirm the hooks held (the agent never ran `tq` directly). Report the counts: scenarios by area, defects by severity.
- [x] 5.3 Defer the open crash defects explicitly: set `deferred: B-18` on each so the archive gate passes; confirm `uv run python scripts/qa_run.py --check-defects` exits 0 and lists them.

## 6. Integration

- [x] 6.1 Edit B-04 in `BACKLOG.md` to the formatter hook only (the real-database protection is delivered here). Run `uv run pytest tests/unit/test_backlog.py`.
- [x] 6.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`, and `qa_run.py --all`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (no spec sync) and commit. At archive: the new archive guidance applies to this change itself.
- Next change: `fix-database-error-handling` (B-18), the first one to run through the whole new loop: failing automated test, fix, QA verification, defects marked fixed then verified.
