/* The converter page (fitness/convert/). The parsing lives in routine-import.js. */
(function () {
  "use strict";
  const RI = window.RoutineImport;
  const $ = (id) => document.getElementById(id);
  const S = { library: null, libraryDoc: null, routines: [], info: {}, sourceURL: "" };

  const el = (tag, attrs, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids) if (kid != null) n.append(kid);
    return n;
  };

  function message(text, kind) {
    const box = $("fetchNote");
    box.textContent = text;
    box.className = kind ? `msg ${kind}` : "note";
  }

  // ------------------------------------------------------------ exercise list

  async function loadLibrary() {
    try {
      const res = await fetch("/fitness/v1/exercises.json", { cache: "no-cache" });
      S.libraryDoc = await res.json();
      S.library = RI.buildLibrary(S.libraryDoc);
      const list = el("datalist", { id: "exerciseNames" });
      for (const e of S.library.entries.slice().sort((a, b) => a.name.localeCompare(b.name))) list.append(el("option", { value: e.name }));
      document.body.append(list);
    } catch (e) {
      message("The exercise list didn't load, so exercises won't be linked. You can still convert the workout.", "bad");
    }
  }

  function matchFrom(entry, confidence) {
    return { id: entry.id, name: entry.name, bwwrName: entry.bwwrName, apps: entry.apps,
      unilateral: entry.unilateral, mode: entry.mode, confidence };
  }

  // ------------------------------------------------------------ input

  function setInputFromHTML(html, url) {
    S.info = RI.pageInfo(html);
    if (url) S.sourceURL = url;
    $("input").value = RI.htmlToText(html);
    afterInput();
  }

  function setInputText(text) {
    $("input").value = text;
    afterInput();
  }

  function afterInput() {
    const url = S.info.url || S.sourceURL;
    if (url && /^https:\/\//.test(url)) $("creditUrl").value = url;
    const site = S.info.siteName || RI.siteFromURL(url);
    if (site) $("credit").value = site;
    read();
  }

  async function fetchURL() {
    const url = $("url").value.trim();
    if (!/^https?:\/\//i.test(url)) { message("Enter the page's full address, starting with https://", "bad"); return; }
    $("fetch").disabled = true;
    message("Fetching…");
    try {
      const res = await fetch(url, { mode: "cors", credentials: "omit" });
      if (!res.ok) throw new Error(`The site answered ${res.status}.`);
      const body = await res.text();
      S.info = {};
      S.sourceURL = res.url || url;
      if (RI.looksLikeHTML(body)) setInputFromHTML(body, S.sourceURL); else setInputText(body);
      message("Fetched the page.", "good");
    } catch (e) {
      S.sourceURL = url;
      $("creditUrl").value = /^https:\/\//.test(url) ? url : "";
      const site = RI.siteFromURL(url);
      if (site && !$("credit").value) $("credit").value = site;
      message(`${site || "That site"} doesn't let other pages read it, so the fetch was blocked. Open the page, then either use the bookmark (under "Send a page here with one click") or copy the workout and paste it in the box.`, "bad");
    } finally {
      $("fetch").disabled = false;
    }
  }

  function readFile(file) {
    const reader = new FileReader();
    reader.onload = () => {
      const body = String(reader.result || "");
      S.info = {}; S.sourceURL = "";
      if (RI.looksLikeHTML(body)) setInputFromHTML(body); else setInputText(body);
      message(`Read ${file.name}.`, "good");
    };
    reader.readAsText(file);
  }

  function wireInput() {
    const ta = $("input"), drop = $("drop");
    ta.addEventListener("paste", (e) => {
      const html = e.clipboardData && e.clipboardData.getData("text/html");
      if (html && RI.looksLikeHTML(html)) {
        // Copied from a web page: keep its tables and headings.
        e.preventDefault();
        const text = RI.htmlToText(html);
        const start = ta.selectionStart, end = ta.selectionEnd;
        ta.value = ta.value.slice(0, start) + text + ta.value.slice(end);
        S.info = Object.assign({}, S.info, RI.pageInfo(html));
        setTimeout(read, 0);
      } else setTimeout(read, 0);
    });
    ["dragenter", "dragover"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("over"); }));
    ["dragleave", "drop"].forEach((t) => drop.addEventListener(t, () => drop.classList.remove("over")));
    drop.addEventListener("drop", (e) => {
      e.preventDefault();
      const dt = e.dataTransfer;
      if (dt.files && dt.files.length) { readFile(dt.files[0]); return; }
      const uri = (dt.getData("text/uri-list") || "").split("\n").find((l) => l && !l.startsWith("#"));
      const html = dt.getData("text/html");
      const text = dt.getData("text/plain");
      if (uri && (!text || text.trim() === uri.trim())) { $("url").value = uri.trim(); fetchURL(); return; }
      if (text && /^https?:\/\/\S+$/.test(text.trim())) { $("url").value = text.trim(); fetchURL(); return; }
      S.info = {}; S.sourceURL = "";
      if (html && RI.looksLikeHTML(html)) setInputFromHTML(html); else if (text) setInputText(text);
    });
    $("file").addEventListener("change", (e) => { if (e.target.files[0]) readFile(e.target.files[0]); });
    $("fetch").addEventListener("click", fetchURL);
    $("url").addEventListener("keydown", (e) => { if (e.key === "Enter") fetchURL(); });
    $("read").addEventListener("click", read);
    $("clear").addEventListener("click", () => {
      ta.value = ""; $("url").value = ""; S.info = {}; S.sourceURL = ""; S.routines = [];
      $("credit").value = ""; $("creditUrl").value = ""; message("", ""); render();
    });
  }

  // The bookmarklet opens this page and posts the page it ran on.
  function wireBookmarklet() {
    const origin = location.origin;
    const target = `${origin}${location.pathname}#incoming`;
    const code = `(function(){var d=document,b=d.querySelector('article')||d.querySelector('main')||d.body;` +
      `var w=window.open(${JSON.stringify(target)},'routine-converter');if(!w){alert('Allow pop-ups for this site, then try again.');return}` +
      `try{navigator.clipboard.writeText(b.innerText).catch(function(){})}catch(e){}` +
      `var m={type:'routine-import-page',html:b.outerHTML.slice(0,4000000),url:location.href,title:d.title,` +
      `site:(d.querySelector('meta[property="og:site_name"]')||{}).content||''};` +
      `var n=0,i=setInterval(function(){try{w.postMessage(m,${JSON.stringify(origin)})}catch(e){}if(++n>80)clearInterval(i)},250);` +
      `window.addEventListener('message',function(e){if(e.origin===${JSON.stringify(origin)}&&e.data==='routine-import-received')clearInterval(i)})})();`;
    const a = $("bookmarklet");
    a.href = "javascript:" + encodeURIComponent(code);
    a.addEventListener("click", (e) => { e.preventDefault(); message("Drag the button to your bookmarks bar, then click the bookmark on a page with a workout.", ""); });

    if (location.hash === "#incoming") {
      message("Waiting for the page from the bookmark… If it doesn't show up in a few seconds, click in the box below and paste: the bookmark also copied the page's text.", "");
      $("input").focus();
    }

    window.addEventListener("message", (e) => {
      const d = e.data;
      if (!d || typeof d !== "object" || d.type !== "routine-import-page" || typeof d.html !== "string") return;
      if (e.source) e.source.postMessage("routine-import-received", e.origin);
      if (S.lastIncoming === d.url + d.html.length) return;
      S.lastIncoming = d.url + d.html.length;
      const url = typeof d.url === "string" && /^https?:\/\//.test(d.url) ? d.url : "";
      $("url").value = url;
      setInputFromHTML(d.html, url);
      if (typeof d.title === "string" && d.title && !S.info.title) S.info.title = d.title;
      if (typeof d.site === "string" && d.site) { S.info.siteName = d.site; $("credit").value = d.site; }
      read();
      message(`Got the page from ${RI.siteFromURL(url) || "the bookmark"}.`, "good");
    });
  }

  // ------------------------------------------------------------ options

  function options() {
    const app = $("app").value;
    const o = { apps: [app] };
    const spr = parseFloat($("spr").value), fail = parseInt($("failSec").value, 10), rest = parseInt($("rest").value, 10);
    if (Number.isFinite(spr) && spr > 0) o.secondsPerRep = spr;
    if (Number.isFinite(fail) && fail > 0) o.failureSeconds = fail;
    if (Number.isFinite(rest) && rest >= 0) o[app === "bwwr" ? "timedRest" : "setsRest"] = rest;
    const credit = $("credit").value.trim(), url = $("creditUrl").value.trim();
    if (credit) o.credit = { name: credit, url: /^https:\/\//.test(url) ? url : undefined };
    return o;
  }

  function wireOptions() {
    $("spr").value = RI.DEFAULTS.secondsPerRep;
    $("failSec").value = RI.DEFAULTS.failureSeconds;
    const sync = () => {
      const bwwr = $("app").value === "bwwr";
      $("timedOpts").hidden = !bwwr;
      $("rest").value = bwwr ? RI.DEFAULTS.timedRest : RI.DEFAULTS.setsRest;
      $("appNote").textContent = bwwr
        ? "WorkoutRandomizer plays timed routines: each set and round becomes its own timed step, and reps become seconds. It's for bodyweight work, so moves that need weights or cables aren't linked to its videos."
        : "ExpandableExerciseTimer keeps sets, reps, rest and supersets as the page gives them.";
      $("importHow").textContent = bwwr
        ? "In WorkoutRandomizer, open the Saved tab, choose Import, and pick the downloaded file."
        : "In ExpandableExerciseTimer, open Routines, choose Import, and pick the downloaded file.";
      render();
    };
    $("app").addEventListener("change", sync);
    ["spr", "failSec", "rest", "credit", "creditUrl"].forEach((id) => $(id).addEventListener("input", renderOutputs));
    sync();
  }

  // ------------------------------------------------------------ reading and review

  function read() {
    const text = $("input").value;
    if (!text.trim()) { S.routines = []; render(); return; }
    const res = RI.parse(text, { library: S.library, title: S.info.title });
    S.routines = res.routines.map((r) => Object.assign(r, { include: true }));
    S.warnings = res.warnings;
    render();
  }

  function num(v) { const n = parseInt(v, 10); return Number.isFinite(n) && n >= 0 ? n : undefined; }

  function stepRow(r, s, k) {
    const isBwwr = $("app").value === "bwwr";
    const next = r.steps[k + 1];
    const head = !s.link && next && next.link;
    const changed = () => renderOutputs();
    const numberCell = (field, attrs) => el("td", null, el("input", Object.assign({
      type: "number", min: "0", value: s[field] != null ? s[field] : "", "aria-label": field,
      oninput: (e) => { s[field] = num(e.target.value); if (field === "seconds" && s.seconds) { s.reps = s.repsMax = undefined; s.failure = undefined; } changed(); },
      onchange: () => render(),
    }, attrs || {})));
    let matchNote = "not in the list";
    let matchClass = "match";
    if (s.match) {
      matchNote = s.match.confidence === "likely" ? "close name, check" : "linked";
      if (s.match.confidence === "likely") matchClass += " likely";
      if (isBwwr && !s.match.apps.includes("bwwr")) { matchNote = "needs equipment, not linked in WorkoutRandomizer"; matchClass += " likely"; }
    }
    const tr = el("tr", { class: s.link ? "linked" : null },
      el("td", null, el("input", { type: "text", value: s.name, "aria-label": "Exercise name",
        oninput: (e) => { s.name = e.target.value; changed(); } })),
      el("td", null,
        el("input", { type: "text", list: "exerciseNames", value: s.match ? s.match.name : "", placeholder: "none", "aria-label": "Linked exercise",
          onchange: (e) => {
            const v = e.target.value.trim();
            if (!v || !S.library) s.match = null;
            else {
              const exact = S.library.entries.find((x) => x.name.toLowerCase() === v.toLowerCase());
              const m = exact ? { entry: exact, confidence: "exact" } : RI.matchExercise(S.library, v);
              s.match = m ? matchFrom(m.entry, "exact") : null;
            }
            render();
          } }),
        el("div", { class: matchClass, text: matchNote })),
      numberCell("sets", { min: "1", disabled: s.link || head ? true : null, title: s.link || head ? "Set the rounds on the first exercise of the group" : null }),
      numberCell("reps", { disabled: s.seconds ? true : null }),
      numberCell("repsMax", { disabled: s.seconds ? true : null, placeholder: "–" }),
      numberCell("seconds"),
      el("td", null, el("input", { type: "checkbox", checked: s.failure ? true : null, "aria-label": "To failure",
        onchange: (e) => { s.failure = e.target.checked || undefined; if (s.failure) { s.reps = s.repsMax = s.seconds = undefined; } render(); } })),
      numberCell("rest"),
      el("td", null, el("input", { type: "checkbox", checked: s.sides === 2 ? true : null, "aria-label": "Each side",
        onchange: (e) => { s.sides = e.target.checked ? 2 : undefined; changed(); } })),
      el("td", null, k === 0 ? "" : el("input", { type: "checkbox", checked: s.link ? true : null, "aria-label": "With the one above",
        onchange: (e) => { s.link = e.target.checked; fixGroups(r); render(); } })),
      el("td", null, head ? el("input", { type: "number", min: "1", value: s.rounds || 1, "aria-label": "Rounds",
        oninput: (e) => { s.rounds = num(e.target.value) || 1; changed(); } }) : ""),
      el("td", null, el("button", { class: "quiet", title: "Remove", "aria-label": "Remove",
        onclick: () => { r.steps.splice(k, 1); fixGroups(r); render(); } }, "✕")),
    );
    return tr;
  }

  // After links change: a group's first exercise holds its rounds.
  function fixGroups(r) {
    r.steps.forEach((s, k) => {
      if (k === 0) s.link = false;
      const next = r.steps[k + 1];
      const head = !s.link && next && next.link;
      if (head && !s.rounds) s.rounds = s.sets || 1;
      if (!head) delete s.rounds;
    });
  }

  function render() {
    const box = $("routines");
    box.textContent = "";
    $("reviewSection").hidden = !$("input").value.trim();
    const msgs = $("messages");
    msgs.textContent = "";
    for (const w of S.warnings || []) msgs.append(el("div", { class: "msg bad", text: w }));
    S.routines.forEach((r) => {
      const head = el("div", { class: "row" },
        el("label", null, el("input", { type: "checkbox", checked: r.include ? true : null,
          onchange: (e) => { r.include = e.target.checked; renderOutputs(); } }), " Include"),
        el("input", { type: "text", class: "name", value: r.name, "aria-label": "Routine name",
          oninput: (e) => { r.name = e.target.value; renderOutputs(); } }));
      const table = el("table", { class: "steps" },
        el("thead", null, el("tr", null, ...["Exercise", "Linked to", "Sets", "Reps", "to", "Secs", "Failure", "Rest", "Each side", "With above", "Rounds", ""].map((h) => el("th", { text: h })))),
        el("tbody", null, ...r.steps.map((s, k) => stepRow(r, s, k))));
      const add = el("button", { class: "quiet", onclick: () => { r.steps.push({ name: "New exercise", sets: 3, reps: 10 }); render(); } }, "Add exercise");
      const warns = r.warnings.filter((w) => !/^Not in the exercise list/.test(w)).map((w) => el("div", { class: "warn", text: w }));
      box.append(el("div", { class: "routine" }, head, ...warns, el("div", { class: "scroll" }, table), add));
    });
    renderOutputs();
  }

  // ------------------------------------------------------------ outputs

  function built() {
    const o = options();
    return S.routines.filter((r) => r.include && r.steps.length).map((r) => {
      const feed = RI.toFeedRoutine(r, Object.assign({}, o, { name: r.name.trim() || "Imported Workout" }));
      return { routine: r, feed };
    });
  }

  function download(name, data) {
    const blob = new Blob([JSON.stringify(data, null, 2) + "\n"], { type: "application/json" });
    const a = el("a", { href: URL.createObjectURL(blob), download: `${name.replace(/[\/\\:*?"<>|]+/g, "-").trim() || "routine"}.json` });
    document.body.append(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }

  function renderOutputs() {
    const items = built();
    $("saveSection").hidden = !items.length;
    const box = $("downloads");
    box.textContent = "";
    const app = $("app").value;
    for (const { feed } of items) {
      const count = feed.steps.length;
      const btn = el("button", {
        onclick: () => download(feed.name, app === "bwwr" ? RI.toBWWRFile(feed) : RI.toEETFile(feed)),
      }, `Download “${feed.name}”`);
      box.append(el("div", { class: "row" }, btn, el("span", { class: "note", text: `${count} step${count === 1 ? "" : "s"} for ${app === "bwwr" ? "WorkoutRandomizer" : "ExpandableExerciseTimer"}` })));
    }
    $("feed").textContent = items.length ? JSON.stringify(items.map((x) => x.feed), null, 2) : "";
  }

  function wireCopy() {
    $("copyFeed").addEventListener("click", async () => {
      const text = $("feed").textContent;
      try { await navigator.clipboard.writeText(text); $("copyFeed").textContent = "Copied"; }
      catch (e) { $("copyFeed").textContent = "Select the text below to copy it"; }
      setTimeout(() => { $("copyFeed").textContent = "Copy entries"; }, 2000);
    });
  }

  // ------------------------------------------------------------ start

  wireInput();
  wireBookmarklet();
  wireCopy();
  loadLibrary().then(() => { wireOptions(); if ($("input").value.trim()) read(); });
})();
