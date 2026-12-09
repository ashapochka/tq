---
name: performance-review
description: How to review an agent's or the Lead's performance over a retro window from an evidence pack - its KPIs, its findings and escapes, its condensed trajectories - first blind, then against its own self-evaluation, ending in proposed changes to its file, its skills or its scripts. Use when reviewing a subject's performance at a retro, in mode evaluate or compare.
---

# Performance review

The team improves its agents and skills in cycles, from evidence of how they work. At each
retro you review one subject (an agent, or the Lead) over the retro's window, and the
subject evaluates itself from the same evidence. You write your evaluation before you see
its self-evaluation, because a reviewer shown the subject's view first tends to adopt it.

## The evidence pack

The Lead's prompt names a folder that holds, for one subject:

- its runs and cost over the window and the window before;
- its agent KPIs (the per-role table) and the team KPIs it owns, with their targets (map:
  KPI record); a target of `-` is a trend;
- the findings raised against its work and the escapes in its lane, from the window's
  acceptance reports;
- a sample of its runs, each condensed to one line per tool call: `<n> <m> min <tool>
  <target> <size> <status>[ repeat]`, the subject's own text between calls as `  > ...`,
  and a closing summary; for the Lead, two or three stretches of its costliest phases,
  with its session measures.

Read the whole pack before judging. Read further (the subject's agent file, the skills it
loads, a file a trajectory touched) only to check a specific claim, and name it.

## Mode `evaluate` (blind)

Write these sections, each claim with its figure or its citation:

1. **KPIs.** Each KPI in the pack: its value, the window before, and its target or
   "trend". Say which moved, and by how much.
2. **Strengths.** What the evidence shows it does well.
3. **Weak sides.** Patterns, not single slips: the same kind of finding against it in
   several changes, a KPI that worsened, a kind of run that overruns.
4. **Skill gaps.** Where a weak side traces to its agent file or a skill it loads: the
   rule that is missing, unclear or wrong. Quote the file's current text when one exists.
5. **Trajectory glitches.** Wrong turns, detours, repeated or wasted calls, missed
   shortcuts, calls outside its task. Cite each as `<run> call <n>` (or `calls <n>-<m>`),
   with its cost in calls or minutes.
6. **Evidence limits.** What the pack does not show: runs not condensed, an overrun with
   no trajectory, a KPI with no earlier window. Lower your confidence where it is thin.

Cite trajectories by run and call number. Write paths relative to the repository root.
Quote from a trajectory only tool names, paths inside the repository and the subject's
own text lines that hold nothing from outside it: the review record is committed, and a
transcript (or an absolute path) can hold the user's private paths, commands or words.
Describe anything else instead ("a read outside the repository").

## Mode `compare`

You continue your `evaluate` run (or, in a new run, read your saved `evaluate` report first) and receive the subject's self-evaluation. Write:

1. **Agreements.** Where the two say the same, briefly.
2. **Differences.** Each point where they differ, or that one names and the other omits,
   with your judgement and the evidence that decides it. The self-evaluation is evidence
   of how the subject sees its work, not proof: keep your finding when the pack supports
   it, and change it when the self-evaluation shows something the pack confirms.
3. **Proposals**, final.

## Proposals

Report each proposal in `findings-format`, with the category `performance`: `where` is the
file it changes (the agent's file, a skill, a script, or `new skill <name>`), `evidence`
quotes the pack or cites the trajectory call, and `proposal` says the change. Rate it
major when the weak side it fixes produced a wrong result, an escape or a missed KPI
target in the window, minor otherwise; never blocker. Add one line
`- estimate: <small|medium|large>, $<low>-<high>, <low>-<high> min`, sized as
`effort-estimation` sizes a backlog item. Propose only what the evidence supports; a
subject that performs well gets no proposals. Each accepted proposal becomes a backlog
item at the Lead's triage; you edit nothing.

## The self-evaluation brief

The subjects read `self-evaluation.md` in this folder when the Lead starts them in mode
`self-evaluation`; you do not need it.

End the report with a work record (`work-record`).
