# reflect-and-improve

A Claude Code skill that gives your other skills and scheduled tasks a suggest-only self-improvement loop, and keeps those loops in step with one set of rules.

- **`/reflect-and-improve add <name>`** adds the loop to a skill or task. From then on, every run ends by writing a one to three line friction note to that skill's own `improvement-log.md`, and now and then the notes are turned into concrete proposals, tagged `STATUS: AWAITING REVIEW`. The skill never edits itself. You decide the proposals, which is what [`/improvement-log-review`](../improvement-log-review/) is for.
- **`/reflect-and-improve check`** reads every loop you have and lists the ones that are behind the rules in `spec.md`, plus any log that has gone quiet. Each skill carries its own copy of the loop, tailored to it, so the copies fall behind when you change a rule. The check is how you find them. It changes nothing until you say which to bring up to date.

The idea comes from Tom Johnson of the [I'd Rather Be Writing](https://idratherbewriting.com/) blog and podcast. The background, and what took longest to get right (where the log lives), is in the "Make Your Skills Self-Improving" tip of [Claude Workflow Tips](https://chadtimbl.in/writings/claude-workflow-tips.html#self-improving-skills).

## Install

Copy this folder to `~/.claude/skills/reflect-and-improve/` and start a new Claude Code session. It needs Python 3 and nothing else.

Only you can start it: `disable-model-invocation: true` in `SKILL.md` keeps Claude from adding a loop to a skill on its own. Remove that line if you want Claude to run it when you ask in words.

## Settings you can change

`spec.md` opens with the parameters and their defaults: suggest-only, a friction note on every run, a weekly synthesis on Sundays. Name another value when you run `add`, or edit the defaults there. Rule F lists the adaptations that have worked, such as a skill run by hand synthesizing after five notes instead of weekly.

## What the check reads

- Every `SKILL.md` in `~/.claude/skills/` and `~/.claude/scheduled-tasks/`.
- Any rule file you list in `extra-rule-files.txt`, one full path per line, such as a project's own skill.
- Each loop's log, for its header and the date of its newest note.
- On a Mac, the Claude desktop app's record of when each scheduled task last ran, to tell whether a task has run since its newest note. Elsewhere that part is skipped.

It matches wording, and loops are worded differently on purpose, so what it prints are leads. The skill has Claude read each flagged loop before reporting it.

## What is in the folder

| File | What it is |
|---|---|
| `SKILL.md` | The skill: the steps for `add` and `check`. |
| `spec.md` | The loop's rules. Readable on its own, and it also works pasted into a conversation where you are building a skill. |
| `scripts/check_loops.py` | Finds the loops and looks for each fixed rule. Reads and prints only. |
| `extra-rule-files.txt` | Rule files outside the two `~/.claude` folders that the check should read. |
| `known-exceptions.txt` | Loops that leave a rule out on purpose, so the check stops raising them. |

No warranty. Its author uses it across all of their own skills and scheduled tasks.
