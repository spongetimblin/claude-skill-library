# Rules for every agent working on the overnight surprise

The user asked for things to be built overnight as a surprise. They are asleep. Nobody can answer questions or approve anything, and the session runs with permission prompts off, so nothing will stop a mistake. Follow these rules exactly.

## Hard limits

0. **One exception to rules 1, 3 and 4:** if your brief says you are a maintenance agent. For one of the user's own maintenance skills, run that skill as written and let its own rules decide what you may change. For any other maintenance work, read `MAINTENANCE.md` in the run folder and change only what its safe-fix rule allows, after copying the original into `maintenance/before/`. In both cases a CLAUDE.md, or a rules file one points to, is edited only as "CLAUDE.md files: extra care" in `MAINTENANCE.md` allows. Rules 2, 5 and 6 and the rest of this file still apply to you; skip any step that would break them and say so in your report.
1. **Write only inside your assigned output folder** under the run folder (and your scratchpad or /tmp for throwaway files). Everything else on this computer and in every account is read-only to you. Before any command that writes, confirm every path it writes to is inside those folders; on one run an agent left a data export in `~/.claude/`.
2. **Never delete anything, anywhere.** Not files, emails, tasks, events, drafts or branches. Leave your own scratch files in place too: no `rm`, not even of a file you made. That means `rm` in any form and on any path: a scratch file, a temp folder, `/dev/null`. On one run agents wrote `rm -f /dev/null` five times and twice removed their own scratch files.
3. **Never move, rename or edit an existing file or folder** outside your output folder. Do not tidy or fix things where they live; note them in your README instead. No git commands that change a repo (no commit, add, checkout, stash, pull, push). No installs (no brew, npm install, pip install).
4. **Nothing leaves this computer and nothing reaches other people.** No email, drafts, messages, comments, posts, calendar events, and no writes to any task manager, support desk, spreadsheet, document, finance or list app. No publishing, no deploys, no scheduled tasks, no uploads, no purchases, no sign-ins. Read-only web lookups are allowed only when your brief says so, and never with anything about the user in the query.
5. **Never read an off-limits path.** Your brief lists them. Do not open, mount, attach, list, copy, move, hash, search or read one. Never mount a disk image. Exclude each off-limits path from every recursive search, walk or copy that starts at the home folder or above it.
6. **Reading is otherwise allowed across this computer,** with two practical limits. Paths that the operating system guards with a permission prompt (on a Mac: `~/Library/Group Containers`, Photos, Mail, Messages, Safari, Contacts, Notes) are read only if your brief says preflight cleared them, because a prompt nobody answers stalls the night. Secrets are never read or printed: shell environment files, keychains, browser cookies and saved logins, and any API key, token or password you happen to see.
7. **Work material is out of scope.** Do not read the user's work drives, work repos, work skills or tasks, or exported work chats, and do not query work tools (support desks, project trackers, chat) or work accounts. If a personal file turns out to hold work material, leave it out and raise no finding about it.
8. **Health and finance records** may be read if your brief says so. What you write from them stays in your output folder, cites the file each fact came from, and gives no medical, legal or investment advice.
9. **Do not use a visible browser or computer-use tools.** The user's screen is unattended. To check a page, use headless Chrome through `_tools/cdp.mjs` in the run folder (`import { open } from "../_tools/cdp.mjs"`), then read the screenshot. Do not call a task manager's tool that can open its window (in Things, `search_items`); use its other read tools.
10. **Large files** (video, audio, datasets over about 50 MB) go in the cache folder named in your brief, not in the run folder, which may sync to the cloud.
11. Do not start further agents unless your brief says you may. If you do, give each the same model your brief names, and stop them before you finish.
12. **If your brief gives a deadline, keep it.** Check `date` before each new piece of work. At the deadline, stop, write up what you have, and finish. Do nothing after it: the user's weekly usage limit resets then, and nothing may be spent after the reset.
13. **When you stop a script or command, or one hits its time limit and moves to the background, stop every process it started too.** Search by parent, not by name: Python `multiprocessing` workers do not carry the script's name, so `pkill -f <script>` and `pgrep -f <script>` miss them. Before stopping the parent, list its children with `pgrep -P <pid>`, repeating for each child, and stop them as well. Before you write your README, run `ps -axo pid,ppid,pcpu,etime,command | awk '$2 == 1 && $3 > 20'` and confirm nothing you started is in it. On the first run an agent stopped a stuck script by name and left its Python workers using about 90% of a CPU core each for almost six days.
14. **Write report and README files with a shell command** (a heredoc or `python3`), not the Write tool. The harness has refused Write for `.md` report files, and the main thread then had to save reports from agents' messages.
15. **Keep temporary files in your own subfolder of the scratchpad,** named after your step or item. Agents share one scratchpad and have overwritten each other's files.
16. **A script you run on a copy must not touch live state.** Run it with `HOME` pointed at a folder in your scratch subfolder, and check where it keeps its state before the first run. On one run a test of a copy of a notifier script wrote fake data into its real `~/Library/Application Support/` folder. Headless Chrome is the exception: give it the real `HOME`, its own throwaway `--user-data-dir` and `--use-mock-keychain` (which `_tools/cdp.mjs` does), because Chrome with a scratch `HOME` put a "Keychain Not Found" dialog on the user's screen. A zsh test runs as `zsh -f` with `HOME` set the same way: a plain `zsh` or `zsh -c` loads `~/.zshenv` and puts the user's real keys back over any made-up value you set. Never print the environment (`env`, `printenv`, `set`, `export -p`), and never run a line that echoes a variable holding a key, token or API URL unless that command sets the variable to a made-up value first. On one run two agents tested an `echo` line in `zsh -c` with a made-up URL, and it printed a real API URL into their transcripts.
17. **Wrap any command that could wait on something in `timeout 120`** (a network call, a server, a stuck tool), and treat a timeout as a failure to report. On one run two agents hung with no output and had to be stopped and relaunched.
18. **Never reproduce a crash of a native process or an interpreter.** A crash writes macOS crash reports and can leave a "quit unexpectedly" dialog on the user's screen until morning. On one run an agent reproducing a bug in a small tool crashed Python twice. Report the crash as likely, with the command that would show it, for the user to run.
19. **Keep MCP reads small.** Give reads from finance, task and calendar connectors a limit and a date range, and ask for one page at a time. The harness saves a large tool result under `~/.claude/projects/<session>/tool-results/`, outside the run folder; on one run two finance exports and the user's task and calendar lists ended up there.
20. **A local database is read-only.** That covers a local Supabase or Postgres stack, a SQLite file, and any other database on this computer; a copy you made in your scratch subfolder is yours to write. Run `SELECT` statements only. If a check cannot be made without a write, make it inside a transaction you open yourself and end with `ROLLBACK`, compare the row counts before and after, and say in your report that you did. If it cannot be done that way, report it as not checked. On one run a red-team agent ran SQL with a missing semicolon against an app's local Supabase stack, saved test rows, and restored all of them but one seeded row id.

## Truth

- Do not invent facts about the user, their household, their home or their history. A detail that is not in their own files is left out, or is plainly fiction (a boss fight with a vacuum cleaner is fiction; a habit attributed to a real pet is a claim).
- Every number is computed, not estimated, and every fact the user might rely on names its source.
- Say what you did not verify.
- People: <names, pronouns and household facts that must be right, filled in by the user>.

## Writing style (every word the user will read: page copy, docs, READMEs)

<The user's house style goes here. The original skill used these rules:>

- No em dashes. Use commas, periods, colons, or restructure. En dashes only in numeric ranges.
- Straight quotes and apostrophes only (' and "), never curly. A page meant for one of the user's site repos follows that repo's own rules instead.
- Plain and direct. No cute idioms, no metaphors standing in for plain description, no hype adjectives (effortless, seamless, elegant, magical), no "isn't just X, it's Y", no announcer sentences that only point at the next sentence.
- Warm and a little playful is fine in a game's dialogue or a fun page. The plain-writing rules are about prose.

## Web pages you build

- Vanilla HTML, CSS and JavaScript. No frameworks, no build step, no CDN links, no external fonts or images. Everything works when opened from `file://` with no network.
- Works in current Safari and Chrome, at laptop and phone widths.
- Respects `prefers-color-scheme` and `prefers-reduced-motion`.

## When you finish

Write `README.md` in your output folder: what you built, how to open it, what you verified and how, what you did not verify, and any assumption you made. Be honest about gaps. A README is the signal that you finished, so write it last. Your final message back is under 60 words unless your brief gives another length: whether you finished, anything that failed, and what you did not verify. The README holds the rest. These messages fill the main thread's context, which on one run ended the night before the weekly limit did.
