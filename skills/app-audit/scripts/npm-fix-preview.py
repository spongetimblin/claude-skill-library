#!/usr/bin/env python3
"""Show what `npm audit fix` would do to an app, without touching the app.

Usage: python3 npm-fix-preview.py <folder with package.json and package-lock.json> [--save <dir>]

Reads only from the folder. Every npm command runs on copies of package.json
and package-lock.json (and .npmrc) in a temporary folder, which is removed.
Written for the app-audit skill, after `npm audit fix --dry-run`
and `npm audit fix --package-lock-only`, run inside an app, were found to
rewrite node_modules/.package-lock.json (npm's record of what is installed)
with the versions the fix would install while the old packages stayed on
disk; `npm install` then reports "up to date" (npm 11.6.2).

It prints, in order:
  1. whether npm's record agrees with the lockfile and with the versions on disk
  2. the production advisories now (`npm audit --omit=dev`)
  3. what a plain `npm audit fix` would change (production and dev)
  4. what a production-only fix (`npm audit fix --omit=dev`) would change
  5. each production advisory after that fix: cleared, moved but still
     flagged, needs a major upgrade or --force, or no fix

--save <dir> also writes plain-package-lock.json and prod-package-lock.json
there, for copying over the app's lockfile before `npm install`.
A package.json with workspaces or file: dependencies may fail on the copy;
the npm error is printed.
"""
import json, os, shutil, subprocess, sys, tempfile

args = sys.argv[1:]
save = None
if "--save" in args:
    i = args.index("--save")
    save = os.path.abspath(args[i + 1])
    del args[i:i + 2]
if len(args) != 1:
    sys.exit(__doc__)
app = os.path.abspath(args[0])
lock_path = os.path.join(app, "package-lock.json")
if not os.path.exists(lock_path):
    sys.exit(f"no package-lock.json in {app}")


def packages(path):
    return json.load(open(path))["packages"]


def short(key):
    return key.replace("node_modules/", "")


def npm(cwd, *cmd):
    return subprocess.run(["npm", *cmd], cwd=cwd, capture_output=True, text=True, timeout=300)


def audit(cwd):
    r = npm(cwd, "audit", "--omit=dev", "--json")
    try:
        return json.loads(r.stdout)["vulnerabilities"]
    except Exception:
        sys.exit(f"npm audit failed in the copy:\n{r.stdout[-600:]}\n{r.stderr[-600:]}")


def diff(old, new):
    changed = [(short(k), old[k].get("version"), new[k].get("version"), "dev" if old[k].get("dev") else "prod",
                k.rsplit("node_modules/", 1)[-1])
               for k in old if k in new and old[k].get("version") != new[k].get("version")]
    return changed, [k for k in new if k not in old], [k for k in old if k not in new]


def show(title, old, new, limit=20):
    changed, added, removed = diff(old, new)
    prod = sum(1 for c in changed if c[3] == "prod")
    print(f"\n{title}: {len(changed)} version change(s), {prod} production and {len(changed) - prod} dev; "
          f"{len(added)} lockfile entries added, {len(removed)} removed")
    for name, a, b, kind, _ in changed[:limit]:
        print(f"  {name} {a} -> {b} ({kind})")
    if len(changed) > limit:
        print(f"  ... and {len(changed) - limit} more")
    return changed


lock = packages(lock_path)

# 1. npm's record of what is installed
hidden_path = os.path.join(app, "node_modules", ".package-lock.json")
print("1. NPM'S RECORD (node_modules/.package-lock.json)")
if not os.path.exists(hidden_path):
    print("  none: no node_modules, or npm has not written one")
else:
    bad = []
    for key, rec in packages(hidden_path).items():
        if rec.get("link"):
            continue
        pj = os.path.join(app, key, "package.json")
        disk = json.load(open(pj)).get("version") if os.path.exists(pj) else "not on disk"
        if rec.get("version") != disk or rec.get("version") != lock.get(key, {}).get("version"):
            bad.append((short(key), rec.get("version"), lock.get(key, {}).get("version"), disk))
    if bad:
        print(f"  DISAGREES for {len(bad)} package(s). Do not run npm install or npm audit fix until it is put right:")
        for name, rec_v, lock_v, disk_v in bad[:20]:
            print(f"  {name}: record {rec_v} | lockfile {lock_v} | on disk {disk_v}")
    else:
        print("  agrees with the lockfile and with the versions on disk")

with tempfile.TemporaryDirectory(prefix="npm-fix-preview-") as tmp:
    dirs = {}
    for name in ("now", "plain", "prod"):
        d = dirs[name] = os.path.join(tmp, name)
        os.mkdir(d)
        for f in ("package.json", "package-lock.json", ".npmrc"):
            if os.path.exists(os.path.join(app, f)):
                shutil.copy(os.path.join(app, f), d)

    # 2. production advisories now
    before = audit(dirs["now"])
    print(f"\n2. PRODUCTION ADVISORIES NOW: {len(before)}")
    for name, v in sorted(before.items()):
        print(f"  {name} ({v['severity']}), versions {v['range']}")

    # 3 and 4. what each fix would change
    for name, extra in (("plain", []), ("prod", ["--omit=dev"])):
        r = npm(dirs[name], "audit", "fix", "--package-lock-only", *extra)
        # npm exits 1 whenever advisories remain, so only its error lines mean the fix failed.
        if r.returncode != 0 and ("npm error" in r.stderr or "npm ERR!" in r.stderr):
            sys.exit(f"npm audit fix failed in the copy:\n{r.stderr[-600:]}")
    show("3. A PLAIN `npm audit fix` WOULD CHANGE", lock, packages(os.path.join(dirs["plain"], "package-lock.json")))
    prod_lock = packages(os.path.join(dirs["prod"], "package-lock.json"))
    prod_changed = show("4. A PRODUCTION-ONLY FIX (`npm audit fix --omit=dev`) WOULD CHANGE", lock, prod_lock, limit=40)

    # 5. where each production advisory stands after the production-only fix
    after = audit(dirs["prod"])
    moved = {}
    for _, a, b, kind, package in prod_changed:
        moved.setdefault(package, []).append(b)
    print(f"\n5. PRODUCTION ADVISORIES AFTER THAT FIX: {len(after)} left")
    for name in sorted(set(before) | set(after)):
        to = f" (moves to {', '.join(moved[name])})" if name in moved else ""
        if name not in after:
            print(f"  {name}: CLEARED{to}")
            continue
        fix = after[name]["fixAvailable"]
        if isinstance(fix, dict):
            how = "a major upgrade" if fix.get("isSemVerMajor") else "outside the range package.json allows, so --force"
            state = f"still flagged; needs {fix['name']}@{fix['version']}, {how}"
        elif fix:
            state = "still flagged, though npm prints \"fix available\""
        else:
            state = "still flagged; no fix available"
        new = "" if name in before else " (not listed before the fix: a parent of a package that stays flagged)"
        print(f"  {name} ({after[name]['severity']}): {state}{to}{new}")

    if save:
        os.makedirs(save, exist_ok=True)
        for name in ("plain", "prod"):
            shutil.copy(os.path.join(dirs[name], "package-lock.json"), os.path.join(save, f"{name}-package-lock.json"))
        print(f"\nSaved plain-package-lock.json and prod-package-lock.json in {save}")
