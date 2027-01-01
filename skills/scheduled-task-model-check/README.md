# The /scheduled-task-model-check skill

A Claude Code skill for the Claude desktop app. A scheduled task keeps the model it was created with, so your tasks stay on an older version after a newer one comes out. This skill checks your scheduled tasks and cloud routines, tells you which are behind the newest version of the model family they already use (Sonnet 5 when Sonnet 5.5 exists), and updates them once you approve. It never moves a task or routine to a different family. It flags any that have no model, and sets one only when you name it.

## What it can and can't do on its own

- The app does not let an unattended scheduled run change a scheduled task. So the monthly run only reports: it emails you the list, and you open that run and reply "update them", or type `/scheduled-task-model-check` in a session. Either way the app asks you to approve the change.
- Cloud routines are updated the same way, in a session or after you reply to the run, never by an unattended run. The skill changes only the routine's model and checks that the rest of its settings came back the same.
- The tools reach only the account they run in. If you use more than one Claude account in separate apps, each one needs its own copy of the monthly task.

## What leaves your computer

- An email to the address you set, sent through your Gmail connector, only when something is behind, has no model, or was changed.
- In a scheduled run, a request to Anthropic's public models page to read the newest model ids.
- The list of your cloud routines is read from your Claude account, and a routine's settings are sent back to it when its model is updated.

## Install

1. Copy the `scheduled-task-model-check` folder to `~/.claude/skills/scheduled-task-model-check/`.
2. Open `SKILL.md` and fill in the "Setup" table: your email address, where the change log goes, and any tasks or routines to leave alone.
3. Create the monthly task. In a Claude Code session in the desktop app, say:

   ```
   Create a scheduled task with the id scheduled-task-model-check that runs on the 1st of each month at 9:30am. Its prompt: "Read the scheduled-task-model-check skill's SKILL.md in ~/.claude/skills in full and follow it exactly, as an unattended scheduled run."
   ```

   Any current model can run it; the check is a handful of tool calls. If you give the task another id, put that id in the Setup table.

## Run it

Type `/scheduled-task-model-check` to check and update right away. The monthly task emails you only when a task or routine that is turned on is behind or can't be checked, or when one has no model; most months it sends nothing.

A newer version of a model can cost more per run or behave a little differently. Each update is written to the change log, and the email says how to set a task back.

## Limits

It was written against the Claude desktop app as it behaved in December 2026 and January 2027. It reads the model menu from the answer the app gives for an unknown model id, and it reads a cloud routine's model from a field in the routine's settings. An app update could change either one; step 2 of `SKILL.md` says what the skill does when the menu can't be read.

## What is in the folder

| File | What it is |
|---|---|
| `SKILL.md` | The skill: setup, rules, steps and the email it sends. |

No warranty. It is new as of December 2026; its author has it scheduled monthly.
