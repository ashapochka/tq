---
name: diff-first-reading
description: How a reviewer reads a change - the diff first, then further only with a stated reason, and a list of where it widened. Use when reviewing a change's diff, a delta spec, a fix diff, or edited agent and skill files.
---

# Diff-first reading

Review a change the way a good pull-request reviewer does: start from what changed, and
read further only where a hunk needs it. A review that reads whole modules "for context"
costs several times more and finds no more.

1. **Read the diff you were given in full, first.**
2. **Go beyond it only to answer a question a hunk raises**, and know which question:
   - a caller or callee whose contract the hunk changes;
   - the scenario, decision or rule the hunk implements: read that section, not the whole
     file;
   - a test the hunk depends on, or one that should cover it;
   - a name whose meaning the diff does not show.
3. **Read the smallest part that answers it**: a function, a section, a table. Read a whole
   file only when the question is about the file itself: its size, cohesion or imports.
4. **Do not read a file the diff neither touches nor cites** just for background.
5. **Search narrowly.** A search names a folder or file and a narrow pattern. When you do
   not know how many hits it has, list the files first (`-l`, or a count) and then read
   only the hits you need. Make the reads and searches you already know you need in one
   turn, not one per turn: every turn re-reads everything before it.
6. **A fixes pass** is given the fix diff and the findings it fixes. Check that each fix
   resolves its finding and adds no new problem. Widen by the same rule.
7. **Say where you widened.** After your findings, add `Widened to:` and one line per file
   or section you read beyond the diff and your inputs, with its reason (a design
   section, an earlier diff and a search count too), or `Widened to: nothing`. The retro
   uses these lines to see whether widening found anything.

The files your agent definition or your prompt names as what you judge against (the
profile, conventions, specs, the user docs) are inputs, not widening: read them as it says,
and do not list them under `Widened to:`. Everything else follows this skill.

This skill limits what you read, never what you report: a problem you see is reported,
whichever file it is in.
