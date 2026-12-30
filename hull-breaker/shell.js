// Hull Breaker in the browser: the shell around the Swift engine (hb.js + hullbreaker.wasm).
// The engine simulates and draws the 320x180 frame. This file loads and verifies the packs (and keeps them in the
// browser's cache), reads input, plays audio, draws the HUD (matching the Apple apps' HUDView) and runs every screen
// the Apple apps have: the title menu, Deck Select, Settings, Logs, Achievements, Credits, the trailer, the pause
// menu with Controls and the console, and the DEPART, death and clear screens. What it remembers is in store.js.
import { HB, W, H, FIRE, RUN, MENU, ALT } from './hb.js';
import { store, b64, unb64, packId, deckNo, TURNS, FOVS, LOOKS, loadSettings, saveSettings, engineSettings, rememberHints,
  loadCampaign, saveCampaign, recordClear, best, logsFound, addLogsFound, saveFor, savesFor, writeAutosave, clearSaves, migrateLegacy } from './store.js';
import { createTrailer } from './trailer.js';
import { createSoundtrack } from './music.js';

const $ = (s) => document.querySelector(s);
const params = new URLSearchParams(location.search);
// where the packs are: ?packs=, else the page's <meta name="hb-packs">, else the engine 1.7 folder beside the page
const PACKS = new URL(params.get('packs') || document.querySelector('meta[name="hb-packs"]')?.content || 'packs-1.9/', location.href).href;
const WASM = new URL('hullbreaker.wasm', import.meta.url).href;
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const pad2 = (n) => String(n).padStart(2, '0');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
let settings = loadSettings();
const isTouchDevice = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window;

// ---------------------------------------------------------------- layout
// The 16:9 frame sits inside the safe area (notches and home indicators), centered, with bars around it.
const box = $('#box'), cv = $('#c'), ctx = cv.getContext('2d', { alpha: false }), hudCv = $('#hud'), hg = hudCv.getContext('2d');
const img = ctx.createImageData(W, H);
let BW = 960, BH = 540, DPR = 1;
const safeProbe = document.createElement('div');
safeProbe.style.cssText = 'position:fixed;inset:0;pointer-events:none;visibility:hidden;padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px)';
document.body.appendChild(safeProbe);
function safeArea() {
  const cs = getComputedStyle(safeProbe);
  return { t: parseFloat(cs.paddingTop) || 0, r: parseFloat(cs.paddingRight) || 0, b: parseFloat(cs.paddingBottom) || 0, l: parseFloat(cs.paddingLeft) || 0 };
}
function layout() {
  const vw = innerWidth, vh = innerHeight, sa = safeArea();
  const aw = vw - sa.l - sa.r, ah = vh - sa.t - sa.b;
  BW = Math.min(aw, ah * 16 / 9); BH = BW * 9 / 16;
  box.style.width = BW + 'px'; box.style.height = BH + 'px';
  box.style.left = sa.l + (aw - BW) / 2 + 'px'; box.style.top = sa.t + (ah - BH) / 2 + 'px';
  document.documentElement.style.setProperty('--h', BH + 'px');
  DPR = Math.min(2, devicePixelRatio || 1);
  hudCv.width = Math.round(BW * DPR); hudCv.height = Math.round(BH * DPR);
}
addEventListener('resize', layout); layout();
// ---------------------------------------------------------------- loading
// Every pack file is checked against its SHA-256 and kept in the browser's cache ("hb-packs") under its hash,
// so a second visit loads from the cache and only files that changed are downloaded again.
async function sha256(buf) {
  const d = new Uint8Array(await crypto.subtle.digest('SHA-256', buf));
  return Array.from(d, (b) => b.toString(16).padStart(2, '0')).join('');
}
const isAudio = (p) => /\.(wav|mp3|m4a|ogg)$/.test(p);
const audioBytes = new Map();   // "pack/path" -> ArrayBuffer (decoded on first use)
const jsonFiles = new Map();    // the few pack files the shell reads itself (sfx, logs, achievements, levels)
let catalog = null, hb = null, packCache = null, wasmModule = null, soundtrack = null;
const decks = {};               // deck number -> { id, deck, title, ..., logs, logCells } (hb_deck, or the pack's own files)
let fromCache = 0, fromNet = 0;

async function openPackCache() { try { packCache = await caches.open('hb-packs'); } catch { packCache = null; } }
async function fetchVerified(url, want) {
  const key = want ? url + '#' + want : null;
  if (key && packCache) {
    const hit = await packCache.match(key).catch(() => null);
    if (hit) { const buf = await hit.arrayBuffer(); if ((await sha256(buf)) === want) { fromCache += buf.byteLength; return buf; } }
  }
  let r;
  try { r = await fetch(url, { cache: 'no-cache' }); }
  catch (e) {
    // offline: the catalog and manifests come from the last copy kept
    const old = packCache && await packCache.match(url + '#latest').catch(() => null);
    if (old) return old.arrayBuffer();
    throw e;
  }
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  const buf = await r.arrayBuffer();
  if (want && (await sha256(buf)) !== want) throw new Error(`${url}: checksum mismatch`);
  fromNet += buf.byteLength;
  if (packCache) packCache.put(key || url + '#latest', new Response(buf.slice(0))).catch(() => {});
  return buf;
}
const SHELL_JSON = /^(sfx\.json|achievements\.json|deck\.json|logs\.json|level\.json|music\.json)$/;

async function loadAll() {
  const setLoad = (t, f) => { $('#loadText').textContent = t; if (f != null) $('#loadBar').style.width = (f * 100).toFixed(1) + '%'; };
  setLoad('Loading the engine…', 0);
  await openPackCache();
  const wasmBuf = await (await fetch(WASM)).arrayBuffer();
  const mod = wasmModule = await WebAssembly.compile(wasmBuf);
  hb = await HB.load(mod);
  catalog = JSON.parse(new TextDecoder().decode(await fetchVerified(PACKS + 'catalog.json')));
  const packs = catalog.packs.filter((p) => p.kind === 'core' || p.kind === 'deck');
  const manifests = [];
  for (const p of packs) {
    const buf = await fetchVerified(PACKS + p.manifest, p.manifestSha256);
    hb.put(`${p.id}/manifest.json`, new Uint8Array(buf));
    manifests.push([p, JSON.parse(new TextDecoder().decode(buf))]);
  }
  const jobs = manifests.flatMap(([p, m]) => m.files.map((f) => ({ pack: p.id, f })));
  const total = jobs.reduce((a, j) => a + j.f.bytes, 0);
  let done = 0, next = 0;
  async function worker() {
    while (next < jobs.length) {
      const { pack, f } = jobs[next++];
      const buf = await fetchVerified(`${PACKS}${pack}/${f.path}`, f.sha256);
      if (isAudio(f.path)) audioBytes.set(`${pack}/${f.path}`, buf); else hb.put(`${pack}/${f.path}`, new Uint8Array(buf));
      if (SHELL_JSON.test(f.path)) jsonFiles.set(`${pack}/${f.path}`, JSON.parse(new TextDecoder().decode(buf)));
      done += f.bytes;
      setLoad(fromNet > fromCache ? `Downloading the decks… ${(done / 1048576).toFixed(1)} of ${(total / 1048576).toFixed(1)} MB` : 'Opening the decks…', done / total);
    }
  }
  await Promise.all(Array.from({ length: 8 }, worker));
  for (const p of catalog.packs.filter((p) => p.kind === 'deck')) {
    try { decks[p.deck] = deckInfo(p); } catch (e) { console.warn('deck', p.id, e); }
  }
  // engine 1.9: the soundtrack (core/music.json), rendered by a second copy of the engine in a worker
  const mj = jsonFiles.get('core/music.json');
  soundtrack = createSoundtrack({ score: mj || null, bytes: mj ? new TextEncoder().encode(JSON.stringify(mj)) : null, mainHB: hb,
    out: () => audio.ac ? { ac: audio.ac, dest: audio.out } : null });
  setLoad('Ready.', 1);
  await Promise.all(['20px Silkscreen', '20px VT323', 'bold 20px Teko'].map((f) => document.fonts.load(f).catch(() => {})));
}

// A deck's front matter, from the engine (hb_deck) when it offers it, else from the pack files.
function deckInfo(p) {
  const fromEngine = hb.deck(p.id);
  const dj = jsonFiles.get(`${p.id}/deck.json`) || {}, lj = jsonFiles.get(`${p.id}/logs.json`) || { logs: [] }, lv = jsonFiles.get(`${p.id}/level.json`) || {};
  const logCells = {};
  for (const l of lv.logs || []) logCells[l.y * lv.w + l.x] = l.log;
  const base = { id: p.id, deck: p.deck, title: dj.title || p.id, place: dj.place || '', introObjective: (dj.intro && dj.intro.objective) || '', tips: (dj.intro && dj.intro.tips) || [],
    logs: (lj.logs || []).slice().sort((a, b) => a.order - b.order), logCells, achievements: dj.achievements || [] };
  return fromEngine && fromEngine.id ? Object.assign(base, fromEngine, { achievements: base.achievements }) : base;
}
// ---------------------------------------------------------------- audio (mirrors AudioOutput.swift)
// Settings > Audio scales each kind of sound: music, sound effects, ambience, voices and the audio logs.
const lv = (k) => Math.max(0, Math.min(10, settings[k] ?? 10)) / 10;
const audio = {
  ac: null, out: null, low: null, sounds: {}, buffers: {}, music: null, ambient: null,
  musicTarget: 0, musicLevel: 0, ambientLevel: 0, voice: null, log: null, decoded: new Map(), trailerSet: new Set(), trailerOn: false,
  unlock() {
    if (!this.ac) {
      const ac = this.ac = new (window.AudioContext || window.webkitAudioContext)();
      const comp = ac.createDynamicsCompressor();
      comp.threshold.value = -12; comp.knee.value = 10; comp.ratio.value = 5; comp.attack.value = 0.003; comp.release.value = 0.2;
      this.low = ac.createBiquadFilter(); this.low.type = 'lowpass'; this.low.frequency.value = 20000;
      this.out = ac.createGain(); this.out.gain.value = 0.9;
      this.out.connect(this.low); this.low.connect(comp); comp.connect(ac.destination);
      this.sounds = (jsonFiles.get('core/sfx.json') || { sounds: {} }).sounds;
      this.decodeSfx();
    }
    if (this.ac.state !== 'running') this.ac.resume().catch(() => {});
  },
  async decodeSfx() {
    for (const [id, s] of Object.entries(this.sounds)) {
      const bytes = audioBytes.get('core/' + s.file);
      if (!bytes) continue;
      try { this.buffers[id] = await this.ac.decodeAudioData(bytes.slice(0)); } catch {}
    }
    for (const id of ['music', 'ambient']) {
      const b = this.buffers[id]; if (!b) continue;
      const src = this.ac.createBufferSource(); src.buffer = b; src.loop = true;
      const g = this.ac.createGain(); g.gain.value = 0;
      src.connect(g); g.connect(this.out); src.start();
      this[id] = { src, g };
    }
  },
  sfx(id, pan, vol, track) {
    const b = this.buffers[id], s = this.sounds[id]; if (!b || !this.ac) return;
    const src = this.ac.createBufferSource(); src.buffer = b;
    const g = this.ac.createGain(); g.gain.value = vol * (s.gain || 1) * lv('sfx');
    const p = this.ac.createStereoPanner ? this.ac.createStereoPanner() : null;
    if (p) { p.pan.value = Math.max(-1, Math.min(1, pan)); src.connect(g); g.connect(p); p.connect(this.out); } else { src.connect(g); g.connect(this.out); }
    src.start();
    if (track) { track.add(src); src.onended = () => track.delete(src); }
  },
  async clip(key) {
    if (this.decoded.has(key)) return this.decoded.get(key);
    const bytes = audioBytes.get(key); if (!bytes) return null;
    const b = await this.ac.decodeAudioData(bytes.slice(0)).catch(() => null);
    this.decoded.set(key, b); return b;
  },
  stop(which) { const v = this[which]; if (v) { v.stopped = true; try { v.src.stop(); } catch {} } this[which] = null; this[which + 'Token'] = null; },
  async play(which, key, vol) {
    if (!this.ac) return;
    this.stop(which);
    const token = {}; this[which + 'Token'] = token;
    const b = await this.clip(key);
    if (!b || this[which + 'Token'] !== token) return;
    const src = this.ac.createBufferSource(); src.buffer = b;
    const g = this.ac.createGain(); g.gain.value = vol;
    src.connect(g); g.connect(this.out);
    const v = { src, g, base: vol, kind: which === 'voice' ? 'voices' : which === 'log' ? 'logs' : 'sfx', playing: true }; src.onended = () => { v.playing = false; };
    v.g.gain.value = vol * lv(v.kind);
    this[which] = v; src.start();
  },
  handle(events, dt) {
    if (!this.ac) return;
    for (const e of events) {
      switch (e.t) {
        case 'sfx': this.sfx(e.id, e.pan, e.vol); break;
        case 'voice': this.play('voice', `${e.pack}/${e.file}`, 1); break;
        case 'log': this.play('log', `${e.pack}/${e.file}`, 0.95); noteLog(e.pack, e.file); break;
        case 'stopVoice': this.stop('voice'); this.stop('log'); break;
        case 'music': this.musicTarget = e.v; break;
        case 'ambient': this.ambientLevel = e.v; break;
        case 'muffle': this.low.frequency.setTargetAtTime(e.on ? 600 : 20000, this.ac.currentTime, 0.03); break;
        case 'track': soundtrack?.play(e.id); break;
      }
    }
    this.levels(dt);
  },
  levels(dt) {
    this.musicLevel += (this.musicTarget - this.musicLevel) * Math.min(1, dt * 2);
    const duck = this.voice?.playing ? 0.4 : this.log?.playing ? 0.5 : 1;
    // with a soundtrack (engine 1.9) the old combat loop is only the trailer's music
    const scored = soundtrack?.active && !this.trailerOn;
    if (this.music) this.music.g.gain.value = this.trailerOn ? 0.4 * lv('music') : scored ? 0 : this.musicLevel * 0.42 * duck * lv('music');
    if (scored && mode !== 'page') {
      // the drive stem follows the combat level; the bed and air duck less under voices than it does
      const soft = this.voice?.playing ? 0.6 : this.log?.playing ? 0.65 : 1;
      soundtrack.levels(this.musicLevel * duck / soft, this.ambientLevel / 0.55 * lv('ambience'), soft * lv('music'));
    }
    if (this.ambient) this.ambient.g.gain.value = this.ambientLevel * lv('ambience');
    for (const w of ['voice', 'log']) { const v = this[w]; if (v) v.g.gain.value = v.base * lv(v.kind); }
  },
  tick() { this.sfx('tick', 0, 1); },
  pause(on) { if (!this.ac) return; on ? this.ac.suspend() : this.ac.resume(); },
  quiet() { this.stop('voice'); this.stop('log'); this.musicTarget = 0; this.ambientLevel = 0; this.musicLevel = 0; soundtrack?.play(''); this.levels(0); },
  // the trailer's sounds: core sound effects by id, core files (Buck's trailer lines), and the music loop
  trailerSound(id) { this.sfx(id, 0, 0.9, this.trailerSet); },
  trailerFile(path) { this.play('voice', 'core/' + path, 1); },
  trailerMusic(on) { this.trailerOn = on; this.levels(0); },
  stopTrailer() { for (const s of this.trailerSet) { try { s.stop(); } catch {} } this.trailerSet.clear(); this.stop('voice'); this.trailerOn = false; this.levels(0); },
};
// Logs Buck finds go into the Logs library, which outlives the run (the Apple apps' syncLogs).
function noteLog(pack, file) {
  const d = Object.values(decks).find((x) => x.id === pack), l = d?.logs.find((q) => q.file === file);
  if (l) addLogsFound([pack + '/' + l.id]);
}
// ---------------------------------------------------------------- input
const keys = new Set();
const tapped = new Set();          // pressed since the last frame, so a quick tap is never lost between frames
const menuEdges = [];
let mouseDX = 0, mouseDY = 0, lmb = false, rmb = false, rmbEdge = false, scheme = 'keyboard';
const MENU_KEYS = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
  Enter: 'confirm', Space: 'confirm', KeyE: 'confirm', Escape: 'back', Backspace: 'back', KeyP: 'back' };
addEventListener('keydown', (e) => {
  audio.unlock();
  anyPress = true; idleT = 0;
  // typing in the console or the save-code box: the field has the keys (Esc and Enter are handled by the field)
  if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
  if (e.code === 'Tab' || e.code === 'Space' || e.code.startsWith('Arrow') || e.code === 'Backspace') e.preventDefault();
  if (!e.repeat && MENU_KEYS[e.code]) menuEdges.push(MENU_KEYS[e.code]);
  if (mode === 'console' && e.code === 'Backquote') { e.preventDefault(); closeConsole(); return; }
  keys.add(e.code); tapped.add(e.code); setScheme('keyboard');
});
addEventListener('keyup', (e) => keys.delete(e.code));
addEventListener('blur', () => { keys.clear(); lmb = false; rmb = false; if (mode === 'play') openPause(); });
// a pointer-lock click must not also count as a menu tap or a shot
document.addEventListener('visibilitychange', () => { if (document.hidden && mode === 'play') openPause(); });
// Pointer lock can be refused (embedded previews, some browsers): then dragging with the left button looks.
let lockOK = true;
function lockPointer() {
  try { const r = cv.requestPointerLock?.(); if (r && r.catch) r.catch(() => { lockOK = false; }); } catch { lockOK = false; }
}
document.addEventListener('pointerlockerror', () => { lockOK = false; });
addEventListener('pointerdown', () => { audio.unlock(); anyPress = true; idleT = 0; }, { capture: true });
cv.addEventListener('mousedown', (e) => {
  audio.unlock();
  if (mode !== 'play') return;
  if (document.pointerLockElement !== cv && lockOK) { lockPointer(); return; }
  // engine 1.10: right click is the alt fire (held); the middle button kicks (F still does)
  if (e.button === 0 && document.pointerLockElement === cv) lmb = true; if (e.button === 2 && document.pointerLockElement === cv) rmb = true; if (e.button === 1) rmbEdge = true;
  setScheme('keyboard');
});
addEventListener('mouseup', (e) => { if (e.button === 0) lmb = false; if (e.button === 2) rmb = false; });
cv.addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('mousemove', (e) => {
  if (document.pointerLockElement === cv || (!lockOK && mode === 'play' && (e.buttons & 1))) { mouseDX += e.movementX; mouseDY += e.movementY; }
});
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && mode === 'play') openPause(); });
function setScheme(s) { if (s !== scheme) { scheme = s; hb?.scheme(s); if (s !== 'touch') touchRelease?.(); } }

// gamepad (standard mapping), as the web game's pollPad
const pad = { prev: [], on: false, ax: [0, 0, 0, 0], rt: false, lt: false, pay: 0 };
function pollPad(down) {
  const gp = [...(navigator.getGamepads?.() || [])].find((g) => g && g.connected);
  if (!gp) { pad.on = false; return; }
  pad.on = true;
  const b = gp.buttons.map((x) => x && (x.pressed || x.value > 0.5));
  const edge = (i, n) => { if (b[i] && !pad.prev[i]) { menuEdges.push(n); setScheme('controller'); audio.unlock(); anyPress = true; idleT = 0; } };
  edge(0, 'confirm'); edge(1, 'back'); edge(9, 'back'); edge(12, 'up'); edge(13, 'down'); edge(14, 'left'); edge(15, 'right');
  const held = (i, n) => { if (b[i]) down.push('@' + n); };
  held(0, 'use'); held(1, 'kick'); held(2, 'kick'); held(4, 'kick'); held(3, 'swap'); held(5, 'swap');   // engine 1.10: the left trigger is the alt fire
  held(9, 'pause'); held(8, 'map'); held(10, 'guide'); held(11, 'guide'); held(14, 'prev'); held(15, 'next');
  const dz = (v) => Math.abs(v) < 0.18 ? 0 : (v - Math.sign(v) * 0.18) / 0.82;
  pad.ax = [0, 1, 2, 3].map((i) => dz(gp.axes[i] || 0)); pad.rt = !!b[7]; pad.lt = !!b[6];
  const ay = gp.axes[1] || 0;
  if (ay < -0.6 && pad.pay >= -0.6) menuEdges.push('up'); if (ay > 0.6 && pad.pay <= 0.6) menuEdges.push('down');
  pad.pay = ay;
  if (Math.abs(pad.ax[0]) + Math.abs(pad.ax[1]) + Math.abs(pad.ax[2]) + Math.abs(pad.ax[3]) > 0.3 || b.some(Boolean)) { setScheme('controller'); idleT = 0; }
  if (b.some((x, i) => x && !pad.prev[i])) anyPress = true;
  pad.prev = b;
}


// ---------------------------------------------------------------- touch (mirrors TouchControls.swift)
// A floating stick in the left 45% of the screen (50-point reach, runs past 90%), drag-to-look in the
// right 55% (0.0068 radians and 0.5 pitch pixels per point), and the web game's buttons. On phones the
// frame has side bars, so MAP and PATH sit in the top of the left bar, pause in the top of the right
// bar, and the thumb cluster tucks toward the right edge. Every touch is tracked on its own.
const tcv = $('#touch'), tg = tcv.getContext('2d');
const T = {
  moveX: 0, moveY: 0, run: false, lookDX: 0, lookDY: 0, fireHeld: false, fireTapped: false, altHeld: false, altTapped: false,
  held: new Set(), tapped: new Set(), bars: false,
  roles: new Map(), stick: null, stickOrigin: null, stickPos: null, look: null,
  buttons: [
    { a: 'fire', t: 'FIRE', size: 94, font: 13, fire: true }, { a: 'kick', t: 'KICK', size: 62, font: 11 },
    { a: 'use', t: 'USE', size: 54, font: 11 }, { a: 'swap', t: 'SWAP', size: 54, font: 11 }, { a: 'alt', t: 'ALT', size: 48, font: 10 },
    { a: 'map', t: 'MAP', size: 42, font: 10 }, { a: 'pause', t: 'II', size: 42, font: 12 }, { a: 'guide', t: 'PATH', size: 42, font: 9 },
  ],
};
for (const b of T.buttons) { b.base = b.size; b.down = false; }
function touchLayout() {
  const W = innerWidth, H = innerHeight, d = Math.min(2, devicePixelRatio || 1);
  tcv.width = Math.round(W * d); tcv.height = Math.round(H * d);
  const bar = (W - BW) / 2;
  T.bars = bar >= 56;
  const right = T.bars ? 8 : 0, bottom = 6;
  const B = (a) => T.buttons.find((b) => b.a === a);
  for (const b of T.buttons) b.size = T.bars && b.base === 42 ? 38 : b.base;
  const place = (a, x, y) => { const b = B(a); b.x = x; b.y = y; };
  place('fire', W - right - 22 - 47, H - bottom - 26 - 47);
  place('kick', W - right - 130 - 31, H - bottom - 20 - 31);
  place('use', W - right - 138 - 27, H - bottom - 96 - 27);
  place('swap', W - right - 42 - 27, H - bottom - 132 - 27);
  place('alt', W - right - 126 - 24, H - bottom - 166 - 24);   // engine 1.10: the alt fire, above USE
  if (T.bars) { const x = Math.max(25, bar / 2); place('map', x, 27); place('guide', x, 69); place('pause', W - x, 27); }
  else { const y = 8 + 21; place('map', W / 2 - 49, y); place('pause', W / 2, y); place('guide', W / 2 + 49, y); }
}
addEventListener('resize', touchLayout);
function touchLive() { return mode === 'play' && scheme === 'touch'; }
function touchRelease() {
  for (const b of T.buttons) b.down = false;
  T.roles.clear(); T.stick = T.look = null; T.moveX = T.moveY = 0; T.run = false;
  T.fireHeld = false; T.fireTapped = false; T.altHeld = false; T.altTapped = false; T.held.clear(); T.tapped.clear(); T.lookDX = T.lookDY = 0;
}
function onTouchStart(e) {
  audio.unlock();
  if (mode !== 'play') return;
  e.preventDefault();
  setScheme('touch');
  for (const t of e.changedTouches) {
    const x = t.clientX, y = t.clientY;
    if (last?.hud?.cutOn) { T.tapped.add('use'); continue; }      // a tap anywhere skips a cut scene
    const b = T.buttons.find((b) => Math.hypot(x - b.x, y - b.y) <= b.size / 2 + 8);
    if (b) {
      T.roles.set(t.identifier, { r: 'button', a: b.a }); b.down = true;
      if (b.a === 'fire') { T.fireHeld = true; T.fireTapped = true; } else if (b.a === 'alt') { T.altHeld = true; T.altTapped = true; } else { T.held.add(b.a); T.tapped.add(b.a); }
      if (b.a === 'kick' && navigator.vibrate) navigator.vibrate(12);
    } else if (x < innerWidth * 0.45 && T.stick == null) {
      T.roles.set(t.identifier, { r: 'stick' }); T.stick = t.identifier; T.stickOrigin = T.stickPos = { x, y };
    } else if (x >= innerWidth * 0.45 && T.look == null) {
      T.roles.set(t.identifier, { r: 'look', x, y }); T.look = t.identifier;
    }
  }
}
function onTouchMove(e) {
  if (mode !== 'play') return;
  e.preventDefault();
  for (const t of e.changedTouches) {
    const role = T.roles.get(t.identifier); if (!role) continue;
    const x = t.clientX, y = t.clientY;
    if (role.r === 'stick') {
      let dx = x - T.stickOrigin.x, dy = y - T.stickOrigin.y; const l = Math.hypot(dx, dy), mx = 50;
      if (l > mx) { dx *= mx / l; dy *= mx / l; }
      T.moveX = dx / mx; T.moveY = -dy / mx; T.run = Math.hypot(dx / mx, dy / mx) > 0.9;
      T.stickPos = { x: T.stickOrigin.x + dx, y: T.stickOrigin.y + dy };
    } else if (role.r === 'look') {
      T.lookDX += x - role.x; T.lookDY += y - role.y; role.x = x; role.y = y;
    }
  }
}
function onTouchEnd(e) {
  for (const t of e.changedTouches) {
    const role = T.roles.get(t.identifier); if (!role) continue;
    T.roles.delete(t.identifier);
    if (role.r === 'stick') { T.stick = null; T.moveX = T.moveY = 0; T.run = false; }
    else if (role.r === 'look') T.look = null;
    else { const b = T.buttons.find((b) => b.a === role.a); if (b) b.down = false; if (role.a === 'fire') T.fireHeld = false; else if (role.a === 'alt') T.altHeld = false; else T.held.delete(role.a); }
  }
}
tcv.addEventListener('touchstart', onTouchStart, { passive: false });
tcv.addEventListener('touchmove', onTouchMove, { passive: false });
tcv.addEventListener('touchend', onTouchEnd); tcv.addEventListener('touchcancel', onTouchEnd);
// the first touch anywhere (title, menus) switches the prompts to touch
addEventListener('touchstart', () => { audio.unlock(); anyPress = true; idleT = 0; if (scheme !== 'touch') setScheme('touch'); }, { passive: true, capture: true });
addEventListener('touchend', () => audio.unlock(), { passive: true, capture: true });

// this frame's touch input into the engine's input (a tap between frames still counts once)
function drainTouch(i, down) {
  i.moveX += T.moveX; i.moveY += T.moveY; if (T.run) i.flags |= RUN;
  const ls = LOOKS[settings.lookSpeed]?.[1] ?? 1;
  i.lookX += T.lookDX * 0.0068 * ls; i.lookY += -T.lookDY * 0.5 * ls; T.lookDX = T.lookDY = 0;
  if (T.fireHeld || T.fireTapped) i.flags |= FIRE; T.fireTapped = false;
  if (T.altHeld || T.altTapped) i.flags |= ALT; T.altTapped = false;
  for (const a of T.held) down.push('@' + a); for (const a of T.tapped) down.push('@' + a); T.tapped.clear();
}

function drawTouch() {
  const d = tcv.width / innerWidth;
  tg.setTransform(d, 0, 0, d, 0, 0); tg.clearRect(0, 0, innerWidth, innerHeight);
  const live = touchLive() && !last?.hud?.cutOn;
  tcv.classList.toggle('live', mode === 'play' && scheme === 'touch');
  if (!live) return;
  for (const b of T.buttons) {
    tg.beginPath(); tg.arc(b.x, b.y, b.size / 2, 0, Math.PI * 2);
    tg.fillStyle = b.down ? 'rgba(232,237,241,.25)' : b.fire ? 'rgba(208,20,47,.22)' : 'rgba(17,22,27,.5)'; tg.fill();
    tg.lineWidth = 2; tg.strokeStyle = b.fire ? 'rgba(208,20,47,.85)' : 'rgba(139,152,165,.55)'; tg.stroke();
    tg.font = `${b.font}px Silkscreen`; tg.fillStyle = C.ink; tg.textAlign = 'center'; tg.textBaseline = 'middle';
    tg.fillText(b.t, b.x, b.y + 1);
  }
  if (T.stick != null) {
    const o = T.stickOrigin, k = T.stickPos;
    tg.beginPath(); tg.arc(o.x, o.y, 60, 0, Math.PI * 2); tg.fillStyle = 'rgba(63,224,197,.07)'; tg.fill(); tg.lineWidth = 2; tg.strokeStyle = 'rgba(63,224,197,.4)'; tg.stroke();
    tg.beginPath(); tg.arc(k.x, k.y, 27, 0, Math.PI * 2); tg.fillStyle = 'rgba(63,224,197,.35)'; tg.fill(); tg.strokeStyle = 'rgba(63,224,197,.7)'; tg.stroke();
  }
}

// phones and tablets play in landscape: say so in portrait
function checkRotate() { $('#rotate').style.display = isTouchDevice && innerHeight > innerWidth ? 'flex' : 'none'; }
addEventListener('resize', checkRotate);

// ---------------------------------------------------------------- screens
// mode: load, press (waiting for the first press, which also lets the browser start sound), trailer,
// page (the title screens), play, menu (pause, DEPART, death, clear, and the screens opened from pause), console, dying
let mode = 'load';
let menu = null;                   // the centered menus: { kind, items: [{label, act}], sel, back }
let page = null;                   // the full screens: { rows: [{act, step}], sel, render(), back, idle }
let info = null;                   // the open deck (hb.info())
let difficulty = +(store.get('difficulty') ?? 2), deckChoice = 1;
let anyPress = false, idleT = 0;
let campaign = loadCampaign();
let titleSel = 0;
let migrated = null;               // what came over from the old game, shown once on the title screen
const hbTrailer = { trailerOpen: (a, b) => hb.trailerOpen(a, b), trailerFrame: (a, b, c) => hb.trailerFrame(a, b, c), trailerClose: () => hb.trailerClose() };
const trailer = createTrailer({ hb: hbTrailer, ctx, img, hg, audio, settings: () => settings, face: (g, x, y, s, hp, mood, look) => drawFace(g, x, y, s, hp, mood, look) });

function showPanel(id) { for (const p of ['#load', '#page', '#menu', '#console']) $(p).classList.toggle('on', p === id); }
function clearHUD() { hg.clearRect(0, 0, hudCv.width, hudCv.height); }
function releaseInput() {
  touchRelease(); tcv.classList.remove('live'); tg.clearRect(0, 0, tcv.width, tcv.height);
  if (document.pointerLockElement) document.exitPointerLock();
}
function applySettings() {
  saveSettings(settings);
  hb?.settings(engineSettingsNow());
  $('#scan').style.display = settings.scanlines ? '' : 'none';
  audio.levels(0);
}
const diffNames = () => info?.difficulties?.map((d) => d.name) || decks[1]?.difficulties?.map((d) => d.name) || ['Very Easy', 'Easy', 'Normal', 'Hard', 'Nightmare'];
const diffDefs = () => decks[deckChoice]?.difficulties || decks[1]?.difficulties || diffNames().map((name) => ({ name, desc: '' }));
const deckNums = () => Object.keys(decks).map(Number).sort((a, b) => a - b);
const catalogDecks = () => (catalog.decks || []).slice().sort((a, b) => a.deck - b.deck);
/// Deck 01 is always open; a later deck opens once the one before it is cleared (any difficulty).
function isOpen(n) {
  if (n <= 1) return true;
  if (!decks[n]) return false;
  return campaign.cleared.includes(n - 1) || [0, 1, 2, 3, 4].some((d) => best(n - 1, d));
}
/// The next deck after the last clear, when no newer mid-deck save is waiting.
function queuedDeck() {
  const n = campaign.next;
  if (!n || !decks[n] || !isOpen(n)) return null;
  const saved = deckNums().filter((d) => saveFor(packId(d)));
  return Math.max(0, ...saved) < n ? n : null;
}
function latestSave() { const s = deckNums().filter((d) => saveFor(packId(d))); return s.length ? Math.max(...s) : null; }
function bestLine(n) {
  let b = null;
  for (let d = 0; d < 5; d++) { const r = best(n, d); if (r && (!b || r.pct >= b.pct)) b = { d, ...r }; }
  return b ? `BEST CLEAR: ${(diffNames()[b.d] || '').toUpperCase()} · ${b.pct}% · ${clock(b.time)}` : '';
}

// ---- the full-screen pages: rows the keyboard, mouse, controller or touch move through
function openPage(p) {
  releaseInput();
  page = Object.assign({ sel: 0, back: null }, p);
  if (page.sel >= page.rows.length) page.sel = 0;
  mode = info && page.inGame ? 'menu' : 'page';
  showPanel('#page');
  menu = null; menuEdges.length = 0;
  renderPage();
}
function renderPage() {
  if (!page) return;
  const el = $('#page');
  // keep the lists' scroll position across a re-render (a tap changes a setting and redraws the page)
  const kept = [...el.querySelectorAll('.list,.side')].map((x) => x.scrollTop);
  el.innerHTML = page.render(page.sel);
  el.querySelectorAll('.list,.side').forEach((x, i) => { if (kept[i] != null) x.scrollTop = kept[i]; });
  const sel = el.querySelector(`[data-i="${page.sel}"]`);
  if (sel) sel.scrollIntoView({ block: 'nearest' });
}
function pagePick(e) {
  if (!page) return;
  const t = e.target.closest('[data-i]'), d = e.target.closest('[data-deck]');
  if (d && page.pickDeck) { e.preventDefault(); audio.tick(); page.pickDeck(+d.dataset.deck); renderPage(); return; }
  if (!t) return;
  e.preventDefault(); audio.unlock();
  const i = +t.dataset.i, r = page.rows[i];
  if (!r) return;
  page.sel = i; audio.tick();
  if (r.step && !r.act) r.step(1); else r.act?.();
  if (page) renderPage();
}
// A mouse or pen picks on press. A finger picks on release, and only if it didn't move, so a long list
// (Settings, Logs) can be scrolled by dragging without changing whatever the drag started on.
let pageTouch = null;
$('#page').addEventListener('pointerdown', (e) => {
  if (e.pointerType === 'touch') { pageTouch = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: false }; return; }
  pagePick(e);
});
$('#page').addEventListener('pointermove', (e) => {
  if (pageTouch && e.pointerId === pageTouch.id && Math.hypot(e.clientX - pageTouch.x, e.clientY - pageTouch.y) > 10) pageTouch.moved = true;
});
$('#page').addEventListener('pointercancel', () => { pageTouch = null; });
$('#page').addEventListener('pointerup', (e) => {
  const t = pageTouch; pageTouch = null;
  if (t && e.pointerId === t.id && !t.moved) pagePick(e);
});
function pageInput() {
  if (!page || !menuEdges.length) return;
  for (const e of menuEdges.splice(0)) {
    const r = page.rows[page.sel], n = page.rows.length;
    if (e === 'up' && n) { page.sel = (page.sel - 1 + n) % n; audio.tick(); page.onSel?.(); }
    else if (e === 'down' && n) { page.sel = (page.sel + 1) % n; audio.tick(); page.onSel?.(); }
    else if ((e === 'left' || e === 'right') && r?.step) { r.step(e === 'left' ? -1 : 1); audio.tick(); }
    else if (e === 'confirm' && r) { audio.tick(); if (r.act) r.act(); else r.step?.(1); }
    else if (e === 'back' && page.back) { audio.tick(); page.back(); }
    if (!page) return;
  }
  renderPage();
}
const backHint = () => scheme === 'touch' ? '' : scheme === 'controller' ? 'B: BACK' : 'ESC: BACK';
const selectHint = () => scheme === 'touch' ? 'TAP' : scheme === 'controller' ? 'A' : 'ENTER';
function row(i, sel, label, value = '', cls = '') {
  return `<div class="row ${cls}${i === sel ? ' sel' : ''}" data-i="${i}"><span>${label}</span>${value !== '' ? `<span class="v">${value}</span>` : ''}</div>`;
}

// ---- the first press: browsers only start sound after one, so the game asks for it
function openPress() {
  mode = 'press'; showPanel('#load');
  $('#loadText').textContent = isTouchDevice ? 'TAP TO START' : 'PRESS ANY KEY OR BUTTON';
  $('#loadBar').parentElement.style.visibility = 'hidden';
  anyPress = false;
}
function afterPress() {
  $('#loadBar').parentElement.style.visibility = '';
  audio.unlock();
  if (!store.get('photo')) openPhoto();
  else playTrailer(openTitle);
}

// ---- the trailer: plays once at launch and again after the title menu sits idle
function playTrailer(then) {
  releaseInput(); showPanel(null); page = null; menu = null;
  if (!hb.has('trailer_open')) { then(); return; }
  mode = 'trailer'; anyPress = false;
  $('#skip').style.display = 'block';
  trailer.start(() => { $('#skip').style.display = 'none'; clearHUD(); then(); });
  trailerThen = then;
}
let trailerThen = null;
function endTrailer() { $('#skip').style.display = 'none'; trailer.stop(); clearHUD(); const t = trailerThen; trailerThen = null; t?.(); }
$('#skip').addEventListener('pointerdown', (e) => { e.preventDefault(); if (mode === 'trailer') endTrailer(); });

// ---- BEFORE YOU PLAY: the photosensitivity card, once, at first launch
function openPhoto() {
  openPage({
    rows: [{ act: () => { store.set('photo', 1); playTrailer(openTitle); } }, { act: () => { store.set('photo', 1); openSettings(() => openTitle()); } }],
    render: (sel) => `<div class="cols"><div class="left" style="max-width:75%;margin:0 auto">
      <div class="title" style="font-size:calc(var(--h)*.11)">BEFORE YOU PLAY</div>
      <div class="term-t">Photosensitivity warning. A small number of people may have seizures when they see certain flashing lights or patterns, even with no history of epilepsy. This game has flashing lights, flickering lamps and explosions.</div>
      <div class="term-t">If you feel dizzy, sick, or notice twitching, blurred vision or disorientation, stop playing and rest. See a doctor if it doesn't pass.</div>
      <div class="term-t">Settings &gt; Comfort can turn off head bob and screen shake, reduce flashing, slow the turn speed, lock the view level, and add a center dot.</div>
      <div style="display:flex;gap:calc(var(--h)*.04);margin-top:calc(var(--h)*.02)">${row(0, sel, 'CONTINUE', '', 'big')}${row(1, sel, 'COMFORT SETTINGS', '', 'big')}</div></div></div>`,
  });
}

// ---- the title screen's front page (TitleScreens.swift, MainMenuView)
function titleLeft(extra = '', small = false) {
  return `<div class="left"><div class="tag">GORGON CONSOLIDATED // REPOSSESSION DIVISION</div>
    <div class="logo${small ? ' sm' : ''}"><span>HULL</span><span>BREAKER</span></div>
    <div class="amber" style="font-size:calc(var(--h)*.022)">THE REPO CONTRACT</div>${extra}</div>`;
}
function openTitle() {
  if (info) closeGame();
  campaign = loadCampaign();
  const q = queuedDeck(), ls = latestSave(), rows = [], labels = [];
  const add = (label, sub, act) => { rows.push({ act }); labels.push([label, sub]); };
  if (q) {
    const dn = campaign.nextDifficulty;
    add('CONTINUE', `${(diffNames()[dn] || '').toUpperCase()} · DECK ${pad2(q)}: ${(decks[q]?.title || '').toUpperCase()}`, () => { deckChoice = q; difficulty = dn; startDeck(q, dn); });
  } else if (ls) {
    const s = saveFor(packId(ls));
    add('CONTINUE', `${(diffNames()[s.difficulty] || '').toUpperCase()} · ${s.zone ? s.zone.toUpperCase() : 'DECK ' + pad2(ls)}`, () => { deckChoice = ls; difficulty = s.difficulty; startDeck(ls, s.difficulty, unb64(s.data)); });
  }
  add('NEW GAME', '', () => { deckChoice = 1; openDeckSelect(); });
  add('DECK SELECT', '', () => { const n = q || ls; if (n) deckChoice = n; openDeckSelect(); });
  if (hb.has('decode')) add('ENTER CODE', '', openEnterCode);
  add('LOGS', '', () => openLogs(null, openTitle));
  add('ACHIEVEMENTS', '', () => openAchievements(openTitle));
  add('SETTINGS', '', () => openSettings(openTitle));
  add('CREDITS', '', openCredits);
  if (hb.has('trailer_open')) add('WATCH TRAILER', '', () => playTrailer(openTitle));
  const note = migrated ? migratedNote(migrated) : '';
  rows.forEach((r) => { const a = r.act; r.act = () => { titleSel = rows.indexOf(r); a(); }; });
  openPage({
    rows, idle: true, sel: Math.min(titleSel, rows.length - 1),
    render: (sel) => `<div class="cols">${titleLeft(`<div class="term-t steel" style="max-width:calc(var(--h)*.8)">${esc(decks[1]?.introObjective || '')}</div>
      ${note ? `<div class="term-t term" style="max-width:calc(var(--h)*.8)">${esc(note)}</div>` : ''}
      <div class="tag" style="margin-top:calc(var(--h)*.02)">NATIVE ENGINE ${esc(hb.version())} · WEB</div>`)}
      <div class="right" style="width:calc(var(--h)*.62)">${labels.map(([l, s], i) => `<div class="row big${i === sel ? ' sel' : ''}" data-i="${i}"><span>${l}${s ? `<span class="s">${esc(s)}</span>` : ''}</span></div>`).join('')}</div></div>`,
  });
}
function migratedNote(r) {
  const parts = [];
  if (r.cleared.length) parts.push(`decks cleared: ${r.cleared.map(pad2).join(', ')}`);
  if (r.achievements) parts.push(`${r.achievements} achievements`);
  if (r.saves.length) parts.push(`your save on Deck ${r.saves.map(pad2).join(', ')}`);
  if (!parts.length && !r.savesDropped.length) return '';
  let s = 'Welcome back. Brought over from the old web game: ' + (parts.join(', ') || 'your settings') + '.';
  if (r.savesDropped.length) s += ` Deck ${r.savesDropped.map(pad2).join(', ')} changed since your save there, so that deck starts fresh, with your weapons.`;
  return s;
}

// ---- Deck Select (TitleView): the deck chooser, the waiting deck or save, and the difficulties
function openDeckSelect() {
  if (!decks[deckChoice] || !isOpen(deckChoice)) deckChoice = 1;
  const build = () => {
    const rows = [], q = queuedDeck(), s = saveFor(packId(deckChoice)), diffs = diffDefs();
    let qi = -1, deckRow, si = -1, d0;
    if (q && decks[q]) { qi = rows.length; rows.push({ act: () => { deckChoice = q; difficulty = campaign.nextDifficulty; startDeck(q, campaign.nextDifficulty); } }); }
    const openList = catalogDecks().filter((d) => d.deck <= deckChoice + 1 || decks[d.deck]).slice(0, 12);
    deckRow = rows.length;
    rows.push({ step: (k) => { const o = openList.filter((d) => isOpen(d.deck)).map((d) => d.deck); const i = o.indexOf(deckChoice); deckChoice = o[(i + k + o.length) % o.length] ?? 1; rebuild(); } });
    if (s && diffs[s.difficulty]) { si = rows.length; rows.push({ act: () => { difficulty = s.difficulty; startDeck(deckChoice, s.difficulty, unb64(s.data)); } }); }
    d0 = rows.length;
    diffs.forEach((_, i) => rows.push({ act: () => { difficulty = i; store.set('difficulty', i); startDeck(deckChoice, i); } }));
    rows.push({ act: openTitle });
    return { rows, qi, deckRow, si, d0, openList, diffs, q, s };
  };
  let b = build();
  const rebuild = () => { const sel = page.sel; b = build(); page.rows = b.rows; page.sel = Math.min(sel, b.rows.length - 1); };
  openPage({
    rows: b.rows, sel: b.qi >= 0 ? b.qi : b.si >= 0 ? b.si : b.d0 + difficulty, back: openTitle,
    pickDeck: (n) => { if (isOpen(n)) { deckChoice = n; rebuild(); } },
    onSel: () => { const i = page.sel - b.d0; if (i >= 0 && i < b.diffs.length) difficulty = i; },
    render: (sel) => {
      const d = decks[deckChoice] || {}, tip = d.tips?.[difficulty] || '', bl = bestLine(deckChoice);
      const camp = campaign;
      const chooser = b.openList.map((c) => {
        const open = isOpen(c.deck), label = open ? (camp.audited[c.deck] ? 'AUDIT' : camp.cleared.includes(c.deck) ? '✓' : deckChoice === c.deck ? '●' : '') : (decks[c.deck] ? 'LOCKED' : c.pack ? 'UPDATE' : 'SOON');
        return `<div class="deck${open ? '' : ' lock'}${deckChoice === c.deck ? ' cur' : ''}${sel === b.deckRow && deckChoice === c.deck ? ' sel' : ''}" data-deck="${c.deck}">${pad2(c.deck)}<small>${label}</small></div>`;
      }).join('');
      const dn = camp.nextDifficulty;
      return `<div class="cols">${titleLeft(`<div class="amber" style="font-size:calc(var(--h)*.026)">DECK ${pad2(deckChoice)}: ${esc((d.title || '').toUpperCase())}</div>
        <div class="term-t steel" style="max-width:calc(var(--h)*.8)">${esc(d.introObjective || '')}</div>
        ${tip ? `<div class="term-t rig" style="font-size:calc(var(--h)*.03);max-width:calc(var(--h)*.8)">${esc(tip)}</div>` : ''}
        ${bl ? `<div class="term" style="font-size:calc(var(--h)*.018)">${bl}</div>` : ''}`, true)}
        <div class="right" style="width:calc(var(--h)*.75)">
          ${b.qi >= 0 ? `<div class="row big${sel === b.qi ? ' sel' : ''}" data-i="${b.qi}"><span>CONTINUE<span class="s">${esc((diffNames()[dn] || '').toUpperCase())} · DECK ${pad2(b.q)}: ${esc((decks[b.q]?.title || '').toUpperCase())}</span></span></div>` : ''}
          <div data-i="${b.deckRow}" class="decks" style="padding:calc(var(--h)*.006) 0;${sel === b.deckRow ? 'outline:1px solid var(--rig);outline-offset:3px' : ''}">${chooser}</div>
          ${b.si >= 0 ? `<div class="row big${sel === b.si ? ' sel' : ''}" data-i="${b.si}"><span>CONTINUE<span class="s">${esc((diffNames()[b.s.difficulty] || '').toUpperCase())} · ${esc(b.s.zone ? b.s.zone.toUpperCase() : 'DECK ' + pad2(deckChoice))}</span></span></div>` : ''}
          <div class="tag" style="margin-top:calc(var(--h)*.01)">CHOOSE YOUR CONTRACT</div>
          ${b.diffs.map((x, i) => row(b.d0 + i, sel, esc(x.name.toUpperCase()), '', 'big')).join('')}
          <div class="term-t steel" style="font-size:calc(var(--h)*.028);min-height:2.4em">${esc(b.diffs[difficulty]?.desc || '')}</div>
          ${row(b.rows.length - 1, sel, 'BACK')}
        </div></div>`;
    },
  });
}
// ---- Settings (GameSettings.swift): Audio, Game, Comfort, and on the title screen the packs
const SETTINGS = [
  ['music', 'Music', 'The music.', 'vol'], ['sfx', 'Sound Effects', 'Weapons, enemies, doors, pickups and explosions.', 'vol'],
  ['ambience', 'Ambience', "The ship's background hum and drones.", 'vol'], ['voices', 'Voices', 'Buck, and Moss on the radio.', 'vol'],
  ['logs', 'Audio Logs', "The crew's audio logs, in the game and in the Logs library.", 'vol'],
  ['reactions', "Buck's Reactions", 'Buck says a line when you earn an achievement.', 'bool'],
  ['hints', 'Hints', 'Short prompts the first time something new comes up: kicking, stomping, swimming, the map.', 'bool'],
  ['bob', 'Head Bob', 'The view and the weapon sway as Buck walks. Turn it off if walking around makes you queasy.', 'bool'],
  ['shake', 'Screen Shake', 'Explosions, heavy hits and the Super shake the screen.', 'bool'],
  ['flashing', 'Reduce Flashing', 'Tones down explosion, hurt and pickup flashes, and makes flickering lamps waver instead of strobe.', 'bool'],
  ['turn', 'Turn Speed', 'How fast the arrow keys and the right stick turn Buck.', TURNS],
  ['lookSpeed', 'Look Speed', 'How far Buck turns when you move the mouse, or drag on the right side of the screen.', LOOKS],
  ['look', 'Look Up and Down', 'Free lets Buck look up and down, which slides the whole view. Locked Level keeps the horizon still.', 'lock'],
  ['fov', 'Field of View', 'A wider view shows more at the sides and makes motion feel slower. Some people find it easier on the stomach.', FOVS],
  ['dot', 'Center Dot', 'A small dot that stays in the middle of the screen, a fixed point to rest your eyes on.', 'bool'],
  ['scanlines', 'Scanlines', 'The retro TV lines over the picture.', 'bool'],
  ['brightness', 'Brightness', 'Brightens or darkens the whole picture.', 'bright'],
];
const sectionOf = { music: 'AUDIO', hints: 'GAME', bob: 'COMFORT' };
function settingValue([k, , , kind]) {
  const v = settings[k];
  if (kind === 'vol') return v <= 0 ? 'OFF' : `${v * 10}%`;
  if (kind === 'bool') return v ? 'ON' : 'OFF';
  if (kind === 'lock') return v ? 'LOCKED LEVEL' : 'FREE';
  if (kind === 'bright') return `${v}%`;
  return (kind[v]?.[0] || '').toUpperCase();
}
function stepSetting([k, , , kind], d) {
  if (kind === 'vol') settings[k] = (settings[k] + d + 11) % 11;
  else if (kind === 'bool' || kind === 'lock') settings[k] = !settings[k];
  else if (kind === 'bright') { settings[k] += d * 10; if (settings[k] > 150) settings[k] = 70; if (settings[k] < 70) settings[k] = 150; }
  else settings[k] = (settings[k] + d + kind.length) % kind.length;
  applySettings();
}
function openSettings(back, inGame = false) {
  const rows = SETTINGS.map((s) => ({ step: (d) => stepSetting(s, d), help: s }));
  const extra = [];
  if (!inGame) {
    extra.push({ act: () => location.reload(), help: ['', 'Check for Updates', 'Looks for newer decks and shared content, downloads what changed, and reloads. Nothing is erased.'] });
    extra.push({ act: async () => { try { await caches.delete('hb-packs'); } catch {} location.reload(); },
      help: ['', 'Reset Downloaded Packs', "Deletes every downloaded deck and downloads them again. Use it if a deck won't load. Your saves and progress are not touched."] });
  }
  extra.push({ act: back, help: ['', 'Back', ''] });
  const all = [...rows, ...extra];
  openPage({
    rows: all, back, inGame,
    render: (sel) => {
      const h = all[sel]?.help || ['', '', ''];
      const list = all.map((r, i) => {
        const s = SETTINGS[i];
        let head = s && sectionOf[s[0]] ? `<div class="head">${sectionOf[s[0]]}</div>` : '';
        if (!s && i === rows.length && !inGame) head = '<div class="head">PACKS</div>';
        return head + row(i, sel, esc((s ? s[1] : r.help[1]).toUpperCase()), s ? settingValue(s) : '');
      }).join('');
      const changeHint = SETTINGS[sel] ? (scheme === 'touch' ? 'TAP IT TO CHANGE IT' : 'LEFT AND RIGHT CHANGE IT') : all[sel]?.help[1] && all[sel].help[1] !== 'Back' ? `${selectHint()} TO RUN IT` : '';
      const installed = !inGame && sel >= rows.length && sel < rows.length + 1 ? `<div class="f">INSTALLED: ${esc(catalog.packs.map((p) => `${p.id.toUpperCase()} ${p.version}`).join(' · '))}</div>` : '';
      return `<div class="cols top" style="height:100%"><div class="right" style="width:calc(var(--h)*.9);height:100%">
        <div class="title" style="font-size:calc(var(--h)*.09)">SETTINGS</div><div class="list">${list}</div></div>
        <div class="side" style="width:calc(var(--h)*.7);align-self:center"><div class="h">${esc(h[1] === 'Back' ? '' : (h[1] || '').toUpperCase())}</div><div class="b">${esc(h[2] || '')}</div>${installed}<div class="f">${changeHint}</div><div class="f">${backHint()}</div></div></div>`;
    },
  });
}

// ---- Logs: the library on the title screen (every deck) and the pause screen (this deck)
function openLogs(onlyDeck, back, inGame = false) {
  const found = logsFound(), rows = [], meta = [];
  const list = onlyDeck ? [decks[onlyDeck]].filter(Boolean) : deckNums().map((n) => decks[n]);
  let html = [];
  for (const d of list) {
    meta.push({ head: `DECK ${pad2(d.deck)} · ${(d.title || '').toUpperCase()}` });
    for (const l of d.logs) meta.push({ log: l, pack: d.id, found: found.has(d.id + '/' + l.id) });
  }
  const items = meta.filter((m) => m.log);
  items.forEach((m) => rows.push({ act: () => { if (m.found) { audio.pause(false); audio.play('log', `${m.pack}/${m.log.file}`, 0.95); } } }));
  rows.push({ act: () => { audio.stop('log'); back(); } });
  const total = items.length, got = items.filter((m) => m.found).length;
  openPage({
    rows, back: () => { audio.stop('log'); back(); }, inGame,
    render: (sel) => {
      let i = 0;
      const lines = meta.map((m) => m.head ? (onlyDeck ? '' : `<div class="head">${esc(m.head)}</div>`)
        : (() => { const k = i++; return row(k, sel, (m.found ? '▶ ' : '· ') + esc(m.found ? m.log.speaker.toUpperCase() : '???'), '', m.found ? '' : 'dim'); })()).join('');
      const m = items[sel];
      const side = m ? (m.found ? `<div class="h">${esc(m.log.header)}</div><div class="b">${esc(m.log.text)}</div><div class="f term">${selectHint()}: PLAY</div>`
        : `<div class="h steel">NOT FOUND YET</div><div class="b steel">Somewhere on ${onlyDeck ? 'this' : 'that'} deck someone left a recording behind.</div>`) : '';
      return `<div class="cols top" style="height:100%"><div class="right" style="width:calc(var(--h)*.75);height:100%">
        <div class="title" style="font-size:calc(var(--h)*.08)">RECORDED EVIDENCE</div>
        <div class="amber" style="font-size:calc(var(--h)*.022)">${onlyDeck ? `DECK ${pad2(onlyDeck)} · ` : ''}${got}/${total} FOUND</div>
        <div class="list">${lines}${row(rows.length - 1, sel, 'BACK')}</div></div>
        <div class="side" style="flex:1;max-height:100%">${side}<div class="f">${backHint()}</div></div></div>`;
    },
  });
}

// ---- Achievements (ACCOUNTS RECEIVABLE): the browser keeps them, as Game Center does on Apple
function achievementBook() {
  try { const raw = store.raw('achievements'); if (raw) return JSON.parse(new TextDecoder().decode(unb64(raw))); } catch {}
  return { unlocked: [], stats: {} };
}
function achievementDefs() {
  const seen = new Set(), out = [];
  for (const d of [...((jsonFiles.get('core/achievements.json') || {}).achievements || []), ...deckNums().flatMap((n) => decks[n].achievements || [])]) {
    if (!seen.has(d.id)) { seen.add(d.id); out.push(d); }
  }
  return out.filter((d) => (d.status || 'live') === 'live');
}
function openAchievements(back, inGame = false) {
  const defs = achievementDefs(), book = achievementBook(), un = new Set(book.unlocked || []);
  const total = (p) => { const v = book.stats?.[p.stat] || []; let t = 0; for (let i = p.minDifficulty || 0; i < v.length; i++) t += v[i] || 0; return t; };
  const rows = defs.map(() => ({})).concat([{ act: back }]);
  const earned = defs.filter((d) => un.has(d.id));
  openPage({
    rows, back, inGame,
    render: (sel) => `<div class="cols top" style="height:100%;justify-content:center"><div class="right" style="width:min(100%,calc(var(--h)*1.4));height:100%">
      <div style="display:flex;justify-content:space-between;align-items:baseline"><div class="title" style="font-size:calc(var(--h)*.08)">ACCOUNTS RECEIVABLE</div>
      <div class="amber" style="font-size:calc(var(--h)*.022)">${earned.length}/${defs.length} SETTLED · ${earned.reduce((a, d) => a + (d.points || 0), 0)} PTS</div></div>
      <div class="list">${defs.map((d, i) => {
        const got = un.has(d.id), secret = d.hidden && !got, p = d.progress;
        const n = p ? Math.min(p.target, total(p)) : 0;
        return `<div class="ach${i === sel ? ' sel' : ''}" data-i="${i}"><div class="st ${got ? 'term' : 'steel'}">${got ? 'PAID' : 'DUE'}</div>
          <div><div class="n ${got ? '' : 'steel'}">${esc(secret ? 'REDACTED' : d.name.toUpperCase())}</div><div class="d">${esc(secret ? 'Classified line item. Earn it to read it.' : d.desc)}</div>
          ${p && !got && !secret ? `<div><span class="bar"><i style="width:${(n / Math.max(1, p.target) * 100).toFixed(1)}%"></i></span><span class="steel" style="font-size:calc(var(--h)*.018)">${n}/${p.target}</span></div>` : ''}</div>
          <div class="pts ${got ? 'amber' : 'steel'}">${d.points || 0}</div></div>`;
      }).join('')}${row(rows.length - 1, sel, 'BACK')}</div></div></div>`,
  });
}

// ---- Credits (CreditsView): plain-text titles only
const CREDITS = {
  games: ['Duke Nukem 3D (1996) · 3D Realms', 'Dead Space (2008) · Visceral Games', 'Doom (1993), including its cheat codes · id Software', 'The Quake and Source developer consoles · id Software, Valve'],
  films: ['Army of Darkness (1992) · Sam Raimi', 'Evil Dead (1981) · Sam Raimi', 'Re-Animator (1985) · Stuart Gordon', 'The Thing (1982) · John Carpenter', 'They Live (1988) · John Carpenter',
    'Escape from New York (1981) · John Carpenter', 'Aliens (1986) · James Cameron', 'Tremors (1990) · Ron Underwood', 'Shaun of the Dead (2004) · Edgar Wright', 'The Cabin in the Woods (2011) · Drew Goddard'],
  tools: ['Voices: Kokoro TTS (Apache 2.0)', 'Fonts: Silkscreen, Teko and VT323 (SIL Open Font License)'],
  playtesters: ['Jimmie', 'Colby'], thanks: ['My Family'],
};
function openCredits() {
  const block = (t, ls) => `<div style="margin-bottom:calc(var(--h)*.012)"><div class="amber" style="font-size:calc(var(--h)*.02)">${t}</div>${ls.map((l) => `<div class="term-t" style="font-size:calc(var(--h)*.028)">${esc(l)}</div>`).join('')}</div>`;
  openPage({
    rows: [{ act: openTitle }], back: openTitle,
    render: (sel) => `<div style="display:flex;flex-direction:column;gap:calc(var(--h)*.02);height:100%"><div class="title" style="font-size:calc(var(--h)*.08)">CREDITS</div>
      <div class="cols top" style="height:auto;flex:1;min-height:0"><div class="left">${block('INSPIRATIONS · GAMES', CREDITS.games)}${block('INSPIRATIONS · FILMS', CREDITS.films)}</div>
      <div class="left">${block('TOOLS AND ASSETS', CREDITS.tools)}${block('PLAYTESTERS', CREDITS.playtesters)}${block('SPECIAL THANKS', CREDITS.thanks)}
      <div class="term-t steel" style="font-size:calc(var(--h)*.028)">Hull Breaker is an independent homage. It is not affiliated with or endorsed by these works or their owners.</div></div></div>
      <div style="width:calc(var(--h)*.4)">${row(0, sel, 'BACK')}</div></div>`,
  });
}

// ---- Controls (ControlsPanel): the controls in use
function openControls(back) {
  const rows = scheme === 'touch' ? ['Touch', [['Move', 'Thumb down anywhere on the left side, then slide'], ['Run', 'Push the stick all the way out'], ['Look', 'Drag on the right side'],
    ['Fire', 'FIRE (hold for the Rivet Driver)'], ['Alt fire', 'ALT'], ['Use', 'USE'], ['Kick', 'KICK'], ['Next weapon', 'SWAP'], ['Map and PATH guide', 'MAP and PATH'], ['Pause', 'II']]]
    : scheme === 'controller' ? ['Controller', [['Move', 'Left stick'], ['Look', 'Right stick'], ['Run', 'Push the left stick all the way'], ['Fire', 'Right trigger'], ['Alt fire', 'Left trigger'], ['Use', 'A'],
      ['Kick', 'B, X or left bumper'], ['Next weapon', 'Y or right bumper'], ['Pick a weapon', 'D-pad left and right'], ['Map', 'View (Back)'], ['PATH guide', 'Click a stick'], ['Pause', 'Menu (Start)']]]
    : ['Keyboard and mouse', [['Move', 'W A S D'], ['Turn', 'Left and right arrows'], ['Look', 'Mouse (click the game to capture it)'], ['Run', 'Shift'], ['Fire', 'Space or left click'], ['Alt fire', 'R or right click'],
      ['Use', 'E'], ['Kick', 'F or middle click'], ['Next weapon', 'Q, or 1 to 0 and -'], ['Map', 'M or Tab'], ['PATH guide', 'G'], ['Console', '~ (from the pause menu)'], ['Pause', 'Esc or P']]];
  openPage({
    rows: [{ act: back }], back, inGame: true,
    render: (sel) => `<div style="display:flex;flex-direction:column;gap:calc(var(--h)*.012)"><div class="title" style="font-size:calc(var(--h)*.09)">CONTROLS</div>
      <div class="amber" style="font-size:calc(var(--h)*.022)">${rows[0].toUpperCase()}</div>
      ${rows[1].map(([a, b]) => `<div style="display:flex;gap:calc(var(--h)*.03)"><div style="width:calc(var(--h)*.55);font-size:calc(var(--h)*.026)">${a.toUpperCase()}</div><div class="term-t steel">${esc(b)}</div></div>`).join('')}
      <div style="width:calc(var(--h)*.4);margin-top:calc(var(--h)*.02)">${row(0, sel, 'BACK')}</div></div>`,
  });
}

// ---- Enter Code: a save code ("account number") starts its deck with the loadout it carries
function openEnterCode() {
  let msg = 'Type the 16-character account number from a deck-clear screen. Dashes and spaces are optional.';
  const go = () => {
    const c = hb.decode($('#codeIn')?.value || '');
    if (!c) { msg = "That's not a valid account number."; renderPage(); $('#codeIn')?.focus(); return; }
    if (!decks[c.deck]) { msg = `DECK ${pad2(c.deck)} IS NOT ON THIS SITE YET.`; renderPage(); return; }
    // a code opens its deck in the campaign, as clearing the deck before it would
    campaign = loadCampaign();
    if (c.deck > 1 && !campaign.cleared.includes(c.deck - 1)) { campaign.cleared.push(c.deck - 1); campaign.cleared.sort((a, b) => a - b); }
    store.set('carry-' + packId(c.deck), c.loadout); saveCampaign(campaign);
    deckChoice = c.deck; difficulty = c.difficulty;
    startDeck(c.deck, c.difficulty, null, c.loadout);
  };
  openPage({
    rows: [{ act: go }, { act: openTitle }], back: openTitle,
    render: (sel) => `<div class="cols"><div class="left" style="align-items:center;text-align:center">
      <div class="title" style="font-size:calc(var(--h)*.09)">ENTER CODE</div>
      <div class="term-t steel" style="max-width:calc(var(--h)*1)">${esc(msg)}</div>
      <input id="codeIn" maxlength="24" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX" aria-label="Save code">
      <div style="display:flex;gap:calc(var(--h)*.03)">${row(0, sel, 'START', '', 'big')}${row(1, sel, 'BACK', '', 'big')}</div></div></div>`,
  });
  const keep = $('#codeIn');
  setTimeout(() => keep?.focus(), 50);
  // re-rendering would clear the field: keep its text across renders
  const pr = page.render; page.render = (sel) => { const v = $('#codeIn')?.value || ''; const html = pr(sel); setTimeout(() => { const el = $('#codeIn'); if (el && !el.value) el.value = v; }, 0); return html; };
}
$('#page').addEventListener('keydown', (e) => {
  if (e.target.id !== 'codeIn') return;
  if (e.key === 'Enter') { e.preventDefault(); page?.rows[0].act(); }
  else if (e.key === 'Escape') { e.preventDefault(); openTitle(); }
});

// ---- playing a deck (GameDriver / RootView)
// Carry-over (as the Apple app): clearing a deck stores Buck's loadout for the next one; starting a deck
// fresh uses that, or the engine's assumed loadout; Restart Deck starts with the same carry again.
let currentCarry = null;
// engine 1.12: the console's `warp` may start any deck this build has downloaded
const engineSettingsNow = () => ({ ...engineSettings(settings), decks: Object.keys(decks).map(Number) });
function storedCarry(n) { const c = store.get('carry-' + packId(n)); return c && typeof c === 'object' ? c : null; }
function startDeck(n, diff, resume = null, carry = undefined) {
  audio.unlock(); audio.quiet?.();
  const ach = store.raw('achievements');
  if (!resume) currentCarry = carry !== undefined ? carry : storedCarry(n);
  hb.settings(engineSettingsNow());
  hb.open(packId(n), diff, 0, ach ? unb64(ach) : null, resume ? 'none' : currentCarry);
  hb.scheme(scheme);
  info = hb.info();
  // start rendering the deck's track now, so it is ready when the opening scene hands over
  soundtrack?.prefetch?.(soundtrack.deckTrack(packId(n), jsonFiles.get(`${packId(n)}/deck.json`)));
  deckChoice = n; difficulty = diff; store.set('difficulty', diff);
  titleSel = 0;
  if (resume && !hb.restore(resume)) console.warn('save did not load');
  // a fresh start of the waiting deck takes it off the title's Continue
  if (!resume && campaign.next === n) { campaign = loadCampaign(); campaign.next = null; saveCampaign(campaign); }
  keys.clear(); tapped.clear(); menuEdges.length = 0;
  page = null; menu = null; mode = 'play'; showPanel(null); clearHUD();
  faceCache.clear(); deathT = 0;
  if (scheme === 'touch') { tcv.classList.add('live'); try { document.documentElement.requestFullscreen?.({ navigationUI: 'hide' })?.catch(() => {}); } catch {} }
  else lockPointer();
}
function closeGame() {
  audio.pause(false); audio.stop('voice'); audio.stop('log'); audio.quiet?.();
  info = null; last = null; menu = null;
  releaseInput(); clearHUD();
}

// ---- the centered menus over the game: pause, DEPART, death, the clear (MenuPanel)
function openMenu(kind, title, bodyHTML, items, back, tint = '#04060ad1') {
  releaseInput();
  page = null; mode = 'menu'; showPanel('#menu');
  $('#menu').style.background = tint;
  $('#menuTitle').textContent = title; $('#menuTitle').style.color = kind === 'depart' ? 'var(--amber)' : 'var(--ink)';
  $('#menuBody').innerHTML = bodyHTML;
  menu = { kind, sel: 0, items, back };
  menuEdges.length = 0;
  refreshMenu();
}
function refreshMenu() {
  if (!menu) return;
  const el = $('#menuItems'); el.innerHTML = '';
  menu.items.forEach((it, i) => {
    const d = document.createElement('div');
    d.className = 'item' + (i === menu.sel ? ' sel' : ''); d.textContent = it.label.toUpperCase();
    d.addEventListener('pointerdown', (e) => { e.preventDefault(); audio.unlock(); menu.sel = i; audio.tick(); it.act(); refreshMenu(); });
    el.appendChild(d);
  });
}
function menuInput() {
  if (!menu) return;
  if (!menuEdges.length) return;
  for (const e of menuEdges.splice(0)) {
    const it = menu.items[menu.sel], n = menu.items.length;
    if (e === 'up') { menu.sel = (menu.sel - 1 + n) % n; audio.tick(); }
    else if (e === 'down') { menu.sel = (menu.sel + 1) % n; audio.tick(); }
    else if (e === 'confirm') { audio.tick(); it.act(); }
    else if (e === 'back' && menu.back) { audio.tick(); menu.back(); }
    if (!menu) return;
  }
  refreshMenu();
}
function closeMenu() {
  menu = null; page = null; mode = 'play'; showPanel(null); audio.pause(false);
  if (scheme === 'touch') tcv.classList.add('live'); else lockPointer();
}
function savedHere() { return info ? saveFor(packId(deckChoice), info.difficulty) : null; }
/// What a save holds besides the engine's snapshot: enough to label it in the slot lists.
function snapshotSave(s) { return { difficulty: info.difficulty, zone: s.zone || '', hp: Math.ceil(s.player?.hp ?? 0), time: s.playTime ?? 0, at: Date.now(), data: b64(hb.snapshot()) }; }
function quitToTitle() { closeGame(); openTitle(); }

function openPause(selLabel = 'Resume') {
  audio.pause(true);
  const s = savedHere(), canSave = !!last?.canSave;
  const items = [
    { label: 'Resume', act: closeMenu },
    ...(canSave ? [{ label: 'Save Game', act: () => openSlots('save') }] : []),
    ...(s ? [{ label: 'Load Game', act: () => openSlots('load') }] : []),
    { label: 'Achievements', act: () => openAchievements(() => openPause('Achievements'), true) },
    { label: 'Logs', act: () => openLogs(deckChoice, () => openPause('Logs'), true) },
    { label: 'Controls', act: () => openControls(() => openPause('Controls')) },
    { label: 'Settings', act: () => openSettings(() => openPause('Settings'), true) },
    { label: 'Console', act: openConsole },
    { label: 'Restart Deck', act: () => { audio.pause(false); startDeck(deckChoice, info.difficulty, null, currentCarry); } },
    { label: 'Quit to Title', act: quitToTitle },
  ];
  openMenu('pause', 'PAUSED', `<div class="sub">Objective: ${esc(last?.hud.objective || '')}</div>`, items, closeMenu);
  menu.sel = Math.max(0, items.findIndex((it) => it.label === selLabel)); refreshMenu();
}

// ---- Save Game and Load Game: the autosave, the one before it, and three slots (Apple: SaveSlots)
function slotLine(label, sv) {
  if (!sv) return `${label} · EMPTY`;
  const where = sv.zone ? sv.zone.toUpperCase() : 'DECK ' + pad2(deckChoice);
  const other = sv.difficulty !== info.difficulty ? ` · ${(diffNames()[sv.difficulty] || '').toUpperCase()}` : '';
  return `${label} · ${where} · ${clock(sv.time || 0)}${sv.hp ? ' · ' + sv.hp + ' HP' : ''}${other}`;
}
function openSlots(mode, sel = null) {
  const pack = packId(deckChoice), all = savesFor(pack);
  const back = () => (mode === 'dead' ? openDead() : openPause(mode === 'save' ? 'Save Game' : 'Load Game'));
  const rows = (mode === 'save' ? all.filter((x) => x.suffix.match(/^-\d$/)) : all.filter((x) => x.save && x.save.difficulty === info.difficulty))
    .map((x) => ({ label: slotLine(x.label, x.save), act: () => {
      if (mode === 'save') {
        if (x.save && menu.confirm !== x.suffix) { menu.confirm = x.suffix; menu.items[menu.sel].label = slotLine(x.label, x.save) + ' · OVERWRITE?'; refreshMenu(); return; }
        store.set('save-' + pack + x.suffix, snapshotSave(last));
        audio.pause(false); audio.sfx?.('save', 0, 1); closeMenu();
      } else { audio.pause(false); startDeck(deckChoice, x.save.difficulty, unb64(x.save.data)); }
    } }));
  rows.push({ label: 'Back', act: back });
  openMenu('slots', mode === 'save' ? 'SAVE GAME' : 'LOAD GAME',
    `<div class="sub">${mode === 'save' ? 'Pick a slot. The autosave keeps going on its own.' : 'Pick a save to go back to.'}</div>`, rows, back,
    mode === 'dead' ? '#d0142fd1' : '#04060ad1');
  if (sel != null) { menu.sel = sel; refreshMenu(); }
}

function openDepart(d) {
  const rows = [['KILLS', d.kills, d.killTotal], ['SECRETS', d.secrets, d.secretTotal], ['AUDIO LOGS', d.logs, d.logTotal], ['ASSETS TAGGED', d.assets, d.assetTotal]]
    .concat(d.sampleTotal > 0 ? [['SAMPLES', d.samples, d.sampleTotal]] : []);
  const done = d.percent >= 100;
  const body = `<div class="sub">${done ? `Depart Deck ${pad2(d.deck)}?` : 'Outstanding items stay on the ship.'}</div>
    <div class="grid" style="margin:calc(var(--h)*.02) auto">${rows.map(([n, a, b]) => `<div style="color:var(--steel)">${n}</div><div class="n" style="color:${a >= b ? 'var(--rig)' : 'var(--blood)'}">${a} / ${b}</div>`).join('')}</div>
    <div style="font-size:calc(var(--h)*.026);color:var(--steel)">TIME ${clock(d.time)}</div>
    <div class="title" style="font-size:calc(var(--h)*.07);color:var(--amber)">${d.percent}% COMPLETE</div>`;
  const stay = () => { hb.stay(); closeMenu(); };
  openMenu('depart', done ? 'ACCOUNT CLOSED IN FULL' : `DEPART DECK ${pad2(d.deck)}?`, body,
    [{ label: 'Stay', act: stay }, { label: 'Depart', act: () => { hb.depart(); closeMenu(); } }], stay, '#04060ad6');
}

function openDead() {
  const s = savedHere(), many = savesFor(packId(deckChoice)).filter((x) => x.save && x.save.difficulty === info.difficulty).length > 1;
  openMenu('dead', 'REPOSSESSED', `<div class="sub">Gorgon Consolidated thanks you for your service. Your estate has been invoiced.</div>`, [
    ...(s ? [{ label: 'Load Last Save', act: () => startDeck(deckChoice, s.difficulty, unb64(s.data)) }] : []),
    ...(many ? [{ label: 'Load Game', act: () => openSlots('dead') }] : []),
    { label: 'Restart Deck', act: () => startDeck(deckChoice, info.difficulty, null, currentCarry) },
    { label: 'Quit to Title', act: quitToTitle },
  ], null, '#d0142fd1');
}

/// The clear: the campaign moves on (the next deck waits on the title's Continue, with what Buck carries out),
/// the record is kept unless cheats were used, the mid-deck save goes, and the next deck's account number shows.
function openWon(r, audited) {
  const n = deckChoice, diff = info.difficulty, out = hb.loadout(), next = n + 1;
  clearSaves(packId(n));
  campaign = loadCampaign();
  if (!campaign.cleared.includes(n)) { campaign.cleared.push(n); campaign.cleared.sort((a, b) => a - b); }
  if (audited) campaign.audited[n] = true; else delete campaign.audited[n];
  campaign.next = next; campaign.nextDifficulty = diff;
  saveCampaign(campaign);
  store.set('carry-' + packId(next), out);
  if (!audited) recordClear(n, diff, r.percent, r.time);
  const code = hb.code(next);
  const lines = [info.outroBody, `${r.percent}% COMPLETE · ${r.rank}`,
    `KILLS ${r.kills}/${r.killTotal}   SECRETS ${r.secrets}/${r.secretTotal}   LOGS ${r.logs}/${r.logTotal}   ASSETS ${r.assets}/${r.assetTotal}` + (r.sampleTotal > 0 ? `   SAMPLES ${r.samples}/${r.sampleTotal}` : ''),
    `${r.limbs != null ? `LIMBS SEVERED ${r.limbs}   ` : ''}TIME ${clock(r.time)}`]
    .concat(audited ? ['AUDITED: CHEATS WERE USED, SO NO RECORD WAS KEPT'] : []);
  const codeHTML = code ? `<div class="sub" style="color:var(--term)">ACCOUNT NUMBER FOR DECK ${pad2(next)}: <span style="color:var(--ink);letter-spacing:.08em">${esc(code)}</span></div>` : '';
  openMenu('won', info.outroHeading, lines.map((l) => `<div class="sub">${esc(l)}</div>`).join('') + codeHTML, [
    ...(decks[next] ? [{ label: 'Next Deck', act: () => startDeck(next, diff, null, out) }] : []),
    { label: 'Back to Title', act: quitToTitle },
  ], null);
}

// ---- Pause > Console (ConsolePanel): one command line and its scrollback
const conLines = [];
function openConsole() {
  releaseInput();
  menu = null; page = null; mode = 'console'; showPanel('#console');
  drawConsole();
  setTimeout(() => $('#conIn').focus(), 30);
}
function drawConsole() {
  const el = $('#conLines');
  el.innerHTML = conLines.map((l) => `<div${l.startsWith('> ') ? ' class="cmd"' : ''}>${esc(l)}</div>`).join('');
  el.scrollTop = el.scrollHeight;
}
function closeConsole(resume = false) {
  $('#conIn').blur();
  if (resume) closeMenu(); else openPause('Console');
}
function runConsole() {
  const line = $('#conIn').value.trim(); $('#conIn').value = '';
  if (!line) return;
  conLines.push('> ' + line);
  const r = hb.console(line);
  if (r.clear) conLines.length = 0;
  conLines.push(...(r.lines || []));
  if (conLines.length > 200) conLines.splice(0, conLines.length - 200);
  drawConsole();
  // achievements the command fired (Irregularities Noted) are kept now
  store.set('achievements', b64(hb.achievements()));
  if (r.warp && decks[r.warp]) { $('#conIn').blur(); audio.pause(false); startDeck(r.warp, info.difficulty, null, hb.loadout()); return; }
  if (r.close) closeConsole(true);
}
$('#conRun').addEventListener('click', runConsole);
$('#conClose').addEventListener('click', () => closeConsole());
$('#conIn').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') { e.preventDefault(); runConsole(); }
  else if (e.key === 'Escape') { e.preventDefault(); closeConsole(); }
});

// Buck's portrait from the engine's 16x16 grid (the status bar draws its own, cached; the trailer uses this)
function drawFace(g, x, y, size, hp, mood, look) {
  const fk = `${Math.round(hp)}|${mood}|${look}`;
  if (!faceCache.has(fk)) { if (faceCache.size > 300) faceCache.clear(); faceCache.set(fk, hb.face(hp, mood, look)); }
  const k = size / 16;
  for (const [cx, cy, cw, ch, col] of faceCache.get(fk)) { g.fillStyle = col; g.fillRect(x + cx * k, y + cy * k, cw * k, ch * k); }
}
// ---------------------------------------------------------------- HUD (matches Apps/Shared/HUDView.swift)
const C = { void: '#04060a', steel: '#8b98a5', ink: '#e8edf1', rig: '#3fe0c5', amber: '#ffb627', blood: '#d0142f', term: '#6dff9a', cyan: '#5ff6ff' };
const WEAPONS = ['CUTTER', 'BOOMSTICK', 'RIVET DRIVER', 'CHARGES', 'PURGE TORCH', 'THE GROOVY', 'REPO HOOK',
  'CRYO LANCE', 'ARC WELDER', 'MINING LASER', 'FORECLOSURE'], AMMO = ['cells', 'shells', 'rivets', 'bombs', 'fuel', 'mix', ''];
// engine 1.10: Deck 07 takes Buck's weapons (UNARMED), and the Repo Hook has no ammo count;
// engine 1.12: the engine names the ammo of the weapons of Decks 05 to 10 (`ammoKey`, '' for none)
const weaponName = (p) => p.weapons.some(Boolean) ? (WEAPONS[p.wpn] ?? '') : 'UNARMED';
const ammoOf = (p) => p.ammoKey ?? AMMO[p.wpn] ?? '';
const ammoCount = (p) => !p.weapons.some(Boolean) || !ammoOf(p) ? '' : String(p.ammo[ammoOf(p)] ?? 0);
// engine 1.12: a subtitle's speaker color (matches StatusBar.speakerColor in Apps/Shared/HUDView.swift)
const speakerColor = (n) => n === 'MOSS' ? '#ff9a3c' : n === 'DISPATCH' ? '#8fd8ff' : n === 'BUCK' ? C.amber : n === 'RHEE' ? '#7fe0b0' : '#d8a0ff';
let last = null;
const face = { mood: 0, look: 0, t: 0 };
const faceCache = new Map();

function font(u, kind = 'p') {
  const px = Math.max(kind === 't' ? 10 : 8, u * BH / 100) * DPR;
  return kind === 't' ? `${px}px VT323` : kind === 'd' ? `bold ${px}px Teko` : `${px}px Silkscreen`;
}
function wrap(text, maxW) {
  const out = [];
  for (const para of String(text).split('\n')) {
    let line = '';
    for (const w of para.split(' ')) {
      const t = line ? line + ' ' + w : w;
      if (hg.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t;
    }
    out.push(line);
  }
  return out;
}
function rect(x, y, w, h, c) { hg.fillStyle = c; hg.fillRect(x, y, w, h); }
function text(t, x, y, c, align = 'left', base = 'top') { hg.fillStyle = c; hg.textAlign = align; hg.textBaseline = base; hg.fillText(t, x, y); }
function alpha(a, fn) { hg.save(); hg.globalAlpha = Math.max(0, Math.min(1, a)); fn(); hg.restore(); }

// a box of wrapped text, placed by an anchor; returns its rect
function textBox({ lines, fontSpec, color, x, y, maxW, padX, padY, bg, bar, barSide = 'left', anchor = 'tl', lineGap = 1.15, align = 'left', prefix }) {
  hg.font = fontSpec;
  // the label (OBJECTIVE:, BUCK:) wraps with the text, so the first line never runs past the box
  const ls = wrap((prefix ? prefix.text : '') + lines, maxW - padX * 2);
  if (prefix) ls[0] = ls[0].slice(prefix.text.length);
  const lh = parseFloat(fontSpec.match(/([\d.]+)px/)[1]) * lineGap;
  const pw0 = prefix ? hg.measureText(prefix.text).width : 0;
  const w = Math.min(maxW, Math.max(...ls.map((l, i) => hg.measureText(l).width + (i === 0 ? pw0 : 0))) + padX * 2);
  const h = ls.length * lh + padY * 2;
  let bx = anchor.includes('r') ? x - w : anchor.includes('c') ? x - w / 2 : x;
  let by = anchor.includes('b') ? y - h : y;
  if (bg) rect(bx, by, w, h, bg);
  if (bar) rect(barSide === 'left' ? bx : bx + w - 3 * DPR, by, 3 * DPR, h, bar);
  ls.forEach((l, i) => {
    let tx = align === 'center' ? bx + w / 2 : bx + padX, ty = by + padY + i * lh;
    if (prefix && i === 0) {
      const pw = hg.measureText(prefix.text).width;
      if (align === 'center') { const lw = pw + hg.measureText(l).width; tx = bx + (w - lw) / 2; text(prefix.text, tx, ty, prefix.color); text(l, tx + pw, ty, color); return; }
      text(prefix.text, tx, ty, prefix.color); text(l, tx + pw, ty, color); return;
    }
    text(l, tx, ty, color, align === 'center' ? 'center' : 'left');
  });
  return { x: bx, y: by, w, h };
}

function drawHUD(s, dt) {
  const w = hudCv.width, h = hudCv.height, u = h / 180, hud = s.hud, p = s.player;
  hg.clearRect(0, 0, w, h);
  if (!s.hud) return;
  const cx = w / 2, cy = h / 2, playing = mode === 'play';
  const touch = scheme === 'touch', bars = touch && T.bars;
  // combat layer: crosshair, damage numbers, hurt tint, pickup flash, low-HP vignette
  if (!p.dead && playing && !hud.cutOn) {
    const c = hud.hit > 0 ? 'rgb(255,48,71)' : 'rgba(95,245,255,.9)';
    const px = (x, y, a, b) => rect(cx + x * u, cy + y * u, a * u, b * u, c);
    if (p.wpn === 0) { px(-10, 0, 6, 1); px(5, 0, 6, 1); px(0, -3, 1, 2); px(0, 2, 1, 2); }
    else if (p.wpn === 1) for (const [a, b] of [[-5, 0], [5, 0], [0, -5], [0, 5], [-4, -3], [4, -3], [-4, 3], [4, 3]]) px(a, b, 1, 1);
    else if (p.wpn === 2) { px(-4, 0, 3, 1); px(2, 0, 3, 1); px(0, -4, 1, 3); px(0, 2, 1, 3); }
    else px(-1, -1, 3, 3);
    if (settings.dot) { rect(cx - u, cy - u, 3 * u, 3 * u, 'rgba(0,0,0,.8)'); rect(cx, cy, u, u, '#fff'); }   // Settings: a fixed point to rest your eyes on
  }
  // newest lowest, each older one a line above it (they used to overlap)
  hud.pops.forEach((pop, k) => { const row = hud.pops.length - 1 - k; hg.font = `${8 * u}px Silkscreen`; text(pop.text, cx, cy + (-12 - row * 10 - (1 - pop.life) * 14) * u, pop.color, 'center'); });
  if (hud.hurt > 0) {
    rect(0, 0, w, h, `rgba(170,0,18,${hud.hurt * (settings.flashing ? 0.18 : 0.45)})`);
    const a = hud.hurtDir - Math.PI / 2;
    hg.strokeStyle = `rgba(255,41,61,${Math.min(1, hud.hurt)})`; hg.lineWidth = 3 * u;
    hg.beginPath(); hg.arc(cx, cy, 34 * u, a - 0.45, a + 0.45); hg.stroke();
  }
  if (hud.pickFlash > 0) rect(0, 0, w, h, `rgba(255,182,39,${hud.pickFlash * (settings.flashing ? 0.12 : 0.35)})`);
  if (p.hp < 30 && !p.dead) {
    const pulse = 0.25 + 0.2 * Math.sin(s.clock * 6);
    const g = hg.createRadialGradient(cx, cy, 54 * u, cx, cy, 224 * u);
    g.addColorStop(0, 'rgba(120,0,10,0)'); g.addColorStop(1, `rgba(120,0,10,${pulse})`);
    hg.fillStyle = g; hg.fillRect(0, 0, w, h);
  }

  // messages, top left
  hg.font = font(2.6);
  const mx = touch ? w * 6 / 320 : w * 0.05, my = touch ? h * 26 / 180 : h * 0.06;
  hud.messages.forEach((m, i) => alpha(m.life * 2, () => { text(m.text, mx + 2 * DPR, my + i * h * 0.035 + 2 * DPR, '#000'); text(m.text, mx, my + i * h * 0.035, C.ink); }));

  if (hud.bannerT > 0) alpha(Math.min(hud.bannerT * 1.5, (3.2 - hud.bannerT) * 4), () => {
    hg.font = font(2); text(`DECK ${pad2(info.deck)}`, cx, h * 0.3, C.steel, 'center');
    hg.font = font(3.6); text(hud.banner, cx, h * 0.3 + h * 0.03, C.ink, 'center');
  });
  if (hud.objectiveT > 0 && hud.objective && !hud.mapOn) alpha(hud.objectiveT, () => textBox({
    lines: hud.objective.toUpperCase(), prefix: { text: 'OBJECTIVE: ', color: C.amber }, fontSpec: font(2.2), color: C.ink,
    x: bars ? cx : w - w * 0.04, y: touch && !bars ? h * 0.36 : h * 0.04, maxW: w * 0.38, padX: h * 0.015, padY: h * 0.01,   // touch: below the keys and boots (Dec 6)
    bg: 'rgba(0,0,0,.62)', bar: C.amber, anchor: bars ? 'tc' : 'tr' }));
  if (hud.roomTagT > 0 && hud.bannerT <= 0 && hud.objectiveT <= 0) alpha(hud.roomTagT * 2, () => textBox({
    lines: hud.roomTag, fontSpec: font(2.4), color: C.ink, x: touch ? w * 6 / 320 : w - w * 0.05, y: touch ? h - h * 0.025 : h * 0.06,
    maxW: w * 0.5, padX: h * 0.015, padY: h * 0.006, bg: 'rgba(4,6,10,.7)', bar: C.rig, barSide: 'right', anchor: touch ? 'bl' : 'tr' }));
  if (hud.logOpen) {
    const shown = hud.logText.slice(0, Math.floor(hud.logT * 42));
    hg.font = font(3.6, 't');
    const bw = w * (touch ? 0.4 : 0.42), pad = h * 0.025, inner = bw - pad * 2;
    let ls = wrap(shown, inner);
    const lh = 3.6 * h / 100 * 1.1;
    // Touch: upper left, under the pickup messages, clear of the buttons on the right (Casey, Dec 5). A long log
    // stops short of the move stick and scrolls, always showing the lines being read.
    const top = h * 26 / 180 + Math.max(1, hud.messages.length) * h * 0.035 + h * 0.01;
    if (touch) { const fit = Math.max(3, Math.floor((h * 0.62 - top - pad * 2 - h * 0.034 - lh * 0.25) / lh)); if (ls.length > fit) ls = ls.slice(ls.length - fit); }
    const bh = pad * 2 + h * 0.034 + Math.max(1, ls.length) * lh + lh * 0.25;
    const bx = touch ? w * 6 / 320 : w - w * 0.05 - bw, by = touch ? top : cy - bh / 2;
    rect(bx, by, bw, bh, 'rgba(0,0,0,.78)'); hg.strokeStyle = 'rgba(109,255,154,.4)'; hg.lineWidth = DPR; hg.strokeRect(bx, by, bw, bh);
    hg.font = font(2.2); text(hud.logHeader, bx + pad, by + pad, C.term);
    hg.font = font(3.6, 't'); ls.forEach((l, i) => text(l, bx + pad, by + pad + h * 0.034 + i * lh, C.ink));
  }
  if (hud.hintT > 0 && !hud.mapOn) alpha(hud.hintT * 2, () => textBox({
    lines: hud.hint, fontSpec: font(2.6), color: C.cyan, x: cx, y: h * 0.56, maxW: w * 0.6, padX: h * 0.02, padY: h * 0.012, bg: 'rgba(0,0,0,.7)', bar: C.cyan, anchor: 'tc', align: 'center' }));
  if (hud.breath < 1) {
    const bw = h * 0.3, y = touch ? h * 0.12 : h * 0.045;
    hg.font = font(1.8); const tw = hg.measureText('AIR ').width;
    const x0 = cx - (tw + bw) / 2;
    text('AIR', x0, y, C.steel); rect(x0 + tw, y, bw, h * 0.02, 'rgba(0,0,0,.7)'); rect(x0 + tw, y, bw * hud.breath, h * 0.02, hud.breath > 0.3 ? C.cyan : C.blood);
  }
  if (hud.bossName) {
    const bw = w * 0.5, y = h - (touch ? h * 0.08 : h * 0.19) - h * 0.014;
    hg.font = font(2); text(hud.bossName, cx, y - h * 0.006, C.blood, 'center', 'bottom');
    rect(cx - bw / 2, y, bw, h * 0.014, 'rgba(0,0,0,.75)'); rect(cx - bw / 2, y, bw * hud.bossHealth, h * 0.014, C.blood);
  }
  if (hud.subtitleT > 0) {
    const sc = speakerColor(hud.speaker);
    textBox({ lines: hud.subtitle, prefix: { text: hud.speaker + ': ', color: sc }, fontSpec: font(2.8), color: C.ink, x: cx, y: h - h * 0.16,
      maxW: w * 0.8, padX: h * 0.02, padY: h * 0.01, bg: 'rgba(0,0,0,.6)', anchor: 'bc', align: 'center' });
  }
  if (!hud.cutOn) (touch ? drawTouchStatus : drawStatus)(s, w, h, u, dt);
  if (hud.sceneOn) drawScene(hud, w, h);
  if (hud.cutOn) drawCut(hud, w, h);
  if (hud.mapOn && playing) drawAutomap(w, h);
  if (hud.toastT > 0) {
    const a = Math.min(hud.toastT * 2, (4 - hud.toastT) * 5), off = -h * 0.04 * Math.max(0, 1 - (4 - hud.toastT) * 5);
    alpha(a, () => drawToast(hud, cx, (touch ? (bars ? h * 0.14 : h * 0.53) : h * 0.04) + off, h));
  }
}

function drawStatus(s, w, h, u, dt) {
  const p = s.player, bh = 21 * u, y0 = h - bh;
  rect(0, y0, w, bh, 'rgba(10,12,15,.9)'); rect(0, y0, w, Math.max(1, u), 'rgb(56,66,77)');
  const hc = p.hp > 60 ? C.rig : p.hp > 30 ? C.amber : C.blood, pips = Math.ceil(p.hp / 10), mid = y0 + bh / 2;
  hg.font = `${8.9 * u}px Silkscreen`; text(String(Math.ceil(p.hp)), 8 * u, mid, hc, 'left', 'middle');
  const ax = 8 * u + 32 * u + 8 * u;
  hg.font = `${4.4 * u}px Silkscreen`; text(`ARMOR ${Math.floor(p.armor)}`, ax, mid - 1 * u, C.steel, 'left', 'bottom');
  for (let i = 0; i < 10; i++) rect(ax + i * 5 * u, mid + 1 * u, 4 * u, 4 * u, i < pips ? hc : 'rgb(31,38,46)');
  hg.font = `${8.9 * u}px Silkscreen`; text(ammoCount(p), w - 8 * u, mid, C.amber, 'right', 'middle');
  const rx = w - 8 * u - 32 * u - 8 * u;
  hg.font = `${4.4 * u}px Silkscreen`;
  text(weaponName(p), rx, p.weapons[3] && p.wpn !== 3 ? mid - 1 * u : mid, C.steel, 'right', p.weapons[3] && p.wpn !== 3 ? 'bottom' : 'middle');
  if (p.weapons[3] && p.wpn !== 3) text(`CHG ${p.ammo.bombs ?? 0}`, rx, mid + 1 * u, C.steel, 'right', 'top');
  // Buck's face, at true center, with keys and boots to its right
  face.t -= dt;
  if (face.t <= 0) { face.t = 1.2 + Math.random() * 2; face.look = [-1, 0, 0, 1][Math.floor(Math.random() * 4)]; }
  face.mood = s.hud.hurt > 0.3 ? 2 : s.hud.hit > 0 ? 1 : 0;
  const fs = 24 * u, fx = w / 2 - fs / 2 - 2 * u, fy = mid - 6 * u - fs / 2 - 2 * u;
  rect(fx, fy, fs + 4 * u, fs + 4 * u, 'rgb(10,12,15)'); hg.strokeStyle = 'rgb(56,66,77)'; hg.lineWidth = Math.max(1, u); hg.strokeRect(fx, fy, fs + 4 * u, fs + 4 * u);
  const fk = `${Math.round(p.hp)}|${face.mood}|${face.look}`;
  if (!faceCache.has(fk)) { if (faceCache.size > 300) faceCache.clear(); faceCache.set(fk, hb.face(p.hp, face.mood, face.look)); }
  const k = fs / 16;
  for (const [x, y, cw, ch, col] of faceCache.get(fk)) rect(fx + 2 * u + x * k, fy + 2 * u + y * k, cw * k, ch * k, col);
  let kx = fx + fs + 4 * u + 6 * u;
  for (const [id, col] of Object.entries(info.keyColors)) {
    const has = s.keys.includes(id);
    if (has) rect(kx, mid - 2 * u - 6 * u, 6 * u, 4 * u, col); else { hg.strokeStyle = 'rgba(139,152,165,.4)'; hg.lineWidth = DPR; hg.strokeRect(kx, mid - 2 * u - 6 * u, 6 * u, 4 * u); }
    kx += 8 * u;
  }
  if (p.boots) { rect(kx, mid - 9 * u, 6 * u, 5 * u, '#5a4632'); rect(kx, mid - 5 * u, 11 * u, 2 * u, '#3a2a1c'); }
}

// the automap: draw commands from the engine (hb_automap), in 320x180 frame units
function drawAutomap(w, h) {
  const m = hb.automap(scheme), s = Math.min(w / 320, h / 180);
  const fills = m.pal.map((c) => { const [hex, a] = c.split('@'); if (a == null) return hex; const v = parseInt(hex.slice(1), 16); return `rgba(${v >> 16},${(v >> 8) & 255},${v & 255},${a})`; });
  const b = m.b;
  for (let i = 0; i < b.length; i += 5) { hg.fillStyle = fills[b[i + 4]]; hg.fillRect(b[i] / 10 * s, b[i + 1] / 10 * s, b[i + 2] / 10 * s, b[i + 3] / 10 * s); }
  if (m.r.length > 2) {
    hg.save(); hg.strokeStyle = 'rgba(95,245,255,.9)'; hg.lineWidth = 1.5 * s; hg.setLineDash([3 * s, 2 * s]);
    hg.beginPath(); hg.moveTo(m.r[0] * s, m.r[1] * s); for (let i = 2; i < m.r.length; i += 2) hg.lineTo(m.r[i] * s, m.r[i + 1] * s); hg.stroke(); hg.restore();
    const ex = m.r[m.r.length - 2], ey = m.r[m.r.length - 1]; rect((ex - 2) * s, (ey - 2) * s, 4 * s, 4 * s, m.re);
  }
  const [ax, ay, a] = m.a;
  hg.fillStyle = C.amber; hg.beginPath();
  hg.moveTo((ax + Math.cos(a) * 5) * s, (ay + Math.sin(a) * 5) * s);
  hg.lineTo((ax + Math.cos(a + 2.5) * 3.5) * s, (ay + Math.sin(a + 2.5) * 3.5) * s);
  hg.lineTo((ax + Math.cos(a - 2.5) * 3.5) * s, (ay + Math.sin(a - 2.5) * 3.5) * s);
  hg.closePath(); hg.fill();
  hg.font = `${8 * s}px Silkscreen`;
  for (const [t, x, y, c, an] of m.l) text(t, x * s, y * s, c, an === 'tr' ? 'right' : an === 'c' ? 'center' : 'left', an === 'c' ? 'middle' : 'top');
}

// touch mode: health and armor top left, ammo, weapon and keys top right, no bottom bar (TouchStatus)
function drawTouchStatus(s, w, h) {
  const p = s.player, k = h / 180, RW = w / k;
  const t = (str, x, y, c, px, align = 'left') => { hg.font = `${px * k}px Silkscreen`; text(str, (x + 1) * k, (y + 1) * k, 'rgba(0,0,0,.8)', align); text(str, x * k, y * k, c, align); };
  const hc = p.hp > 60 ? C.rig : p.hp > 30 ? C.amber : C.blood, pips = Math.ceil(p.hp / 10);
  t(String(Math.ceil(p.hp)), 8, 6, hc, 16);
  t(`ARM ${Math.floor(p.armor)}`, 50, 6, C.steel, 8);
  for (let i = 0; i < 10; i++) rect((50 + i * 4) * k, 16 * k, 3 * k, 3 * k, i < pips ? hc : 'rgb(31,38,46)');
  t(ammoCount(p), RW - 8, 20, C.amber, 16, 'right');
  t(weaponName(p), RW - 8, 36, C.steel, 8, 'right');
  if (p.weapons[3] && p.wpn !== 3) t(`CHG ${p.ammo.bombs ?? 0}`, RW - 8, 44, C.steel, 8, 'right');
  let kx = RW - 40;
  for (const [id, col] of Object.entries(info.keyColors)) {
    if (s.keys.includes(id)) rect(kx * k, 55 * k, 6 * k, 4 * k, col);
    else { hg.strokeStyle = 'rgba(139,152,165,.4)'; hg.lineWidth = DPR; hg.strokeRect(kx * k, 55 * k, 6 * k, 4 * k); }
    kx += 8;
  }
  if (p.boots) { const bx = (RW - 52) * k, by = 54 * k; rect(bx, by, 6 * k, 5 * k, '#5a4632'); rect(bx, by + 4 * k, 11 * k, 2 * k, '#3a2a1c'); }
}

function drawScene(hud, w, h) {
  const s = Math.min(w / 320, h / 180), r = (x, y, a, b, c) => rect(x * s, y * s, a * s, b * s, c);
  const RW = 320, RH = 180, hx = RW / 2 + hud.sceneBootX * RW;
  const y = hud.sceneBootDown ? RH * 0.55 : RH * (1.05 - hud.sceneBoot * 0.55), x = hx - RW * 0.11;
  if (hud.sceneBoot > 0 || hud.sceneBootDown) {
    r(x, y, RW * 0.22, RH * 0.5, 'rgb(41,31,23)'); r(x - RW * 0.02, y + RH * 0.22, RW * 0.28, RH * 0.12, 'rgb(59,41,31)');
    r(x - RW * 0.02, y + RH * 0.32, RW * 0.28, RH * 0.04, 'rgb(138,150,161)'); r(x + RW * 0.02, y + RH * 0.05, RW * 0.16, 3, '#c9a227');
  }
  if (hud.stamp) {
    const k = Math.min(1, hud.stampT * 6), sc = 1 + (1 - k) * 1.5;
    hg.save(); hg.translate(RW / 2 * s, RH * 0.42 * s); hg.rotate(-0.18); hg.scale(sc, sc); hg.globalAlpha = Math.min(1, k * 1.2);
    // the box fits the words (Casey, Dec 15: ACCOUNT REMAINS OPEN ran far past it); long words get a smaller size so the stamp stays on screen
    hg.font = `${16 * s}px Silkscreen`; let tw = hg.measureText(hud.stamp).width / s, fs = 16;
    if (tw > 200) { fs = 16 * 200 / tw; tw = 200; hg.font = `${fs * s}px Silkscreen`; }
    const bw = Math.max(140, tw + 22), bh = Math.max(22, fs + 12);
    hg.strokeStyle = '#d0142f'; hg.lineWidth = 3 * s; hg.strokeRect(-bw / 2 * s, -bh / 2 * s, bw * s, bh * s);
    text(hud.stamp, 0, 0, '#d0142f', 'center', 'middle'); hg.restore();
  }
  r(0, 0, RW, RH * 0.08, '#000'); r(0, RH * 0.92, RW, RH * 0.08, '#000');
}

function drawCut(hud, w, h) {
  if (hud.cutBlack) rect(0, 0, w, h, '#000');
  if (hud.cutCard) {
    const shown = hud.cutCard.slice(0, Math.floor(hud.cutCardT * 42));
    hg.font = font(2.8);
    const maxW = w * 0.7, pad = h * 0.03, ls = wrap(shown || ' ', maxW - pad * 2), lh = 2.8 * h / 100 * 1.25;
    const full = wrap(hud.cutCard, maxW - pad * 2);   // size the card for the whole text so it doesn't grow while typing
    const bw = Math.max(...full.map((l) => hg.measureText(l).width)) + pad * 2;
    const head = hud.cutSpeaker ? h * 0.034 : 0, bh = pad * 2 + head + full.length * lh;
    // a stamp takes the middle of the picture: the card slides down out from under it (Casey, Dec 30)
    const down = hud.stamp ? Math.min(1, hud.stampT * 6) : 0;
    const bx = w / 2 - bw / 2, by = h * (0.5 + 0.24 * down) - bh / 2;
    if (!hud.cutBlack) rect(bx, by, bw, bh, 'rgba(0,0,0,.7)');
    if (hud.cutSpeaker) { hg.font = font(2.2); text(hud.cutSpeaker, bx + pad, by + pad, C.amber); }
    hg.font = font(2.8); ls.forEach((l, i) => text(l, bx + pad, by + pad + head + i * lh, C.ink));
  }
  rect(0, 0, w, h * 0.08, '#000'); rect(0, h - h * 0.08, w, h * 0.08, '#000');
}

function drawToast(hud, cx, top, h) {
  const pad = h * 0.025;
  hg.font = font(3); const tw = hg.measureText(hud.toastTitle).width;
  hg.font = font(3, 't'); const xw = hud.toast ? hg.measureText(hud.toast).width : 0;
  hg.font = font(3.2); const pw = hg.measureText('PAID').width + h * 0.024;
  const inner = Math.max(tw, xw, h * 0.2), bw = pad * 2 + pw + h * 0.02 + inner, bh = h * 0.03 + h * 0.018 + h * 0.006 + (hud.toast ? h * 0.035 : 0) + h * 0.03;
  const bx = cx - bw / 2;
  rect(bx, top, bw, bh, 'rgba(18,15,13,.92)'); hg.strokeStyle = 'rgba(255,182,39,.6)'; hg.lineWidth = DPR; hg.strokeRect(bx, top, bw, bh);
  hg.save(); hg.translate(bx + pad + pw / 2, top + bh / 2); hg.rotate(-8 * Math.PI / 180);
  hg.font = font(3.2); text('PAID', 0, 0, C.blood, 'center', 'middle');
  hg.strokeStyle = C.blood; hg.lineWidth = Math.max(2, h * 0.004); hg.strokeRect(-pw / 2, -h * 0.025, pw, h * 0.05); hg.restore();
  const tx = bx + pad + pw + h * 0.02; let ty = top + h * 0.015;
  hg.font = font(1.8); text('LINE ITEM SETTLED', tx, ty, C.steel); ty += h * 0.024;
  hg.font = font(3); text(hud.toastTitle, tx, ty, C.ink); ty += h * 0.036;
  if (hud.toast) { hg.font = font(3, 't'); text(hud.toast, tx, ty, C.amber); }
}


// ---------------------------------------------------------------- loop
let prevT = 0, deathT = 0, blank = false;
function frame(t) {
  requestAnimationFrame(frame);
  const dt = prevT ? Math.min(0.05, (t - prevT) / 1000) : 1 / 60; prevT = t;
  const down = [];
  pollPad(down);
  // the title theme under the title screens and their menus (engine 1.9 soundtrack)
  if (soundtrack?.active && audio.ac) soundtrack.titleOn(mode === 'page' && !info, lv('ambience'), lv('music'));
  // presses outside the game (title screens, trailer, console) never reach it
  if (mode !== 'play' && mode !== 'menu' && mode !== 'dying') { tapped.clear(); rmbEdge = false; mouseDX = mouseDY = 0; }
  if (mode === 'load') return;
  if (mode === 'press') { if (anyPress) { anyPress = false; menuEdges.length = 0; afterPress(); } return; }
  if (mode === 'trailer') {
    if (anyPress) { anyPress = false; menuEdges.length = 0; endTrailer(); return; }
    trailer.frame(dt); return;
  }
  if (mode === 'page' && !info) {
    // the title screens: a dark frame behind them, and the trailer again after a while with nothing pressed
    if (!blank) { ctx.fillStyle = '#04060a'; ctx.fillRect(0, 0, W, H); clearHUD(); blank = true; }
    pageInput();
    if (page?.idle && (idleT += dt) > 25) { idleT = 0; playTrailer(openTitle); }
    return;
  }
  blank = false;
  if (mode === 'console') { menuEdges.length = 0; tapped.clear(); return; }
  if (mode !== 'play' && mode !== 'menu' && mode !== 'dying') return;
  // a frame that began in a menu gives the game no input, so the press that closes a menu
  // (Esc, Enter, E) is not also read as pause or use
  const wasMenu = mode === 'menu';
  if (wasMenu) { if (page) pageInput(); else menuInput(); } else menuEdges.length = 0;   // presses during play must not reach the next menu
  if (rmbEdge) { down.push('@kick'); rmbEdge = false; }
  let flags = 0;
  if (lmb || pad.rt) flags |= FIRE;
  if (rmb || pad.lt) flags |= ALT;
  const look = LOOKS[settings.lookSpeed]?.[1] ?? 1;
  const i = { moveX: 0, moveY: 0, turn: 0, pitch: 0, lookX: mouseDX * 0.0026 * look, lookY: -mouseDY * 0.55 * look, flags };
  mouseDX = mouseDY = 0;
  if (mode === 'play') drainTouch(i, down);
  if (pad.on) { i.moveX += pad.ax[0]; i.moveY += -pad.ax[1]; i.turn = pad.ax[2] * 1.15; i.pitch = -pad.ax[3]; if (Math.hypot(pad.ax[0], pad.ax[1]) > 0.93) i.flags |= RUN; }
  if (wasMenu && (page || !menu || menu.kind === 'pause' || menu.kind === 'depart')) i.flags |= MENU;
  const held = new Set([...keys, ...tapped]); tapped.clear();
  const keyList = mode === 'play' ? [...held, ...down] : mode === 'dying' ? [] : [...held];
  hb.tick(dt, keyList.join(','), i);
  const s = hb.state(); last = s;
  const px = hb.render();
  if (px) { img.data.set(px); ctx.putImageData(img, 0, 0); }
  if (mode === 'play') audio.handle(s.audio, dt); else audio.handle(s.audio.filter((e) => e.t !== 'sfx' || menu?.kind === 'dead' || menu?.kind === 'won'), dt);
  if (s.achievements.length) store.set('achievements', b64(hb.achievements()));
  if (s.hintsSeen) rememberHints(s.hintsSeen);
  if (s.wantsSave) writeAutosave(packId(deckChoice), snapshotSave(s));
  if (page) clearHUD(); else drawHUD(s, dt);
  drawTouch();
  if (mode === 'play' && !wasMenu) {
    if (s.menu.pause) { openPause(); return; }
    if (s.depart) { openDepart(s.depart); return; }
    if (s.status === 'dead') { mode = 'dying'; deathT = 0; releaseInput(); return; }
    if (s.status === 'won') { openWon(s.result, s.audited); return; }
  }
  // the death fall plays for a moment before the menu
  if (mode === 'dying' && (deathT += dt) > 1.2) openDead();
}

// ---------------------------------------------------------------- boot
(async () => {
  try {
    layout(); touchLayout(); checkRotate();
    $('#scan').style.display = settings.scanlines ? '' : 'none';
    await loadAll();
    migrated = migrateLegacy({ decks, levelUnchanged: (n) => n === 1, diffNames: diffNames() });
    settings = loadSettings();          // the old game's settings, if they just came over
    campaign = loadCampaign();
    applySettings();
    openPress();
    requestAnimationFrame(frame);
    // never let a missing or refused service worker stop the game (an embedded preview on iPad did)
    try { if (location.protocol === 'https:') navigator.serviceWorker?.register?.('sw.js')?.catch?.(() => {}); } catch {}
  } catch (e) {
    console.error(e);
    $('#loadText').textContent = 'Could not start: ' + e.message;
  }
})();
