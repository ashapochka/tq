# Design

## Context

See proposal.md for motivation. Facts checked: a proposal-only change fails `openspec validate --all --strict`; ruff's `TD` rules would force an author and link format on `TODO` comments that conflicts with an ID-only format; `openspec/config.yaml` accepts a rule list per artifact id (`proposal`, `specs`, `design`, `tasks`) and `operations.archive.guidance`; the repository currently contains no `TODO`, `FIXME` or `XXX` comments.

## Goals / Non-Goals

**Goals:**
- One list for everything deferred, so nothing lives only in a conversation.
- Every item says when to act, so the list shrinks instead of growing.
- The list stays well-formed without anyone remembering to check.

**Non-Goals:**
- A tracker for in-flight work: that is OpenSpec changes and their `tasks.md`.
- Recording rules or lessons: those stay in `CLAUDE.md` and `.claude/rules/`.
- Pruning by age automatically, or a listing script (see Risks).

## Decisions

**One root file, `BACKLOG.md`.** Versioned, diffable, readable in every session and by subagents, and not seen by the OpenSpec gates. Alternatives rejected: draft changes (break the gate), a tracker (no remote), Claude's memory (invisible to subagents and to the user in the repo), `TODO` comments only (cannot hold spec, decision or data items).

**Format (fixed so a test can parse it).**

```
# Backlog
<intro: what belongs here, the rules below>

## Open

### B-01 Short title
- kind: spec | code | tooling | decision | feature | data
- trigger: when to act, in one line (never "someday")
- origin: where it came from
- why: why it matters
- added: 2026-11-24

## Done

### B-00 Short title
- kind: ...
- closed: change <archived-change-name>   |   dropped: <reason>
- date: 2026-11-30
```

IDs are never reused, in either section. A done item that was completed by a change names that change, and the test checks an archived folder `*-<name>` exists. Items are written once and edited in place; closing moves the block to Done.

**The trigger is the point.** An item with no trigger is "someday", and someday items are what pile up. The test rejects an empty trigger and the word "someday". Whether a trigger is still right is a judgment call, reviewed at propose time. Age-based pruning is a practice, not a check: when a change is proposed and an item has been open for more than about 10 archives with no trigger firing, the proposal either schedules it or drops it with one line.

**Capture and review hooks.** Each rule is stated in the one file where it takes effect, not copied:
- `config.yaml` `operations.archive.guidance`: before archiving, add the debt or deferrals this change created to `BACKLOG.md` with a trigger, and close the items it completed.
- `config.yaml` `rules.proposal`: check `BACKLOG.md` for open items whose trigger matches this change; fold them in or mention them, and name any the change completes.
- `.claude/commands/spec-review.md`: findings the user declines or defers become items (kind `spec`, origin the review date); the agent itself stays read-only.
- `CLAUDE.md`: when the user postpones something, add it with a trigger before the end of the turn and report the ID. This is the only rule that applies to every task.
- `.claude/rules/architecture.md`: a code `TODO` is written `TODO(B-nn)` and names an open item.

**Test.** `tests/unit/test_backlog.py` holds a small parser and the checks, in one file, with parser tests on inline samples (so the checker cannot silently check nothing) and one test over the real `BACKLOG.md` and the real source tree. Checks: sections are `Open` and `Done` only; IDs match `B-\d\d+` and are unique across both; required fields present per section; `kind` in the allowed set; `added` and `date` valid ISO dates; open triggers non-empty and not "someday"; a done item's `closed` is `change <name>` with an archived folder of that name, or `dropped:` with a reason. A scan of `*.py` files under `src/`, `tests/` and `scripts/` (not the test file itself) requires every `TODO`, `FIXME` or `XXX` to be followed by `(B-nn)` naming an open item. Alternative: ruff's `TD` rules; rejected because they require an author and a link, and cannot check that the ID exists.

**Seed items (13).** All dated 2026-11-24; each has a trigger.

| ID | Kind | Item | Trigger |
|---|---|---|---|
| B-01 | spec | Split `task-capture` into capture and a due-expression capability | before adding or changing any due-time form |
| B-02 | spec | Settle store wording (storage / task database / data location) and due input wording (due value / due expression) | fold into the next change that edits those requirements |
| B-03 | spec | Decide `--due today 8am` after 8am: refused or rolled forward, then add a scenario | before the next change touching named-day dates |
| B-04 | decision | A `tq add` ask-first permission rule and a formatter hook | when you want any session unable to write the real database unasked |
| B-05 | data | Real task #1 is stored 09:00 UTC (shows 11:00 Kyiv); re-add at 09:00 Kyiv if that was meant. Your decision; nothing runs unasked | before Wednesday 2026-11-25 09:00 Kyiv |
| B-06 | feature | `done` and `rm` (needs schema v3) | when you want to finish or remove tasks |
| B-07 | feature | Notifications: prompt hook and `tq watch`, using the reserved `announced_utc` column | after B-06 |
| B-08 | tooling | A "known and accepted" list for the spec reviewer | when a declined finding comes back in a review |
| B-09 | tooling | Decide the pass bar for the clean fixture (the real agent gave 3 low-confidence findings; "no high or medium" is the working bar) | next edit to the agent file |
| B-10 | tooling | Run `/doctor prompt-audit` on the spec-review agent, command and the `CLAUDE.md` edits (a slash command only you can run) | next edit to those files |
| B-11 | tooling | The "no failure scenario" heuristic lists 23 of 38 requirements; tune or drop it | after two more reviews if it stays noisy |
| B-12 | code | `cli.py` is 203 lines, at the module size limit | before adding another command to `cli.py` |
| B-13 | decision | Save spec-review reports in the repo (so far chat only; three reviews have now run) | when you want to compare reviews over time |

**Test strategy per layer.** Unit: the backlog test described above, including a mutation check per rule. Behavior (Gherkin) and end-to-end: not used; nothing observable to `tq` users changes and there are no spec scenarios. The hooks are documentation and are verified by reading the injected instructions (`openspec instructions ... --json`) and the files.

**Tools and gates.** ruff check and format (style), mypy strict on `src/` (unchanged), pytest with the 90% floor on `src/`, the traceability script, `openspec validate --strict`. No new dependency or abstraction: plain functions in a test file.

**Structure.** No change to `src/` or the package tree, so no README tree edit. `CLAUDE.md` stays under 60 lines.

## Risks / Trade-offs

- [The file becomes a graveyard] -> mandatory trigger, the propose-time scan, and a prune-or-schedule rule at about 10 archives; the cap is on review, not on item count.
- [A rule is written down but nobody follows it] -> the strict part (format, IDs, TODOs) is a test; the capture hooks sit in the files that run at exactly the moments they apply (archive guidance, proposal rule).
- [Parser too strict, blocking real edits] -> the test names the offending item and field; keep the format small.
- [CLAUDE.md growth] -> one bullet only; detail lives in `BACKLOG.md`'s own intro.
- [A listing script is wanted later] -> defer until the file passes about 20 items; the format already parses.
