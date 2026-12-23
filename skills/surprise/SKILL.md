---
name: surprise
description: >-
  Overnight surprise run: while the user sleeps, review what is known about them and build
  things they will be glad to find in the morning (something fun, something useful, a plan
  they can approve), in a new dated folder under the Surprises folder named in the Setup
  section. At most five items a run; the rest of the weekly budget goes to checking them and
  then to maintenance of what the user already has (apps, MCP servers, skills, scheduled
  tasks, websites). The run ends before the weekly limit resets. Nothing is sent or deleted,
  and nothing outside that folder changes apart from safe fixes made during maintenance.
  Trigger on /surprise, optionally with a hint ("/surprise something for the garden"), when
  the user asks Claude to surprise them, work while they sleep, or use up their tokens before
  they reset, and when they review, update, move or delete an item from a past run (to keep
  its RECORD.md and the ledger current). Not for a task the user has specified themselves.
argument-hint: "[hint or theme] [light | stop at N% | stop by <time>] [no maintenance]"
---

# surprise

The user goes to bed and Claude works through the night. In the morning they find things they did not ask for by name and are glad to have: cool, interesting, useful, fun, and mostly things they would not have thought of themselves. The run uses the usage limits that would otherwise reset unused, and when the plan has a 5-hour limit, it carries on by itself after each 5-hour reset. It spends nothing after the weekly reset.

This skill has two uses. Starting a run is everything from "Rules for the whole run" through "Morning hand-off". If the user is instead reviewing, updating, moving or deleting an item from a past run, go straight to "After the run: reviews, updates and moves".

## Setup: fill these in before the first run

This is a sanitized copy of a personal skill. Everything that was specific to its author has been replaced with the placeholders below. Edit this section once; the rest of the file refers to it.

| Placeholder | What to put there |
|---|---|
| `<SURPRISES>` | The folder where every run gets a dated subfolder, for example `~/Documents/Surprises`. It also holds `ledger.md`, the short list of every past surprise and how the user reacted. Create the folder and an empty `ledger.md` before the first run. |
| `<CACHE>` | A folder outside cloud sync for large files (video, audio, datasets over about 50 MB), for example `~/Library/Caches/surprise`. |
| Off-limits paths | Anything on the computer that must never be read: a private disk image, a folder of someone else's files, a work drive. List each one in "Rules for the whole run" and in `reference/agent-rules.md`. Reading is otherwise allowed. |
| Data sources | `reference/data-sources.md` lists where to learn what the user would like and how to read each source. Fill it in for the user's own files, apps and connectors. |
| Maintenance skills | The user's own audit or housekeeping skills that carry a standing instruction to apply changes without asking, if any. They run first in `reference/maintenance.md`. Leave the list empty and maintenance starts at that file's next step. |
| `<APPS>`, `<WEBSITES>` | The folders that hold the user's app and website repos, so maintenance can find them. Written into "The order of work" in `reference/maintenance.md`. Skills, scheduled tasks and CLAUDE.md files are found under `~/.claude` and in each project. |
| Maintenance fixes | `reference/maintenance.md` lets the run apply two narrow kinds of fix outside the run folder while the user sleeps. Read its safe-fix rule before the first run. To make maintenance report-only, say so at the top of that file. |
| House style | The writing rules anything the user reads should follow. Written into `reference/agent-rules.md` under "Writing style". `scripts/stylecheck.py` checks for em dashes and curly quotes; change or drop it to match. |
| Run to-do | The task manager and the list (a project or area) where each run's to-do goes, for example a "Claude" area in Things. Leave it empty and the run creates no to-do. |
| People | Names, pronouns and household facts that agents must get right (a spouse, children, pets). Written into `reference/agent-rules.md` under "Truth". |

## Rules for the whole run

These hold from the first tool call to the morning message, for the main session and for every agent it starts. Copy `reference/agent-rules.md` into the run folder as `RULES.md` and make every agent read it first.

**Never:**

- **Delete anything.** Not a file, an email, a task, a calendar event, a draft or a branch. Inside the run folder, leave even the run's own scratch files; say they can go and let the user decide.
- **Send any communication.** No email, text, chat message, comment, post, calendar invite or reply, and no email drafts either. Anything written for another person is a file in the run folder for the user to send themselves.
- **Reorganize.** Do not move, rename or edit any existing file or folder outside the run folder. Do not tidy, sort, dedupe or "fix" anything where it lives. A stale path or a typo found along the way goes in the morning notes. The one exception is "Maintenance with what is left" below.
- **Change any account or app.** Task managers, calendars, mail, cloud files, spreadsheets, documents, finance apps, GitHub, hosting providers, every site and app repo: all read-only. No commits, pushes, deploys, installs, upgrades, purchases, sign-ins, settings changes or scheduled tasks. The exceptions are "Maintenance with what is left" below and the one to-do the morning hand-off creates.
- **Read an off-limits path** from the Setup section. Do not open, mount, list, copy, move, hash, search or read it. Exclude it from every recursive search, walk or copy. Do not mount any disk image. Every agent brief repeats this rule.
- **Print or copy a secret.** No key, token or password, and no reading shell environment files that hold them.
- **Use a visible browser or computer-use tools after the user has gone to bed.** Their screen is unattended. Check pages with headless Chrome through `_tools/cdp.mjs` in the run folder (copied from this skill's `scripts/`).
- **Do anything that can raise a permission prompt while they are away.** A dialog nobody answers stalls the run. Sources that might prompt are tried once in preflight, while the user is present, or skipped.
- **Give medical, legal or investment advice.** Health and money surprises organize the user's own records, show patterns with their sources, and list questions for a professional.

**Fine:**

- Creating new things in the run folder.
- Plans, drafts, proposals and patch files that the user can review, edit and approve. A change to one of their repos or documents is delivered as a copy plus a patch, never applied.
- Reading pretty much anything on the computer and in the user's accounts, read-only, to learn what they would like (see "Know the user first"). The remaining limits on reading are practical ones: secrets are never read or printed, off-limits paths are never touched, and a source that raises a permission prompt is tried only in preflight.
- Read-only web lookups for public facts, with nothing about the user in the query.
- Running the user's other skills in proposal-only form, with their output redirected into the run folder and their state files left alone. Their maintenance skills are the exception: they run as written (see "Maintenance with what is left").

**Scope:**

- **Personal only. The user's job is out of scope in every run, and no option turns it on.** Nothing a run builds, reads, checks or reports on is work: not a work drive, work repos, work skills or scheduled tasks, exported work chats, or work tools and accounts (a support desk, a project tracker, chat, work mail). List each work location as an off-limits path in the Setup section. If a personal file turns out to hold work material, such as a work chat inside a personal export, leave it out and raise no finding about it.
- Something made for or about another person (a spouse, a friend) is fine as a file for the user. It is never shared with that person.

## Before they go to bed (preflight)

Keep this under two minutes of the user's time. They are still at the keyboard, so this is the only chance to get anything from them.

1. **Say what will happen** in two sentences, and that the result will be an `index.html` in a new folder. Say that once the items are built and checked, the rest of the budget goes to maintenance of their apps, MCP servers, skills, scheduled tasks and websites, which applies safe fixes only, and that `no maintenance` skips it.
2. **Power.** On a Mac, run `pmset -g batt`. If the computer is not on AC power, tell the user to plug it in now and wait for their reply. On this skill's first run the battery fell to about 1% and the Mac hibernated from roughly 1 AM until it was plugged in near 7 AM, so most of the night was lost; the app's keep-awake settings kept the Mac awake on battery, which is why it drained instead of sleeping. Also say: leave the lid open (a closed lid sleeps a Mac even on power, unless an external display is attached).
   Then make sure the computer stays awake: in the Claude desktop app, confirm "Keep computer awake while Claude works" is on (if it is off, tell the user; do not change it) and call the app's keep-awake tool for the session. If those tools are not in the session, start `caffeinate -ims` in the background for the length of the run instead.
3. **Permission mode.** Check the session's permission mode. If it is not the mode that skips permission prompts, tell the user one prompt will stall the whole night and ask them to switch it. They set it themselves.
4. **Model.** Check which model the session is on. If it is the top model, tell the user to switch it to the mid-size model in the app's model picker before they go to bed, wait for their reply, and check again. The main thread stays on its starting model all night and cannot switch itself. On the first run, orchestration alone used about 3 points of the top model's weekly limit in 30 minutes, and if that limit runs out the main thread stops and the run stalls. The flagship item still gets the top model through its own agent. If the user has walked away with the session on the top model, record it in `PROGRESS.md`, start no top-model agents that night so the main thread has that limit to itself, and keep the main thread's calls few.
5. **Usage, and the night's mode.** Read each limit's percent used and reset time with the app's usage tool, or ask the user for a screenshot of their usage page if the tool is not there. The limits it lists decide the run's mode, which holds for the whole night:
   - **5-hour mode:** the list has a 5-hour limit as well as the two weekly ones (one for all models and one for the top model).
   - **Weekly-only mode:** the list has only the two weekly limits.
   Go by the limits listed, never by the plan's name, since the rules depend on which limits exist. If the usage tool lists any other limit, tell the user at preflight, because this file has no rule for it. If it cannot read the limits, try once more a minute later; if it still cannot, ask the user which plan they are on while they are there. Write the mode at the top of `PROGRESS.md`, and tell the user in one plain sentence which it is and what it means for the night.
   Tell the user the weekly percent used now, that the run will use as much of it as the night allows, when the weekly limit resets, and that the run ends before that reset and spends nothing after it. Say that `light`, `stop at N%` or `stop by <time>` limits the run. Then tell them what the night can actually spend:
   - **In 5-hour mode,** about 10 to 20 points of the weekly limit for each full 5-hour window that opens before the reset (on two runs one full window moved it about 18 and about 10 points; the improvement log's later notes give the ratio on recent runs), plus a share for what is left of the window open now. A run with more weekly room than that cannot reach 100%, and the user should hear so before going to bed. When the 5-hour window is already above about 70% at preflight, say that the first window is nearly gone, and plan the items to launch at its reset: on one run that started at 77%, four agents reached 95% in 25 minutes and then held for about an hour and a half.
   - **In weekly-only mode,** the rate the night needs: the points left before its 95% line, divided by the hours until the pace line ends (see "Pace to a line" in "Budget and models"). Only the number of agents running limits the rate. On nights under a 5-hour limit, four mid-size-model agents at a time moved the weekly limit about 2 points an hour, and seven top-model agents moved it about 5 points in half an hour. On the first run without that limit, each top-model agent moved it about 1.3 points an hour and each mid-size-model agent about 0.5. When the rate needed is well above what the run can keep going, say that it may not reach 100%, so the user hears it before going to bed. The improvement log's later notes give the rate on weekly-only runs.
6. **Run folder.** Create `<SURPRISES>/YYYY.MM.DD <short name>/` and move the session there, so nothing has to be moved in the morning. Large binaries go in `<CACHE>/YYYY.MM.DD/` instead, because the run folder may sync to the cloud.
7. **Touch each data source once**, so any permission prompt appears while the user can answer it: one cheap read each from every connector and guarded folder in `reference/data-sources.md` this run might use. Keep each read to the least that proves the source answers: one result, one day of the calendar, one to-do. On one run the reads made before the first agent started (a 50 KB calendar listing, a 40-thread mail search, two large task lists, 60 session rows) took the main thread's context from 13% to 34%. Note which answered. A source that fails or prompts is dropped for the night.
8. **Session title.** Rename the session to `🎁 YYYY.MM.DD surprise`, using the date the run starts (the same date as the run folder), for example `🎁 2026.10.14 surprise`. In the Claude desktop app, load `mcp__ccd_session_mgmt__set_session_title` with ToolSearch and call it with `session_id: "self"`. This replaces the app's own title, whatever it is, so the session matches the date of its run.
9. **One question at most**, and only if the answer changes what gets built. Otherwise tell the user they can go to bed, and start.

Also note, for maintenance, when each maintenance skill named in the Setup section last ran, going by its newest log entry or other record of a run. Record the dates in `PROGRESS.md`. When one ran in the last 24 hours, say so: maintenance skips it (see "The order of work" in `reference/maintenance.md`). On one run the user had run them an hour earlier, and the night had nothing to do in its first steps.

If the user invoked the skill and walked away, do steps 2 to 8 anyway, record what could not be confirmed in `PROGRESS.md`, and carry on.

## Know the user first

Spend the first stretch learning what would land. It decides everything. The main thread reads the ledger and the hint itself (steps 1 and 2) and makes the choice (step 4); the survey of the user's sources (step 3) goes to one agent, so that it does not fill the main thread's context.

1. Read `<SURPRISES>/ledger.md`: every past surprise, how the user reacted, the idea bank, and the "do not repeat" list. Their reactions outrank everything below. For the detail on an item (what exactly was built, what they changed afterwards), open that run's `RECORD.md`.
2. Read the hint in `$ARGUMENTS`, if any. A hint steers the run; it does not have to be the only thing built.
3. Survey the sources in `reference/data-sources.md` through one agent, not on the main thread. A short `stop by` run skips the survey (see "Budget and models"). Copy `reference/agent-rules.md` into the run folder as `RULES.md` first, and give the agent that file, the ledger's path, the hint, `reference/data-sources.md`, the list of sources that answered in preflight, and a `_survey/` subfolder for its notes. Run it on the mid-size model, since what it finds decides what gets built. Ask for a final message of at most 300 words: what stands out about the user's next two weeks and what is parked, then eight to twelve candidates, each in one line with the source that suggests it. This is the one agent whose final message may pass the 60-word cap. On one run the main thread did the survey itself and reached 34% of its context before any item was started; its context, not the weekly limit, ended that night. The signals that mattered most on the first run:
   - **What they say they love:** a personal site's "now" and favorites pages, profiles, the things they have made.
   - **What is parked:** a folder of pending notes, `TODO.md` and `TASKS.md` files in their projects, tasks that are old or filed under "someday", notes that end with "next step".
   - **What is dated soon:** appointments, releases and deadlines in the next two weeks, from their notes, task manager and calendar.
   - **Lists they keep:** spreadsheets and docs that are lists of things to get to.
   - **What already exists:** their skills, scheduled tasks and their outputs. Do not rebuild something a skill or task already does for them.
4. Write down eight to twelve candidates (the survey agent's list, plus any from the ledger's idea bank), then choose. A good night has a mix:
   - at least one thing that is plainly fun;
   - at least one thing that is useful this week;
   - at least one plan or proposal they can approve;
   - one flagship that gets the most care.
   Prefer things grounded in the user's own data over things anyone could be given. Prefer few finished things over many half-finished ones: each item costs the user time to review, and the cap is five.
   Lead with items that answer an open to-do or email of the user's, and make at most one item only for interest; the plainly fun one is usually it. On one review the user used the items that answered something open, and of the four made only for interest wanted one.

Some kinds of surprise, as prompts and not as limits:

- Business ideas built on what the user already has (their apps, their site, their professional skills, their catalog of anything), each with a first step small enough to try.
- Tasks that have sat for months, carried as far as the rules allow: the research done, the draft written, the plan laid out, the options compared. The task itself is never marked complete or edited.
- Health insights from the user's own records: patterns across notes, a one-page brief before an appointment, questions to ask.
- A prototype page or feature for one of their sites or apps, in a copy, with a patch.
- A year-in-review or "by the numbers" page over data they have never seen charted.
- A printable brief for something coming up.
- A guide through a list they keep.
- A game, toy or piece of music made for them.
- A check they would not run themselves (dead links, stale paths, unused subscriptions, storage).
- The next step of a project they paused, done in a copy so they can compare. Not a project whose CLAUDE.md says it is on hold.

Do not stay inside this list.

## Budget and models

The run exists partly to use limits that are about to reset, so read them and plan against them.

- Read usage at preflight, before each wave of agents, and whenever an agent finishes. Use `date` for times; do not estimate them.
- **How much to spend.** Use what is left, down to the stops below, whenever the run is started and however far off the weekly reset is. `stop at N%` in the invocation sets a lower final stop for that run. `light` means one or two small items and no more than 5 points.
- **The session cannot change its own model.** Model choice happens per agent, with `model` on the Agent call. If the main thread should run on a different model, the user picks it in the app before bed; preflight step 4 checks this and asks them to move off the top model.
- **Which model for what:**

| Work | Model |
|---|---|
| Orchestration on the main thread | the mid-size model. It runs on whatever the user started the session on, so preflight step 4 asks them to switch if that is the top model |
| The flagship creative or judgment-heavy item, and its final polish | the top model, one or two agents at most |
| Most builds, research and verification | the mid-size model |
| Bulk lookups and extraction that a second pass will verify | the small model |
| Anything computable (encodes, link checks, data passes, counts) | a script, which costs no tokens |

- **The top model may have its own weekly limit, and what is left of it at the reset is lost.** Before starting any agent on it, check that limit. When the weekly reset is more than 12 hours away, start no agent on it above 70% used, and if it passes 85% with agents still running on it, stop them and relaunch the same briefs on the mid-size model. When the reset is 12 hours away or less, spend it too: start top-model agents for the flagship, its polish and read-only reviews until it reaches 95%, then relaunch on the mid-size model. If the main thread itself runs on the top model, keep 5 points of it for orchestration and the morning message.
- **Stopping an agent does not stop the agents it started.** Stop the children too, or they keep spending.
- **The main thread's context is a limit too.** On one run about 160 agent notifications took it to 80% by 4 AM, and the hand-off was done at 45% of the weekly limit to stay inside it. Ask every agent for a final message under 60 words from the start (the cap was 100 until a run where each notification still cost the main thread 2 to 5 KB, and the hand-off came at 76% of its context with 13 points of the weekly limit left before 95%), give maintenance agents a batch of small assets each so that fewer notifications arrive (see "The order of work" in `reference/maintenance.md`), hand those batches out through the queue in "The batch queue" there, so that each worker does several batches before it reports (on the run that first used the queue, notifications fell to roughly a third, and the hand-off came at 54% of the main thread's context after about 120 agents), and once the main thread's context passes about 80%, do the morning hand-off then and keep read-only review going after it.
- **Keep the computer awake when nothing is running.** The session's keep-awake hold from preflight step 2 lets go after about 5 idle minutes. If no agent will be running for longer than that, first keep the computer awake another way (on a Mac, start `caffeinate -ims -t <seconds>` in the background), and stop that once agents are running again. On one run a wait of over two hours with nothing running needed `caffeinate` to keep the Mac awake. That wait was for a 5-hour limit to reset. In 5-hour mode such a wait is normal: set `-t` to the seconds until the window resets plus 10 minutes. In weekly-only mode nothing resets during a run, so a stretch like this should be rare.
- **Pace to a line, not to a number of agents.** Which line depends on the mode from preflight step 5.
  - **Weekly-only mode: pace to the weekly limit and the clock.** Only the number of agents running limits how fast a night spends, and no limit resets during a run, so there is never a reset to wait for. At every usage check, compare the weekly all-models percent with a straight line from where it stood when the run started to the 95% line in "Weekly all-models" below (`stop at N%` lowers it). The straight line ends 60 minutes before R, the weekly reset time, or 8 hours after the run started if that is sooner, so that a run started days ahead of the reset still spends everything in one night. Behind the line: start more agents now. Ahead of it: do not hold work back, and do not add agents to go faster; a run that reaches its stops early ends early. On the second run, before there was a pace line, four mid-size-model agents at a time moved the weekly limit about 2 points an hour and the run ended at 68% with 32 points unused. On the first run without the 5-hour limit, each top-model agent moved the weekly limit about 1.3 points an hour and each mid-size-model agent about 0.5. Divide the rate the line needs by those figures and start that many agents from the beginning: that run needed 15 to 19 mid-size-model agents to hold the line once the top model's limit was spent, and was 2 to 3 points behind from 12:50am.
  - **5-hour mode: pace to the 5-hour window.** The weekly limit moves only as fast as the 5-hour windows are used. On one run four mid-size-model agents at a time moved it about 2 points an hour, the second window was 21% used when new work stopped, and the run ended at 68% with 32 points unused. At every usage check, compare the 5-hour window's percent with a straight line from where it stood when the window opened (for the first window, when the run started) to 95% at its reset, or at 10 minutes before the weekly reset if that comes first. Behind the line: start more agents now. Ahead of it: start none until it is back on the line. Above 85% with more than 20 minutes to its reset, start nothing new until it resets, and keep the computer awake through the wait (the bullet above). The weekly stretches in "Weekly all-models" below still apply, but on most nights in this mode the windows, not the weekly limit, decide how much is spent. A 5-hour limit reached at 100% stops the main thread too, until the window resets. In this mode, start at most three agents at once and read usage five minutes later before starting more, from the first wave on, item agents included: on one run nine agents started together took the first window from 58% to 93% in about 15 minutes, and four had to be stopped.
  - **5-hour mode: the last window is different.** When the current window will not reset before R minus 45, a window that reaches 100% leaves the main thread unable to act until after R, and no hand-off happens. In that window, start at most three agents at once and read usage five minutes later before starting more, as in the 90% stretch below, and do the morning hand-off when the window reaches about 90%, keeping the last 10 points for the hand-off itself; read-only review may go on afterwards.
  - **In both modes:** Keep a few read-only briefs written and ready, so that being behind the line is answered by launching, not by writing: on one run the main thread wrote about 35 briefs one at a time and stayed 2 to 6 points behind the line. Run a background timer that wakes the main thread every 30 minutes for this check; do not wait for an agent to finish. Write it in the form of the reset timers below, with the target time worked out once, before the loop: `t=$(( $(date +%s) + 1800 )); until [ "$(date +%s)" -ge "$t" ]; do sleep 30; done; echo "pace check"`. On one run a pace timer that worked out its target again on every pass of the loop never ended. After a spike, do not drop to one agent at a time for the rest of the night: once usage is level with the line again, start agents at the pace the line needs. One run held at one or two agents from 1:00am and handed off at 1:45am with budget left. Late in the night, keep each batch at 20 to 30 minutes of work (see "The batch queue" in `reference/maintenance.md`): on one run the late batches took 5 to 10 minutes each, spending fell to about 2 to 4 points an hour after 2:30am, and the run handed off at 93%.
- **Weekly all-models: spend all of it,** in four stretches. The lines cover the whole run, items included.
  - Below 90%: one agent per item, then as many maintenance agents as the pace needs. At most four of them may edit at a time, and never two on the same asset. Read-only agents (deep reviews, verifiers, patch reviews) have no fixed limit.
  - From 90%: no new agent that may edit beyond those already running. Read-only agents keep starting at the pace, and usage is read every 10 minutes so that the next two lines are not overshot. From here, start at most three agents at once, and read usage five minutes later before starting more: an agent's first minutes, spent reading the rules, its brief and the ledgers, cost the most, and on one run nine agents started within two minutes spent about four times as fast as the one or two that ran after them. In 5-hour mode it also holds through the last 5-hour window before the reset, whatever the weekly percent (see "Pace to a line").
  - At 95%: start no new agent that may edit anything, and do the morning hand-off. Every edit, the maintenance report and the hand-off are finished by 97%. Until the hand-off is finished, keep at most one read-only agent running: several agents can use the last 5 points in less time than the hand-off takes, and a limit reached first leaves the main thread unable to finish it.
  - From there to 100%: read-only review only, as many agents as the pace needs, each adding its findings to `maintenance/all-findings.md` as it finds them, so that being cut off at the limit loses nothing.
  - `stop at N%` moves the 100 down to N and the other three lines down by the same amount.
- **Only two things end a run on their own: the weekly limit is used, or the weekly reset is near. A `stop by <time>` the user gives in the invocation is the one other end, and it is theirs to set. The user's wake time is not one of them.** The point of a run is to use what is left before the weekly reset. Do not read a wake time from the calendar, do not plan the hand-off around it, and do not slow or stop work because the user may be up. Preflight reads the reset time from the usage tool and writes it, with the hand-off time it gives, at the top of `PROGRESS.md`. On the second run a wake-up event on the calendar put the hand-off 45 minutes earlier than the reset required, and the user did not want that.
- **The weekly reset ends the run.** Read its exact time from the usage tool at preflight. Nothing is spent after it: no agent running, no tool call, no message, no scheduled check-in. Work back from the reset time R:
  - R minus 60 minutes: start no new agent that may edit anything.
  - R minus 45 minutes: stop any editing agent still running, with its children, and do the whole morning hand-off, "Reflect and improve" included.
  - Until R minus 10 minutes: read-only review may continue, one agent at a time.
  - R minus 10 minutes: stop every agent and its children, stop every timer, stop any `caffeinate` the run started, and end the turn. Leave nothing that can wake the session.
  - The main thread acts only when something wakes it. When the run starts, start two background timers, one for R minus 45 and one for R minus 10: `until [ "$(date +%s)" -ge <epoch seconds> ]; do sleep 30; done; echo "<which deadline>"`, run as a background command. Each wakes the main thread when it exits. If one exits early, check `date` and start it again. Check `date` at every wake, and put R minus 15 minutes in every agent's brief as its deadline.
  - `stop by <time>` in the invocation makes that time R for the run instead of the reset: every line above is worked back from it, and the two timers are set from it.
  - **A short `stop by` run,** one that starts less than two hours before its stop, changes three things for that run: no survey agent (the main thread chooses from the ledger, its "What landed" and the hint); no editing maintenance (no maintenance skills, no safe fixes; read-only review goes through the batch queue in `reference/maintenance.md` from the first worker, and its findings go to `maintenance/all-findings.md`); and after the hand-off, read-only review keeps starting agents at the pace the line needs until R minus 10 minutes, not one at a time. On one 75-minute run, R minus 60 to R minus 45 left 15 minutes for edits, and review at the pace line after the hand-off took the weekly limit from 86% to 98%.
  - If the main thread is woken after R anyway, do nothing and end the turn.
- Use background agents. Multi-agent workflow tools are for when the user has opted in to them.

## How many items, and what the rest of the budget is for

- **At most five items a run.** Fewer is fine. A hint that names a number ("/surprise two things") changes it for that run. The cap comes from the first run: it made eleven, reviewing them took the user a few hours, and two were not useful. Pick the five they would most want, lean toward small and specific, and make at least one of them fun.
- **Budget left once the items are built does not go to a sixth item.** It goes, in this order, to:
  1. Verifying and polishing the night's items (step 3 of "How to run the night").
  2. Maintenance of things the user already has (below), which carries on until a stop in "Budget and models" is reached.

### Maintenance with what is left

Maintenance does not end when the user's maintenance skills have run. It works through everything they already have and stops only when the weekly limit is used or the weekly reset is near.

Running out of assets that changed since their last check is not a stop either. Once the first pass is done, keep starting the second pass's deep reviews of the unchanged assets, the one checked longest ago first, at the pace line, until a trigger in "Morning hand-off" is reached. On one run the main thread handed off at 1:45am because every changed asset had been checked, and left two and a half hours and part of the budget unused. A run is meant to use what is left before the weekly limit resets.

- **Read `reference/maintenance.md` before starting.** Copy it into the run folder as `MAINTENANCE.md` and have every maintenance agent read it after `RULES.md`. It holds the order of work, the batch queue that hands the work out (a planner agent writes the batches, workers claim them, and the next round's planner starts when about ten batches are left), the checks for each kind of asset, the safe-fix rule, the maintenance ledger and the report format. Copy `reference/read-only-review.md` into the run folder's `_briefs/` as well: every read-only review agent reads it before it starts.
- **The order of work:** the maintenance skills named in the Setup section; then whatever those skills skipped, CLAUDE.md files, skills, scheduled tasks, websites and apps, and the connected MCP servers; then a second pass that rechecks the night's changes, turns open findings into patch files, and reviews each asset in more depth, repeated until a stop. A maintenance skill that ran in the last 24 hours is skipped in steps 1 and 2 (see "The order of work" in `reference/maintenance.md`).
- **CLAUDE.md files get extra care, in every step,** because they are a project's instructions. The one edit allowed in a CLAUDE.md, or in a rules file one points to, is replacing a stale path, filename, command name or count with the only correct one, proved by a command, with no word around it changed. Anything that touches a rule is suggest-only. The full conditions are in "CLAUDE.md files: extra care" in `reference/maintenance.md`, and they also bind the maintenance skills during a run.
- **The maintenance skills named in the Setup section run as written, apart from that CLAUDE.md limit,** each in its own agent, once the night's items are built. They may start while item verification is still running when the run is behind the pace line in "Budget and models". Otherwise they start once verification is done. Each must carry the user's standing instruction to apply what qualifies without asking, and each skill's own rules decide what may change: follow its "Never" list, its "apply only when" rule and its "ask the user" list exactly.
- **Everything after those skills follows the safe-fix rule in `reference/maintenance.md`.** A fix is applied only when it corrects a fact in a doc without changing what runs or what a session is told to do, or when it is a bug fix proved by a command that fails before the edit and passes after it. The original of every file changed is copied into `maintenance/before/` first. Every other finding, including anything that optimizes, restyles, rewords or changes a rule, is reported with a proposed fix or a patch file.
- **Maintenance is the one exception to "Reorganize" and "Change any account or app" above,** and only as far as those skills' rules and the safe-fix rule allow.
- **These rules of this skill still hold during maintenance:** never delete, never send a communication, never read an off-limits path, never print a secret, no visible browser or computer-use, and nothing that can raise a permission prompt. Nothing is committed, pushed or deployed unless a maintenance skill does so under its own rules. No scheduled task is started, created, enabled, disabled or deleted. This skill's own files are never edited; a problem found in them is a friction note. If a step needs one of these, skip that step and report it.
- **Never the user's job.** Run no maintenance skill that covers work, and leave out their work skills, tasks, repos, drives and exported work chats.
- **One short report,** `maintenance/README.md` in the run folder, in the format `reference/maintenance.md` gives: every file changed outside the run folder, at most ten findings waiting for the user, what was checked and clean, what was not checked, and where maintenance stopped. Every other finding goes in `maintenance/all-findings.md`. The report does not count toward the five. The morning page links to it in one line and the morning message says what was changed.
- **When it stops.** Whichever comes first: the weekly limit is used (edits end at 95%, read-only review runs to 100%), or the weekly reset is near (the times in "Budget and models"). It never stops for the hour or because the user may be up. `no maintenance` in the invocation skips all of it, and a short `stop by` run does read-only review only (see "Budget and models").

## How to run the night

1. **Set up the run folder:** `RULES.md` (from `reference/agent-rules.md`), `PROGRESS.md` (the plan, a status table, a log, and a recipe for relaunching an agent), `_briefs/<item>.md` for each item, `_tools/` (copy `scripts/` there), and `index.html` from `scripts/index-template.html` with every item marked `wip`. Write the index early: if the night is cut short, the user still finds a usable page.
2. **One background agent per item, five items at most,** each with its own subfolder and a brief that says who the user is for this item, which sources to read (mail and calendar whenever a business or a person is involved), what to build, how to verify it, and what to write when done. When an item starts from a task or a calendar event, quote the task's title and notes whole in the brief: on the second run a brief dropped part of a task's title and the item missed it. Check a brief's premise against the user's records before sending it: on one run a brief assumed, from two emails, a health plan the user had left months before. A brief for a "how to do or maintain X" item (a cleaning card, a care schedule, a checklist) makes this the agent's first step: look for X in the user's repeating tasks and in their own notes on it, and if they already hold the steps, stop and say so, so that the slot goes to another candidate. On one run a cleaning card was built and then dropped, because two repeating tasks the user had made days before already held the same steps and dates. A `README.md` in the subfolder means the agent finished. Give briefs by file path so a relaunch is one short prompt. Running many agents fills the main thread's context (on the second run it reached 80% by 4 AM after about 50 agents), so keep every agent's prompt to a few lines that point at a brief file in `_briefs/`, with the rules all reviews share in one file. Every brief for something the user will read states a cap on its visible words (for example "at most 300 visible words"): on two runs, items came in at about 1,000 words against a "one screen" brief and needed cutting afterwards. Ask each agent for a final message under 60 words, since those messages fill the main thread's context.
3. **Verify each item as it lands,** before calling it done:
   - `python3 _tools/stylecheck.py <folder>` for the house style in anything the user will read;
   - look at one screenshot of anything visual;
   - for anything interactive, a scripted run in headless Chrome with no console errors;
   - for anything stating facts the user will rely on (dates, doses, money, facts about their life), a second agent that checks every claim against the primary source without reading the first agent's notes. On the first run this caught errors in a set of printable briefs and wrong facts in a game.
   - Nothing about the user's life is invented. A detail not in their own files is left out or labeled as fiction.
   - Before an item says something is unknown, unanswered or "not on file", search their mail, calendar and chat archives for it. On the first run the briefs left open questions that the user's mail answered.
   - A question of the user's counts as still open only after the agent has read the rest of the session or note it came from and found no answer there. A to-do whose question is unclear is answered from its own context (its notes, its project, what the user wrote around it) or left out. On one run two of ten "lingering" questions had been answered in the session that asked them or were about something else.
   - Confirm every negative finding a second way. Anything an item calls dead, broken, missing, wrong or unanswered is rechecked with a different tool before it goes on the page (for a link: curl, then a real browser through `_tools/cdp.mjs`), and the page says how it was checked. A failure in the checking script is reported as the script's failure, and "could not check" is kept apart from "is broken". The first run's link check called two working sites dead, and the user's reaction was that they need to be able to trust the data they get.
   - Cut it down. The user found the first run's briefs overwhelming because they were so content-dense. Anything they will read or print holds only what they will use in the moment, in type they can read comfortably; the supporting detail goes in a separate file. Do not add a section because it could be relevant, and check whether the user already has their own version of the thing. Verification of anything they will read counts its visible words against the cap in its brief, and anything printable also gets a density check: words per page and type size, against the examples in the ledger. The ledger's "What the user has said about how items should be" section has their words.
   - No duplicate files. An item that is a new version of a file the user already has (a handout, a brief, a plan) says so at its top, names their copy by path, and the morning message says which one to keep. On the second run an item built a second handout beside the one already in its folder, and the user did not want duplicate copies of files.
   - A page built from the user's logs or records carries its "through" date, and the morning message names the lines that will go out of date first. On the second run a line built from a daily log was stale within two days.
4. **Keep the index true:** `python3 _tools/set_status.py <run folder> "<item title>" ok|warn|wip "<note>"` after each verification, and a dated line in `PROGRESS.md`.
5. **Carrying on through the night.** Agent completions wake the main thread, which is the main way the run continues. The 30-minute pace timer in "Budget and models" is the backstop: when it wakes the main thread, read `PROGRESS.md` and relaunch anything that died. In weekly-only mode no limit resets during a run, so the only other timers are the two for R. In 5-hour mode, also start one background timer for each 5-hour reset that comes before the weekly reset, set a few minutes after it, in the same form as the reset timers in "Budget and models"; when one wakes the main thread, read `PROGRESS.md`, relaunch anything that died at the limit, and start agents at the new window's line. Nothing is set for after the weekly reset. Do not use scheduled check-ins for this: they failed to fire on both of the first two runs, and the timers fired every time. If an agent died, its folder has no `README.md`; relaunch it from its brief with "continue from the files already there", on the mid-size model if it died at the top model's limit, and after the window resets if it died at the 5-hour limit.
6. **Maintenance, with all the budget that is left.** When every item is built and the run is behind the pace line, or once every item is verified, follow "Maintenance with what is left" and keep going down its list until a stop is reached. Do not end the run early because the maintenance skills have finished, and do not run past the weekly reset. Running out of changed assets does not end it either: the second pass goes on to the unchanged ones (see "Maintenance with what is left").
7. **Do not start what cannot finish.** From 60 minutes before the weekly reset, or once the weekly limit reaches 95%, start no new agent that may edit anything, and verify and write up. Read-only agents keep starting at the pace until the limit is used or until 10 minutes before the weekly reset; their findings go to `maintenance/all-findings.md`, and the report says where to find what came in after it was written. The user's wake time plays no part in this (see "Budget and models").

## Morning hand-off

Do it at whichever of these comes first: the weekly limit reaches 95%, 45 minutes before the weekly reset, or, in 5-hour mode, the last 5-hour window before the reset reaching about 90% (see "Pace to a line" in "Budget and models"). The user's wake time does not move it. Neither does finishing every changed asset: until one of these is reached, maintenance goes on (see "Maintenance with what is left"). The only earlier hand-offs are the ones "Budget and models" names: the main thread's context passing about 80%, and the lower line of a `light` or `stop at N%` run. In this order:

- Bring `index.html` up to date: every item `ok`, `warn` with the caveat, or `wip` with how far it got. Rewrite its rules line (the line under the heading, which says nothing changed anywhere else) from `maintenance/before/` and the ledgers, so it names what did change outside the run folder. On one run the line was false once maintenance had fixed a file and merged the ledger.
- If the run started `caffeinate`, in preflight or for a stretch with no agent running, stop it.
- Check for leftover processes with `ps -axo pid,ppid,pcpu,etime,command | awk '$2 == 1 && $3 > 20'`. A process whose working folder (`lsof -a -p <pid> -d cwd`) is in the run folder or an agent's scratchpad belongs to the run. That line lists only busy processes, so also run `ps -axo pid,ppid,pcpu,etime,command | awk '$2 == 1' | grep -E -- '--headless|/scratchpad/|<SURPRISES>/'` for idle ones: on one run a headless Chrome and a node server sat idle past the check, and on another a headless Chrome ran parentless for about 30 minutes before another agent reported it. Stop each one the run left behind, with its children, and say in the morning message what was stopped. Rule 13 in `reference/agent-rules.md` has the background: on the first run, workers left by a stopped script used a CPU core each for almost six days.
- Write `RECORD.md` at the top of the run folder, following `reference/record-template.md`: the run's facts, then one section per item with what it is, where it was delivered, the state it was delivered in, where it is now, and "not yet reviewed" for the user's reaction. This is the lasting record of the session. It stays in the run folder whatever happens to the items later.
- Add the run to `<SURPRISES>/ledger.md`: the run's folder name, then one line per item (title, a phrase on what it is, "not yet reviewed"). The ledger is the short list the next run reads first; the detail lives in `RECORD.md`. The ledger, the maintenance ledger (`maintenance-ledger.md` in the same folder) and the improvement log are the only things this skill writes outside the run folder apart from maintenance fixes and the run's to-do; what maintenance changed is listed in `maintenance/README.md` and under "Maintenance" in `RECORD.md`.
- If the Setup section names a list for the run to-do, create one to-do for the run there, after the morning page is final. Title: the session's title (read it with `mcp__ccd_session_mgmt__get_session` and `session_id: "self"`; it is `🎁 YYYY.MM.DD surprise` from preflight step 8, and that is the fallback if the title cannot be read). Due: today. Checklist: one item per card on the morning page, the maintenance report first and then the items in the page's order, each written as the card's title, a colon, and its one-line description with the subfolder in parentheses, such as `A reading list for the trip (reading-list/): ten short books for next week's flights, with where to borrow each one.` Notes: the morning page's full local address, the `file://` URL of the run folder's `index.html` with each space written as `%20` (build it with Python's `pathlib.Path(...).as_uri()`), then a blank line and `From the Claude Code session titled "<the session's title>".`, so the to-do leads back to the session, and nothing else. This is the only thing a run writes in the task manager: never edit, complete or move another to-do. Read the to-do back and confirm its title, list, notes and checklist before the morning message, and say in that message that it was added. If the read-back does not show it, never create it a second time: wait about three minutes, read again, and only then say whether it is there. On one run the task manager reported the to-do created, three different reads did not show it for at least three minutes, and the morning message wrongly called it missing. The morning page keeps its own order.
- Open `index.html` for the user, then one short chat message: what is ready, caveats that change what they should do, anything that failed or was skipped, what was not verified, which item replaces a file they already have, and which lines of a data-built page will age first. No claim that was not checked.

## After the run: reviews, updates and moves

**Look before asking, and advise instead of handing the user decisions.** When a review turns up an open question, check their mail, calendar, records and chat archives first, and ask only what no source can answer. Where a choice is a matter of judgment, make the recommendation, apply it, and say what was done so they can reverse it. Do not give them a list of decisions to make. Right before an item or finding reaches the user, reread its source (the page, email thread or to-do it came from) for what it requires now and whether they have already acted on it: on one review an item asked for a step the source page did not require, and two items had gone stale because the user had already acted on them.

The user goes through the items afterwards, one at a time, in this session or a later one. They may ask for an item to be changed, moved to its real home (a prototype into a site repo, a brief into the folder it belongs with), or deleted. The overnight rules about not moving or deleting cover the unattended run; once the user is directing the work, do what they ask, and keep the record true in the same turn:

- **A reaction:** write it in that item's reaction line in `RECORD.md`, in their words, with the date. Put the matching keyword in the ledger (kept, used, liked, indifferent, do not repeat). Anything they never want again also goes in the ledger's "Do not repeat" list, and any idea they mention goes in its idea bank.
- **An update:** add a dated line under "Since then" saying what changed and why. Leave "Delivered" and "State when delivered" as written; they record what the user woke up to.
- **A move:** move it, then set "Where it is now" to the full new path, add a dated "Since then" line, fix the item's link in the run's `index.html`, and sweep for other references to the old path.
- **A deletion:** at the user's request only, and to the Trash. Set "Where it is now" to "deleted" with the date, and say why under "Since then".
- **A move of the whole run folder:** update the "This folder" line, and the folder name in the ledger if it changed.
- **Processing maintenance findings: one list, given once, at the user's pace.** When the user asks for help processing a run's maintenance items, say nothing new while agents work: at most one short line per agent that finishes, and never something that needs the user in that line. Keep every item that needs them (a decision, a sign-in, a fact only they know, a step to activate a fix) in one list file as the work goes, so nothing is dropped. When the work is done, send one message: a sentence or two on what was done, then the first item from the list with a recommendation and a yes or no, and go through the rest one at a time, items with a date first. Ask for their decisions in that pass, not while agents run. Reporting each agent's result as it finished, with items that needed the user spread across many messages, proved too much to take in at once.
- **A maintenance finding the user decides:** offer the findings one at a time, each with a recommended action and a yes or no, and never as a list to work through (on the second run's review the user closed nine of ten this way in one sitting). If they approve it, make the change and take it out of "Open" in `maintenance-ledger.md`. If they decline it, move it to "Declined" there with their reason, so no later run raises it. If they undo a fix the run applied, record that under "Declined" too.
- **A pull request on someone else's project:** before opening one, read the user's last pull request there and follow its form. One went out without an AI disclosure that project had asked for in an earlier thread, and had to be edited.
- **"Keep going"** after a morning hand-off: resume "Maintenance with what is left" where `maintenance/README.md` says it stopped, under the same rules and stops, then bring the report and `RECORD.md` up to date. If the weekly limit has reset since the hand-off, say that carrying on would spend the new week's budget and wait for the user's answer.

A `CLAUDE.md` in `<SURPRISES>` can tell any session opened in that folder to do the same.

## Files

| What | Where |
|---|---|
| Rules every agent reads | `reference/agent-rules.md` (copied to the run folder as `RULES.md`) |
| Data sources and how to read each | `reference/data-sources.md` |
| Maintenance: order of work, checks, the safe-fix rule, report format | `reference/maintenance.md` (copied to the run folder as `MAINTENANCE.md`) |
| The brief every read-only review agent reads: what it may write, patch tests on copies only, the do-not-open list | `reference/read-only-review.md` (copied to the run folder as `_briefs/read-only-review.md`) |
| What maintenance has checked, and its open and declined findings | `<SURPRISES>/maintenance-ledger.md` |
| Headless Chrome driver, style check, index status setter, index template | `scripts/` |
| The record of one run: every item, where it is now, what changed, the user's reaction | `RECORD.md` in that run's folder (format in `reference/record-template.md`) |
| The short list across all runs: one line per item, reactions, do-not-repeat list, idea bank | `<SURPRISES>/ledger.md` |
| Friction and improvement log | `improvement-log.md` in this folder |
| Each run | `<SURPRISES>/YYYY.MM.DD <short name>/` |

## Reflect and improve (SUGGEST ONLY)

Last step of every run, after the morning message. On a night that ends at the weekly reset it is done before the reset, as part of the hand-off. It also runs when a run fails, stalls or is cut short; those runs matter most.

**This skill never edits itself.** It does not change its own `SKILL.md`, its rules, its budget thresholds, its model table, its reference files or its scripts. It writes suggestions to a log that the user reviews.

**Log:** `improvement-log.md` in this skill's folder. Newest entries on top. It lives in the skill's folder because every run writes to a different folder. If the log doesn't exist, create it with a short header that says new entries go at the top, defines the statuses APPLIED, RESOLVED, DECLINED and DEFERRED (a closed item is not proposed again), and says that a review moves closed items to an archive file once the log is over about 100 KB.

The log is about the skill. What the user thought of each surprise goes in that run's `RECORD.md` and the ledger, not here.

### Every run: friction note

Add a dated entry of one to three lines on what went wrong or wasted effort. Things worth catching in this skill:

- Power and sleep: whether the computer stayed awake all night, the battery level at the start and end, how long the run was actually working.
- Limits: the mode (5-hour or weekly-only), each limit's percent at the start and end, how many points an hour the weekly limit moved and with how many agents on which models, in 5-hour mode how many points of the weekly limit a full 5-hour window moved, which limit was hit first, whether any agent died at a limit, and whether the thresholds above stopped work too early or too late.
- Model choices: an item that needed a stronger model than it got, or top-model budget spent on work a smaller model would have done as well.
- Continuation: whether the timers fired, whether anything that died was relaunched, and in 5-hour mode how the run resumed after each reset.
- Preflight: a source that prompted or hung overnight even though preflight passed, or a check the user had to be asked about that could have been read.
- Sources: one that was empty, stale, unreadable, or richer than expected.
- Verification: errors the second pass caught, and errors the user found that it missed.
- Rules: anything that came close to a rule in "Rules for the whole run", and any rule that blocked something the user would have wanted.
- The mix: too many items, too few, items that overlapped something the user already has.
- Maintenance: how far down the list the night got, what the second pass restored, any fix the user undid, and whether the report was short enough for them to read.
- The weekly reset: whether the timers fired, when the last agent stopped, and whether anything was spent after the reset.
- An agent blocked from writing a file, and anything left for the main thread to save.

"No notable friction" is a valid entry.

### Synthesis

This skill is invoked by hand and runs irregularly, so a fixed weekly synthesis does not fit. At the start of this step, check the log and synthesize when either there are 3 or more friction notes since the last synthesis, or the last synthesis is more than 60 days old and at least one new note exists.

When it triggers, read the notes since the last synthesis and the ledger's reactions, look for recurring patterns, and add a dated `## Synthesis` entry with a short prioritized list of concrete proposed refinements. Tag each `STATUS: AWAITING REVIEW`. Do not apply any of them.
