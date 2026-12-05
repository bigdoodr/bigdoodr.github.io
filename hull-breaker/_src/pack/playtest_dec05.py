"""Playtest fixes from the Nov 29, 2026 backlog, applied to a built pack folder (re-runnable; run it after
build_deck03.py, which rebuilds packs-1.7 from packs-1.6).

    python3 playtest_dec05.py ../../packs-1.7

- Save stations glow magenta, not green, so they no longer look like unlocked doors (texture, its light and
  the map colour, in every deck).
- The "cowbell": the core `clang` (random background noise, and monsters dropping from vents) was a ringing
  480/1190 Hz tone. It is now a dull knock inside a pipe: a low thump, a short metal rattle and a muffled echo.
- The ambient drone is gentler on headphones: its sub-bass is turned down (a low shelf, -6 dB under 60 Hz)
  and so is its gain. Settings > Audio > Ambience still turns it down or off.
- The Super's minions drop supplies a little more often (dropChance 0.45 -> 0.55, dropMax 10 -> 12; engine 1.7.x
  also makes most drops whatever Buck is lowest on, `dropNeedy`).

Then rewrites the manifests and catalog with new versions (remanifest.py)."""
import colorsys, json, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image
from scipy.signal import lfilter

root = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
core = os.path.join(root, 'core')
MAGENTA_LIGHT, MAGENTA_MAP = [1, 0.3, 0.85], '#ff4fd8'
VERSIONS = {'core': '1.5.5', 'deck-01': '1.3.2', 'deck-02': '1.2.4', 'deck-03': '1.0.8'}


def jload(p): return json.load(open(p, encoding='utf-8'))
def jsave(p, o): open(p, 'w', encoding='utf-8').write(json.dumps(o, indent=1, ensure_ascii=False) + '\n')


# 1. the save station texture: green to magenta (hue only, so the lettering and shading stay)
def recolor(path):
    im = Image.open(path).convert('RGBA'); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s > 0.35 and 0.22 < h < 0.5:   # the green parts (already-magenta pixels are left alone)
                r2, g2, b2 = colorsys.hsv_to_rgb(0.87, s, v)
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    im.save(path)

recolor(os.path.join(core, 'textures', 'save.png'))
for deck in ('deck-01', 'deck-02', 'deck-03'):
    p = os.path.join(root, deck, 'deck.json')
    if not os.path.exists(p): continue
    d = jload(p)
    for v in d['legend']['walls'].values():
        if isinstance(v, dict) and v.get('role') == 'save': v['light'] = MAGENTA_LIGHT; v['map'] = MAGENTA_MAP
    for e in d.get('mapLegend') or []:
        if isinstance(e, list) and len(e) == 2 and e[0] == 'SAVE': e[1] = MAGENTA_MAP
    jsave(p, d)

# 2. the clang becomes a knock in a pipe
SR = 22050
def pipe_knock(seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * 1.1); t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 18)
    # a struck pipe: inharmonic partials that die fast (no long bell ring)
    ring = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t * dk)
               for f, a, dk in ((212, .5, 14), (583, .32, 22), (1141, .18, 30), (1887, .1, 40)))
    click = rng.standard_normal(n) * np.exp(-t * 160) * .5
    dry = thump * .9 + ring * .55 + click
    # muffled: one-pole low-pass, like it came through the wall
    a = np.exp(-2 * np.pi * 1400 / SR)
    dry = lfilter([1 - a], [1, -a], dry)
    out = dry.copy()   # two echoes down the pipe, darker each time
    for delay, g in ((0.19, .35), (0.41, .15)):
        k = int(delay * SR); e = lfilter([1 - .9], [1, -.9], dry)[: n - k] * g * 3
        out[k:] += e
    out *= np.minimum(1, (n - np.arange(n)) / (SR * .1))   # fade the tail
    return out / np.max(np.abs(out)) * .8

sf.write(os.path.join(core, 'sfx', 'clang.wav'), pipe_knock().astype(np.float32), SR, subtype='PCM_16')

# 3. the ambient drone: low shelf -6 dB under 60 Hz (RBJ biquad), only once
sfxj = jload(os.path.join(core, 'sfx.json'))
amb = sfxj['sounds']['ambient']
if not amb.get('softened'):
    x, sr = sf.read(os.path.join(core, 'sfx', 'ambient.wav'))
    A, w0, S = 10 ** (-6 / 40), 2 * np.pi * 60 / sr, 1.0
    cw, sw = np.cos(w0), np.sin(w0); al = sw / 2 * np.sqrt((A + 1 / A) * (1 / S - 1) + 2)
    b = [A * ((A + 1) - (A - 1) * cw + 2 * np.sqrt(A) * al), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - 2 * np.sqrt(A) * al)]
    a = [(A + 1) + (A - 1) * cw + 2 * np.sqrt(A) * al, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - 2 * np.sqrt(A) * al]
    # filter the loop twice over and keep the second pass, so the seam has no filter start-up click
    y = lfilter(b, a, np.concatenate([x, x], axis=0), axis=0)[len(x):]
    sf.write(os.path.join(core, 'sfx', 'ambient.wav'), y.astype(np.float32), sr, subtype='PCM_16')
    amb['gain'] = round(amb['gain'] * 0.75, 4); amb['softened'] = True
sfxj['sounds']['clang']['gain'] = 0.9; sfxj['sounds']['clang']['seconds'] = 1.1
jsave(os.path.join(core, 'sfx.json'), sfxj)

# 4. the Super's drops
tp = os.path.join(core, 'tuning.json'); tun = jload(tp)
sup = tun['enemies']['super']['super']
sup.update(dropChance=0.55, dropMax=12, dropNeedy=0.7)
jsave(tp, tun)

for pid, ver in VERSIONS.items():
    if os.path.isdir(os.path.join(root, pid)):
        subprocess.run([sys.executable, os.path.join(here, 'remanifest.py'), root, pid, ver], check=True)
