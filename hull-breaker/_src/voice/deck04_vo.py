"""Record Deck 04's voices with the established pipelines.

    cd _src/voice && ln -s ~/kok kok && python3 deck04_vo.py [buck] [moss] [okafor] [dispatch] [logs] [check]   (default: all)
    ONLY=id,id python3 deck04_vo.py buck check      (redo some lines)

- Buck: BUCK-VOICE through the voice lab's BuckDSP (deck02_vo.record_buck), TAKES takes each with different grit seeds,
  the one speech recognition hears best kept (as deck03_lines_vo.py).
- Moss: af_bella on the radio (deck02_vo.record_moss).
- Okafor in person: bf_emma (her cast voice) through the lab intercom: band-limited, a small speaker box and a glass slap,
  no tape (she is live, not a recording). Her relay and logs stay on the recorder filter.
- Dispatch: bf_alice, clean (as the Deck 01 order).
- Logs: deck03_vo.py's recorder recipe. Adeyemi af_nicole, Sable bm_george, Okafor bf_emma, Whitcombe bf_lily (reserve,
  new for Deck 04). Reyes and Brandt are volunteers: their logs stay placeholders until the takes arrive.

Writes MP3s into _src/pack/deck04_raw/{deck-04/voice, deck-04/logs, core/voice}, where build_deck04.py picks them up,
then speech-checks everything into deck04_vo_report.json."""
import json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
WHAT = set(sys.argv[1:]) or {'buck', 'moss', 'okafor', 'dispatch', 'logs', 'check'}
sys.argv = [sys.argv[0], 'none']          # import the older recorders without running their own jobs
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'pack'))
import deck02_vo as V                      # noqa: E402
import deck03_vo as L3                     # noqa: E402
import deck04                              # noqa: E402
import numpy as np                         # noqa: E402

OUT = os.path.join(HERE, '..', 'pack', 'deck04_raw')
for d in ('deck-04/voice', 'deck-04/logs', 'core/voice'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
pick = lambda d: {k: v for k, v in d.items() if not ONLY or k in ONLY}

# ---------------- Buck ----------------
# Pauses are real silence between separately recorded pieces (punctuation makes none).
V.BUCKSEG.update({
    "Bedside manner. Let's see if they take my insurance.": ['Bedside manner.', .5, "Let's see if they take my insurance."],
    'Storage. Sure. Gorgon keeps a whole lab in storage.': ['Storage.', .35, 'Sure.', .45, 'Gorgon keeps a whole lab in storage.'],
    'Need the code. Somebody wrote it down. Somebody always does.': ['Need the code.', .45, 'Somebody wrote it down.', .35, 'Somebody always does.'],
    "Glows green. That's either medicine or a lawsuit.": ['Glows green.', .45, "That's either medicine or a lawsuit."],
    'Says do not read aloud. First sensible paperwork on this ship.': ['Says do not read aloud.', .5, 'First sensible paperwork on this ship.'],
    'Lorem... ipsum... something. Close enough.': ['Lorem.', .4, 'Ipsum.', .4, 'Something.', .5, 'Close enough.'],
    'Buck Hammersmith. Gorgon Repossession.': ['Buck Hammersmith.', .4, ('ph', 'ɡˈɔːɹɡən ɹˌiːpəzˈɛʃən.')],
    'Account stays open, Doc.': ['Account stays open,', .2, ('ph', 'dˈɑːk!')],
    "Ship's repossessed.": [('ph', 'ʃˈɪps ɹˌiːpəzˈɛst.')],
    "Now that's what I call a hands-on approach.": ["Now that's what I call", .1, 'a hands-on approach.'],
    "Late fee's on Gorgon.": ["Late fee's on Gorgon."],
})
BUCK = {**{k: (t, 'deck-04/voice') for k, t in deck04.LINES.items()}, **{k: (t, 'core/voice') for k, t in deck04.CORE_LINES.items()}}
BUCK = pick(BUCK)
TAKES = int(os.environ.get('TAKES', '4'))

_M = None
def model():
    global _M
    if _M is None:
        from faster_whisper import WhisperModel
        _M = WhisperModel('small.en', device='cpu', compute_type='int8')
    return _M


_S = None
def hear(p):
    """faster-whisper small.en, or the same Whisper small.en through sherpa-onnx (from its GitHub release) where the
    Hugging Face download is blocked (cloud sessions): set ASR_DIR to the unpacked sherpa-onnx-whisper-small.en folder."""
    global _S
    d = os.environ.get('ASR_DIR')
    if d:
        import sherpa_onnx
        if _S is None:
            _S = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{d}/small.en-encoder.int8.onnx', decoder=f'{d}/small.en-decoder.int8.onnx',
                                                           tokens=f'{d}/small.en-tokens.txt', language='en', task='transcribe')
        st = _S.create_stream(); st.accept_waveform(16000, V.pcm16k(p)); _S.decode_stream(st)
        return st.result.text.strip()
    segs, _ = model().transcribe(V.pcm16k(p), beam_size=5, language='en'); return ' '.join(s.text.strip() for s in segs)


def use_local_chromium():
    """Cloud sessions have Chromium but not the build this Python Playwright expects: point it at the one there is."""
    import glob, playwright.async_api as pa
    exe = sorted(glob.glob('/opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell'))
    if not exe or getattr(pa.BrowserType.launch, '_hb', False): return
    orig = pa.BrowserType.launch
    async def launch(self, *a, **k):
        k.setdefault('executable_path', exe[-1]); return await orig(self, *a, **k)
    launch._hb = True; pa.BrowserType.launch = launch


def record_buck():
    use_local_chromium()
    V.RAW = tempfile.mkdtemp()
    for d in ('deck-04/voice', 'core/voice'): os.makedirs(os.path.join(V.RAW, d))
    # BuckDSP seeds its grit from the text: TAKES seeds per line (trailing spaces, which Kokoro ignores), best one kept
    for t, _ in list(BUCK.values()):
        for i in range(1, TAKES):
            if t in V.BUCKSEG: V.BUCKSEG[t + ' ' * i] = V.BUCKSEG[t]
    V.BUCK_LINES = {f'{k}~{i}': (t + ' ' * i, w) for k, (t, w) in BUCK.items() for i in range(TAKES)}
    V.BUCK_ONLY = set()
    V.record_buck()
    for k, (t, w) in BUCK.items():
        takes = [os.path.join(V.RAW, w, f'{k}~{i}.mp3') for i in range(TAKES)]
        best = min(takes, key=lambda p: V.wer(t, hear(p)))
        shutil.copy(best, os.path.join(OUT, w, k + '.mp3'))


# ---------------- Moss ----------------
V.PHFIX.append(('Okafor', 'ˈɑːkæfɚ', 'ˈɑːkəfə'))   # Moss says it close to Okafor's own "OCK-a-fuh" (Casey's pick, Nov 25)
MOSS_SAY = {'moss_downline': "Down line platform. Cryo's the next stop.", 'moss_final1': "Next stop's cryo. Twenty-eight hundred people asleep down there."}


def record_moss():
    V.RAW = tempfile.mkdtemp(); os.makedirs(os.path.join(V.RAW, 'deck-02/voice'))
    V.deck02.MOSS = {k: MOSS_SAY.get(k, t) for k, t in pick(deck04.MOSS).items()}
    V.BUCK_ONLY = set()
    V.record_moss()
    for f in os.listdir(os.path.join(V.RAW, 'deck-02/voice')): shutil.copy(os.path.join(V.RAW, 'deck-02/voice', f), os.path.join(OUT, 'deck-04/voice', f))


# ---------------- Okafor, live on the intercom ----------------
INTERCOM = ("highpass=f=280,lowpass=f=3900,equalizer=f=1200:t=q:w=1:g=4,equalizer=f=2600:t=q:w=2:g=-3,aecho=0.8:0.6:11|23:0.22|0.12,"
            "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3,loudnorm=I=-16:TP=-1.5")
OK_EMO = {'okafor_stay': {-1: L3.QUIET}, 'okafor_final': {-1: {'breathy': .12, 'gain': .92}}, 'okafor_samples0': {-1: L3.QUIET}}


def record_okafor():
    for k, t in pick(deck04.OKAFOR).items():
        y = L3.paced(t, 'bf_emma', OK_EMO.get(k), gap=.42)
        y = y / np.abs(y).max() * .85
        pad = np.zeros(int(L3.SR * .08)); y = np.concatenate([pad, y, pad * 2])
        L3.sf.write('/tmp/ok.wav', y, L3.SR)
        L3.ff('/tmp/ok.wav', os.path.join(OUT, 'deck-04/voice', k + '.mp3'), INTERCOM, ['-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '40k'])
        print('okafor', k)


def record_dispatch():
    for k, t in pick(deck04.DISPATCH).items():
        y = V.paced(t, 'bf_alice', 'en-gb', 0.95, gap=.4)
        V.to_mp3(y, os.path.join(OUT, 'deck-04/voice', k + '.mp3'), 'loudnorm=I=-16:TP=-1.5', br='56k')
        print('dispatch', k)


# ---------------- logs ----------------
LOGS = json.load(open(os.path.join(HERE, '..', 'pack', 'deck04_logs.json')))
L3.VOICE.update({'NURSE T. ADEYEMI': 'af_nicole', 'CHIEF SURGEON DR. H. WHITCOMBE': 'bf_lily'})
L3.SPEED.update({'af_nicole': 1.0, 'bf_lily': .95})
L3.SAYFIX.append(('Whitcombe', 'Whit-cum'))
L3.SAYFIX.append(('Triage, night', 'Tree-ahzh. | Night'))   # Kokoro swallowed 'Triage' at the start of the tape
LOG_EMO = {
    'adeyemi_ward2': {-1: L3.SHAKY},
    'whitcombe_last': {-2: L3.SHAKY, -1: dict(L3.QUIET, breath=True)},
    'okafor_choir': {-1: L3.QUIET},
    'reyes_sewing': {-1: L3.SHAKY},
}


def record_logs():
    for lid, Lg in pick(LOGS).items():
        v = L3.VOICE.get(Lg['speaker'])
        if not v or lid in deck04.VOLUNTEER_LOGS: print('volunteer', lid); continue
        L3.to_mp3(L3.tape(L3.paced(Lg['text'], v, LOG_EMO.get(lid))), os.path.join(OUT, 'deck-04/logs', lid + '.mp3'))
        print('log', lid, v)


def check():
    rp = os.path.join(HERE, 'deck04_vo_report.json'); rep = json.load(open(rp)) if ONLY and os.path.exists(rp) else {}
    items = [(os.path.join(w, k + '.mp3'), t) for k, (t, w) in BUCK.items()]
    items += [(f'deck-04/voice/{k}.mp3', t) for k, t in pick({**deck04.MOSS, **deck04.OKAFOR, **deck04.DISPATCH}).items()]
    items += [(f'deck-04/logs/{k}.mp3', Lg['text']) for k, Lg in pick(LOGS).items() if k not in deck04.VOLUNTEER_LOGS]
    for rel, t in items:
        p = os.path.join(OUT, rel)
        if not os.path.exists(p): continue
        heard = hear(p); e = V.wer(t, heard); rep[rel] = {'wer': round(e, 3), 'text': t, 'heard': heard}
        print(f'{e:5.2f} {rel}  heard: {heard}' + ('  <-- check' if e > .12 else ''))
    json.dump(rep, open(rp, 'w'), indent=1)


if 'buck' in WHAT: record_buck()
if 'moss' in WHAT: record_moss()
if 'okafor' in WHAT: record_okafor()
if 'dispatch' in WHAT: record_dispatch()
if 'logs' in WHAT: record_logs()
if 'check' in WHAT: check()
