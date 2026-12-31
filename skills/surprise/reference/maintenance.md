# Maintenance: what to check, what may be fixed, when to stop

The main thread reads this before maintenance starts and copies it into the run folder as `MAINTENANCE.md`. Every maintenance agent reads it after `RULES.md`.

Maintenance keeps finding work until the budget is used. It works down the list below and stops only at a stop in "When it stops". Nothing is spent after the weekly limit resets.

To make maintenance report-only, write that here, and treat every "apply" below as "report".

## What the user most wants from maintenance

Write here, in the user's own words, what they most want maintenance to find. The two items below are what this skill's author asked for.

- **Errors and inaccuracies.** Check the user's own files, records and data as well as the assets in the list below, comparing them read-only with their sources, such as a budgeting app's accounts against the bank's own figures. Put what is wrong at the top of "Waiting for you" in the report. Apply the fix if the safe-fix rule allows it; otherwise give the exact fix so the user can say yes.
- **Notable improvements.** Propose a change to a process, file, doc, app, skill or scheduled task when it would clearly benefit the user, and say what gets better for them. Leave out trivial ones. A proposal goes in the report with its exact text or a patch and is implemented after their yes, unless the safe-fix rule allows it overnight.

Everything else in this file still applies, including what is left out of every step.

## The order of work

The list order is the priority when budget is short. One agent per asset or per batch of small assets, never two on the same asset. Give an agent three to five small assets at a time (skills, tasks, CLAUDE.md files), with one report section for each, so that fewer notifications reach the main thread; an app, a site or an MCP server keeps an agent of its own (on one run the main thread's context, not the weekly limit, ended the night). In steps 3 to 7 the batches are handed out through the queue in "The batch queue" below, where an EDIT worker does up to three batches in a row and a READ-ONLY worker keeps claiming until its deadline. How many run at once is set by the pace rule in "Budget and models" in `SKILL.md`: at most four agents that may edit at a time, and as many read-only agents as the pace needs. The mid-size model for audits, the small model for bulk extraction that a script or a second agent verifies, a script for anything computable. Read usage before starting each agent.

1. **The maintenance skills named in the Setup section of `SKILL.md`,** as written. A log or file whose own rules keep a change for a session with the user present is left as it is: overnight the skill records its recommended answer and changes nothing, and that is not a failure.
2. **Whatever those skills skipped as unchanged:** run them again, naming what was skipped.
3. **CLAUDE.md files:** `~/.claude/CLAUDE.md`, any rules files it points to, and each project's CLAUDE.md.
4. **Skills:** each folder in `~/.claude/skills`.
5. **Scheduled tasks:** each one the user has set up (in the Claude desktop app, each folder in `~/.claude/scheduled-tasks`).
6. **Websites and apps:** each git repo under `<WEBSITES>` and `<APPS>` that no skill in step 1 already covers.
7. **Connected MCP servers:** one read-only call on each.
8. **The second pass** (below), repeated until a stop.

Step 1 follows those skills' own rules. Steps 2 to 8 follow this file. "CLAUDE.md files: extra care" below applies in every step, step 1 included. Within steps 3 to 6, take the asset checked longest ago first, going by the maintenance ledger.

**A maintenance skill that ran in the last 24 hours is not run again.** Preflight records when each one last ran. Skip that skill in step 1 and in step 2, since what it skipped as unchanged has not changed in a day either; steps 3 to 7 keep the ledger's rule below of skipping an unchanged asset. On one run the user had run them an hour earlier, the run before had checked nearly every other asset the evening before, and the night went straight to the second pass.

**Left out of every step:** another person's health, and the folder holding their health records never opened; the off-limits paths from the Setup section; any folder the user has marked as archived or obsolete; `node_modules`, `venv`, build output and vendored code; this skill's own folder (a problem found in the surprise skill is a friction note in its improvement log). Also, in every run: the user's work skills, tasks, repos, drives and exported work chats. Work is out of scope and no option turns it on. Never run a maintenance skill that covers work.

**Projects on hold are skipped in every step.** A folder whose CLAUDE.md says it is on hold gets no review, finding, patch or proposal. Don't open it beyond reading that line.

**A credentials check is scoped before it starts.** It covers only the assets in the list above (the apps, skills, tasks, CLAUDE.md files and site repos), and its brief names them. It reports a location and a kind, never a value, and it compares no values. It does not read the user's personal records, session transcripts or chat exports. Before reporting a credential, read the file's own notes: one marked as kept on purpose, such as a demo password, is not a finding. On the second run a sweep was first briefed across the user's whole cloud drive, Documents, Desktop and Downloads, and it reported credentials they did not want raised.

## The batch queue (steps 3 to 7)

Work in steps 3 to 7 is handed out through a queue, so that one agent does several batches and fewer final messages reach the main thread. On the run that introduced it, the main thread's context was rising about a point with each notification; with the queue, notifications fell to roughly a third, and the hand-off came at 54% of its context after about 120 agents. Step 1 is not queued: each maintenance skill keeps its own agent.

**A foreman agent runs the queue (the standard way).** The main thread starts one foreman on the top model with `_briefs/foreman.md` and does not start the planner or the workers itself; the foreman plays the main thread's part in everything this section says. On one run a foreman ran 159 batches with about 45 agents and sent the main thread a handful of messages, and on another the main thread was at 58% of its context at the hand-off. The foreman's brief names the files to read first, the steps skipped and the steps that have their own agent, the pace line and the limits from "Budget and models" in `SKILL.md`, the clock times for the last editing worker, the report, the one ledger merge and the stop, and when to message the main thread: once the report is written, when a rule was broken, or when something needs the user. In 5-hour mode the three-agents-at-a-time rule holds from the foreman's first wave: on one run eight workers in the first 20 minutes used 38% of the window, and the foreman then paused four times. The foreman writes `_briefs/maint-batches.md` and `_briefs/maintenance.md` itself and keeps `maintenance/foreman-log.md` (time, window, weekly and top-model percent, agents running). Two controls stay with the main thread. A `maintenance/STOP` file stops the foreman and every worker at once, because a message to the foreman can take up to 40 minutes to arrive. A watchdog timer reads the foreman's log, `maintenance/queue-log.md`, `maintenance/all-findings.md` and the claims folder: the foreman's log alone is written too seldom, and watching only it fired the watchdog for nothing on one run.

**The main thread sets it up:**

- A planner agent (the mid-size model, read-only apart from the files it writes) reads this file and the maintenance ledger and writes `_briefs/maint-batches.md`: one line per batch with an id (`M01`, `M02` and so on), the step, the assets by full path, whether each changed since its last check, and `may edit` or `read-only`. It also writes `_briefs/maintenance.md`, the run's own notes: the date, the steps skipped, the deadline, and where reports and findings go.
- Each worker is started as an EDIT worker or a READ-ONLY worker, with a prompt of a few lines: which kind it is, the files to read once (`RULES.md`, `MAINTENANCE.md`, `_briefs/read-only-review.md`, `_briefs/maintenance.md`, `_briefs/maint-batches.md`), and the batch ids it may claim, in order. A READ-ONLY worker is given every read-only id instead and rereads `_briefs/maint-batches.md` before each claim, since later rounds add to it. At most four EDIT workers run at a time; READ-ONLY workers are started at the pace the line needs.
- Start the planner for the next round when about ten batches are left unclaimed, not when the queue is empty. On the first run with the queue, rounds planned only once the queue was empty took about 12 minutes each to be ready, and the pace ran thin for a few minutes every time.
- Size each batch for about 20 to 30 minutes of work, in the late rounds too, including any round the main thread writes itself once the planners have run out of ranked work. A batch that is done in 5 to 10 minutes costs little, so the same number of workers spends less: on one run two to four workers on short batches moved the weekly limit about 2 to 4 points an hour from 2:30am, and the run handed off at 93%. Write the expected minutes on each batch's line and size by them, not by the number of assets: on two runs, first-round batches sized by asset count took 2 to 5 minutes.

**Each worker, in a loop:**

1. Check `date`. Past the deadline in `_briefs/maintenance.md`, stop. Stop too when `maintenance/STOP` exists.
2. Claim the next id on its list: `mkdir "<run folder>/maintenance/claims/<ID>" 2>/dev/null && echo claimed`. Only a `mkdir` that prints "claimed" gives the worker that batch. If it prints nothing, another worker has it: go to the next id. Skip any id that already has a report in `maintenance/`. Before these two rules were in the brief, two batches were each done twice.
3. Do the batch as its line in `_briefs/maint-batches.md` says, as if its prompt had named it, with the batch id as the step name for its files: the report goes in `maintenance/<ID>-report.md` and each finding is appended to `maintenance/all-findings.md`. An EDIT worker follows rule 0 of `RULES.md`, the safe-fix rule and "CLAUDE.md files: extra care"; a READ-ONLY worker changes no file of the user's.
4. Append one line to `maintenance/queue-log.md` with `>>`: the time, its name, the batch id, the finding counts, and the files changed.
5. An EDIT worker stops after three batches, or when no id on its list is left. A READ-ONLY worker keeps claiming until the deadline in `_briefs/maintenance.md`, or until no read-only id is left unclaimed: on several runs batches and single-topic reviews finished in 2 to 10 minutes, and the main thread spent the night starting replacements, about 100 on one night. Its final message, once, is under 60 words: the batches it did, findings by seriousness, and every file changed outside the run folder.

## CLAUDE.md files: extra care (every step)

A CLAUDE.md holds the instructions for a project, or for every project. This section covers `~/.claude/CLAUDE.md`, any rules files it points to, and every project's CLAUDE.md. It also binds the maintenance skills in step 1 for the length of the run: say so in those agents' briefs.

**The only edit allowed is replacing a stale path, filename, command name or count with the correct one,** and only when all of these hold:

- A command shows the old value is wrong (the path does not exist, the script is gone, the count differs) and shows the new value is right.
- Only one correct value is possible. For a path, exactly one file on the computer can be the intended target.
- The edit replaces that value and nothing else. No word around it changes.
- The value does not set what a session does. A threshold, limit, schedule, date, model name or person's name is a rule, even when it reads like a fact.
- The original is copied to `maintenance/before/` first. If the file is not in git, that copy is its only undo.

**Everything else is suggest-only:** a rule added, changed, reworded, moved or removed; a dead reference with no single replacement; a contradiction between rules; text that looks outdated or redundant; a missing rule. Report it with the exact text proposed. For an addition, also give the number of words it adds and the file's current size, shortest wording first.

**Each edit is reported by itself,** first under "Changed" in the report: the file, the line number, the old value and the new one. Before the hand-off, an agent that has not read the first agent's notes rechecks every one against the conditions above and restores the original where any of them fails.

## The safe-fix rule (steps 2 to 8)

**Apply a fix only when one of these is true:**

1. **It corrects a fact in a doc and changes nothing about what runs or what a session is told to do.** A stale path where exactly one file on the computer can be the intended target (search by filename; on a Mac, `mdfind -name`, plus `find` in any cloud-synced folder, which Spotlight may barely index), a wrong filename, count or command name, a dead reference, a comment, a line added to `.gitignore`.
2. **It is a bug fix that is proved.** All of these hold: the file is in git and had no uncommitted changes when the agent started; a command shows the failure before the edit; the same command passes after it; the edit is the smallest one that does that; the project's own tests and checks still pass.

**Everything else is a finding, never applied.** It goes in the report with a proposed fix or a patch file. That includes:

- a change to a rule, step, threshold, trigger, description or instruction in a `SKILL.md`, a scheduled task's prompt or a CLAUDE.md, and the removal of anything from one;
- the user's own prose: site pages, articles, notes. A typo there is a finding;
- anything that optimizes, refactors, restyles, rewords or reorganizes something that works;
- any dependency change, and any deletion, move or rename;
- settings and registry files: `settings.json`, the desktop app's config files, launch agents, shell environment files;
- a file that had uncommitted changes of the user's when the agent started;
- anything the project's own CLAUDE.md forbids. Read it first; it outranks this file wherever it is stricter.

If it is unclear whether a fix is safe, it is not. Report it.

**Before the first edit to any file,** copy the original to `maintenance/before/<its full path>` in the run folder, so every change has an undo whether or not the file is in git. Make the smallest edit, in the voice of the file. The house style applies to new text unless the project's CLAUDE.md sets its own.

**Never, during maintenance:**

- commit, push, pull, merge, stash or deploy (a push may deploy a site or an app). The one exception is a push that a maintenance skill in step 1 makes under its own rules;
- install, upgrade or remove anything;
- start, create, enable, disable, update or delete a scheduled task, or invoke a skill to test it. Many of them send email or write to the user's accounts;
- run a project's session-start steps (pull, install, dev server) or its main action;
- run a build or check that leaves anything behind. Compare `git status --short` before and after; if it differs, say so in the report;
- run one of the user's scripts to see its usage, run a backup tool such as `tmutil`, or build with a tool that keeps a cache under the home folder, such as `swift build`, even on a copy (rules 21 and 22 of `RULES.md`);
- anything in "Rules for the whole run" in `SKILL.md` that maintenance is not excepted from: no deleting, no sending, no off-limits paths, no secrets printed, no visible browser or computer-use, nothing that can raise a permission prompt.

## What to check

**CLAUDE.md files (step 3).** Verify each checkable claim against the project: paths, file listings, commands, script names, counts. Look for rules that contradict each other or another CLAUDE.md that applies to the same sessions. If the `claude-md-audit` skill from this library is installed, use its audit steps to find problems, and skip its confirmation, commit and reflect steps. Decide what may be edited by "CLAUDE.md files: extra care" above, not by that skill's fixing rules. Find the project files with a search that reaches cloud-synced folders: on a Mac, Spotlight indexes few files in a synced drive, so run `find` there too, pruning `node_modules`, `.git` and virtual environments (on one run Spotlight found 3 there and `find` 35).

**Skills (step 4) and scheduled tasks (step 5).** Read-only unless the safe-fix rule allows the edit:

- every path named in `SKILL.md`, its reference files and its scripts resolves, apart from the off-limits paths in rule 5 of `RULES.md`, which are never checked;
- every tool, skill, MCP tool and connector it names exists in this session;
- its scripts pass a syntax check (`bash -n`, `node --check`, `python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())"`);
- the frontmatter parses and `name` matches the folder;
- `SKILL.md`, its reference files and `~/.claude/CLAUDE.md` do not contradict each other;
- no step has stopped being possible as written.

For a scheduled task, also read its recent runs with the app's read-only tools (list tasks, list runs) and no other scheduled-task tool. Report a task whose latest runs failed or that missed its schedule. A paused task is checked and reported as paused.

**Websites and apps (step 6).** Read the repo's CLAUDE.md first. Then:

- git state: uncommitted work, unpushed commits, `.gitignore` gaps;
- links and image references in the source resolve to files in the repo;
- the checks its CLAUDE.md or README names, where they leave nothing behind;
- `npm audit --omit=dev` where there is a lock file;
- for a website, the live site, read-only, with curl and `_tools/cdp.mjs`: pages load, no console errors, no broken internal links, laptop and phone widths. A password-protected site is checked only as far as its password page. Confirm every negative finding a second way before reporting it.

**Connected MCP servers (step 7).** One cheap read-only call on each server in the session. Report any that fails or is missing. Their config files hold secrets and are read-only.

## The second pass (step 8)

When steps 1 to 7 are done and budget is left:

1. An agent that has not read the first agents' notes rechecks every change the night made against the safe-fix rule. A change that fails it is restored from `maintenance/before/` and reported.
2. Turn the highest-ranked open findings into patch files in `maintenance/patches/`, each with the command that shows the problem and its output after the patch is applied to a copy.
3. Review each asset once in more depth, read-only, the one reviewed longest ago first: bugs, speed, accessibility, security, wording that no longer matches what the thing does, and notable improvements. This covers the assets the first pass skipped as unchanged, which is what keeps maintenance going once the changed ones are done. Findings and patches only. Every agent doing this reads `_briefs/read-only-review.md` first.
4. **Verify before reporting.** Independent verifiers, which have not read the reviewers' notes, try to disprove every serious finding from primary evidence. A finding that does not hold is corrected or dropped before the report is written. On the second run, 200 were re-checked: none wrong, 5 overstated. A finding that calls something broken is reproduced from the thing itself when a read-only check can do it (run the failing command, load the page on the local stack), not reasoned from the code; "probably broken" is not a finding. One such finding on the second run could have been reproduced overnight and was not. Every finding about the user's money gets this second check, whatever its size, and before one is raised, search the user's records for a decision already made about it (the skill's own log or state, a note in the file, recent sessions). On one run a verifier overturned an account projection that was built on a stale amount and that the user had settled days earlier.
5. **Review every patch that changes behavior.** A second agent reads each one against the code and applies it to a copy. A patch that is not sound is revised or withdrawn. On the second run, 117 were reviewed and 6 revised.
6. **Write `maintenance/only-you-can-check.md`:** one page of what only the user can check, such as anything on a phone, anything to listen to, and anything behind a sign-in.

Steps 3 to 6 are the only maintenance work allowed after the hand-off. Each agent doing them adds its findings to `maintenance/all-findings.md` as it finds them, so that being cut off loses nothing.

**Look for what affects the user now or later, not for errors in old records.** Going through one run's findings, the user turned down deleting old accounts, amending filed tax returns and correcting the start month of a job held years ago. A mistake in a closed record is a finding only when it changes something still ahead of them.

**Do not pile up findings.** The second run produced 580 findings and 168 patches, and the user, going through them, felt overwhelmed by the detail. Once every asset has had one deep review in this run, start no second round of reviews while any of the following is left, in this order: steps 4 and 5 for everything found so far; re-checking the open findings already in the maintenance ledger from earlier runs, and marking the ones that are no longer true; reviews of code no agent has read yet. Only when all of that is done does a second round of step 3 start. Stop only at a stop below.

## When it stops

The exact lines and times are in "Budget and models" in `SKILL.md`. In short, whichever comes first:

- **The weekly limit is used.** At 95%, start no new agent that may edit; every edit, this report and the hand-off are finished by 97%; read-only review runs on to 100%.
- **The weekly reset is near.** No new editing agent in the last 60 minutes before it, hand-off at 45 minutes before, every agent stopped at 10 minutes before. Nothing is spent after the reset.
- **A `stop by <time>` in the invocation.** That time takes the reset's place: the same lines, worked back from it.
- **In 5-hour mode, the last 5-hour window before the reset nears its end.** The hand-off comes at about 90% of that window; read-only review may go on afterwards. Any earlier window only pauses new work until it resets (see "Pace to a line" in `SKILL.md`).

The user's wake time is not a stop.

Running out of changed assets is not a stop either. When every asset that changed since its last check has been covered, the second pass keeps reviewing the unchanged ones, the one checked longest ago first, until one of the stops above. On one run the night ended at 1:45am for this reason, with two and a half hours and part of the budget unused. A run is meant to use what is left before the weekly limit resets.

## The maintenance ledger

`<SURPRISES>/maintenance-ledger.md` covers steps 3 to 8. What the maintenance skills in step 1 track stays in their own records. Create the file on the first run if it is not there.

- Read it before step 3. A finding under "Declined" is never raised or applied again. A finding under "Open" is not reported as new.
- In the first pass, skip an asset that has not changed since its "Last checked" line (same git commit, or no file newer than that date) and has no open findings.
- After each asset, update its section: the date, the commit or newest file date, what was applied, and what is open.
- Agents write those updates in their own reports, and they go into the ledger in one merge, once the last editing agent has finished, not report by report: on one run, late reports needed six merges in under an hour. Read-only reports that arrive after that pass stay in `maintenance/all-findings.md`. The next run, before step 3, reads the previous run's `all-findings.md` and merges what the ledger does not hold yet.
- Make the merge at the hand-off, not before it, so that it holds every batch finished by then: on one run it was made 45 minutes before the hand-off with a round still running, and that round's 17 ledger lines were left out.

One section per asset, in this format:

```
## <kind>: <name or path>

- **Last checked:** <date>, <git commit or newest file date>
- **Applied:** <date>: <file>: <what changed>
- **Open:** <date>: <finding>. Proposed fix: <one sentence or a patch path>
- **Declined:** <date>: <finding>. <the user's reason, in their words>
```

`<kind>` is one of: CLAUDE.md, skill, scheduled task, website, app, MCP server.

## The report

`maintenance/README.md` in the run folder. Keep it to one screen:

- **Changed:** every file changed outside the run folder, one line each: the path, what changed, which step, and that the original is in `maintenance/before/`. CLAUDE.md edits come first, each with its line number, old value and new value.
- **Waiting for you:** at most ten findings, the ones most worth the user's time first, one line each with the proposed fix or the patch file.
- **Checked and clean:** one line per step with counts.
- **Not checked, and why.**
- **Where it stopped:** the step, the time, and the weekly percent used (and the 5-hour window's, in 5-hour mode).

One screen means about 500 words at most. Count them before the hand-off, and move what does not fit to `maintenance/all-findings.md`. One run's report came back at about 1,100 words; the two before it fit in about 500.

Every other finding goes in `maintenance/all-findings.md`, ranked, one line each.

Write the report at the hand-off, once the last batch that will finish before it has finished. A report written earlier is brought up to date then: "Where it stopped", and every finding from a batch that finished since, which gets the same verification (step 4 of the second pass) as the others. On one run the report was written 45 minutes before the hand-off, so its last line was out of date and one late finding was never verified.
