// Hull Breaker on the web: what the browser remembers (localStorage on bigdoodr.github.io), and the one-time
// carry-over from the old JavaScript game that used to live at /hull-breaker/.
//
// Keys start with hbw- (the old game's hb- keys are read once and left alone, so nothing is lost if the old game
// ever has to come back). Mirrors the Apple apps' CloudStore and Campaign:
//   hbw-achievements   the engine's achievement book (base64 of AchievementBook.encoded())
//   hbw-save-<pack>    the mid-deck save for a deck: {difficulty, data (base64 snapshot)}
//   hbw-carry-<pack>   what Buck carries into a deck (the engine's loadout JSON)
//   hbw-campaign       {cleared: [n], next, nextDifficulty, audited: {n: 1}}
//   hbw-records        best clear per deck and difficulty: {"n-d": {pct, time}} (audited runs never write here)
//   hbw-logs-found     audio logs found on any run: ["deck-01/dockoffice", ...]
//   hbw-settings       the Settings screen
//   hbw-hints          tutorial prompts already shown
//   hbw-photo          the photosensitivity card has been seen
//   hbw-difficulty     the last difficulty picked
//   hbw-migrated       the old game's progress has been brought over (the date)

const P = 'hbw-';
export const store = {
  raw(k) { try { return localStorage.getItem(P + k); } catch { return null; } },
  get(k, d = null) { const v = this.raw(k); if (v == null) return d; try { return JSON.parse(v); } catch { return v; } },
  set(k, v) { try { v == null ? localStorage.removeItem(P + k) : localStorage.setItem(P + k, typeof v === 'string' ? v : JSON.stringify(v)); } catch {} },
  persistent: (() => { try { localStorage.setItem(P + 'probe', '1'); localStorage.removeItem(P + 'probe'); return true; } catch { return false; } })(),
};
function legacy(k) { try { const v = localStorage.getItem(k); return v == null ? null : JSON.parse(v); } catch { return null; } }

export const b64 = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode(...u8.subarray(i, i + 0x8000)); return btoa(s); };
export const unb64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
export const packId = (n) => 'deck-' + String(n).padStart(2, '0');
export const deckNo = (id) => +String(id).replace(/\D/g, '');

// ---------------------------------------------------------------- Settings (GameSettings.swift)
export const TURNS = [['Slow', 1.3], ['Medium', 1.9], ['Normal', 2.5], ['Fast', 3.2]];
export const FOVS = [['Normal', 1], ['Wide', 1.15], ['Wider', 1.3]];
export const LOOKS = [['Slow', 0.6], ['Medium', 0.8], ['Normal', 1], ['Fast', 1.3], ['Faster', 1.7]];
const reduceMotion = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
export function defaultSettings() {
  return { music: 10, sfx: 10, ambience: 10, voices: 10, logs: 10, reactions: true, hints: true, haptics: true,
    bob: !reduceMotion, shake: !reduceMotion, flashing: reduceMotion, turn: 2, lookSpeed: 2, look: false, fov: 0, dot: false, scanlines: true, brightness: 100 };
}
export function loadSettings() { return Object.assign(defaultSettings(), store.get('settings') || {}); }
export function saveSettings(s) { store.set('settings', s); }
/// What the engine needs from the settings (hb_settings).
export function engineSettings(s) {
  return { turnRate: TURNS[s.turn][1], lookLocked: s.look, bob: s.bob, shake: s.shake, reduceFlashing: s.flashing,
    fovScale: FOVS[s.fov][1], brightness: s.brightness / 100, snapGuideTurn: reduceMotion, hints: s.hints, reactions: s.reactions,
    hintsSeen: store.get('hints') || [] };
}
export function rememberHints(list) {
  if (!list || !list.length) return;
  const have = new Set(store.get('hints') || []), n = have.size;
  for (const h of list) have.add(h);
  if (have.size !== n) store.set('hints', [...have].sort());
}

// ---------------------------------------------------------------- campaign, records, logs
export function loadCampaign() {
  const c = store.get('campaign') || {};
  return { cleared: c.cleared || [], next: c.next ?? null, nextDifficulty: c.nextDifficulty ?? 2, audited: c.audited || {} };
}
export function saveCampaign(c) { store.set('campaign', c); }
export function recordClear(n, diff, pct, time) {
  const r = store.get('records') || {}, k = `${n}-${diff}`, o = r[k] || {};
  r[k] = { pct: Math.max(pct, o.pct ?? -1), time: Math.min(Math.round(time), o.time ?? Infinity) };
  store.set('records', r);
}
export function best(n, diff) { const r = (store.get('records') || {})[`${n}-${diff}`]; return r && r.pct != null ? r : null; }
export function logsFound() { return new Set(store.get('logs-found') || []); }
export function addLogsFound(ids) {
  const s = logsFound(), n = s.size;
  for (const id of ids) s.add(id);
  if (s.size !== n) store.set('logs-found', [...s].sort());
}
// Mid-deck saves, per deck: the autosave (save stations and checkpoints), the autosave before it, and three
// slots the player saves to from the pause menu. Each is { difficulty, zone, hp, time, at, data }.
export const SLOTS = [['', 'AUTOSAVE'], ['-prev', 'PREVIOUS AUTOSAVE'], ['-1', 'SLOT 1'], ['-2', 'SLOT 2'], ['-3', 'SLOT 3']];
export function saveAt(pack, suffix) { const s = store.get('save-' + pack + suffix); return s && s.data ? s : null; }
export function savesFor(pack) { return SLOTS.map(([suffix, label]) => ({ suffix, label, save: saveAt(pack, suffix) })); }
/// The newest save of a deck (optionally on one difficulty): what Continue and Load Last Save pick.
export function saveFor(pack, difficulty = null) {
  let best = null;
  for (const { save } of savesFor(pack)) if (save && (difficulty == null || save.difficulty === difficulty) && (!best || (save.at || 0) > (best.at || 0))) best = save;
  return best;
}
/// The engine asked for a save: the old autosave becomes the previous one.
export function writeAutosave(pack, save) {
  const cur = store.raw('save-' + pack);
  if (cur) store.set('save-' + pack + '-prev', cur);
  store.set('save-' + pack, save);
}
export function clearSaves(pack) { for (const [suffix] of SLOTS) store.set('save-' + pack + suffix, null); }

// ---------------------------------------------------------------- the old game's progress
// Runs once. `decks` maps a deck number to hb_deck()'s answer (for the log placements), `engineOK(n)` says whether
// that deck's level is unchanged since the old game, so a mid-deck save from it still fits.
export function migrateLegacy({ decks, levelUnchanged, diffNames }) {
  if (store.raw('migrated')) return null;
  const report = { achievements: 0, cleared: [], saves: [], savesDropped: [], records: 0, logs: 0, settings: false };
  try {
    // achievements: unlocks and running totals, merged with anything earned in the WebAssembly beta
    const a = legacy('hb-achievements');
    if (a && (a.earned || a.stats)) {
      let cur = { unlocked: [], stats: {} };
      try { const raw = store.raw('achievements'); if (raw) cur = JSON.parse(new TextDecoder().decode(unb64(raw))); } catch {}
      const un = new Set(cur.unlocked || []);
      for (const id of Object.keys(a.earned || {})) un.add(id);
      const stats = Object.assign({}, cur.stats || {});
      for (const [k, v] of Object.entries(a.stats || {})) {
        const mine = stats[k] || [0, 0, 0, 0, 0];
        stats[k] = [0, 1, 2, 3, 4].map((i) => Math.max(mine[i] || 0, (Array.isArray(v) ? v[i] : 0) || 0));
      }
      report.achievements = Object.keys(a.earned || {}).length;
      const json = JSON.stringify({ version: 1, unlocked: [...un].sort(), stats });
      store.set('achievements', b64(new TextEncoder().encode(json)));
    }
    // records: "n:diff" -> {pct, time}
    const r = legacy('hb-records');
    if (r) for (const [k, v] of Object.entries(r)) {
      const [n, d] = k.split(':').map(Number);
      if (n && d >= 0 && v) { recordClear(n, d, v.pct || 0, v.time || 0); report.records++; }
    }
    // the campaign: cleared decks, what Buck carries into each, the audited marks, the deck waiting next
    const c = legacy('hb-campaign');
    if (c && c.v === 1) {
      const camp = loadCampaign();
      const cleared = new Set(camp.cleared);
      for (const n of Object.keys(c.cleared || {})) cleared.add(+n);
      camp.cleared = [...cleared].sort((x, y) => x - y);
      report.cleared = camp.cleared;
      for (const n of Object.keys(c.audited || {})) camp.audited[n] = 1;
      const di = Math.max(0, diffNames.indexOf(c.diff));
      if (camp.next == null && c.cur > 1 && cleared.has(c.cur - 1)) { camp.next = c.cur; camp.nextDifficulty = di >= 0 ? di : 2; }
      saveCampaign(camp);
      for (const [n, l] of Object.entries(c.carryFor || {})) {
        if (!l || store.raw('carry-' + packId(+n))) continue;
        store.set('carry-' + packId(+n), { weapons: (l.has || [true]).map(Boolean), ammo: { cells: l.cells | 0, shells: l.shells | 0, rivets: l.rivets | 0, bombs: l.bombs | 0 },
          armor: l.armor || 0, hp: l.hp || 100, boots: !!l.boots });
      }
    }
    // mid-deck saves: converted to the engine's format where the deck's level hasn't changed since
    for (let n = 1; n <= 12; n++) {
      const s = legacy(n === 1 ? 'hb-save' : 'hb-save-' + String(n).padStart(2, '0'));
      if (!s || !(s.v === 2 || s.v === 3) || (s.deck || 1) !== n || saveFor(packId(n))) continue;
      const d = decks[n];
      const conv = d && levelUnchanged(n) ? convertSave(s, d) : null;
      if (conv) { store.set('save-' + packId(n), { difficulty: s.diff, data: b64(new TextEncoder().encode(JSON.stringify(conv))), at: Date.now(), from: 'classic' }); report.saves.push(n); }
      else report.savesDropped.push(n);
      // logs found on that run count for the Logs library
      if (d && s.g && s.g.logs) { const ids = Object.keys(s.g.logs).map((cell) => d.logCells[cell]).filter(Boolean).map((id) => d.id + '/' + id); addLogsFound(ids); report.logs += ids.length; }
    }
    // settings: the Comfort options, sound and voice, hints, quips, the photosensitivity card
    const cf = legacy('hb-comfort'), pf = legacy('hb-prefs');
    if ((cf || pf) && !store.raw('settings')) {
      const s = defaultSettings();
      if (cf) {
        if ('bob' in cf) s.bob = !!cf.bob; if ('shake' in cf) s.shake = !!cf.shake; if ('flash' in cf) s.flashing = !!cf.flash;
        if (cf.turn >= 0 && cf.turn < TURNS.length) s.turn = cf.turn; if ('lookLock' in cf) s.look = !!cf.lookLock;
        if ('scan' in cf) s.scanlines = !!cf.scan; if (cf.bright >= 70 && cf.bright <= 150) s.brightness = cf.bright;
        if (cf.fov >= 0 && cf.fov < FOVS.length) s.fov = cf.fov; if ('dot' in cf) s.dot = !!cf.dot;
      }
      if (pf) {
        if (pf.sound === false) { s.music = 0; s.sfx = 0; s.ambience = 0; }
        if (pf.voice === false) s.voices = 0;
        if (pf.hints === false) s.hints = false; if (pf.quips === false) s.reactions = false;
      }
      saveSettings(s); report.settings = true;
    }
    const h = legacy('hb-hints');
    if (h && typeof h === 'object') rememberHints(Object.keys(h));
    if (legacy('hb-photo')) store.set('photo', 1);
  } catch (e) { console.warn('carry-over from the old game stopped early', e); report.error = String(e); }
  store.set('migrated', new Date().toISOString());
  return report;
}

/// An old game save (format 2 or 3) as an engine snapshot (SaveState.swift, format 1). Things the engine keeps
/// that the old game didn't (dropped items, tile looks) start fresh; the rest carries across.
export function convertSave(s, d) {
  const g = s.g || {}, p = s.p || {};
  const keys = (o) => Object.keys(o || {});
  const ints = (o) => keys(o).map(Number).filter((n) => Number.isFinite(n)).sort((a, b) => a - b);
  const flags = Object.assign({}, g.flags || {}), counters = Object.assign({}, g.counters || {});
  if (s.v === 2) { flags.override = !!g.override; counters.breakers = g.breakers || 0; }
  flags.power = !!(flags.power || g.power); flags.lightsOut = !!(flags.lightsOut || g.lightsOut); flags.alarm = !!(flags.alarm || g.alarm);
  if (flags.floorplan) g.mapReal = true;
  const tiles = s.v === 2 ? [...(s.brk || []), ...(s.lev || [])] : ints(g.tiles);
  const stateOf = { d: 'dormant', i: 'idle', u: 'ceiling', p: 'playdead', c: 'chase' };
  return {
    v: 1, deck: d.id, diff: s.diff, time: s.time || 0, zone: s.zone || '',
    player: { x: p.x, y: p.y, ang: p.ang || 0, hp: p.hp ?? 100, armor: p.armor || 0,
      ammo: { cells: p.cells | 0, shells: p.shells | 0, rivets: p.rivets | 0, bombs: p.bombs | 0 },
      weapons: (p.has || [true]).map(Boolean), wpn: p.wpn | 0, boots: !!p.boots },
    flags, counters, objective: g.obj || '',
    keys: keys(p.keys).filter((k) => p.keys[k]).sort(), visited: keys(g.vz).sort(), seenNames: keys(g.visited).sort(),
    fired: ints(g.fired), ambushes: [...new Set([...keys(g.amb), ...keys(g.pend)])].sort(), said: keys(g.said).sort(),
    secrets: ints(g.secrets), logs: ints(g.logs), assets: ints(g.assets),
    kills: g.kills | 0, killTotal: g.total | 0, limbs: g.limbs | 0, damage: g.damageTaken || 0,
    weaponsUsed: keys(g.used).sort(), audited: !!g.audited, tips: [!!g.saidLow, !!g.tipHead, false],
    usedTiles: tiles, tileUse: {},
    doors: (s.doors || []).map((r) => [r[0], null, r[0] === 'opened' ? 1 : 0]),
    seen: s.seen || '', mapReal: !!g.mapReal, taken: ints(g.taken), extra: [],
    enemies: (s.ents || []).map((e) => ({ type: e.t, x: e.x, y: e.y, hp: e.hp, lhp: e.lhp, mask: e.m | 0, state: stateOf[e.s] || 'chase',
      crawl: ((e.m | 0) & 24) === 24, berserk: !!e.b, cell: e.sid ?? -1, tank: false, summon: false, part: 0, partHp: 0, bufGone: false, hoseGone: false })),
  };
}
