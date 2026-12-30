"""Casey's Dec 30 notes on Part 1's cut scenes (the scenes review page), applied to a built pack folder. Re-runnable.

    python3 part1_notes_dec30.py ../../packs-1.9          (packs-1.8 serves only engines that play none of this)

- Deck 02, the Super (`super_payoff@1.15`): as the knee comes up the scene goes to Buck's own eyes (the `stomp` shot): his boot
  comes up, comes down on the Super's face and lifts to show REPOSSESSED pressed into it; then it leaves his eyes and he walks away.
- Deck 03, Mother Root (`root_payoff@1.15`): once the Cutter is through the trunk, the `heartwood` shot shows both hands pull the
  heartwood out, set it in the sample case and shut the lid.
- Deck 04, Okafor: a new line (`okafor_hatch`, voice/deck04_vo.py) sends Buck to the transfer hatch, which slides open as she
  says it, and he walks there while she talks (he used to slide over during her speech about the lab). For every engine.
- Deck 04, the Head of Surgery: nothing here. Engine 1.15 draws her arms on the floor and the clipboard in Buck's hand.

A scene called `name@1.15` is played in place of `name` by engine 1.15 and later (FORMAT.md); an older engine never looks it
up, so the packs still play on the apps already out there and minEngine stays."""
import copy, json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
VERSIONS = {'deck-02': '1.2.7', 'deck-03': '1.0.11', 'deck-04': '1.1.1'}

# Deck 02. The boot lands 2.4 s into the shot, so on 5.05 s, where the scene's score (cut-super) has its hit; the print shows as it lifts.
SUPER = {
    'anchor': 'lastBoss', 'duration': 14.6,
    'cam': [
        {'t': 0.0, 'x': 3.9, 'y': -0.2, 'ang': PI}, {'t': 2.6, 'x': 3.4, 'y': -0.2, 'ang': PI},              # behind Buck as he walks up
        {'t': 9.65, 'x': 2.6, 'y': 1.2, 'ang': -2.62, 'cut': True}, {'t': 14.5, 'x': 2.7, 'y': 1.25, 'ang': -2.6},   # out of his eyes: he walks away from it
        {'t': 14.6, 'x': 2.2, 'y': 0.6, 'ang': 0.0, 'cut': True},
    ],
    'buck': [
        {'t': 0.0, 'x': 2.9, 'y': -0.2, 'view': 'back', 'pose': 'walk'}, {'t': 2.6, 'x': 1.15, 'y': -0.2, 'view': 'back', 'pose': 'idle'},
        {'t': 9.65, 'x': 1.0, 'y': 0.1, 'view': 'side', 'pose': 'look', 'flip': True}, {'t': 11.6, 'x': 1.0, 'y': 0.1, 'view': 'front', 'pose': 'idle'},
        {'t': 12.3, 'x': 1.0, 'y': 0.1, 'view': 'front', 'pose': 'walk'}, {'t': 14.4, 'x': 2.5, 'y': 0.2, 'view': 'front', 'pose': 'walk'},
        {'t': 14.45, 'x': 2.5, 'y': 0.2, 'view': 'front', 'pose': 'walk', 'hide': True},
    ],
    'shots': [{'t': 2.65, 'end': 9.65, 'kind': 'stomp'}],
    'steps': [
        {'t': 0.0, 'sfx': 'drain', 'shake': 0.35}, {'t': 0.3, 'sfx': 'groan'}, {'t': 3.6, 'sfx': 'whoosh'},
        {'t': 5.05, 'gib': 'crush', 'sfx': 'thud', 'shake': 0.6}, {'t': 6.5, 'gib': 'print', 'sfx': 'stamp', 'shake': 0.2},
        {'t': 9.9, 'say': 'payoff_super', 'sub': 2.6},
    ],
    'handoff': {'x': 2.2, 'y': 0.6, 'ang': 0.0},
}

# Deck 03. The first six seconds are the scene as it was; the shot is 8 s; then Buck, the shut case, his line, and he walks off.
def root(old):
    s = copy.deepcopy(old); IN, OUT = 5.9, 13.9
    s['shots'] = [{'t': IN, 'end': OUT, 'kind': 'heartwood'}]
    k = OUT - 5.9
    s['cam'] = [c for c in s['cam'] if c['t'] < IN] + [{'t': OUT, 'x': 2.5, 'y': 0.15, 'ang': PI, 'cut': True}, {'t': OUT + 2.9, 'x': 2.4, 'y': 0.15, 'ang': PI},
        {'t': OUT + 3.0, 'x': 3.6, 'y': 1.8, 'ang': -2.5, 'cut': True}, {'t': OUT + 5.0, 'x': 3.6, 'y': 1.8, 'ang': -2.5}, {'t': OUT + 5.1, 'x': 2.2, 'y': 0.6, 'ang': 0.0, 'cut': True}]
    s['buck'] = [b for b in s['buck'] if b['t'] < IN] + [{'t': OUT, 'x': 1.15, 'y': 0.0, 'view': 'front', 'pose': 'hold'},
        {'t': OUT + 3.0, 'x': 1.15, 'y': 0.0, 'view': 'front', 'pose': 'walk'}, {'t': OUT + 4.9, 'x': 2.7, 'y': 1.0, 'view': 'front', 'pose': 'walk'},
        {'t': OUT + 4.95, 'x': 2.7, 'y': 1.0, 'view': 'front', 'pose': 'walk', 'hide': True}]
    s['steps'] = [p for p in s['steps'] if p['t'] < IN] + [
        {'t': IN + 1.2, 'sfx': 'vinecreak'}, {'t': IN + 2.6, 'sfx': 'vinesnap', 'shake': 0.3}, {'t': IN + 5.3, 'sfx': 'clank'},
        {'t': IN + 6.8, 'sfx': 'hatch', 'shake': 0.1}, {'t': IN + 7.25, 'sfx': 'key'}, {'t': OUT + 0.3, 'say': 'payoff_root', 'sub': 2.4}]
    s['duration'] = round(OUT + 5.1, 2)
    return s


# Deck 04. A beat of its own, D seconds, between her speech about the Choir and the case: she sends him to the hatch.
def okafor(c, secs):
    t0 = next(s['t'] for s in c['steps'] if s.get('tile') == [3, 67, 'hatchopen']) - .3     # where the camera used to jump to the hatch
    D = round(secs + .5, 2); sh = lambda k: {**k, 't': round(k['t'] + D, 2)}
    moved = lambda ks: [k if k['t'] < t0 - .02 else sh(k) for k in ks]
    cam, buck, steps, actors = moved(c['cam']), moved(c['buck']), moved(c['steps']), moved(c['actors'])
    steps = [s for s in steps if s.get('tile') != [3, 67, 'hatchopen']]
    cam += [{'t': t0, 'x': 7.3, 'y': 64.9, 'ang': 2.95, 'cut': True}, {'t': round(t0 + D - .1, 2), 'x': 7.0, 'y': 65.0, 'ang': 2.93}]
    side = dict(view='side', flip=True)
    buck += [{'t': round(t0 - .1, 2), 'x': 4.6, 'y': 65.5, **side, 'pose': 'idle'}, {'t': round(t0 + 2.9, 2), 'x': 4.6, 'y': 65.5, **side, 'pose': 'walk'},
             {'t': round(t0 + 4.5, 2), 'x': 4.6, 'y': 66.8, **side, 'pose': 'idle'}]
    steps += [{'t': round(t0 + .2, 2), 'say': 'okafor_hatch', 'sub': round(secs + .3, 2)}, {'t': round(t0 + .9, 2), 'sfx': 'hatch', 'tile': [3, 67, 'hatchopen']}]
    actors += [{'t': round(t0 + .2, 2), 'x': 4.06, 'y': 64.5, 'pose': 'hand', 'talk': True}, {'t': round(t0 + secs, 2), 'x': 4.06, 'y': 64.5, 'pose': 'hand'}]
    for ks in (cam, buck, steps, actors): ks.sort(key=lambda k: k['t'])
    c.update(cam=cam, buck=buck, steps=steps, actors=actors, duration=round(c['duration'] + D, 2))


def jload(p): return json.load(open(p, encoding='utf-8'))
def jsave(p, o): open(p, 'w', encoding='utf-8').write(json.dumps(o, indent=1, ensure_ascii=False) + '\n')
def seconds(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout)


if __name__ == '__main__':
    import deck04
    for root_dir in map(os.path.abspath, sys.argv[1:]):
        at = lambda n, f='deck.json': os.path.join(root_dir, f'deck-{n:02d}', f)
        d = jload(at(2)); d['cutscenes']['super_payoff@1.15'] = SUPER; jsave(at(2), d)
        d = jload(at(3)); d['cutscenes']['root_payoff@1.15'] = root(d['cutscenes']['root_payoff']); jsave(at(3), d)
        d = jload(at(4)); c = d['cutscenes']['okafor_meet']
        if not any(s.get('say') == 'okafor_hatch' for s in c['steps']):
            shutil.copyfile(os.path.join(HERE, 'deck04_raw', 'deck-04', 'voice', 'okafor_hatch.mp3'), at(4, 'voice/okafor_hatch.mp3'))
            lines = jload(at(4, 'lines.json'))
            lines['lines'].append(dict(id='okafor_hatch', text=deck04.OKAFOR['okafor_hatch'], file='voice/okafor_hatch.mp3', speaker='okafor_live'))
            jsave(at(4, 'lines.json'), lines)
            okafor(c, seconds(at(4, 'voice/okafor_hatch.mp3'))); jsave(at(4), d)
        for pid, ver in VERSIONS.items():
            subprocess.run([sys.executable, os.path.join(HERE, 'remanifest.py'), root_dir, pid, ver], check=True)
