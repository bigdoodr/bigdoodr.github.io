#!/usr/bin/env node
/*
 * Turns a web page (or saved page, or pasted text) that lists a workout into entries for
 * fitness/v1/routines.json, and optionally into files EET or BWWR can import.
 *
 *   node fitness/_src/page_to_routines.js <url | page.html | page.txt | -> [options]
 *
 * Prints the entries as JSON on stdout and a review of what it found on stderr. Nothing is
 * changed unless you pass --write. Uses the same parser as the converter page on the site
 * (fitness/convert/routine-import.js). Needs Node 18 or later; no packages to install.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");
const RI = require("../convert/routine-import.js");

const ROOT = path.resolve(__dirname, "../..");
const ROUTINES = path.join(ROOT, "fitness/v1/routines.json");
const EXERCISES = path.join(ROOT, "fitness/v1/exercises.json");

const HELP = `Usage: node fitness/_src/page_to_routines.js <url | file | -> [options]

  <url>                 a page to fetch (https://...)
  <file>                a saved page (.html) or plain text
  -                     read the page's text or HTML from stdin (paste, then Ctrl-D)

Options
  --app eet|bwwr|both   which app the routines are for (default: eet). EET routines keep
                        sets and reps; anything for BWWR is timed (reps become seconds).
  --series NAME         EET series to list them under in Browse Routines
  --group NAME          with --write, the filter the program is under in Browse Routines
                        (default: the series' group, or the file's first one)
  --category NAME       BWWR folder (default: from the kind)
  --kind KIND           workout, stretch, core or cardio (default: guessed)
  --credit NAME         who made the routine (default: the site's name)
  --credit-url URL      link for the credit (default: the page's address)
  --label TEXT          the credit link's label (default: "Read the article")
  --name NAME           the routine's name (only with one routine)
  --id-prefix PREFIX    start every id with PREFIX-
  --only 1,3            keep only these routines, numbered as the review lists them
  --seconds-per-rep N   for timed routines (default: ${RI.DEFAULTS.secondsPerRep})
  --rest N              rest when the page gives none (default: ${RI.DEFAULTS.setsRest} for sets, ${RI.DEFAULTS.timedRest} for timed)
  --title TEXT          the page's title, when reading text that lacks one
  --write               add the entries to fitness/v1/routines.json, change its revision,
                        and run check_routines.py
  --replace             with --write, replace entries that have the same id (raises their revision)
  --files DIR           also write importable files to DIR (EET and/or BWWR, per --app)
  --quiet               print the JSON only
`;

function args(argv) {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-h" || a === "--help") o.help = true;
    else if (["--write", "--replace", "--quiet"].includes(a)) o[a.slice(2)] = true;
    else if (a.startsWith("--")) {
      const [k, v] = a.includes("=") ? [a.slice(2, a.indexOf("=")), a.slice(a.indexOf("=") + 1)] : [a.slice(2), argv[++i]];
      if (v === undefined) throw new Error(`${a} needs a value`);
      o[k] = v;
    } else o._.push(a);
  }
  return o;
}

async function readSource(src) {
  if (src === "-") return { body: fs.readFileSync(0, "utf8"), url: "" };
  if (/^https?:\/\//i.test(src)) {
    const res = await fetch(src, { headers: { "User-Agent": "Mozilla/5.0 (Macintosh) routine-import", Accept: "text/html,text/plain;q=0.9,*/*;q=0.5" }, redirect: "follow" });
    if (!res.ok) throw new Error(`${src} answered ${res.status}. Save the page from your browser and pass the file instead.`);
    return { body: await res.text(), url: res.url || src };
  }
  return { body: fs.readFileSync(src, "utf8"), url: "" };
}

function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function safeName(s) {
  return String(s).replace(/[\/\\:*?"<>|]+/g, "-").replace(/\s+/g, " ").trim() || "routine";
}

async function main() {
  const o = args(process.argv.slice(2));
  if (o.help || o._.length !== 1) { process.stderr.write(HELP); return o.help ? 0 : 2; }
  const appsArg = (o.app || "eet").toLowerCase();
  const apps = appsArg === "both" ? ["eet", "bwwr"] : [appsArg];
  if (!apps.every((a) => a === "eet" || a === "bwwr")) throw new Error("--app is eet, bwwr or both");

  const { body, url } = await readSource(o._[0]);
  const library = RI.buildLibrary(JSON.parse(fs.readFileSync(EXERCISES, "utf8")));
  const parsed = RI.parse(body, { library, title: o.title });
  const info = parsed.info || {};
  const pageURL = o["credit-url"] || info.url || url;
  const creditName = o.credit || info.siteName || RI.siteFromURL(pageURL) || "";

  let picked = parsed.routines.map((r, n) => ({ r, n: n + 1 }));
  if (o.only) {
    const keep = new Set(String(o.only).split(",").map((x) => parseInt(x, 10)));
    picked = picked.filter((x) => keep.has(x.n));
  }
  if (o.name && picked.length > 1) throw new Error("--name works with one routine; pick it with --only");

  const timed = apps.includes("bwwr");
  const entries = picked.map(({ r }) => {
    const name = o.name || r.name;
    const opts = {
      apps, name, series: o.series, category: o.category, kind: o.kind,
      credit: creditName ? { name: creditName, url: pageURL, label: o.label } : null,
    };
    if (o["seconds-per-rep"]) opts.secondsPerRep = Number(o["seconds-per-rep"]);
    if (o.rest != null) opts[timed ? "timedRest" : "setsRest"] = Number(o.rest);
    const e = RI.toFeedRoutine(r, opts);
    if (o["id-prefix"]) e.id = RI.slugify(`${o["id-prefix"]}-${e.id}`);
    return e;
  });

  if (!o.quiet) {
    const say = (s) => process.stderr.write(s + "\n");
    if (info.title) say(`Page: ${info.title}${pageURL ? ` (${pageURL})` : ""}`);
    if (!parsed.routines.length) say(parsed.warnings.join("\n"));
    parsed.routines.forEach((r, n) => {
      const kept = picked.some((x) => x.n === n + 1);
      say(`\n${n + 1}. ${r.name}: ${r.steps.length} exercises${kept ? "" : " (left out)"}`);
      for (const s of r.steps) {
        const what = [
          s.sets ? `${s.sets} sets` : null,
          s.reps ? `${s.reps}${s.repsMax ? "-" + s.repsMax : ""} reps` : null,
          s.seconds ? `${s.seconds}s` : null,
          s.failure ? "to failure" : null,
          s.sides === 2 ? "each side" : null,
          s.rest != null ? `rest ${s.rest}s` : null,
          s.rounds > 1 ? `${s.rounds} rounds` : null,
        ].filter(Boolean).join(", ");
        const m = s.match ? ` → ${s.match.id}${s.match.confidence === "likely" ? " (close name, check)" : ""}` : " → not in exercises.json";
        say(`   ${s.link ? "+ " : "- "}${s.name}: ${what || "nothing given"}${m}`);
      }
      for (const w of r.warnings) say(`   ! ${w}`);
    });
    if (timed && entries.some((e) => e.steps.some((s) => !s.exercise))) {
      say("\nBWWR plays bodyweight exercises; steps without an exercise id play with no video. Weighted or cable moves can't be linked for BWWR.");
    }
  }

  if (o.files) {
    fs.mkdirSync(o.files, { recursive: true });
    for (const e of entries) {
      if (apps.includes("eet")) {
        const f = path.join(o.files, `${safeName(e.name)} (EET).json`);
        fs.writeFileSync(f, JSON.stringify(RI.toEETFile(e), null, 2) + "\n");
        if (!o.quiet) process.stderr.write(`Wrote ${f}\n`);
      }
      if (apps.includes("bwwr")) {
        const f = path.join(o.files, `${safeName(e.name)} (BWWR).json`);
        fs.writeFileSync(f, JSON.stringify(RI.toBWWRFile(e), null, 2) + "\n");
        if (!o.quiet) process.stderr.write(`Wrote ${f}\n`);
      }
    }
  }

  if (o.write) {
    const feed = JSON.parse(fs.readFileSync(ROUTINES, "utf8"));
    for (const e of entries) {
      const at = feed.routines.findIndex((r) => r.id === e.id);
      const kin = feed.routines[at] || feed.routines.find((r) => e.series && r.series === e.series);
      const group = o.group || (kin && kin.group) || (feed.groups || [])[0];
      if (group) e.group = group;
      if (at >= 0 && !o.replace) throw new Error(`routines.json already has "${e.id}". Use --id-prefix or --replace.`);
      if (at >= 0) { e.revision = (feed.routines[at].revision || 1) + 1; feed.routines[at] = e; }
      else feed.routines.push(e);
    }
    // A new string each time the file changes: today's date, then .2, .3 on the same day.
    let rev = today();
    if (String(feed.revision).startsWith(rev)) {
      const n = parseInt(String(feed.revision).slice(rev.length + 1), 10);
      rev = `${rev}.${Number.isFinite(n) ? n + 1 : 2}`;
    }
    feed.revision = rev;
    fs.writeFileSync(ROUTINES, JSON.stringify(feed, null, 2) + "\n");
    if (!o.quiet) process.stderr.write(`\nAdded ${entries.length} routine(s) to fitness/v1/routines.json (revision ${rev}).\n`);
    const check = spawnSync("python3", [path.join(__dirname, "check_routines.py")], { stdio: "inherit" });
    if (check.status !== 0) return 1;
  }

  process.stdout.write(JSON.stringify(entries, null, 2) + "\n");
  return 0;
}

main().then((code) => process.exit(code), (err) => { process.stderr.write(`Error: ${err.message}\n`); process.exit(1); });
