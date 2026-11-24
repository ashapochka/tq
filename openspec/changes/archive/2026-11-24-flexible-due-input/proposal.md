# Proposal

## Why

The first version of `--due` accepts three strict forms. People think "tomorrow at 9", "fri 5pm" or "nov 25", and each time they must translate to `YYYY-MM-DD HH:MM`. Typing a due time should feel like saying it. The risk of being forgiving is a silent wrong guess, so this change adds many forms but keeps a hand-written, predictable grammar, rejects genuinely ambiguous input, and shows the interpreted date back to the user.

## What Changes

- `--due` accepts more forms, all case-insensitive and tolerant of extra spaces and an optional `at`:
  - day words: `today`, `tomorrow`, weekday names and abbreviations (`mon`, `friday`), meaning the next future occurrence;
  - month-name dates: `nov 25`, `25 nov`, `nov 25 2027`; with no year, the next future occurrence;
  - `YYYY/MM/DD` and `YYYY-MM-DDTHH:MM` besides the existing `YYYY-MM-DD HH:MM`, and one-digit hours;
  - 12-hour and named times: `9am`, `5:30pm`, `noon`, `midnight`;
  - combined and spelled-out offsets: `+1h30m`, `+1w`, `in 2 hours`;
  - a compact joiner: `fri@5pm`.
- A date without a time gets the default time 09:00.
- `--due` takes all following words up to the next option, so `tq add call dentist --due tomorrow 9am` needs no quotes. If the due text comes before the title words, `--` separates them: `tq add --due tomorrow 9am -- call dentist`.
- Ambiguous numeric dates (`3/4`, `03.04.2026`, `11-25`) are rejected with an error that names unambiguous alternatives.
- The confirmation names the weekday and date of the interpreted due time, so a wrong reading is visible immediately.
- New `tq when <words>` command previews how a due expression would be read, without writing anything.
- **BREAKING (behavior):** input such as `tomorrow at 9`, which the first version rejected, is now accepted. The "unrecognized format" requirement changes accordingly.

Out of scope: dates in other languages, recurring tasks, configurable default time (09:00 is fixed for now), time zones other than the local one, and a general natural-language parser.

Depends on: `add-task-command` being applied and archived. Independent of `task-priority`; the two touch the same command-line parser, so whichever is applied second needs a small merge in `cli.py`.

## Capabilities

### New Capabilities
- `due-preview`: A command that shows how a due-time expression is interpreted, without creating a task.

### Modified Capabilities
- `task-capture`: The requirement that rejects unrecognized due formats changes (free text such as `tomorrow at 9` is now valid), and new requirements add the additional forms, defaults, ambiguity rules, multi-word `--due`, and the richer confirmation.

## Impact

- `domain/due.py` becomes a package `domain/due/` (still pure, standard library only) with the same public function `parse_due`.
- `cli.py`: `--due` takes several words, the `--` separator, the richer confirmation line, and the new `when` subcommand.
- `service.py`: a small `preview_due(text, now)` method for `when`.
- No new dependencies and no storage change.
