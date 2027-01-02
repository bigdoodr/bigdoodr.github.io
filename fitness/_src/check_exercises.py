#!/usr/bin/env python3
"""Check fitness/v1/exercises.json before it ships.

  python3 fitness/_src/check_exercises.py [path]

Fails (exit 1) on anything an app would trip over: a duplicate id, a muscle,
equipment item or pattern that isn't defined, a swap or variationOf that points
nowhere, or personal fields that belong on the device.
"""

import json
import sys
from pathlib import Path

PERSONAL_KEYS = {"12rm", "12RM", "favorite", "favourite", "weight", "notes"}


def check(doc):
    errors = []
    for key in ("format", "minFormat", "revision", "muscles", "equipment", "patterns", "exercises"):
        if key not in doc:
            errors.append("missing top-level '%s'" % key)
    if errors:
        return errors
    if not isinstance(doc["format"], int) or doc["minFormat"] > doc["format"]:
        errors.append("format/minFormat don't make sense")

    muscles = {m["id"] for m in doc["muscles"]}
    patterns = {p["id"] for p in doc["patterns"]}
    equipment = {e["id"] for e in doc["equipment"]}
    kind = {e["id"]: e.get("kind") for e in doc["equipment"]}
    for e in doc["equipment"]:
        if e.get("kind") not in ("weight", "cable", "gear"):
            errors.append("equipment %s: kind must be weight, cable or gear" % e["id"])
    app_ids = {a["id"] for a in doc.get("apps", [])}
    for e in doc["equipment"]:
        for s in e.get("satisfiedBy", []):
            if s not in equipment:
                errors.append("equipment %s: satisfiedBy '%s' isn't defined" % (e["id"], s))

    ids = {}
    for ex in doc["exercises"]:
        if ex["id"] in ids:
            errors.append("duplicate id '%s' (%s, %s)" % (ex["id"], ids[ex["id"]], ex["name"]))
        ids[ex["id"]] = ex["name"]

    for ex in doc["exercises"]:
        where = "%s (%s)" % (ex["name"], ex["id"])
        if not ex.get("name"):
            errors.append("%s: no name" % ex["id"])
        if ex.get("pattern") is not None and ex["pattern"] not in patterns:
            errors.append("%s: pattern '%s' isn't defined" % (where, ex["pattern"]))
        for field in ("primary", "secondary"):
            for m in ex.get(field, []):
                if m not in muscles:
                    errors.append("%s: %s muscle '%s' isn't defined" % (where, field, m))
        overlap = set(ex.get("primary", [])) & set(ex.get("secondary", []))
        if overlap:
            errors.append("%s: %s is both primary and secondary" % (where, ", ".join(sorted(overlap))))
        for a in ex.get("searchOnlyAliases", []):
            if a not in ex.get("aliases", []):
                errors.append("%s: searchOnlyAliases '%s' isn't one of its aliases" % (where, a))
        for q in ex.get("equipment", []):
            if q not in equipment:
                errors.append("%s: equipment '%s' isn't defined" % (where, q))
        for alt in ex.get("alternatives", []):
            if not isinstance(alt, list) or any(q not in equipment for q in alt):
                errors.append("%s: alternatives must be lists of defined equipment" % where)
        apps = ex.get("apps")
        if not apps or any(a not in app_ids for a in apps):
            errors.append("%s: apps must list known app ids" % where)
        elif "bwwr" in apps and any(kind.get(q) in ("weight", "cable") for q in ex.get("equipment", [])):
            errors.append("%s: uses weights or a cable machine but is marked for bwwr" % where)
        if ex.get("variationOf") and ex["variationOf"] not in ids:
            errors.append("%s: variationOf '%s' doesn't exist" % (where, ex["variationOf"]))
        if ex.get("variationOf") == ex["id"]:
            errors.append("%s: is a variation of itself" % where)
        for s in ex.get("swaps", []):
            if s.get("to") not in ids or s.get("to") == ex["id"]:
                errors.append("%s: swap to '%s' doesn't exist" % (where, s.get("to")))
            if not s.get("when"):
                errors.append("%s: swap to '%s' has no reason" % (where, s.get("to")))
        bad = PERSONAL_KEYS & set(ex)
        if bad:
            errors.append("%s: personal field(s) %s" % (where, ", ".join(sorted(bad))))
    return errors


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        Path(__file__).resolve().parent.parent / "v1" / "exercises.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    errors = check(doc)
    for e in errors:
        print("FAIL: " + e)
    print("%s: %d exercises, %s" % (path, len(doc.get("exercises", [])),
                                    "%d problems" % len(errors) if errors else "all checks pass"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
