# Claude skill library

The skills I use in [Claude Code](https://claude.com/product/claude-code), published so anyone can use them. A skill is a folder with a `SKILL.md` that Claude Code loads when you type its slash command or ask for what it does in words. How I use skills, and much else, is in my article [Claude Workflow Tips](https://chadtimbl.in/writings/claude-workflow-tips.html).

Some skills are exact copies of what runs on my Mac. Others had my personal details (paths, names, data sources) replaced with placeholders, and each of those has a README or a setup section saying what to fill in before the first run. Nothing here reaches outside your computer unless its README says so.

## Install one

Copy the skill's folder into `~/.claude/skills/` (so `~/.claude/skills/search/SKILL.md` exists), fill in anything its README asks for, and start a new Claude Code session. Type `/` to see it in the menu.

## The skills

<!-- catalog:start -->
| Skill | What it does | How it is published |
|---|---|---|
| [`app-audit`](skills/app-audit/) | Audits every project in your apps folder against a fixed checklist (docs that match the code, stale paths, secrets in files, .gitignore gaps, unpushed work, vulnerable dependencies, failing checks), applies only provably safe fixes, and keeps the rest in a ledger for you to decide. | written by hand from the skill I use, with personal details removed (2026-12-31) |
| [`claude-md-audit`](skills/claude-md-audit/) | Audits any CLAUDE.md against the project it describes: verifies every checkable claim mechanically, fixes factual drift, and proposes rule changes for you to decide. | copy of the skill I use, with personal details replaced (2026-12-13) |
| [`done`](skills/done/) | Checks whether you can leave a session with nothing forgotten: confirms every request, step, and promise at its source, then says what still needs you. | copy of the skill I use, with personal details replaced (2026-12-31) |
| [`file-this`](skills/file-this/) | Recommends where a file from your downloads or pending folder belongs and what to name it, after opening it and matching the destination folder's naming. Moves nothing until you say so. | written by hand from the skill I use, with personal details removed (2026-12-23) |
| [`gworkspace-api-personal`](skills/gworkspace-api-personal/) | Lets Claude write to your Google Sheets, edit your Google Docs and attach Drive files to Calendar events, through a token-gated Apps Script web app you deploy from your own account. | copy of the skill I use, with personal details replaced (2026-12-12) |
| [`improvement-log-review`](skills/improvement-log-review/) | Reviews the suggest-only improvement logs your skills and scheduled tasks keep, decides and applies each proposal, and records every decision. Pairs with reflect-and-improve, which adds such a log to a skill. | written by hand from the skill I use, with personal details removed (2026-12-31) |
| [`next-step`](skills/next-step/) | Walks you through finishing a task one step at a time: Claude does the research and every part it can do itself, then gives one short numbered step per message and waits for "done". | copy of the skill I use, with personal details replaced (2026-12-31) |
| [`open-in-chrome`](skills/open-in-chrome/) | Opens the home page of the project you are working in, or a page you name, in Google Chrome as a local file. For static sites, on macOS. | copy of the skill I use, with personal details replaced (2026-12-13) |
| [`reflect-and-improve`](skills/reflect-and-improve/) | Adds a suggest-only self-improvement loop to a skill or scheduled task, so each run leaves a friction note and proposes changes for you to decide, and checks the loops you already have against one set of rules. | written by hand from the skill I use, with personal details removed (2026-12-18) |
| [`scheduled-task-model-check`](skills/scheduled-task-model-check/) | Checks that your scheduled tasks and cloud routines in the Claude desktop app are on the newest version of the model family each already uses, emails you when one is behind or has no model, and updates them once you approve. | written by hand from the skill I use, with personal details removed (2027-01-01) |
| [`search`](skills/search/) | Search your past Claude sessions by what was said in them: Claude Code, Cowork and exported Claude Chat conversations, with ranking, related-word search and title browsing. Also lists your Claude Code sessions by topic and opens one. | copy of the skill I use, with personal details replaced (2026-12-26) |
| [`surprise`](skills/surprise/) | An overnight run that builds a few things you did not ask for and leaves them in a dated folder, then uses the rest of your weekly usage to check and maintain what you already have, with strict rules about what it may touch. | written by hand from the skill I use, with personal details removed (2026-12-31) |
| [`transcript-path`](skills/transcript-path/) | Replies with the full path of the current session's transcript file, ready to paste into another session that needs its context. | copy of the skill I use, with personal details replaced (2026-12-17) |
| [`video-transcript`](skills/video-transcript/) | Turns a link to an online video (YouTube, Vimeo, Wistia, Loom, TED and more) into a timestamped .txt transcript, from the video's captions, YouTube's transcript panel, or a local Whisper transcription when there are none. | written by hand from the skill I use, with personal details removed (2026-12-24) |
<!-- catalog:end -->

Published from my private skills repo by a script that copies the opted-in skills, scans the result for personal details and secrets, and commits only when the scan is clean. The date in the last column is when a skill was last published or, for a hand-sanitized one, last checked against the version I use.

## License

[MIT](LICENSE). No warranty; these are personal tools that work for me.
