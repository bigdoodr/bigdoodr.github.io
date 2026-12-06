"""Assemble a staging packs folder with Deck 04 in it (engine 1.8).

    python3 build_deck04.py <stage_dir> [--from ../../packs-1.7]

Copies packs-1.7 to <stage_dir>, then writes deck-04 from deck04.py and level/deck04/build_level.py, and adds
Deck 04's needs to core (the stitcher, the Orderly, the Head of Surgery, the Groovy and mix, the Re-Agent stims, the
Research Wing card, the book, the Inhibitor, new textures, sounds and lines) as core 1.6.0 / engine 1.8. Decks 01 to
03 are copied unchanged.

Art is drawn in code (art_deck04.py). Audio that isn't recorded yet is filled with placeholders and listed at the end,
so a staging folder is never mistaken for a release. Never point this at a live packs folder.
"""
import hashlib, json, os, shutil, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'level', 'deck04'))
import deck04, build_level, art_deck04, sfx_deck04  # noqa: E402

STAGE = os.path.abspath(sys.argv[1])
SRC = os.path.abspath(sys.argv[sys.argv.index('--from') + 1]) if '--from' in sys.argv else os.path.join(HERE, '..', '..', 'packs-1.7')
LIVE = {os.path.abspath(os.path.join(HERE, '..', '..', p)) for p in ('packs', 'packs-1.3', 'packs-1.5', 'packs-1.6', 'packs-1.7', 'packs-1.8')}
assert STAGE != SRC and STAGE not in LIVE, 'refusing to overwrite live packs'
ENGINE, VERSION = '1.8', '1.6.0'
DECK4_VERSION = '1.0.0'
PLACEHOLDERS = []
RAW = os.path.join(HERE, 'deck04_raw')   # recorded voice/logs and made sounds land here (see voice/ tools)

if os.path.exists(STAGE): shutil.rmtree(STAGE)
shutil.copytree(SRC, STAGE)
core, d4 = os.path.join(STAGE, 'core'), os.path.join(STAGE, 'deck-04')
for sub in ('voice', 'logs'): os.makedirs(os.path.join(d4, sub), exist_ok=True)
jload = lambda p: json.load(open(p, encoding='utf-8'))
def jsave(p, o): open(p, 'w', encoding='utf-8').write(json.dumps(o, indent=1, ensure_ascii=False) + '\n')


def silent(path, secs=.5):
    """A placeholder audio file (WAV bytes; the name keeps its .mp3 so references line up)."""
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b'\0\0' * int(22050 * secs))


def take(rel, dst, kind):
    src = os.path.join(RAW, rel)
    if os.path.exists(src): shutil.copy(src, dst)
    else: silent(dst); PLACEHOLDERS.append(f'{kind}: {rel}')


# ---------------- core additions (engine 1.8) ----------------
tun = jload(os.path.join(core, 'tuning.json'))
E = tun['enemies']
# Stitcher: a gaunt husk with two long needle arms. It walks to severed limbs lying on the floor and sews them back
# onto a damaged enemy within `reach`, restoring that limb; with nobody to fix it sews a spare arm onto itself
# (up to `selfMax`). Both needle arms gone (armL and armR) and it can't stitch: it is a slow husk from then on.
# Limbs shredded by the Groovy, stomped, burned or blown apart can't be reused.
E['stitcher'] = dict(E['husk'], hp=14, lhp=[3, 3, 3, 4, 4], speed=1.15, dmg=12, reach=1.1, r=.29, height=1.12,
                     stitcher=dict(seek=7, sewTime=2.2, sewRange=.9, giveRange=1.2, selfMax=2, selfDmg=4, selfReach=.25,
                                   disarmed=dict(speed=.8), needles=['armL', 'armR'], keepsDistance=2.4))
# The Orderly: a stitcher in scrubs with the Research Wing card on its lanyard. It runs from Buck toward the Imaging
# scanner rooms rather than fighting, and drops the card when it dies (engine 1.8 `carries`).
E['orderly'] = dict(E['stitcher'], hp=20, speed=1.5, carries='card', flees=dict(range=6, toward='imaging'), named='THE ORDERLY')
# The Head of Surgery: Chief Surgeon Whitcombe fused into the main theater's ceiling gantry (engine 1.6 boss parts).
# Four grafted arms, then her heart. Her stitcher assistants come out of the gallery and try to sew a severed arm back
# on (the part comes back with `regraftHp` of its bar) unless the arm is shredded or stomped first, or they die first.
# The surgical lamp tracks Buck in the dark phase and shows where she will strike. Drops are capped, as in the Super's fight.
E['headofsurgery'] = dict(E['brute'], hp=300, lhp=[999, 999, 999, 999, 999], speed=.55, dmg=20, reach=2.0, wind=.7, r=.85, height=2.4,
                          boss=True, gantry=True, limbs=['head', 'armL', 'armR', 'legL', 'legR'], sever=0,
                          surgery=dict(arena=1, armor=.12, blastMul=.5, breakStagger=1.3,
                                       lampPhase='heart', lampWarn=.9, strikeDmg=16,
                                       summonEvery=[16, 13, 11, 10, 8], summon=['stitcher'], summonMax=[1, 2, 2, 3, 3],
                                       lampEvery=3.2, lampFollow=1.3, strikeRadius=1.1,
                                       regraftHp=.5,
                                       drops=['stim', 'stim', 'stimbig', 'mix', 'mix', 'shells', 'cells', 'fuel'], dropMax=16, dropChance=.6, dropNeedy=.7),
                          parts=[dict(id='scalpel', name='SCALPEL ARM', hp=90, regions=['armL'], sever='armL', graft=True),
                                 dict(id='bonesaw', name='BONE SAW ARM', hp=100, regions=['armR'], sever='armR', graft=True),
                                 dict(id='clamp', name='CLAMP ARM', hp=90, regions=['legL'], sever='legL', graft=True),
                                 dict(id='suture', name='SUTURE ARM', hp=90, regions=['legR'], sever='legR', graft=True),
                                 dict(id='heart', name='HER HEART', hp=180, regions=['torso'], window='open')])
tun['enemyIntro']['stitcher'] = dict(line='core:stitcher_stitch', msg="CUT OFF BOTH NEEDLE ARMS. THEN IT CAN'T SEW.", on='stitch')
I = tun['items']
I['groovy'] = dict(weapon=5, ammo='mix', amount=60, msg='PICKED UP THE GROOVY  [6]', line='get_groovy', sprite='groovy', height=.2, mapItem=True)
I['mix'] = dict(ammo='mix', amount=30, msg='TWO-STROKE MIX', sprite='mix', height=.28)
I['stim'] = dict(heal=15, msg='RE-AGENT STIM', sprite='stim', height=.2, glow=1)
I['stimbig'] = dict(heal=30, msg='RE-AGENT STIM PACK', sprite='stimbig', height=.22, glow=1)
I['card'] = dict(flag='card', msg='RESEARCH WING CARD', sprite='card', height=.2, glow=.6, mapItem=True)
I['book'] = dict(flag='book', sprite='book', height=.5, mapItem=False)
tun['ammo']['mix'] = dict(max=120)
if not any(w['id'] == 'groovy' for w in tun['weapons']):
    # held melee: saws while fire is held, a limb it takes off is shredded, it cuts `saw` locks
    tun['weapons'].append(dict(id='groovy', name='THE GROOVY', ammo='mix', cooldown=.08, range=1.35, cone=.35, damage=1.6,
                               limbDamage=2.2, shred=True, saws=True, perShot=1, drainIdle=0, sfx='saw', idleSfx='sawidle',
                               alt=dict(id='rev', perShot=8, lunge=1.6, damage=9, cooldown=1.2, sfx='sawrev')))
tun['decor']['gurney'] = dict(sprite='gurney', height=.5)
tun['decor']['autopsytable'] = dict(sprite='autopsytable', height=.55)
tun['decor']['scanner'] = dict(sprite='scanner', height=.95)
jsave(os.path.join(core, 'tuning.json'), tun)

art = jload(os.path.join(core, 'art.json'))
tdefs, fdefs, sdefs = art_deck04.main(core)
art['textures'].update(tdefs); art['floors'].update(fdefs); art['sprites'].update(sdefs)
jsave(os.path.join(core, 'art.json'), art)

sfx = jload(os.path.join(core, 'sfx.json'))
sfx['sounds'].update(sfx_deck04.main(core))   # synthesized (sfx_deck04.py, Dec 5)
jsave(os.path.join(core, 'sfx.json'), sfx)

lines = jload(os.path.join(core, 'lines.json'))
have = {l['id'] for l in lines['lines']}
for k, t in deck04.CORE_LINES.items():
    if k not in have:
        f = f'voice/{k}.mp3'; take(f'core/{f}', os.path.join(core, f), 'core line')
        lines['lines'].append(dict(id=k, text=t, file=f) | ({'role': 'weapon'} if k == 'get_groovy' else {}))
jsave(os.path.join(core, 'lines.json'), lines)

# ---------------- deck-04 ----------------
build_level.main(os.path.join(d4, 'level.json'))
deck = dict(format=1, id='deck-04', **deck04.DECK)
for a in deck['achievements']:
    if 'cond' in a: a['if'] = a.pop('cond')
    if a.get('line') is None: a.pop('line', None)
deck['blurb'] = "Dr. Okafor's labs, and the specs Gorgon sent before anyone reached Ruin."
jsave(os.path.join(d4, 'deck.json'), deck)

dl = []
for k, t in list(deck04.LINES.items()) + list(deck04.MOSS.items()) + list(deck04.OKAFOR.items()) + list(deck04.DISPATCH.items()):
    f = f'voice/{k}.mp3'; take(f'deck-04/{f}', os.path.join(d4, f), 'line')
    dl.append(dict(id=k, text=t, file=f) | ({'speaker': deck04.SPEAKERS[k]} if k in deck04.SPEAKERS else {}))
jsave(os.path.join(d4, 'lines.json'), {'lines': dl})

texts = jload(os.path.join(HERE, 'deck04_logs.json'))
lv = jload(os.path.join(d4, 'level.json'))
logs = []
for i, lid in enumerate(deck04.LOG_ORDER):
    p = next(p for p in lv['logs'] if p['log'] == lid)
    t = texts[lid]
    f = f'logs/{lid}.mp3'; take(f'deck-04/{f}', os.path.join(d4, f), 'log audio' + (' (volunteer)' if lid in deck04.VOLUNTEER_LOGS else ''))
    logs.append(dict(id=lid, order=i + 1, header=t['header'], speaker=t['speaker'], text=t['text'], file=f,
                     zone=build_level.zone_at(p['x'], p['y'])))
jsave(os.path.join(d4, 'logs.json'), {'logs': logs})


# ---------------- manifests and catalog ----------------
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


old = jload(os.path.join(core, 'manifest.json'))
cm, csha = manifest('core', dict(kind='core', version=VERSION, minEngine=ENGINE, title=old['title']))
dm, dsha = manifest('deck-04', dict(kind='deck', deck=4, version=DECK4_VERSION, minEngine=ENGINE, title=deck04.DECK['title'],
                                    place=deck04.DECK['place'], requires={'core': VERSION}))
cat = jload(os.path.join(STAGE, 'catalog.json'))
cat['packs'] = [p for p in cat['packs'] if p['id'] not in ('core', 'deck-04')]
cat['packs'].insert(0, dict(id='core', kind='core', version=VERSION, minEngine=ENGINE, bytes=cm['bytes'], manifest='core/manifest.json', manifestSha256=csha))
cat['packs'].append(dict(id='deck-04', kind='deck', version=DECK4_VERSION, minEngine=ENGINE, bytes=dm['bytes'], manifest='deck-04/manifest.json', manifestSha256=dsha, deck=4))
for d in cat['decks']:
    if d['deck'] == 4: d['pack'] = 'deck-04'
if 'baseUrl' in cat: cat['baseUrl'] = cat['baseUrl'].replace('packs-1.7', 'packs-1.8')
jsave(os.path.join(STAGE, 'catalog.json'), cat)
print(f'staged {STAGE}: core {VERSION}, deck-04 {DECK4_VERSION}, engine {ENGINE}')
print(f'{len(PLACEHOLDERS)} placeholders (NOT shippable):')
for p in PLACEHOLDERS: print('  -', p)
