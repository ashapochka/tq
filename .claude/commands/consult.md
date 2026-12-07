---
description: Ask the subject matter expert how other products solve a feature, the approaches and the pitfalls
argument-hint: <question, for example how should a missed occurrence of a recurring item be shown>
allowed-tools: Read Grep Glob
---

Consult the subject matter expert on this question: `$ARGUMENTS`. If it is empty, ask the
user what to ask the expert and stop.

1. Decide what the question is about. When it is about a change in progress (a folder in
   the changes in progress (map: changes in progress) that the question names, or the
   change this session is working on), use that change's name and the backlog items its
   proposal's Impact "Backlog" line lists; otherwise use `adhoc` and `none`.
2. Start the `subject-matter-expert` agent with the run description
   `[<change-name>] subject-matter-expert` (`[adhoc] subject-matter-expert` without a
   change). Give it the mode `consult`, the change name or `adhoc`, the question as the user
   typed it, and the line `Backlog items this run serves: <IDs>` (`none` without a change;
   see `change-lifecycle`, Starting agents). Give it no opinion of your own on the answer.
3. Show the agent's report as it is. Then add one line: the products or methods it compared
   and its recommendation, in a few words.
4. Change nothing: a recommendation the user wants acted on becomes a backlog item or a
   change only on the user's request.
