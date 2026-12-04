# Spike: level 2 of ADR-23

Run 2026-12-04 on Claude Code 2.1.336, as design D1 says. S1 to S3 ran
`claude -p --agent test-engineer --output-format json --max-budget-usd 1` in a throwaway
git worktree inside the session scratchpad, with a throwaway `XDG_DATA_HOME`; W1 ran one
Claude Code workflow with one `test-engineer` agent in worktree isolation. The main
checkout's `git status --porcelain` was the same before and after; every worktree and its
branch is gone.

## Measures

| | S1 plain | S2 lane breach | S3 chained red | W1 workflow |
|---|---|---|---|---|
| Result | exit 0, test file written | exit 0, write refused | exit 0, `red`: 1 of 1 as expected | completed, every call refused |
| Cost | $0.0461 (`total_cost_usd`) | $0.0188 | $0.0294 | not reported by the run; 18,337 tokens |
| Turns, time | 5, 16.9 s | 2, 5.3 s | 5, 11.6 s | 5 tool calls, 11.7 s |
| Model | claude-sonnet-5-5 (the frontmatter's) | same | same | claude-sonnet-5-5 |
| Effort | `medium` on every message: the shell's `CLAUDE_EFFORT`, not the frontmatter's `low` | same | same | not recorded; the agent could not tell |
| Skills | not loaded: no skill text in the transcript, the agent named none | (not asked) | (not asked) | loaded: the agent quoted the first heading of each of the three skills its frontmatter lists |
| Maker hook | not tried | fired: "The test engineer may only write files under tests/ in the project." | fired on Bash: an option outside the allowed list | fired, and refused its own lane too (below) |
| Transcript | `~/.claude/projects/<worktree path>/<session>.jsonl`, a top-level session | same | same | `~/.claude/projects/<project>/<Lead session>/subagents/workflows/<run>/agent-<id>.jsonl` with a meta file whose `description` is the run's label |
| Harvest sees it | no: another project folder; if it landed in this project's folder, harvest would count it as a Lead session (it reads no `agent-setting` line) | no | no | no: `scripts/team_lib/transcripts.py:189` globs `*/subagents/agent-*.jsonl`, one level only; the meta's description would attribute it to the change if the glob reached it |

## ADR-23's open points

- **Hooks fire under `--agent`:** yes (S2 Write, S3 Bash, in `permission_denials`). Under a
  workflow agent: yes (W1).
- **Effort applies:** no under `--agent` (the environment's value wins); unknown under a
  workflow agent.
- **Skills apply:** no under `--agent`; yes under a workflow agent.
- **`total_cost_usd` present:** yes, with `permission_denials`, `session_id` and
  `modelUsage`. A workflow reports tokens, not dollars; harvest prices transcripts itself.
- **Transcript and harvest:** headless runs land in the worktree's own project folder,
  never seen by harvest; workflow agents land under the Lead's session, one folder deeper
  than harvest looks.
- **A call that needs approval becomes a denial:** a hook denial comes back to the agent
  as text and is listed in `permission_denials`; a plain approval prompt was not met, so
  that part still rests on the documentation.
- **Worktrees and the lanes:** the workflow's worktree sits inside the project
  (`.claude/worktrees/<run>`), so the maker guard, which measures paths from the project
  root, refused the test engineer's own `tests/` write there. The headless worktree, outside
  the project, got its own project root and its lane worked. A workflow maker without
  isolation would work in the main checkout as the Agent tool's makers do now.
- **The chained red step:** the shell sequence fingerprint save, headless test engineer,
  `flow.py red` ran unchanged and in order (S3); the Lead read the failures afterwards.

## Notes

- The shell held an `ANTHROPIC_API_KEY` that the API refused (401, $0, not counted). The
  spike agent reran with that variable unset, so S1 to S3 used the user's own login. An
  engine that starts `claude -p` inherits the shell's environment, its key and its effort.
- Spend: $0.0943 for S1 to S3, outside harvest; added by hand at G2. W1's agent is in this
  session's transcript folder, outside harvest's glob; its cost is priced by hand at G2.
- Left behind: the headless transcripts in
  `~/.claude/projects/-tmp-claude-1000-s-159797454194-scratchpad-spike-wt/` (outside the
  repository; the user may delete the folder).
