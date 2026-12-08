# Tasks

Backlog item: B-147. One test-engineer run writes the tests and the two helpers (group 1);
the Lead edits the two skill files (group 2) and runs the integration checks (group 3).

## 1. Tests and checker (test engineer; the Lead makes (d) green in group 2)

- [x] 1.1 The tests (a) to (d) of D3 and the two functions of D2.
  - Tests: `tests/records/unit/test_team_profile.py`.
  - Code: `tests/support/team_files.py` (the test lane).
  - Reuse: `frontmatter`, `ROOT` in `tests/support/team_files.py`; `SKILLS` and `skill_files`
    in the test file; pytest's `tmp_path`.
  - Design: D1, D2, D3.
  - Signatures: `skill_folder_files(folder: Path) -> dict[str, str]` and
    `skill_standard_problems(name: str, files: dict[str, str]) -> list[str]`, both in
    `tests/support/team_files.py`.
  - Run: `uv run pytest tests/records/unit/test_team_profile.py -q --tb=line -rf`.
  - Red: (d) fails only on `mutation-spot-check: description does not say when to use the
    skill`; (a) to (c) pass as soon as written, and the test engineer reports them as passing.

## 2. The skill edits (Lead)

- [x] 2.1 `mutation-spot-check`'s description says when to use the skill (D4). Makes 1.1's
  test (d) pass.
- [x] 2.2 `prompt-audit`'s `authoring-standard` category (D4).
  - Run: `uv run python scripts/run_gates.py`.

## 3. Integration checks

- [x] 3.1 The `verify` task.
- [x] 3.2 A `code-reviewer` pass on the change's diff and a `prompt-auditor` pass (the change
  edits skill files), with the triaged findings.
- [x] 3.3 `/qa check-skill-standard` (the product is unchanged: the pack only) and an exact
  report of its results.
- [x] 3.4 `/architect review check-skill-standard`, only if the `verify` task prints TRIGGER (it printed none: no architecture review ran).
