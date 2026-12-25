#!/usr/bin/env python3
"""List library exercises in WorkoutRandomizer without going through its old catalog file.

    python3 fitness/_src/bwwr_listings.py   # apply data.json's listings to fitness/v1/exercises.json

WorkoutRandomizer shows an exercise only when it has a `workoutRandomizer` block. Exercises
from the app's old catalog (/exercises.json) get theirs from there. `bwwrListings` in data.json
gives one to the others: exercise name -> `listedUnder`, plus any of `extraCategories`,
`singleSided` and `equipment` (the app's own labels). `bwwrFocusAreas` is the app's
focus-area order, including areas the old catalog doesn't have.

build_exercises.py applies the same listings, so this script is for adding some without a
vault rebuild. Change the file's `revision` afterwards.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = HERE.parent / "v1" / "exercises.json"
LEVELS = {"Beginner": "beginner", "Medium": "intermediate", "Hard": "advanced",
          "Expert/Advanced": "expert"}
LEVEL_ORDER = list(LEVELS.values())


def apply(doc, data):
    """Adds the listings to an exercises.json document. Returns the problems found."""
    problems = []
    areas = data["bwwrFocusAreas"]
    for area in doc["workoutRandomizer"]["focusAreas"]:
        if area not in areas:
            problems.append("bwwrFocusAreas is missing '%s'" % area)
    doc["workoutRandomizer"]["focusAreas"] = list(areas)

    by_name = {ex["name"]: ex for ex in doc["exercises"]}
    for name, listing in data["bwwrListings"].items():
        ex = by_name.get(name)
        if ex is None:
            problems.append("bwwrListings: no exercise is named '%s'" % name)
            continue
        if "bwwr" not in ex["apps"]:
            problems.append("bwwrListings: '%s' isn't marked for bwwr" % name)
        for area, level in listing["listedUnder"]:
            if area not in areas or level not in LEVELS:
                problems.append("bwwrListings: '%s' has an unknown area or level: %s / %s" % (name, area, level))
        placed = [area for area, _ in listing["listedUnder"]] + listing.get("extraCategories", [])
        ex["workoutRandomizer"] = {
            "focusAreas": list(dict.fromkeys(placed)),
            "levels": sorted({LEVELS.get(level, "intermediate") for _, level in listing["listedUnder"]},
                             key=LEVEL_ORDER.index),
            **listing,
        }
    return problems


def main():
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    doc = json.loads(FILE.read_text(encoding="utf-8"))
    problems = apply(doc, data)
    for p in problems:
        print("FAIL: " + p)
    if problems:
        return 1
    FILE.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("%d exercises listed for WorkoutRandomizer." % len(data["bwwrListings"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
