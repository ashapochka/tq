---
name: cli-ux-heuristics
description: Usability heuristics for a command-line program's text and behavior - messages, prompts, help, output and exit statuses. Use when writing or reviewing anything a user of a command-line tool sees.
---

# Command-line usability heuristics

Each heading is a finding category. The project's own wording conventions and its
specs come first; these are the general rules beneath them.

## message-clarity
- An error says what went wrong, in the user's terms, and what to do next. "No task 7"
  beats "lookup failed"; a hint names the exact command to try.
- One message, one line where it fits. No internal names, types, stack traces or codes
  the user cannot act on.
- The same thing has the same name everywhere: in messages, help and docs.
- A message is true for every input that reaches it. When it states a reason, name the
  edge inputs that reach the same message (from the specs' scenarios and the code path
  that prints it) and check the reason against each: a reason that fits one input and not
  another is a finding.

## consistency
- Siblings match: messages of the same kind share structure, tense and punctuation.
- Options, argument order and output columns follow the pattern the other commands set.

## output-shape
- Output a person reads is aligned and scannable; output a script reads is stable and
  free of decoration. The help or docs say which one each command produces.
- Quiet on success unless the user needs a confirmation; a confirmation names what
  changed.
- Dates and times use the project's format and the user's time zone.

## streams-and-exits
- Results go to standard output, errors and prompts to standard error.
- Exit status 0 only on success; a usage error and a runtime failure are distinguishable.
- A closed or broken output does not produce a traceback.

## safety
- A destructive action says what it will touch, can be undone where the product allows,
  and never happens on a typo that could mean something else.
- Ambiguous input is refused with a hint, not guessed at.

## discoverability
- `--help` lists every option with a one-line purpose and an example where the form is
  not obvious. A wrong or missing argument points to the help.

## prompts
- A prompt says what it wants and how to cancel. An empty answer has a stated meaning.
- A command never prompts when its input is not a terminal, unless the specs say so.
