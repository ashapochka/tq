# ADR-42 A hook, the phase guard, holds each lifecycle step until the Lead has read its phase file in the session and the gate before it has passed; only the user's own prompt lifts it
- status: accepted
- date: 2026-12-08
- origin: split-change-lifecycle

## Context

- **The question.** How do we make sure the Lead never skips a phase of `change-lifecycle`,
  nor the read of a phase's file, unless the user explicitly asks? The user asked it at
  split-change-lifecycle's G1: "make sure the lead never skips a phase nor reading the phase
  file (unless explicitly asked by me), see if it can be enforced by a hook or another strong
  means" (L-69).
- **What forces it now.** The split moves every phase into its own file, and the core keeps
  a reading rule. After a compaction Claude Code keeps only the first ~5,000 tokens of a
  skill, so a phase that is not read again is gone from the context. RK-47 records the risk:
  the Lead acts on a phase from memory and skips a step the core no longer holds (medium,
  medium).
- **What this changes in ADR-15.** ADR-15 says: "The lifecycle is a procedure, not enforced
  by hooks; the acceptance report is its evidence", and its options table rejected "Hooks
  that force the sequence | Brittle, and a settings change". ADR-19 repeats that it "does not
  force the sequence of phases (ADR-15 keeps that a procedure)". This record changes that one
  sentence on purpose, as ADR-15 itself changed sentences of ADR-12 and ADR-13; the rest of
  ADR-15 stands (gates, findings classes, tiers, authorizations). The "settings change"
  objection is answered by the user's request.
- **What a hook can see:** every tool call before it runs (`PreToolUse`, which can deny with
  a reason) and after (`PostToolUse`); every prompt the user submits (`UserPromptSubmit`), a
  channel the Lead cannot write to; a compaction or resume (`SessionStart`, matcher
  `compact|resume`), where it can add context.
- **What a workflow task can see.** `scripts/flow.py` runs `red`, `green`, `verify`,
  `fixes`, `qa-start`, `qa-end` and `report`. It sees its own arguments and the files on disk,
  not reads, agent starts, the user's prompts, compactions, notices or `openspec archive`.
- **Hypotheses the G2 demo settles.** H1: project hooks fire for subagents' tool calls under
  the parent's `session_id` and mark them with `agent_id`. H2: a resumed session keeps its
  `session_id`. H3: the hook's cost per guarded call is small against QS-09.
- **Drivers**, most important first: QS-09 (a change reaches G2 within its estimate: a
  skipped step means rework, a false denial a round trip); QS-15 (a copy needs no edit to a
  core file); QS-03 (readable; modules at 200 lines or less); QS-05 (testable without the
  machine); QS-14 (the Lead's cost share: each re-read is Lead tokens). No scenario measures
  phase fidelity itself (proposed at G2 as QS-16).

## Decision

1. **A hook guard, adapter, the Lead's lane.** `scripts/guard_phase.py` (the entry, the check
   and reset modes), `scripts/guard_phase_record.py` (the state and the record mode; the prompt mode is in `guard_phase_words.py` since the note of 2026-12-10 in rule 2)
   and `scripts/guard_phase_steps.py` (the step table and command matching), key guard
   scripts, all three in `PROTECTED_SCRIPTS`, standard library only. `.claude/settings.json` wires
   four modes: `prompt` (`UserPromptSubmit`), `record` (`PostToolUse`, `Read|Bash|Write|Edit`),
   `reset` (`SessionStart`, `compact|resume`), `check` (`PreToolUse`,
   `Bash|Agent|Task|Write|Edit`). It is a reminder that cannot be forgotten, not a security
   boundary: it stops a Lead that acts from memory, not one that works around it on purpose.
2. **What it holds.** Each step in the design's step table (split-change-lifecycle, D9) needs
   its phase file read in this session since the last compaction or resume. Three gates also
   hold: a maker of a change whose G1 notice was sent waits for the user's "apply" or
   `/deliver <change>`; G2's steps wait for a verify task of this session that wrote its
   review diff after it started; `openspec archive <change>` waits for the change's
   `acceptance.md` and the user's "accept" to it. A call that matches no step goes through
   untouched; the guard never answers `allow`.
   Note of 2026-12-10 (guard-accepts-picked-run, B-188): in a run the user picked (L-73),
   the archive also goes through when the report's last non-blank line is `Accepted by the
   Lead under L-73.`. The run comes from the user's words, as rule 4 asks: after the
   session's `Start` notice (`notify.py send --title 'Start: ...'`), a prompt made only of
   two or more different numbers, apart by commas, white space or "and" and with one full
   stop allowed at its end, picks a run for the session; one number or "go" ends the choice
   with no run, and any other prompt leaves it open. The Lead's marker alone opens nothing.
   The run lasts until the session's next answer to a start choice, which replaces it. The
   `prompt` mode moved from `guard_phase_record.py` into `guard_phase_words.py`, which now
   holds everything read from the user's words (the 200-line limit on a script).
   Note of 2026-12-11 (add-security-architect, B-172): `openspec archive` is also refused
   while a line of the change's `acceptance.md` starts with `Open security blocker:`, after
   the user's "accept" and in a run with the L-73 line alike; the reading of the acceptance
   report moved to a fifth module, `scripts/guard_phase_report.py`, in `PROTECTED_SCRIPTS`
   like the others. The line may start with a list mark (`-`, `*`, `+` or `1.`) and bold marks
   (`**`); a sentence that only mentions the phrase does not count. A waiver line
   (`Security blocker waived by the user:`) opens CLOSE only on the user's own "accept",
   never on the L-73 last line; the guard then refuses with a message that names the
   waiver and says to ask the user to accept.
3. **What counts as a read.** A Read by the main session (a payload without `agent_id`) of a
   phase file, with no `offset` and no `limit`: the reading rule's "in full".
4. **Only the user lifts it.** `phase-guard off` and `phase-guard on`, "apply" and
   `/deliver <name>`, and "accept" (the first word, any case, trailing punctuation ignored)
   come only from `UserPromptSubmit`. No command, file or flag of the Lead's lifts it; the
   check mode also denies a Write, Edit or Bash call that names the guard's state folder.
   Note of 2026-12-09 (settle-guard-prompt-words, B-159): "apply" and "accept" now count
   anywhere in a prompt, not only as its first word, except in a sentence that ends with
   `?` and after a negation in its clause (`not`, `no`, `never`, `cannot`, a word ending in
   `n't`, or such a word written without the apostrophe, `dont`, `shouldnt`), so "fix the
   three findings then accept" counts and "don't accept" does not (the user's choice,
   2026-12-09). A sentence ends at `.`, `!` or `?` before white space or the end, and at `;`
   and a line break, so a file name such as `accept.md` is not the word; "e.g." and "i.e."
   end none. `UserPromptSubmit` also fires for a background agent's report and a message
   from another session (the hooks reference), so a prompt that starts with `<`, the tag
   such a message comes in (`<task-notification>` in the transcripts, `<agent-message>` in
   the Lead's context), records nothing. H1 holds (the hooks reference: a
   subagent's tool events carry `agent_id`), so rule 3's test now covers every record: a
   subagent's notice, verify task, archive or acceptance report records nothing either. A
   verify task's output folder is read with the line's own `NAME=value` assignments and the
   environment expanded, so `S=...; flow.py verify HEAD $S/verify` counts. H2 stays open
   (the docs are silent, and no session in the transcripts was resumed); a resume under a
   new id would lose the session's gates, a false denial and not a skipped step. The word
   rules are a fourth module, `scripts/guard_phase_words.py`, protected like the three.
5. **Fail policy.** It fails open where it does not hold a step (malformed input, an unknown
   mode, an unmatched call print nothing), unlike `claude_guard.py`'s fail-safe, because a
   broken phase guard must not stop all the Lead's work. For a step it holds, a state error
   denies.
6. **State** lives outside the repository under `$XDG_STATE_HOME/agent-team/phase-guard/`
   (ADR-29's rule for the variable): one file per session, and one file of changes (the G1
   notice and the "apply" of each), whose entry is removed when the change's archive runs.
7. **Core and adapter (QS-15).** The core's Phase files section states the reading rule as
   the Lead's duty and names the guard only as what a project wires (profile: Scripts), so
   the core reads true in a copy without the hook.
8. **Out of reach:** steps inside a phase that run no matched command (a review run, a QA
   pass, a line of the report), which stay procedure with G2's report as evidence (ADR-15);
   PROPOSE's steps before the G1 notice; a Lead that edits the guard on purpose; several
   sessions at once (ADR-29's one-session limit).
9. **Fitness tests** (each cites ADR-42): (a) the guard's phase-file names equal the files
   the core's Phase files table names; (b) `.claude/settings.json` holds the four hooks with
   their matchers and modes; (c) the guard modules are in `PROTECTED_SCRIPTS`
   (three, four since the note of 2026-12-09 in rule 4: `guard_phase_words.py`); (d) no
   team core module imports them.

## Options considered

| Option | Serves | Why not, or why chosen |
|---|---|---|
| Prose only (ADR-15): the core's reading rule, a test that keeps it in the core, the evals | QS-14, QS-03 | It is what RK-47 says fails after a compaction; the user asked for "a hook or another strong means" |
| A reminder hook only: context after a compaction, a note after a step ran without its read; no denials | QS-09 (no false denials), QS-14 | It acts after the step and can be ignored, so it does not meet "never skips"; the fallback if false denials prove costly |
| **The phase guard (chosen)** | QS-09, QS-05 | The only option that sees reads, the user's prompts and compactions, so "only the user lifts it" is real; sensitive to command matching (S-1) and to H1 |
| Checks inside `scripts/flow.py` | QS-03 | Sees two of the seven step rows and none of the reads, agent starts, notices, archive or the user's answers; puts lifecycle state into a check script the guard cannot protect |
| A mix: the hook for reads and answers, `flow.py` for the artifact gates | QS-09 | Two mechanisms for one rule, and the hook already sees every `flow.py` call |
| The phase guard with no override | QS-09 | Breaks "unless explicitly asked by me"; a broken pattern would block the team until settings change |
| An override the Lead can run (a command or a flag file) | QS-09 | The Lead could lift its own guard; the user said only they may |

## Consequences

- Easier: a skipped read or gate is stopped before the step, with a reason naming the file
  to read or the gate to pass; a forgotten G2 notice surfaces, since "accept" registers only
  for the change a G2 notice or an acceptance report named.
- Harder: every guarded tool call, the agents' included, pays one hook start (H3); a false
  denial costs one read or the user's `phase-guard off`; a user who says "skip QA this time"
  in plain words also writes `phase-guard off`; the Lead re-reads phase files after every
  compaction (QS-14, small).
- Must change now (split-change-lifecycle): the three modules and `PROTECTED_SCRIPTS`, the four
  hooks, the profile's Scripts, the map's entries, the core's Phase files section, RK-47's
  mitigation, and, once accepted, a dated line at the end of ADR-15's and ADR-19's
  Consequences naming this record.
- Deferred: holding G2 also on a code-reviewer run recorded for the change (trigger: a G2
  reached without its code review); a reminder-only mode in place of denials (trigger: two
  false denials in one retro window).
- Points: S-1, the step table's command patterns decide every hold (QS-09); S-2, the
  `session_id` and `agent_id` in the hook input decide whose reads count (H1); T-1, deny
  against remind, leaning to deny at the user's request; T-2, fail open for unmatched calls
  against fail safe, leaning open since this guard protects a procedure, not a lane.
  Non-risks: it never answers `allow`, so it widens no permission; its state is outside the
  repository, so it touches no gate or fingerprint; `UserPromptSubmit` cannot be written by
  the Lead or an agent.
