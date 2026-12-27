#!/usr/bin/env python3
"""Rebuild WorkoutRandomizer's catalog (/exercises.json's layout) from fitness/v1/exercises.json.

    python3 fitness/_src/wr_catalog.py --check   # compare with /exercises.json, list differences
    python3 fitness/_src/wr_catalog.py --out PATH  # write the old layout to PATH

The new file keeps WorkoutRandomizer's own fields in each exercise's `workoutRandomizer` block
(which list it's under at which level, extra categories, related focus areas, Move or Hold,
both sides, equipment labels), so installed copies of the app, which read /exercises.json,
can be fed from the new file later. The apps' FitnessData package does the same conversion.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def catalog(doc):
    lists = doc["workoutRandomizer"]
    out = {"focusAreas": lists["focusAreas"], "difficulties": lists["difficulties"], "exercises": {}}
    for ex in doc["exercises"]:
        wr = ex.get("workoutRandomizer")
        if not wr:
            continue
        entry = {"name": wr.get("name", ex["name"]), "videoPath": ex.get("video"), "equipment": wr.get("equipment") or ["None"]}
        if "singleSided" in wr:
            entry["singleSided"] = wr["singleSided"]
        if "mode" in wr:
            entry["isMovement"] = wr["mode"] == "move"
        if wr.get("extraCategories"):
            entry["additionalCategories"] = wr["extraCategories"]
        if wr.get("relatedFocusAreas"):
            entry["relatedFocusAreas"] = wr["relatedFocusAreas"]
        for area, level in wr["listedUnder"]:
            out["exercises"].setdefault(area, {}).setdefault(level, []).append(entry)
    return out


def normalized(cat):
    """Old-layout catalog with absent flags spelled out and lists sorted, for comparing."""
    def entry(e):
        return (e["name"], e.get("videoPath"), tuple(e.get("equipment") or ["None"]),
                bool(e.get("singleSided")), bool(e.get("isMovement")),
                tuple(e.get("additionalCategories") or []), tuple(e.get("relatedFocusAreas") or []))
    return {
        "focusAreas": cat["focusAreas"], "difficulties": cat["difficulties"],
        "exercises": {a: {l: sorted(map(entry, items)) for l, items in by.items()}
                      for a, by in cat["exercises"].items()},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT / "fitness/v1/exercises.json"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()
    cat = catalog(json.loads(Path(args.src).read_text(encoding="utf-8")))
    if args.out:
        Path(args.out).write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.check:
        # Listings that only the new file has (see bwwr_listings.py) aren't differences.
        data = json.loads((ROOT / "fitness/_src/data.json").read_text(encoding="utf-8"))
        old = json.loads((ROOT / "exercises.json").read_text(encoding="utf-8"))
        cat["focusAreas"] = [a for a in cat["focusAreas"]
                             if a in old["focusAreas"] or a not in data["bwwrFocusAreas"]]
        cat["exercises"] = {a: {l: kept for l, items in by.items()
                                if (kept := [e for e in items if e["name"] not in data["bwwrListings"]])}
                            for a, by in cat["exercises"].items() if a in cat["focusAreas"]}
        # Neither are old names merged into another entry, which stay listed for installed apps.
        names = {e["name"] for by in cat["exercises"].values() for items in by.values() for e in items}
        merged = {o for o, kept in data["sameExercise"].items() if o not in names and kept in names}
        for by in old["exercises"].values():
            for level in by:
                by[level] = [e for e in by[level] if e["name"] not in merged]
        old = normalized(old)
        new = normalized(cat)
        if old == new:
            n = sum(len(v) for by in new["exercises"].values() for v in by.values())
            print("WorkoutRandomizer catalog rebuilt from the new file matches /exercises.json (%d entries)." % n)
            return 0
        for key in ("focusAreas", "difficulties"):
            if old[key] != new[key]:
                print("%s differs" % key)
        for a in sorted(set(old["exercises"]) | set(new["exercises"])):
            for l in sorted(set(old["exercises"].get(a, {})) | set(new["exercises"].get(a, {}))):
                o, n = old["exercises"].get(a, {}).get(l, []), new["exercises"].get(a, {}).get(l, [])
                for e in sorted(set(o) - set(n)):
                    print("only in /exercises.json  %s / %s: %s" % (a, l, e))
                for e in sorted(set(n) - set(o)):
                    print("only in the rebuild      %s / %s: %s" % (a, l, e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
