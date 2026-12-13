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
  replaces the fields named in its `replace` list. Its `alternatives` lists stand-in
  equipment sets for a note. A `name` in `noteOverrides` renames the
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
WorkoutRandomizer never offers weights or cables. Resistance bands are `gear`, so band
exercises can appear in BWWR once it has a band filter.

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
(names only), `swaps` (`to` and `when`), `tags` and `workoutRandomizer` (focus areas,
levels and move or hold).
