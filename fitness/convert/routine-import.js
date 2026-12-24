/*
 * routine-import.js: turns the text (or HTML) of a page that lists a workout into routines for
 * ExpandableExerciseTimer (EET) and Bodyweight WorkoutRandomizer (BWWR).
 *
 * One file, two users:
 *   - the converter page on the site (fitness/convert/), loaded as a plain <script>, which
 *     sets window.RoutineImport;
 *   - the command-line script (fitness/_src/page_to_routines.js), which require()s it.
 * It has no dependencies and never talks to the network; callers hand it text.
 *
 * Outputs:
 *   - toFeedRoutine():  an entry for fitness/v1/routines.json (see fitness/_src/README.md).
 *   - toEETFile():      the routine file EET's Routines tab imports (its own Routine JSON).
 *   - toBWWRFile():     the "WorkoutRandomizerRoutine" file BWWR's Saved tab imports.
 *
 * Parsing is a set of heuristics, not magic: always look the result over before saving it.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.RoutineImport = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const DEFAULTS = {
    setsRest: 60,        // seconds between sets when the page doesn't say (EET, sets style)
    timedRest: 15,       // seconds after each step when the page doesn't say (BWWR, timed style)
    secondsPerRep: 3,    // turning reps into a work time for BWWR
    minWorkSeconds: 20,
    maxWorkSeconds: 300,
    failureSeconds: 45,  // "to failure" / AMRAP, in timed style
    fallbackSeconds: 30, // a timed step with nothing to go on
  };

  // ---------------------------------------------------------------- HTML to text

  const ENTITIES = {
    amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", ndash: "–", mdash: "—",
    times: "×", rsquo: "’", lsquo: "‘", rdquo: "”", ldquo: "“", hellip: "…", deg: "°",
    frac12: "½", middot: "·", bull: "•", minus: "−", prime: "′", Prime: "″",
  };

  function decodeEntities(s) {
    return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]*);/gi, (m, e) => {
      if (e[0] === "#") {
        const code = e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
        return Number.isFinite(code) && code > 0 && code < 0x110000 ? String.fromCodePoint(code) : m;
      }
      return Object.prototype.hasOwnProperty.call(ENTITIES, e) ? ENTITIES[e] : m;
    });
  }

  function looksLikeHTML(s) {
    return /<(html|body|article|main|div|p|table|ul|ol|li|h[1-6]|br|span|section)\b[^>]*>/i.test(s);
  }

  function attr(html, re) {
    const m = html.match(re);
    return m ? decodeEntities(m[1]).trim() : "";
  }

  /** Title, site name, description and canonical address from a page's HTML, where it has them. */
  function pageInfo(html) {
    if (!html || !looksLikeHTML(html)) return {};
    const meta = (prop) =>
      attr(html, new RegExp(`<meta[^>]+(?:property|name)=["']${prop}["'][^>]*content=["']([^"']*)["']`, "i")) ||
      attr(html, new RegExp(`<meta[^>]+content=["']([^"']*)["'][^>]*(?:property|name)=["']${prop}["']`, "i"));
    const strip = (s) => decodeEntities(s.replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ").trim();
    const h1 = html.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/i);
    const title = meta("og:title") || (h1 ? strip(h1[1]) : "") || attr(html, /<title[^>]*>([^<]*)<\/title>/i);
    return {
      title,
      siteName: meta("og:site_name"),
      description: meta("og:description") || meta("description"),
      url: meta("og:url") || attr(html, /<link[^>]+rel=["']canonical["'][^>]*href=["']([^"']*)["']/i),
    };
  }

  /** Plain text from HTML: one line per block, table cells split by tabs, headings marked "## ". */
  function htmlToText(html) {
    let h = String(html);
    h = h.replace(/<!--[\s\S]*?-->/g, " ");
    h = h.replace(/<(script|style|noscript|svg|iframe|template|nav|footer|aside|form|button|select|head)\b[\s\S]*?<\/\1\s*>/gi, " ");
    // Prefer the article or main content when the page marks it.
    const article = h.match(/<article\b[^>]*>([\s\S]*)<\/article>/i) || h.match(/<main\b[^>]*>([\s\S]*)<\/main>/i);
    if (article && stripTags(article[1]).trim().length > 200) h = article[1];
    h = h.replace(/<br\s*\/?>/gi, "\n");
    h = h.replace(/<h([1-6])\b[^>]*>/gi, "\n## ");
    h = h.replace(/<li\b[^>]*>/gi, "\n- ");
    h = h.replace(/<\/(td|th)\s*>/gi, "\t");
    h = h.replace(/<\/(p|div|li|h[1-6]|tr|section|table|thead|tbody|ul|ol|dt|dd|blockquote|figcaption|header|pre)\s*>/gi, "\n");
    h = h.replace(/<(p|div|tr|table|section|dt|dd|blockquote|figcaption|pre)\b[^>]*>/gi, "\n");
    h = stripTags(h);
    h = decodeEntities(h);
    return tidyText(h);
  }

  /**
   * Removes every tag, repeating until none is left, and drops a stray "<" that would start one.
   * The result is only ever used as plain text (a textarea's value, text nodes, JSON), never as HTML.
   */
  function stripTags(s) {
    let out = String(s), prev;
    do { prev = out; out = out.replace(/<[^<>]*>/g, ""); } while (out !== prev);
    return out.replace(/<(?=[a-z!\/?])/gi, "");
  }

  function tidyText(t) {
    const lines = String(t).replace(/\r\n?/g, "\n").split("\n").map((l) =>
      l.replace(/\*\*|__/g, "").replace(/(^|\s)\*(?=\S)|(?<=\S)\*(?=\s|$|[:.,;])/g, "$1").replace(/[ \u00a0\u2009\u202f]+/g, " ").replace(/ *\t */g, "\t").replace(/^\t+|\t+$/g, "").trim());
    const out = [];
    for (const l of lines) {
      if (!l && (!out.length || !out[out.length - 1])) continue;
      out.push(l);
    }
    return out.join("\n").trim();
  }

  // ---------------------------------------------------------------- exercise library

  const EXPAND = {
    db: "dumbbell", dbs: "dumbbell", dumbell: "dumbbell", bb: "barbell", kb: "kettlebell", kbs: "kettlebell",
    bw: "bodyweight", alt: "alternating", alternate: "alternating", ohp: "overhead press",
    rdl: "romanian deadlift", rdls: "romanian deadlift", sl: "single leg", "1": "one", single: "one",
    ext: "extension", extensions: "extension", tri: "tricep", triceps: "tricep", bi: "bicep", biceps: "bicep",
    pushup: "push up", pushups: "push up", pullup: "pull up", pullups: "pull up", chinup: "chin up",
    chinups: "chin up", situp: "sit up", situps: "sit up", stepup: "step up", stepups: "step up",
    inc: "incline", dec: "decline", lat: "lat", lats: "lat", rev: "reverse",
  };
  const DROP = new Set(["the", "a", "an", "with", "of", "on", "to", "for", "and", "in", "your", "x"]);
  const SOFT = new Set(["flat", "standard", "regular", "conventional", "traditional", "basic", "classic"]);
  const EQUIPMENT = new Set(["dumbbell", "barbell", "kettlebell", "cable", "band", "machine", "smith", "trx", "landmine", "plate", "ez", "bench"]);

  function singular(w) {
    if (w === "ups") return "up";
    if (w.length > 3 && /ies$/.test(w)) return w.slice(0, -3) + "y";
    if (w.length > 3 && /(ches|shes|sses|xes)$/.test(w)) return w.slice(0, -2);
    if (w.length > 3 && /s$/.test(w) && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
    return w;
  }

  function tokens(name) {
    const base = String(name).toLowerCase()
      .replace(/\([^)]*\)/g, " ")
      .replace(/&/g, " and ").replace(/['’`]/g, "")
      .replace(/[^a-z0-9]+/g, " ").trim();
    const out = [];
    for (const raw of base.split(" ")) {
      if (!raw) continue;
      const exp = EXPAND[raw] || raw;
      for (const w of exp.split(" ")) {
        const s = singular(w);
        if (!DROP.has(s)) out.push(s);
      }
    }
    return out;
  }

  const compact = (toks) => toks.join("");

  function trigrams(s) {
    const g = new Set();
    const p = `  ${s} `;
    for (let i = 0; i < p.length - 2; i++) g.add(p.slice(i, i + 3));
    return g;
  }

  function dice(a, b) {
    if (!a.size || !b.size) return 0;
    let n = 0;
    for (const x of a) if (b.has(x)) n++;
    return (2 * n) / (a.size + b.size);
  }

  /** An index over fitness/v1/exercises.json for matching names. */
  function buildLibrary(doc) {
    const entries = [];
    const byKey = new Map();
    for (const e of (doc && doc.exercises) || []) {
      const wr = e.workoutRandomizer || {};
      const names = [e.name, wr.name, ...(e.aliases || [])].filter(Boolean);
      const entry = {
        id: e.id, name: e.name, bwwrName: wr.name || e.name, apps: e.apps || [],
        unilateral: !!e.unilateral || !!wr.singleSided, mode: wr.mode || null,
        pattern: e.pattern || null, keys: [],
      };
      for (const n of names) {
        const full = tokens(n);
        // "DB Flat Bench Press" is what a page means by "Dumbbell Bench Press".
        const soft = full.filter((w) => !SOFT.has(w));
        for (const t of soft.length && soft.length !== full.length ? [full, soft] : [full]) {
          const key = compact(t);
          const bare = t.filter((w) => !EQUIPMENT.has(w));
          entry.keys.push({ tokens: new Set(t), bare: new Set(bare), grams: trigrams(key), bareGrams: trigrams(compact(bare)), key });
          if (!byKey.has(key)) byKey.set(key, entry);
        }
      }
      entries.push(entry);
    }
    return { entries, byKey, revision: doc && doc.revision };
  }

  /** The closest exercise in the library: {entry, score, confidence: "exact"|"likely"} or null. */
  function matchExercise(library, name) {
    if (!library || !name) return null;
    const t = tokens(name);
    if (!t.length) return null;
    const key = compact(t);
    const exact = library.byKey.get(key);
    if (exact) return { entry: exact, score: 1, confidence: "exact" };
    const ts = new Set(t);
    const grams = trigrams(key);
    const namesEquipment = t.some((w) => EQUIPMENT.has(w));
    let best = null, second = 0;
    for (const entry of library.entries) {
      let s = 0;
      for (const k of entry.keys) {
        let score;
        if (namesEquipment) {
          score = Math.max(dice(ts, k.tokens), 0.95 * dice(grams, k.grams));
          // Different equipment named on each side is a different exercise more often than not.
          for (const w of EQUIPMENT) if (ts.has(w) !== k.tokens.has(w)) score -= 0.15;
        } else {
          // The page didn't say what to hold ("Goblet Squat"): compare the rest of the name.
          score = Math.max(dice(ts, k.bare), 0.95 * dice(grams, k.bareGrams));
          if (k.bare.size !== k.tokens.size) score -= 0.05;
        }
        s = Math.max(s, score);
      }
      if (!best || s > best.score) { second = best ? best.score : 0; best = { entry, score: s }; }
      else if (s > second) second = s;
    }
    if (best && best.score >= 0.8 && best.score - second >= 0.04) {
      return { entry: best.entry, score: Math.round(best.score * 100) / 100, confidence: "likely" };
    }
    return null;
  }

  // ---------------------------------------------------------------- reading prescriptions

  const NUM_WORDS = {
    one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10,
    eleven: 11, twelve: 12, fifteen: 15, twenty: 20, thirty: 30, forty: 40, "forty-five": 45,
    fifty: 50, sixty: 60, ninety: 90, single: 1, double: 2,
  };
  const UNIT_AHEAD = "(?=[\\s-]+(?:sets?|reps?|repetitions?|rounds?|seconds?|minutes?|times|second|minute|secs?|mins?)\\b)";
  const NUM_WORD_RE = new RegExp(`\\b(${Object.keys(NUM_WORDS).join("|")})\\b${UNIT_AHEAD}`, "gi");

  const SEC = "(?:seconds?|secs?|sec|s)";
  const MIN = "(?:minutes?|mins?|min)";
  const TIME_UNIT = `(${SEC}|${MIN}|m)`;
  const RANGE = "(\\d+(?:\\.\\d+)?)(?:\\s*(?:-|–|—|to)\\s*(\\d+(?:\\.\\d+)?))?";
  const REPS_UNIT = "(?:reps?|repetitions?|rep)";

  function toSeconds(n, unit) {
    const v = parseFloat(n);
    if (!Number.isFinite(v)) return null;
    return /^m/i.test(unit || "") ? Math.round(v * 60) : Math.round(v);
  }

  /**
   * Reads sets, reps, time, rest, sides and rounds out of one line or cell.
   * Returns the fields found, `spans` ([start, end] of each match) and `first` (where the first
   * match starts), so the caller can tell the exercise's name from the prescription.
   */
  function readPrescription(input) {
    const text = String(input).replace(NUM_WORD_RE, (m) => String(NUM_WORDS[m.toLowerCase()]));
    const p = { spans: [] };
    let work = text;
    const take = (re, fn) => {
      re.lastIndex = 0;
      const m = re.exec(work);
      if (!m) return false;
      fn(m);
      p.spans.push([m.index, m.index + m[0].length]);
      work = work.slice(0, m.index) + " ".repeat(m[0].length) + work.slice(m.index + m[0].length);
      return true;
    };

    // Rest first, so "rest 10 seconds" isn't read as the work time.
    take(/\b(?:no|zero|without)\s+rest\b/i, () => { p.rest = 0; });
    if (p.rest == null) take(new RegExp(`\\brest(?:ing)?\\b\\s*(?:for|of|:|-|–|period|time|interval)?\\s*(?:about|around|up to|roughly|only)?\\s*${RANGE}\\s*${TIME_UNIT}\\b`, "i"),
      (m) => { p.rest = toSeconds(m[1], m[3]); });
    if (p.rest == null) take(new RegExp(`${RANGE}\\s*-?\\s*${TIME_UNIT}\\.?\\s*(?:of\\s+)?(?:rest|recovery|break)\\b`, "i"),
      (m) => { p.rest = toSeconds(m[1], m[3]); });
    if (p.rest == null) take(new RegExp(`\\brest\\b\\s*[:=]\\s*(\\d+)\\b(?!\\s*(?:-|–|to)?\\s*\\d)`, "i"),
      (m) => { p.rest = parseInt(m[1], 10); });

    // Rounds: "3 rounds", "repeat 3 times", "3x through".
    take(/\b(?:repeat|perform|do|complete)\b[^.\d]{0,30}?(\d+)\s*(?:times|x|rounds?|circuits?)\b|\b(?:\d+\s*(?:-|–|to)\s*)?(\d+)\s*(?:total\s+)?(?:rounds?|circuits?)\b|\b(\d+)\s*x\s*through\b/i,
      (m) => { p.rounds = parseInt(m[1] || m[2] || m[3], 10); });

    // Sets × reps or sets × time.
    take(new RegExp(`\\b(\\d+)(?:\\s*(?:-|–|to)\\s*\\d+)?\\s*(?:sets?)?\\s*[x×*]\\s*(?:(amrap|max|failure)|${RANGE}\\s*(${REPS_UNIT}|${SEC}|${MIN})?)(?![a-z])`, "i"), (m) => {
      p.sets = parseInt(m[1], 10);
      if (m[2]) p.failure = true;
      else if (m[5] && !/^r/i.test(m[5])) p.seconds = toSeconds(m[3], m[5]);
      else { p.reps = Math.round(parseFloat(m[3])); if (m[4]) p.repsMax = Math.round(parseFloat(m[4])); }
    });
    if (p.sets == null) take(new RegExp(`\\b(\\d+)(?:\\s*(?:-|–|to)\\s*\\d+)?\\s*(?:(?:working|descending|ascending|heavy|light|total|straight|warm-?up|drop|back-?off)\\s+)?sets?\\b\\s*(?:of|x|×|,|:|at|for)?\\s*(?:(amrap|max(?:imum)? reps|to failure)|${RANGE}\\s*(${REPS_UNIT}|${SEC}|${MIN})?)?`, "i"), (m) => {
      p.sets = parseInt(m[1], 10);
      if (m[2]) p.failure = true;
      else if (m[3] && m[5] && !/^r/i.test(m[5])) p.seconds = toSeconds(m[3], m[5]);
      else if (m[3]) {
        p.reps = Math.round(parseFloat(m[3]));
        if (m[4]) p.repsMax = Math.round(parseFloat(m[4]));
      }
    });
    if (p.sets == null) take(/\bsets?\s*[:=]\s*(\d+)/i, (m) => { p.sets = parseInt(m[1], 10); });
    if (p.reps == null && !p.failure) take(new RegExp(`\\breps?\\s*[:=]\\s*${RANGE}`, "i"), (m) => {
      p.reps = Math.round(parseFloat(m[1])); if (m[2]) p.repsMax = Math.round(parseFloat(m[2]));
    });
    if (p.reps == null && !p.failure && p.seconds == null) take(new RegExp(`\\b${RANGE}\\s*${REPS_UNIT}\\b`, "i"), (m) => {
      p.reps = Math.round(parseFloat(m[1])); if (m[2]) p.repsMax = Math.round(parseFloat(m[2]));
    });
    if (p.seconds == null && p.reps == null) {
      take(new RegExp(`\\b${RANGE}\\s*-?\\s*(${SEC}|${MIN})(?![a-z])`, "i"), (m) => { p.seconds = toSeconds(m[2] || m[1], m[3]); });
      if (p.seconds == null) take(/(?:^|\s)0?:([0-5]\d)\b/, (m) => { p.seconds = parseInt(m[1], 10); });
    }
    if (p.reps == null && p.seconds == null && !p.failure) {
      take(/\b(amrap|max(?:imum)? reps|as many (?:reps |rounds )?as (?:you )?(?:possible|can)|to failure|until failure|extinction)\b/i, () => { p.failure = true; });
    }
    take(/\b(?:each|per|every|to each)\s+(?:side|leg|arm|direction|way)\b|\/\s*(?:side|leg|arm)\b|\b(?:l|left)\s*\/\s*(?:r|right)\b|\beach\s+side\b/i, () => { p.sides = 2; });

    if (p.repsMax != null && p.repsMax <= (p.reps || 0)) delete p.repsMax;
    p.first = p.spans.length ? Math.min(...p.spans.map((s) => s[0])) : -1;
    p.text = text;
    p.rest_of = work;
    p.hasWork = p.sets != null || p.reps != null || p.seconds != null || !!p.failure;
    return p;
  }

  // ---------------------------------------------------------------- reading a page

  const PROSE_START = /^(do|perform|rest|for|you|you'll|you’ll|this|then|complete|repeat|aim|try|the|if|and|with|using|start|begin|keep|make|after|once|go|it|its|it's|take|move|hold|focus|between|each|every|when|as|we|i|our|to|in|on|so|but|or|now|here|note|tip)\b/i;
  const BOUNDARY = /^(?:workout|day|week|session|routine|phase|program|plan|monday|tuesday|wednesday|thursday|friday|saturday|sunday|(?:upper|lower|full)[- ]body|push|pull|legs?|arms|chest|back|shoulders)\b/i;
  const GROUP = /^(?:circuit|superset|super set|giant set|tri-?set|complex|emom|amrap)\b/i;
  const SECTION_WORDS = /^(?:\s*(?:warm[- ]?up|cool[- ]?down|finisher|finish|overload|activation|stretch|burnout|pump|primer|main|accessory|strength|power|conditioning|core|rear delt finish|explosive superset|superset|tri-?set|giant set|circuit|block|part|step|exercise|move|movement)\b[^:]{0,24})$/i;
  const SECTION = /^(?:warm[- ]?up|cool[- ]?down|finisher|stretch(?:es|ing)?|mobility|accessor(?:y|ies)|main (?:lift|work)|core)\b/i;
  const LABEL = /^(?:(?:exercise|move|movement|step)\s*)?#?\s*(\d{1,2})\s*([a-z])?\s*(?:[.):\]]+|\s-\s)\s*|^([a-z])\s*(\d{1,2})\s*(?:[.):\]-]+\s*|\s+)/i;

  function titleCase(s) {
    if (s !== s.toUpperCase() || !/[A-Z]/.test(s)) return s;
    return s.toLowerCase().replace(/(^|[\s(/-])([a-z])/g, (m, a, b) => a + b.toUpperCase())
      .replace(/\b(Db|Bb|Kb|Trx|Rdl|Ohp|Ez|Bw|Amrap|Emom|Hiit)\b/g, (m) => m.toUpperCase());
  }

  const ASIDE = /\s*\((?:or|aka|a\.k\.a\.|optional|see|pictured|e\.g\.|i\.e\.|each|per|both|alternating|shown)\b[^)]*\)/gi;

  function cleanName(s) {
    let n = String(s).replace(ASIDE, " ");
    // "Warm-up: Overhead Band Press" names the section, then the exercise.
    const colon = n.replace(/[\s:;,|–—-]+$/, "").split(/:\s+/);
    if (colon.length > 1 && SECTION_WORDS.test(colon[0]) && colon[colon.length - 1].trim()) n = colon[colon.length - 1];
    n = n
      .replace(/^[-*•·–—>\s]+/, "")
      .replace(/\(\s*\)/g, "")
      .replace(/[\s:;,|–—-]+$/, "")
      .replace(/^[\s:;,|–—-]+/, "")
      .replace(/\s*\(\s*$/, "")
      .replace(/\s{2,}/g, " ")
      .trim();
    // Drop leftover joining words at the ends ("Plank for", "of Push-ups").
    n = n.replace(/\s+(?:for|of|x|×|at|with|then|and|@)$/i, "").replace(/^(?:of|x|×|then|and)\s+/i, "").trim();
    n = n.replace(/\(\s*[^)]*$/, "").trim();
    return titleCase(n);
  }

  /** Page furniture: "5 min read", "Comments (24)", "Sale: 30% off", "Get 3 months free". */
  function isJunk(s) {
    const t = String(s).trim();
    if (/[%$€£©®™@#]|https?:|www\.|\.com\b/i.test(t)) return true;
    if (/^(?:min(?:ute)?s?\s+)?(?:read|reads|views?|likes?|comments?|shares?|ago|left|off|free|months? free|members?|followers?|subscribers?|calories|kcal|cal|video|watch)$/i.test(t)) return true;
    if (/\b(?:read|ago|off|free|members|subscribers|followers|sale|discount|shipping)$/i.test(t) && t.split(/\s+/).length <= 4) return true;
    return /^(?:share|comments?|related|subscribe|sign in|log in|join|shop|menu|search|advertisement|sponsored)\b/i.test(t);
  }

  function nameLike(s) {
    if (!s) return false;
    if (s.length > 60 || s.length < 3) return false;
    if (!/[a-z]/i.test(s)) return false;
    const words = s.split(/\s+/);
    if (words.length > 8) return false;
    if (PROSE_START.test(s) && words.length > 2) return false;
    if (/[.!?]$/.test(s) && words.length > 3) return false;
    if (/^(?:sets?|reps?|rest|time|duration|notes?|tempo|load|weight|rounds?)\b/i.test(s)) return false;
    if (isJunk(s)) return false;
    return true;
  }

  function splitLabel(line) {
    const m = line.match(LABEL);
    if (!m) return { label: null, rest: line };
    // "3 x 10 squats" starts with a number but has no label punctuation; LABEL requires it.
    if (m[1] != null) return { label: { group: m[1], sub: m[2] ? m[2].toLowerCase() : null }, rest: line.slice(m[0].length) };
    return { label: { group: m[3].toUpperCase(), sub: m[4] }, rest: line.slice(m[0].length) };
  }

  /** Columns of a table header row, or null. */
  function tableHeader(cells) {
    const low = cells.map((c) => c.toLowerCase().trim());
    const find = (re) => low.findIndex((c) => re.test(c));
    const map = {
      name: find(/^(exercise|exercises|movement|move|name|lift|drill)s?\b/),
      sets: find(/^(sets?|rounds?)\b/),
      reps: find(/^(reps?|repetitions?|reps\s*\/\s*time|reps or time)\b/),
      time: find(/^(time|duration|work|interval|seconds?|length)\b/),
      rest: find(/^(rest|recovery|break)\b/),
      notes: find(/^(notes?|tips?|cues?|tempo|comments?)\b/),
      combo: find(/sets?\s*(x|×|and|\/)\s*reps?/),
    };
    if (map.name < 0) map.name = cells.length >= 2 && (map.sets >= 0 || map.reps >= 0 || map.combo >= 0) ? 0 : -1;
    const hasWork = map.sets >= 0 || map.reps >= 0 || map.time >= 0 || map.combo >= 0;
    return map.name >= 0 && hasWork ? map : null;
  }

  function rowToLine(cells, map) {
    const get = (i) => (i >= 0 && i < cells.length ? cells[i].trim() : "");
    const bare = (v) => /^\d+(?:\.\d+)?(?:\s*(?:-|–|to)\s*\d+)?$/.test(v);
    const parts = [get(map.name), ":"];
    if (get(map.combo)) parts.push(get(map.combo));
    if (get(map.sets)) parts.push(bare(get(map.sets)) ? `${get(map.sets)} sets` : get(map.sets));
    if (get(map.reps)) parts.push(bare(get(map.reps)) ? `${get(map.reps)} reps` : get(map.reps));
    if (get(map.time)) parts.push(bare(get(map.time)) ? `${get(map.time)} seconds` : get(map.time));
    if (get(map.rest)) parts.push(bare(get(map.rest)) ? `rest ${get(map.rest)} seconds` : `rest ${get(map.rest)}`);
    return { line: parts.join(" "), notes: get(map.notes) };
  }

  /**
   * Finds the routines in a page's text.
   * @param {string} input  page text or HTML
   * @param {object} [opts] { library, title }
   * @returns {{ routines: Array, warnings: string[], info: object }}
   */
  function parse(input, opts = {}) {
    const isHTML = looksLikeHTML(input);
    const info = isHTML ? pageInfo(input) : {};
    const text = isHTML ? htmlToText(input) : tidyText(input);
    const library = opts.library || null;
    const warnings = [];
    const routines = [];
    let current = null;
    let group = null;          // an open circuit / superset heading
    let pending = null;        // a name-only line waiting for its sets and reps
    let lastStep = null;
    let lastStepLine = -99;
    let table = null;
    let groupSeq = 0;

    const newRoutine = (name) => {
      if (current && !current.steps.length) {
        current.name = current.name && name ? `${current.name} · ${name}` : name || current.name;
        return;
      }
      current = { name: name || "", steps: [], defaultRest: null, rounds: null };
      routines.push(current);
      group = null;
    };
    const routine = () => { if (!current) newRoutine(""); return current; };

    const addStep = (name, p, label, source, lineNo, extraNotes) => {
      const r = routine();
      const step = {
        name: cleanName(name), source,
        sets: p.sets, reps: p.reps, repsMax: p.repsMax, seconds: p.seconds,
        failure: p.failure || undefined, rest: p.rest, sides: p.sides, rounds: p.rounds,
        label, group: null, notes: extraNotes || undefined,
      };
      if (!step.name) return null;
      const prev = r.steps[r.steps.length - 1];
      if (prev && tokens(prev.name).join(" ") === tokens(step.name).join(" ")) {
        // The same exercise twice in a row is usually a heading and its caption.
        for (const k of ["sets", "reps", "repsMax", "seconds", "failure", "rest", "sides", "rounds", "notes"]) {
          if (prev[k] == null && step[k] != null) prev[k] = step[k];
        }
        lastStep = prev; lastStepLine = lineNo;
        return prev;
      }
      if (group) step.group = group.id;
      else if (label && label.sub) step.group = `L${label.group}`;
      if (library) {
        const m = matchExercise(library, step.name);
        if (m) step.match = { id: m.entry.id, name: m.entry.name, bwwrName: m.entry.bwwrName, apps: m.entry.apps,
          unilateral: m.entry.unilateral, mode: m.entry.mode, confidence: m.confidence, score: m.score };
      }
      r.steps.push(step);
      lastStep = step; lastStepLine = lineNo;
      return step;
    };

    const fill = (step, p) => {
      for (const k of ["sets", "reps", "repsMax", "seconds", "failure", "rest", "sides", "rounds"]) {
        if (step[k] == null && p[k] != null && !(k === "failure" && (step.reps != null || step.seconds != null))) {
          if ((k === "reps" || k === "failure") && step.seconds != null) continue;
          if (k === "seconds" && (step.reps != null || step.failure)) continue;
          step[k] = p[k];
        }
      }
    };

    const lines = text.split("\n");
    for (let i = 0; i < lines.length; i++) {
      let line = lines[i];
      if (!line) { pending = pending && i - pending.line <= 2 ? pending : null; table = null; continue; }

      // Markdown tables become tab-separated rows.
      if (/^\|.*\|$/.test(line)) {
        if (/^\|[\s:|-]+\|$/.test(line)) continue;
        line = line.slice(1, -1).split("|").map((c) => c.trim()).join("\t");
      }
      let heading = false;
      if (/^#{1,6}\s+/.test(line)) { heading = true; line = line.replace(/^#{1,6}\s+/, ""); }
      line = line.replace(/^[-*•·]\s+/, "");

      // Tables
      if (line.includes("\t")) {
        const cells = line.split("\t");
        const header = tableHeader(cells);
        if (header && cells.every((c) => !/\d/.test(c) || /sets?\s*x/i.test(c))) { table = header; continue; }
        if (table) {
          const row = rowToLine(cells, table);
          line = row.line;
          const { label, rest } = splitLabel(line);
          const p = readPrescription(rest);
          const nm = rest.slice(0, rest.indexOf(":")).trim();
          if (nameLike(cleanName(nm))) addStep(nm, p, label, lines[i], i, row.notes || undefined);
          continue;
        }
        line = cells.join(" : ");
      }

      const { label, rest } = splitLabel(line);
      const p = readPrescription(rest);
      const words = rest.split(/\s+/).length;
      // "10 Push-ups", "15 Squats": a bare count in front of the name is reps.
      if (!p.hasWork) {
        const lead = rest.match(/^(\d{1,3})(?:\s*(?:-|–|to)\s*(\d{1,3}))?\s+(?!(?:arm|leg|hand|way|side|point|count|inch|minute|min|second|sec|kg|lb)s?\b)(?=[a-z])/i);
        if (lead && parseInt(lead[1], 10) >= 2) {
          p.reps = parseInt(lead[1], 10);
          if (lead[2] && parseInt(lead[2], 10) > p.reps) p.repsMax = parseInt(lead[2], 10);
          p.hasWork = true;
          p.first = 0;
          p.rest_of = " ".repeat(lead[0].length) + p.rest_of.slice(lead[0].length);
        }
      }

      // Headings: routine boundaries, circuits and sections.
      if (!p.hasWork || (p.rounds != null && p.sets == null && p.reps == null && p.seconds == null)) {
        const h = cleanName(rest.replace(/\s*\(.*\)\s*$/, ""));
        const short = words <= 8 && !/[.!?]$/.test(rest.trim());
        if (short && GROUP.test(rest)) {
          routine();
          group = { id: `G${++groupSeq}`, rounds: p.rounds || null, name: h };
          current.groups = current.groups || {};
          current.groups[group.id] = group;
          pending = null;
          continue;
        }
        if (short && !label && (BOUNDARY.test(rest) && (heading || words <= 5 || /^(day|week|workout)\s*\d/i.test(rest)))) {
          newRoutine(h);
          pending = null;
          continue;
        }
        if (short && !label && SECTION.test(rest)) { group = null; pending = null; continue; }
      }

      // Prose: fills in what the last exercise is missing, and routine-wide rest or rounds.
      // A long line still lists an exercise when it opens with the name ("Side Plank: 2 x 30 sec per side, rest 30 seconds").
      const lead = p.first > 0 ? cleanName(rest.slice(0, p.first)) : "";
      const prose = (PROSE_START.test(rest) && !label && (words > 5 || /[.!?]$/.test(rest.trim()) || p.hasWork)) ||
        words > 24 || (words > 10 && !(nameLike(lead) && lead.split(/\s+/).length <= 8)) ||
        // "Rest: 90 seconds", "Repeat 3 times": no exercise, only a rest or a count.
        (!p.hasWork && (p.rest != null || p.rounds != null) && !nameLike(cleanName(p.rest_of)));
      if (prose) {
        if (p.hasWork || p.rest != null || p.sides || p.rounds != null) {
          const lowered = rest.toLowerCase();
          const wide = /\b(between|each exercise|every exercise|after each|all exercises|each set|between sets|whole|entire|circuit|all of)\b/.test(lowered);
          if (!wide && p.hasWork && pending && i - pending.line <= 4) {
            addStep(pending.name, p, pending.label, pending.source + " / " + line, i);
            pending = null;
            continue;
          }
          if (lastStep && i - lastStepLine <= 4 && !wide) fill(lastStep, p);
          else {
            routine();
            const perRound = /\b(between|after (?:each|every|the))\s+(rounds?|circuits?|supersets?)\b|\bafter (?:each|every|the) (?:round|circuit|superset)\b/.test(lowered);
            if (p.rest != null && perRound && group) group.rest = p.rest;
            else if (p.rest != null && perRound && current.steps.length && current.groupRest == null) current.groupRest = p.rest;
            else if (p.rest != null && current.defaultRest == null) current.defaultRest = p.rest;
            if (p.rounds != null) {
              if (group && group.rounds == null) group.rounds = p.rounds;
              else if (!group && current.rounds == null) current.rounds = p.rounds;
            }
          }
        }
        continue;
      }

      // An exercise with its sets and reps on the same line.
      if (p.hasWork) {
        let nm = p.first > 0 ? rest.slice(0, p.first) : p.rest_of;
        if (p.first > 0 && !nameLike(cleanName(nm))) nm = p.rest_of;
        nm = cleanName(nm.replace(/[–—]\s*$/, ""));
        if (nameLike(nm)) {
          addStep(nm, p, label, line, i);
          pending = null;
          continue;
        }
        if (isJunk(nm)) continue;
        // Just the numbers: they belong to the name line above.
        if (pending && i - pending.line <= 4) {
          addStep(pending.name, p, pending.label, `${pending.source} / ${line}`, i);
          pending = null;
          continue;
        }
        if (lastStep && i - lastStepLine <= 2) fill(lastStep, p);
        continue;
      }

      // A line that's only a name: keep it for the numbers that may follow.
      const nm = cleanName(rest);
      // "The Best Arm Workout" before any exercise is the workout's own name.
      if (!label && words <= 10 && /\b(workout|routine|program|plan|session|circuit)s?\b/i.test(nm) && !/[.!?]$/.test(rest.trim()) &&
          !isJunk(nm) && (!current || (!current.steps.length && !current.name))) {
        routine().titleCandidate = nm;
        continue;
      }
      if (nameLike(nm) && (label || heading || rest === rest.toUpperCase() || words <= 6)) {
        if (p.sides && lastStep && i - lastStepLine <= 1) { lastStep.sides = 2; continue; }
        pending = { name: nm, label, source: line, line: i, sides: p.sides };
        // A heading before any exercise may be the workout's own name.
        if (heading && !label &&
            (!current || (!current.steps.length && !current.name))) routine().titleCandidate = nm;
        continue;
      }
    }

    // Tidy each routine: superset links, defaults and names.
    const out = [];
    for (const r of routines) {
      if (!r.steps.length) continue;
      const steps = r.steps;
      // Link members of a superset (A1/A2, 1a/1b) or a circuit group.
      for (let k = 0; k < steps.length; k++) {
        const s = steps[k], prev = steps[k - 1];
        s.link = !!(prev && s.group && prev.group === s.group);
      }
      // A group of one isn't a superset.
      for (let k = 0; k < steps.length; k++) {
        const s = steps[k];
        if (s.group && !s.link && !(steps[k + 1] && steps[k + 1].link)) s.group = null;
      }
      for (let k = 0; k < steps.length; k++) {
        const s = steps[k];
        if (s.group && !s.link) {
          const g = r.groups && r.groups[s.group];
          let end = k;
          while (steps[end + 1] && steps[end + 1].link) end++;
          const members = steps.slice(k, end + 1);
          const rounds = (g && g.rounds) || Math.max(...members.map((m) => m.rounds || m.sets || 1));
          s.rounds = rounds > 1 ? rounds : undefined;
          // Rest between rounds goes after the last exercise; the others flow straight on.
          const roundRest = g && g.rest != null ? g.rest : r.groupRest;
          members.forEach((m, n) => {
            if (m.rest != null) return;
            if (n === members.length - 1) { if (roundRest != null) m.rest = roundRest; }
            else m.rest = 0;
          });
        }
      }
      if (r.rounds && r.rounds > 1 && !steps.some((s) => s.group)) {
        // "Repeat the circuit 3 times" with no circuit heading: the whole routine is one circuit.
        steps.forEach((s, k) => { s.group = "ALL"; s.link = k > 0; });
        steps[0].rounds = r.rounds;
        steps.forEach((s, k) => { if (s.rest == null) s.rest = k === steps.length - 1 ? (r.groupRest != null ? r.groupRest : r.defaultRest) : 0; });
      }
      for (const s of steps) {
        if (s.rest == null && r.defaultRest != null) s.rest = r.defaultRest;
        if (!s.sides && s.match && s.match.unilateral && /\b(each|per|single|one|1)\b/i.test(s.source)) s.sides = 2;
        delete s.label;
      }
      const titled = r.titleCandidate && !steps.some((s) => s.name === r.titleCandidate) ? r.titleCandidate : "";
      const name = cleanName(r.name || "") || titled || cleanName(opts.title || info.title || "") || "Imported Workout";
      out.push({ name, steps, warnings: [] });
    }
    if (!out.length) warnings.push("No exercises with sets, reps or times were found. Try pasting just the part of the page that lists the workout.");
    for (const r of out) {
      const unmatched = r.steps.filter((s) => !s.match).map((s) => s.name);
      if (library && unmatched.length) r.warnings.push(`Not in the exercise list: ${unmatched.join(", ")}.`);
      const guessed = r.steps.filter((s) => s.match && s.match.confidence === "likely").map((s) => `${s.name} → ${s.match.name}`);
      if (guessed.length) r.warnings.push(`Matched by a close name (check these): ${guessed.join("; ")}.`);
      const bare = r.steps.filter((s) => s.sets == null && s.reps == null && s.seconds == null && !s.failure).map((s) => s.name);
      if (bare.length) r.warnings.push(`No sets, reps or time given for: ${bare.join(", ")}.`);
    }
    return { routines: out, warnings, info: Object.assign({}, info, { text }) };
  }

  // ---------------------------------------------------------------- building outputs

  function slugify(s) {
    return String(s).toLowerCase().replace(/&/g, " and ").replace(/['’`]/g, "")
      .replace(/×/g, "x").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "imported-workout";
  }

  function uuid() {
    const c = typeof globalThis !== "undefined" && globalThis.crypto;
    if (c && typeof c.randomUUID === "function") return c.randomUUID().toUpperCase();
    const b = new Uint8Array(16);
    if (c && c.getRandomValues) c.getRandomValues(b); else for (let i = 0; i < 16; i++) b[i] = Math.floor(Math.random() * 256);
    b[6] = (b[6] & 0x0f) | 0x40; b[8] = (b[8] & 0x3f) | 0x80;
    const h = [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
    return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`.toUpperCase();
  }

  const HOLD_WORDS = /\b(hold|plank|stretch|hang|wall sit|isometric|pose|bridge hold|hollow|l-sit|dead hang|squeeze)\b/i;

  function guessKind(routine, name) {
    const n = `${name || ""} ${routine.name || ""}`.toLowerCase();
    if (/\b(stretch|mobility|yoga|flexibility|cool ?down)\b/.test(n)) return "stretch";
    if (/\b(hiit|cardio|tabata|conditioning|emom|metcon|interval)\b/.test(n)) return "cardio";
    if (/\b(abs?|core|six[- ]?pack|oblique)\b/.test(n)) return "core";
    const holds = routine.steps.filter((s) => HOLD_WORDS.test(s.name) || (s.match && s.match.mode === "hold")).length;
    if (holds && holds / routine.steps.length >= 0.8) return "stretch";
    return "workout";
  }

  const ICONS = { workout: "dumbbell.fill", stretch: "figure.flexibility", core: "figure.core.training", cardio: "figure.mixed.cardio" };

  function stepNotes(s) {
    const n = [];
    if (s.failure) n.push("To failure.");
    if (s.notes) n.push(String(s.notes).trim().replace(/([^.!?])$/, "$1."));
    return n.join(" ") || undefined;
  }

  function workSeconds(s, o) {
    if (s.seconds) return Math.min(Math.max(s.seconds, 1), 3600);
    if (s.failure) return o.failureSeconds;
    if (s.reps) {
      const reps = s.repsMax || s.reps;
      const raw = Math.ceil((reps * o.secondsPerRep) / 5) * 5;
      return Math.min(Math.max(raw, o.minWorkSeconds), o.maxWorkSeconds);
    }
    return o.fallbackSeconds;
  }

  function exerciseIdFor(s, apps) {
    if (!s.match) return undefined;
    return apps.every((a) => s.match.apps.includes(a)) ? s.match.id : undefined;
  }

  /** Steps in sets style (EET): sets, reps or seconds, supersets with rounds. */
  function setsSteps(routine, o, apps) {
    return routine.steps.map((s, k) => {
      const next = routine.steps[k + 1];
      const inGroup = s.link || (next && next.link);
      const step = {};
      const ex = exerciseIdFor(s, apps);
      if (ex) step.exercise = ex;
      // EET links the exercise by its id, so the page's own name can stay.
      step.name = s.name;
      let sets = inGroup ? 1 : s.sets || s.rounds || 1;
      let notes = stepNotes(s);
      if (s.seconds) {
        if (s.sides === 2) { sets *= 2; notes = [notes, "Alternate sides each set."].filter(Boolean).join(" "); }
        step.sets = sets;
        step.seconds = Math.min(Math.max(s.seconds, 1), 3600);
      } else {
        step.sets = sets;
        if (s.reps) { step.reps = s.reps; if (s.repsMax && s.repsMax > s.reps) step.repsMax = s.repsMax; }
        else if (!s.failure) { step.seconds = o.fallbackSeconds; }
        if (s.sides === 2) notes = [notes, "Each side."].filter(Boolean).join(" ");
      }
      step.rest = s.rest != null ? s.rest : (inGroup && next && next.link ? 0 : o.setsRest);
      if (s.link) step.link = true;
      if (!s.link && inGroup && s.rounds > 1) step.rounds = s.rounds;
      if (notes) step.notes = notes;
      return step;
    });
  }

  /** Steps in timed style (BWWR): every set and every round spelled out, reps turned into time. */
  function timedSteps(routine, o, apps) {
    const steps = routine.steps;
    const out = [];
    for (let k = 0; k < steps.length; k++) {
      let end = k;
      while (steps[end + 1] && steps[end + 1].link) end++;
      const members = steps.slice(k, end + 1);
      const rounds = members.length > 1 ? steps[k].rounds || 1 : steps[k].sets || steps[k].rounds || 1;
      for (let r = 0; r < rounds; r++) {
        members.forEach((s, m) => {
          const lastInRound = m === members.length - 1;
          const step = {};
          const ex = exerciseIdFor(s, apps);
          if (ex) step.exercise = ex;
          // BWWR finds an exercise's video by its name, so a linked step uses BWWR's own name.
          step.name = ex && apps.includes("bwwr") ? s.match.bwwrName : s.name;
          step.seconds = workSeconds(s, o);
          const rest = s.rest != null ? s.rest : o.timedRest;
          step.rest = members.length > 1 && !lastInRound ? Math.min(rest, s.rest != null ? s.rest : 0) : rest;
          step.sides = s.sides === 2 ? 2 : 1;
          const hold = s.match && s.match.mode ? s.match.mode === "hold" : HOLD_WORDS.test(s.name);
          step.move = hold ? "hold" : "move";
          const notes = [];
          if (s.reps) notes.push(`${s.reps}${s.repsMax ? `–${s.repsMax}` : ""} reps${s.sides === 2 ? " each side" : ""}.`);
          if (s.failure) notes.push("As many reps as you can.");
          if (notes.length && apps.every((a) => a === "eet")) step.notes = notes.join(" ");
          out.push(step);
        });
      }
      k = end;
    }
    if (out.length) out[out.length - 1].rest = 0;
    return out;
  }

  /**
   * One entry for fitness/v1/routines.json.
   * opts: { apps: ["eet"] | ["bwwr"] | ["eet","bwwr"], id, name, series, category, kind,
   *         description, credit: {name, url, label}, accent, icon, ...DEFAULTS overrides }
   * EET-only routines use the sets style; anything that includes BWWR is timed.
   */
  function toFeedRoutine(routine, opts = {}) {
    const o = Object.assign({}, DEFAULTS, opts);
    const apps = o.apps && o.apps.length ? o.apps : ["eet"];
    const style = o.style || (apps.includes("bwwr") ? "timed" : "sets");
    const name = o.name || routine.name;
    const kind = o.kind || guessKind(routine, name);
    const entry = { id: o.id || slugify(name), revision: 1, name, apps, style, kind };
    if (o.series) entry.series = o.series;
    if (o.category) entry.category = o.category;
    else if (apps.includes("bwwr")) entry.category = { stretch: "Stretches", core: "Core", cardio: "HIIT" }[kind] || "Workouts";
    entry.description = o.description || (o.credit && o.credit.name ? `Adapted from ${o.credit.name}.` : "An imported routine.");
    if (o.credit && o.credit.name) {
      entry.credit = { name: o.credit.name };
      if (o.credit.url && /^https:\/\//.test(o.credit.url)) entry.credit.url = o.credit.url;
      entry.credit.label = o.credit.label || "Read the article";
    }
    entry.accent = o.accent || "blue";
    entry.icon = o.icon || ICONS[kind] || "dumbbell.fill";
    entry.steps = style === "sets" ? setsSteps(routine, o, apps) : timedSteps(routine, o, apps);
    return entry;
  }

  /** The routine file EET's Routines tab imports (EET's own Routine JSON). */
  function toEETFile(feed) {
    const exercises = feed.steps.map((s) => {
      const e = {
        id: uuid(), name: s.name, isTimeBased: s.seconds != null,
        sets: feed.style === "timed" ? (s.sides === 2 ? 2 : 1) : s.sets || 1,
        exerciseDuration: s.seconds != null ? s.seconds : 30,
        restDuration: s.rest || 0,
        weightUnit: "lbs",
        isSupersetContinuation: feed.style === "sets" && !!s.link,
        chainRepeatCount: feed.style === "sets" && s.rounds ? s.rounds : 1,
        groupTimeBudgetScope: "perRound",
      };
      if (s.seconds == null && s.reps != null) e.targetReps = s.reps;
      if (s.seconds == null && s.repsMax != null) e.targetRepsMax = s.repsMax;
      let notes = s.notes || null;
      if (feed.style === "timed" && s.sides === 2) notes = [notes, "One set per side."].filter(Boolean).join(" ");
      if (notes) e.notes = notes;
      if (s.exercise) e.catalogID = s.exercise;
      return e;
    });
    const out = { id: uuid(), name: feed.name, exercises, kind: "workout" };
    if (feed.category && !feed.series) out.category = feed.category;
    if (feed.series) out.category = feed.series;
    return out;
  }

  /** The file BWWR's Saved tab imports. Needs a timed routine (see toFeedRoutine with apps ["bwwr"]). */
  function toBWWRFile(feed) {
    if (feed.style !== "timed") throw new Error("WorkoutRandomizer plays timed routines only; build the routine with apps [\"bwwr\"].");
    const routine = {
      id: uuid(),
      name: feed.name,
      routineDescription: feed.description || "",
      source: (feed.credit && feed.credit.name) || "Imported",
      sourceURL: (feed.credit && feed.credit.url) || "",
      exercises: feed.steps.map((s) => ({
        id: uuid(), name: s.name, duration: s.seconds, restDuration: s.rest || 0,
        singleSided: s.sides === 2, restAfterEachSide: !!s.restEachSide,
        moveType: s.move === "move" ? "Move" : "Hold",
      })),
      accentColorName: feed.accent || "blue",
      systemImage: feed.icon || "figure.flexibility",
    };
    if (feed.category) routine.category = feed.category;
    if (feed.kind) routine.kind = feed.kind;
    return { format: "WorkoutRandomizerRoutine", version: 1, routine };
  }

  /** A readable name for a site, from its address: "learn.athleanx.com" → "athleanx.com". */
  function siteFromURL(url) {
    try {
      const host = new URL(url).hostname.replace(/^(www|learn|m|blog)\./, "");
      return host;
    } catch (e) { return ""; }
  }

  return {
    DEFAULTS, parse, htmlToText, pageInfo, looksLikeHTML, readPrescription, buildLibrary, matchExercise,
    tokens, toFeedRoutine, toEETFile, toBWWRFile, slugify, uuid, siteFromURL, guessKind,
  };
});
