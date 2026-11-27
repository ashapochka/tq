# Proposal

## Why

The Lead (the main session, on the most expensive tier) still writes every test and every line of code. That keeps the Lead's context large, and it is the biggest cost: about two thirds of the spend in every change so far. "Never edit a test to make it pass" is also only an instruction today, because the same agent writes both. Stage 3 of the team plan (B-28) moves building to cheaper maker agents and makes that rule structural. Its trigger has fired: Stage 2 (B-27) is archived. The first maker run, the sonnet test writer in gate-script-coverage, wrote 21 tests for $0.60, and review found them all sound.

## What Changes

- **New agent `test-engineer`** (maker). It writes the failing tests for a task from the change's scenarios and tasks, at the layer the profile names. It reports each test's failure message, so the Lead can confirm the test is red for the right reason. It may write only test files.
- **New agent `software-engineer`** (maker). It writes the smallest code that turns the red tests green, then tidies under green and runs the gates. It may write only source and script files, never tests or specs. If it believes a test is wrong, it stops and reports to the Lead; it does not edit the test.
- **New agent `ux-reviewer`** (checker). It runs in VERIFY when a change alters user-visible text: output, error messages, help, prompts, exit statuses. It reviews the wording against the specs and a new `cli-ux-heuristics` skill, and reports in the findings format.
- **New skill `cli-ux-heuristics`** for the UX reviewer: generic command-line wording and behavior rules. The project's own conventions stay in the rules folder.
- **The lifecycle's BUILD phase is delegated.**
  - Per task group, the Lead starts the test engineer, checks red, starts the software engineer, then reruns the gates.
  - A builder still red after two gate loops is rerun one step up (the existing guardrail).
  - The Lead keeps orchestration, triage and docs, and builds only what the makers cannot (tooling the hooks forbid them, or an escalation).
  - The fast lane uses the same pair.
- **The separation is enforced by hooks**, as the QA engineer's already is: new modes in the guard script limit each maker's writes and shell commands (details in design, decision in the ADR).
- **The roster gains the three agents.** That covers roles, skills, RASI, tiers (makers on sonnet / medium, the UX reviewer as a checker at or above them) and the maker guardrails, which now take effect.
- **The smoke test** runs the new pair on one small synthetic task in the main tree, and the smoke files are removed afterwards (corrected during apply: the hooks check paths against the project directory, so a worktree would deny every write). It proves the hooks and the handoff before the first real change uses them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` does not change, so the change sets `skip_specs: true`.

## Impact

- New: `.claude/agents/{test-engineer,software-engineer,ux-reviewer}.md`, `.claude/skills/cli-ux-heuristics/SKILL.md` and `scripts/guard_makers.py` (the maker modes, corrected during apply).
- Changed:
  - `scripts/claude_guard.py` routes the maker modes, and `scripts/guard_shell.py` now holds the shell rules both guards share (corrected during apply);
  - the lifecycle skill (BUILD), `/deliver`, `docs/team/roster.md` and `docs/team/profile.md` (the scripts, user-visible text, and guard and gate script paths, as facts; the lanes are set by the guard, corrected during apply);
  - new fitness tests `tests/unit/test_guard_makers.py` and `tests/unit/test_maker_lanes.py`, and the roster parser in `tests/unit/test_team_docs.py` (now limited to the Tiers table, code review F-02); the new agents also pass the existing team checks.
- Prompt audit: required, because agent definitions change (ADR-13, ADR-17).
- Backlog:
  - completes B-28;
  - B-30 (agents report their work per backlog item) has a trigger that fires with this change: see the G1 question;
  - B-29 (architect skills) and B-33 (repository map) wait for this change's archive.
- Decision: the separation of makers and the BUILD handoff outlive this change, so they get an ADR drafted by `/architect decide`.
