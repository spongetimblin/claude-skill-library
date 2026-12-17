---
name: reflect-and-improve
description: >-
  Add a suggest-only Reflect & Improve loop to a skill or scheduled task
  (/reflect-and-improve add <name>), or check every existing loop against the current
  rules and list the ones that are behind (/reflect-and-improve check). Only the user starts it.
disable-model-invocation: true
argument-hint: "add <skill or task> | check [names]"
---

# reflect-and-improve

The Reflect & Improve loop lets a skill or scheduled task get better from its own runs without ever changing itself: each run leaves a short friction note in a log, a synthesis now and then turns the notes into proposals, and the user decides them in a review (`/improvement-log-review`, in the same library). This skill puts the loop into a skill or task, and checks the loops already in place against the current rules.

## What is in a loop

- **Text tailored to the skill:** where its log lives, how often it synthesizes, what friction to watch for. It differs from skill to skill on purpose. Never judge it against another skill's.
- **Fixed rules, the same everywhere:** the skill never edits itself, the step is the last one and also runs when a run fails, closed items are not proposed again, and the rest of `spec.md`. Only these can be "behind".

## Files

- `spec.md` (this folder): the rules, and the authority when anything here differs from it. Its rule F lists the storage and cadence choices that have worked.
- `scripts/check_loops.py`: finds every loop, looks for each fixed rule, and reads each log for the date of its newest note. It reads and prints; it changes nothing.
- `extra-rule-files.txt`: rule files outside `~/.claude/skills` and `~/.claude/scheduled-tasks` that carry a loop.
- `known-exceptions.txt`: loops that leave a fixed rule out on purpose, with the reason. The script lists those rules as left out on purpose and does not raise them.

## Which mode

`add <name>` adds a loop. `check`, with or without names, checks. With no argument, check.

Adding a loop changes how a skill ends every run, so it happens only on the user's word. Typing `add` is that word. So is a yes when you asked, while building a skill or task, whether they want the loop.

## Add

1. **Find where the rules live.** Usually `~/.claude/skills/<name>/SKILL.md` or `~/.claude/scheduled-tasks/<name>/SKILL.md`. For a task whose `SKILL.md` only hands off to an instructions file or a skill, the loop goes in that file. If `python3 ~/.claude/skills/reflect-and-improve/scripts/check_loops.py --show <name>` prints a loop's text (`--file <path>` in place of the name for a rule file outside the two `~/.claude` folders), the target has one already: say so and check it instead.
2. **Read** `spec.md` in full, and the target's rule file and working files. The spec's defaults apply unless the user named other values.
3. **Look for what depends on the target** before the first edit: another skill or a scheduled task that runs it or reads its files. Check those still work afterwards.
4. **Write the loop as the spec says:** the section as the target's last step, tailored to it (rule D); the log with its header; the log named among the skill's working files (rule B); and a short mirror in the skill's README if it has one (rule E). Choose storage and cadence by rule F; ask first only when none of its adaptations fits.
   - Keep the section to about 300 to 450 words. The statuses and the archiving rule go in the log's header, and the section points to them.
   - For a skill that ends by replying in chat, the note is written just before the final reply, so the reply is still the last thing in the turn. One run is one invocation and its follow-ups, and it gets one note. A hand-run skill may say in one line of its reply that a synthesis added proposals; nothing about the log goes in an email or other message.
   - Date every entry as YYYY-MM-DD in its heading: the review and the check both read the dates.
5. **Make the log findable.** If the log sits outside the skill's or task's own folder, make sure the review looks there: if step 1 of `/improvement-log-review`'s `SKILL.md` would not find it, add the place to that step. A rule file outside the two `~/.claude` folders gets a line in `extra-rule-files.txt`.
6. **Run `python3 ~/.claude/skills/reflect-and-improve/scripts/check_loops.py <name>`** (`--file <path>` for a rule file outside the two `~/.claude` folders). It should find every rule. A new log has no notes yet, and the script does not call it quiet until the task next runs or, for a skill, for its first 30 days. A rule it misses is either missing or worded in a way the script does not know; fix whichever it is.
7. **Report:** show the section and the log header you added, say where the log lives and which storage and cadence you chose, and confirm nothing else in the skill changed beyond what step 4 lists.

## Check

1. **Run** `python3 ~/.claude/skills/reflect-and-improve/scripts/check_loops.py`, with names to check only those.
2. **Confirm every lead by reading.** The script matches wording, and loops are worded differently on purpose, so "a rule looks missing" is a lead. Print each flagged loop with `--show <name>` and decide:
   - *There, in other words.* Not behind, as long as the words name the case the rule is about: "Last step of every run, no exceptions" does not say what happens when a run fails, so report that one as implied, not stated. When the rule is plainly there, widen its pattern in `RULES` so the next check does not raise it, and say you did.
   - *Left out on purpose.* Some skills have a reason, such as an audit that logs only once it gets past its first step. Not behind; name it in the report, and add a line for it to `known-exceptions.txt` (name, rule, why) so the next check does not raise it. A loop set on purpose to another autonomy level or cadence (the spec's parameters) belongs here too.
   - *Missing.* Behind.
   - *`log-found`.* The script could not find the log from what the rule file says. Find it yourself and name the path. A loop that keeps its log inside its own rule file is behind: rule A asks for a separate file.

   **A quiet log is a lead as well.** A loop can carry every rule and still have stopped writing. For a scheduled task the script compares the desktop app's record of the last run with the newest note, so a run with no note means the loop did not fire: read the loop and the task's steps, and say what would stop it reaching the last step. For a skill, no note in 90 days usually means the skill is not being used: name it as one the user may want to retire. Never retire, pause or change one on your own.
3. **Report and change nothing.** Lead with the counts. Then one line per loop that is behind, with the rules it lacks; one line per quiet log, with what you found; one line for the rules left out on purpose; and one line on what the check does not cover: the loops it lists as kept elsewhere or as frozen copies (a log whose header says the loop moved), and any loop whose files are not on this computer. End by asking which to bring up to date.
4. **On the user's go-ahead,** take one loop at a time. Add the missing rule to that loop's own section, or to its log's header for a header rule, in that file's voice and as the smallest edit that carries the rule. Leave the tailored text alone. For the statuses and archiving paragraphs, use the wording in `spec.md` (rules C and G). Edit a scheduled task's `SKILL.md` directly; never start a run to test it. Then run the check again on the names you changed, and report.

The script does not look for the no-heads-up rule (a task's emails and other messages never mention its log). Read for it when you confirm a loop. A line at the end of a hand-run skill's chat reply that mentions its log is not a notification, so it is not a fault.

## When the spec changes

Change the rule in `spec.md`, keeping its number or letter. Add or adjust the rule's line in `RULES` in `check_loops.py`, then run a check to see which loops are now behind.
