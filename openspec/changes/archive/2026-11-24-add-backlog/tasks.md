# Tasks

## 1. Backlog test (test first)

- [x] 1.1 Write `tests/unit/test_backlog.py`: a parser for the format in design.md, parser tests on inline samples (well-formed file; duplicate ID; missing field; bad kind; bad date; empty or "someday" trigger; done item with `closed: change x` and with `dropped: reason`; `TODO` with and without an ID; a `TODO(B-nn)` naming a missing or closed item), and one test over the real `BACKLOG.md`, the archive folders and the real `.py` files. Run `uv run pytest tests/unit/test_backlog.py` and confirm the real-file test fails because `BACKLOG.md` does not exist while the parser tests pass.
- [x] 1.2 Create `BACKLOG.md` with the intro and the 13 seed items from design.md (B-01 to B-13). Run `uv run pytest tests/unit/test_backlog.py` and confirm it passes.
- [x] 1.3 Mutation-check each rule on a scratch copy of `BACKLOG.md` and one scratch `.py` file: duplicate an ID, delete a `trigger` line, set `kind: other`, write `trigger: someday`, close an item with a change name that has no archive folder, and add `# TODO fix` to a source file. Confirm the real-file test names each problem; restore every file.
- [x] 1.4 Run `uv run ruff check --no-cache`, `uv run ruff format --check --no-cache` and `uv run mypy`, and confirm no errors.

## 2. Capture and review hooks

- [x] 2.1 Add to `openspec/config.yaml` a `rules.proposal` entry (check `BACKLOG.md` for open items whose trigger matches; fold them in or mention them; name the ones this change completes) and a line in `operations.archive.guidance` (add debt or deferrals with a trigger; close completed items, naming the change). Verify with `openspec instructions proposal --change add-backlog --json` that `rules` shows the proposal rule, and with `openspec instructions archive --change add-backlog --json` that the guidance shows the new line; run `openspec validate --all --strict`.
- [x] 2.2 Add to `.claude/commands/spec-review.md` the step that turns declined or deferred findings into `BACKLOG.md` items (kind `spec`, origin the review date, a trigger), done by the main session after the user decides. Verify by reading the file; it must keep the agent read-only.
- [x] 2.3 Add the "later" rule to `CLAUDE.md` (one bullet under Workflow, pointing at `BACKLOG.md`) and the `TODO(B-nn)` rule to `.claude/rules/architecture.md`. Verify `wc -l CLAUDE.md` stays under 60 and no rule is stated in two files.

## 3. Integration

- [x] 3.1 The assistant cannot run `/doctor prompt-audit` (B-10 tracks it for the user). Instead grep the edited instruction files for emphasis words (MUST, NEVER, ALWAYS, CRITICAL, IMPORTANT) and report the result.
- [x] 3.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (no spec sync: no deltas). At that archive, apply the new archive rule to this very change: add any debt it created and close nothing (it completes no item).
- Later, separate: a listing script, only if the file passes about 20 items.
