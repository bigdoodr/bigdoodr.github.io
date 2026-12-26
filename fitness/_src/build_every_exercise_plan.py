#!/usr/bin/env python3
"""Build the "Every Exercise Plan" series in fitness/v1/routines.json.

The series takes ExpandableExerciseTimer through every exercise in fitness/v1/exercises.json
once. Each day has one mobility move to start, a block of exercises for one area (push, pull,
legs, core or conditioning, mixed across movement patterns), and a stretch to finish.
Bodyweight exercises (no weights, cables or bands) are timed; the rest are one set of 12 reps.

Run from the repository root after exercises.json changes:

    python3 fitness/_src/build_every_exercise_plan.py
    python3 fitness/_src/check_routines.py

It replaces the series' routines in place (or adds them after the last routine), raises a
day's revision only when its steps changed, and leaves every other routine as it is. Change
the file's top-level revision yourself afterwards, as for any edit.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROUTINES = ROOT / "fitness/v1/routines.json"
EXERCISES = ROOT / "fitness/v1/exercises.json"

SERIES = "Every Exercise Plan"
ID_PREFIX = "every-exercise-day-"

# Area of each movement pattern, in the order the patterns are done within a day.
AREAS = {
    "Push": ["push-horizontal", "push-vertical", "fly", "shoulder-raise", "shoulder-rotation",
             "elbow-extension"],
    "Pull": ["pull-vertical", "pull-horizontal", "back-extension", "curl", "grip", "carry"],
    "Legs": ["squat", "lunge", "hinge", "bridge", "leg-curl", "hip-abduction", "calf"],
    "Core": ["core-stability", "core-flexion", "core-rotation", "core-lateral"],
    "Conditioning": ["jump", "cardio"],
}
DAY_ORDER = ["Push", "Pull", "Legs", "Core", "Conditioning"]
PER_DAY = 12  # aim for this many exercises in a day's main block
WARM_UP = ["mobility"]
COOL_DOWN = ["stretch", "breathing"]

# Equipment that loads the exercise. Anything else (bench, box, bar, ball, TRX, rope) only
# supports body weight, so those exercises count as bodyweight and are timed.
LOADING = {"dumbbells", "barbell", "kettlebell", "medicine-ball", "sled", "weight-vest",
           "weight-plate", "landmine", "cable-machine", "resistance-band"}

MOVE_SECONDS, MOVE_REST = 40, 20
HOLD_SECONDS, HOLD_REST = 30, 15
REPS, REPS_REST = 12, 60
# A name that ends in one of these is a static hold (Planks, Side Plank, Dead Arm Hang, L-Sit).
MOVING_HOLDS = {"sidewalk-planks"}  # named like a hold, but you walk sideways
HOLD_NAME = re.compile(r"(^|[\s-])(hold|planks?|hang|l-sit|wall sit)$")

ACCENTS = {"Push": "red", "Pull": "blue", "Legs": "green", "Core": "orange",
           "Conditioning": "pink"}


def is_hold(e: dict) -> bool:
    mode = (e.get("workoutRandomizer") or {}).get("mode")
    if mode:
        return mode == "hold"
    if e["pattern"] in ("stretch", "breathing"):
        return True
    return e["id"] not in MOVING_HOLDS and bool(HOLD_NAME.search(e["name"].lower()))


def is_bodyweight(e: dict) -> bool:
    return not (set(e["equipment"]) & LOADING)


def step_for(e: dict) -> dict:
    step = {"exercise": e["id"], "name": e["name"]}
    notes = []
    if is_bodyweight(e) or e["pattern"] in ("stretch", "mobility", "breathing", "cardio", "jump"):
        hold = is_hold(e)
        step["sets"] = 2 if e["unilateral"] else 1
        step["seconds"] = HOLD_SECONDS if hold else MOVE_SECONDS
        step["rest"] = HOLD_REST if hold else MOVE_REST
        if e["unilateral"]:
            notes.append("One set per side.")
    else:
        step["sets"] = 1
        step["reps"] = REPS
        step["rest"] = REPS_REST
        if e["unilateral"]:
            notes.append("Each side.")
    if ["resistance-band"] in e.get("alternatives", []):
        notes.append("A band works if there is no cable machine.")
    if notes:
        step["notes"] = " ".join(notes)
    return step


def minutes(steps: list) -> int:
    total = 0
    for s in steps:
        work = s.get("seconds") or s.get("reps", 0) * 3
        each = 2 if s.get("notes", "").startswith("Each side") else 1
        total += s["sets"] * (work * each + s["rest"])
    return round(total / 60)


def build_days(exercises: list) -> list:
    pattern_area = {p: a for a, ps in AREAS.items() for p in ps}
    order = {p: i for ps in AREAS.values() for i, p in enumerate(ps)}
    by_area = {a: [] for a in AREAS}
    warm, cool, unplaced = [], [], []
    for e in sorted(exercises, key=lambda e: e["name"].lower()):
        p = e["pattern"]
        if p in WARM_UP:
            warm.append(e)
        elif p in COOL_DOWN:
            cool.append(e)
        elif p in pattern_area:
            by_area[pattern_area[p]].append(e)
        else:
            unplaced.append(e)
    if unplaced:
        raise SystemExit("No area for patterns: " + ", ".join(sorted({e["pattern"] for e in unplaced})))

    # Deal each area's exercises out round-robin, pattern by pattern, so every day of an area
    # gets a mix of its patterns.
    blocks = {}
    for area, items in by_area.items():
        count = max(1, round(len(items) / PER_DAY))
        items.sort(key=lambda e: (order[e["pattern"]], e["name"].lower()))
        days = [[] for _ in range(count)]
        for i, e in enumerate(items):
            days[i % count].append(e)
        for d in days:
            d.sort(key=lambda e: (order[e["pattern"]], e["name"].lower()))
        blocks[area] = days

    sequence = []
    while any(blocks.values()):
        for area in DAY_ORDER:
            if blocks[area]:
                sequence.append((area, blocks[area].pop(0)))

    # One warm-up and one cool-down a day, spread evenly; the extras go to the shortest days.
    extras = {i: ([], []) for i in range(len(sequence))}
    for pool, slot in ((warm, 0), (cool, 1)):
        for i, e in enumerate(pool):
            if i < len(sequence):
                extras[i][slot].append(e)
            else:
                shortest = min(range(len(sequence)),
                               key=lambda d: (len(sequence[d][1]) + len(extras[d][0]) + len(extras[d][1]), d))
                extras[shortest][slot].append(e)
    return [(area, extras[i][0] + main + extras[i][1]) for i, (area, main) in enumerate(sequence)]


def main() -> None:
    feed = json.loads(ROUTINES.read_text())
    library = [e for e in json.loads(EXERCISES.read_text())["exercises"] if "eet" in e["apps"]]
    days = build_days(library)
    old = {r["id"]: r for r in feed["routines"] if r.get("series") == SERIES}
    made = []
    for n, (area, items) in enumerate(days, 1):
        steps = [step_for(e) for e in items]
        rid = f"{ID_PREFIX}{n}"
        timed = sum(1 for s in steps if "seconds" in s)
        routine = {
            "id": rid,
            "revision": 1,
            "name": f"Every Exercise Day {n}: {area}",
            "apps": ["eet"],
            "style": "sets",
            "kind": "workout",
            "series": SERIES,
            "group": "Whole Library",
            "description": (
                f"Day {n} of {len(days)}. One pass through every exercise in the library, "
                f"a few new ones each day: a mobility warm-up, {area.lower()} work and a stretch "
                f"to finish. Bodyweight moves are timed ({timed} of {len(steps)} today), the rest "
                f"are 12 reps. About {minutes(steps)} minutes."
            ),
            "accent": ACCENTS[area],
            "icon": "checklist",
            "steps": steps,
        }
        if rid in old:
            prev = old[rid]
            same = prev["steps"] == steps and prev["name"] == routine["name"]
            routine["revision"] = prev["revision"] if same else prev["revision"] + 1
        made.append(routine)

    kept = [r for r in feed["routines"] if r.get("series") != SERIES]
    first = next((i for i, r in enumerate(feed["routines"]) if r.get("series") == SERIES), None)
    if first is None:
        feed["routines"] = kept + made
    else:
        before = sum(1 for r in feed["routines"][:first] if r.get("series") != SERIES)
        feed["routines"] = kept[:before] + made + kept[before:]
    ROUTINES.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n")
    covered = {s["exercise"] for r in made for s in r["steps"]}
    print(f"{SERIES}: {len(made)} days, {sum(len(r['steps']) for r in made)} steps, "
          f"{len(covered)} of {len(library)} exercises")


if __name__ == "__main__":
    main()
