# Shared exercise file

`fitness/v1/exercises.json` is the exercise and swap list that WorkoutRandomizer and
ExpandableExerciseTimer will share. It's built from Casey's Obsidian exercise notes plus
WorkoutRandomizer's current catalog (`/exercises.json`, which stays as it is for apps
already installed). The plan behind it is the "Workout apps plan" doc.

## Rebuild

```
python3 fitness/_src/build_exercises.py --vault "/path/to/Fitness Things/Exercises"
python3 fitness/_src/check_exercises.py
```

The builder prints anything to review, then runs the checks. It exits with an error if a
muscle, equipment item, pattern, swap or variation points at something that isn't defined.

## Files

- `vocab.json`: the muscle, equipment and movement-pattern lists, and how the names used in
  the notes map onto them.
- `data.json`: hand-kept data. `vaultPatterns` gives each note its movement pattern.
  `catalogMuscles` gives WorkoutRandomizer's catalog its muscles; entries with
  `"check": true` are best guesses from the name, and `catalogUnplaced` lists the ones
  not placed yet. `sameExercise`, `variationOf` and `swaps` link exercises by name.
  `exclude` lists notes left out on purpose, with the reason. `noteOverrides` fills
  fields a note leaves empty (muscles, equipment, cues with their credit, aliases), or
  replaces the fields named in its `replace` list. `unilateral` there overrides the guess from
  the name. Its `alternatives` lists stand-in
  equipment sets for a note. `cueFixes` maps typos in the notes' form cues (exact text) to their fix, or to "" to leave that text out (a cue left empty is dropped); the builder
  applies them and starts every cue with a capital letter. A `name` in `noteOverrides` renames the
  note; when a catalog entry has the note's old name and they are different moves (like
  Swipers), both are kept as separate exercises.
- `fedb-excerpt.json`: the few free-exercise-db entries used to fill empty cues. That
  dataset is public domain (Unlicense).

## What stays out

12RM weights, favourites and any cue line written in the first person or about an
injury are left out of the file. They stay in the notes and in each app's history.

## Which app can use an exercise

Each equipment item has a `kind`: `weight`, `cable` or `gear`. An exercise that needs a
weight or a cable machine, or whose name says cable, gets `"apps": ["eet"]`
(ExpandableExerciseTimer only). Everything else gets `["eet", "bwwr"]`, so Bodyweight
WorkoutRandomizer never offers weights or cables. Bands, a pull-up bar, an exercise ball, a
slam ball and a jump rope are `gear`: BWWR has an equipment button for each.

Being marked for `bwwr` isn't enough for BWWR to show an exercise: it also needs a
`workoutRandomizer` block. Exercises that aren't in the old `/exercises.json` get one from
`bwwrListings` in data.json (area, level, equipment labels). After adding one there, run
`python3 fitness/_src/bwwr_listings.py`, which needs no vault, and change the file's `revision`.
An equipment label BWWR has no button for yet gets a plain one, so it can still be picked.

A cable exercise (cable machine in its equipment, or a name that says cable) lists
`"equipment": ["cable-machine"]` and `"alternatives": [["resistance-band"]]`: a band can
stand in when there's no machine. An app treats an exercise as doable when its
`equipment` or any one `alternatives` set is available. Add an exercise's name to
`noBandAlternative` in data.json if a band won't work for it. Cable exercises stay
ExpandableExerciseTimer only.

## Format

Top level: `format`, `minFormat`, `revision`, `credits`, `apps`, `muscles`, `equipment`,
`patterns`, `exercises`. An app reads the file only when `minFormat` is at or below the
format it knows. Each exercise has `id`, `name`, `pattern`, `primary`, `secondary`,
`equipment` (empty means none), `level`, `unilateral`, `variationOf`, `video`,
`source` and `apps`. It may also have `alternatives`, `aliases`, `cues`, `cuesSource`, `credit`, `variations`
(names only), `swaps` (`to` and `when`), `tags` and `workoutRandomizer`.
`searchOnlyAliases` repeats the aliases that should find the exercise but not be shown as
"Also called"; an app that doesn't know the field shows them.

### The `workoutRandomizer` block

WorkoutRandomizer's own catalog fields, kept exactly so the app can rebuild its catalog from
this file. `focusAreas` and `levels` are a readable summary. The exact fields are
`listedUnder` (each `[focus area, level]` list the exercise appears in, with the app's own
level names), `extraCategories`, `relatedFocusAreas`, `mode` (`move` or `hold`; only on
exercises in a warm-up, cool-down or stretch list, since only those are played that way),
`singleSided` and `equipment` (the app's own labels, such as `Chair/Box/Bench`). The file's
top-level `workoutRandomizer` keeps the app's focus-area and level order.

`python3 fitness/_src/wr_catalog.py --check` rebuilds the old `/exercises.json` layout from
this file and lists any difference; `--out PATH` writes it.

# Routine file

`fitness/v1/routines.json` lists the routines both apps can pick up. It's edited by hand.
After an edit, change the file's `revision` (any new string, such as today's date and a
number), raise the edited routine's own `revision`, and run:

```
python3 fitness/_src/check_routines.py
```

The "Every Exercise Plan" series is the one part that isn't hand-edited: it takes
ExpandableExerciseTimer through every exercise in exercises.json once (bodyweight moves timed,
the rest 12 reps), so rebuild it whenever exercises are added or removed:

```
python3 fitness/_src/build_every_exercise_plan.py
```

It rewrites only that series and raises a day's revision only when its steps changed.

## Routine fields

- `id`: lower-case words joined by hyphens. Never change it once the file is live: the apps
  remember routines by it.
- `revision`: a whole number from 1. Raise it when the steps change, so the apps can tell
  their copy is out of date.
- `name`, `description`, `credit` (`name`, `url`, `label`), `accent` (a colour name) and
  `icon` (an SF Symbol name).
- `apps`: `bwwr`, `eet` or both. WorkoutRandomizer plays timed routines only.
- `style`: `timed` (fixed seconds per step, like WorkoutRandomizer's saved routines) or
  `sets` (sets, reps and supersets, like ExpandableExerciseTimer's).
- `kind`: `workout`, `stretch`, `core` or `cardio` (how WorkoutRandomizer files it in Apple Health).
- `series` names the program a routine belongs to; Browse Routines and My Programs show one row per series. `category` is a WorkoutRandomizer folder, used when there's no `series` (and by WorkoutRandomizer versions before series sections).
- `group`: the filter the program is under in Browse Routines, one of the file's top-level `groups` (which also
  sets the order of the filters). Every routine in a series needs the same one; built-in routines need none.
- `builtIn`: for routines an app already has compiled in, that app's id for its own copy,
  so the app doesn't add a second copy.
- `steps`: see below.

## Steps

Every step has `name` (what the app shows). `exercise` is optional: the id of the same
exercise in exercises.json, when there is one.

Timed steps: `seconds`, `rest` (after the step), `sides` (2 runs left then right),
`restEachSide` (rest after each side, not just after both) and `move` (`hold` or `move`).

Sets steps: `sets`, and either `seconds` (a timed set) or `reps` with an optional `repsMax`
(no `reps` means to failure). `rest` follows each set. `link: true` joins a step to the one
before it as a superset. The first step of a linked group can have `rounds` (how many times
the group repeats), `timeBudget` (seconds for the group) and `timeBudgetScope`
(`perRound` or `wholeChain`). `notes` is free text.

## Format changes

`format` and `minFormat` work as in exercises.json: an app skips the file when `minFormat`
is newer than it understands. A new step type or mechanic needs an app update first (App
Review guideline 2.5.2: the files are data only).


# Turning a workout page into routines

Two tools share one parser, `fitness/convert/routine-import.js`:

- **The converter page**, [/fitness/convert/](https://bigdoodr.github.io/fitness/convert/), for
  anyone. Paste a workout (or drop text, a link or a saved page on it), check what it found,
  and download a file that ExpandableExerciseTimer (Routines → Import) or WorkoutRandomizer
  (Saved → Import) can open. Everything runs in the visitor's browser; nothing is sent anywhere.
  Fetching a page by its address only works for the few sites that allow it (most block other
  sites from reading them), so the page also offers a bookmarklet, which runs on the workout
  page itself and hands its text to the converter.
- **The script**, for adding routines to `fitness/v1/routines.json`:

```
node fitness/_src/page_to_routines.js https://example.com/workout --credit "Athlean-X"
node fitness/_src/page_to_routines.js saved-page.html --app bwwr --category HIIT
pbpaste | node fitness/_src/page_to_routines.js - --title "Push Day" --series "Perfect PPL Split"
```

It prints the entries on stdout and a review on stderr (each exercise, what it read, and which
exercise in exercises.json it linked, with close-name guesses flagged). Add `--write` to put
them in routines.json, change the file's revision and run check_routines.py, or `--files DIR`
to also write the importable files. `--help` lists the rest. Node 18 or later, no packages.
A site that refuses the script's fetch can be saved from the browser and passed as a file.

What it reads: numbered or lettered lists (`1.`, `1A`/`1B` and `A1`/`A2` for supersets),
headings with the prescription in them (`W-RAISE (5 REPS)`), tables with Exercise / Sets /
Reps / Rest columns, `Circuit (3 rounds)` and `Repeat 3 times`, `Day 1` / `Workout A`
headings that start a new routine, and sets and reps written most of the usual ways
(`3x8-12`, `3 sets of 10`, `Sets: 3, Reps: 10`, `45 seconds`, `to failure`, `each side`,
`rest 60 seconds`). Prose that describes a workout without numbers needs editing by hand.

How it maps: EET routines keep sets, reps, rest and supersets (`style: sets`). Anything for
WorkoutRandomizer is `style: timed`: every set and round becomes its own step, reps become
seconds (3 seconds a rep by default, at least 20), and only exercises marked for `bwwr` are
linked, under WorkoutRandomizer's own name so its videos are found. Names are matched to
exercises.json by name and alias, then by a close-name score; check the flagged ones.

Tests: `node fitness/_src/test_routine_import.js` (also runs check_routines.py on the output).
