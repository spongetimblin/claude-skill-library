#!/usr/bin/env python3
"""List backticked paths in a CLAUDE.md that resolve to nothing in its repo.

Usage: python3 claude-md-paths.py <repo dir> [extra base dir ...]
Run from anywhere. Reads only.
A token is each whitespace-separated word inside a one-line backticked
span, with anything up to a "=" dropped (`FOO=/x cmd a/b.py` gives /x, cmd
and a/b.py). A token counts as a path when it holds a "/" or ends in a code or doc
extension. It is found when it exists under the repo root or one of the
extra base dirs, or when a tracked file ends with it; a path starting with ~
is checked under the home folder. A whole span that starts with ~/ or / and
holds a space (a path under "My Drive") counts as found when it exists as
written; otherwise it is split like any other span. Routes (/friends),
URL schemes and naming templates show up as "missing" and need a look by hand.
"""
import os, re, subprocess, sys

root = os.path.abspath(sys.argv[1])
bases = [""] + [b.rstrip("/") + "/" for b in sys.argv[2:]]
text = open(os.path.join(root, "CLAUDE.md")).read()
spans = re.findall(r"`([^`\n]+)`", text)
# A span that is one existing path with spaces in it (a synced drive folder, say) counts as found, so its
# words are not reported one by one. A spaced span that does not exist is split as before.
whole = {s for s in spans if " " in s.strip() and s.strip().startswith(("~/", "/"))
         and os.path.exists(os.path.expanduser(s.strip().rstrip(".,;:)")))}
tokens = set(w.rsplit("=", 1)[-1] for span in spans if span not in whole for w in span.split())
ext = r"\.(ts|tsx|mjs|js|sql|md|sh|json|swift|toml|py|kt|xml|plist|gradle|css|yml|yaml)$"
cands = sorted(t for t in tokens if "/" in t or re.search(ext, t))
tracked = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split("\n")
missing = []
for c in cands:
    c = c.rstrip(".,;:)")
    if c.startswith(("http", "$", "@", "--")) or "*" in c or "<" in c:
        continue
    if c.startswith("~"):
        if not os.path.exists(os.path.expanduser(c)):
            missing.append(c)
        continue
    if any(os.path.exists(os.path.join(root, b + c)) for b in bases):
        continue
    if any(f == c or f.endswith("/" + c) for f in tracked):
        continue
    missing.append(c)
print(f"{len(cands)} path-like tokens, {len(missing)} not found:")
print("\n".join(missing))
