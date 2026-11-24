# Tasks

## 1. README-tree test (test first)

- [x] 1.1 Write `tests/unit/test_readme_tree.py`: parser tests on inline samples (ignores wrapped description lines, finds nested paths) plus the real check of README against `src/tq/`. Run `uv run pytest tests/unit/test_readme_tree.py` and confirm it fails for the right reason (parser missing), not an import typo.
- [x] 1.2 Make the tests pass with the parser and comparison helper in the same file. Mutation-check: rename a README entry and add a stray `src/tq/x.py`, confirm the real check fails naming both, then restore. Run `uv run pytest tests/unit/test_readme_tree.py`.
- [x] 1.3 Run `uv run ruff check --no-cache`, `uv run ruff format --check --no-cache`, `uv run mypy` and confirm no errors.

## 2. CLAUDE.md and rules

- [x] 2.1 Write `CLAUDE.md` (about 50 lines): project, commands and gates with `--no-cache`, workflow (OpenSpec, contract-first, commit only when asked), real-database safety rule, lessons, pointers. Verify `wc -l` is under 80 and every command listed runs as written.
- [x] 2.2 Write `.claude/rules/architecture.md` (`paths: src/tq/**`) and `storage.md` (`paths: src/tq/storage/**`) and `dates.md` (`paths: src/tq/domain/due/**`). Verify each has valid frontmatter, is under 60 lines, and its statements match the code and `tests/unit/test_architecture.py`.
- [x] 2.3 Write `.claude/rules/testing.md` (`paths: tests/**`) and `openspec.md` (`paths: openspec/**`). Verify they agree with `pyproject.toml` markers and `scripts/check_traceability.py`.
- [x] 2.4 (one-home check done; prompt-audit left to the user, see report) Check one home per fact: grep for each moved rule and confirm it appears in one file only (README tree excepted). Run `/doctor prompt-audit` and report its findings.

## 3. config.yaml trim

- [x] 3.1 Replace the `context` block in `openspec/config.yaml` with the stack sentence and pointers to `CLAUDE.md` and `.claude/rules/`; keep `rules` and `operations` unchanged. Verify `openspec validate --all --strict` passes and `openspec instructions proposal --change add-claude-project-guidance --json` still returns a `context`.
- [x] 3.2 Add one pointer line to `CLAUDE.md` in the README Development section. Verify the README still renders its tables (read it back).

## 4. Integration

- [x] 4.1 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov` (expect 788 tests plus the new ones, 100% branch coverage), traceability, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive the change (no spec sync: it has no deltas) and commit.
- Decide separately on the permission rule (`tq add` asks first) and the formatter hook.
