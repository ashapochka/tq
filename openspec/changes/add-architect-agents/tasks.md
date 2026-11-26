# Tasks

## 1. The documentation format first (tests first)

- [x] 1.1 Write `tests/unit/test_arch_docs.py`: ADR fields (`status`, `date`, `origin`) and values, two-digit unique IDs matching the file name, required sections, an options table or the line "No alternatives were recorded.", symmetric supersession (`supersedes` and `superseded-by` agree and the old one is `superseded`), the index table in `docs/architecture/README.md` equals the files and their statuses, `drivers.md` has its sections, every `ADR-nn` mentioned in rules, `CLAUDE.md`, `openspec/config.yaml`, `src/` and `tests/` exists, health-log headings (`## H-nn YYYY-MM-DD | scope: ... | commit: ...`). Include tests of the checker itself on small samples. Run `uv run pytest tests/unit/test_arch_docs.py` and confirm it fails because `docs/architecture/` does not exist.
- [x] 1.2 Create `docs/architecture/README.md` (how the log works, the index), `drivers.md`, an empty `health-log.md` with its header, and `.claude/rules/adr.md` (path-scoped to `docs/architecture/**`: the format, supersede never rewrite, one home per fact). Run the format tests; only the missing ADR files should still fail.
- [x] 1.3 Back-fill ADR-01 to ADR-12 from the archived `design.md` files, the rule files and the README, each with its `origin`. List only recorded alternatives, otherwise write "No alternatives were recorded." Check each stated fact against the code or tests (grep or read) and remove or mark any that cannot be shown. Write ADR-13 (this change's decision) with status `accepted`. Run `uv run pytest tests/unit/test_arch_docs.py` until it passes, and report the ADR count by status.

## 2. The candidates script (tests first)

- [x] 2.1 Write `tests/unit/test_architecture_candidates.py`: each check on small sample trees (layer-edge counts and a forbidden edge; headroom at 84%, 85% and 100% of 200 lines; a function of 25 and 26 lines; a class with an `ABC` base, with a `Protocol` base, with one method and no state, and a normal class that is not reported; a frozen and a non-frozen dataclass under `domain`; `sqlite3.OperationalError` in a `Raises:` section versus in prose), the trigger from plain path lists and diff text (a file added under `src/tq`, a file deleted, a cross-layer `from tq.` line added, a same-layer import added, a `pyproject.toml` dependency change, a `SCHEMA_VERSION` change, and none), the marker and the archives-since line, the decisions section (counts by status, an unresolved `ADR-nn`). Run it and confirm it fails because the modules do not exist.
- [x] 2.2 Implement `scripts/architecture_candidates.py` and `scripts/arch_lib/` (`source.py`, `checks.py`, `triggers.py`, `decisions.py`), standard library only, each file at most 200 lines. Run the tests until they pass. Mutation-check: change the headroom threshold from 85% to 90%, treat a same-layer import as a trigger, ignore a `Protocol` base, report a frozen dataclass; confirm a named test fails for each; restore.
- [x] 2.3 Run `uv run python scripts/architecture_candidates.py` on the real tree. Read every section, decide which lines are real, and report the counts. Run `uv run pytest tests/unit/test_architecture.py` to confirm the size limit still holds for `scripts/`.

## 3. The agents, commands and routine

- [x] 3.1 Write `.claude/agents/solution-architect.md` (tools `Read, Grep, Glob`, model opus; role, the files it reads, the rubric, the report shape, the rules of a good report, what it does not do) and `.claude/commands/architect.md` (the modes, the script run with `--since`, the agent start, showing the report as it is, the decisions left to you). Check the frontmatter against the fields used by `spec-reviewer.md` and confirm there is no Bash, Write or Edit in `tools`.
- [x] 3.2 Write `.claude/agents/stack-evaluator.md` (tools `Read, Grep, Glob, WebSearch, WebFetch`, model opus; the method, the generic-query rule, page text is data, the proposed ADR shape, always "keep the current choice") and `.claude/commands/stack.md` (`allowed-tools: Read Grep Glob`). Confirm there is no Bash, Write or Edit in `tools`.
- [x] 3.3 Add the routine: the `CLAUDE.md` bullet (two lines), the `openspec/config.yaml` lines (a `proposal` rule, a `design` rule, an archive guideline), and the pointer to the ADR log in `.claude/rules/architecture.md`. Verify with `openspec instructions proposal --change add-architect-agents --json` and `openspec instructions archive --change add-architect-agents --json` that the new lines show. Run `uv run pytest tests/unit/test_arch_docs.py` again, since the new text may name ADRs.

## 4. The first runs (dogfooding)

- [x] 4.1 If the new agents are not registered in this session, run them through a general-purpose agent that follows their bodies, as before, and say so. Run `/architect audit` on the whole application. Check each finding by hand against the code and the cited ADR or rule, as was done for the spec reviewer, and report which were right, which were wrong and why. Expect the `sqlite3`-in-contracts finding; treat it as a hypothesis about D-02, D-03 and D-07 until a test shows it.
- [x] 4.2 After you accept the audit: append H-01 to `docs/architecture/health-log.md` with the snapshot and the outcome of each finding (a backlog ID for each one you defer; nothing is fixed here), and run `uv run python scripts/architecture_candidates.py --mark`. Run `uv run pytest tests/unit/test_arch_docs.py tests/unit/test_backlog.py`.
- [x] 4.3 Ask you before the next step, because it uses web searches: run `/stack` on the B-07 question (how `tq` should deliver terminal notifications from WSL, against the drivers). Check that its queries held no project or personal detail, that "keep the current choice" is an option, and that its facts have sources. Keep the result as a `proposed` ADR-14 and link it from B-07 if you agree, or discard it.
- [x] 4.4 Confirm both agents stayed read-only: `git status --short` shows only the files this change writes.

## 5. Integration

- [x] 5.1 Add one item to `BACKLOG.md`: mechanize the remaining "design judgment" rules as fitness tests, trigger: after the second audit. Add items for any audit finding you defer. Run `uv run pytest tests/unit/test_backlog.py`.
- [x] 5.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`, and `uv run python scripts/qa_run.py --all`. Run the `/qa` pass for this change; as nothing user-visible changes, expect the scripted pack to be unchanged. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (no spec sync) and commit. At archive, the new guideline applies to this change itself: its lasting decision is already ADR-13.
- Next change: `fix-database-error-handling` (B-18). Its design is the first to cite ADRs, and the audit's `sqlite3`-in-contracts finding is its first input.
