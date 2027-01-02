#!/usr/bin/env python3
"""List the Reflect & Improve loops whose fixed rules look out of step with spec.md.

Every loop has two kinds of text. The tailored part (where the log lives, how
often it synthesizes, what friction to watch for) differs from skill to skill
on purpose, and this script never judges it. The fixed part is the same
everywhere: the rules in spec.md that RULES below names. Those are what this
script looks for.

It reads the rule file of every skill in ~/.claude/skills and every task in
~/.claude/scheduled-tasks, plus each path listed in extra-rule-files.txt next
to SKILL.md. A loop that leaves a rule out on purpose can be listed in
known-exceptions.txt (name: rule, rule  # why), and that rule is then listed as
left out on purpose, not raised. For each one it finds the loop's text (a "Reflect & improve"
heading, or a numbered step that starts with those words in bold) and the
header of the loop's log, and looks for each rule in either place.

A rule reported as missing is a lead, not a finding. Loops are worded
differently on purpose, and this script matches wording. Read the loop's text
before reporting a rule as missing: `--show NAME` prints it.

It also reads each log for the date of its newest note, since a loop can carry
every rule and still have stopped writing. A log is reported as quiet when a
scheduled task has run since its newest note, or when a skill's newest note is
over QUIET_DAYS old. That is a lead too: the loop stopped firing, or the skill
is no longer used.

Usage:
  check_loops.py                 every loop
  check_loops.py NAME [NAME...]  only these skills or tasks
  check_loops.py --file PATH     one rule file anywhere, such as a project skill's SKILL.md
  check_loops.py --show NAME     the loop text and log header of one, as read
  check_loops.py --json          the full result as JSON

It reads files and prints. It changes nothing.
"""
import glob
import json
import os
import re
import sys
from datetime import date, datetime

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
EXTRA = os.path.join(SKILL_DIR, "extra-rule-files.txt")
EXCEPTIONS = os.path.join(SKILL_DIR, "known-exceptions.txt")

# Skills about the loop itself. They describe logs at length and keep none.
NOT_LOOPS = {"reflect-and-improve", "improvement-log-review"}

# The start of a full path in running text: "~/..." or "/word...", not the slash inside "data/log.md".
ABS = r"((?:(?<![\w.~/-])/(?=[A-Za-z])|~/)"
# A log whose header says the loop moved somewhere else (to a cloud routine, say) is a frozen copy.
FROZEN = re.compile(r"\bfrozen\b[^\n]{0,80}(20\d\d|moved)|do not review or edit this copy", re.I)

QUIET_DAYS = 90
NEW_DAYS = 30            # a log this young with no note yet is new, not quiet          # a hand-run skill's log with no note in this long is reported as quiet
TASK_SLACK_DAYS = 1      # a task's note may be dated a day off its run (time zones, a run past midnight)

LOOP_WORDS = re.compile(r"reflect\s*(?:&|and)\s*improve", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
# A step that starts with the words: "7. **Reflect & improve (...)**", "8. Reflect & improve (...)",
# "STEP 6 - REFLECT & IMPROVE". A line that only mentions the loop further in is not a start.
STEP_START = re.compile(r"^(\s*)(\d+\.|[-*])?\s*(?:\*\*)?\s*(step\s+\d+\s*\W{1,3}\s*)?reflect\s*(?:&|and)\s*improve", re.I)
NO_LOOP = re.compile(r"\bno (reflect|improvement)", re.I)

# name, where to look ("loop", "header" or "either"), pattern, what spec.md asks for
RULES = [
    ("suggest-only", "either",
     r"suggest[- ]only|never edits? (itself|its own|this)|never edit this|not edit (itself|its own|this)"
     r"|only (log|write)s? suggestions|you propose; you never apply|never change[s]? (its|this)",
     "rule 1: the skill never edits itself; it only writes suggestions"),
    ("last-step", "loop",
     r"last (step|thing)|final step|end of (every|each) (run|audit|invocation|session)"
     r"|after the (report|checks|status call|audit)|before (writing |sending |you send )?the (reply|report)|every run does"
     r"|after every run",
     "rule 2: the reflection is the last step of every run"),
    ("runs-when-failed", "either",
     r"(fail\w*|stop\w*|error\w*)[^.]{0,80}(early|partway)|even (when|if) (a|the) run"
     r"|includ\w+ (a run|runs|one) that|run failed|runs? (when|if|on)[^.]{0,80}(error|fail|stop)"
     r"|even (when|if) [^.]{0,40}(fail|stop|error)|gets (a|its) note (the same way|anyway)",
     "rule 2: it also runs when a run fails or stops early"),
    ("note-every-run", "loop",
     r"(every|each) (run|audit|invocation|session|time|walk-through|call|email|request|search)",
     "rule C: a one to three line friction note on every run"),
    ("no-friction-entry", "either",
     r"no notable friction|nothing notable|no friction",
     'rule C: "No notable friction" is a valid entry'),
    ("review-tag", "either",
     r"AWAITING REVIEW",
     "rule C: synthesis proposals are tagged STATUS: AWAITING REVIEW and not applied"),
    ("closed-items", "either",
     # The statuses in capitals, or a sentence about closed items. The archiving rule also says
     # "applied ... DECLINED" and "not proposed again", so neither phrase counts on its own.
     r"(?-i:APPLIED)[\s\S]{0,400}(?-i:DECLINED)|\bclosed\b[^.]{0,160}(propos|re-?rais)"
     r"|re-?(rais|propos)\w* (a |any |it)|reviewed and closed",
     "rule C: closed statuses are defined and a closed item is not proposed again"),
    ("header-entry-order", "header",
     r"new entries|newest|at the top|on top",
     "rule A: the log's header says where new entries go"),
    ("header-archiving", "either",
     r"archiv",
     "rule G: the log's header carries the archiving rule"),
]


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def loop_text(text):
    """The loop's own text: every section headed "Reflect & improve" and every
    numbered step, bullet or "STEP N" line that starts with those words."""
    lines = text.splitlines()
    blocks, fenced, i = [], False, 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            fenced = not fenced
            i += 1
            continue
        if fenced:
            i += 1
            continue
        h = HEADING.match(line)
        if h and LOOP_WORDS.search(h.group(2)):
            level, j, inner = len(h.group(1)), i + 1, False
            while j < len(lines):
                if lines[j].lstrip().startswith("```"):
                    inner = not inner
                h2 = HEADING.match(lines[j]) if not inner else None
                if h2 and len(h2.group(1)) <= level:
                    break
                j += 1
            blocks.append("\n".join(lines[i:j]))
            i = j
            continue
        b = STEP_START.match(line)
        if b:
            indent, marker, step, j = len(b.group(1)), b.group(2), b.group(3), i + 1
            while j < len(lines):
                nxt = lines[j]
                if HEADING.match(nxt):
                    break
                same = r"\d+\." if marker and marker[0].isdigit() else r"[-*]"
                if marker and re.match(r"^\s{0,%d}%s\s" % (indent, same), nxt):
                    break
                if re.match(r"^[A-Z][A-Z0-9 &/,'()-]{4,}:?\s*$", nxt):   # an all-caps section label
                    break
                if step and re.match(r"^\s*step\s+\d+", nxt, re.I):
                    break
                j += 1
            blocks.append("\n".join(lines[i:j]))
            i = j
            continue
        i += 1
    return "\n\n".join(blocks)


def log_candidates(text):
    """Paths in the text that look like the loop's log, most specific first."""
    found = []
    for m in re.finditer(r"`([^`\n]*improvement-log[^`\n]*\.md)`", text):
        found.append(m.group(1))
    for m in re.finditer(ABS + r"[^\n`]*?improvement-log[\w-]*\.md)", text):
        found.append(m.group(1))
    out = []
    for p in found:
        p = p.strip()
        if "archive" in os.path.basename(p) or p in out:
            continue
        out.append(p)
    return out


def named_folders(text):
    """Folders the rule file names by full path: a path that is a folder, or the folder of a file.
    A path with spaces in it is not quoted in most rule files, so each candidate runs to the
    end of its line and is shortened a word at a time until it names something that exists."""
    out = []
    start = re.compile(r"(?<![\w.~/-])/(?=[A-Za-z])|~/")
    for line in text.splitlines():
        for m in start.finditer(line):
            rest = re.split(r"[`\"<>|]", line[m.start():])[0]
            while rest:
                hit = next((q for q in (os.path.expanduser(rest.rstrip(" /")), os.path.expanduser(rest.rstrip(" .,;:)'/")))
                            if q and os.path.exists(q)), None)
                if hit:
                    d = hit if os.path.isdir(hit) else os.path.dirname(hit)
                    if d not in out and d not in ("/", HOME):
                        out.append(d)
                    break
                if " " not in rest.rstrip():
                    break
                rest = rest.rstrip()[:rest.rstrip().rindex(" ")]
    return out


def find_log(rule_file, loop, whole):
    """The loop's log on this Mac, or None. A path the rule file gives in full comes
    first; a bare file name ("improvement-log.md in that folder") is tried in the rule
    file's own folder, then in each folder the rule file names."""
    folder = os.path.dirname(rule_file)
    stated = log_candidates(loop) + [p for p in log_candidates(whole) if p not in log_candidates(loop)]
    tries, relative = [], []
    for p in stated:
        if p.startswith("~"):
            tries.append(os.path.expanduser(p))
        elif p.startswith("/"):
            tries.append(p)
        else:
            relative.append(re.sub(r"^\$\{?\w+\}?/", "", p))   # "$BASE/improvement-log.md"
    roots = [folder]
    d = folder
    while d != os.path.dirname(d):          # the project a ".claude/skills/..." rule file belongs to
        if os.path.basename(d) == ".claude":
            roots.append(os.path.dirname(d))
            break
        d = os.path.dirname(d)
    roots += named_folders(whole)
    for p in relative:
        tries += [os.path.join(r, p) for r in roots] + [os.path.join(r, os.path.basename(p)) for r in roots]
        tries.append(os.path.join(folder, "data", os.path.basename(p)))
    tries += [os.path.join(folder, "improvement-log.md"), os.path.join(folder, "data", "improvement-log.md")]
    for p in tries:
        if os.path.isfile(p):
            return p
    return None


def log_header(path):
    """The log's text above its first entry."""
    text = read(path) or ""
    text = text[:20000]
    # Only a marker on its own line counts: a header can quote it in a sentence.
    m = re.search(r"^[ \t]*<!--[^\n]*new entries[^\n]*-->", text, re.I | re.M)
    if m:
        return text[:m.end()]
    # No marker: the header ends at the first entry, which is a dated heading or a line
    # that starts with a date ("**2026-12-09, review**", "- 2026-12-09: ...").
    m = re.search(r"(?m)^(#{2,4}\s+.*20\d\d|\s*(?:[-*]\s+)?\**20\d\d-\d\d-\d\d)", text)
    return text[:m.start()] if m else text[:6000]


def log_activity(path):
    """(number of dated notes, date of the newest one or None) for a log."""
    text = read(path) or ""
    days = re.findall(r"(?m)^#{2,4}\s+.*?(20\d\d-\d\d-\d\d)", text)
    days += re.findall(r"(?m)^\s*(?:[-*]\s+)?\**(20\d\d-\d\d-\d\d)", text)
    good = []
    for d in days:
        try:
            good.append(date.fromisoformat(d))
        except ValueError:
            pass
    return len(good), (max(good) if good else None)


def task_records():
    """{task id: (enabled, date it last ran or None)} from the desktop app's own records. Read only."""
    out = {}
    pattern = os.path.join(HOME, "Library", "Application Support", "Claude*", "claude-code-sessions", "*", "*", "scheduled-tasks.json")
    for f in glob.glob(pattern):
        try:
            tasks = json.load(open(f, encoding="utf-8")).get("scheduledTasks", [])
        except (OSError, ValueError):
            continue
        for t in tasks:
            ran = None
            try:
                ran = datetime.fromisoformat(str(t.get("lastRunAt", "")).replace("Z", "+00:00")).astimezone().date()
            except ValueError:
                pass
            out[t.get("id")] = (bool(t.get("enabled")), ran)
    return out


def quiet_reason(kind, name, notes, newest, tasks, age_days=None):
    """Why this log looks quiet, or None."""
    today = date.today()
    if kind == "task":
        enabled, ran = tasks.get(name, (False, None))
        if not enabled:
            return None   # a paused task writes nothing, and that is expected
        if ran and newest is None and age_days is not None and (today - ran).days >= age_days:
            return None   # its last run came before the log existed, as just after /reflect-and-improve add
        if ran and (newest is None or (ran - newest).days > TASK_SLACK_DAYS):
            return f"the task ran {ran}, newest note {newest or 'none'}"
        return None
    if newest is None:
        return "no dated note in the log" if age_days is None or age_days > NEW_DAYS else None
    age = (today - newest).days
    return f"newest note {newest}, {age} days ago" if age > QUIET_DAYS else None


def known_exceptions():
    """{name: {rule: reason}} from known-exceptions.txt: loops that leave a rule out on purpose."""
    out = {}
    for line in (read(EXCEPTIONS) or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        body, _, reason = line.partition("#")
        name, _, rules = body.partition(":")
        for rule in rules.split(","):
            if rule.strip():
                out.setdefault(name.strip(), {})[rule.strip()] = reason.strip()
    return out


def rule_files():
    out = []
    for kind, pattern in (("skill", "skills/*/SKILL.md"), ("task", "scheduled-tasks/*/SKILL.md")):
        for f in sorted(glob.glob(os.path.join(HOME, ".claude", pattern))):
            out.append((kind, os.path.basename(os.path.dirname(f)), f))
    for line in (read(EXTRA) or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        path = os.path.expanduser(line)
        base = os.path.basename(path)
        name = os.path.basename(os.path.dirname(path)) if base == "SKILL.md" else os.path.splitext(base)[0]
        out.append(("extra", name, path))
    return out


def check(kind, name, path, tasks=None):
    text = read(path)
    if text is None:
        return {"kind": kind, "name": name, "file": path, "state": "unreadable"}
    loop = loop_text(text)
    if not loop:
        mention = next((l.strip() for l in text.splitlines()
                        if (LOOP_WORDS.search(l) or re.search(r"improvement-log[\w-]*\.md", l))
                        and not NO_LOOP.search(l) and not l.startswith(("name:", "description:"))), None)
        state = "elsewhere" if mention else "none"
        return {"kind": kind, "name": name, "file": path, "state": state, "pointer": (mention or "")[:200]}
    log = find_log(path, loop, text)
    header = log_header(log) if log else ""
    if log and FROZEN.search(header[:1500]):
        line = next((l.strip() for l in header.splitlines() if FROZEN.search(l)), "")
        return {"kind": kind, "name": name, "file": path, "state": "frozen", "pointer": line[:200], "log": log}
    missing, unknown = [], []
    for rule, where, pattern, _ in RULES:
        if where == "header" and not log:
            unknown.append(rule)
            continue
        hay = {"loop": loop, "header": header, "either": loop + "\n" + header}[where]
        hay = re.sub(r"\s+", " ", hay)   # a rule's words can wrap across lines
        if not re.search(pattern, hay, re.I):
            missing.append(rule)
    if not log:
        missing.append("log-found")
    allowed = known_exceptions().get(name, {})
    on_purpose = {m: allowed[m] for m in missing if m in allowed}
    if "log-found" in on_purpose:           # the log is somewhere the script cannot read, so its header is not judged
        on_purpose.update({m: allowed["log-found"] for m in missing if m.startswith("header-")})
    missing = [m for m in missing if m not in on_purpose]
    notes, newest = log_activity(log) if log else (0, None)
    age_days = None
    if log:
        st = os.stat(log)
        born = getattr(st, "st_birthtime", st.st_mtime)
        age_days = (date.today() - date.fromtimestamp(born)).days
    quiet = quiet_reason(kind, name, notes, newest, tasks or {}, age_days) if log else None
    return {"kind": kind, "name": name, "file": path, "state": "behind" if missing else "ok",
            "missing": missing, "unknown": unknown, "log": log, "loop_words": len(loop.split()),
            "notes": notes, "newest_note": newest.isoformat() if newest else None, "quiet": quiet,
            "on_purpose": on_purpose,
            "_loop": loop, "_header": header}


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    as_json = "--json" in args
    show = "--show" in args
    one_file = None
    names, i = [], 0
    while i < len(args):
        a = args[i]
        if a == "--file":
            if i + 1 >= len(args):
                print("usage: --file needs a path", file=sys.stderr)
                return 2
            one_file = os.path.expanduser(args[i + 1])
            i += 2
            continue
        if not a.startswith("--"):
            names.append(a)
        i += 1
    if show and len(names) != 1 and not one_file:
        print("usage: check_loops.py --show NAME", file=sys.stderr)
        return 2
    tasks = {} if one_file else task_records()
    results = []
    if one_file:
        base = os.path.basename(one_file)
        label = os.path.basename(os.path.dirname(one_file)) if base == "SKILL.md" else os.path.splitext(base)[0]
        results.append(check("file", label, one_file, tasks))
        names = []
    else:
        for kind, name, path in rule_files():
            if name in NOT_LOOPS or (names and name not in names):
                continue
            results.append(check(kind, name, path, tasks))
    for n in names:
        if not any(r["name"] == n for r in results):
            print(f"No skill, task or extra rule file named {n}.", file=sys.stderr)
    # A task that hands its loop to a skill or an instructions file: judge that loop's log by the
    # task's own runs, as for a task whose loop is in its own SKILL.md.
    for t in [r for r in results if r["kind"] == "task" and r["state"] == "elsewhere"]:
        enabled, ran = tasks.get(t["name"], (False, None))
        text = read(t["file"]) or ""
        named = lambda p: p in text or p.replace(HOME, "~", 1) in text
        for r in results:
            if (not enabled or not ran or r["state"] not in ("ok", "behind") or not r.get("log")
                    or r["file"] == t["file"]):
                continue
            base = os.path.basename(r["file"])
            if not (named(r["file"]) or (base != "SKILL.md" and named(os.path.dirname(r["file"])) and base in text)):
                continue
            newest = date.fromisoformat(r["newest_note"]) if r["newest_note"] else None
            if newest is None:
                st = os.stat(r["log"])
                if ran <= date.fromtimestamp(getattr(st, "st_birthtime", st.st_mtime)):
                    continue   # the task last ran before this log existed, as just after /reflect-and-improve add
            if newest is None or (ran - newest).days > TASK_SLACK_DAYS:
                r["quiet"] = f"task {t['name']} ran {ran}, newest note {newest or 'none'}"

    if show:
        for r in results:
            print(f"{r['kind']} {r['name']}: {r['state']}\nrule file: {r['file']}")
            if r["state"] in ("ok", "behind"):
                print(f"log: {r['log'] or 'not found on this Mac'}")
                print(f"looks missing: {', '.join(r['missing']) or 'nothing'}")
                if r.get("on_purpose"):
                    print(f"left out on purpose: {', '.join(r['on_purpose'])}")
                print(f"dated notes: {r['notes']}, newest {r['newest_note'] or 'none'}" + (f" (QUIET: {r['quiet']})" if r["quiet"] else ""))
                print("\n----- loop text -----\n" + r["_loop"])
                print("\n----- log header -----\n" + (r["_header"] or "(no log read)"))
            elif r["state"] == "frozen":
                print(f"log: {r['log']}\nfrozen: {r['pointer']}")
            elif r.get("pointer"):
                print("mentions a log here: " + r["pointer"])
        return 0

    for r in results:
        r.pop("_loop", None)
        r.pop("_header", None)
    if as_json:
        print(json.dumps(results, indent=1))
        return 0

    by = lambda s: [r for r in results if r["state"] == s]
    ok, behind, elsewhere, none, frozen = by("ok"), by("behind"), by("elsewhere"), by("none"), by("frozen")
    print(f"Reflect & Improve check, {date.today().isoformat()}")
    quiet = [r for r in ok + behind if r.get("quiet")]
    print(f"Rule files read: {len(results)} | loops: {len(ok) + len(behind)} | all rules found: {len(ok)} "
          f"| a rule looks missing: {len(behind)} | quiet logs: {len(quiet)} "
          f"| loop kept elsewhere: {len(elsewhere)} | frozen copy: {len(frozen)} | no loop: {len(none)}")
    if behind:
        print("\nA RULE LOOKS MISSING (a lead: read the loop with --show NAME before reporting it)")
        width = max(len(r["name"]) for r in behind)
        for r in sorted(behind, key=lambda r: (r["kind"], r["name"])):
            print(f"  {r['kind']:5} {r['name']:{width}}  {', '.join(r['missing'])}")
        counts = {}
        for r in behind:
            for m in r["missing"]:
                counts[m] = counts.get(m, 0) + 1
        print("\nBy rule: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
        print("\nWhat each rule name means:")
        for rule, _, _, meaning in RULES:
            if rule in counts:
                print(f"  {rule}: {meaning}")
        if "log-found" in counts:
            print("  log-found: the log file exists on this Mac (a log kept in a task tracker or a cloud repo will not)")
    if quiet:
        print("\nQUIET LOGS (a lead: the loop stopped writing notes, or the skill is no longer used)")
        width = max(len(r["name"]) for r in quiet)
        for r in sorted(quiet, key=lambda r: (r["kind"], r["name"])):
            print(f"  {r['kind']:5} {r['name']:{width}}  {r['quiet']}")
    if elsewhere:
        print("\nLOOP KEPT ELSEWHERE (not checked: the rules are in the file this line names)")
        for r in sorted(elsewhere, key=lambda r: (r["kind"], r["name"])):
            print(f"  {r['kind']:5} {r['name']}: {r['pointer'][:150]}")
    purposeful = [r for r in ok + behind if r.get("on_purpose")]
    if purposeful:
        print("\nLEFT OUT ON PURPOSE (recorded in known-exceptions.txt, so not raised)")
        for r in sorted(purposeful, key=lambda r: (r["kind"], r["name"])):
            why = "; ".join(sorted(set(r["on_purpose"].values())))
            print(f"  {r['kind']:5} {r['name']}: {', '.join(r['on_purpose'])}. {why}"[:230])
    if frozen:
        print("\nFROZEN COPIES (not checked: the log's header says the loop moved)")
        for r in sorted(frozen, key=lambda r: (r["kind"], r["name"])):
            print(f"  {r['kind']:5} {r['name']}: {r['pointer'][:150]}")
    for r in by("unreadable"):
        print(f"\nCould not read {r['file']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
