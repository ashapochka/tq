# Proposal

## Why

Two whole-spec reviews (2026-11-28 and 2026-11-30) found gaps that have waited since then
(B-69): the done and bin views' tie order is never checked, two rules are stated twice,
several refusals check only "a non-zero status" although their requirements name the
message or the status, and some wording is undefined or unchecked. QA of
polish-cli-wording found two small leftovers (B-102): a piped empty title answer prints
the error on the prompt's line, and the priority refusal quotes a word with an apostrophe
in double quotes, unlike every other message.

## What Changes

- **Behavior (B-102):**
  - Once `add` has read its title answer, the `Title: ` line is ended on standard error
    unless the answer was typed at a terminal with a line end (the terminal shows that
    one). `printf '\n' | tq add` now prints `Title: `, a line end, then `tq: A title is
    required.`; a piped answer that is stored ends the line too. Typed answers are
    unchanged. (The user's choice, 2026-12-01.)
  - A typed value a message repeats is always quoted in single quotes, as typed, with
    control characters escaped: `tq: Unknown priority 'don't'. ...`, and the same for the
    task ID, due value and "Only ... reads as a due time" messages, which used Python's
    quoting too (found at BUILD).
- **Specs only, the behavior already holds (B-69):**
  - task-list: one scenario each for the done and bin views' "highest ID first" among
    tasks done or removed at the same time; "Titles line up" gets a local date.
  - task-capture: the confirmation's `[<priority>]` is stated only in task-priority; the
    empty prompt answer scenario moves under "Reject an empty title" (the requirement
    "Prompt for a missing title" returns unchanged as "Ask for a missing title");
    "Impossible calendar value" checks the message and status 1.
  - task-priority: the refusal's message is pinned for an unknown name and an out-of-range
    number.
  - task-completion: `done`'s requirement says text that is not an ID, and no ID, are
    usage errors with status 2; its two scenarios pin the message and the status.
  - task-removal: "No ID given to rm" and "No ID given to restore" pin the message and
    status 2.
  - task-purge and task-reminders: an abbreviated option (`tq purge --ye 1`, `tq watch
    --onc`) is refused with status 2, as for `add` and `list`.
  - failure-reporting: says once what "the configuration file of the installed `tq`" is
    (`config.toml`, holding the version as `project.version`).
  - At archive, task-removal's Purpose stops saying purge always confirms: `--yes` erases
    without asking (F-05 of 2026-11-30).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `program-help`: the prompt's line is ended after any answer not typed at a terminal;
  a typed value in a message is quoted in single quotes.
- `task-capture`, `task-priority`, `task-list`, `task-completion`, `task-removal`,
  `task-purge`, `task-reminders`, `failure-reporting`: the spec gaps above.

## Impact

- Code: `src/tq/cli/prompts.py` (`ask`), a new `src/tq/domain/quoting.py` (`quoted`), and
  the seven messages that quote a typed value (design D2).
- Docs: `README.md` (output and prompts paragraph).
- Decisions: no ADR; contradicts no accepted ADR.
- Backlog: completes B-69 and B-102.
- Risks: none above low (design, "Risks").
