"""Record the voices of the playtest Decks 05 to 12 (packs-dev) with the established pipelines.

    cd _src/voice && ln -s ~/kok kok
    ASR_DIR=~/sherpa-onnx-whisper-small.en python3 dev_vo.py [05,06,...] [buck] [moss] [dispatch] [speakers] [logs] [check]
    ONLY=id,id python3 dev_vo.py 07 buck          (redo some lines)

Writes MP3s into _src/pack/dev_raw/deck-NN/{voice,logs}. build_dev.py takes a recorded file where there is one and a
silent placeholder where there isn't, so a deck can be re-recorded piece by piece.

- Buck: BUCK-VOICE through the voice lab's BuckDSP, as deck04_vo.py, but the lab's code runs in Node (buckdsp.mjs) rather
  than headless Chromium, so no browser is needed. TAKES takes a line (the grit seed comes from the text), the one speech
  recognition hears best kept. A line of two or more sentences is recorded a sentence at a time with real pauses between
  (BUCKSEG), as the hand-tuned Part 1 lines are.
- Moss: af_bella on the radio (deck02_vo.record_moss). Dispatch: bf_alice, clean (as Decks 01 and 04).
- Logs: deck03_vo.py's recorder recipe. Speakers from Part 1 keep their Deck 01 to 04 voices; new speakers are cast in
  CAST below (first casting, Dec 19: easy to change, then re-run `logs` for that deck). UNKNOWN is Deck 01's container
  treatment (slowed, echoing, a faint choir); the Lienholder is pitched down with a long echo.
- check: Whisper small.en (sherpa-onnx with ASR_DIR, else faster-whisper) hears every file back; dev_vo_report.json.
"""
import base64, json, os, re, shutil, subprocess, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[1:]
DECKS = [a for a in ARGS if re.fullmatch(r'\d\d(,\d\d)*', a)]
DECKS = DECKS[0].split(',') if DECKS else ['05', '06', '07', '08', '09', '10', '11', '12']
WHAT = {a for a in ARGS if not re.fullmatch(r'\d\d(,\d\d)*', a)} or {'buck', 'moss', 'dispatch', 'speakers', 'logs', 'check'}
sys.argv = [sys.argv[0], 'none']          # import the older recorders without running their own jobs
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'pack')); sys.path.insert(0, os.path.join(HERE, '..', 'level'))
import deck02_vo as V                      # noqa: E402
import deck03_vo as L3                     # noqa: E402
import numpy as np                         # noqa: E402
os.chdir(HERE)

OUT = os.path.join(HERE, '..', 'pack', 'dev_raw')
# The older recorders write through fixed temp files: give this run its own, so two runs at once can't swap each
# other's takes (Dec 19: two parallel runs did exactly that).
TMP = tempfile.mkdtemp(prefix='dev_vo_')


def _v_to_mp3(y, out, af, br='32k'):
    V.sf.write(os.path.join(TMP, 'v.wav'), y / (np.abs(y).max() + 1e-9) * .95, SR)
    V.ff(os.path.join(TMP, 'v.wav'), out, af, ['-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', br])


def _l3_to_mp3(y, out):
    L3.sf.write(os.path.join(TMP, 'v3.wav'), y / (np.abs(y).max() + 1e-9) * .95, SR)
    L3.ff(os.path.join(TMP, 'v3.wav'), out, L3.RECORDER, ['-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '32k'])


V.to_mp3, L3.to_mp3 = _v_to_mp3, _l3_to_mp3
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
TAKES = int(os.environ.get('TAKES', '4'))
SR = 24000
REPO = 'ɹˌiːpəzˈɛst'

# ---------------- casting ----------------
# Part 1's voices (logs_vo.py, deck02_vo.py, deck03_vo.py, deck04_vo.py) for anyone who spoke before.
L3.VOICE.update({
    'CAPT. I. VARGA': 'af_kore', 'FIRST OFFICER K. SHAW': 'af_nova', 'SGT. D. PRUITT': 'am_fenrir', 'TECH S. VOLKOV': 'am_liam',
    'CHIEF ENGINEER B. TANAKA': 'bm_daniel', 'LOADER M. IBARRA': 'am_onyx', 'CARGO MASTER J. RHEE': 'af_sarah',
    'DR. N. OKAFOR': 'bf_emma', 'CORWIN SABLE, GORGON LIAISON': 'bm_george', 'MOSS': 'af_bella', 'UNKNOWN': 'bm_lewis',
})
# New speakers (Dec 19 first casting). Kokoro has 28 English voices, so a few minor parts share a voice with a minor
# Part 1 part several decks away.
CAST = {
    'CRYO TECH A. KOWALCZYK': 'af_river', 'VAULT MEDIC P. ANSARI': 'af_aoede', 'MANIFEST // CONTAINER 09': 'af_alloy',
    'SHIFT FOREMAN G. DUNLEAVY': 'am_santa', 'CORPORAL T. REYES': 'am_puck', 'GUARD E. OKORO': 'am_eric',
    'HUMAN RESOURCES': 'af_sky', 'RECEPTION // RECORDED GREETING': 'af_sky', 'RECORDS ARCHIVE // INDEX': 'bm_fable',
    'INTERN P. LANG': 'af_jessica', 'GEOLOGIST H. BRANDT-LEE': 'bf_isabella', 'MINE FOREMAN R. OYELARAN': 'am_adam',
    'MINER J. OKONKWO': 'am_echo', 'SMELTER TECH A. NAVARRO': 'af_heart', 'ASSAY LAB // SAMPLE 4471': 'af_alloy',
    'COOK L. PETROSYAN': 'af_nicole', 'THE LIENHOLDER': 'bm_lewis',
}
L3.VOICE.update(CAST)
L3.SPEED.update({'af_kore': .95, 'af_nova': .94, 'am_fenrir': .96, 'am_liam': 1.04, 'bm_daniel': .95, 'am_onyx': .98, 'af_sarah': 1.07,
                 'af_bella': 1.04, 'bm_lewis': .88, 'af_river': 1.0, 'af_aoede': .97, 'af_alloy': .98, 'am_santa': .96, 'am_puck': 1.02,
                 'am_eric': 1.0, 'af_sky': 1.0, 'bm_fable': .94, 'af_jessica': .98, 'bf_isabella': .92, 'am_adam': .97, 'am_echo': 1.0,
                 'af_heart': .95, 'af_nicole': 1.0})
MACHINE = {'MANIFEST // CONTAINER 09', 'HUMAN RESOURCES', 'RECEPTION // RECORDED GREETING', 'RECORDS ARCHIVE // INDEX', 'ASSAY LAB // SAMPLE 4471'}
L3.SAYFIX.extend([('Kowalczyk', 'Ko-VAHL-chick'), ('Oyelaran', 'Oy-eh-LAH-rahn'), ('Okonkwo', 'Oh-KONK-woh'),
                  ('Petrosyan', 'Peh-troh-SYAN'), ('Dunleavy', 'Dun-LEE-vee')])
V.PHFIX.append(('Okafor', 'ˈɑːkæfɚ', 'ˈɑːkəfə'))   # Moss says it close to Okafor's own "OCK-a-fuh" (Casey's pick, Nov 25)


def deck(n):
    m = __import__('deck' + n)
    return m


def pick(d): return {k: v for k, v in d.items() if not ONLY or k in ONLY}


def out_dir(n, kind):
    p = os.path.join(OUT, f'deck-{n}', kind); os.makedirs(p, exist_ok=True); return p


# ---------------- hearing ----------------
_S = None
def hear(p):
    global _S
    d = os.environ.get('ASR_DIR')
    if d:
        import sherpa_onnx
        if _S is None:
            _S = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{d}/small.en-encoder.int8.onnx', decoder=f'{d}/small.en-decoder.int8.onnx',
                                                           tokens=f'{d}/small.en-tokens.txt', language='en', task='transcribe')
        st = _S.create_stream(); st.accept_waveform(16000, V.pcm16k(p)); _S.decode_stream(st)
        return st.result.text.strip()
    from faster_whisper import WhisperModel
    global _M
    _M = globals().get('_M') or WhisperModel('small.en', device='cpu', compute_type='int8')
    segs, _ = _M.transcribe(V.pcm16k(p), beam_size=5, language='en'); return ' '.join(s.text.strip() for s in segs)


# ---------------- Buck ----------------
def seg(text):
    """A Buck line a sentence at a time, with Part 1's pauses; 'repossess…' in Buck's own phonemes."""
    ss = V.sentences(text.replace('Rhee', 'Ree'))   # Kokoro read "Rhee's card" as "three's car"
    parts = []
    for i, s in enumerate(ss):
        if i: parts.append(.5 if i == len(ss) - 1 else .4)
        if re.search(r'repossessed', s, re.I):
            s = s.replace('Repossessed', 'repossessed')
            parts.append(('ph', _phon(s).replace('ɹᵻpəzˈɛst', REPO).replace('ɹiːpəzˈɛst', REPO)))
        else:
            parts.append(s)
    return parts


_K = None
def _phon(s):
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro
        _K = Kokoro('kok/kokoro-v1.0.onnx', 'kok/voices-v1.0.bin')
    return _K.tokenizer.phonemize(s, 'en-us')


def record_buck(n):
    import stems
    d = deck(n)
    lines = pick(d.LINES)
    if not lines: return
    od = out_dir(n, 'voice')
    jobs = []   # (id, take, text with the take's trailing spaces)
    for k, t in lines.items():
        sg = seg(t)
        for i in range(TAKES):
            tt = t + ' ' * i
            if len(sg) > 1 or isinstance(sg[0], tuple): stems.BUCKSEG[tt] = sg
            jobs.append((k, i, tt))
    clips = [stems.dry(tt, 'michael') for _, _, tt in jobs]
    tmp = tempfile.mkdtemp()
    json.dump({'clips': clips, 'texts': [tt for _, _, tt in jobs], 'P': V.BUCK_VOICE}, open(os.path.join(tmp, 'in.json'), 'w'))
    subprocess.run(['node', os.path.join(HERE, 'buckdsp.mjs'), os.path.join(tmp, 'in.json'), os.path.join(tmp, 'out.json')], check=True)
    pcm = json.load(open(os.path.join(tmp, 'out.json')))
    takes = {}
    for (k, i, tt), b64 in zip(jobs, pcm):
        w = wave.open(os.path.join(tmp, 'b.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(base64.b64decode(b64)); w.close()
        p = os.path.join(tmp, f'{k}~{i}.mp3')
        V.ff(os.path.join(tmp, 'b.wav'), p, extra=['-c:a', 'libmp3lame', '-b:a', '56k'])
        takes.setdefault(k, []).append(p)
    for k, ps in takes.items():
        best = min(ps, key=lambda p: V.wer(lines[k], hear(p)))
        shutil.copy(best, os.path.join(od, k + '.mp3')); print('buck', n, k)
    shutil.rmtree(tmp)


# ---------------- Moss and Dispatch ----------------
def record_moss(n):
    d = deck(n); od = out_dir(n, 'voice')
    for k, t in pick(getattr(d, 'MOSS', {})).items():
        y = V.paced(t, 'af_bella', 'en-us', 1.04, gap=.32)
        y = y / np.abs(y).max() * .85
        fade = int(SR * .012); y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
        key = V.squelch(int(SR * .12), .3); tail = V.squelch(int(SR * .1), .22)
        y = np.concatenate([key, np.zeros(int(SR * .06)), y, np.zeros(int(SR * .08)), tail, np.zeros(int(SR * .03))])
        hiss = V.bp(V.rng.standard_normal(len(y)), 500, 3200, SR); y += hiss / np.abs(hiss).max() * .008
        V.to_mp3(y, os.path.join(od, k + '.mp3'), V.RADIO, '40k'); print('moss', n, k)
    # Dec 21: Moss in person (Deck 06's moss_meet): the same voice, clean, no radio
    for k, t in pick(getattr(d, 'MOSS_LIVE', {})).items():
        y = V.paced(t, 'af_bella', 'en-us', 1.04, gap=.32)
        y = np.concatenate([np.zeros(int(SR * .05)), y / np.abs(y).max() * .9, np.zeros(int(SR * .1))])
        V.to_mp3(y, os.path.join(od, k + '.mp3'), 'loudnorm=I=-16:TP=-1.5', '56k'); print('moss live', n, k)


def record_dispatch(n):
    d = deck(n); od = out_dir(n, 'voice')
    for k, t in pick(getattr(d, 'DISPATCH', {})).items():
        y = V.paced(t, 'bf_alice', 'en-gb', 0.95, gap=.4)
        V.to_mp3(y, os.path.join(od, k + '.mp3'), 'loudnorm=I=-16:TP=-1.5', br='56k'); print('dispatch', n, k)


# ---------------- engine 1.12's new speakers (deck VOICED) ----------------
# Rhee on the radio like Moss; Pruitt and Sable in person, clean; Nine speaks through Ibarra's voice (Container Nine's log
# treatment), and its last words are a faint chorus; the Lienholder is the treatment of its log.
SPEAKER_VOICE = {'rhee': 'af_sarah', 'pruitt': 'am_fenrir', 'sable': 'bm_george', 'nine': 'am_onyx', 'lienholder': 'bm_lewis'}


# Rhee just out of her pod (Dec 30, Casey's note): af_sarah with a good part of the breathier af_nicole in it, slowed right
# down, a sentence at a time with a breath before the frightened ones. Per line: (sentence, speed, fx, pause after).
RHEE_WAKE = {
    'rhee_wake1': [("You're...", .8, {'breathy': .2, 'gain': .66}, .4), ("you're not Pruitt.", .86, {'breathy': .15, 'gain': .78}, .4),
                   ("Good.", .86, {'breathy': .18, 'gain': .74}, .55), ("Pruitt isn't Pruitt anymore.", .88, {'trem': (6, .14), 'breathy': .14, 'gain': .84}, 0)],
    'rhee_wake2': [("Take my red card.", .88, {'breathy': .15, 'gain': .8}, .35), ("My lockers go straight through to the yard.", .94, {'breathy': .12, 'gain': .84}, .5),
                   ("Don't open container nine.", .88, {'trem': (6, .16), 'breathy': .13, 'gain': .88}, .45), ("Please.", .8, {'trem': (6.5, .18), 'breathy': .24, 'gain': .7}, 0)],
}


def rhee_live(k):
    kk = L3.kokoro(); mix = kk.get_voice_style('af_sarah') * .62 + kk.get_voice_style('af_nicole') * .38
    parts = [L3.breath(SR, .5, .16), np.zeros(int(SR * .08))]
    for i, (s, speed, fx, gap) in enumerate(RHEE_WAKE[k]):
        if i and fx.get('trem'): parts += [L3.breath(SR, .35, .14), np.zeros(int(SR * .06))]
        a, _ = kk.create(kk.tokenizer.phonemize(s, 'en-us'), voice=mix, speed=speed, lang='en-us', is_phonemes=True)
        a = L3.trimx(a)
        if 'trem' in fx:
            f0, dp = fx['trem']; tt = np.arange(len(a)) / SR; a = a * (1 - dp * (.5 + .5 * np.sin(2 * np.pi * f0 * tt)))
        env = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); env /= env.max() + 1e-9
        a = a / np.abs(a).max() + fx['breathy'] * L3.whisp(a, SR) * np.sqrt(env)
        parts += [a / np.abs(a).max() * fx['gain'], np.zeros(int(SR * gap))]
    return np.concatenate(parts)


SCANNER = ('highpass=f=420,lowpass=f=3000,equalizer=f=1500:t=q:w=1.2:g=5,aecho=0.8:0.6:26|61|140:0.3|0.2|0.12,'
           'acompressor=threshold=-20dB:ratio=4:attack=3:release=90:makeup=4,loudnorm=I=-15:TP=-1.5')   # a wall speaker in an empty hall


def record_speakers(n):
    d = deck(n); od = out_dir(n, 'voice')
    for k, (sp, t) in pick(getattr(d, 'VOICED', {})).items():
        if sp == 'rhee_live':
            V.to_mp3(rhee_live(k), os.path.join(od, k + '.mp3'), 'loudnorm=I=-18:TP=-1.5', '56k'); print('speaker', n, k, sp); continue
        if sp == 'scanner':
            y = np.concatenate([L3.paced(t, 'af_sky', None, gap=.3), np.zeros(int(SR * .5))])
            V.to_mp3(y, os.path.join(od, k + '.mp3'), SCANNER, '56k'); print('speaker', n, k, sp); continue
        v = SPEAKER_VOICE[sp]
        y = L3.paced(t, v, None, gap=.36)
        if sp == 'rhee':
            y = y / np.abs(y).max() * .85
            key = V.squelch(int(SR * .12), .3); tail = V.squelch(int(SR * .1), .22)
            y = np.concatenate([key, np.zeros(int(SR * .06)), y, np.zeros(int(SR * .08)), tail, np.zeros(int(SR * .03))])
            hiss = V.bp(V.rng.standard_normal(len(y)), 500, 3200, SR); y += hiss / np.abs(hiss).max() * .008
            V.to_mp3(y, os.path.join(od, k + '.mp3'), V.RADIO, '40k')
        else:
            if sp == 'nine' and 'warm' in t:   # a chorus: three voices together, very faint
                parts = [L3.paced(t, w, None, gap=.36) for w in ('am_onyx', 'bf_emma', 'af_bella')]
                m = max(len(q) for q in parts); y = sum(np.pad(q / np.abs(q).max(), (0, m - len(q))) for q in parts)
            if sp == 'nine': y = unknown(y)
            if sp == 'lienholder': y = lienholder(y)
            y = np.concatenate([np.zeros(int(SR * .05)), y / np.abs(y).max(), np.zeros(int(SR * .1))])
            V.to_mp3(y, os.path.join(od, k + '.mp3'), 'loudnorm=I=-16:TP=-1.5', br='56k')
        print('speaker', n, k, sp)


# ---------------- logs ----------------
def spoken(t):
    return re.sub(r'\s+', ' ', re.sub(r'\([^)]*\)\s*', '', t)).strip()


def unknown(y):
    """Deck 01's container treatment: slowed, echoing, a faint wordless choir underneath."""
    sf, sr = L3.sf, SR
    sf.write(os.path.join(TMP, 'c.wav'), y / np.abs(y).max(), sr)
    L3.ff(os.path.join(TMP, 'c.wav'), os.path.join(TMP, 'c2.wav'), 'asetrate=%d,aresample=%d,aecho=0.8:0.7:90|210|380:0.3|0.18|0.1,tremolo=f=4.5:d=0.25' % (int(sr * .93), sr))
    z, _ = sf.read(os.path.join(TMP, 'c2.wav')); z = np.pad(z, (int(sr * 1.2), int(sr * 1.2)))
    tt = np.arange(len(z)) / sr; choir = np.zeros_like(z)
    for f0, ph in [(196, 0), (233.1, 1.3), (293.7, 2.1), (392, .7)]:
        vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * tt + ph); choir += np.sin(2 * np.pi * np.cumsum(f0 * vib) / sr) * (.5 + .5 * np.sin(2 * np.pi * .13 * tt + ph))
    choir = L3.bp(choir, 150, 1200, sr); choir /= np.abs(choir).max()
    return z / np.abs(z).max() + choir * .09


def lienholder(y):
    """The Lienholder: pitched down a little, slowed a little, a dark echo and a low drone under it (kept mild, so the words stay clear)."""
    sf, sr = L3.sf, SR
    sf.write(os.path.join(TMP, 'l.wav'), y / np.abs(y).max(), sr)
    L3.ff(os.path.join(TMP, 'l.wav'), os.path.join(TMP, 'l2.wav'), 'asetrate=%d,aresample=%d,atempo=1.12,lowpass=f=3400,aecho=0.8:0.7:140|330:0.28|0.16' % (int(sr * .84), sr))
    z, _ = sf.read(os.path.join(TMP, 'l2.wav')); z = np.pad(z, (int(sr * .6), int(sr * 1.6)))
    tt = np.arange(len(z)) / sr; drone = np.zeros_like(z)
    for f0, ph in [(55, 0), (82.4, 1.1), (110, 2.3)]: drone += np.sin(2 * np.pi * f0 * tt + ph) * (.6 + .4 * np.sin(2 * np.pi * .09 * tt + ph))
    drone /= np.abs(drone).max()
    return z / np.abs(z).max() + drone * .05


def record_logs(n):
    d = deck(n); od = out_dir(n, 'logs')
    for lid, speaker, text in d.LOGS:
        if ONLY and lid not in ONLY: continue
        v = L3.VOICE.get(speaker)
        if not v: print('no voice for', speaker, lid); continue
        y = L3.paced(spoken(text), v, None, gap=.36 if speaker in MACHINE else .48)
        if speaker == 'UNKNOWN': y = unknown(y)
        if speaker == 'THE LIENHOLDER': y = lienholder(y)
        L3.to_mp3(L3.tape(y), os.path.join(od, lid + '.mp3')); print('log', n, lid, v)


# ---------------- check ----------------
def check():
    rp = os.path.join(HERE, 'dev_vo_report.json'); rep = json.load(open(rp)) if os.path.exists(rp) else {}
    for n in DECKS:
        d = deck(n)
        items = [(f'deck-{n}/voice/{k}.mp3', t) for k, t in {**d.LINES, **getattr(d, 'MOSS', {}), **getattr(d, 'MOSS_LIVE', {}), **getattr(d, 'DISPATCH', {}),
                                                              **{k: t for k, (_, t) in getattr(d, 'VOICED', {}).items()}}.items()]
        items += [(f'deck-{n}/logs/{k}.mp3', spoken(t)) for k, _, t in d.LOGS]
        for rel, t in items:
            if ONLY and os.path.basename(rel)[:-4] not in ONLY: continue
            p = os.path.join(OUT, rel)
            if not os.path.exists(p): continue
            heard = hear(p); e = V.wer(t, heard); rep[rel] = {'wer': round(e, 3), 'text': t, 'heard': heard}
            print(f'{e:5.2f} {rel}' + (f'  heard: {heard}  <-- check' if e > .15 else ''))
    json.dump(rep, open(rp, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    for n in DECKS:
        if 'buck' in WHAT: record_buck(n)
        if 'moss' in WHAT: record_moss(n)
        if 'dispatch' in WHAT: record_dispatch(n)
        if 'speakers' in WHAT: record_speakers(n)
        if 'logs' in WHAT: record_logs(n)
    if 'check' in WHAT: check()
