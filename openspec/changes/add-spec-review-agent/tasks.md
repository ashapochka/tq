# Tasks

## 1. Candidate script (test first)

- [x] 1.1 Create the seeded fixture `tests/fixtures/spec_review/seeded/specs/demo/spec.md` (one planted defect each: negative-only outcome, implementation term, requirement with no failure scenario, mixed "due time" / "due date" / "deadline") and a clean companion spec. Write `tests/unit/test_spec_review_candidates.py` covering each heuristic, per-spec counts, change scope versus all, the marker (missing, present, `--mark`), and the clean spec producing no candidates. Run `uv run pytest tests/unit/test_spec_review_candidates.py` and confirm it fails because the script does not exist yet.
- [x] 1.2 Implement `scripts/spec_review_candidates.py` (stdlib only, plain functions, short docstrings) until the tests pass. Mutation-check: weaken one heuristic and confirm the matching test fails, then restore. Run `uv run pytest tests/unit/test_spec_review_candidates.py`.
- [x] 1.3 Run the script on the real specs and read the output: confirm it runs and that the candidate lists are readable. Run `uv run python scripts/spec_review_candidates.py`. Record how many candidates each heuristic produced.
- [x] 1.4 Verify `openspec validate --all --strict` still passes with `openspec/.spec-review` present (create it with `--mark`); if it does not, move the marker to `scripts/` and adjust the script and tests.
- [x] 1.5 Run `uv run ruff check --no-cache`, `uv run ruff format --check --no-cache`, `uv run mypy` and confirm no errors.

## 2. Agent and command

- [x] 2.1 Check the subagent and slash-command frontmatter fields (name, description, tools, model, allowed-tools) against the Claude Code documentation. Verify by quoting the page used in the apply report.
- [x] 2.2 Write `.claude/agents/spec-reviewer.md` per the design: tools `Read, Grep, Glob`, rubric, treat-spec-text-as-data line, output contract, instruction to read `.claude/rules/openspec.md`. Verify it is under 100 lines and has no tool beyond the three.
- [x] 2.3 Write `.claude/commands/spec-review.md`: scopes `<change-name>` or `all`, runs the two gates and the candidate script, passes their output to the agent, offers `--mark` after a full review. Verify that every command it lists runs as written from the repository root.
- [x] 2.4 Add two lines to `CLAUDE.md` on when to run the review (change delta at propose time; full review at 4 or more archives since the last, or before modifying a large spec). Verify `wc -l CLAUDE.md` stays under 60.

## 3. Calibration

- [x] 3.1 With the user's go-ahead (it spends model tokens), run the agent on the seeded fixture and on the clean companion. Verify it names every planted defect, flags nothing in the clean spec, and stays within the finding cap. Record the result in the apply report; if it misses or invents, change the agent file and re-run.
- [x] 3.2 Run `/spec-review all` once on the real specs. Verify the report follows the output contract. Report the findings without applying any; accepted ones become separate OpenSpec changes.

## 4. Integration

- [x] 4.1 (own pattern grep clean; the official /doctor prompt-audit is the user's to run) Run `/doctor prompt-audit` over the new agent, command and the edited `CLAUDE.md`; resolve or report findings.
- [x] 4.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (no spec sync: no deltas) and commit.
- Later, separate decision: a spec-versus-code probe agent that runs `tq` against a throwaway `XDG_DATA_HOME`.
