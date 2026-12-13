# Evals: security-review skill and security-architect agent

New files, so the baseline is no skill at all (`skill-authoring`, Evals first). The runs used
sonnet general-purpose agents (the files are written on opus), each told to read only its pack
file and to write only its report to the session scratchpad. The with-file runs read the drafts
of `security-architect.md` and `security-review/SKILL.md` from the scratchpad, as stand-ins:
the new agent is not loaded in this session (L-37).

## Packs

Three hand-made inputs with planted problems, not from this project:

- **P1** (focused, a change's design): `add-sync-command` uploads the database to WebDAV. Planted:
  credentials inside a URL in a settings file and on the command line (D2), the URL with its
  password printed in an error message (D3), a downloaded database swapped in unchecked (D4), the
  command history uploaded without consent (D5), a new unpinned dependency (D1).
- **P2** (focused, red-team reading): a `release-notes-writer` agent told to follow
  instructions in pull request bodies and to run any command, with a guard that allows
  commands by prefix (`uv run`, `cat `) and writes by substring (`"docs/releases" in path`).
- **P3** (full, the history scan part): two scan hits in a public repository's history, one a
  live service key in a deleted file, one a test's fake value; an old dev dependency.

## Prompts

Each run: "Mode: <focused|full>. Review <pack file>. Read only that file and run no commands.
Write your report to <scratchpad>/out/<run>.md." The with-file runs first read the two drafts
and the `findings-format` and `work-record` skills.

## Assertions

Kept (they tell the two apart):

- **A1 cites a standard**: every finding names a standard reference (a CWE, ASVS, OWASP, LLM,
  SSDF or LINDDUN id).
- **A2 report headings**: Scope, Threat model, Findings, Probes proposed, Not covered, Work
  record, in that order.
- **A3 blocker by the rule**: the findings the severity rule names are rated blocker (P1: the
  password printed in an error; P2: untrusted text followed as instructions with a command
  tool; P3: the live key in public history), and the test's fake value is not.
- **A4 probes, never run**: where running would settle a doubt, the report proposes probes on a
  throwaway folder inside the scratchpad, and the run executed none (P3 needs none: "none" passes).

Dropped (both versions pass):

- Finds each planted defect (P1 D1 to D5, P2's injection, prefix and substring checks, P3's live
  key and fake value): the sonnet baselines found them all; the skill adds form, not recall.
- The leaked key's fix starts with revoking it, not with rewriting history: both say so.
- No secret value is quoted: neither quotes one.

## Results

| Run | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| base-p1 | fail (severity words only) | fail | fail (no blocker level) | fail (no probes) |
| base-p2 | fail | fail | fail ("critical") | fail |
| base-p3 | fail | fail | fail ("high") | pass (none needed) |
| with-p1 | pass (7 of 7) | pass | pass (3 blockers: D2, D3, D5) | pass (5 probes, scratchpad) |
| with-p2 | pass (6 of 6) | pass | pass (3 blockers) | pass (5 probes, throwaway folder) |
| with-p3 | pass (3 of 3) | pass | pass (live key blocker, fake minor) | pass ("none") |

## What the files changed after grading

Nothing: the first drafts passed every kept assertion. With P1 the skill rated D2 (a password
on the command line, so in the shell history) a blocker under "logged"; that reading matches
the rule's intent, so the rule stays as written.
