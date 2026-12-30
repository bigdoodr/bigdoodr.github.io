"""Assemble hull-breaker/packs-dev: the playtest build of Decks 05 to 12 on top of the live packs (engine 1.8).

    python3 build_dev.py [stage_dir] [--from ../../packs-1.8] [--decks 5,6,7,8]

Copies packs-1.8 (core and Decks 01 to 04, unchanged), adds the stand-in enemies and gear the new decks use to core
(data only: tuning numbers and flag items, version 1.7.50, still engine 1.8), and writes each new deck from its
deckNN.py. Voice lines and audio logs aren't recorded, so each one is a short silent placeholder and listed at the
end: this folder is for playtesting, never for release. The live packs folders are never written.

Casey can play it in the browser build with ?packs=<raw URL of this folder>/ (see DEV_DECKS.md).
"""
import hashlib, importlib, json, os, shutil, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'level'))
import devkit  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
args = [a for a in sys.argv[1:]]
def opt(name, default):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
SRC = os.path.abspath(opt('--from', os.path.join(ROOT, 'packs-1.8')))
DECKS = [int(n) for n in opt('--decks', '5,6,7,8,9,10,11,12').split(',')]
STAGE = os.path.abspath(args[0]) if args else os.path.join(ROOT, 'packs-dev')
LIVE = {os.path.join(ROOT, p) for p in ('packs', 'packs-1.3', 'packs-1.5', 'packs-1.6', 'packs-1.7', 'packs-1.8')}
assert STAGE != SRC and STAGE not in LIVE, 'refusing to overwrite live packs'
ENGINE, CORE_VERSION, DECK_VERSION = '1.8', '1.7.51', '0.1.0'   # core 1.7.51: the soundtrack, plus the hook and alt-fire tuning (engine 1.10, ignored by older)
BASE_URL = 'https://raw.githubusercontent.com/bigdoodr/bigdoodr.github.io/claude/hull-breaker-decks-05-12/hull-breaker/packs-dev/'
PLACEHOLDERS = []
RAW = os.path.join(HERE, 'dev_raw')   # recorded voices and logs (../voice/dev_vo.py); anything not recorded yet is a silent placeholder
RECORDED = []


def audio(pid, rel, dst, secs, label):
    src = os.path.join(RAW, pid, rel)
    if os.path.exists(src): os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst); RECORDED.append(label)
    else: silent(dst, secs); PLACEHOLDERS.append(label)

jload = lambda p: json.load(open(p, encoding='utf-8'))
def jsave(p, o): open(p, 'w', encoding='utf-8').write(json.dumps(o, indent=1, ensure_ascii=False) + '\n')


def silent(path, secs=.4):
    """A placeholder audio file (WAV bytes under the .mp3 name the pack refers to)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * int(8000 * secs))


if os.path.exists(STAGE): shutil.rmtree(STAGE)
shutil.copytree(SRC, STAGE)
core = os.path.join(STAGE, 'core')

# ---------------- core: stand-ins (numbers and flag items only) ----------------
tun = jload(os.path.join(core, 'tuning.json'))
for k, v in devkit.stand_in_enemies(tun['enemies']).items():
    assert k not in tun['enemies'], k
    tun['enemies'][k] = v
for k, v in devkit.STAND_IN_ITEMS.items():
    assert k not in tun['items'], k
    tun['items'][k] = v
# engine 1.10: the Repo Hook's tuning and the alt fires (an older engine reads only the torch's alt)
assert all(w['id'] != 'hook' for w in tun['weapons'])
tun['weapons'].append(devkit.HOOK)
for w in tun['weapons']:
    if w['id'] in devkit.ALTS: w['alt'] = devkit.ALTS[w['id']]
# Dec 19: each deck's own walls, floors, gear and props (art_dev.py), into core because the engine loads art from core only
import art_dev  # noqa: E402
for k, v in devkit.DECOR.items():
    assert k not in tun['decor'], k
    tun['decor'][k] = v
jsave(os.path.join(core, 'tuning.json'), tun)
art = jload(os.path.join(core, 'art.json'))
for key, defs in zip(('textures', 'floors', 'sprites'), art_dev.main(core)):
    for k, v in defs.items():
        assert k not in art[key], (key, k)
        art[key][k] = v
jsave(os.path.join(core, 'art.json'), art)
if devkit.ENGINE_113:   # Dec 21: the scores for the decks' cut scenes and movies (dev_music.py), into core's soundtrack
    import dev_music
    mus = jload(os.path.join(core, 'music.json'))
    for k, v in dev_music.T.items():
        assert k not in mus['tracks'], k
        mus['tracks'][k] = v
    with open(os.path.join(core, 'music.json'), 'w') as fh: fh.write(json.dumps(mus, separators=(',', ':')) + '\n')


def manifest(pid, extra):
    root = os.path.join(STAGE, pid); files = []
    for dp, _, fns in os.walk(root):
        for fn in sorted(fns):
            rel = os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, '/')
            if rel == 'manifest.json': continue
            b = open(os.path.join(dp, fn), 'rb').read(); files.append(dict(path=rel, bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))
    files.sort(key=lambda f: f['path'])
    m = dict(format=1, id=pid, **extra, bytes=sum(f['bytes'] for f in files), files=files)
    jsave(os.path.join(root, 'manifest.json'), m)
    return m, hashlib.sha256(open(os.path.join(root, 'manifest.json'), 'rb').read()).hexdigest()


# ---------------- decks ----------------
def build_deck(n):
    mod = importlib.import_module(f'deck{n:02d}')
    pid = f'deck-{n:02d}'
    d = os.path.join(STAGE, pid)
    os.makedirs(d)
    lv = mod.lv
    level = lv.write(os.path.join(d, 'level.json'), devkit.SECRET_TEX)
    if getattr(mod, 'ART', None):   # Dec 19: the deck's own look (art_dev.py), laid over the layout
        devkit.apply_art(mod.DECK['legend'], level, mod.ART)
        jsave(os.path.join(d, 'level.json'), level)
    if getattr(mod, 'FRONTS', None):   # engine 1.11 `fronts` (older engines ignore them): a panel shows only on the side it's used from
        walls = mod.DECK['legend']['walls']
        def plain(x, y):
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                w = walls.get(level['geo'][y + dy][x + dx])
                if w and not (w.get('use') or w.get('role') or w.get('light') or w.get('after')): return w['tex']
            return 'hull2'
        level['fronts'] = [dict(x=x, y=y, sides=sides, back=plain(x, y)) for x, y, sides in mod.FRONTS]
        jsave(os.path.join(d, 'level.json'), level)

    deck = dict(format=1, id=pid, **mod.DECK)
    if devkit.ENGINE_113:   # Dec 21: each scene's own score (dev_music.py; engine 1.9 reads deck music)
        import dev_music
        deck['music'] = {'track': pid, 'cutscenes': {k: v for k, v in dev_music.CUES.get(pid, {}).items() if k in deck.get('cutscenes', {})}}
    deck['achievements'] = [dict(a) for a in deck['achievements']]
    for a in deck['achievements']:
        if 'cond' in a: a['if'] = a.pop('cond')
        if a.get('line') is None: a.pop('line', None)
    if 'schematic' not in deck:   # Gorgon's copy of the map leaves the secret rooms off
        deck['schematic'] = {'hide': [[z['x1'] - 1, z['y1'] - 1, z['x2'] + 1, z['y2'] + 1] for z in lv.zones if z['secret']]}
    jsave(os.path.join(d, 'deck.json'), deck)

    dl = []
    for k, t in mod.ALL_LINES.items():
        f = f'voice/{k}.mp3'; audio(pid, f, os.path.join(d, f), .4, f'{pid} line: {k}')
        dl.append(dict(id=k, text=t, file=f) | ({'speaker': mod.SPEAKERS[k]} if k in mod.SPEAKERS else {}))
    jsave(os.path.join(d, 'lines.json'), {'lines': dl})

    placed = {p['log']: p for p in level['logs']}
    assert set(placed) == {lid for lid, _, _ in mod.LOGS}, (pid, 'logs placed vs written', set(placed) ^ {lid for lid, _, _ in mod.LOGS})
    logs = []
    for i, (lid, speaker, text) in enumerate(mod.LOGS):
        p = placed[lid]
        f = f'logs/{lid}.mp3'; audio(pid, f, os.path.join(d, f), .6, f'{pid} log: {lid}')
        logs.append(dict(id=lid, order=i + 1, header=f'LOG {i + 1:02d}', speaker=speaker, text=text, file=f, zone=lv.zone_at(p['x'], p['y'])))
    jsave(os.path.join(d, 'logs.json'), {'logs': logs})

    eng = getattr(mod, 'MIN_ENGINE', ENGINE)   # engine 1.10: a deck that needs a newer engine than the rest (Deck 07)
    if devkit.ENGINE_112 and getattr(mod, 'VOICED', None): eng = '1.12'   # the new speakers' lines are spoken (devkit.voiced)
    if devkit.ENGINE_113 and getattr(mod, 'SCENES_113', None): eng = devkit.SCENE_ENGINE[n]   # Dec 21: the story scenes and movies (scenes_dev.py)
    m, sha = manifest(pid, dict(kind='deck', deck=n, version=DECK_VERSION, minEngine=eng, title=mod.DECK['title'],
                                place=mod.DECK['place'], requires={'core': CORE_VERSION}))
    return dict(id=pid, kind='deck', version=DECK_VERSION, minEngine=eng, bytes=m['bytes'], manifest=f'{pid}/manifest.json',
                manifestSha256=sha, deck=n), mod


entries = {}
for n in DECKS:
    e, mod = build_deck(n); entries[n] = (e, mod)

old = jload(os.path.join(core, 'manifest.json'))
cm, csha = manifest('core', dict(kind='core', version=CORE_VERSION, minEngine=ENGINE, title=old['title']))
cat = jload(os.path.join(STAGE, 'catalog.json'))
cat['packs'] = [p for p in cat['packs'] if p['id'] != 'core']
cat['packs'].insert(0, dict(id='core', kind='core', version=CORE_VERSION, minEngine=ENGINE, bytes=cm['bytes'], manifest='core/manifest.json', manifestSha256=csha))
for n, (e, mod) in sorted(entries.items()):
    cat['packs'].append(e)
    for dd in cat['decks']:
        if dd['deck'] == n: dd['pack'] = e['id']; dd['blurb'] = mod.DECK.get('blurb', dd['blurb'])
cat['baseUrl'] = BASE_URL
jsave(os.path.join(STAGE, 'catalog.json'), cat)

print(f'staged {STAGE}: core {CORE_VERSION}, decks {", ".join(f"{n:02d}" for n in DECKS)} at {DECK_VERSION}, engine {ENGINE}')
print(f'{len(RECORDED)} recorded voice files, {len(PLACEHOLDERS)} silent audio placeholders' + (' (NOT shippable)' if PLACEHOLDERS else ''))
