"""Deck 03 sound effects, synthesized (engine 1.7). Writes 22.05 kHz 16-bit mono WAVs, normalized, and returns their
sfx.json entries (`gain` sets the level in the game, as export_sfx.py does for recorded ones).

    python3 sfx_deck03.py <core dir>

flame       the torch's stream: a roaring hiss with a low rumble, short so it can retrigger every quarter second
backburn    the back-burn: a deep whump and a rolling roar
plant_croon the singing plant: a wobbly, nasal hum, an original five-note phrase
plant_gulp  the singing plant swallowing what it was fed: a wet gulp and a satisfied burble
regrow      a rooter's limb growing back: wet creaking and a squelch
vinecreak   a vine tightening round Buck: woody creak
vinesnap    a vine breaking: a crack and fibres tearing
Deterministic (fixed seed).
"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 22050
rng = np.random.default_rng(303)


def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def noise(sec): return rng.standard_normal(int(SR * sec))
def env(n, a, d, shape=1.0):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
    return e ** shape


def flame():
    n = noise(0.36); x = bp(n, 300, 5000) * 0.7 + lp(noise(0.36), 160) * 3
    flick = 1 + 0.35 * np.sin(2 * np.pi * 23 * np.arange(len(x)) / SR + rng.uniform(0, 6))
    fade = np.minimum(1, np.arange(len(x)) / (SR * 0.02)) * np.minimum(1, (len(x) - np.arange(len(x))) / (SR * 0.08))
    return x * flick * fade


def backburn():
    t = np.arange(int(SR * 1.3)) / SR
    whump = np.sin(2 * np.pi * (70 - 30 * t) * t) * env(len(t), 0.01, 0.18) * 1.4
    roar = (bp(noise(1.3), 200, 3000) + lp(noise(1.3), 120) * 2.5) * env(len(t), 0.06, 0.5)
    return whump + roar


def croon():
    notes = [196, 220, 247, 220, 174.6]; dur = [0.32, 0.32, 0.5, 0.32, 0.7]; out = []
    for f, d in zip(notes, dur):
        t = np.arange(int(SR * d)) / SR; vib = 1 + 0.02 * np.sin(2 * np.pi * 5.5 * t)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        tone = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9))   # buzzy and nasal
        tone = bp(tone, 300, 2600) + 0.3 * np.sin(ph)
        e = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08)
        out.append(tone * e); out.append(np.zeros(int(SR * 0.03)))
    return np.concatenate(out)


def gulp():
    t = np.arange(int(SR * 0.7)) / SR
    g = np.sin(2 * np.pi * (220 * np.exp(-t * 5)) * t) * env(len(t), 0.005, 0.12) * 1.3
    b = np.zeros_like(t)
    for k, s in enumerate((0.28, 0.38, 0.47)):
        i = int(SR * s); m = int(SR * 0.07); tt = np.arange(m) / SR
        b[i:i + m] += np.sin(2 * np.pi * (300 + 140 * k) * tt * (1 + 3 * tt)) * np.exp(-tt * 40) * 0.6
    return g + b + bp(noise(0.7), 400, 1800) * env(len(t), 0.003, 0.05) * 0.4


def regrow():
    t = np.arange(int(SR * 0.9)) / SR
    creak = np.zeros_like(t)
    for s in np.linspace(0.02, 0.6, 22):   # a run of tiny ticks speeding up: fibres knitting
        i = int(SR * (s + rng.uniform(-0.01, 0.01)));
        if i < len(t) - 60: creak[i:i + 60] += bp(rng.standard_normal(60), 700, 3000) * np.hanning(60)
    squelch = bp(noise(0.9), 150, 900) * env(len(t), 0.5, 0.15) * np.clip((t - 0.55) * 8, 0, 1)
    return creak * 1.5 + squelch * 2


def vinecreak():
    t = np.arange(int(SR * 0.8)) / SR; f0 = 70 + 25 * np.sin(2 * np.pi * 1.3 * t)
    pulses = np.zeros_like(t); ph = 0.0
    for i in range(len(t)):
        ph += f0[i] / SR
        if ph >= 1: ph -= 1; pulses[i] = 1
    x = bp(pulses + 0.05 * rng.standard_normal(len(t)), 300, 2400)
    return x * env(len(t), 0.08, 0.5)


def vinesnap():
    t = np.arange(int(SR * 0.5)) / SR
    crack = bp(noise(0.5), 1200, 7000) * env(len(t), 0.001, 0.02) * 3
    tear = bp(noise(0.5), 400, 3000) * env(len(t), 0.02, 0.12) * np.clip(np.sin(2 * np.pi * 37 * t), 0, 1)
    thump = np.sin(2 * np.pi * 110 * t) * env(len(t), 0.002, 0.05)
    return crack + tear + thump


SOUNDS = {'flame': (flame, 0.35), 'backburn': (backburn, 0.9), 'plant_croon': (croon, 0.5), 'plant_gulp': (gulp, 0.7),
          'regrow': (regrow, 0.55), 'vinecreak': (vinecreak, 0.6), 'vinesnap': (vinesnap, 0.85)}


def main(core):
    out = {}
    for k, (fn, gain) in SOUNDS.items():
        x = fn(); x = x / (np.abs(x).max() + 1e-9) * 0.98
        path = os.path.join(core, 'sfx', k + '.wav')
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
        out[k] = {'file': f'sfx/{k}.wav', 'gain': gain, 'seconds': round(len(x) / SR, 3)}
    print(f'made {len(out)} sounds')
    return out


if __name__ == '__main__':
    main(sys.argv[1])
