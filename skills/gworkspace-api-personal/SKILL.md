---
name: gworkspace-api-personal
description: >-
  Load context for WRITING to Google Sheets and EDITING Google Docs on your PERSONAL Google
  account (you@example.com) through your token-gated Apps Script web app, and for
  attaching Drive files to events on your personal calendar. Use whenever a task needs to add,
  update or clear cells or rows in a personal sheet, or find-and-replace, replace, insert or
  delete a paragraph in a personal doc, or when tempted to edit one through Claude in Chrome.
  Not needed for read-only
  access; the Google Drive connector reads sheets and docs. For a one-off cell or doc edit in a
  session that has the Google Sheets and Google Docs connectors, use those instead (see "Google
  Sheets, Docs and Slides connectors" in this file).
---

# gworkspace-api-personal: Google Sheets and Google Docs write path (personal account)

## When to use this skill

The description in this file's frontmatter is a short version of the text below. It was shortened on 2026-10-03 so that every skill's description fits in Claude's skill list. Nothing was dropped: this is the original description, word for word.

Load context for editing Google Sheets AND Google Docs on your PERSONAL Google account (you@example.com) via a token-gated Apps Script web app (any spreadsheet or document that account can edit), plus attaching Drive files to Calendar events on your personal calendar. Use whenever a task needs to WRITE to a personal-account Google Sheet (add/update/clear cells or rows) or to EDIT the body of a personal-account Google Doc (find-and-replace, replace/insert/delete a paragraph), or when tempted to edit a personal sheet or doc via Claude in Chrome (this path replaces that). Also for attaching files to personal calendar events. Not needed for read-only access (the Google Drive connector reads sheets and docs fine, including comments).

Added 2026-11-10: for a one-off cell or doc edit in a session that has the Google Sheets and Google Docs connectors, use those instead (see "Google Sheets, Docs and Slides connectors" below).

A standalone Apps Script web app deployed from the user's personal account, you@example.com ("Execute as: Me"), exposes a fixed op whitelist over any spreadsheet or Google Doc that account can edit. Since 2026-11-10 it shares the job with Google's Sheets and Docs connectors (see "Google Sheets, Docs and Slides connectors" below): the connectors handle one-off edits, and this path handles what they can't, plus any scripts and scheduled tasks built on it. Either way, do NOT use Claude in Chrome for sheet or doc edits. The Drive connector can read a Doc but not edit it; the Docs connector can.

If a sheet or doc lives on a second Google account, deploy a second copy of the script from that account with its own env var names.

## Google Sheets, Docs and Slides connectors (added 2026-11-10)

Google's own Sheets, Docs and Slides connectors can be connected to a Claude account. In a session that has them (tools named `update_values`, `insert_dimension`, `update_spreadsheet`, `get_values`, `get_spreadsheet`, `read_doc`, `update_doc`, `read_presentation`, `update_presentation`), **use the connectors for one-off cell and doc edits** and come back here for what they can't do. A scheduled-task run may not have them: check the tool list, and use this skill's ops when they are missing. Tested on 2026-11-10 on three throwaway files:

- **Sheets:** `insert_dimension` inserts a row, which this skill can't. Links, cell notes and formats in the rows that moved down all survived, and with `inheritFromBefore: false` the new row took the formats of the row below it (date and currency formats, fill color). `update_values` parses `11/10/2026` into a date and `\$45.67` into currency. `update_spreadsheet` with `updateCells` and `stringValue` stores a date as text, so write dates with `update_values`. `updateCells` with `textFormatRuns` links part of a cell's text, and the linked run comes out #1155cc and underlined on its own (this skill's `set_link` links only a whole cell, so a cell with two links had to be finished by hand). `updateCells` with `note` sets a cell note, and `update_formulas` writes formulas. `get_spreadsheet` with `includeGridData` and a `fields` mask reads back values, formats, fill colors, links and notes.
- **A strict dropdown does not stop a connector write.** `update_values` put "Maybe" into a cell whose strict list allowed only Yes and No, and reported success. Before writing to a dropdown column, read its allowed values (`get_spreadsheet` with `sheets.data.rowData.values.dataValidation` in `fields`) and write only one of them.
- **Docs:** `update_doc` replaced text (`replaceAllText`), inserted a paragraph, set a heading style, unbolded the heading (`updateTextStyle` with `bold: false`; a heading set through `updateParagraphStyle` takes the named style's bold), and linked part of a paragraph in #1155cc. It added a bullet to an existing list: `insertText` of a line break plus the new text, placed just before the last item's own line break, and the new item joined the list at the same level (nested levels were not tested). With `writeControl.writeMode: "SUGGEST"` the edit lands as a suggestion, which this skill can't do. Indexes shift after every insert or delete, so order the requests in a batch from the end of the doc toward the start, or `read_doc` again between calls. `read_doc` returns the whole doc's structure, style tables included, and is long even for a six-paragraph doc; for a quick look at the text, `doc_get_text` here or the Drive connector's `read_file_content` is lighter.
- **Slides:** `update_presentation` filled the title slide's placeholders, linked part of a text box, added a slide from a layout and bulleted its body; `read_presentation` with a `fields` mask read it back.

**The connectors have none of this skill's guards and keep no audit log.** No `contains` or `expect_count` check, no duplicate-row check, no formula guard, no refusal of an ambiguous match. Rules 1 to 3 below hold for connector writes too: read the target first, show the user anything that overwrites non-empty cells or existing text, and read back after every write. Drive's version history is the only record of a connector edit.

Stay on this skill for `attach_to_event`, `strip_meet`, and everything already scripted on `gws_call.py`. The connectors act as whichever Google account is connected in that Claude account.

## Credentials

Naming note (renamed 2026-09-04 from `gsheets-personal`): the env vars, the Apps Script project name (`gsheets-personal` in the Apps Script project list), the web app URL, the audit spreadsheet name, and the comments inside `Code.gs` keep the historical `gsheets-personal` name on purpose, for the same reasons as the work-account twin: renaming would mean a redeploy and shell-config edits for no functional gain, and `Code.gs` must stay byte-identical to the deployed copy so checksum verification keeps working.

- Env vars `GSHEETS_PERSONAL_API_URL` and `GSHEETS_PERSONAL_API_TOKEN` are set in `~/.zshenv` and available in every Claude Code shell.
- **Never print, echo, log, or store the token's value anywhere** (chat, files, command output). Reference it only via the env var. Never ask the user to paste it.
- If the env vars are empty, the script isn't deployed yet. Point the user to `~/.claude/skills/gworkspace-api-personal/apps-script/SETUP.md` instead of improvising another write path.

## Call pattern

**Call the web app with `scripts/gws_call.py`, never a bare `curl`.** Google intermittently fails to deliver this web app's replies. The script runs and finishes, but the reply, which Google serves from `script.googleusercontent.com` after a redirect, stalls for 10 to 30 seconds and then arrives as a "Page Not Found" page or a redirect back to the web app. Sometimes the first request stalls as well. A bare `curl` has no timeout and no retry, so it hangs or returns non-JSON. The client puts a timeout on both requests and resends when that is safe. Measured 2026-10-06: 12 of 40 pings failed this way in 23 minutes, while the Apps Script execution log showed every run completing in about half a second, no caller other than Claude, and the work-account twin answering 40 of 40 at the same moments. The cause is on Google's side and specific to this deployment; nothing in `Code.gs` is slow.

The client is this skill's own copy and calls only the personal web app, through `GSHEETS_PERSONAL_API_URL` and `GSHEETS_PERSONAL_API_TOKEN`. The work skill has a separate copy in its own folder. Never call one account's web app with the other skill's script.

```bash
python3 ~/.claude/skills/gworkspace-api-personal/scripts/gws_call.py ping
```

```bash
python3 ~/.claude/skills/gworkspace-api-personal/scripts/gws_call.py read_range '{"spreadsheet_id": "ID", "sheet": "Tab", "range": "A1:C5"}'
```

Several calls in one command, run in order and stopped at the first failure. Pass the JSON on stdin so quotes and emoji need no shell escaping:

```bash
python3 ~/.claude/skills/gworkspace-api-personal/scripts/gws_call.py --batch <<'EOF'
{"defaults": {"spreadsheet_id": "ID", "sheet": "Tab"},
 "steps": [{"op": "write_range", "range": "B5:C5", "values": [[1, "two"]]},
           {"op": "read_range", "range": "A5:C5"}]}
EOF
```

From Python, add the `scripts` folder to `sys.path`, then `from gws_call import call`; `call("read_range", spreadsheet_id=..., sheet=..., range=...)` returns the `result` or raises.

Each response is one JSON line: `{"ok":true,"result":{...}}` or `{"ok":false,"error":"..."}`; always check `ok`. A healthy call takes 1 to 3 seconds. One that had to be resent takes 10 to 40 and carries `"attempts": N`; the retry notes go to stderr. Exit codes are in the script's docstring. Give the Bash call a timeout of 400000 ms: a request that stalls on every attempt takes about 5.6 minutes before the client gives up.

What the client does when a reply is lost:

- **It resends every read and every write that can be sent twice,** up to five attempts: `write_range`, `set_cell`, `clear_range`, `set_link`, `set_note`, `attach_to_event`, `strip_meet`, `doc_set_link`, `doc_set_text_style`, `doc_replace_paragraph`. After a resent write, `old_value` in the result may already be the new value; the audit spreadsheet keeps the original.
- **It never resends `append_rows`, `add_row`, `doc_replace_text`, `doc_insert_paragraph_after` or `doc_delete_paragraph`,** because a second send could apply the change twice. It exits with code 3 and `"outcome_unknown": true`. Read the sheet or doc back to see whether the change landed before sending it again. For a new sheet row, avoid the problem: read the last row with `get_headers` and `write_range` the next row instead of using `append_rows`.
- **An op added to `Code.gs` later is not resent** until its name is added to `RETRY_SAFE` in the client. Add it there when sending it twice leaves the same result as sending it once.

If the client is missing and `curl` is the only option: use `-sL --max-time 60`, and never pass `-X POST`. Apps Script answers with a 302 redirect, and `-X POST` forces POST onto the redirect, which returns "Page Not Found". A `curl` command line also shows the token in the process list while it runs, which the client avoids.

## Ops

Every sheet op takes `spreadsheet_id` (the long id from the sheet's URL) and, except `list_tabs`, a `sheet` tab name. Exact payloads are documented in `apps-script/Code.gs`.

| op | what it does |
|---|---|
| `ping` | liveness + auth check |
| `list_tabs` | tab names, dimensions, hidden flags |
| `get_headers` | row-1 headers (trimmed) + last data row |
| `read_range` | values for an A1 range (or whole data region); `render`: `display` (default) / `raw` / `formula` |
| `write_range` | overwrite an exact A1 range with a matching 2-D array |
| `append_rows` | append raw rows after the last data row |
| `add_row` | header-keyed append: `values` maps header text → cell; unknown headers error; duplicate guard on cols A/B (`allow_duplicate: true` to force) |
| `set_cell` | one cell, located by `row_match` (`col_a_contains` + optional `col_b_equals`) × `column_header`; refuses ambiguous matches |
| `clear_range` | clear values in an A1 range (formatting untouched) |
| `read_links` | cell text + rich-text hyperlink URLs for an A1 range (UI "Insert link" links, invisible to plain reads) |
| `set_link` | write one cell as text hyperlinked to a URL (rich text, like Insert link in the UI); plain writes to a linked cell strip the link. Takes `cell` (one A1 cell, like `F305`) with `text` and `url`, not `range` |
| `read_notes` | cell text + each cell's NOTE for an A1 range (the "Insert note" annotation, invisible to plain reads) |
| `set_note` | set one cell's NOTE, leaving its value and formatting alone; empty/null note clears it. Takes `cell` (one A1 cell, like `M313`) and `note`, not `range`. NOT threaded comments, which need the Drive API and aren't available here |
| `attach_to_event` | attach a Drive file to a Calendar event (allowlisted calendars only, currently you@example.com); pass `share_with`, since API attachments are not auto-shared |
| `strip_meet` | remove the Google Meet conference from a Calendar event (allowlisted calendars only) |

### Google Docs ops (ported from the work twin 2026-09-04)

Every doc op takes `doc_id` (the long id from the Doc's URL). Elements are addressed by their index among the body's direct children, as returned by `doc_get_text`. Every mutating op except `doc_replace_text` and `doc_set_link` requires a `contains` guard: the target element's current text must contain it, or the op refuses. Re-run `doc_get_text` after any insert or delete, because indices shift.

| op | what it does |
|---|---|
| `doc_get_text` | body children as `{index, type, text}` (text capped at 3000 chars each); optional `contains` filter (case-sensitive) returns only matching elements |
| `doc_replace_text` | literal find-and-replace across the body; keeps the matched run's formatting; `expect_count` refuses the whole op if the occurrence count differs. Best tool for most edits. |
| `doc_replace_paragraph` | replace the full text of the element at `index` (guarded by `contains`); paragraph attributes kept, inline formatting reset |
| `doc_insert_paragraph_after` | insert a new paragraph after the PARAGRAPH at `index` (guarded by `contains`), copying its attributes |
| `doc_delete_paragraph` | remove the element at `index` (guarded by `contains`); old text goes to the audit log |
| `doc_set_text_style` | `copy_style_from: <index>` copies a reference element's text attributes (font, size, colour, bold...) and paragraph attributes (spacing, indents, alignment) onto the element at `index` (guarded by `contains`); explicit `bold`, `italic`, `underline`, `foreground_color`, `font_family`, `font_size` apply afterwards. Always run this after `doc_insert_paragraph_after`, pointing at a plain body paragraph. |
| `doc_set_link` | set the hyperlink (`url`, or `null` to remove) on every literal occurrence of `find`; `expect_count` refuses on a count mismatch; `foreground_color` (for example `#1155cc`) colors only the matched text |

`doc_get_text` also accepts `with_links: true` (adds a `links` array, `{text, url}`, per element: the only way to see where a URL's text actually points) and `with_style: true` (adds `style: {paragraph, text}` per element, for comparing an edited paragraph against its neighbours).

Docs caveats, learned on the work twin 2026-09-04 and confirmed here on a throwaway test Doc the same day: `doc_replace_text` keeps the hyperlink attribute of the matched run, so replacing a URL's text does not change where it links (check with `with_links`, fix with `doc_set_link`). `doc_insert_paragraph_after` copies attributes imperfectly (on the work account's DPA template the new paragraph came out bold, black, and with default spacing next to navy 10.5pt Arial neighbours; on the personal test Doc it lost the neighbour's spacing and indent attributes); always follow it with `doc_set_text_style` using `copy_style_from` a plain body paragraph, then confirm with `with_style` that the two elements' `style` objects are identical. `copy_style_from` can only copy attributes the reference paragraph has set explicitly; if the neighbour uses document defaults, the text attributes it copies are empty. `with_style` reports only the attributes set explicitly on the element's first character, so an empty `text` style means "no explicit attributes", not "default appearance": on the personal test Doc, a paragraph whose text had been replaced with `doc_replace_paragraph` next to a styled neighbour rendered bold navy Arial 11 in the Docs UI while `with_style` returned `{}` for it. When appearance matters, open the Doc in the browser and check. Paragraphs that look separate in the Drive connector's rendering can be one element with line breaks, so read `doc_get_text` before choosing an insert point. A lost reply does not mean the write failed (see "Call pattern"): `gws_call.py` resends the ops that are safe to send twice, and for the others, re-read the doc before sending again.

## Rules

1. **Read before you write.** `get_headers` (or `read_range`) first for sheets, `doc_get_text` first for docs; never write to a range or element you haven't looked at this session.
2. **Show the user the proposed write and get their OK before `clear_range` or any write that overwrites non-empty cells.** A write into empty cells (`write_range`, `set_cell`, `add_row`, `append_rows`, `set_link`, `set_note`) can proceed when the task already authorizes it, as `/cat-food-log` does for the day's row; read the target first so you know the cells are empty.
3. **Verify after writing**: re-read the range (or check the op's returned `old_value`/`new_value`) and confirm to the user what changed.
4. Prefer `set_cell`/`add_row` for header-keyed checklist sheets (they validate headers and refuse ambiguity); use `write_range`/`append_rows` for everything else.
5. Formula guard: values starting with `=` are rejected unless you pass `allow_formulas: true`. `gws_call.py` also refuses, before sending, a value with spaces or a full-width sign before the `=`, or with `+`, `-` or `@` right before a function call (`+SUM(`), since Sheets may read those as formulas too. Only pass it when a formula is genuinely intended (e.g. `HYPERLINK`).
6. Dates: write them as display strings in the sheet's existing format (e.g. `1/25/2027`); Sheets parses them into real dates.
7. Every mutation (sheet or doc) is auto-logged (with old values) to the "Claude Sheets Audit (gsheets-personal)" spreadsheet, which sits with the script in your Drive; mention this if the user worries about an overwrite.
8. Caps: reads ≤ 20,000 cells, writes ≤ 5,000 cells per call; `doc_get_text` output ≤ 200,000 chars (use `contains` to narrow). Split larger jobs.
9. This path can't do everything (no row inserts, tab creation, formatting, comments, filters for sheets; no tables, images, or partial-run formatting for docs). If a task needs an op that doesn't exist, use the Sheets or Docs connector when the session has it (their batch-update tools cover row inserts, formatting, new tabs, filters, partial-cell links, and doc tables and text styles). Otherwise tell the user and propose adding the op to `Code.gs` (they redeploy; URL stays the same). Don't fall back to Claude in Chrome without asking.
10. Pass `expect_count` with `doc_replace_text` and `doc_set_link`, set to the count `doc_get_text` showed. Without it, every occurrence changes.

## Reading (no write needed)

Use the Google Drive connector (`read_file_content`, which can include comments) for read-only work on sheets and docs when it's connected to the personal account (verified 2026-08-27 and again 2026-09-04 in the user's you@example.com Claude Code environment; check `list_recent_files` or `search_files` owners if unsure, since which account a connector is signed into varies by environment). It shows only about the first 15 rows of each tab and runs the tabs together without their names. For exact cells, formats, links or notes, the Sheets connector's `get_values` and `get_spreadsheet` (with `includeGridData` and a `fields` mask) work too, and the Docs connector's `read_doc` returns a doc's full structure, suggestions included. `read_range` here works for any personal-account sheet regardless, and is handy when you need exact cell coordinates, formulas, or a fresh read immediately after a write; `doc_get_text` when you need element indices or a fresh read after a doc write.

## Related

- First consumer of the Sheets ops: `~/.claude/skills/cat-food-log/` (Cat Food & Weight Log; uses `write_range`, `set_link`, `set_note`).
- `~/.claude/scheduled-tasks/reach-podcast-guests-sync/reach_sync.py` imports `scripts/gws_call.py`. If the client moves or its `call()` signature changes, update that script too.
- Deploy/redeploy/revoke instructions: `apps-script/SETUP.md`.
