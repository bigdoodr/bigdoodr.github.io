// Hull Breaker's soundtrack (engine 1.9), in two halves.
//
// As a module worker (new Worker('music.js', { type: 'module' })): a second copy of the engine module renders tracks
// from core/music.json, so a render (a few seconds of work) never stalls a frame of the game.
//   in:  { init: true, json: Uint8Array }   ->  out: { ready: true|false }
// The worker compiles its own copy of hullbreaker.wasm from the site (the service worker or HTTP cache serves it),
// so no code ever arrives in a message.
//   in:  { render: 'deck-02' }                                         ->  out: { id, t: { rate, frames, loop, gain, levels, stems } }
//
// On the page: createSoundtrack() plays rendered tracks through Web Audio as three stems (bed, drive, air) started on
// the same sample, crossfading from one track to the next, as MusicPlayer.swift does in the Apple apps.
import { HB } from './hb.js';

const inWorker = typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope;
if (inWorker) {
  let hb = null;
  self.onmessage = async (e) => {
    const m = e.data;
    if (m.init) {
      try {
        const res = await fetch(new URL('hullbreaker.wasm', import.meta.url));
        if (!res.ok) throw new Error('wasm ' + res.status);
        hb = await HB.load(await WebAssembly.compile(await res.arrayBuffer()), () => {});
        self.postMessage({ ready: hb.musicLoad(m.json) });
      }
      catch (err) { self.postMessage({ ready: false, error: String(err) }); }
      return;
    }
    if (m.render) {
      let t = null;
      try { t = hb && hb.musicRender(m.render); } catch {}
      self.postMessage({ id: m.render, t }, t ? Object.values(t.stems).map((a) => a.buffer) : []);
    }
  };
}

const STEMS = ['bed', 'drive', 'air'];

// score: the parsed music.json; bytes: its bytes; mainHB: the page's engine (renders on the
// page if workers are not available); out: () => { ac, dest } once audio is unlocked.
export function createSoundtrack({ score, bytes, mainHB, out }) {
  const st = {
    score, wanted: '', cache: [], queue: [], busy: null, worker: null, workerOK: null, mainLoaded: false,
    slots: [], fade: 1.6, title: score?.cues?.title || null,
  };
  if (!score) return { play() {}, prefetch() {}, levels() {}, titleOn() {}, active: false };
  try {
    st.worker = new Worker(new URL('music.js', import.meta.url), { type: 'module' });
    st.worker.onmessage = (e) => {
      const d = e.data;
      if ('ready' in d) { st.workerOK = !!d.ready; if (!d.ready) st.worker = null; pump(); return; }
      done(d.id, d.t);
    };
    st.worker.onerror = () => { st.worker = null; st.workerOK = false; if (st.busy) { const id = st.busy; st.busy = null; st.queue.unshift(id); } pump(); };
    st.worker.postMessage({ init: true, json: bytes });
  } catch { st.worker = null; st.workerOK = false; }

  const cached = (id) => st.cache.find((c) => c.id === id);
  // one render at a time; the track wanted now goes first, prefetches after it
  function pump() {
    if (st.busy || st.workerOK === null) return;
    st.queue = st.queue.filter((id, i, a) => !cached(id) && a.indexOf(id) === i);
    const w = st.queue.indexOf(st.wanted);
    const id = w >= 0 ? st.queue.splice(w, 1)[0] : st.queue.shift();
    if (!id) return;
    st.busy = id;
    if (st.worker) { st.worker.postMessage({ render: id }); return; }
    // no worker: render on the page, after this frame
    setTimeout(() => {
      let t = null;
      try {
        if (!st.mainLoaded) st.mainLoaded = mainHB.musicLoad(bytes);
        t = st.mainLoaded ? mainHB.musicRender(id) : null;
      } catch {}
      done(id, t);
    }, 0);
  }
  function done(id, t) {
    st.busy = null;
    if (t) {
      const o = out();
      // keep Web Audio buffers only (the float copies are dropped); two tracks at most
      const bufs = {};
      if (o) {
        for (const k of STEMS) {
          const d = t.stems[k]; if (!d) continue;
          const b = o.ac.createBuffer(2, t.frames, t.rate), L = b.getChannelData(0), R = b.getChannelData(1);
          for (let i = 0; i < t.frames; i++) { L[i] = d[2 * i]; R[i] = d[2 * i + 1]; }
          bufs[k] = b;
        }
        st.cache.push({ id, loop: t.loop, levels: t.levels, gain: t.gain, bufs });
        while (st.cache.length > 2) {
          const i = st.cache.findIndex((c) => c.id !== st.wanted && !st.slots.some((s) => s.entry === c));
          st.cache.splice(i >= 0 ? i : 0, 1);
        }
        if (st.wanted === id) start(cached(id));
      }
    }
    pump();
  }
  function start(entry) {
    const o = out(); if (!o) return;
    const { ac, dest } = o, now = ac.currentTime, when = now + 0.05;
    for (const s of st.slots) { s.master.gain.setTargetAtTime(0, now, st.fade / 4); try { for (const n of Object.values(s.src)) n.stop(now + st.fade * 2); } catch {} }
    st.slots = st.slots.filter((s) => s.entry !== entry);
    const master = ac.createGain(); master.gain.value = 0; master.connect(dest);
    master.gain.setTargetAtTime(1, now, st.fade / 4);
    const slot = { entry, master, src: {}, g: {} };
    for (const k of Object.keys(entry.bufs)) {
      const src = ac.createBufferSource(); src.buffer = entry.bufs[k]; src.loop = entry.loop;
      const g = ac.createGain(); g.gain.value = 0;
      src.connect(g); g.connect(master); src.start(when);
      slot.src[k] = src; slot.g[k] = g;
    }
    st.slots.push(slot);
    setTimeout(() => { st.slots = st.slots.filter((s) => s === slot || s.master.gain.value > 0.001); }, st.fade * 2500);
    apply();
  }
  let last = { drive: 0, air: 1, volume: 1 };
  function apply(lv = last) {
    last = lv;
    for (const s of st.slots) {
      for (const [k, g] of Object.entries(s.g)) {
        const base = s.entry.levels?.[k] ?? 1;
        const v = k === 'drive' ? (s.entry.loop ? lv.drive : 1) : k === 'air' ? lv.air : 1;
        g.gain.value = (s.entry.gain || 1) * base * v * lv.volume;
      }
    }
  }
  return {
    active: true,
    // a track by id ('' fades the music out)
    play(id) {
      if (id === st.wanted) return;
      st.wanted = id;
      const o = out();
      if (!id || !score.tracks?.[id]) {
        if (o) for (const s of st.slots) { s.master.gain.setTargetAtTime(0, o.ac.currentTime, st.fade / 4); try { for (const n of Object.values(s.src)) n.stop(o.ac.currentTime + st.fade * 2); } catch {} }
        st.slots = [];
        return;
      }
      const c = cached(id);
      if (c && o) start(c); else { st.queue.push(id); pump(); }
    },
    // render ahead (the deck's track while its opening scene plays)
    prefetch(id) { if (id && score.tracks?.[id] && !cached(id)) { st.queue.push(id); pump(); } },
    // this frame's levels: drive (combat level, 0...1), air (ambience), volume (the Music setting and ducking)
    levels(drive, air, volume) { apply({ drive, air, volume }); },
    // the title screens' music: on while they show (the drive stem at full)
    titleOn(on, air, volume) {
      if (!st.title) return;
      if (on) { if (st.wanted !== st.title) this.play(st.title); apply({ drive: 1, air, volume }); }
      else if (st.wanted === st.title) this.play('');
    },
    // which track a deck plays, as the engine picks it (its deck.json, then cues.decks, then the default)
    deckTrack(id, deckJSON) {
      for (const t of [deckJSON?.music?.track, score.cues?.decks?.[id], score.cues?.decks?.default]) if (t && score.tracks?.[t]) return t;
      return null;
    },
  };
}
