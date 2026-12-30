// Plays one cut scene in the engine (the WebAssembly module) and records it for a preview video.
// node capture.mjs <wasm> <packs> <deck> <scene> <outdir> [--boss type] [--flags a,b] [--at x,y,ang]
// Writes <outdir>/base.rgba (320x180 RGBA, 30 fps), <outdir>/hud.json (one entry per frame, the audio events
// with their times, the music track) and <outdir>/music.f32 + music.json when the scene has a music cue.
import { HB, FIRE } from './hb.mjs';
import fs from 'fs'; import path from 'path';
const a = process.argv.slice(2);
const [wasm, packs, deck, scene, out] = a;
const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : null; };
const boss = opt('--boss'), flags = (opt('--flags') || '').split(',').filter(Boolean), at = opt('--at');
const look = Number(opt('--look') || 0);   // --look 2: aim up (pixels a tick for half a second), for a target hung high
const maxSec = Number(opt('--max') || 150), nth = Number(opt('--nth') || 1);   // --nth 2: record the second scene that plays
fs.mkdirSync(out, { recursive: true });
const hb = await HB.load(fs.readFileSync(wasm), () => {});
const putDir = (rel) => { for (const f of fs.readdirSync(path.join(packs, rel))) { const r = path.join(rel, f); const p = path.join(packs, r);
  if (fs.statSync(p).isDirectory()) putDir(r); else hb.put(r, fs.readFileSync(p)); } };
hb.put('catalog.json', fs.readFileSync(path.join(packs, 'catalog.json'))); putDir('core'); putDir(deck);
hb.open(deck, 2, 5);
let first; for (let i = 0; i < 60; i++) { hb.tick(1 / 60, ''); first = hb.state(); }
if (first.hud.cutOn && scene !== 'opening') for (let i = 0; i < 34; i++) { hb.tick(1 / 60, '', { flags: i < 4 ? FIRE : 0 }); hb.state(); }   // skip the deck's own opening
// flags, a place to stand (for scenes played by a rule at a spot), and the boss for payoffs: through a save snapshot
const j = JSON.parse(new TextDecoder().decode(hb.snapshot()));
for (const f of flags) j.flags[f] = true;
if (at) { const [x, y, ang] = at.split(',').map(Number); Object.assign(j.player, { x, y, ang }); }
if (a.includes('--clear')) j.enemies = j.enemies.filter(() => false);   // a story scene with nobody else about (they'd stand idle in shot)
let bossE = null;
if (boss) {
  bossE = j.enemies.find((q) => q.type === boss);
  if (!bossE) { console.error('no boss', boss); process.exit(1); }
  const w = Number(opt('--wpn') || 1);   // --wpn 6: the Repo Hook (Deck 07's Sergeant only falls to it)
  Object.assign(j.player, { x: bossE.x - 2.2, y: bossE.y, ang: 0, wpn: w });
  if (j.player.weapons) j.player.weapons[w] = true;
  if (j.player.ammo && w === 6) j.player.ammo.hook = j.player.ammo.hook ?? 9;
  bossE.hp = 1; bossE.lhp = bossE.lhp.map(() => 1);
  if (bossE.partHp !== undefined) bossE.partHp = 1;   // Part 1's bosses fight in parts
}
if (!hb.restore(new TextEncoder().encode(JSON.stringify(j)))) { console.error('restore failed'); process.exit(1); }
hb.console('god'); hb.console('notarget');
for (let i = 0; i < 4; i++) { hb.tick(1 / 60, ''); hb.state(); }
if (!boss) hb.cut(scene);
const fd = fs.openSync(path.join(out, 'base.rgba'), 'w');
const frames = [], audio = []; let t0 = null, f = 0, ended = null, track = null, starts = 0, wasOn = false;
for (let k = 0; k < 60 * (maxSec + 40); k++) {
  const s0 = hb.state();
  if (t0 !== null || (s0.hud.cutOn && starts + (wasOn ? 0 : 1) >= nth)) for (const e of s0.audio) { if (e.t === 'track') track = track ?? e.id; audio.push({ ...e, at: t0 === null ? 0 : (k - t0) / 60 }); }
  const firing = boss && t0 === null && !s0.hud.cutOn;
  if (firing && bossE.partHp !== undefined && k % 20 === 10) {   // a parts boss: each part refills when the last breaks, so keep it at 1
    const q = JSON.parse(new TextDecoder().decode(hb.snapshot())), e = q.enemies.find((z) => z.type === boss);
    if (e) { e.partHp = 1; e.hp = 1; Object.assign(q.player, { x: e.x - 2.2, y: e.y, ang: 0 }); hb.restore(new TextEncoder().encode(JSON.stringify(q))); }
  }
  hb.tick(1 / 60, '', { flags: firing ? FIRE : 0, lookY: firing && k < 30 ? look : 0 });
  const s = hb.state();
  if (s.hud.cutOn && !wasOn) starts++;
  wasOn = s.hud.cutOn;
  if (t0 === null && s.hud.cutOn && starts >= nth) t0 = k;
  const t = t0 === null ? null : (k - t0) / 60;
  for (const e of s.audio) {
    if (t === null) continue;
    if (e.t === 'track') track = track ?? e.id;
    audio.push({ ...e, at: t });
  }
  if (t === null) { if (k > 60 * 80) { console.error('scene never started'); process.exit(1); } continue; }
  if (!s.hud.cutOn && ended === null) ended = t;
  if ((k - t0) % 2 === 0) {
    const h = s.hud;
    frames.push({ t, black: h.cutBlack, card: h.cutCard, spk: h.cutSpeaker, cardT: h.cutCardT, stamp: h.stamp, stampT: h.stampT,
      sub: h.subtitleT > 0 ? h.subtitle : '', subSpk: h.speaker, on: h.cutOn });
    fs.writeSync(fd, Buffer.from(hb.render())); f++;
  }
  if (ended !== null && t > ended + 0.6) break;
  if (t > maxSec) break;
}
fs.closeSync(fd);
let music = null;
if (track) {
  const mj = fs.readFileSync(path.join(packs, 'core/music.json'));
  hb.withBytes(mj, (p, n) => hb.x.hb_music_load(p, n));
  const p = hb.withStr(track, (ip, n) => hb.x.hb_music_render(ip, n));
  const o = hb.mem(); let e = hb.x.hb_out(); const s0 = e; while (o[e]) e++;
  const info = JSON.parse(new TextDecoder().decode(o.slice(s0, e)));
  if (p && info.stems) {
    const per = info.frames * 2, mix = new Float32Array(per);
    info.stems.forEach((k, i) => { const st = new Float32Array(hb.x.memory.buffer, p + i * per * 4, per); const g = (info.levels[k] ?? 1) * (info.gain ?? 1);
      for (let q = 0; q < per; q++) mix[q] += st[q] * g; });
    fs.writeFileSync(path.join(out, 'music.f32'), Buffer.from(mix.buffer));
    music = { id: track, rate: info.rate, frames: info.frames, loop: info.loop };
  }
}
fs.writeFileSync(path.join(out, 'hud.json'), JSON.stringify({ deck, scene, frames, audio, music, ended }));
console.log(`${deck}/${scene}: ${f} frames, ${(f / 30).toFixed(1)} s, ended ${ended?.toFixed(1)}, ${audio.length} audio events, track ${track}`);
