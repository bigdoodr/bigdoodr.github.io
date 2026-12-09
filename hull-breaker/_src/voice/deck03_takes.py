"""Put volunteer takes of Deck 03 logs through the same recorder treatment as the Kokoro logs.

    python3 deck03_takes.py [--gain=DB] [--out=DIR] <log_id>=<take.mp3|wav> [...]      e.g. agro_a_harvest=~/Downloads/log5-take2.mp3

--gain lowers (or raises) the finished log after the recorder chain's loudness normalization (default -4 dB, which
Casey picked by ear to sit level with the Kokoro logs); --out writes
somewhere else, for trying levels side by side.

Each take is folded to mono, trimmed to the voice (a little room tone kept at each end), then given the
tape clicks, hiss and RECORDER chain from deck03_vo.py, and written to deck03_raw/deck-03/logs/<log_id>.mp3,
where build_deck03.py picks it up. The voice itself is not pitched, sped up or cut: the take is the performance.
Log numbers in the volunteer scripts count from 1 in deck03_logs.json order (log 5 = agro_a_harvest, 7 = agro_a_regrowth).

Takes so far (Colby as Sr. Agronomist H. Lindqvist, Dec 8, 2026): log 5 and log 7, take 2 of each."""
import os, subprocess, sys
import numpy as np

opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--'))
pairs = [a.split('=', 1) for a in sys.argv[1:] if not a.startswith('--')]
GAIN = float(opts.get('gain', -4))   # Casey's pick by ear (Dec 8): real voices sound louder than Kokoro at the same LUFS
sys.argv = sys.argv[:1] + ['none']   # load deck03_vo's helpers without recording anything
import deck03_vo as vo  # noqa: E402

SR = vo.SR
for lid, src in pairs:
    assert lid in vo.LOGS and vo.LOGS[lid]['speaker'] not in vo.VOICE, f'{lid} is not a volunteer log'
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.expanduser(src), '-ac', '1', '-ar', str(SR),
                          '-af', 'highpass=f=70', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(np.float64)
    env = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); on = np.where(env > env.max() * .03)[0]
    a = a[max(0, on[0] - int(SR * .12)):min(len(a), on[-1] + int(SR * .25))]
    f = int(SR * .03); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    y = vo.tape(a / np.abs(a).max())
    d = opts.get('out') or os.path.join(vo.RAW, 'deck-03/logs'); os.makedirs(d, exist_ok=True); out = os.path.join(d, lid + '.mp3')
    vo.sf.write('/tmp/v3.wav', y / (np.abs(y).max() + 1e-9) * .95, SR)   # vo.to_mp3, plus the gain after loudnorm
    vo.ff('/tmp/v3.wav', out, vo.RECORDER + (f',volume={GAIN}dB' if GAIN else ''), ['-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '32k'])
    print(lid, f'{len(a) / SR:.1f}s voice, gain {GAIN:+g} dB ->', out)
