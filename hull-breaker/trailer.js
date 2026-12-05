// The title trailer (Apps/Shared/TrailerView.swift): 19 shots, the same order and timing as the Apple apps.
// The in-world shots are drawn by the engine (hb_trailer_frame, Core's TrailerStage); the space shots, Buck's card,
// the caption cards and the logo are drawn here on the HUD canvas.

const BEACON = ['> INCOMING DISTRESS BEACON', '> CSV BRIMSTONE MAIDEN', '> DEEP-CORE MINING VESSEL // 12 DECKS',
  '> CREW 4,120 // RELIEF SHIFT IN CRYO 2,800', '> LAST CONTACT: 9 DAYS AGO', '> MESSAGE FRAGMENT: ". . . singing . . . in the walls . . ."'].join('\n');

const S = (d, kind, o = {}) => Object.assign({ d, kind, cards: [], sfx: [] }, o);
const card = (at, text, style) => ({ at, text, style });
export const SHOTS = [
  S(7, 'beacon', { sfx: [[0, 'static']] }),
  S(6, 'approach', { cards: [card(0, 'THEY CRACKED OPEN A MOON CALLED RUIN.', 'low')], sfx: [[0, 'braam_5_5']] }),
  S(5, 'moon', { cards: [card(0, 'SOMETHING INSIDE CRACKED BACK.', 'low')], sfx: [[0, 'braam_4_5'], [1.5, 'heart'], [2.6, 'heart']] }),
  S(6, 'world', { cards: [card(0, '6,920 ABOARD. NO SURVIVORS.', 'low')], sfx: [[0, 'whisper'], [2.2, 'whisper'], [3.8, 'groan']] }),
  S(2.8, 'world', { cards: [card(1, 'CORRECTION:', 'low')], sfx: [[1.3, 'hit']] }),
  S(1.9, 'world', { cards: [card(1.25, 'NO LIVING SURVIVORS.', 'punch')], sfx: [[0, 'shriek_1_3'], [0, 'stinger']], redFadeAt: 1.25 }),
  S(1.2, 'black'),
  S(3.4, 'black', { cards: [card(0, "GORGON CONSOLIDATED DOESN'T SEND MARINES.", 'mid')], sfx: [[0, 'drum']] }),
  S(4.6, 'buck', { sfx: [[0, 'drum'], [0, 'braam_3']] }),
  S(4.6, 'world', { sfx: [[0.3, 'groan']], voice: 'trailer_late', sub: 'Says here your payments are ninety days late.' }),
  S(1.45, 'world', { cards: [card(0, 'SEVER THE LIMBS.', 'punch')], sfx: [[0.42, 'cutter'], [0.42, 'sever']], music: true }),
  S(1.45, 'world', { cards: [card(0, 'BRING A BIGGER GUN.', 'punch')], sfx: [[0.35, 'shotgun']] }),
  S(1.45, 'world', { cards: [card(0, 'KICK EVERYTHING.', 'punch')], sfx: [[0.1, 'whoosh'], [0.35, 'kick'], [0.35, 'death']] }),
  S(1.45, 'world', { cards: [card(0, 'HEADSHOTS ARE A WASTE OF AMMO.', 'punch')], sfx: [[0.3, 'cutter'], [0.3, 'shriek_1_2']] }),
  S(1.45, 'world', { cards: [card(0, 'READ THE FINE PRINT.', 'punch')], sfx: [[0.3, 'explode']] }),
  S(1.7, 'world', { cards: [card(0, 'OVERDUE.', 'punch')], sfx: [[0, 'roar']] }),
  S(2.8, 'black', { cards: [card(0, '12 DECKS. 6,920 ACCOUNTS PAST DUE.', 'mid')], sfx: [[0, 'drum'], [0, 'braam_2_5']], music: false }),
  S(2.8, 'face', { sfx: [[0, 'drum']], voice: 'trailer_limbs', sub: "Guess I'll take payment in limbs." }),
  S(8, 'logo', { sfx: [[0, 'drum'], [0, 'braam_6']] }),
];
const STARTS = (() => { let a = 0; return SHOTS.map((s) => { const v = a; a += s.d; return v; }); })();
export const TOTAL = SHOTS.reduce((a, s) => a + s.d, 0);

const STARS = Array.from({ length: 110 }, (_, i) => {
  const r = (k) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
  return { x: r(1), y: r(2), z: 0.3 + 0.7 * r(3), b: r(4) };
});
const CRACK = [[[-0.1, -0.9], [0.05, -0.6], [-0.08, -0.3], [0.1, 0], [0, 0.35], [0.15, 0.7], [0.05, 0.95]],
  [[0.05, -0.6], [0.35, -0.5], [0.6, -0.55]], [[0.1, 0], [-0.3, 0.15], [-0.6, 0.1]]];

export function createTrailer({ hb, ctx, img, hg, audio, settings, face }) {
  let t = 0, last = -1, typed = 0, fired = new Set(), onEnd = null, running = false, stageOK = false, worldShown = false;

  function start(end) {
    onEnd = end; t = 0; last = -1; typed = 0; fired = new Set(); running = true; worldShown = false;
    const s = settings();
    stageOK = hb.trailerOpen(s.flashing, s.shake);
    audio.trailerMusic(false);
  }
  function stop() {
    if (!running) return;
    running = false; audio.trailerMusic(false); audio.stopTrailer(); hb.trailerClose();
  }

  function frame(dt) {
    if (!running) return;
    t += dt;
    if (t >= TOTAL) { stop(); onEnd?.(); return; }
    let cur = 0; for (let i = 0; i < STARTS.length; i++) if (STARTS[i] <= t) cur = i;
    const shot = SHOTS[cur], lt = t - STARTS[cur];
    // the engine's frame for in-world shots
    worldShown = false;
    if (shot.kind === 'world' && stageOK) {
      const px = hb.trailerFrame(cur, lt, Math.min(0.1, Math.max(0, dt)));
      if (px) { img.data.set(px); ctx.putImageData(img, 0, 0); worldShown = true; }
    }
    if (!worldShown) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 320, 180); }
    // typing ticks and the sounds of every shot that has started
    if (shot.kind === 'beacon') {
      const n = Math.min(BEACON.length, Math.floor(lt * 34));
      if (n > typed) { typed = n; if (n % 2 === 0) audio.trailerSound('tick'); if (BEACON[n - 1] === '\n') audio.trailerSound('beep'); }
    }
    SHOTS.forEach((sh, i) => {
      const l = t - STARTS[i]; if (l < 0) return;
      sh.sfx.forEach(([at, id], k) => { if (l >= at && !fired.has(i + 's' + k)) { fired.add(i + 's' + k); audio.trailerSound(id); } });
      if (sh.voice && l >= 0.2 && !fired.has(i + 'v')) { fired.add(i + 'v'); audio.trailerFile(`voice/${sh.voice}.mp3`); }
      if (sh.music != null && !fired.has(i + 'm')) { fired.add(i + 'm'); audio.trailerMusic(sh.music); }
    });
    draw(cur, shot, lt);
  }

  function draw(i, shot, lt) {
    const w = hg.canvas.width, h = hg.canvas.height;
    hg.clearRect(0, 0, w, h);
    const px = (u) => Math.max(8, u * h / 100);
    switch (shot.kind) {
      case 'beacon': {
        const n = Math.min(BEACON.length, Math.floor(lt * 34));
        const text = BEACON.slice(0, n) + (Math.floor(lt * 3) % 2 === 0 ? '_' : ' ');
        hg.font = `${px(4)}px VT323`; hg.fillStyle = '#6dff9a'; hg.textAlign = 'left'; hg.textBaseline = 'top';
        text.split('\n').forEach((l, k) => hg.fillText(l, w * 0.08, h * 0.2 + k * px(4) * 1.2));
        break;
      }
      case 'approach': space('approach', lt, w, h); break;
      case 'moon': space('moon', lt, w, h); break;
      case 'world': if (!worldShown) standIn(lt, w, h); break;
      case 'buck': buckCard(lt, w, h); break;
      case 'face': face(hg, w - w * 0.08 - h * 0.3, (h - h * 0.3) / 2, h * 0.3, 100, 1, -1); break;
      case 'logo': {
        space('title', lt + 30, w, h);
        hg.fillStyle = 'rgba(0,0,0,.45)'; hg.fillRect(0, 0, w, h);
        const sc = 1 + Math.max(0, 0.15 - lt * 0.3);
        hg.save(); hg.translate(w / 2, h / 2); hg.scale(sc, sc);
        hg.textAlign = 'center'; hg.textBaseline = 'alphabetic';
        hg.font = `bold ${h * 0.19}px Teko`; hg.fillStyle = '#e8edf1'; hg.fillText('HULL', 0, -h * 0.07);
        hg.font = `bold ${h * 0.22}px Teko`; hg.fillText('BREAKER', 0, h * 0.1);
        hg.globalAlpha = Math.min(1, Math.max(0, (lt - 0.6) / 1.2));
        hg.font = `${px(2.6)}px Silkscreen`; hg.fillStyle = '#ffb627'; hg.fillText('THE REPO CONTRACT', 0, h * 0.16);
        hg.globalAlpha = lt > 1.6 ? (lt > 2.6 ? (Math.floor(lt * 1.6) % 2 === 0 ? 1 : 0.2) : Math.min(1, lt - 1.6)) : 0;
        hg.font = `${px(2.8)}px Silkscreen`; hg.fillStyle = '#e8edf1'; hg.fillText('PRESS ANY BUTTON', 0, h * 0.24);
        hg.restore();
        break;
      }
    }
    if (shot.redFadeAt != null && lt > shot.redFadeAt && !settings().flashing) {
      hg.fillStyle = `rgba(150,0,15,${Math.min(0.85, (lt - shot.redFadeAt) * 2)})`; hg.fillRect(0, 0, w, h);
    }
    for (const c of shot.cards) if (lt >= c.at) cardDraw(c, lt - c.at, w, h);
    if (shot.sub && lt > 0.2) {
      hg.font = `${px(2.8)}px Silkscreen`;
      const a = 'BUCK: ', tw = hg.measureText(a + shot.sub).width, pad = h * 0.02, y = h - h * 0.13;
      hg.fillStyle = 'rgba(0,0,0,.6)'; hg.fillRect(w / 2 - tw / 2 - pad, y - px(2.8) - h * 0.02, tw + pad * 2, px(2.8) + h * 0.02);
      hg.textAlign = 'left'; hg.textBaseline = 'bottom';
      hg.fillStyle = '#ffb627'; hg.fillText(a, w / 2 - tw / 2, y - h * 0.01);
      hg.fillStyle = '#e8edf1'; hg.fillText(shot.sub, w / 2 - tw / 2 + hg.measureText(a).width, y - h * 0.01);
    }
    hg.fillStyle = '#000'; hg.fillRect(0, 0, w, h * 0.1); hg.fillRect(0, h - h * 0.1, w, h * 0.1);
  }

  function cardDraw(c, lt, w, h) {
    const a = Math.min(1, lt / 0.25), size = c.style === 'punch' ? 13 : c.style === 'low' ? 6.5 : 9;
    hg.save(); hg.globalAlpha = a;
    const y = c.style === 'low' ? h - h * 0.15 - size * h / 100 * 0.4 : h / 2;
    hg.translate(w / 2, y); const sc = 1 + (1 - a) * 0.07; hg.scale(sc, sc);
    hg.font = `bold ${size * h / 100}px Teko`; hg.textAlign = 'center'; hg.textBaseline = 'middle';
    hg.shadowColor = '#000'; hg.shadowBlur = h * 0.01; hg.fillStyle = '#e8edf1';
    // wrap to the width less the margins
    const maxW = w - h * 0.2, words = c.text.split(' '), lines = []; let line = '';
    for (const wd of words) { const tt = line ? line + ' ' + wd : wd; if (hg.measureText(tt).width > maxW && line) { lines.push(line); line = wd; } else line = tt; }
    lines.push(line);
    const lh = size * h / 100 * 0.9;
    lines.forEach((l, k) => hg.fillText(l, 0, (k - (lines.length - 1) / 2) * lh));
    hg.restore();
  }

  function buckCard(lt, w, h) {
    const g = hg.createLinearGradient(0, 0, w, 0); g.addColorStop(0, 'rgba(209,20,46,.15)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    hg.fillStyle = g; hg.fillRect(0, 0, w, h);
    const x = Math.min(w * 0.08, -h * 0.5 + lt * h * 2.8);
    hg.fillStyle = 'rgb(13,18,23)'; hg.fillRect(x, h * 0.2, h * 0.34, h * 0.34);
    face(hg, x + h * 0.02, h * 0.22, h * 0.3, 100, lt > 2.4 ? 1 : 0, lt > 3 ? 1 : 0);
    const lines = [['THEY SEND A REPO MAN.', '#e8edf1'], ['BUCK HAMMERSMITH', '#ffb627'], ['LICENSED REPOSSESSION AGENT', '#8b98a5'],
      ['SHIPS RECOVERED: 41', '#8b98a5'], ['PAYMENT PLANS OFFERED: 0', '#6dff9a']];
    let y = h * 0.22;
    lines.forEach(([s, c], k) => {
      if (lt <= 0.5 + k * 0.45) return;
      const u = k === 0 ? 3.4 : 2.8; hg.font = `${Math.max(8, u * h / 100)}px Silkscreen`; hg.fillStyle = c; hg.textAlign = 'left'; hg.textBaseline = 'top';
      hg.fillText(s, w * 0.08 + h * 0.36, y); y += u * h / 100 + h * 0.02;
    });
  }

  function standIn(lt, w, h) {
    const g = hg.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgb(8,8,10)'); g.addColorStop(1, 'rgb(41,13,13)');
    hg.fillStyle = g; hg.fillRect(0, 0, w, h);
    const seed = Math.floor(lt * 12);
    hg.fillStyle = 'rgba(77,255,128,.05)';
    for (let k = 0; k < 18; k++) { const v = Math.sin((seed * 31 + k) * 12.9898) * 43758.5453; hg.fillRect(0, (v - Math.floor(v)) * h, w, 2); }
  }

  function space(mode, t, w, h) {
    const s = h / 180, W = w / s, H = 180;
    hg.save(); hg.scale(s, s);
    hg.fillStyle = 'rgb(2,3,6)'; hg.fillRect(0, 0, W, H);
    let g = hg.createRadialGradient(W * 0.25, H * 0.3, 0, W * 0.25, H * 0.3, W * 0.7);
    g.addColorStop(0, 'rgba(69,20,46,.38)'); g.addColorStop(1, 'rgba(0,0,0,0)'); hg.fillStyle = g; hg.fillRect(0, 0, W, H);
    for (const st of STARS) {
      let x = (st.x * W - t * 5 * st.z) % W; if (x < 0) x += W;
      hg.fillStyle = `rgba(219,230,255,${0.25 + 0.75 * st.b * st.z})`;
      hg.fillRect(Math.floor(x), Math.floor(st.y * H), st.z > 0.8 ? 2 : 1, 1);
    }
    let mx = W * 0.7, my = H * 0.62, mr = H * 0.46;
    if (mode === 'approach') mr = H * 0.46 * (1 + t * 0.035);
    else if (mode === 'moon') { const z = 1 + t * 0.32; mx = W * 0.5; my = H * 0.5 + H * 0.15 * z; mr = H * 0.75 * z; }
    else { mx = W * 0.78; my = H * 0.7; mr = H * 0.55; }
    const disc = () => { hg.beginPath(); hg.arc(mx, my, mr, 0, Math.PI * 2); };
    g = hg.createRadialGradient(mx - mr * 0.45, my - mr * 0.45, mr * 0.05, mx - mr * 0.45, my - mr * 0.45, mr * 1.5);
    g.addColorStop(0, 'rgb(122,112,105)'); g.addColorStop(0.5, 'rgb(61,51,48)'); g.addColorStop(1, 'rgb(10,9,9)');
    disc(); hg.fillStyle = g; hg.fill();
    for (const [a, d, r] of [[0.8, 0.5, 0.1], [2.1, 0.6, 0.14], [3.6, 0.35, 0.08], [5.0, 0.7, 0.12], [5.8, 0.3, 0.1]]) {
      const cx = mx + Math.cos(a) * d * mr, cy = my + Math.sin(a) * d * mr, cr = r * mr;
      hg.beginPath(); hg.ellipse(cx, cy, cr, cr * 0.75, 0, 0, Math.PI * 2); hg.fillStyle = 'rgba(0,0,0,.28)'; hg.fill();
    }
    const pulse = mode === 'moon' ? 0.6 + 0.4 * Math.sin(t * 3.2) : 0.45 + 0.25 * Math.sin(t * 1.7);
    hg.save(); disc(); hg.clip(); hg.globalCompositeOperation = 'lighter'; hg.lineCap = 'round';
    for (const [lw, a, gg] of [[mr * 0.05, 0.16 * pulse, 40], [mr * 0.016, 0.45 * pulse, 40], [Math.max(1, mr * 0.005), 1, 130]]) {
      hg.strokeStyle = `rgba(255,${gg},30,${a})`; hg.lineWidth = lw;
      for (const path of CRACK) { hg.beginPath(); path.forEach(([x, y], j) => (j ? hg.lineTo : hg.moveTo).call(hg, mx + x * mr, my + y * mr)); hg.stroke(); }
    }
    hg.restore();
    if (mode !== 'moon') {
      const title = mode === 'title';
      const sx = title ? W * 0.08 + Math.sin(t * 0.12) * 6 : -W * 0.55 + t * W * 0.13, sy = title ? H * 0.36 : H * 0.4;
      hg.save(); hg.translate(sx, sy); if (title) hg.scale(0.85, 0.85); ship(t); hg.restore();
    }
    hg.restore();
  }

  function ship(t) {
    const poly = (pts, c) => { hg.beginPath(); pts.forEach(([x, y], i) => (i ? hg.lineTo : hg.moveTo).call(hg, x, y)); hg.closePath(); hg.fillStyle = c; hg.fill(); };
    const hull = 'rgb(7,9,12)';
    poly([[0, 0], [150, -9], [192, -4], [202, 6], [150, 15], [20, 17], [-12, 8]], hull);
    hg.fillStyle = hull; hg.fillRect(38, -20, 42, 13); hg.fillRect(88, -15, 26, 8); hg.fillRect(60, -28, 4, 10);
    poly([[192, -4], [232, -15], [238, -9], [207, 2], [238, 12], [232, 19], [200, 8]], hull);
    hg.beginPath(); [[-12, 8], [0, 0], [150, -9], [192, -4], [232, -15]].forEach(([x, y], i) => (i ? hg.lineTo : hg.moveTo).call(hg, x, y));
    hg.strokeStyle = 'rgba(150,69,46,.7)'; hg.lineWidth = 1; hg.stroke();
    hg.fillStyle = 'rgb(89,191,255)'; hg.fillRect(-16, 2, 5, 3); hg.fillRect(-16, 8, 5, 3);
    for (let i = 0; i < 12; i++) {
      const v = Math.sin(i * 3.1 + Math.floor(t * 2)) * 43758.5453;
      hg.fillStyle = (v - Math.floor(v)) > 0.4 ? 'rgb(255,209,122)' : 'rgb(41,28,10)'; hg.fillRect(24 + i * 11, 4, 2, 1);
    }
    hg.fillStyle = Math.sin(t * 5) > 0 ? 'rgb(255,48,33)' : 'rgb(51,0,0)'; hg.fillRect(62, -29, 2, 2);
  }

  return { start, stop, frame, get running() { return running; } };
}
