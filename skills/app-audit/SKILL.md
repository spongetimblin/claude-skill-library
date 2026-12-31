---
name: app-audit
description: >-
  Audit the user's own apps (every project folder in one apps folder) against a fixed
  checklist: docs that match the code, stale paths, secrets in files, .gitignore gaps,
  uncommitted or unpushed work, leftover files, vulnerable dependencies, failing checks. Applies
  only provably safe fixes, records the rest in a ledger, and reports; commits or pushes only
  when the user asks afterwards. Trigger on /app-audit (alone, "all", "open", or app names) and
  when the user asks to audit, review, check over or tidy up their apps, the apps folder or one
  named app. Not a code review of a diff or PR, and not for building features or refactoring.
argument-hint: "[all | open | app names]"
---

# app-audit

Audits the user's apps against the fixed checklist in step 3 and applies the fixes that qualify under the rule in step 4.

This is an audit, not a code review. Do not read every source file looking for things to improve. The findings come from the checklist. Features, refactors, style, naming and performance are out of scope, apart from the short "noticed in passing" allowance in step 3.

**Standing instruction: apply only changes that do not alter what the app does, and bug fixes that are proved.** Do not ask for approval finding by finding. Decide, apply what qualifies, record everything in the ledger, and report at the end.

## Setup

Fill these in before the first run.

| Setting | Value |
|---|---|
| Apps folder | `~/code` (change this) |
| Grouping folders (folders whose subfolders are the apps) | none (for example `mcp/` for a folder of MCP servers) |
| Folders never audited | any folder named `zObsolete` or `archive` (change this) |
| Where secrets belong | environment variables in `~/.zshenv` (change this to your own rule) |
| Apps that deploy on push | none (name them, for example "pushing `my-site` deploys to Netlify") |

The ledger is `~/.claude/skills/app-audit/audit-ledger.md`. Create it empty on the first run.

## Scope

- An app is each folder directly inside the apps folder, and each folder directly inside a grouping folder. A grouping folder is not itself an app.
- **Never audit, read for findings, or change anything inside a folder on the "never audited" list,** at any depth.
- Never audit or edit third-party or generated code inside an app: `node_modules`, `venv`, `.venv`, `.build`, `dist`, `__pycache__`, and vendored library copies.
- Arguments (`$ARGUMENTS`):
  - none: the apps that changed since their last audit (step 1 says how to tell). An app with no ledger entry counts as changed. One unchanged app is audited with them, the one audited longest ago (step 1).
  - `all`: every app.
  - one or more app names: those apps, changed or not. Match a name loosely against the folder names. If a name matches nothing, say so and carry on with the others.
  - `open`: do not audit. Read the ledger and list every finding under "Open", grouped by app, then stop.

## Never, during the audit

These hold from the start of a run until the report is sent. What changes once the user replies is in "After the report".

- Commit, push, pull, merge or stash. Pushing can deploy an app.
- Delete, move or rename a file or folder.
- Install, upgrade or remove a dependency, or run `npm install`, `pip install`, `brew` or anything like them. The one exception is `uvx pip-audit` in step F, which puts nothing in the app. Never run `npm audit fix` inside an app either, in any form, `--dry-run` and `--package-lock-only` included: both rewrite npm's record of what is installed (step F).
- Run an app's main action, installer or deploy step: no sending email, no scraping, no migrations, no loading or unloading LaunchAgents or services.
- Change anything outside the app's own folder, apart from this skill's ledger and improvement log, and a stale reference in one of the user's skills or scheduled tasks that step 4 allows. LaunchAgents, Claude Desktop's config and the user's shell profile are read-only here.
- Print, log or copy the value of a key, token or password. Name the file, the line and the variable only.
- Change an app's data files (state files, logs, exported archives, databases). The one exception is the rolled-back write in step G, which leaves nothing behind.

## 1. Find the apps

List every app with its git state. For each app folder, print its git repo path, current commit (`git rev-parse --short HEAD`), last commit date, the number of uncommitted files (`git status --short | wc -l`) and unpushed commits (`git log --oneline @{u}..`), or `NO GIT` with the date of its newest file. Read the folder as it is now, so a new app is picked up automatically. When looking for an app's repo, accept a `.git` file as well as a `.git` folder: a repo whose git data was moved elsewhere (with `git init --separate-git-dir`, say, to keep it out of a synced folder) has a one-line `.git` pointer file instead.

Then read from the ledger only what this step needs, which is each app's heading and its two "Last audit" lines:

```
grep -n -E '^(## |Last audit:|Changed by the last audit:)' ~/.claude/skills/app-audit/audit-ledger.md
```

Do not read the whole ledger here. It grows with every audit and can run to tens of thousands of tokens, most of it History lines for apps the run then skips. Step 2 reads an app's full section when the app is audited, and the line numbers this command prints say where each section starts.

**An app is unchanged, and skipped on a run with no argument, when any of these holds:**

- Its current commit is the one the ledger recorded, and `git status --short` lists the same files the ledger recorded at the end of the last audit.
- Its commit has moved, but `git diff --name-only <ledger commit> HEAD` lists only files the last audit itself changed, and the working tree is clean: the user committed the audit's own edits. Update the commit in the ledger and skip it.
- Its commit has moved, but the diff lists only the app's to-do or done files (`TODO.md`, `TASKS.md`, `DONE.md`) or a notes log that says nothing about the code (a record of who was asked to test the app is one; read its diff to be sure), alone or with files the last audit changed. Update the commit in the ledger and skip it.

**A run with no argument also audits one unchanged app:** the one whose "Last audit" date in the ledger is oldest, and on a tie the first in the order this step prints. Read its source in full, as for a named app, and say in the report which app it was and that it was taken for its age, not for a change. Its "Last audit" date moves to today, so the next run takes a different one. Unchanged apps can still hold findings that a plain run never opens until their commit moves. When no app changed, the run audits only this one.

An app with no git is unchanged when no file in it is newer than the ledger's audit date (`find <app> -type f -newermt <date> -not -path '*/node_modules/*'`).

When an app's repo sits inside a folder whose own `CLAUDE.md` is in no repo, check that file with the app, and count the app as changed when it is newer than the ledger's audit date (`find <folder> -maxdepth 1 -name CLAUDE.md -newermt <date>`).

An app skipped as unchanged still gets one command, `git -C <app> branch -a`. A local or remote branch that the ledger does not name (`grep -c <branch>` on the ledger settles it without reading the section) goes in the report's skipped line with the app's name, so a branch another session left behind is not missed. On one run a maintenance branch sat locally and on the remote for days, and the git-state check never ran there because the app's commit had not moved.

## 2. Read before judging

Take one app at a time. Finish it completely, including its ledger section, before starting the next, so an interrupted session leaves no app half-audited.

- **The app's CLAUDE.md,** if it has one. Its rules outrank this skill wherever it is stricter. A dependency pin it explains is a decision, not a finding.
- **The app's README and any TODO, TASKS, DONE or checklist file.** Something already on the app's own to-do list is known. Do not report it again.
- **The app's section in the ledger.** A finding under "Declined" is never raised or applied again. A finding under "Open" is not reported as new.
- **What changed since the last audit:** `git log --oneline <ledger commit>..HEAD`.
- **The starting state.** Before the first edit, run `git status --short` and keep the output, so the audit's changes can be told apart from work the user had in progress. Never edit a file that already has uncommitted changes; report the finding instead.

## 3. The checklist

Run every check on every audited app. A check that does not apply (no dependencies, no CLAUDE.md) is skipped without comment.

When a shell line needs a list of files with some left out, build it with `find`, `grep -v` and `xargs`, not with a zsh array expansion (`${(f)...}`, `${files:#pattern}`): Claude Code's removal safety check has refused both forms, though neither deleted anything.

**A. The docs match the code.** Verify each checkable claim in the README, the CLAUDE.md and any other doc that describes how the app works, with `ls`, `grep` and the code itself: paths, file listings, commands, script names, ports, env var names, install and run steps, what a setting does. The project is the truth and the doc conforms to it; a change to a rule in a CLAUDE.md is proposed, never made. To list the backticked paths in a CLAUDE.md that resolve to nothing, run `python3 ~/.claude/skills/app-audit/scripts/claude-md-paths.py <app folder> [extra base folder ...]`; routes, URL schemes and naming templates show up in its list too and need a look by hand. A dated entry in a changelog records what was true then and is not a current claim. Also check that the commits since the last audit followed the app's own "when X changes, also do Y" rules in its CLAUDE.md or README (a cache bump when a page changes, a version or changelog line): `git log --name-only <ledger commit>..HEAD` shows what each commit changed, and a commit that changed X without Y is an [A] finding. When a commit since the last audit retired or renamed something the docs could name (a function, a file, a setting, a life-cycle method), `grep` the app's docs for the old name too, not only the passages the commit changed: on one audit a CLAUDE.md still named a life-cycle method in a line the commits that retired it had left alone.

**B. Stale paths.** Absolute paths in scripts, plists, configs and docs that no longer resolve. Then the other direction, read-only: references to this app from `~/Library/LaunchAgents/*.plist`, Claude Desktop's `claude_desktop_config.json`, `~/.claude/skills` and `~/.claude/scheduled-tasks`. Check that each path they give for this app exists. The desktop config holds secrets, so grep it for the app's path only and never print a whole entry. Where `.git` is a pointer file, as it is in a repo whose git data lives in another folder, a script that tests for a `.git` folder or writes under `.git/` holds a stale path too: `git grep -n -I -E -e '\.git/|-[def] +"?[^ ]*\.git"?( |\]|$)' -e "[\"']\.git[\"']" -- . ':!*.md'` lists the candidates, including code that builds the path from a quoted `.git` (a skip list such as `['.git', 'node_modules']` shows up too and needs a look by hand), and `git rev-parse --git-path <name>` is what such a script should ask git for. On one audit an installer had silently stopped adding its post-commit hook this way.

**C. Secrets in files.** Look for keys, tokens and passwords in tracked files, in files that sync to a cloud drive, and in git history for a file that was once tracked (`git log --all --oneline -- <file>`). A secret in a tracked file or in history goes at the top of the report. A value that is public by design is not a secret: a Supabase anon key or other `NEXT_PUBLIC_` value, a browser extension's public `key`, a certificate fingerprint. Work out what a key-shaped string is before reporting it, without printing it.

**D. Git state.** `.gitignore` gaps: generated or private files that are tracked or would be picked up by `git add -A` (`__pycache__`, `.DS_Store`, `node_modules`, `venv`, build output, `*.tsbuildinfo`, logs, a config file that holds a secret). Uncommitted work, unpushed commits, and an app with no git or no remote. Check every remote, not only the upstream: for each name in `git remote`, run `git fetch <remote>` and compare `git log --oneline <remote>/<branch>..HEAD`. The fetch matters when one remote is pushed through another remote's extra push URL: that push does not move the first remote's local ref, so without a fetch it looks behind when it is not. Also run `git worktree list` and `git branch --merged` and report leftover worktrees and merged branches. A local branch that only mirrors a remote's default branch is not a leftover. Nor is the first line of `git worktree list` in an app whose `.git` is a pointer file: it prints the path of the git data folder, not the app's folder, and it is the main worktree.

**E. Leftover files.** Backup copies (`*.bak*`, `* copy*`, `*.orig`), empty files, and build output or caches outside `.gitignore`. Google Drive's zero-size folder-icon files (named `Icon` followed by a carriage return) are not leftovers; exclude them with `-not -name 'Icon'$'\r'`. They are a finding only inside the git data folder, where they break `git fetch` (check with `find "$(git rev-parse --git-dir)" -name 'Icon'$'\r' | wc -l`, which also works where `.git` is a pointer file).

**F. Dependencies with known vulnerabilities.** Read-only checks. Where there is a `package-lock.json`, run `npm audit --omit=dev` and report high and critical findings with the package and the fixed version, saying which `npm audit fix` fixes and which need a breaking upgrade. Decide that from `python3 ~/.claude/skills/app-audit/scripts/npm-fix-preview.py <the folder that holds package-lock.json>`, not from the "fix available via `npm audit fix`" line, which npm also prints for an advisory whose only fix is a major upgrade of the parent package. The script runs every npm command on a copy of `package.json` and `package-lock.json` in a temporary folder and touches nothing in the app. It prints what a plain `npm audit fix` would change, what a production-only fix would change, and where each production advisory stands after that fix: cleared, moved to a newer version that is still flagged, in need of a major upgrade or `--force`, or without a fix. An advisory the fix moves but does not clear is reported as not fixed (a patch bump that stays inside a flagged range because the parent asks for `^7`, say). The proposed fix names the command the preview showed: a plain `npm audit fix` when its changes are the ones the finding names, and the production-only route in "After the report" when the plain command would change more (on one app it would have changed 59 packages, most of them dev tools, where the finding named 3). **Never run `npm audit fix` inside an app during the audit, in any form.** `--dry-run` and `--package-lock-only` both rewrite `node_modules/.package-lock.json`, npm's record of what is installed, with the versions the fix would install, while the old packages stay on disk; `npm ls` then reports the new versions and `npm install` reports "up to date" (seen with npm 11.6.2). `npm audit` and `npm ls` do not touch it. The script's first section says whether that record agrees with the lockfile and with the versions on disk. When it does not, report a finding to do soon that names each package and its three versions, and propose setting those records back to what is on disk; the audit itself changes nothing in `node_modules`. Report a moderate finding as well when the preview shows a fix that is not a major upgrade, such as a patch release that clears moderate advisories on a public site's framework. When npm offers a fix only with `--force` because `package.json` pins the package to an exact version, the preview says `--force` and may not say whether it is a major upgrade: judge from the version numbers (a change in the first number is major) and say so in the finding. A moderate finding whose only fix is a breaking upgrade stays out of Open and is named in the History line. For a Python app with a virtual environment, run `uvx pip-audit --path <venv>/lib/python*/site-packages`. Audit the environment the installed command actually uses, found from its launch config or running process, which is not always the repo's virtual environment. In a uv environment, audit the folder that its `_uv_ephemeral_overlay.pth` file names (under `~/.cache/uv/archive-v0/`), which is where the packages are. That file holds a line of Python (`import site; site.addsitedir("...")`), not a bare path: take the folder from the first `addsitedir(...)` and check that it exists before auditing it, because pip-audit prints "No known vulnerabilities found" for a path that does not exist. Before proposing a major-version upgrade, check whether another installed package pins the version (`pip show <package>`, `npm ls <package>`) and say so in the finding. Check two more things before proposing one: that the library which calls the package works with the new major version, and that the advisory reaches the app at all (an advisory about a server handling untrusted input does not reach a client). Say in the finding what each check showed. When an advisory is under "Declined" until a fix exists, look also at whether the package that requires the flagged one has a release that no longer needs it (`npm ls <package>` or the lock file names the parent); that release can be the way out when the flagged package has no fixed version.

**G. It still passes its own checks.** Run only checks that send nothing, deploy nothing, touch no live data, and leave nothing behind:

- the app's tests, where it has them (`test.sh`, `npm test`), and the type-check and lint its CLAUDE.md names;
- `python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" <file>` on Python files (not `py_compile`, which writes `__pycache__` into the app), `bash -n` or `zsh -n` on shell scripts, `node --check` on JavaScript, `swiftc -parse <file>` on Swift files one at a time, `plutil -lint` on plists, and a parse check on JSON and YAML config.

A check that needs a local service that is not running is skipped and named in the report; do not start the service. A test that writes to a local service is skipped unless it is known to remove everything it writes. A test that rewrites a tracked file is followed by `git checkout -- <file>`, so the audit leaves nothing behind. An ignored, untracked build cache that a type-check or lint rewrites in place, such as `tsconfig.tsbuildinfo`, does not count as left behind, since every build regenerates it and it never reaches git.

One write to a local service is allowed, to test a claim in the app's docs. When a doc claim about database behavior cannot be settled by any read-only query, the statement that tests it may run against the local database service, if that service is already running, inside one transaction that ends in `rollback`, so nothing persists. Run the read-only queries first. Never do this against a hosted database, never start the service for it, and never commit the transaction. Name the statement and the rollback in the report. A claim that a new function is not executable by an anonymous role, for example, can be proved with one `create function` inside a rolled-back transaction.

**H. Installed copies match the repo.** Where the app keeps a LaunchAgent plist or similar file that is installed elsewhere, compare the repo's copy with the installed one and report any difference.

**Noticed in passing.** Something outside the checklist may stand out while running it: a clear bug in code that was read, or a risk the user would want to hear about. Record at most three per app. Do not go looking for them.

## 4. Decide each finding

| Decision | When |
|---|---|
| **Apply** | It meets the rule below. |
| **Report** | Everything else that is real. It goes under "Open" in the ledger with the fix proposed in one sentence. |
| **Known** | It is on the app's own to-do list, or already under "Open". Not reported again. |
| **Declined before** | It is under "Declined" in the ledger. Skip it silently. |

A proposed fix that sets a new condition or threshold (a level, a timeout, a count) is tested against the log or data that raised the finding before it goes into the report. If that cannot be done, report the finding without a proposed fix and say so. On one audit the report proposed a fix that assumed a signal reads as active only part of the time; the same log showed it above the threshold in nearly every line, and the fix was dropped after the user had been told it would work.

**Apply a fix only when one of these is true:**

1. **It does not change what the app does when it runs.** Corrections to a README, a CLAUDE.md fact, a comment or a docstring, including a fact the code shows a doc is missing, such as a feature its Features list leaves out; a stale path in a doc; a line added to `.gitignore`.
2. **It is a bug fix that is proved.** All four must hold: a command shows the failure before the edit; the same command passes after it; the edit is the smallest one that does that; and the app's existing tests and step G checks still pass. A stale path in a script counts when the old path does not exist and exactly one file on the computer can be the intended target.

**A stale reference in one of the user's skills or scheduled tasks is fixed, then reported.** When a command run during the audit proves that a name, path or id in a file under `~/.claude/skills` or `~/.claude/scheduled-tasks` is wrong (check B's lookup of references to the app, say), and exactly one value is right, change that reference to the right value and report it as step 7 says. Keep it that narrow: only the reference the command proved wrong, with nothing else in the file changed; never in this skill's own files, which step 8 leaves to a review; and never a fix that deletes, sends or spends anything. Everything else outside the app stays report-only.

**Everything else is reported, never applied.** That includes anything that would break a "Never" rule, and also:

- any dependency change, deletion, move or rename, and any refactor or cleanup of working code;
- a secret found in a file (moving it changes how the app reads it);
- a `.gitignore` gap where the file is already tracked: add the `.gitignore` line, and report the `git rm --cached` command;
- a change to a rule in a CLAUDE.md, or the removal of anything from one;
- a proved bug fix in an app with no git, where an edit has no undo (doc corrections there are still applied);
- a proved bug fix in a file that runs live from the repo with nobody present (a script a scheduler runs, an always-on server), since the edit takes effect at once;
- a fix to a file that had uncommitted changes when the audit started;
- in a fork, anything in the original author's code or docs that the user has not changed, unless it is a proved bug.

If it is unclear whether a change alters what the app does, it does. Report it.

## 5. Apply

- Make the smallest edit that fixes the finding, in the voice of the file being edited. Leave existing text as it is.
- Follow the app's CLAUDE.md for anything it says about how to edit, test or check the project.
- For a rule 2 fix, run the failing command before the edit and keep its output, then run it after. If the fix does not pass on the first attempt, undo it and report the finding.
- If an edit turns out larger or riskier than the finding suggested, undo it, report the finding, and move on.
- Leave every change uncommitted. The report says which apps have changes waiting.

## 6. Record it in the ledger

The ledger has one `## <app path>` section per app, in the order step 1 prints them. Edit sections in place with small targeted replacements. Its form:

```
## my-app

Last audit: 2026-10-01 at commit 3674ceb. Uncommitted at the end: CLAUDE.md, README.md.
Changed by the last audit: README.md.

### Open
- 2026-10-01 [C] `scripts/example.py` line 12 holds an API token in `TOKEN`. Proposed: read it from an environment variable.

### Declined
- 2026-10-01 [E] `notes copy.md`. The user keeps it on purpose.

### History
- 2026-10-01: applied 2, reported 1, checks skipped: F (no audit tool).
```

- The letter in brackets is the checklist item; `[P]` is a finding noticed in passing.
- **Open** holds every reported finding that is still true. At each audit, recheck each against the current code before carrying it forward, remove one that has been fixed, and say in the History line how many were cleared.
- **Declined** holds findings the user said not to raise again, each with their reason. When the user declined one until a condition is met and the condition has come true (a release that allows the fix, say), the finding moves back to Open with one sentence of its history, its Declined entry is removed, and the report lists it as reopened. Only the user moves a finding here.
- **History** gets one line per audit. Work done after the report gets its own line: `- 2026-10-01, after the audit, at the user's instruction: <what was done> (cleared 2).` When a fix was committed, name the commit, so the next audit can check it with `git show`.
- When an app's section passes about 20 KB, move its History lines older than three months into `audit-ledger-history.md` next to the ledger, under the app's heading, and leave one line saying where they went. Open and Declined entries stay.
- "Last audit" records the date, the commit, and the files `git status --short` lists at the end. "Changed by the last audit" lists the files this audit edited. Step 1 depends on both lines. For an app with no git, "Last audit" gives the audit date and the date of the app's newest file instead: `Last audit: 2026-10-01. No git; newest file 2026-09-28.`
- An app that has left scope (moved into a folder that is never audited, or deleted) keeps its section, with a last History line that says when it left and where it went. That line clears its Open findings, and the section is not rechecked or reported again.

## 7. Verify and report

For each audited app, run `git status --short` again and confirm the only new entries, compared with step 2, are the files the audit meant to change. Rerun the step G checks on any app where code was edited.

Lead the report with the result:

- A secret in a tracked file or in git history, first, if there is one.
- One line per audited app: fixes applied, findings reported, earlier findings still open.
- Each new reported finding, one line each, most important first, with the proposed fix and a recommendation (do it soon, when convenient, or decline) with the reason and a rough size. When the proposed fix needs an install, an upgrade, a LaunchAgent change or a deploy, the line names it (the package and version, the LaunchAgent, the site), because "apply all" covers only the ones named there. For an npm fix the line gives the packages, the versions and the command from step F's preview. When the fix rewords a rule that tells a session what to do (in a CLAUDE.md, or a map a skill reads), the line quotes what the new rule will tell a session to do, so a premise the user no longer holds shows before their yes. Earlier open findings are counted, not listed; `/app-audit open` lists them.
- Each applied bug fix, and each stale reference fixed in a skill or scheduled task (step 4), one line each, with the file and the command that proved it. Doc and `.gitignore` fixes are counted, not listed.
- The apps with uncommitted audit edits, and any with unpushed commits; the user can ask for the edits to be committed and pushed.
- Checks that could not be run, and why.
- The apps skipped as unchanged, in one line. A branch step 1 found in one of them that its ledger section does not name goes in the same line.

## After the report

The audit ends when the report is sent. What the user asks for next is their instruction, so the "Never" list no longer decides it. These rules do.

- **"Walk me through the open findings."** One finding per message, in ledger order: what it is, the recommendation first ("apply" or "decline") with the reason and a rough size. Wait for an answer before the next.
- **"Commit and push the audit edits."** In each app, stage only the files the audit changed, by name, never `git add -A`. Run `git fetch` first and stop if the branch is behind its remote. Follow the app's CLAUDE.md for anything it requires before a commit. One commit per app, saying what changed and that the app audit found it. Never force-push or amend. If a push deploys the app, say so and check afterwards that it still responds.
- **"Apply" or "fix" a reported finding.** Do it, keep the edit as small as the finding needs, and verify it as step 5 describes. After a dependency upgrade, run `pip check` or `npm ls` and import the app's main packages as well as re-auditing. An npm fix starts with step F's preview script again, with `--save <a scratch folder>`. If its first section says npm's record disagrees with what is on disk, first set each differing record in `node_modules/.package-lock.json` back to the record for the version on disk, taken from the lockfile, or from `git show HEAD:<path>/package-lock.json` when the lockfile was changed too. When a plain `npm audit fix` would change only what the finding names, run it. When it would change more, copy the saved `prod-package-lock.json` over the app's `package-lock.json` and run `npm install`; never run `npm audit fix --package-lock-only` in the app. Either way, read each named package's version from `node_modules/<package>/package.json` afterwards, not from `npm ls`, and run the script once more: its first section must agree and the advisory must be gone. An `npm install` in a cloud-synced folder can count the sync tool's own files inside `node_modules` as removed packages; npm's newest log in `~/.npm/_logs/` lists each one. A build that writes its output inside the app (a `.next` folder of a few hundred MB, say) has that folder moved to the Trash afterwards when it was not there before. Where the apps folder syncs through a cloud drive, run `git status --short` again a minute after switching an app to another branch and back, in a separate command: the sync can put the other branch's copy of a file back after the tree has read clean. Commit and push the fix only if asked for that too, with one exception: "apply all", "apply all as recommended" or "fix everything" in reply to the report is a yes to every finding, so each fix is applied, committed and pushed as "Commit and push the audit edits" describes, with no second question. On one audit the user asked for all the fixes to be applied as recommended, and the commit and push were held for another yes, which is the opposite of what they asked for. It also covers an install, an upgrade, a LaunchAgent change or a deploy that the report named in that finding's own line, as the bullet below says. One the report did not name is still asked about, in the same message that reports the rest as done.
- **A deletion the user asks for is a move to the Trash,** never `rm`.
- **An install, an upgrade, a LaunchAgent change or a deploy** needs the user to name that action for that app, with one exception: "fix everything" or "apply all" in reply to the report covers one that the report named in that finding's own line (the package and version, the LaunchAgent, the site a push deploys). Do it, verify it as the "Apply or fix" bullet says, and name each one in the reply. One the report did not name, or one that only turns up while a fix is being applied, still needs the user's word; ask about those in one message.
- **Secrets stay the user's.** Never write a key's value into any file. Give them a command that reads it into their secrets store without printing it.
- **Keep the ledger true.** Remove each cleared finding from Open, update "Last audit", and add the "after the audit" History line. A declined finding moves to Declined with the reason.

## Reflect and improve (SUGGEST ONLY)

Last step of every audit run, including one that failed or stopped early, before sending the report.

**This skill never edits itself.** It writes suggestions to `~/.claude/skills/app-audit/improvement-log.md` (newest on top). Findings about the apps belong in the ledger, not here. If the log doesn't exist, create it with a short header that says new entries go at the top, defines the statuses APPLIED, RESOLVED, DECLINED and DEFERRED (a closed item is not proposed again), and says that a review moves closed items to an archive file once the log is over about 100 KB.

Add a dated note of one to three lines about this skill's own friction: checks that misfired or reported false positives, steps the checklist missed, apps whose layout the scope rules didn't fit, apply-rule calls that felt unclear, and what the user asked for after the report (several requests of one kind are evidence about the apply rule). "No notable friction" is a valid note.

When there are 5 or more notes since the last synthesis, add a dated `## Synthesis` entry at the top with a short prioritized list of proposed changes, each tagged `STATUS: AWAITING REVIEW`, and mention it in one line of the report. Apply none of them.
