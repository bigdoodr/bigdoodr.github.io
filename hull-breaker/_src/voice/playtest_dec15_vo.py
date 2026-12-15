"""Record the voice lines for the Dec 15, 2026 Part 1 playtest fixes (pack/playtest_dec15.py puts them in the packs).

    cd _src/voice && ln -s ~/kok kok && python3 playtest_dec15_vo.py [buck] [moss] [logs] [check]   (default: all)
    ASR_DIR=<sherpa-onnx-whisper-small.en> for the speech check where faster-whisper can't download its model.

- Buck: "Is that covered in flesh?" at the sewn door, a short "Says do not read aloud." and the Lorem ipsum line read
  the way Buck would read Latin (dollar sit, a meat), through the same BuckDSP as every Buck line. The DSP is plain
  JavaScript, so it runs in Node here (no browser needed); the result is the same as the voice lab's.
- Moss: the sewn door ("something that can cut through it") and the crew count, said once both halves of the pharmacy
  code are found (it used to be in Adeyemi's Ward 2 log, which now gives only its own half).
- Logs: Adeyemi's three Deck 04 logs at an ordinary pace. Her Deck 01 log is whispered because she was hiding; on
  Deck 04 she is at work, so she is half af_nicole and half af_sarah (less breath), a little quicker, with shorter
  pauses and no tremble. Whitcombe's last log is rewritten for the main theater and finishes its sentence.

Writes MP3s into _src/pack/dec15_raw/deck-04/{voice,logs} and speech-checks them into playtest_dec15_vo_report.json."""
import base64, json, os, re, shutil, subprocess, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__))
WHAT = set(sys.argv[1:]) or {'buck', 'moss', 'logs', 'check'}
sys.argv = [sys.argv[0], 'none']
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'pack'))
os.chdir(HERE)
import deck02_vo as V                      # noqa: E402
import deck03_vo as L3                     # noqa: E402
import numpy as np                         # noqa: E402

OUT = os.path.join(HERE, '..', 'pack', 'dec15_raw')
for d in ('deck-04/voice', 'deck-04/logs'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
pick = lambda d: {k: v for k, v in d.items() if not ONLY or k in ONLY}

LINES = json.load(open(os.path.join(HERE, '..', 'pack', 'playtest_dec15_lines.json')))
BUCK, MOSS, LOGS = LINES['buck'], LINES['moss'], LINES['logs']

# ---------------- Buck ----------------
# Pieces as in deck04_vo.py: text, ('ph', phonemes) or a pause in seconds.
V.BUCKSEG.update({
    'Is that covered in flesh?': ['Is that covered', .08, 'in flesh?'],
    'Says do not read aloud.': ['Says do not read aloud.'],
    # Read as English words: lore-em, ip-sum, dollar sit, a meat. The subtitle spells it properly so the joke lands.
    'Lorem... ipsum... dolor sit... amet? Close enough.': [('ph', 'lˈɔːɹ ˈɛm.', .92), .38, ('ph', 'ˈɪp sˈʌm.', .92), .42,
                                                            ('ph', 'dˈɑːlɚ sˈɪt.', .95), .4, ('ph', 'ə mˈiːt?', .9), .6, 'Close enough.'],
})
TAKES = int(os.environ.get('TAKES', '4'))


def buck_dsp(clips, texts):
    """BuckDSP.render in Node, from the voice lab page (the same code the lab and bake.py run in a browser)."""
    tpl = open(os.path.join(HERE, '..', 'pages', 'lab_template.html'), encoding='utf-8').read()
    dsp = re.search(r'<script id="dsp">(.*?)</script>', tpl, re.S).group(1)
    job = tempfile.mkdtemp()
    json.dump({'clips': clips, 'texts': texts, 'P': V.BUCK_VOICE}, open(os.path.join(job, 'in.json'), 'w'))
    js = dsp + """
const fs=require('fs');const J=JSON.parse(fs.readFileSync(process.argv[2]));
const out=J.clips.map((c,i)=>{const y=BuckDSP.render(BuckDSP.decodeClip(c),J.P,J.texts[i]);const b=Buffer.alloc(y.length*2);
  for(let k=0;k<y.length;k++)b.writeInt16LE(Math.max(-32767,Math.min(32767,Math.round(y[k]*32767))),k*2);return b.toString('base64');});
fs.writeFileSync(process.argv[3],JSON.stringify(out));"""
    open(os.path.join(job, 'dsp.js'), 'w').write(js)
    subprocess.run(['node', os.path.join(job, 'dsp.js'), os.path.join(job, 'in.json'), os.path.join(job, 'out.json')], check=True)
    return json.load(open(os.path.join(job, 'out.json')))


def record_buck():
    import stems
    stems.BUCKSEG.update(V.BUCKSEG)
    todo = pick(BUCK)
    names, texts = [], []
    for k, t in todo.items():
        for i in range(TAKES):   # BuckDSP seeds its grit from the text: trailing spaces give each take its own grit
            names.append((k, i)); texts.append(t + ' ' * i)
            if i: stems.BUCKSEG[t + ' ' * i] = stems.BUCKSEG.get(t, [t])
    out = buck_dsp([stems.dry(t, 'michael') for t in texts], texts)
    tmp = tempfile.mkdtemp()
    for (k, i), b64 in zip(names, out):
        w = wave.open(os.path.join(tmp, 'b.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(V.SR); w.writeframes(base64.b64decode(b64)); w.close()
        V.ff(os.path.join(tmp, 'b.wav'), os.path.join(tmp, f'{k}~{i}.mp3'), extra=['-c:a', 'libmp3lame', '-b:a', '56k'])
    for k, t in todo.items():
        takes = [os.path.join(tmp, f'{k}~{i}.mp3') for i in range(TAKES)]
        # the Latin is meant to be heard wrong, so its takes are judged on the plain words around it
        ref = 'close enough' if k == 'book2' else t
        best = min(takes, key=lambda p: V.wer(ref, hear(p)) if k != 'book2' else V.wer(ref, ' '.join(hear(p).split()[-2:])))
        shutil.copy(best, os.path.join(OUT, 'deck-04/voice', k + '.mp3')); print('buck', k)


# ---------------- Moss ----------------
V.PHFIX.append(('Okafor', 'ˈɑːkæfɚ', 'ˈɑːkəfə'))


def record_moss():
    V.RAW = tempfile.mkdtemp(); os.makedirs(os.path.join(V.RAW, 'deck-02/voice'))
    V.deck02.MOSS = dict(pick(MOSS))
    V.BUCK_ONLY = set()
    V.record_moss()
    for f in os.listdir(os.path.join(V.RAW, 'deck-02/voice')): shutil.copy(os.path.join(V.RAW, 'deck-02/voice', f), os.path.join(OUT, 'deck-04/voice', f))


# ---------------- logs ----------------
_K = None
def adeyemi_voice():
    global _K
    if _K is None: _K = .5 * L3.kokoro().get_voice_style('af_nicole') + .5 * L3.kokoro().get_voice_style('af_sarah')
    return _K


L3.VOICE.update({'NURSE T. ADEYEMI': 'adeyemi', 'CHIEF SURGEON DR. H. WHITCOMBE': 'bf_lily'})
L3.SPEED.update({'adeyemi': 1.06, 'bf_lily': .95})
L3.SAYFIX.append(('Whitcombe', 'Whit-cum'))
L3.SAYFIX.append(('Triage, night', 'Tree-ahzh. | Night'))   # Kokoro swallowed 'Triage' at the start of the tape
LOG_EMO = {'whitcombe_last': {-2: L3.SHAKY, -1: dict(L3.QUIET, breath=True)}}
GAP = {'adeyemi': .3}


def record_logs():
    orig = L3.kokoro().create
    def create(ph, voice=None, **kw):   # the blended voice is a style vector, not a name Kokoro knows
        return orig(ph, voice=adeyemi_voice() if voice == 'adeyemi' else voice, **kw)
    L3.kokoro().create = create
    L3.LANG = lambda v: 'en-us' if v == 'adeyemi' else ('en-gb' if v[0] == 'b' else 'en-us')
    for lid, Lg in pick(LOGS).items():
        v = L3.VOICE[Lg['speaker']]
        y = L3.paced(Lg['text'], v, LOG_EMO.get(lid), gap=GAP.get(v, .48))
        L3.to_mp3(L3.tape(y), os.path.join(OUT, 'deck-04/logs', lid + '.mp3'))
        print('log', lid, v)


# ---------------- speech check ----------------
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
    if '_M' not in globals(): _M = WhisperModel('small.en', device='cpu', compute_type='int8')
    segs, _ = _M.transcribe(V.pcm16k(p), beam_size=5, language='en'); return ' '.join(s.text.strip() for s in segs)


def check():
    rep = {}
    items = [(f'deck-04/voice/{k}.mp3', t) for k, t in pick({**BUCK, **MOSS}).items()]
    items += [(f'deck-04/logs/{k}.mp3', Lg['text']) for k, Lg in pick(LOGS).items()]
    for rel, t in items:
        p = os.path.join(OUT, rel)
        if not os.path.exists(p): continue
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
        heard = hear(p); e = V.wer(t, heard); rep[rel] = {'wer': round(e, 3), 'seconds': round(dur, 2), 'text': t, 'heard': heard}
        print(f'{e:5.2f} {dur:5.2f}s {rel}  heard: {heard}' + ('  <-- check' if e > .12 else ''))
    json.dump(rep, open(os.path.join(HERE, 'playtest_dec15_vo_report.json'), 'w'), indent=1)


if 'buck' in WHAT: record_buck()
if 'moss' in WHAT: record_moss()
if 'logs' in WHAT: record_logs()
if 'check' in WHAT: check()
