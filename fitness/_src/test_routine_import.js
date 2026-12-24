#!/usr/bin/env node
/*
 * Tests for fitness/convert/routine-import.js (the converter page and page_to_routines.js).
 *
 *   node fitness/_src/test_routine_import.js
 *
 * Parses sample pages written the ways workout sites lay routines out, then checks that:
 *   - the right exercises, sets, reps, times, rests and supersets come out;
 *   - every routines.json entry passes check_routines.py;
 *   - the EET and BWWR files have every field those apps' decoders require
 *     (EET: Routine/Exercise in WorkoutState.swift and Exercise.swift;
 *      BWWR: RoutineExportFile/SavedWorkoutRoutine/SavedRoutineExercise).
 */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const assert = require("assert/strict");
const { spawnSync } = require("child_process");
const RI = require("../convert/routine-import.js");

const ROOT = path.resolve(__dirname, "../..");
const library = RI.buildLibrary(JSON.parse(fs.readFileSync(path.join(ROOT, "fitness/v1/exercises.json"), "utf8")));

let failures = 0;
function test(name, fn) {
  try { fn(); console.log(`ok    ${name}`); }
  catch (e) { failures++; console.log(`FAIL  ${name}\n      ${e.message.split("\n").join("\n      ")}`); }
}
const pick = (s) => ({ name: s.name, sets: s.sets, reps: s.reps, repsMax: s.repsMax, seconds: s.seconds,
  failure: s.failure, rest: s.rest, sides: s.sides, link: s.link || undefined, rounds: s.rounds });
const clean = (o) => JSON.parse(JSON.stringify(o));

const SAMPLES = {
  // Numbered headings with the prescription in brackets, and the rest in the prose.
  headings: `## Best Ab Workout At Home
For each exercise you'll do the number of reps prescribed and then rest 10 seconds.
## 1.) W-RAISE (5 REPS)
Lie face down with your arms out in front of you.
## 2.) BLACK WIDOW KNEE SLIDES (45 SECONDS)
Do this for 45 seconds then rest 10 seconds and start again.
## 3.) PLANK (45 SECONDS)
## 4.) SIT UP ELBOW THRUST (ALTERNATE 5 REPS TO EACH SIDE)`,

  // Magazine style: days, supersets labelled 1A/1B, sets of reps.
  days: `Day 1: Upper Body
1A. Dumbbell Bench Press: 3 sets of 8-10 reps
1B. Bent-Over Row: 3 sets of 10 reps
2. Pushups — 3 x AMRAP
Rest 60 seconds between sets.

Day 2: Lower Body
1. Goblet Squat: 4 x 12
2. Reverse Lunge: 3 x 10 each leg
3. Side Plank: 2 x 30 sec per side, rest 30 seconds`,

  // A table copied from a page (cells arrive tab-separated).
  table: "Exercise\tSets\tReps\tRest\nBarbell Back Squat\t5\t5\t3 min\nHanging Leg Raises\t3\t12-15\t60",

  // A circuit with a round count and rest between rounds.
  circuit: `Circuit (3 rounds)
- 10 Push-ups
- 15 Squats
- 30 second Plank
Rest 60 seconds between rounds.`,

  // A whole page of HTML, with menus that mustn't be read as exercises.
  html: `<html><head><title>Leg Day | Example</title><meta property="og:site_name" content="Example Fitness"></head>
<body><nav><a>Shop</a> 3 x 10% off everything</nav><article><h1>The 20-Minute Leg Day</h1>
<p>Legs are worth training. This paragraph is here so the article is long enough to count as the page's main content, the way a real article's opening paragraphs would be.</p>
<table><tr><th>Exercise</th><th>Sets x Reps</th></tr><tr><td>DB Goblet Squats</td><td>3 x 12</td></tr><tr><td>DB Step Ups</td><td>3 x 10 each leg</td></tr></table>
<ol><li>Jump Squats &ndash; 30 seconds</li><li>Wall Sit &ndash; 45 sec</li></ol></article><footer>Rest 5 minutes</footer></body></html>`,
};

test("headings: names, reps and seconds from headings; rest from the prose", () => {
  const { routines } = RI.parse(SAMPLES.headings, { library });
  assert.equal(routines.length, 1);
  assert.equal(routines[0].name, "Best Ab Workout At Home");
  assert.deepEqual(routines[0].steps.map(pick).map(clean), [
    { name: "W-Raise", reps: 5, rest: 10 },
    { name: "Black Widow Knee Slides", seconds: 45, rest: 10 },
    { name: "Plank", seconds: 45, rest: 10 },
    { name: "Sit Up Elbow Thrust", reps: 5, rest: 10, sides: 2 },
  ]);
  assert.equal(routines[0].steps[0].match.id, "w-raises");
  assert.equal(routines[0].steps[2].match.id, "planks");
});

test("days: two routines, a superset, failure, sides", () => {
  const { routines } = RI.parse(SAMPLES.days, { library });
  assert.deepEqual(routines.map((r) => r.name), ["Day 1: Upper Body", "Day 2: Lower Body"]);
  assert.deepEqual(routines[0].steps.map(pick).map(clean), [
    { name: "Dumbbell Bench Press", sets: 3, reps: 8, repsMax: 10, rest: 0, rounds: 3 },
    { name: "Bent-Over Row", sets: 3, reps: 10, rest: 60, link: true },
    { name: "Pushups", sets: 3, failure: true, rest: 60 },
  ]);
  assert.deepEqual(routines[1].steps.map(pick).map(clean), [
    { name: "Goblet Squat", sets: 4, reps: 12 },
    { name: "Reverse Lunge", sets: 3, reps: 10, sides: 2 },
    { name: "Side Plank", sets: 2, seconds: 30, sides: 2, rest: 30 },
  ]);
  assert.equal(routines[0].steps[0].match.id, "db-flat-bench-press");
  assert.equal(routines[1].steps[0].match.id, "db-goblet-squats");
  assert.equal(routines[1].steps[0].match.confidence, "likely");
});

test("table: columns become sets, reps and rest", () => {
  const { routines } = RI.parse(SAMPLES.table, { library, title: "Strength Day" });
  assert.equal(routines[0].name, "Strength Day");
  assert.deepEqual(routines[0].steps.map(pick).map(clean), [
    { name: "Barbell Back Squat", sets: 5, reps: 5, rest: 180 },
    { name: "Hanging Leg Raises", sets: 3, reps: 12, repsMax: 15, rest: 60 },
  ]);
});

test("circuit: linked, 3 rounds, rest after the last exercise", () => {
  const { routines } = RI.parse(SAMPLES.circuit, { library });
  assert.deepEqual(routines[0].steps.map(pick).map(clean), [
    { name: "Push-ups", reps: 10, rest: 0, rounds: 3 },
    { name: "Squats", reps: 15, rest: 0, link: true },
    { name: "Plank", seconds: 30, rest: 60, link: true },
  ]);
});

test("html: article only, title and site name read", () => {
  const res = RI.parse(SAMPLES.html, { library });
  assert.equal(res.info.siteName, "Example Fitness");
  assert.equal(res.routines.length, 1);
  assert.equal(res.routines[0].name, "The 20-Minute Leg Day");
  assert.deepEqual(res.routines[0].steps.map((s) => s.name), ["DB Goblet Squats", "DB Step Ups", "Jump Squats", "Wall Sit"]);
  assert.equal(res.routines[0].steps[1].sides, 2);
});

test("prescriptions: common spellings", () => {
  const cases = [
    ["3x8-12", { sets: 3, reps: 8, repsMax: 12 }],
    ["4 × 30s", { sets: 4, seconds: 30 }],
    ["three sets of ten reps", { sets: 3, reps: 10 }],
    ["Sets: 3, Reps: 10-12", { sets: 3, reps: 10, repsMax: 12 }],
    ["1 minute", { seconds: 60 }],
    ["hold for 30-second intervals", { seconds: 30 }],
    ["2 sets to failure", { sets: 2, failure: true }],
    ["12 reps per side, 45 seconds rest", { reps: 12, sides: 2, rest: 45 }],
    ["rest 2-3 minutes", { rest: 120 }],
    ["no rest", { rest: 0 }],
  ];
  for (const [text, want] of cases) {
    const p = RI.readPrescription(text);
    const got = {};
    for (const k of Object.keys(want)) got[k] = p[k];
    assert.deepEqual(got, want, text);
  }
});

test("names with numbers in them stay whole", () => {
  const { routines } = RI.parse("1 Arm High Cable Row: 3 x 10\n3-Way Lunges - 2 x 8 each leg\n90/90 Stretch: 60 seconds", { library });
  assert.deepEqual(routines[0].steps.map((s) => s.name), ["1 Arm High Cable Row", "3-Way Lunges", "90/90 Stretch"]);
  assert.equal(routines[0].steps[0].match.id, "1-arm-high-cable-row");
});

test("a whole pasted page: menus and page furniture aren't exercises", () => {
  const page = `Skip to content
Shop
Sign In
Sale: 30% off all programs
5 min read
By Jeff Cavaliere, MSPT
Join 2 million members
The Best Arm Workout
If you want bigger arms, you need to train them right. Here's how.
1. DB Curls – 3 sets of 12
Rest: 90 seconds
2. Overhead Tricep Extensions – 3 x 10-12
3. Dips: 3 sets to failure
Share this article
Comments (24)
Get 3 months free`;
  const { routines } = RI.parse(page, { library });
  assert.equal(routines.length, 1);
  assert.equal(routines[0].name, "The Best Arm Workout");
  assert.deepEqual(routines[0].steps.map((s) => s.name), ["DB Curls", "Overhead Tricep Extensions", "Dips"]);
  assert.equal(routines[0].steps[0].rest, 90);
});

test("a section label before the exercise name is dropped", () => {
  const { routines } = RI.parse("1. **Warm-up:** Overhead band press, 2 sets of 15 with a 3-second hold on each rep.\n" +
    "2. **Rear delt finish:** Cable face pulls (or banded face pulls at home), 3 sets of 15, focusing on external rotation.", { library });
  assert.deepEqual(routines[0].steps.map((s) => [s.name, s.sets, s.reps, s.match && s.match.id]),
    [["Overhead band press", 2, 15, "band-overhead-press"], ["Cable face pulls", 3, 15, "cable-face-pulls"]]);
});

// ---------------------------------------------------------------- outputs

const parsedAll = Object.entries(SAMPLES).flatMap(([k, v]) => RI.parse(v, { library, title: k }).routines);

test("routines.json entries pass check_routines.py (EET sets, BWWR timed, both)", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "routine-import-"));
  fs.mkdirSync(path.join(tmp, "fitness/_src"), { recursive: true });
  fs.mkdirSync(path.join(tmp, "fitness/v1"), { recursive: true });
  fs.copyFileSync(path.join(__dirname, "check_routines.py"), path.join(tmp, "fitness/_src/check_routines.py"));
  fs.copyFileSync(path.join(ROOT, "fitness/v1/exercises.json"), path.join(tmp, "fitness/v1/exercises.json"));
  const routines = [];
  parsedAll.forEach((r, n) => {
    for (const apps of [["eet"], ["bwwr"], ["eet", "bwwr"]]) {
      const e = RI.toFeedRoutine(r, { apps, credit: { name: "Example", url: "https://example.com/" } });
      e.id = `${e.id}-${n}-${apps.join("-")}`;
      routines.push(e);
    }
  });
  fs.writeFileSync(path.join(tmp, "fitness/v1/routines.json"),
    JSON.stringify({ format: 1, minFormat: 1, revision: "test", about: "test", routines }, null, 2));
  const run = spawnSync("python3", [path.join(tmp, "fitness/_src/check_routines.py")], { encoding: "utf8" });
  fs.rmSync(tmp, { recursive: true, force: true });
  assert.equal(run.status, 0, run.stdout + run.stderr);
});

const isUUID = (v) => typeof v === "string" && /^[0-9A-F]{8}-[0-9A-F]{4}-4[0-9A-F]{3}-[89AB][0-9A-F]{3}-[0-9A-F]{12}$/i.test(v);
const isInt = (v) => Number.isInteger(v);
const isNum = (v) => typeof v === "number" && Number.isFinite(v);
const optional = (o, k, check) => !(k in o) || o[k] === null || check(o[k]);

test("EET files have every field EET's decoder requires", () => {
  for (const r of parsedAll) {
    for (const apps of [["eet"], ["eet", "bwwr"]]) {
      const file = RI.toEETFile(RI.toFeedRoutine(r, { apps }));
      assert.ok(isUUID(file.id) && typeof file.name === "string" && Array.isArray(file.exercises) && file.exercises.length);
      assert.ok(optional(file, "kind", (v) => v === "workout" || v === "timer"));
      for (const e of file.exercises) {
        const where = `${r.name} / ${e.name}`;
        assert.ok(isUUID(e.id), where);
        assert.equal(typeof e.name, "string", where);
        assert.equal(typeof e.isTimeBased, "boolean", where);
        assert.ok(isInt(e.sets) && e.sets >= 1, where);
        assert.ok(isNum(e.exerciseDuration) && isNum(e.restDuration), where);
        assert.ok(optional(e, "targetReps", isInt) && optional(e, "targetRepsMax", isInt), where);
        assert.ok(optional(e, "weightUnit", (v) => v === "lbs" || v === "kg"), where);
        assert.ok(optional(e, "isSupersetContinuation", (v) => typeof v === "boolean"), where);
        assert.ok(optional(e, "chainRepeatCount", isInt), where);
        assert.ok(optional(e, "groupTimeBudgetScope", (v) => v === "perRound" || v === "wholeChain"), where);
        assert.ok(optional(e, "catalogID", (v) => typeof v === "string"), where);
      }
      assert.equal(file.exercises[0].isSupersetContinuation, false);
    }
  }
});

test("BWWR files have every field BWWR's decoder requires", () => {
  for (const r of parsedAll) {
    const file = RI.toBWWRFile(RI.toFeedRoutine(r, { apps: ["bwwr"] }));
    assert.equal(file.format, "WorkoutRandomizerRoutine");
    assert.equal(file.version, 1);
    const x = file.routine;
    assert.ok(isUUID(x.id));
    for (const k of ["name", "routineDescription", "source", "sourceURL", "accentColorName", "systemImage"]) assert.equal(typeof x[k], "string", k);
    assert.ok(optional(x, "kind", (v) => ["workout", "stretch", "core", "cardio"].includes(v)));
    assert.ok(optional(x, "category", (v) => typeof v === "string"));
    assert.ok(x.exercises.length);
    for (const e of x.exercises) {
      assert.ok(isUUID(e.id));
      assert.equal(typeof e.name, "string");
      assert.ok(isInt(e.duration) && e.duration >= 1 && e.duration <= 3600);
      assert.ok(isInt(e.restDuration) && e.restDuration >= 0);
      assert.equal(typeof e.singleSided, "boolean");
      assert.equal(typeof e.restAfterEachSide, "boolean");
      assert.ok(e.moveType === "Hold" || e.moveType === "Move");
    }
  }
});

test("BWWR: sets and rounds are spelled out, weighted moves aren't linked", () => {
  const [day1] = RI.parse(SAMPLES.days, { library }).routines;
  const feed = RI.toFeedRoutine(day1, { apps: ["bwwr"] });
  // 3 rounds of the superset (2 exercises) + 3 sets of push-ups
  assert.equal(feed.steps.length, 9);
  assert.ok(!feed.steps.some((s) => s.exercise === "db-flat-bench-press"), "dumbbell work isn't marked for BWWR");
  assert.equal(feed.steps[feed.steps.length - 1].rest, 0);
  const push = feed.steps.find((s) => s.exercise === "push-ups");
  assert.ok(push && push.seconds === RI.DEFAULTS.failureSeconds);
});

console.log(failures ? `\n${failures} test(s) failed` : "\nAll tests passed");
process.exit(failures ? 1 : 0);
