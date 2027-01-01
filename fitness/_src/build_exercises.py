#!/usr/bin/env python3
"""Build fitness/v1/exercises.json from Casey's exercise notes and WorkoutRandomizer's catalog.

  python3 fitness/_src/build_exercises.py --vault "/path/to/Fitness Things/Exercises"

Inputs:
  --vault     the Obsidian Exercises folder (or an unzipped copy of it)
  --catalog   WorkoutRandomizer's catalog (default: exercises.json at the site root)
  vocab.json, data.json and fedb-excerpt.json next to this script

Output: fitness/v1/exercises.json, then the same checks as check_exercises.py.
Personal data stays out: 12RM weights, favourites and first-person or health
notes in the cues are dropped, and the dropped lines are printed here only.
Plain Python 3.8+, no extra packages.
"""

import argparse
import datetime
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent.parent

LEVELS = {"Beginner": "beginner", "Medium": "intermediate", "Hard": "advanced",
          "Expert/Advanced": "expert"}
LEVEL_ORDER = ["beginner", "intermediate", "advanced", "expert"]
PERSONAL = re.compile(r"\b(I|I'm|I've|my|me|tennis elbow|injur\w*|pain|painful|hurts?|doctor|physio)\b", re.I)
UNILATERAL = re.compile(r"\b(single|one|1)[- ](arm|leg)\b|\balt\.|\balternating\b|\bbulgarian\b|"
                        r"\bsplit\b|\blunges?\b|\bstep ups?\b|\bwindmill\b|\bcopenhagen\b|\bside plank\b",
                        re.I)


def nfc(s):
    return unicodedata.normalize("NFC", s)


def slug(name):
    s = nfc(name).lower().replace("°", "").replace("'", "").replace("’", "")
    s = s.replace("&", " and ").replace(">", " to ").replace("/", " ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# --- notes -----------------------------------------------------------------

def split_note(text):
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


def frontmatter(fm_lines):
    out, key = {}, None
    for line in fm_lines:
        m = re.match(r"^([A-Za-z0-9_\-]+):(.*)$", line)
        if m and not line.startswith(" "):
            key = m.group(1).lower()
            val = m.group(2).strip()
            if val.startswith("[") and not val.startswith("[["):
                parts = re.split(r",(?![^\[]*\]\])", val.strip("[]"))
                out[key] = [p for p in (clean(x) for x in parts) if p]
            else:
                out[key] = [clean(val)] if clean(val) else []
        elif key and line.strip().startswith("-"):
            v = clean(line.strip()[1:])
            if v:
                out[key].append(v)
    return out


def clean(v):
    v = v.strip().strip("\"'").strip()
    m = re.match(r"^\[\[([^\]|]+)(\|[^\]]*)?\]\]$", v)
    return m.group(1).strip() if m else v


def fix_cue(text, fixes):
    """Typo fixes from data.json's cueFixes (exact text to replacement), then a capital first letter."""
    for wrong, right in fixes.items():
        text = text.replace(wrong, right)
    text = text.strip()
    return text[:1].upper() + text[1:]


def section(body, heading):
    m = re.search(r"(?m)^## %s[ \t]*\n(.*?)(?=^## |^---[ \t]*$|\Z)" % re.escape(heading), body, re.S)
    return m.group(1) if m else ""


def read_vault(folder):
    notes = {}
    for dirpath, _, files in os.walk(folder):
        for f in sorted(files):
            if not f.endswith(".md") or f.startswith("!"):
                continue
            path = Path(dirpath) / f
            fm, body = split_note(path.read_text(encoding="utf-8"))
            props = frontmatter(fm) if fm else {}
            if [t.lower() for t in props.get("type", [])] != ["exercise"]:
                continue
            notes[nfc(path.stem)] = (props, body, path)
    return notes


# --- build -----------------------------------------------------------------

class Build:
    def __init__(self, vocab, data, fedb):
        self.vocab, self.data, self.fedb = vocab, data, fedb
        self.muscle_ids = {m["id"] for m in vocab["muscles"]}
        self.muscle_by_name = {m["name"].lower(): m["id"] for m in vocab["muscles"]}
        self.muscle_by_name.update(vocab["muscleNames"])
        self.equipment_by_name = vocab["equipmentNames"]
        self.problems, self.review, self.dropped = [], [], []
        self.excluded, self.cable_by_name = [], []

    def muscles(self, names, where):
        out = []
        for n in names:
            key = n.lower()
            if key in [t.lower() for t in self.vocab["tags"]]:
                continue
            if key not in self.muscle_by_name:
                self.problems.append("%s: muscle '%s' isn't in the list" % (where, n))
                continue
            mid = self.muscle_by_name[key]
            if mid is None:
                self.review.append("%s: '%s' is too broad; set a finer muscle" % (where, n))
            elif mid not in out:
                out.append(mid)
        return out

    def equipment(self, names, where):
        out = []
        for n in names:
            key = n.lower()
            if "band" in key and key not in self.equipment_by_name:
                key = "resistance band"
            if key not in self.equipment_by_name:
                self.problems.append("%s: equipment '%s' isn't in the list" % (where, n))
                continue
            eid = self.equipment_by_name[key]
            if eid and eid not in out:
                out.append(eid)
        return out

    def from_note(self, stem, props, body):
        where = "note " + stem
        tags = [t for t in props.get("tags", []) if t.lower() not in ("favorite", "exercise")]
        tags += [f for f in props.get("focus", []) if f.lower() in [t.lower() for t in self.vocab["tags"]]]
        cues, credit = [], None
        for line in section(body, "Form Cues").splitlines():
            line = line.strip()
            if not line.startswith("-"):
                continue
            text = line[1:].strip()
            if not text:
                continue
            m = re.match(r"^Adapted from ([^:]+):\s*(https://\S+)$", text)
            if m:
                credit = {"name": m.group(1).strip(), "url": m.group(2)}
            elif PERSONAL.search(text) or re.search(r"\d+\s*(lb|lbs|kg)\b|\b\d+rm\b", text, re.I):
                self.dropped.append("%s: %s" % (stem, text))
            else:
                cue = fix_cue(re.sub(r"\[\[([^\]|]+)(\|([^\]]*))?\]\]",
                                     lambda m: m.group(3) or m.group(1), text),
                              self.data.get("cueFixes", {}))
                if cue:
                    cues.append(cue)
        variations = []
        for h in re.findall(r"(?m)^### (.+)$", section(body, "Variations")):
            h = re.sub(r"\s*\([^)]*\d[^)]*\)\s*$", "", clean(h)).strip()
            if h and not re.match(r"(?i)^variation \d+$|^\d+\s*rm\b", h):
                variations.append(h)
        ex = {
            "id": slug(stem), "name": stem, "aliases": [],
            "pattern": self.data["vaultPatterns"].get(stem),
            "primary": self.muscles(props.get("focus", []), where),
            "secondary": self.muscles(props.get("secondary-focus", []), where),
            "equipment": self.equipment(props.get("equipment", []), where),
            "level": None, "unilateral": bool(UNILATERAL.search(stem)),
            "cues": cues, "variations": variations, "variationOf": None,
            "swaps": [], "tags": sorted(set(tags)), "video": None, "source": "casey",
        }
        override = self.data.get("noteOverrides", {}).get(stem, {})
        for k in ("primary", "secondary", "equipment", "cues", "variations"):
            if (override.get(k) or (k in override and k in override.get("replace", []))) \
                    and (not ex[k] or k in override.get("replace", [])):
                ex[k] = list(override[k])
        if "primary" in override.get("replace", []):
            self.review = [r for r in self.review if not (r.startswith(where + ":") and "too broad" in r)]
        if override.get("alternatives"):
            ex["alternatives"] = [list(a) for a in override["alternatives"]]
        if override.get("aliases"):
            ex["aliases"] = list(override["aliases"])
        if override.get("id"):
            # A new entry can also take over the id of one that was merged away.
            ex["id"] = override["id"]
        if override.get("name"):
            ex["aliases"].insert(0, ex["name"])
            # "id" keeps the old id when a rename only makes the name more precise, so
            # routines and saved links that store the id still find the exercise.
            ex["name"], ex["id"] = override["name"], override.get("id") or slug(override["name"])
        if override.get("searchOnlyAliases"):
            ex["searchOnlyAliases"] = list(override["searchOnlyAliases"])
        if override.get("video"):
            ex["video"] = override["video"]
        if "unilateral" in override:
            ex["unilateral"] = override["unilateral"]
        if override.get("credit") and (not credit or "cues" in override.get("replace", [])):
            credit = dict(override["credit"])
        fallback = self.data.get("vaultMuscles", {}).get(stem)
        if fallback and not ex["primary"]:
            ex["primary"], ex["secondary"] = list(fallback["primary"]), list(fallback["secondary"])
            self.review.append("%s: no muscles in the note; used a best guess" % where)
        if credit:
            ex["credit"] = credit
        if not ex["cues"] and stem in self.data["freeExerciseDb"]:
            entry = self.fedb["exercises"][self.data["freeExerciseDb"][stem]]
            ex["cues"] = entry["instructions"]
            ex["cuesSource"] = "free-exercise-db"
        return ex

    def from_catalog(self, name, entry, levels, areas, placements):
        where = "catalog " + name
        info = self.data["catalogMuscles"].get(name)
        if info is None:
            if name not in self.data["catalogUnplaced"]:
                self.problems.append("%s: no muscles in data.json" % where)
            info = {"pattern": None, "primary": [], "secondary": []}
        if info.get("check"):
            self.review.append("%s: muscles are a best guess from the name" % where)
        eq = [e for e in entry.get("equipment", []) if e != "None"]
        ex = {
            "id": slug(name), "name": name,
            "pattern": info["pattern"], "primary": list(info["primary"]),
            "secondary": list(info["secondary"]),
            "equipment": self.equipment(eq, where),
            "level": min(levels, key=LEVEL_ORDER.index) if levels else None,
            "unilateral": bool(entry.get("singleSided", False)),
            "cues": list(info.get("cues", [])), "variations": [], "variationOf": None,
            "swaps": [], "tags": [], "aliases": list(info.get("aliases", [])),
            "video": entry.get("videoPath"), "source": "workoutrandomizer",
            "workoutRandomizer": wr_block(entry, levels, areas, placements),
        }
        if info.get("credit"):
            ex["credit"] = dict(info["credit"])
        if info.get("name"):
            # A clearer name for the shared library only. The id and WorkoutRandomizer's
            # catalog keep the old name, which installed copies of that app look videos up by.
            ex["aliases"].insert(0, name)
            ex["name"] = info["name"]
            ex["workoutRandomizer"]["name"] = name
        return ex


# WorkoutRandomizer's warm-up, cool-down and stretch lists. Only exercises listed in one of
# these (directly or as an extra category) are played as Move or Hold, so only they carry `mode`.
WR_STRETCH_AREAS = {"Morning Stretches", "Evening Recovery", "Cool Down", "Warm-Up: Hips", "Warm-Up: Full Body"}


def wr_block(entry, levels, areas, placements):
    """WorkoutRandomizer's own catalog fields, kept exactly, so the app (or a site build step)
    can rebuild /exercises.json from this file without losing anything."""
    extra = list(entry.get("additionalCategories") or [])
    related = list(entry.get("relatedFocusAreas") or [])
    block = {
        "focusAreas": areas,
        "levels": sorted(set(levels), key=LEVEL_ORDER.index),
        "listedUnder": placements,
    }
    if extra:
        block["extraCategories"] = extra
    if related:
        block["relatedFocusAreas"] = related
    if ({a for a, _ in placements} | set(extra)) & WR_STRETCH_AREAS:
        block["mode"] = "move" if entry.get("isMovement") else "hold"
    if entry.get("singleSided"):
        block["singleSided"] = True
    legacy_eq = [e for e in entry.get("equipment", []) if e != "None"]
    if legacy_eq:
        block["equipment"] = legacy_eq
    return block


def catalog_entries(catalog):
    seen = {}
    for area, by_level in catalog["exercises"].items():
        for level, items in by_level.items():
            for e in items:
                rec = seen.setdefault(e["name"], {"entry": e, "levels": [], "areas": [], "placements": []})
                rec["levels"].append(LEVELS.get(level, "intermediate"))
                rec["placements"].append([area, level])
                for a in [area] + e.get("relatedFocusAreas", []) + e.get("additionalCategories", []):
                    if a not in rec["areas"]:
                        rec["areas"].append(a)
    return seen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vault", required=True)
    ap.add_argument("--catalog", default=str(SITE / "exercises.json"))
    ap.add_argument("--out", default=str(SITE / "fitness" / "v1" / "exercises.json"))
    ap.add_argument("--revision", default=datetime.date.today().isoformat())
    args = ap.parse_args()

    vocab = json.loads((HERE / "vocab.json").read_text(encoding="utf-8"))
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    fedb = json.loads((HERE / "fedb-excerpt.json").read_text(encoding="utf-8"))
    b = Build(vocab, data, fedb)

    notes = read_vault(Path(os.path.expanduser(args.vault)))
    if not notes:
        sys.exit("No exercise notes found in %s" % args.vault)
    raw_catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    catalog = catalog_entries(raw_catalog)

    by_name = {}
    for stem, (props, body, _) in notes.items():
        if stem in data.get("exclude", {}):
            b.excluded.append("%s: %s" % (stem, data["exclude"][stem]))
            continue
        by_name[stem] = b.from_note(stem, props, body)
    # Notes not copied from the vault yet: build them from noteOverrides alone.
    # Once the real note is in the vault, it is used instead and the overrides fill its gaps.
    for stem in data.get("notesNotCopied", []):
        if stem not in notes and stem not in by_name:
            by_name[stem] = b.from_note(stem, {}, "")
    # Two catalog entries for one exercise: only the kept one goes in the file. The old name is an
    # alias in its catalogMuscles entry; /exercises.json lists both until no installed app needs it.
    for old, kept in data["sameExercise"].items():
        if old != kept and old in catalog and kept in catalog:
            del catalog[old]
    same = {v: k for k, v in data["sameExercise"].items()}
    for name, rec in catalog.items():
        cat = b.from_catalog(name, rec["entry"], rec["levels"], rec["areas"], rec["placements"])
        if name in same and same[name] in by_name:
            ex = by_name.pop(same[name])
            if ex["name"] != name:
                ex["aliases"].append(ex["name"])
            # The catalog entry says whether it is done one side at a time.
            ex.update(id=cat["id"], name=name, video=cat["video"], level=cat["level"], unilateral=cat["unilateral"],
                      workoutRandomizer=cat["workoutRandomizer"], source="casey+workoutrandomizer")
            if not ex["primary"]:
                ex["primary"], ex["secondary"] = cat["primary"], cat["secondary"]
            if not ex["pattern"]:
                ex["pattern"] = cat["pattern"]
            by_name[name] = ex
        elif name in by_name and by_name[name]["name"] != name:
            # The note was renamed in noteOverrides because it is a different move
            # with the same name: keep both, and drop the shared name from its aliases.
            ex = by_name.pop(name)
            ex["aliases"] = [a for a in ex["aliases"] if a != name]
            by_name[ex["name"]] = ex
            by_name[name] = cat
        elif name in by_name:
            b.problems.append("'%s' is both a note and a catalog entry; add it to sameExercise" % name)
        else:
            by_name[name] = cat

    def ref(name):
        ex = by_name.get(name)
        return ex["id"] if ex else None

    for child, parent in data["variationOf"].items():
        if child in by_name and ref(parent):
            by_name[child]["variationOf"] = ref(parent)
    for frm, to, when in data["swaps"]:
        if frm in by_name and ref(to):
            by_name[frm]["swaps"].append({"to": ref(to), "when": when})
        else:
            b.review.append("swap %s -> %s skipped: one of them isn't in the file" % (frm, to))

    kinds = {e["id"]: e["kind"] for e in vocab["equipment"]}
    no_band = set(data.get("noBandAlternative", []))
    for ex in by_name.values():
        cable = "cable-machine" in ex["equipment"] or re.search(r"\bcable\b", ex["name"], re.I)
        if cable:
            # A cable exercise needs the machine; a band (anchored as needed) can stand in.
            if "cable-machine" not in ex["equipment"]:
                b.cable_by_name.append(ex["name"])
            ex["equipment"] = ["cable-machine"] + [e for e in ex["equipment"]
                                                   if e not in ("cable-machine", "resistance-band", "squat-rack")]
            if ex["name"] not in no_band and not ex.get("alternatives"):
                ex["alternatives"] = [[e if e != "cable-machine" else "resistance-band" for e in ex["equipment"]]]
        heavy = [e for e in ex["equipment"] if kinds.get(e) in ("weight", "cable")]
        ex["apps"] = ["eet"] if heavy else ["eet", "bwwr"]
        if not ex["pattern"]:
            b.review.append("%s: no movement pattern" % ex["name"])
        if not ex["primary"] and ex["pattern"] != "breathing":
            b.review.append("%s: no muscles" % ex["name"])
        if not ex["aliases"]:
            del ex["aliases"]
        for k in ("cues", "variations", "swaps", "tags"):
            if not ex[k]:
                del ex[k]

    out = {
        "format": 1, "minFormat": 1, "revision": args.revision,
        "credits": [fedb["source"]],
        "apps": vocab["apps"],
        "workoutRandomizer": {"focusAreas": raw_catalog["focusAreas"], "difficulties": raw_catalog["difficulties"]},
        "muscles": vocab["muscles"], "equipment": vocab["equipment"], "patterns": vocab["patterns"],
        "exercises": sorted(by_name.values(), key=lambda e: e["name"].lower()),
    }
    sys.path.insert(0, str(HERE))
    import bwwr_listings
    b.problems += bwwr_listings.apply(out, data)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print("Wrote %s: %d exercises (%d from notes, %d from the catalog)." % (
        args.out, len(out["exercises"]),
        sum(1 for e in out["exercises"] if e["source"].startswith("casey")),
        sum(1 for e in out["exercises"] if e["source"] == "workoutrandomizer")))
    for title, rows in (("Problems", b.problems), ("To review", b.review),
                        ("Left out on purpose", b.excluded),
                        ("Set to cable machine because the name says cable", b.cable_by_name),
                        ("Cue lines left out as personal (not written to the file)", b.dropped)):
        if rows:
            print("\n%s (%d):" % (title, len(rows)))
            for r in rows:
                print("  - " + r)
    import check_exercises
    errors = check_exercises.check(out)
    for e in errors:
        print("CHECK FAILED: " + e)
    sys.exit(1 if errors or b.problems else 0)


if __name__ == "__main__":
    main()
