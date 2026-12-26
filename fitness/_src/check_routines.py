#!/usr/bin/env python3
"""Check fitness/v1/routines.json against its format and against exercises.json.

Run from the repository root:  python3 fitness/_src/check_routines.py
Exits with an error listing every problem; prints a short summary when the file is good.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROUTINES = ROOT / "fitness/v1/routines.json"
EXERCISES = ROOT / "fitness/v1/exercises.json"

APPS = {"bwwr", "eet"}
STYLES = {"timed", "sets"}
KINDS = {"workout", "stretch", "core", "cardio"}
MOVES = {"hold", "move"}
SCOPES = {"perRound", "wholeChain"}
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TOP = {"format", "minFormat", "revision", "about", "groups", "routines"}
ROUTINE = {"id", "revision", "name", "apps", "style", "kind", "series", "group", "category", "description",
           "credit", "accent", "icon", "builtIn", "steps"}
TIMED_STEP = {"exercise", "name", "seconds", "rest", "sides", "restEachSide", "move", "notes"}
SETS_STEP = {"exercise", "name", "sets", "seconds", "reps", "repsMax", "rest", "link", "rounds",
             "timeBudget", "timeBudgetScope", "notes"}


def main() -> int:
    problems: list[str] = []
    feed = json.loads(ROUTINES.read_text())
    library = json.loads(EXERCISES.read_text())
    exercises = {e["id"]: e for e in library["exercises"]}

    def bad(where: str, msg: str) -> None:
        problems.append(f"{where}: {msg}")

    def whole(v) -> bool:
        return isinstance(v, int) and not isinstance(v, bool)

    for key in set(feed) - TOP:
        bad("file", f"unknown top-level field {key!r}")
    if not (whole(feed.get("format")) and whole(feed.get("minFormat")) and feed["minFormat"] <= feed["format"]):
        bad("file", "format and minFormat must be whole numbers, minFormat <= format")
    if not isinstance(feed.get("revision"), str) or not feed["revision"]:
        bad("file", "revision must be a non-empty string; change it whenever the file changes")

    groups = feed.get("groups", [])
    if not isinstance(groups, list) or len(set(groups)) != len(groups):
        bad("file", "groups must be a list of different names")
        groups = []
    group_of: dict[str, str | None] = {}

    seen: set[str] = set()
    for n, r in enumerate(feed.get("routines", [])):
        rid = r.get("id", f"#{n}")
        where = f"routine {rid}"
        for key in set(r) - ROUTINE:
            bad(where, f"unknown field {key!r}")
        if not isinstance(r.get("id"), str) or not SLUG.match(r["id"]):
            bad(where, "id must be lower-case words joined by hyphens")
        if rid in seen:
            bad(where, "id is used twice")
        seen.add(rid)
        if not whole(r.get("revision")) or r["revision"] < 1:
            bad(where, "revision must be a whole number from 1 up; raise it when the steps change")
        if not isinstance(r.get("name"), str) or not r["name"].strip():
            bad(where, "name is missing")
        apps = r.get("apps")
        if not isinstance(apps, list) or not apps or not set(apps) <= APPS:
            bad(where, f"apps must list one or more of {sorted(APPS)}")
            apps = []
        style = r.get("style")
        if style not in STYLES:
            bad(where, f"style must be one of {sorted(STYLES)}")
        if "bwwr" in apps and style != "timed":
            bad(where, "WorkoutRandomizer (bwwr) plays timed routines only, so style must be timed")
        if r.get("kind", "workout") not in KINDS:
            bad(where, f"kind must be one of {sorted(KINDS)}")
        # Browse Routines files each program (a series, or a routine in none) under one group.
        if "group" in r and r["group"] not in groups:
            bad(where, f"group must be one of {groups}")
        elif groups and "group" not in r and not r.get("builtIn"):
            bad(where, f"group is missing; pick one of {groups}")
        if r.get("series") and group_of.setdefault(r["series"], r.get("group")) != r.get("group"):
            bad(where, f"every routine in {r['series']!r} needs the same group")
        credit = r.get("credit")
        if credit is not None:
            if not isinstance(credit, dict) or not credit.get("name"):
                bad(where, "credit needs a name")
            elif credit.get("url") and not str(credit["url"]).startswith("https://"):
                bad(where, "credit url must start with https://")
        for app, value in (r.get("builtIn") or {}).items():
            if app not in APPS or not isinstance(value, str) or not value:
                bad(where, "builtIn maps an app id to the id of that app's own built-in copy")

        steps = r.get("steps")
        if not isinstance(steps, list) or not steps:
            bad(where, "steps must be a non-empty list")
            continue
        allowed = TIMED_STEP if style == "timed" else SETS_STEP
        for i, s in enumerate(steps, 1):
            sw = f"{where} step {i}"
            for key in set(s) - allowed:
                bad(sw, f"field {key!r} isn't used by {style} routines")
            if not isinstance(s.get("name"), str) or not s["name"].strip():
                bad(sw, "name is missing")
            ex = s.get("exercise")
            if ex is not None:
                if ex not in exercises:
                    bad(sw, f"exercise {ex!r} isn't in exercises.json")
                else:
                    for app in apps:
                        if app not in exercises[ex].get("apps", []):
                            bad(sw, f"exercise {ex!r} isn't marked for {app} in exercises.json")
            if "rest" in s and (not whole(s["rest"]) or s["rest"] < 0):
                bad(sw, "rest must be a whole number of seconds, 0 or more")
            if style == "timed":
                if not whole(s.get("seconds")) or s["seconds"] < 1:
                    bad(sw, "timed steps need seconds (1 or more)")
                if s.get("sides", 1) not in (1, 2):
                    bad(sw, "sides is 1 or 2")
                if s.get("move", "hold") not in MOVES:
                    bad(sw, "move is hold or move")
                if s.get("restEachSide") and s.get("sides", 1) != 2:
                    bad(sw, "restEachSide only applies when sides is 2")
            else:
                if not whole(s.get("sets", 1)) or s.get("sets", 1) < 1:
                    bad(sw, "sets must be 1 or more")
                if "seconds" in s and ("reps" in s or "repsMax" in s):
                    bad(sw, "a step has seconds or reps, not both")
                if "seconds" in s and (not whole(s["seconds"]) or s["seconds"] < 1):
                    bad(sw, "seconds must be 1 or more")
                if "repsMax" in s and not (whole(s.get("reps")) and s["repsMax"] >= s["reps"]):
                    bad(sw, "repsMax needs reps and can't be lower than it")
                if s.get("link") and i == 1:
                    bad(sw, "the first step can't link to a previous one")
                next_links = i < len(steps) and steps[i].get("link")
                head = not s.get("link") and next_links
                for key in ("rounds", "timeBudget", "timeBudgetScope"):
                    if key in s and not head:
                        bad(sw, f"{key} goes on the first step of a linked group only")
                if "timeBudgetScope" in s and s["timeBudgetScope"] not in SCOPES:
                    bad(sw, f"timeBudgetScope is one of {sorted(SCOPES)}")

    if problems:
        print("\n".join(problems))
        print(f"\n{len(problems)} problem(s) in {ROUTINES.relative_to(ROOT)}")
        return 1
    routines = feed["routines"]
    steps = sum(len(r["steps"]) for r in routines)
    linked = sum(1 for r in routines for s in r["steps"] if "exercise" in s)
    by_app = {a: sum(a in r["apps"] for r in routines) for a in sorted(APPS)}
    print(f"routines.json OK: {len(routines)} routines ({by_app}), {steps} steps, "
          f"{linked} linked to exercises.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
