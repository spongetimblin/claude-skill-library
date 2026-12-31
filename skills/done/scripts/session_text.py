#!/usr/bin/env python3
"""Print the turns of this Claude Code session that were summarized out of context.

A long session's context replaces its early turns with a summary, so a request or
promise made there can be missing when /done runs. The transcript still has them,
but it can be over 100 MB, nearly all of it tool output. This prints only the
user's and Claude's own words, in order, up to the last summary; anything after
that is still in context. Standard library only.

    python3 session_text.py                 this session
    python3 session_text.py PATH.jsonl      another transcript
    python3 session_text.py --all           every turn, not only the summarized ones
    python3 session_text.py --max-chars N   longest text kept per message of Claude's (800); the user's are kept whole
    python3 session_text.py --out FILE      where to save the text if it is too long to print
    python3 session_text.py --at "2026-11-21 13:33"
                                            each message at that time, in full with nothing cut
                                            (copy the time from the line the message was printed on)
    python3 session_text.py --since "2026-12-20"
                                            only the turns from that local date or time on, for a
                                            repeat check in a long session (with --all, every such
                                            turn, not only the summarized ones)

Text longer than PRINT_LIMIT characters is saved to a file instead (--out, or a file in
the system's temporary folder), and only the user's own messages are printed, one short
line each, followed by the file's path. Read or grep the file for the rest.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"
SKIP_TAGS = re.compile(r"<(system-reminder|task-notification|ci-monitor-event|side-sessions-event|bash-stdout|bash-stderr|local-command-stdout|local-command-stderr)\b.*?</\1>", re.S)
PRINT_LIMIT = 20000   # above this, a tool's display cuts the output, so save it to a file
LIST_CHARS = 120      # longest line kept per user message in the short list


def find_transcript():
    session_id = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not session_id:
        sys.exit("CLAUDE_CODE_SESSION_ID is not set. Pass the transcript's path instead.")
    # Moving a session to another folder leaves a stale copy under the old folder.
    matches = sorted(PROJECTS.glob(f"*/{session_id}.jsonl"), key=lambda p: p.stat().st_mtime)
    if not matches:
        sys.exit(f"No transcript for session {session_id} under {PROJECTS}.")
    return matches[-1]


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def card_answers(entry):
    """What the user chose or typed on a question card, with each question. The app stores
    both only in the card tool's result, so they are in no message text."""
    made = entry.get("toolUseResult")
    answers = made.get("answers") if entry.get("type") == "user" and isinstance(made, dict) else None
    out = []
    for question, answer in (answers if isinstance(answers, dict) else {}).items():
        answer = ", ".join(map(str, answer)) if isinstance(answer, list) else answer
        if isinstance(answer, str) and answer.strip():
            out.append(f'Answering "{question.strip()}": {answer.strip()}')
    return "\n".join(out)


def queued_text(entry):
    """A message the user typed while Claude was working. The app stores it as a
    queued_command attachment, not a user record. Task notifications and anything the
    app marks as not typed by a person come back empty."""
    queued = entry.get("attachment") or {}
    if queued.get("type") != "queued_command" or queued.get("commandMode") != "prompt" or queued.get("isMeta"):
        return ""
    origin = queued.get("origin")
    if isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
        return ""
    return SKIP_TAGS.sub("", text_of(queued.get("prompt"))).strip()


def shorten(text, limit):
    if len(text) <= limit:
        return text
    head, tail = limit * 2 // 3, limit // 3
    return f"{text[:head]}\n[... {len(text) - head - tail} characters cut ...]\n{text[-tail:]}"


def one_line(text, width):
    """One line of at most width characters, keeping the start and the end, where an ask often is."""
    line = " ".join(text.split())
    if len(line) <= width:
        return line
    tail = width // 3
    return f"{line[:width - tail - 7]} [...] {line[-tail:]}"


def local_time(stamp):
    """The transcript's times are UTC; show this Mac's local time, so "today" and "tomorrow" read right."""
    try:
        return datetime.strptime(stamp, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    except ValueError:
        return stamp


def main():
    parser = argparse.ArgumentParser(description="Print what was said in a Claude Code session.")
    parser.add_argument("path", nargs="?", type=Path, help="a transcript; default is this session's")
    parser.add_argument("--all", action="store_true", help="print every turn")
    parser.add_argument("--max-chars", type=int, default=800)
    parser.add_argument("--out", type=Path, help="file for the text when it is too long to print")
    parser.add_argument("--at", metavar="TIME", help='print in full each message whose printed time starts with TIME, such as "2026-11-21 13:33"')
    parser.add_argument("--since", metavar="TIME", help='only turns from this local date or time on, such as "2026-12-20" or "2026-12-20 14:00"')
    args = parser.parse_args()

    turns = []
    last_summary = 0
    path = args.path or find_transcript()
    with open(path, errors="replace") as transcript:
        for line in transcript:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if entry.get("subtype") == "compact_boundary":
                last_summary = len(turns)
            if entry.get("type") == "attachment" and not entry.get("isSidechain"):
                text = queued_text(entry)
                if text:
                    turns.append((entry.get("timestamp", "")[:16], "USER", text))
                continue
            if entry.get("type") not in ("user", "assistant"):
                continue
            if entry.get("isSidechain") or entry.get("isMeta") or entry.get("isCompactSummary"):
                continue
            text = SKIP_TAGS.sub("", text_of(entry.get("message", {}).get("content"))).strip() or card_answers(entry)
            if text:
                turns.append((entry.get("timestamp", "")[:16], entry["type"].upper(), text))

    if args.at:
        # One message in full, from anywhere in the session: shorten() cuts the middle of a long one.
        hits = [(local_time(stamp), role, text) for stamp, role, text in turns]
        hits = [hit for hit in hits if hit[0].startswith(args.at.strip())]
        if not hits:
            sys.exit(f'No message whose time starts with "{args.at}". Copy the time from the line it was printed on.')
        whole = "\n".join(f"[{stamp}] {role}: {text}\n" for stamp, role, text in hits)
        if len(whole) <= PRINT_LIMIT:
            print(whole)
            return
        base = args.out or Path(tempfile.gettempdir()) / f"session-text-{path.stem}.txt"
        out = base.with_name(f"{base.stem}-at{base.suffix}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(whole + "\n", encoding="utf-8")
        print(f"{len(whole):,} characters is too long to print, so the {len(hits)} message(s) are saved in:\n{out}")
        return

    shown = turns if args.all else turns[:last_summary]
    shown = [(local_time(stamp), role, text) for stamp, role, text in shown]
    if not shown:
        print("Nothing in this session was summarized, so every turn is already in context.")
        return
    if args.since:
        # Local times print as "YYYY-MM-DD HH:MM TZ", so comparing the text compares the times.
        shown = [turn for turn in shown if turn[0] >= args.since.strip()]
        if not shown:
            print(f'No {"turn" if args.all else "summarized turn"} from "{args.since}" on.')
            return
    # The user's own messages are kept whole: a request in the middle of a long one would otherwise be in neither
    # the one-line list nor the saved file (2026-11-26 overnight review).
    full = "\n".join(f"[{stamp}] {role}: {text if role == 'USER' else shorten(text, args.max_chars)}\n" for stamp, role, text in shown)
    if len(full) <= PRINT_LIMIT:
        print(full)
        return

    out = args.out or Path(tempfile.gettempdir()) / f"session-text-{path.stem}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(full + "\n", encoding="utf-8")
    users = [(stamp, text) for stamp, role, text in shown if role == "USER"]
    print(f"{len(full):,} characters is too long to print, so all {len(shown)} turns are saved in:\n{out}\n"
          f"Read or grep that file for Claude's side. The user's {len(users)} messages, one line each:\n")
    # As wide as fits under PRINT_LIMIT, from --max-chars down to LIST_CHARS.
    width = max(LIST_CHARS, args.max_chars)
    while width > LIST_CHARS and sum(len(stamp) + 4 + min(len(" ".join(t.split())), width) for stamp, t in users) > PRINT_LIMIT:
        width -= 20
    for stamp, text in users:
        print(f"[{stamp}] {one_line(text, width)}")


if __name__ == "__main__":
    main()
