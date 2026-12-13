# improvement-log-review

The review half of a pattern for skills that get better with use.

1. [`reflect-and-improve`](../reflect-and-improve/) adds a suggest-only "Reflect & improve" step to a skill or scheduled task: every run, the skill writes a short friction note to its own `improvement-log.md`, and now and then it proposes concrete changes, tagged `STATUS: AWAITING REVIEW`. It never edits itself.
2. **`/improvement-log-review`**, this skill, reviews those logs: it finds every log, decides each open proposal (apply, decline, defer, or ask you), makes the changes it recommends, marks each item's status in the log, and reports.

The background is in the "Make Your Skills Self-Improving" tip of [Claude Workflow Tips](https://chadtimbl.in/writings/claude-workflow-tips.html#self-improving-skills).

## Install

1. Copy the `improvement-log-review` folder to `~/.claude/skills/improvement-log-review/`.
2. To add the loop to your skills, install [`reflect-and-improve`](../reflect-and-improve/) too. With it installed, each review also checks the loops it reviews against the loop's rules.
3. If your skills or tasks live somewhere other than `~/.claude/skills/` and `~/.claude/scheduled-tasks/`, add those places to step 1 of `SKILL.md`.

By default the review applies and declines items as it recommends, without asking item by item, and stops to ask you only about things like sending messages, changing a task's schedule, loosening a guardrail or reversing your own decisions. To approve every item yourself, change the "Default" line near the top of `SKILL.md`.

## Run it

`/improvement-log-review` reviews every log. Add "skills" or "tasks" for one kind, or names to review only those (`/improvement-log-review app-audit`). Saying "review the app-audit improvement log" works too.

## What is in the folder

| File | What it is |
|---|---|
| `SKILL.md` | The review skill. |
| `reflect-and-improve-prompt.md` | A pointer to the `reflect-and-improve` skill, where the loop's rules now live. |

No warranty. Its author runs it every week or two across all of their skills and scheduled tasks.
