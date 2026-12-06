"""Deck 04 sound effects, synthesized (engine 1.8). Same recipe as sfx_deck03.py: 22.05 kHz 16-bit mono WAVs,
normalized, returning their sfx.json entries.

    python3 sfx_deck04.py <core dir>

saw         the Groovy cutting: a two-stroke engine under load with chain rasp (short, retriggers every 0.3 s)
sawidle     the Groovy idling: a lumpy putter
sawrev      the Groovy's rev lunge: the engine climbing to a scream
sew         a Stitcher sewing: quick needle punches and thread drawn tight
shred       meat through the chain: wet grind and spatter
intercom    an old ward intercom keying on: click, hum, a two-tone chime
hatch       a pass-through hatch: latch clack and a sliding rumble
gantry      the surgical lamp gantry moving: motor whine on a rail
pen         a pen scratching a signature
stamp       a rubber stamp coming down hard
tram_depart the tram pulling away: a clunk, rising motor whine and rail clatter
choir_faint a distant, faint choir chord, heard through bulkheads
Deterministic (fixed seed).
"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 22050
rng = np.random.default_rng(404)


def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def noise(sec): return rng.standard_normal(int(SR * sec))
def tt(sec): return np.arange(int(SR * sec)) / SR
def env(n, a, d, shape=1.0):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
    return e ** shape
def fades(x, a=0.01, r=0.05):
    i = np.arange(len(x)); return x * np.minimum(1, i / (SR * a)) * np.minimum(1, (len(x) - i) / (SR * r))


def engine(f):
    """A two-stroke engine: pulse train at the firing rate f (array), buzzy harmonics."""
    ph = np.cumsum(f) / SR
    pulse = np.exp(-((ph % 1.0) * 9)) - 0.12
    return bp(pulse, 60, 3500) + 0.25 * np.sign(np.sin(2 * np.pi * ph * 2))


def saw():
    t = tt(0.34); f = 95 + 8 * np.sin(2 * np.pi * 7 * t)
    chain = bp(noise(0.34), 1800, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 140 * t) ** 2)
    return fades(engine(f) * 1.1 + chain * 0.7, 0.01, 0.06)


def sawidle():
    t = tt(0.6); f = 34 + 4 * np.sin(2 * np.pi * 3 * t)
    return fades(lp(engine(f), 1500) * 1.2, 0.02, 0.08)


def sawrev():
    t = tt(1.1); f = 40 + 120 * np.clip(t / 0.5, 0, 1) ** 0.7
    chain = bp(noise(1.1), 2000, 8000) * np.clip((t - 0.3) * 3, 0, 1)
    return fades((engine(f) + chain * 0.8) * env(len(t), 0.05, 1.2), 0.005, 0.25)


def sew():
    t = tt(0.75); x = np.zeros_like(t)
    for s in (0.02, 0.14, 0.26, 0.38):   # needle punches: a tick and a tiny wet pop
        i = int(SR * (s + rng.uniform(-0.01, 0.01))); m = 220
        x[i:i + m] += bp(rng.standard_normal(m), 2500, 8000) * np.hanning(m) * 1.4
        x[i + 120:i + 120 + m] += np.sin(2 * np.pi * 380 * np.arange(m) / SR) * np.exp(-np.arange(m) / 40)
    draw = bp(noise(0.75), 3000, 9000) * np.clip((t - 0.48) * 6, 0, 1) * np.clip((0.75 - t) * 8, 0, 1)   # thread pulled tight
    return x + draw * 0.6


def shred():
    t = tt(0.55)
    grind = bp(noise(0.55), 200, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 60 * t))) * env(len(t), 0.005, 0.25)
    spat = np.zeros_like(t)
    for _ in range(14):
        i = int(rng.uniform(0.05, 0.5) * SR); m = 300
        if i + m < len(t): spat[i:i + m] += lp(rng.standard_normal(m), 900) * np.exp(-np.arange(m) / 70)
    return grind * 1.4 + spat * 1.2 + engine(np.full(len(t), 110.0)) * 0.4 * env(len(t), 0.01, 0.3)


def intercom():
    t = tt(1.15)
    click = np.zeros_like(t); click[:120] = bp(rng.standard_normal(120), 1000, 6000) * 2
    hum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 180 * t)) * 0.15 * np.clip(t * 20, 0, 1)
    chime = np.zeros_like(t)
    for s, f in ((0.25, 784), (0.6, 622)):
        i = int(SR * s); u = t[:len(t) - i]
        chime[i:] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2 * f * u)) * np.exp(-u * 4)
    return bp(click + hum + chime * 0.6, 250, 4000)


def hatch():
    t = tt(0.9)
    clack = bp(noise(0.9), 800, 5000) * env(len(t), 0.001, 0.02) * 2.5
    slide = bp(noise(0.9), 120, 900) * np.clip((t - 0.08) * 10, 0, 1) * np.clip((0.75 - t) * 6, 0, 1)
    thud = np.sin(2 * np.pi * 90 * t) * np.exp(-np.maximum(0, t - 0.72) * 25) * (t > 0.72)
    return clack + slide * 1.2 + thud


def gantry():
    t = tt(1.0); f = 220 + 90 * np.clip(t / 0.3, 0, 1) - 60 * np.clip((t - 0.7) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * 0.5
    rail = bp(noise(1.0), 300, 2000) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * t))
    return fades(whine + rail * 0.6, 0.06, 0.15)


def pen():
    t = tt(1.0); speed = np.abs(np.sin(2 * np.pi * 3.2 * t + 2 * np.sin(2 * np.pi * 1.1 * t)))
    x = bp(noise(1.0), 2500, 9000) * speed * (t < 0.85)
    return fades(x, 0.02, 0.06)


def stamp():
    t = tt(0.5)
    thunk = np.sin(2 * np.pi * (140 * np.exp(-t * 8) + 60) * t) * env(len(t), 0.001, 0.08) * 1.6
    slap = bp(noise(0.5), 500, 4000) * env(len(t), 0.0005, 0.015) * 2
    return thunk + slap


def tram_depart():
    t = tt(4.0)
    clunk = (np.sin(2 * np.pi * 70 * t) * env(len(t), 0.002, 0.12) + bp(noise(4.0), 300, 3000) * env(len(t), 0.001, 0.03)) * 1.5
    f = 80 + 420 * np.clip(t / 3.5, 0, 1) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR
    motor = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * 0.4 * np.clip(t * 2, 0, 1)
    rate = 1.2 + 6 * np.clip(t / 3.5, 0, 1); clat = np.zeros_like(t); nxt = 0.4
    while nxt < 3.9:
        i = int(SR * nxt); m = 400
        clat[i:i + m] += bp(rng.standard_normal(m), 400, 3000) * np.exp(-np.arange(m) / 60)
        clat[i + 1200:i + 1200 + m] += bp(rng.standard_normal(m), 400, 3000) * np.exp(-np.arange(m) / 60) * 0.7
        nxt += 1 / rate[i]
    return fades(clunk + motor + clat * 0.8, 0.001, 0.8)


def choir_faint():
    t = tt(4.5); out = np.zeros_like(t)
    for f in (146.8, 174.6, 220.0, 293.7):   # a plain D minor chord, many slightly detuned voices
        for _ in range(5):
            fd = f * (1 + rng.normal(0, 0.004)); vib = 1 + 0.006 * np.sin(2 * np.pi * rng.uniform(4.5, 6) * t + rng.uniform(0, 6))
            ph = 2 * np.pi * np.cumsum(fd * vib) / SR
            out += sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 6))
    out = bp(out, 200, 1400) * np.sin(np.pi * np.clip(t / 4.5, 0, 1)) ** 2
    return lp(out, 1100) + bp(noise(4.5), 100, 600) * 0.05


SOUNDS = {'saw': (saw, 0.55), 'sawidle': (sawidle, 0.3), 'sawrev': (sawrev, 0.7), 'sew': (sew, 0.6), 'shred': (shred, 0.8),
          'intercom': (intercom, 0.5), 'hatch': (hatch, 0.7), 'gantry': (gantry, 0.5), 'pen': (pen, 0.45),
          'stamp': (stamp, 0.8), 'tram_depart': (tram_depart, 0.8), 'choir_faint': (choir_faint, 0.35)}


def main(core):
    out = {}
    os.makedirs(os.path.join(core, 'sfx'), exist_ok=True)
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
