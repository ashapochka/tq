# Tasks

Backlog items: every group serves B-172. Two test-engineer runs: run A for group 1, run B for
group 2. The devops engineer makes group 1 green (`scripts/secret_scan.py`, `scripts/run_gates.py`,
`pyproject.toml`); the Lead makes group 2 green (`scripts/guard_phase.py` lies in the Lead's
lane) and does groups 3 and 4. No delta specs (`skip_specs: true`).

## 1. Secret scan and gate (test engineer run A, then devops engineer)

- [x] 1.1 Tests, as design.md D3 and D4 say.
  - Tests: new `tests/tooling/unit/test_secret_scan.py` (real gitleaks on a temporary git
    repository with a fake AWS-shaped key built at run time; fake binaries for the error
    paths; the pinned-hash check; `candidate_files`; the exact output of each mode and
    `--history`); `tests/tooling/unit/test_run_gates.py` (the new gate after mypy and before
    pytest).
  - Reuse: no shared helper builds a temporary git repository; write a small fixture in the
    test file, as `tests/tooling/unit/test_review_diff.py` (`repo`) does; `Gate` entries as
    `tests/tooling/unit/test_run_gates.py` builds them.
  - Design: D3, D4.
  - Signatures: `secret_scan.GITLEAKS_VERSION: str`; `secret_scan.GITLEAKS_SHA256: str`;
    `find_binary() -> Path | None`; `binary_matches(path: Path, sha256: str = GITLEAKS_SHA256)
    -> bool`; `candidate_files(root: Path) -> list[str]`; `Leak(path: str, line: int, rule:
    str, commit: str = "")` (frozen); `ScanResult(leaks: list[Leak], scanned: int)` (frozen);
    `ScanError(Exception)`; `scan_tree(root: Path, binary: Path) -> ScanResult`;
    `scan_history(root: Path, binary: Path) -> ScanResult`; `main(argv: Sequence[str] | None
    = None) -> int` with `--history` and `--root PATH`.
  - Red: `test_secret_scan.py` fails at import (give the new module by path); the gate test
    fails on the missing gate.
  - Run: `uv run pytest tests/tooling/unit/test_secret_scan.py
    tests/tooling/unit/test_run_gates.py -q --tb=line -rf`.

- [x] 1.2 Code (devops engineer), as D3 and D4 say. Makes 1.1 pass.
  - Code: new `scripts/secret_scan.py`, `scripts/run_gates.py`, `pyproject.toml` (the dev
    dependency `nogoo9-gitleaks==8.30.1.post3`), `uv.lock`.
  - Design: D3, D4.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. Guard and records tests (test engineer run B, then the Lead)

- [x] 2.1 Tests, as design.md D5, D7 and D8 say.
  - Tests: `tests/tooling/unit/test_guard_phase.py` (archive refused with an open blocker
    line after the user's accept and in a run with the L-73 line, with the exact denial
    text; allowed when the line reads fixed or waived); new
    `tests/records/unit/test_security_reviews.py` (self-contained: its checker, a good
    record and one breaking sample per rule, all in the file); `tests/records/unit/test_team_docs.py` (`DIFF_FIRST_AGENTS`
    gains `security-architect`).
  - Reuse: the guard tests' helpers for a phase and an `acceptance.md`; the records tests'
    self-contained shape (as `tests/records/unit/test_performance_review_records.py`).
  - Design: D5, D7, D8.
  - Signatures: `review_problems(text: str) -> list[str]` inside the test file (D5 lists its
    rules); the guard is tested through its hook entry, as the file's other tests do.
  - Red: the guard tests fail on the missing refusal; `test_team_docs.py` fails until the
    agent file exists (give it by path); `test_security_reviews.py` passes by design on the
    real folder (`--passing`), proven able to fail by the Lead's mutation of a fixture.
  - Run: `uv run pytest tests/tooling/unit/test_guard_phase.py
    tests/records/unit/test_security_reviews.py tests/records/unit/test_team_docs.py -q
    --tb=line -rf`.

- [x] 2.2 Code (the Lead): the archive refusal. Makes 2.1's guard tests pass.
  - Code: `scripts/guard_phase.py` (a helper module beside it if it would pass the 200-line
    limit; it has 187 lines).
  - Design: D7.
  - Signatures: as 2.1.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The skill, the agent, the lifecycle and the records (Lead)

- [x] 3.1 Lead: the evals first (`skill-authoring`, Evals first), in
  `openspec/changes/add-security-architect/evals.md`: 3 prompts, baseline against with the
  files, the assertions, the grading, the revisions and the results table. The runs use a
  cheaper tier than the writing. Design: D2.
- [x] 3.2 Lead: the skill `.claude/skills/security-review/SKILL.md` (and `standards.md` if
  needed) and the agent `.claude/agents/security-architect.md`, to the evals' result.
  Design: D1, D2. Run: `uv run python scripts/run_gates.py`.
- [x] 3.3 Lead: the lifecycle edits: `propose.md` step 5, `accept.md` (the `## Security`
  section), `groom.md` (a retro blocker first in the plan), `agents.md:63` (`team-retro`
  step 7 becomes 8), `team-retro` step 7 and the renumbering of its old 7 and 8. Design:
  D6, D7. Run: `uv run python scripts/run_gates.py`.
- [x] 3.4 Lead: the records: `docs/team/roster.md` (Roles, Skills, RASI, Tiers, the L-73
  exception), `docs/team/kpis.md`, `docs/team/profile.md`, `STRUCTURE.md` (and the map key
  `security reviews`), `CLAUDE.md` (the gate list), `docs/architecture/drivers.md` (the
  quality attribute and QS-17), ADR-46 and its index row in `docs/architecture/README.md`,
  the ADR-42 amendment, `docs/architecture/risks.md` (RK-53; the RK-21 and RK-41
  mitigations). Design: D4, D8. Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks (Lead, VERIFY)

- [x] 4.1 The history scan: `uv run python scripts/secret_scan.py --history`; its last line
  goes into the review record.
- [x] 4.2 The first focused security review of this change (the agent loaded mid-session, so no stand-in was needed), saved as
  `docs/reviews/security/2026-12-11-add-security-architect.md` (D5, D6), with its probes run
  by a scratchpad agent and its findings triaged by the findings policy and D7.
- [x] 4.3 A `prompt-auditor` pass on the new skill, the agent, `team-retro`, the roster and
  `kpis.md`, and the triaged findings.
- [x] 4.4 A `code-reviewer` pass on the scripts' diff (`secret_scan.py`, `run_gates.py`,
  `guard_phase.py`), and the triaged findings.
- [x] 4.5 Mutations of the new scripts and of the records checker (`mutation-spot-check`).
- [x] 4.6 `/qa add-security-architect`: a smoke of the gate and the guard, with an exact
  report of its results (the product is unchanged).
- [x] 4.7 `/architect review add-security-architect` when
  `scripts/architecture_candidates.py` prints `TRIGGER`.
