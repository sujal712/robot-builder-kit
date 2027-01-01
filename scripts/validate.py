#!/usr/bin/env python3
"""Check every entry in the repository. Exits 1 if anything is wrong.

Run from anywhere:  python scripts/validate.py
Needs: Python 3.9+ and PyYAML.
"""
import datetime
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent

# How far an entry has been tested, weakest first.
EVIDENCE = ["untested", "upstream-default", "offline", "tool", "sim", "hardware"]
DOMAINS = {"cad", "pcb", "flight", "ros", "sim", "printing", "embedded"}
AUTOPILOTS = {"px4", "ardupilot", "betaflight", "inav", "crazyflie"}
RESULTS = {"works", "partly", "broken"}

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REPO_URL = re.compile(r"^https://(github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+$")
# PX4 and ArduPilot use CAPITALS; Betaflight and iNav use lower case; Crazyflie uses group.name
PARAM_UPPER = re.compile(r"^[A-Z][A-Z0-9_]*$")
PARAM_ANY = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)?$")
REPORT_NAME = re.compile(r"^[A-Za-z0-9-]+-\d{4}-\d{2}-\d{2}\.yaml$")

errors = []


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT).as_posix()}: {msg}")


def load_yaml(path):
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as e:
        err(path, f"cannot be read as YAML ({str(e).splitlines()[0]})")
        return None
    if not isinstance(data, dict):
        err(path, "must be a YAML mapping (key: value lines)")
        return None
    return data


def front_matter(path):
    """Return (mapping, body) for a Markdown file that starts with a --- block."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        err(path, "must start with a front-matter block between --- lines")
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        err(path, "front-matter block is not closed with ---")
        return None, text
    try:
        data = yaml.safe_load(text[4:end])
    except yaml.YAMLError as e:
        err(path, f"front matter is not valid YAML ({str(e).splitlines()[0]})")
        return None, text
    if not isinstance(data, dict):
        err(path, "front matter must be key: value lines")
        return None, text
    return data, text[end + 5:]


def need_text(path, data, key, lo=1, hi=10_000):
    v = data.get(key)
    if not isinstance(v, str) or not v.strip():
        err(path, f"'{key}' is missing or empty")
        return None
    if not lo <= len(v.strip()) <= hi:
        err(path, f"'{key}' must be {lo} to {hi} characters (it is {len(v.strip())})")
    return v.strip()


def need_choice(path, data, key, choices):
    v = data.get(key)
    if v not in choices:
        err(path, f"'{key}' must be one of: {', '.join(sorted(choices))} (got {v!r})")
        return None
    return v


def need_date(path, data, key):
    v = data.get(key)
    if isinstance(v, datetime.date):
        return v
    err(path, f"'{key}' must be a date written as YYYY-MM-DD")
    return None


def check_slug(path):
    if not SLUG.match(path.name):
        err(path, "folder name must be lower-case words joined by hyphens")


def check_reports(entry_dir):
    """Validate reports/*.yaml. Returns the strongest evidence a passing report gives."""
    best = "untested"
    rdir = entry_dir / "reports"
    if not rdir.exists():
        return best
    for f in sorted(rdir.iterdir()):
        if not REPORT_NAME.match(f.name):
            err(f, "report files are named <github-user>-<YYYY-MM-DD>.yaml")
            continue
        d = load_yaml(f)
        if d is None:
            continue
        by = need_text(f, d, "by", 1, 39)
        if by and not f.name.startswith(by + "-"):
            err(f, "file name must start with the 'by' user name")
        need_date(f, d, "date")
        ev = need_choice(f, d, "evidence", set(EVIDENCE) - {"untested", "upstream-default"})
        need_text(f, d, "environment", 10, 400)
        res = need_choice(f, d, "result", RESULTS)
        need_text(f, d, "notes", 10, 2000)
        if ev and res in ("works", "partly") and EVIDENCE.index(ev) > EVIDENCE.index(best):
            best = ev
    return best


def check_skill(d):
    check_slug(d)
    f = d / "SKILL.md"
    if not f.exists():
        err(d, "needs a SKILL.md")
        return
    fm, body = front_matter(f)
    if fm is None:
        return
    name = need_text(f, fm, "name", 1, 64)
    if name and name != d.name:
        err(f, f"'name' ({name}) must match the folder name ({d.name})")
    need_text(f, fm, "description", 40, 1024)
    meta = fm.get("metadata")
    if not isinstance(meta, dict):
        err(f, "'metadata' block is missing")
        return
    need_choice(f, meta, "domain", DOMAINS)
    ev = need_choice(f, meta, "evidence", set(EVIDENCE) - {"upstream-default"})
    need_text(f, meta, "maintainer", 1, 39)
    if ev and ev != "untested":
        need_text(f, meta, "tested_with", 10, 300)
    if "## Not verified" not in body:
        err(f, "needs a '## Not verified' section saying what has not been tested")
    if len(body.splitlines()) > 400:
        err(f, "is over 400 lines; move detail into extra files in the same folder")
    check_reports(d)


def check_mcp(d):
    check_slug(d)
    f = d / "server.yaml"
    if not f.exists():
        err(d, "needs a server.yaml")
        return
    data = load_yaml(f)
    if data is None:
        return
    need_text(f, data, "name", 2, 80)
    repo = need_text(f, data, "repo", 10, 200)
    if repo and not REPO_URL.match(repo):
        err(f, "'repo' must be a plain repository URL such as https://github.com/owner/name")
    need_text(f, data, "controls", 2, 80)
    need_choice(f, data, "domain", DOMAINS)
    need_text(f, data, "license", 2, 40)
    need_text(f, data, "summary", 20, 240)
    need_date(f, data, "checked")
    ev = need_choice(f, data, "evidence", set(EVIDENCE) - {"upstream-default"})
    best = check_reports(d)
    if ev and EVIDENCE.index(ev) > EVIDENCE.index(best):
        err(f, f"evidence is '{ev}' but no report in reports/ shows it working at that level")


def check_airframe(d):
    check_slug(d)
    if d.parent.name not in AUTOPILOTS:
        err(d, f"must sit in airframes/<autopilot>/ where autopilot is one of: {', '.join(sorted(AUTOPILOTS))}")
    f = d / "airframe.yaml"
    if not f.exists():
        err(d, "needs an airframe.yaml")
        return
    data = load_yaml(f)
    if data is None:
        return
    need_text(f, data, "name", 2, 80)
    need_text(f, data, "firmware", 2, 80)
    frame = data.get("frame")
    if not isinstance(frame, dict):
        err(f, "'frame' block is missing")
    else:
        need_text(f, frame, "type", 2, 60)
    source = need_choice(f, data, "source", {"own-build", "upstream"})
    ev = need_choice(f, data, "evidence", set(EVIDENCE))
    need_text(f, data, "notes", 10, 2000)
    params = data.get("params")
    if not isinstance(params, dict) or not params:
        err(f, "'params' must list at least one parameter")
    else:
        for k, v in params.items():
            upper = d.parent.name in ("px4", "ardupilot")
            if not isinstance(k, str) or not (PARAM_UPPER if upper else PARAM_ANY).match(k):
                form = "CAPITALS_AND_DIGITS" if upper else "name or group.name"
                err(f, f"parameter name {k!r} is not in the usual {form} form")
            if isinstance(v, bool) or not isinstance(v, (int, float, str)):
                err(f, f"parameter {k} must be a number or a short text value")
    best = check_reports(d)
    if source == "upstream":
        need_text(f, data, "source_url", 20, 300)
        if ev and ev != "upstream-default":
            err(f, "a copy of upstream defaults must use evidence: upstream-default")
    elif ev == "upstream-default":
        err(f, "evidence: upstream-default is only for source: upstream")
    elif ev and EVIDENCE.index(ev) > EVIDENCE.index(best):
        err(f, f"evidence is '{ev}' but no report in reports/ shows a flight or run at that level")
    if ev == "hardware" and isinstance(frame, dict) and not isinstance(frame.get("all_up_weight_g"), (int, float)):
        err(f, "a flown airframe must give frame.all_up_weight_g")


def check_recipe(d):
    check_slug(d)
    f = d / "README.md"
    if not f.exists():
        err(d, "needs a README.md")
        return
    fm, body = front_matter(f)
    if fm is None:
        return
    name = need_text(f, fm, "name", 1, 64)
    if name and name != d.name:
        err(f, f"'name' ({name}) must match the folder name ({d.name})")
    need_text(f, fm, "description", 40, 400)
    tool = need_text(f, fm, "tool", 2, 40)
    if tool and tool != d.parent.name:
        err(f, f"'tool' ({tool}) must match the parent folder ({d.parent.name})")
    ev = need_choice(f, fm, "evidence", set(EVIDENCE) - {"upstream-default"})
    need_text(f, fm, "maintainer", 1, 39)
    if ev and ev != "untested":
        need_text(f, fm, "tested_with", 10, 300)
    if "## Not verified" not in body:
        err(f, "needs a '## Not verified' section saying what has not been tested")
    others = [p for p in d.iterdir() if p.is_file() and p.name != "README.md"]
    if not others:
        err(d, "needs at least one script or data file next to README.md")
    check_reports(d)


def subdirs(path):
    return sorted(p for p in path.iterdir() if p.is_dir()) if path.exists() else []


def main():
    counts = {}
    for d in subdirs(ROOT / "skills"):
        check_skill(d)
        counts["skills"] = counts.get("skills", 0) + 1
    for d in subdirs(ROOT / "mcp-servers"):
        check_mcp(d)
        counts["mcp-servers"] = counts.get("mcp-servers", 0) + 1
    for ap in subdirs(ROOT / "airframes"):
        for d in subdirs(ap):
            check_airframe(d)
            counts["airframes"] = counts.get("airframes", 0) + 1
    for tool in subdirs(ROOT / "cookbook"):
        for d in subdirs(tool):
            check_recipe(d)
            counts["cookbook"] = counts.get("cookbook", 0) + 1

    summary = ", ".join(f"{n} {k}" for k, n in counts.items()) or "no entries"
    if errors:
        print(f"Checked {summary}. {len(errors)} problem(s):\n")
        for e in errors:
            print("  - " + e)
        return 1
    print(f"Checked {summary}. No problems.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
