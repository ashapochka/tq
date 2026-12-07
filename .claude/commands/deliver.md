---
description: Build, verify and report a proposed change up to the acceptance report (G2), following the change-lifecycle skill
argument-hint: <change-name>
allowed-tools: Bash(uv sync) Bash(uv run ruff *) Bash(uv run mypy) Bash(uv run pytest *) Bash(uv run python scripts/check_traceability.py) Bash(uv run python scripts/architecture_candidates.py *) Bash(uv run python scripts/spec_review_candidates.py *) Bash(uv run python scripts/qa_run.py *) Bash(uv run python scripts/team/agent_costs.py *) Bash(uv run python scripts/run_gates.py) Bash(uv run python scripts/run_gates.py *) Bash(uv run python scripts/lane_fingerprint.py *) Bash(uv run python scripts/review_diff.py *) Bash(openspec instructions *) Bash(openspec validate *) Bash(openspec status *) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git ls-files *) Bash(find src scripts tests -name __pycache__ -type d -prune -exec rm -rf {} +) Read Grep Glob Edit Write
---

Deliver the change `$ARGUMENTS`. Load the `change-lifecycle` skill and follow its phases
BUILD, VERIFY and G2 for this change. The user approved the proposal by running this
command (G1); do not ask them anything until the acceptance report, except for an
escalation as the skill defines it.

1. Run `openspec instructions apply --change "$ARGUMENTS" --json` and build the tasks by
   the skill's BUILD loop: the `test-engineer` agent writes the red tests, you confirm
   them, the group's maker (the `software-engineer` agent for the source, the
   `devops-engineer` agent for scripts and build files) turns them green, and you check
   the other lanes with
   `uv run python scripts/lane_fingerprint.py` and run every gate with
   `uv run python scripts/run_gates.py --changed` (the `green` task; the full gate runs at
   VERIFY, ADR-36). Tick each task when its group passes.
2. VERIFY as the skill says: the `code-reviewer` agent on the diff, the `ux-reviewer` agent
   when user-visible text changed, the architecture
   trigger check and `/architect review` if it fires, `/qa $ARGUMENTS`, and the proposed
   mutations. Name every agent run `[<change-name>] <role>`, with the change name filled
   in. Triage every finding by the findings policy and fix the auto-fix ones.
3. Run `uv run python scripts/team/agent_costs.py harvest`,
   `uv run python scripts/team/agent_costs.py report --change $ARGUMENTS` and
   `uv run python scripts/team/agent_costs.py work --change $ARGUMENTS`.
4. Write `openspec/changes/$ARGUMENTS/acceptance.md` from the skill's template, show it,
   and stop. Do not commit or archive until the user says "accept".
