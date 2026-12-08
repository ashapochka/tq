# Design: check-skill-standard

## Context

- `skill-authoring` (Skills) states the standard; the one check that reads skills,
  `test_every_skill_has_a_name_and_description_and_no_tools` in
  `tests/records/unit/test_team_profile.py`, holds three points of it (name equals the
  folder, a description, no `allowed-tools`).
- research-team-skills, Proposal, rank 2: a rule that must always hold belongs in a check.
- split-change-lifecycle (B-146) brought `change-lifecycle` within the limits, so the new
  checks pass on every skill but one: `mutation-spot-check`'s description has no "when".
- The shared helpers of the team-file tests are in `tests/support/team_files.py`
  (`frontmatter`, `ROOT`); the test file has `SKILLS` and `skill_files`.
- B-147. Tooling (team core); no product behavior, no spec, no subject matter expert.

## Decisions

### D1 The checks

Each check returns a problem string of the form `<skill name>: <what>`, in this order, with
this exact wording. For checks 6 to 9 the files go in sorted path order.

1. Name form: lowercase letters, digits and single hyphens, at most 64 characters, no leading
   or trailing hyphen:
   `<name>: name is not lowercase letters, digits and single hyphens of at most 64 characters`
2. `<name>: description over 1,024 characters`
3. An XML tag in the description (a `<` followed by a letter, `/`, `!` or `?`, up to the next
   `>`): `<name>: description has an XML tag`
4. No sentence of the description starts with `Use ` (A2):
   `<name>: description does not say when to use the skill`
5. `<name>: body of 500 lines or more` (A3)
6. A file in the skill's folder that is not directly in it (inside a subfolder):
   `<name>: <relative path> is not one level deep`
7. A reference file (a `.md` file in the folder other than `SKILL.md`) whose file name
   `SKILL.md` does not contain: `<name>: <file> is not named in SKILL.md`
8. A reference file over 100 lines without a table of contents (A4):
   `<name>: <file> is over 100 lines and has no table of contents`
9. A reference file that names another reference file of the same folder by its file name (a
   second level of reference; naming `SKILL.md` is allowed):
   `<name>: <file> names <other>, a second level of reference`

### D2 Where the code goes

Two functions in `tests/support/team_files.py` (the shared helpers of the team-file tests),
standard library only:

- `skill_folder_files(folder: Path) -> dict[str, str]`: every file under the folder,
  recursively, keyed by its POSIX path relative to the folder, the value its text (UTF-8).
- `skill_standard_problems(name: str, files: dict[str, str]) -> list[str]`: the problems of D1
  for one skill, where `files` is what `skill_folder_files` returns (it holds `"SKILL.md"`);
  it uses the module's existing `frontmatter` helper for `name` and `description`.

Corrected during apply: the test also imports `skill_body_lines(text: str) -> int` (the
lines after the frontmatter); `skill_standard_problems` joins `skill_frontmatter_problems`
(checks 1 to 5) and `skill_reference_problems` (checks 6 to 9), which use `has_contents`
(A4) and `names_file` (a file name not inside a longer one, for checks 7 and 9). A file
that is not UTF-8 text is read with its bad bytes replaced, so the depth check still sees
it (code review F-06).

The existing test keeps its checks (name equals folder, a description, no tools) for the core
skills.

### D3 Test strategy for the checker

`tests/records/unit/test_team_profile.py`, following its docstring: each checker is tested on
a sample that breaks it first.

- (a) A good sample skill (a `SKILL.md` and one reference file named in it) has no problems.
- (b) One parametrized test, one case per check of D1 (9 cases), each sample breaking exactly
  that check and expecting exactly its one problem string.
- (c) `skill_folder_files` on a temporary folder with a subfolder returns the relative POSIX
  paths and texts.
- (d) The repository test `test_every_skill_meets_the_standard`: every core skill and every
  domain skill has no problems, and every domain skill's `name` equals its folder.

**Red.** (d) fails for the right reason, only with
`mutation-spot-check: description does not say when to use the skill`. (a) to (c) pass as soon
as written (the checker is in the test lane); the test engineer reports them as passing.

### D4 The skill edits (the Lead's lane)

Small edits: no evals (`skill-authoring`, "Which files this covers").

- `mutation-spot-check`'s description becomes (corrected after the prompt audit, F-03): `How
  to prove a test can fail - propose a small deliberate bug and the test expected to catch
  it, then run it safely. Use when reviewing a change's tests (reviewers propose
  mutations), and when the Lead runs a mutation: one a reviewer proposed, or one that
  checks whether a test can fail (a doubtful test, or a test the red check accepts as
  passing).`
- `prompt-audit`'s `authoring-standard` category becomes: `` `authoring-standard`: a skill,
  agent or command file that misses the standard in `skill-authoring` where no category above
  fits: for every edited skill, its frontmatter (the name's form, equal to its folder name; a
  description of at most 1,024 characters, with no XML tags, that says when to use the
  skill; no field but `name` and `description`), its body under 500 lines and its reference
  files (one level deep, each named in `SKILL.md`, a table of contents in one over 100
  lines, none naming another); for a new or rewritten file, also its loader, tools and
  evals record, and for an agent or command file its frontmatter as `skill-authoring` gives
  it. `` (Corrected after the prompt audit, F-02: the two frontmatter rules the first
  wording left out. Its F-01 also made the prompt auditor's agent body point to this
  category instead of restating an older scope; the rerun's F-01 added the agent and command
  frontmatter that pointer had dropped.)

## Test strategy

- **Unit, `tests/records/unit/`:** D3's tests. No behavior or end-to-end test: `tq` does not
  change.
- **Gates:** ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and `scripts/`
  (unchanged: the helpers are in `tests/`), traceability, `openspec validate --all --strict`.
- **Package tree:** `src/` and `scripts/` unchanged; no map entry changes.
- **Abstractions:** `skill_folder_files` has two callers (the repository test and test (c) of
  its own); `skill_standard_problems` has two (the repository test and the sample tests).

## Estimate

Size: small. Estimate: $3-6, 15-30 min from G1 to G2 (the plan's row and B-147's). Drivers:
one test file and one helper module extended, two skill files edited, no product code, no
spec. Comparables: check-hook-startup (small, $3.79, 10 min), use-sqlite-error-codes (small,
$7.12, 14 min), add-skill-authoring-skill (medium, $12.51, 20 min, which wrote a whole skill).

## Risks

None above low. One low risk for this change only: a future skill that legitimately grows
past a limit fails the gate. The answer is the split the standard asks for (`team-retro`
step 5), not a raised limit.
