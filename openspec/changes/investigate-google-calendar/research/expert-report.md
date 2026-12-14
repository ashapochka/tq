## Question
Mode consult, change investigate-google-calendar (B-166). The question: how do other tools connect to Google Calendar, which direction suits tq, how should a due date with no time go to the calendar, how should Google authorization work, and what should the first slice carry? Base knowledge: domain skills task-tracker-market and task-scheduling (both researched 2026-12-07). Neither covers calendar integration, so the market facts below come from the web, fetched 2026-12-14. What tq does today comes from the README: there is no title-edit command, tasks have no duration and no recurrence, and "A date with **no time** gets **09:00**".

## How others do it
- **Todoist** [1], page updated 2026-10-21. Tasks go to a dedicated Todoist calendar, and "it's not possible to select a different calendar". Only tasks with a date and time sync. Date-only tasks sync only when the user turns on "Sync all-day tasks". The sync is mostly one-way: Google events cannot be edited or completed from inside Todoist, and a new event added to the Todoist calendar does not create a task. Changes do flow back for events already linked to a task. One Google account only. When sync fails, the advice is to disconnect and reconnect.
- **TickTick** [5], an old blog post. It publishes its tasks as an iCal feed that a calendar app subscribes to. Showing a calendar inside TickTick is a separate Pro feature. A real two-way sync exists only as a community script.
- **Taskwarrior through syncall** [3][4]. Two-way, with selectable conflict strategies (most recent wins, least recent wins, always one side). Tasks get a default event length. A task is completed by editing "status: done" in the event description. The app is unverified, so "new users are currently blocked" and each user must bring their own Google client.
- **Org mode through org-gcal** [6]. Separate fetch and sync commands. On a conflict, local edits are "**overwritten** with the data from the server". Fetching on several machines produces duplicate IDs. Events cancelled in Google are handled by settings, and by default it asks before deleting. Each user creates their own Desktop client and passes the "This app isn't verified" screen.
- **gcalcli** [2]. "You currently have to use your own Calendar API token": its shared token is "restricted to few users only" while it waits for Google's approval.

## Approaches and trade-offs
**Direction.**
- **(a) One-way push into a calendar tq owns.** This is what Todoist does. It is simple, there are no conflicts, and tq stays the source of truth. The cost is that an edit made in Google is lost at the next push.
- **(b) Show calendar events inside tq from the private iCal address.** No OAuth and read-only. But the address works like a password [8], a Workspace admin may hide it [8], and it is a different feature from (a) (an agenda in tq, not tasks in the calendar).
- **(b') tq serves its own feed for Google to subscribe to.** Not workable: it needs a public URL, and Google refreshes subscribed feeds only every 8 to 24 hours [9]. That is too slow for due times.
- **(c) Two-way sync.** It needs conflict rules, which syncall and org-gcal each answer differently [3][6]. It also brings duplicates across machines [6], and it breaks tq's driver of one user, one machine, one source.

**Date-only tasks.** Market practice is to push timed tasks, and all-day only if the user opts in [1]. tq has no date-only tasks: a date alone is stored as 09:00. So every due task goes as a timed event of a fixed short length, the way syncall uses a default length [3]. Pushing all-day events would need tq to remember "no time given", which is a new concept.

**Authorization.**
- **The user brings their own client.** This is where gcalcli, syncall and org-gcal all ended up [2][4][6]. The cost is a setup the user must do once.
- **A client shipped with tq.** The client secret of an installed app "is obviously not treated as a secret" [7]. But the sensitive Calendar scopes need Google verification, and an unverified app is capped at 100 new users [11]. That is the trap gcalcli fell into [2].
- **The iCal address.** It covers direction (b) only.

**Scope.**
- `calendar.app.created`: "Make secondary Google calendars, and see, create, change, and delete events on them" [12]. Even if the token leaks, nothing outside tq's own calendar is exposed.
- `calendar.events`: "View and edit events on all your calendars" [12].
- The page does not label either scope's sensitivity (unconfirmed).
- With `calendar.app.created`, tq cannot read the user's other calendars. Direction (b) would then come from the iCal address or from another scope later.

## Pitfalls
1. **Testing status.** A client left in Testing gets refresh tokens that expire after 7 days [7], so the user is asked to sign in again every week. Moving the client to "In production" brings the unverified-app screen. One report from 2026-10-21 says "Publish app" stayed disabled for a single-owner desktop tool [10] (an anecdote). Google's help page mentions a "Personal mode" for apps limited to the owner's own account, with no unverified screen [11]. What it is and whether it is available is unconfirmed, and the stack researcher should check it, because it may remove the weekly sign-in.
2. **Other token losses.** A token unused for six months is revoked, and only 100 refresh tokens are kept per account per client [7]. tq must say "connect again" plainly when this happens, without a traceback.
3. **Duplicates on a rerun.** This happens after an interrupted push, after the database is reset or restored, or on a second machine [6]. Google does not promise to catch event-ID collisions [13].
4. **Changes made in Google.** An event deleted or moved in Google: with one-way sync it comes back at the next push. Users must be told this up front.
5. **Double reminders.** Event notifications on the phone come on top of tq's own reminder. Some users want this, others find it noise (my judgment).
6. **Privacy.** Task titles leave the machine for the first time, which bears on the "private by default" driver.
7. **Speed.** Pushing inside every command would slow every command and the prompt hook (QS-06) and fail when offline.

## Recommendation
Direction (a): a one-way push into a calendar tq creates, under `calendar.app.created`, with the user's own Desktop OAuth client. Confidence: high on direction and scope, medium on the client setup. What would change it: if Google's "Personal mode" turns out to be real and available, it becomes the documented setup. If the user mainly wants to see their meetings in tq, the answer is (b) through the iCal address, as a separate small feature.

What the user should see (my judgment):
- **When it runs.** An explicit push, which can also be run from cron. Each push makes tq's calendar match tq's open tasks that have a due time, so a rerun never duplicates anything.
- **Events in tq's calendar.** Any event there with no matching open task is removed. Two consequences must be in the docs: tq wins over edits made in Google, and events the user adds to that calendar will be deleted. Todoist instead ignores events added to its calendar [1], and the user may prefer that; it is a decision for them.
- **Lifecycle events:**

| What happens in tq | What the calendar shows |
|---|---|
| add with a due time, `dup` (the copy is a new task) | a new event |
| reschedule | the event moves |
| `--due none`, done, rm | the event is removed |
| undo, restore | the event comes back if the task still has a due time |
| purge | nothing more (the event already went with rm) |
| title edit | updates the event's title, once tq has such a command |

  Removing an event on done is my judgment. Todoist shows a checkmark only for some completed tasks [1].
- **An overdue task.** Its event stays at its time.
- **Connect.** Says that task titles will be sent to Google.
- **Disconnect.** Says what happens to the calendar.
- **No network or a dead token.** A clear refusal; local commands are never affected.
- **Leave out of the slice:** two-way sync, all-day events, event length per task, choosing a calendar, several accounts, reminders on events, and direction (b). All of these are backlog ideas.

B-215's scope fits this. Two corrections: add undo and restore to the lifecycle list, and replace "edit" with reschedule, since tq has no title edit.

## Sources
Market facts fetched 2026-12-14.
1. Todoist, Troubleshoot Google Calendar integration, https://www.todoist.com/help/todoist/troubleshooting/troubleshoot-google-calendar-integration-issues-in-todoist-SsSatVeir (updated 2026-10-21)
2. gcalcli README, https://github.com/insanum/gcalcli (undated)
3. syncall README, https://github.com/bergercookie/syncall (footer 2026)
4. syncall Taskwarrior and Google Calendar README, https://github.com/bergercookie/syncall/blob/master/docs/readme-tw-gcal.md (undated)
5. TickTick blog, subscribe to tasks in a calendar app, https://blog.ticktick.com/2013/11/12/subscribe-ticktick-tasks-in-your-calendar-app/ (2013, old)
6. org-gcal README, https://github.com/kidd/org-gcal.el (undated; mentions the Jan 2023 out-of-band cutoff)
7. Google, Using OAuth 2.0 (refresh token expiration, installed apps), https://developers.google.com/identity/protocols/oauth2 (undated)
8. Google Calendar Help, Sync your calendar with computer programs, https://support.google.com/calendar/answer/37648 (seen through search)
9. Third-party pages on Google's refresh of subscribed feeds (8 to 24 hours; no official figure found), e.g. https://usecarly.com/blog/google-calendar-ics-refresh-rate/ (seen through search)
10. Google developer forum, private desktop OAuth app cannot leave Testing, https://discuss.google.dev/t/private-use-desktop-oauth-app-cannot-leave-testing-publish-app-disabled/406968 (2026-10-21)
11. Google Cloud Help, Unverified apps, https://support.google.com/cloud/answer/7454865 (footer 2026)
12. Google Calendar API, Choose scopes, https://developers.google.com/calendar/api/auth (undated)
13. Google Calendar API, events.insert, https://developers.google.com/workspace/calendar/api/v3/reference/events/insert (undated)

Domain skills: task-tracker-market (2026-12-07), task-scheduling (2026-12-07).

## Work record
- backlog: B-166
- tasks: none
- findings: none