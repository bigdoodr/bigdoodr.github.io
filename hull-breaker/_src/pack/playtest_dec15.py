"""Part 1 playtest fixes from Casey's Dec 15, 2026 list (Decks 01 to 04), applied to a built pack folder, then the
engine 1.11 folder made from it. Re-runnable: every step checks whether it has already been done.

    python3 playtest_dec15.py ../../packs-1.8 ../../packs-1.9

packs-1.8 (engine 1.8 to 1.10, the web build today) gets every fix that is plain data. packs-1.9 (engine 1.11) is a copy of
it that also uses what 1.11 adds: Okafor as a drawn character in her cut scene (deck-04 needs 1.11 there). The 1.11 keys
used below (`fronts`, wall `slices`, `call`) are ignored by older engines, so they sit in both folders.

Deck 01
- The opening hands Buck the controls standing on the dock office log, so it played at once: the log moves across the room.
- The Central Atrium kiosk's secret room is stocked (a cash box asset, a med kit, shells), and its save panel and
  terminals show on the atrium side only (`fronts`).
Deck 02
- The Holo-Theater screen says INTERMISSION in one line across nine tiles, not INTER over MISSION on one tile.
- The pews are stadium seats: three rows that step up toward the back.
- The boiler valves (Feed, Return, Bypass) show on the Super's office side only.
Deck 03
- Long runs of one picture no longer repeat cell after cell (`slices`): the trunks are one wide bark picture, the old tree
  three, and the seed racks, cave rock and dome glass take turns between four drawings each.
- Okafor's relay calls Buck over (the intercom chime from where it stands) until he plays it.
Deck 04
- The sewn door: Buck says "Is that covered in flesh?", then Moss says you need something that can cut through it (and
  the door's text says the same).
- The Ward 2 log gives only its half of the pharmacy code. When Buck has both halves, Moss says it's the crew count.
- Adeyemi's Deck 04 logs at an ordinary pace, without the hiding whisper of her Deck 01 log.
- Every save panel and the pharmacy keypad show on the room side only.
- The pharmacy's book: a short label, Buck's "Says do not read aloud.", then Buck reading the Lorem ipsum the way he
  would (dollar sit, a meat), and only then the Overdue achievement and its late fee line.
- Whitcombe's last log is in the main theater, where she says she is, finishes its last sentence, and says why she hangs
  from the gantry; the gantry is drawn as one (a steel truss with chains and restraints), not as a plain wall.
- Okafor's scene is retimed so no line cuts off the one before it; on 1.11 she is drawn by the engine (`actors`).
Deck 07 (if present): the ID scanner by the tram platform shows on the platform side only.

Voice lines come from voice/playtest_dec15_vo.py (dec15_raw/). Then rewrites the manifests and catalogs (remanifest.py)."""
import json, math, os, random, shutil, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import art_deck03 as A3   # noqa: E402

SRC, DST = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
RAW = os.path.join(HERE, 'dec15_raw')
TEXT = json.load(open(os.path.join(HERE, 'playtest_dec15_lines.json')))
VERSIONS = {'core': '1.7.1', 'deck-01': '1.3.4', 'deck-02': '1.2.6', 'deck-03': '1.0.10', 'deck-04': '1.0.1'}
V111 = {'deck-04': ('1.1.0', '1.11')}


def jload(p): return json.load(open(p, encoding='utf-8'))
def jsave(p, o):
    """Keeps each file's own layout: the levels are written on one line, everything else indented."""
    compact = os.path.exists(p) and open(p, encoding='utf-8').read(2) == '{"'
    open(p, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False) if compact else json.dumps(o, indent=1, ensure_ascii=False) + '\n')
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def setc(rows, x, y, ch): rows[y] = rows[y][:x] + ch + rows[y][x + 1:]


class Deck:
    def __init__(self, root, pid):
        self.dir = os.path.join(root, pid); self.ok = os.path.isdir(self.dir)
        if self.ok: self.d, self.L, self.lines = (jload(os.path.join(self.dir, f)) for f in ('deck.json', 'level.json', 'lines.json'))
    def save(self):
        for f, o in (('deck.json', self.d), ('level.json', self.L), ('lines.json', self.lines)): jsave(os.path.join(self.dir, f), o)
    def walls(self): return self.d['legend']['walls']
    def solid(self, x, y):
        c = self.L['geo'][y][x]; return c in self.walls() or c in self.d['legend']['doors']
    def plain(self, x, y):
        """A neighbouring wall's look for the back of a panel: the first plain wall beside it (no use, role or light)."""
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c = self.L['geo'][y + dy][x + dx]; w = self.walls().get(c)
            if w and not (w.get('use') or w.get('role') or w.get('light') or w.get('after')): return w['tex']
        return 'hull2'
    def front(self, x, y, sides, back=None):
        fr = [e for e in self.L.get('fronts', []) if (e['x'], e['y']) != (x, y)]
        self.L['fronts'] = fr + [dict(x=x, y=y, sides=sides, back=back or self.plain(x, y))]
    def line(self, lid, text, speaker=None):
        ls = self.lines['lines']; e = next((l for l in ls if l['id'] == lid), None)
        if e is None: e = {'id': lid}; ls.append(e)
        e.update(text=text, file=f'voice/{lid}.mp3'); (e.update(speaker=speaker) if speaker else None)
        src = os.path.join(RAW, 'deck-04', 'voice', lid + '.mp3')
        if os.path.exists(src): shutil.copy(src, os.path.join(self.dir, 'voice', lid + '.mp3'))
        return dur(os.path.join(self.dir, 'voice', lid + '.mp3'))
    def move_log(self, lid, x, y):
        e = next(e for e in self.L['logs'] if e['log'] == lid); o = self.L['obj']
        if (e['x'], e['y']) == (x, y): return
        assert o[e['y']][e['x']] == 'l' and o[y][x] == ' ' and self.L['geo'][y][x] == self.d['legend']['floor'], (lid, x, y)
        setc(o, e['x'], e['y'], ' '); setc(o, x, y, 'l'); e['x'], e['y'] = x, y


def sides_open(dk, x, y, inside=None):
    """Faces of wall (x, y) that open onto floor, leaving out floor inside the box `inside` (x1, y1, x2, y2)."""
    s = ''
    for f, dx, dy in (('N', 0, -1), ('S', 0, 1), ('W', -1, 0), ('E', 1, 0)):
        nx, ny = x + dx, y + dy
        if dk.solid(nx, ny): continue
        if inside and inside[0] <= nx <= inside[2] and inside[1] <= ny <= inside[3]: continue
        s += f
    return s


def face_rooms(dk, chars, rooms):
    """Wall fixtures (terminals, light boxes, drawers) that sit between two rooms show only on the side of the room
    they belong to (any of `rooms`); the other side gets the plain wall beside them."""
    def zone(x, y):
        z = None
        for e in dk.L['zones']:
            if e['x1'] <= x <= e['x2'] and e['y1'] <= y <= e['y2']: z = e['name']
        return z
    g = dk.L['geo']
    for y in range(1, len(g) - 1):
        for x in range(1, len(g[0]) - 1):
            if g[y][x] not in chars: continue
            op = sides_open(dk, x, y)
            if len(op) < 2: continue
            d = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}
            keep = ''.join(f for f in op if zone(x + d[f][0], y + d[f][1]) in rooms)
            if keep and keep != op: dk.front(x, y, keep)


def art_entry(core, kind, name, im, em=None, extra=None):
    folder = os.path.join(core, kind); im.save(os.path.join(folder, name + '.png'))
    e = dict(file=f'{kind}/{name}.png')
    if em is not None: em.save(os.path.join(folder, name + '.em.png')); e['emissive'] = f'{kind}/{name}.em.png'
    if kind == 'sprites': e.update(w=im.width, h=im.height)
    e.update(extra or {})
    return e


# ---------------------------------------------------------------- art
F = {'I': '111010010010111', 'N': '110101101101101', 'T': '111010010010010', 'E': '111100110100111', 'R': '110101110101101',
     'M': '101111111101101', 'S': '011100010001110', 'O': '010101101101010'}


def intermission_tiles(n=9):
    """One INTERMISSION across n screen tiles (as art_theater.py's screen, without the frame ends), cut into tiles."""
    W = 64 * n; rnd = random.Random(11)
    im = Image.new('RGBA', (W, 64), (30, 34, 44, 255)); d = ImageDraw.Draw(im)
    for y in range(4, 60):
        k = 1 - abs(y - 32) / 28.0
        row = (int(20 + 60 * k), int(44 + 120 * k), int(70 + 150 * k))
        if y % 2: row = tuple(int(v * .82) for v in row)
        d.line((0, y, W - 1, y), fill=row + (255,))
    for _ in range(10 * n): d.point((rnd.randint(0, W - 1), rnd.randint(4, 59)), fill=(150, 210, 240, 255))
    d.rectangle((0, 0, W - 1, 3), fill=(30, 34, 44, 255)); d.line((0, 3, W - 1, 3), fill=(96, 110, 130, 255))
    d.rectangle((0, 60, W - 1, 63), fill=(30, 34, 44, 255)); d.line((0, 60, W - 1, 60), fill=(96, 110, 130, 255))
    word, k, adv = 'INTERMISSION', 10, 48
    x = (W - (adv * len(word) - (adv - 3 * k))) // 2; y = 32 - 5 * k // 2
    for ch in word:
        for i, b in enumerate(F[ch]):
            if b == '1':
                bx, by = x + (i % 3) * k, y + (i // 3) * k
                d.rectangle((bx - 1, by - 1, bx + k, by + k), fill=(120, 200, 240, 255))   # a soft halo, the projector bleeding
        x += adv
    x = (W - (adv * len(word) - (adv - 3 * k))) // 2
    for ch in word:
        for i, b in enumerate(F[ch]):
            if b == '1':
                bx, by = x + (i % 3) * k, y + (i // 3) * k
                d.rectangle((bx, by, bx + k - 1, by + k - 1), fill=(235, 250, 255, 255))
        x += adv
    em = Image.new('RGBA', (W, 64), (0, 0, 0, 255)); em.paste(im.crop((0, 4, W, 60)), (0, 4))
    return [(im.crop((64 * i, 0, 64 * i + 64, 64)), em.crop((64 * i, 0, 64 * i + 64, 64))) for i in range(n)]


def seats(rise):
    """A row of three theater seats on a riser `rise` pixels high (47 px to a world unit, as the seat heights)."""
    w, seat_h = 76, 26; h = seat_h + rise
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rise:
        d.rectangle((0, seat_h, w - 1, h - 1), fill=(38, 30, 34, 255)); d.line((0, seat_h, w - 1, seat_h), fill=(70, 58, 60, 255))
        d.line((0, seat_h + 1, w - 1, seat_h + 1), fill=(220, 180, 70, 255))   # an aisle light strip on the step's lip
        for x in range(4, w, 9): d.point((x, seat_h + 1), fill=(255, 230, 140, 255))
    for i in range(3):
        x0 = 2 + i * 24
        d.rectangle((x0, 2, x0 + 21, 15), fill=(120, 26, 34, 255))          # seat back, red plush
        d.rectangle((x0 + 1, 3, x0 + 20, 5), fill=(156, 40, 48, 255))        # its rounded top catching the light
        for sx in range(x0 + 5, x0 + 20, 5): d.line((sx, 6, sx, 14), fill=(96, 18, 26, 255))   # the tufting seams
        d.rectangle((x0, 16, x0 + 21, 19), fill=(140, 32, 40, 255))          # the folded seat
        d.rectangle((x0 + 3, 20, x0 + 5, seat_h - 1), fill=(40, 36, 40, 255)); d.rectangle((x0 + 16, 20, x0 + 18, seat_h - 1), fill=(40, 36, 40, 255))
    for x in (0, 23, 47, 71):                                               # armrests between the seats
        d.rectangle((x, 10, x + 3, 13), fill=(60, 44, 36, 255)); d.rectangle((x + 1, 14, x + 2, seat_h - 1), fill=(46, 40, 42, 255))
    return im


def gantry():
    """The main theater's surgical gantry: a steel truss with chains, hooks and two restraint cuffs."""
    rnd = random.Random(415)
    im = Image.new('RGBA', (64, 64), (22, 24, 28, 255)); d = ImageDraw.Draw(im)
    steel, hi, dark = (92, 98, 106, 255), (150, 158, 166, 255), (48, 52, 58, 255)
    for y0 in (4, 22):   # top and bottom chords of the truss
        d.rectangle((0, y0, 63, y0 + 4), fill=steel); d.line((0, y0, 63, y0), fill=hi); d.line((0, y0 + 4, 63, y0 + 4), fill=dark)
    for x in range(0, 64, 16):   # cross bracing
        d.line((x, 9, x + 8, 21), fill=steel, width=2); d.line((x + 8, 9, x + 16, 21), fill=steel, width=2)
        d.rectangle((x, 9, x + 1, 21), fill=dark)
    for x in range(3, 64, 8): d.point((x, 6), fill=(30, 30, 30, 255)); d.point((x, 24), fill=(30, 30, 30, 255))   # rivets
    for x, ln in ((12, 22), (32, 30), (52, 18)):   # chains down from the truss
        for y in range(27, 27 + ln, 3):
            d.ellipse((x - 1, y, x + 1, y + 3), outline=(120, 124, 128, 255))
        end = 27 + ln
        if x == 32: d.arc((x - 4, end - 1, x + 4, end + 7), 0, 300, fill=(170, 174, 178, 255), width=2)   # a hook
        else:   # a padded cuff, stained
            d.rectangle((x - 4, end, x + 4, end + 5), fill=(70, 50, 40, 255)); d.rectangle((x - 4, end, x + 4, end + 1), fill=(120, 96, 70, 255))
            d.point((x - 1, end + 3), fill=(120, 20, 20, 255)); d.point((x + 2, end + 4), fill=(110, 16, 18, 255))
    for _ in range(14): d.point((rnd.randint(0, 63), rnd.randint(4, 26)), fill=(110, 30, 28, 255))   # old blood on the steel
    A3.grain(im, rnd, 6)
    return im


def bark_wide(seed, n, base, ridge, knots=0, roots=False):
    """art_deck03.bark, n tiles wide and seamless round the trunk, cut into n slices."""
    rnd = random.Random(seed); W = 64 * n
    im = Image.new('RGBA', (W, 64), base + (255,)); d = ImageDraw.Draw(im)
    count = 13 * n
    for i in range(count):
        x = i * W / count
        pts = [(x + math.sin(y * 0.18 + i * 1.7) * 1.6 + rnd.uniform(-0.6, 0.6), y) for y in range(0, 65, 4)]
        for off in (-W, 0, W):
            d.line([(p[0] + off, p[1]) for p in pts], fill=ridge + (255,), width=2)
            d.line([(p[0] + 1.5 + off, p[1]) for p in pts], fill=tuple(max(0, c - 22) for c in base) + (255,), width=1)
    for _ in range(knots * n // 2 + knots):
        x, y, r = rnd.randint(10, W - 10), rnd.randint(10, 54), rnd.randint(4, 7)
        d.ellipse([x - r, y - r - 2, x + r, y + r + 2], fill=tuple(max(0, c - 30) for c in base) + (255,))
        d.ellipse([x - r + 2, y - r, x + r - 2, y + r], fill=ridge + (255,)); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(30, 20, 14, 255))
    if roots:
        for k in range(4 * n):
            x0 = 8 + k * 15 + rnd.randint(-3, 3)
            pts = [(x0 + math.sin(y * 0.15 + k * 2) * 3, y) for y in range(0, 65, 4)]
            d.line(pts, fill=(96, 76, 54, 255), width=3); d.line(pts, fill=(130, 104, 74, 255), width=1)
    A3.grain(im, rnd, 8)
    return [im.crop((64 * i, 0, 64 * i + 64, 64)) for i in range(n)]


def variant(fn, seed):
    """art_deck03's drawing with another seed: the same kind of picture, different details."""
    orig = random.Random
    random.Random = lambda s=None: orig(seed)
    try: return fn()
    finally: random.Random = orig


# ---------------------------------------------------------------- the fixes, on packs-1.8
def fix_core(root):
    core = os.path.join(root, 'core'); art = jload(os.path.join(core, 'art.json')); tun = jload(os.path.join(core, 'tuning.json'))
    for i, (im, em) in enumerate(intermission_tiles(), 1): art['textures'][f'screenW{i}'] = art_entry(core, 'textures', f'screenW{i}', im, em)
    for i, (rise, hgt) in enumerate(((0, .55), (8, .72), (16, .89)), 1):
        art['sprites'][f'seats{i}'] = art_entry(core, 'sprites', f'seats{i}', seats(rise))
        tun['decor'][f'seats{i}'] = dict(sprite=f'seats{i}', height=hgt)
    art['textures']['gantry'] = art_entry(core, 'textures', 'gantry', gantry())
    for i, im in enumerate(bark_wide(134, 2, (88, 64, 44), (118, 88, 60), knots=2)): art['textures'][f'trunk{i + 1}'] = art_entry(core, 'textures', f'trunk{i + 1}', im)
    for i, im in enumerate(bark_wide(135, 3, (78, 62, 46), (110, 92, 70), knots=3, roots=True)): art['textures'][f'oldtree{i + 1}'] = art_entry(core, 'textures', f'oldtree{i + 1}', im)
    for name, fn, seeds in (('seedrack', A3.seedrack, (133, 233, 333)), ('caverock', A3.caverock, (136, 236, 336)), ('domeglass', A3.domeglass, (132, 232, 332))):
        for i, s in enumerate(seeds, 2):
            im, em = variant(fn, s); art['textures'][f'{name}{i}'] = art_entry(core, 'textures', f'{name}{i}', im, em)
    jsave(os.path.join(core, 'art.json'), art); jsave(os.path.join(core, 'tuning.json'), tun)


def fix_deck01(root):
    dk = Deck(root, 'deck-01')
    dk.move_log('dockoffice', 7, 53)   # the opening hands over at (4.6, 53.6), facing the door: the log goes by the desk
    o = dk.L['obj']
    for x, y, ch in ((44, 47, '$'), (43, 48, '*'), (45, 46, 'e')):
        if o[y][x] == ' ': setc(o, x, y, ch)
    if not any(a['x'] == 44 and a['y'] == 47 for a in dk.L['assets']): dk.L['assets'].append(dict(x=44, y=47, name='Kiosk cash box'))
    kiosk = (43, 46, 45, 48)
    for y in range(45, 50):
        for x in range(42, 47):
            if dk.L['geo'][y][x] in 'tQ': dk.front(x, y, sides_open(dk, x, y, kiosk), 'hull2')
    face_rooms(dk, 't', {'BRIDGE', 'CREW MESS', 'MED BAY', 'CARGO OFFICE'})   # the wall terminals between rooms
    dk.save()


def fix_deck02(root):
    dk = Deck(root, 'deck-02'); w = dk.walls(); g = dk.L['geo']
    for (x, y) in ((42, 62), (44, 62), (50, 62)): dk.front(x, y, 'N')   # Feed, Return, Bypass face the Super's office
    dk.front(39, 58, 'E')   # the office save station: not on the face beside the closet door
    chars = 'adjxHIKMN'
    for i, c in enumerate(chars):
        w[c] = dict(tex=f'screenW{i + 1}') | (dict(light=[.45, .8, 1]) if i == 4 else {})
        if g[42][19 + i] in 'tu' or g[42][19 + i] == c: setc(g, 19 + i, 42, c)
    ob = dk.d['legend']['objects']; o = dk.L['obj']
    for c, row, n in (('q', 47, 1), ('v', 50, 2), ('w', 53, 3)):
        ob[c] = dict(decor=f'seats{n}', solid=True, r=.4)
        for x in range(16, 31):   # the four pews on each row (x 19, 22, 25, 28)
            if o[row][x] == 'P': setc(o, x, row, c)
    man = jload(os.path.join(dk.dir, 'manifest.json')); man['requires'] = {'core': VERSIONS['core']}
    jsave(os.path.join(dk.dir, 'manifest.json'), man)
    dk.save()


def fix_deck03(root):
    dk = Deck(root, 'deck-03'); w = dk.walls()
    w['o']['slices'] = ['trunk1', 'trunk2']
    w['Y']['slices'] = ['oldtree1', 'oldtree2', 'oldtree3']
    for c, name in (('k', 'seedrack'), ('m', 'caverock'), ('d', 'domeglass')): w[c]['slices'] = [name, f'{name}2', f'{name}3', f'{name}4']
    w['R'].update(call='intercom', callEvery=4)   # the relay chimes until Buck plays it (then it shows `after`)
    man = jload(os.path.join(dk.dir, 'manifest.json')); man['requires'] = {'core': VERSIONS['core']}
    jsave(os.path.join(dk.dir, 'manifest.json'), man)
    dk.save()


OKAFOR_POS = (4.06, 64.5)


def okafor_meet(dk, actors):
    """Retime Okafor's scene so each line ends before the next starts (they used to cut each other off), and on 1.11 draw
    her with the engine (`actors`) in place of the flat window pictures."""
    c = dk.d['cutscenes']['okafor_meet']; P = math.pi
    D = {l['id']: dur(os.path.join(dk.dir, l['file'])) for l in dk.lines['lines'] if l['id'].startswith(('okafor_', 'buck_'))}
    samples = max(D['okafor_samples0'], D['okafor_samples1'], D['okafor_samples3'])
    T = {}; t = 3.6
    for k, gap in (('okafor_hello', .45), ('buck_name', .3), ('okafor_gorgon', .7)): T[k] = t; t += D[k] + gap
    T['cut2'] = t; T['okafor_specs'] = t + .3; t = T['okafor_specs'] + D['okafor_specs'] + .4
    T['okafor_choir'] = t; t += D['okafor_choir'] + .2
    T['cut3'] = t; T['hatch'] = t + .3; T['samples'] = t + 1.1; t = T['samples'] + samples + .2
    T['hatch2'] = t; T['okafor_inhibitor'] = t + 1.2; t = T['okafor_inhibitor'] + D['okafor_inhibitor'] + .3
    T['cut4'] = t; T['buck_come'] = t + .3; t = T['buck_come'] + D['buck_come'] + .4
    T['okafor_stay'] = t; t += D['okafor_stay'] + .4
    T['cut5'] = t; T['buck_leave'] = t + .5; end = t + 7.9
    sub = lambda k: round(D[k] + .3, 2)
    r = lambda v: round(v, 2)
    c['duration'] = r(end)
    c['cam'] = [
        dict(t=0.0, x=9.5, y=66.2, ang=P + .12, cut=True), dict(t=3.0, x=7.6, y=66.0, ang=P + .08),
        dict(t=3.1, x=5.0, y=64.4, ang=P, cut=True), dict(t=r(T['cut2'] - .1), x=5.0, y=64.4, ang=P),
        dict(t=r(T['cut2']), x=6.2, y=63.0, ang=P - .55, cut=True), dict(t=r(T['cut3'] - .1), x=6.0, y=63.1, ang=P - .5),
        dict(t=r(T['cut3']), x=6.6, y=66.3, ang=P - .22, cut=True), dict(t=r(T['cut4'] - .1), x=6.4, y=66.3, ang=P - .2),
        dict(t=r(T['cut4']), x=5.0, y=64.4, ang=P, cut=True), dict(t=r(T['cut5'] - .1), x=5.1, y=64.5, ang=P),
        dict(t=r(T['cut5']), x=8.5, y=65.5, ang=P, cut=True), dict(t=r(end), x=8.6, y=65.5, ang=P)]
    c['buck'] = [
        dict(t=0.0, x=7.0, y=65.5, view='back', pose='idle'), dict(t=1.6, x=7.0, y=65.5, view='back', pose='walk'),
        dict(t=2.8, x=4.6, y=65.5, view='back', pose='idle'), dict(t=3.1, x=4.6, y=65.5, view='back', pose='idle', hide=True),
        dict(t=r(T['cut2']), x=4.6, y=65.5, view='side', pose='idle', flip=True),
        dict(t=r(T['cut3']), x=4.6, y=66.8, view='side', pose='reach', flip=True),
        dict(t=r(T['hatch2'] + 2.2), x=4.6, y=66.8, view='front', pose='hold'),
        dict(t=r(T['cut4']), x=4.6, y=65.5, view='back', pose='idle', hide=True),
        dict(t=r(T['cut5']), x=4.6, y=65.5, view='back', pose='idle'),
        dict(t=r(T['cut5'] + 3.4), x=4.6, y=65.5, view='front', pose='walk'),
        dict(t=r(T['cut5'] + 4.8), x=7.4, y=65.6, view='front', pose='walk'),
        dict(t=r(T['cut5'] + 4.9), x=7.4, y=65.6, view='front', pose='walk', hide=True)]
    win = lambda tt, pose: [] if actors else [dict(t=r(tt), tile=[3, 64, f'okafor_{pose}'])]
    S = [dict(t=0.2, sfx='intercom'), *win(3.1, 'turn'),
         dict(t=r(T['okafor_hello']), say='okafor_hello', sub=sub('okafor_hello')),
         dict(t=r(T['buck_name']), say='buck_name', sub=sub('buck_name')),
         *win(T['okafor_gorgon'] - .2, 'glass'),
         dict(t=r(T['okafor_gorgon']), say='okafor_gorgon', sub=sub('okafor_gorgon')),
         dict(t=r(T['okafor_specs']), say='okafor_specs', sub=sub('okafor_specs')),
         *win(T['okafor_specs'] + 7.6, 'hand'),
         dict(t=r(T['okafor_choir']), say='okafor_choir', sub=sub('okafor_choir')),
         dict(t=r(T['hatch']), sfx='hatch', tile=[3, 67, 'hatchopen'])]
    for k, cond in (('okafor_samples0', {'counter': 'samples', 'eq': 0}),
                    ('okafor_samples1', {'all': [{'counter': 'samples', 'gte': 1}, {'counter': 'samples', 'lte': 2}]}),
                    ('okafor_samples3', {'counter': 'samples', 'gte': 3})):
        S.append({'t': r(T['samples']), 'if': cond, 'say': k, 'sub': sub(k)})
    S += [dict(t=r(T['hatch2']), sfx='hatch'), dict(t=r(T['hatch2'] + .6), sfx='key', tile=[3, 67, 'hatchinjector']),
          dict(t=r(T['okafor_inhibitor']), say='okafor_inhibitor', sub=sub('okafor_inhibitor')),
          dict(t=r(T['hatch2'] + 2.2), tile=[3, 67, 'hatch']),
          *win(T['cut4'], 'glass'), dict(t=r(T['buck_come']), say='buck_come', sub=sub('buck_come')),
          *win(T['okafor_stay'] - .2, 'away'), dict(t=r(T['okafor_stay']), say='okafor_stay', sub=sub('okafor_stay')),
          *win(T['cut5'], 'hand'), dict(t=r(T['buck_leave']), say='buck_leave', sub=sub('buck_leave'))]
    if actors:   # she stays at her window afterwards, as the flat picture the deck already uses there
        S.append(dict(t=r(end - .05), tile=[3, 64, 'okafor_hand']))
        x, y = OKAFOR_POS
        K = [dict(t=0.0, x=x, y=y, pose='turn', hide=True), dict(t=3.1, x=x, y=y, pose='turn')]
        def talk(k, pose, until=None):
            K.append(dict(t=r(T[k]), x=x, y=y, pose=pose, talk=True)); K.append(dict(t=r(until or T[k] + D[k]), x=x, y=y, pose=pose))
        talk('okafor_hello', 'turn'); K.append(dict(t=r(T['okafor_gorgon'] - .2), x=x, y=y, pose='glass'))
        talk('okafor_gorgon', 'glass')
        K.append(dict(t=r(T['okafor_specs']), x=x, y=y, pose='glass', talk=True))
        K.append(dict(t=r(T['okafor_specs'] + 7.6), x=x, y=y, pose='hand', talk=True))
        K.append(dict(t=r(T['okafor_specs'] + D['okafor_specs']), x=x, y=y, pose='hand'))
        talk('okafor_choir', 'hand')
        K.append(dict(t=r(T['samples']), x=x, y=y, pose='hand', talk=True))
        K.append(dict(t=r(T['samples'] + min(D['okafor_samples0'], D['okafor_samples1']) + .6), x=x, y=y, pose='hand'))
        talk('okafor_inhibitor', 'hand')
        K.append(dict(t=r(T['cut4']), x=x, y=y, pose='glass'))
        K.append(dict(t=r(T['okafor_stay'] - .2), x=x, y=y, pose='away'))
        talk('okafor_stay', 'away')
        K.append(dict(t=r(T['cut5']), x=x, y=y, pose='hand'))
        K.append(dict(t=r(end - .05), x=x, y=y, pose='hand', hide=True))
        c['actors'] = sorted(K, key=lambda k: k['t'])
    else:
        c.pop('actors', None)
    c['steps'] = sorted(S, key=lambda s: s['t'])


def fix_deck04(root):
    dk = Deck(root, 'deck-04'); d = dk.d; w = dk.walls()
    # the sewn door
    d['locks']['stitched']['denied'] = 'SEWN SHUT. YOU NEED SOMETHING THAT CAN CUT THROUGH IT.'
    flesh = dk.line('buck_flesh', TEXT['buck']['buck_flesh'])
    st = dk.line('moss_stitched', TEXT['moss']['moss_stitched'], 'moss')
    rule = next(r for r in d['rules'] if r['on'] == {'event': 'doorDenied', 'lock': 'stitched'})
    rule['do'] = [dict(say='buck_flesh', sub=round(flesh + .3, 2)), {'after': round(flesh + .35, 2), 'do': [dict(say='moss_stitched', sub=round(st + .3, 2))]}]
    # the pharmacy code: Ward 2 gives only its half; Moss names the crew count once both halves are in
    cc = dk.line('moss_crewcount', TEXT['moss']['moss_crewcount'], 'moss')
    for half in ('adeyemi_ward1', 'adeyemi_ward2'):
        r = next(r for r in d['rules'] if r.get('if') == {'field': 'log', 'eq': half} and r['on'] == {'event': 'pickup', 'item': 'log'})
        branch = next(a for a in r['do'] if 'then' in a)['then']
        if not any(a.get('say') == 'moss_crewcount' for a in branch): branch.append(dict(say='moss_crewcount', sub=round(cc + .3, 2)))
    logs = jload(os.path.join(dk.dir, 'logs.json'))
    for e in logs['logs']:
        if e['id'] in TEXT['logs']:
            e['text'] = TEXT['logs'][e['id']]['text']
            src = os.path.join(RAW, 'deck-04', 'logs', e['id'] + '.mp3')
            if os.path.exists(src): shutil.copy(src, os.path.join(dk.dir, e['file']))
        if e['id'] == 'whitcombe_last': e['zone'] = 'theater'
    jsave(os.path.join(dk.dir, 'logs.json'), logs)
    dk.move_log('whitcombe_last', 59, 65)
    # the gantry: its own truss picture in place of a plain wall
    w['G'] = dict(tex='gantry', map='#8a929c')
    for x in range(46, 57):
        if dk.L['geo'][62][x] in '=G': setc(dk.L['geo'], x, 62, 'G')
    # saves and the keypad show on the room side only
    for x, y, s in ((35, 10, 'S'), (31, 22, 'W'), (49, 29, 'S'), (57, 44, 'E'), (77, 57, 'S'), (41, 29, 'N')): dk.front(x, y, s)
    face_rooms(dk, 'x', {'IMAGING'}); face_rooms(dk, 'm', {'PATHOLOGY', 'MORGUE ANNEX'})   # light boxes and morgue drawers
    # the book
    b1 = dk.line('book1', TEXT['buck']['book1']); b2 = dk.line('book2', TEXT['buck']['book2'])
    rule = next(r for r in d['rules'] if r['on'] == {'event': 'pickup', 'item': 'book'})
    rule['do'] = [dict(set='book', value=True), dict(msg='DO NOT READ ALOUD.'), dict(say='book1', sub=round(b1 + .3, 2)),
                  {'after': round(b1 + .5, 2), 'do': [dict(say='book2', sub=round(b2 + .4, 2))]},
                  {'after': round(b1 + .5 + b2 + .9, 2), 'do': [dict(achieve='hb.overdue')]}]
    okafor_meet(dk, actors=False)
    man = jload(os.path.join(dk.dir, 'manifest.json')); man['requires'] = {'core': VERSIONS['core']}
    jsave(os.path.join(dk.dir, 'manifest.json'), man)
    dk.save()


def fix_deck07(root):
    dk = Deck(root, 'deck-07')
    if not dk.ok: return
    dk.front(39, 11, 'W'); dk.save()


def remanifest(root, pid, ver, min_engine=None):
    if os.path.isdir(os.path.join(root, pid)):
        subprocess.run([sys.executable, os.path.join(HERE, 'remanifest.py'), root, pid, ver] + ([min_engine] if min_engine else []), check=True)


fix_core(SRC); fix_deck01(SRC); fix_deck02(SRC); fix_deck03(SRC); fix_deck04(SRC); fix_deck07(SRC)
for pid, ver in VERSIONS.items(): remanifest(SRC, pid, ver)

# ---------------------------------------------------------------- packs-1.9 for engine 1.11
if DST:
    if os.path.isdir(DST): shutil.rmtree(DST)
    shutil.copytree(SRC, DST)
    cat = jload(os.path.join(DST, 'catalog.json')); cat['baseUrl'] = cat['baseUrl'].replace(os.path.basename(SRC), os.path.basename(DST))
    jsave(os.path.join(DST, 'catalog.json'), cat)
    dk = Deck(DST, 'deck-04'); okafor_meet(dk, actors=True); dk.save()
    for pid, (ver, me) in V111.items(): remanifest(DST, pid, ver, me)
