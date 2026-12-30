"""Decks 05 to 12 art drawn in code (packs-dev): each deck's own walls, floor, gear on the ground and a few props, in the
house style of art_deck03.py and art_deck04.py (64x64 textures, glow maps where something lights up; fixed seeds).

    python3 art_dev.py <core dir>        (writes into <core>/textures, floors and sprites; returns art.json entries)

The engine loads art from core only, so these go into packs-dev's core. Enemies and bosses are drawn by the engine
(EnemyArt.swift), not from the pack, so the new enemies' looks are on the engine list in DEV_DECKS.md.

05 Cold Storage:      frostwall, cryopod (lit and dark), coolant pipes; floor frostplate; the Cryo Lance, an open pod
06 Overtime:          turbine, conduit trunk, breaker cabinet; floor treadplate; the Arc Welder, a tool cart
07 Lockdown:          cinderblock, cell bars, evidence cage; floor brigfloor; the Repo Hook, a bent spoon, an evidence box
08 Hostile Takeover:  wood panel, glass office, the board portrait, a GORGON wall mark; floor boardcarpet; the visor, a desk, a potted plant
09 Deep Pockets:      rock face, ore vein (glowing), timber shoring; floor gravel; the Mining Laser, an ore cart, a drill bit
10 Gut Check:         flesh wall, veins (glowing), biomass tank; floor fleshfloor; the Foreclosure Cannon, a polyp
11 Breach of Contract: cavity stone (violet glyphs), the Seal; floor shaftstone; a standing stone
12 Final Notice:      the Choir wall (glowing), hymn pillar wall; floor choirfloor; a Choir pillar
"""
import math, os, random, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_deck03 import FONT, text, new, grain, panel, cracked  # noqa: E402

FONT.update({'4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001010010010',
             '8': '111101111101111', '9': '111101111001111', '/': '001001010100100', ':': '000010000010000'})
WHITE = (255, 255, 255, 255)


def sprite(w, h): return new(w, h, bg=(0, 0, 0, 0))


def shade(c, k): return tuple(max(0, min(255, int(v + k))) for v in c[:3]) + (255,)


# ================================================================ 05 Cold Storage

def frostwall():
    """Hull plate under a skin of frost: pale blue, rime thickest at the bottom, icicles off the top seam."""
    rnd = random.Random(501)
    im, em, d, e = new()
    panel(d, rnd, (118, 136, 150, 255))
    for _ in range(260):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63)
        if rnd.random() < .35 + y / 110: d.point((x, y), fill=(206, 226, 240, 255))
    d.rectangle([0, 56, 63, 63], fill=(196, 216, 230, 255))
    for x in range(0, 64, 2): d.line([(x, 56 - rnd.randint(0, 4)), (x, 57)], fill=(214, 232, 244, 255))
    for x in range(3, 62, 7):   # icicles under the middle seam
        L = rnd.randint(2, 6); d.polygon([(x - 1, 32), (x + 1, 32), (x, 32 + L)], fill=(222, 238, 250, 255))
    grain(im, rnd, 5)
    return im, None


def cryopod(lit):
    """A cryo pod in the wall: a frosted oval window with a sleeper's shape, a status strip (blue when the pod still runs)."""
    rnd = random.Random(502)
    im, em, d, e = new()
    panel(d, rnd, (92, 104, 116, 255), seams=False)
    d.rounded_rectangle([12, 4, 51, 55], radius=14, fill=(54, 62, 72, 255), outline=(150, 166, 180, 255))
    glass = (120, 170, 210, 255) if lit else (70, 84, 96, 255)
    d.ellipse([17, 9, 46, 50], fill=glass)
    d.ellipse([26, 14, 37, 25], fill=shade(glass, -40)); d.rounded_rectangle([23, 24, 40, 48], radius=5, fill=shade(glass, -40))   # the sleeper
    for _ in range(70):
        x, y = rnd.randint(18, 45), rnd.randint(10, 49)
        if (x - 31.5) ** 2 / 210 + (y - 29.5) ** 2 / 420 < 1: d.point((x, y), fill=(228, 240, 250, 255))
    col = (90, 200, 255, 255) if lit else (200, 60, 50, 255)
    d.rectangle([20, 57, 43, 60], fill=col); e.rectangle([20, 57, 43, 60], fill=WHITE)
    if lit: e.ellipse([19, 11, 44, 48], fill=WHITE)
    text(d, 'C' + str(rnd.randint(10, 99)), 32, 0, (220, 230, 240, 255))
    grain(im, rnd, 4)
    return im, em


def coolant():
    """Three frosted coolant pipes run across a dark wall, with a valve wheel and a blue warning band."""
    rnd = random.Random(503)
    im, em, d, e = new(bg=(48, 56, 64, 255))
    for y in (10, 28, 46):
        d.rectangle([0, y, 63, y + 9], fill=(150, 176, 196, 255)); d.line([(0, y), (63, y)], fill=(210, 230, 244, 255))
        d.line([(0, y + 9), (63, y + 9)], fill=(90, 110, 126, 255))
        for x in (14, 44): d.rectangle([x, y - 1, x + 3, y + 10], fill=(100, 116, 128, 255))
    d.ellipse([24, 25, 39, 40], outline=(40, 120, 200, 255), width=2); d.line([(31, 25), (31, 40)], fill=(40, 120, 200, 255)); d.line([(24, 32), (39, 32)], fill=(40, 120, 200, 255))
    d.rectangle([0, 58, 63, 63], fill=(40, 110, 190, 255))
    for x in range(-8, 64, 8): d.polygon([(x, 63), (x + 4, 58), (x + 7, 58), (x + 3, 63)], fill=(230, 236, 240, 255))
    grain(im, rnd, 5)
    return im, None


def frostplate():
    rnd = random.Random(504)
    im = Image.new('RGBA', (64, 64), (96, 112, 124, 255)); d = ImageDraw.Draw(im)
    for y in range(0, 64, 16):
        for x in range(0, 64, 16): d.rectangle([x, y, x + 15, y + 15], outline=(70, 82, 92, 255))
    for _ in range(420):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63); d.point((x, y), fill=(196, 216, 230, 255) if rnd.random() < .7 else (150, 170, 184, 255))
    grain(im, rnd, 4)
    return im


def cryolance():
    """The Cryo Lance on the ground: a long white lance with a blue frost tip and a coolant bottle."""
    im, em, d, e = sprite(44, 16)
    d.rectangle([8, 6, 36, 9], fill=(208, 214, 220, 255), outline=(120, 128, 136, 255))
    d.polygon([(0, 7), (8, 4), (8, 11)], fill=(120, 200, 255, 255)); e.polygon([(0, 7), (8, 4), (8, 11)], fill=WHITE)
    d.rectangle([22, 10, 26, 15], fill=(60, 64, 70, 255))   # grip
    d.ellipse([33, 2, 43, 13], fill=(60, 140, 210, 255)); d.ellipse([35, 4, 41, 11], fill=(120, 190, 240, 255))
    d.line([(10, 7), (34, 7)], fill=(240, 244, 248, 255))
    return im, em


def openpod():
    """A cryo pod stood on end with its lid open: frost inside, empty."""
    im, em, d, e = sprite(22, 40)
    d.rounded_rectangle([1, 2, 20, 39], radius=6, fill=(120, 132, 144, 255), outline=(70, 80, 90, 255))
    d.rounded_rectangle([4, 5, 17, 35], radius=4, fill=(40, 48, 58, 255))
    for y in range(6, 35, 3): d.point((6 + (y * 7) % 10, y), fill=(220, 236, 248, 255))
    d.rectangle([5, 36, 16, 38], fill=(200, 60, 50, 255)); e.rectangle([5, 36, 16, 38], fill=WHITE)
    return im, em


# ================================================================ 06 Overtime

def turbine():
    """A turbine housing: a big ringed fan behind a grille, warm light leaking through the blades."""
    rnd = random.Random(601)
    im, em, d, e = new()
    panel(d, rnd, (84, 80, 72, 255), seams=False)
    d.ellipse([4, 4, 59, 59], fill=(40, 36, 30, 255), outline=(150, 140, 120, 255), width=2)
    d.ellipse([12, 12, 51, 51], fill=(255, 150, 60, 255)); e.ellipse([12, 12, 51, 51], fill=WHITE)
    for k in range(8):   # blades in front of the glow
        a = k * math.pi / 4 + .2
        pts = [(32, 32), (32 + 22 * math.cos(a), 32 + 22 * math.sin(a)), (32 + 22 * math.cos(a + .35), 32 + 22 * math.sin(a + .35))]
        d.polygon(pts, fill=(70, 64, 56, 255)); e.polygon(pts, fill=(0, 0, 0, 255))
    d.ellipse([27, 27, 37, 37], fill=(110, 104, 92, 255)); e.ellipse([27, 27, 37, 37], fill=(0, 0, 0, 255))
    for x in range(6, 60, 6): d.line([(x, 6), (x, 58)], fill=(30, 28, 24, 255))
    grain(im, rnd, 4)
    return im, em


def conduit():
    """A wall of cable trunking: bundled cables in yellow and black, a junction plate with an amber lamp."""
    rnd = random.Random(602)
    im, em, d, e = new(bg=(56, 54, 50, 255))
    for x in range(2, 64, 6):
        c = rnd.choice([(40, 40, 40), (190, 150, 40), (60, 60, 64), (150, 50, 40)])
        d.rectangle([x, 0, x + 4, 63], fill=c + (255,)); d.line([(x + 1, 0), (x + 1, 63)], fill=shade(c, 40))
    for y in (14, 48): d.rectangle([0, y, 63, y + 3], fill=(120, 116, 104, 255))
    d.rectangle([22, 22, 41, 41], fill=(110, 104, 92, 255), outline=(40, 38, 34, 255))
    d.ellipse([28, 26, 35, 33], fill=(255, 180, 60, 255)); e.ellipse([28, 26, 35, 33], fill=WHITE)
    text(d, 'HV', 32, 35, (230, 200, 60, 255))
    grain(im, rnd, 4)
    return im, em


def breakercab():
    """A breaker cabinet: rows of throw switches behind a mesh door, two red trip lamps."""
    rnd = random.Random(603)
    im, em, d, e = new()
    panel(d, rnd, (96, 100, 96, 255), seams=False)
    d.rectangle([6, 4, 57, 59], fill=(60, 62, 60, 255), outline=(30, 30, 30, 255))
    for row, y in enumerate((10, 24, 38)):
        for x in range(10, 54, 8):
            d.rectangle([x, y, x + 4, y + 9], fill=(30, 30, 30, 255)); up = rnd.random() < .6
            d.rectangle([x + 1, y + (1 if up else 5), x + 3, y + (4 if up else 8)], fill=(220, 220, 210, 255))
    for x in (14, 48): d.ellipse([x - 2, 51, x + 2, 55], fill=(255, 60, 40, 255)); e.ellipse([x - 2, 51, x + 2, 55], fill=WHITE)
    for y in range(4, 60, 3): d.line([(6, y), (57, y)], fill=(80, 82, 80, 120))
    grain(im, rnd, 4)
    return im, em


def treadplate():
    rnd = random.Random(604)
    im = Image.new('RGBA', (64, 64), (86, 86, 82, 255)); d = ImageDraw.Draw(im)
    for y in range(2, 64, 8):
        for x in range(2 + (y // 8 % 2) * 4, 64, 8):
            d.line([(x, y), (x + 3, y + 3)], fill=(130, 130, 124, 255)); d.line([(x + 1, y), (x + 4, y + 3)], fill=(60, 60, 56, 255))
    d.line([(0, 31), (63, 31)], fill=(56, 56, 52, 255)); d.line([(31, 0), (31, 63)], fill=(56, 56, 52, 255))
    for _ in range(4):
        x, y = rnd.randint(4, 56), rnd.randint(4, 56); d.ellipse([x, y, x + rnd.randint(4, 9), y + rnd.randint(2, 5)], fill=(50, 46, 40, 255))
    grain(im, rnd, 5)
    return im


def arcwelder():
    """The Arc Welder on the ground: a stubby rig with twin electrodes, a cable coil and a blue spark at the tips."""
    im, em, d, e = sprite(40, 18)
    d.rectangle([10, 5, 30, 12], fill=(200, 150, 40, 255), outline=(110, 80, 20, 255))
    d.rectangle([2, 6, 10, 7], fill=(150, 150, 150, 255)); d.rectangle([2, 10, 10, 11], fill=(150, 150, 150, 255))
    d.ellipse([0, 7, 4, 10], fill=(140, 200, 255, 255)); e.ellipse([0, 7, 4, 10], fill=WHITE)
    d.rectangle([16, 12, 20, 17], fill=(50, 50, 50, 255))
    for r in (6, 4): d.ellipse([30 - r + 4, 9 - r, 30 + r + 4, 9 + r], outline=(30, 30, 30, 255), width=2)
    text(d, 'ARC', 20, 6, (40, 30, 10, 255))
    return im, em


def toolcart():
    """A rolling tool cart: red drawers, a wrench on top."""
    im, em, d, e = sprite(26, 24)
    d.rectangle([2, 4, 23, 19], fill=(170, 40, 34, 255), outline=(90, 20, 16, 255))
    for y in (8, 12, 16): d.line([(4, y), (21, y)], fill=(110, 26, 22, 255)); d.rectangle([11, y - 2, 14, y - 1], fill=(200, 200, 200, 255))
    d.line([(5, 3), (18, 2)], fill=(170, 176, 180, 255), width=2)
    for x in (5, 20): d.ellipse([x - 2, 19, x + 2, 23], fill=(30, 30, 30, 255))
    return im, None


# ================================================================ 07 Lockdown

def cinderblock():
    """Brig cinderblock painted institutional grey-green, a yellow line at waist height."""
    rnd = random.Random(701)
    im, em, d, e = new(bg=(120, 130, 118, 255))
    for row, y in enumerate(range(0, 64, 10)):
        off = 0 if row % 2 == 0 else 10
        for x in range(-off, 64, 20):
            c = 120 + rnd.randint(-6, 6); d.rectangle([x, y, x + 19, y + 9], fill=(c, c + 10, c - 2, 255), outline=(92, 100, 90, 255))
    d.rectangle([0, 38, 63, 41], fill=(214, 180, 40, 255))
    d.rectangle([0, 58, 63, 63], fill=(64, 70, 62, 255))
    grain(im, rnd, 5)
    return im, None


def cellbars(open_):
    """A cell front: bars over a dark bunk room (open: the bars slid aside)."""
    rnd = random.Random(702)
    im, em, d, e = new(bg=(26, 28, 30, 255))
    d.rectangle([4, 40, 30, 46], fill=(70, 74, 70, 255)); d.rectangle([4, 46, 30, 49], fill=(40, 42, 40, 255))   # the bunk inside
    d.rectangle([0, 0, 63, 3], fill=(90, 96, 100, 255)); d.rectangle([0, 60, 63, 63], fill=(90, 96, 100, 255))
    xs = range(6, 64, 8) if not open_ else range(46, 64, 4)
    for x in xs:
        d.rectangle([x, 3, x + 2, 59], fill=(130, 138, 144, 255)); d.line([(x, 3), (x, 59)], fill=(180, 188, 194, 255))
    d.rectangle([0, 28, 63 if not open_ else 63, 30], fill=(110, 116, 120, 255)) if not open_ else None
    grain(im, rnd, 4)
    return im, None


def evidencecage():
    """The evidence lockers: wire mesh over shelves of tagged bags."""
    rnd = random.Random(703)
    im, em, d, e = new(bg=(50, 52, 54, 255))
    for y in (18, 40, 60): d.rectangle([0, y, 63, y + 2], fill=(120, 110, 90, 255))
    for y in (6, 28, 50):
        for x in range(2, 60, 10):
            c = rnd.choice([(170, 150, 110), (150, 160, 170), (120, 100, 80)])
            d.rectangle([x, y, x + 7, y + 11], fill=c + (255,)); d.rectangle([x + 2, y + 1, x + 5, y + 3], fill=(220, 60, 50, 255))
    for k in range(-64, 64, 6):
        d.line([(k, 0), (k + 64, 64)], fill=(140, 146, 150, 255)); d.line([(k + 64, 0), (k, 64)], fill=(140, 146, 150, 255))
    grain(im, rnd, 4)
    return im, None


def idscan(denied):
    """The ID scanner by the tram platform (Dec 30: it was the code keypad): a lens to look into over a small screen."""
    rnd = random.Random(706)
    im, em, d, e = new()
    panel(d, rnd, (96, 104, 114, 255), seams=False)
    d.rounded_rectangle([12, 4, 51, 59], radius=4, fill=(52, 58, 66, 255), outline=(150, 160, 170, 255))
    col = (255, 60, 44, 255) if denied else (110, 200, 255, 255)
    d.ellipse([20, 8, 43, 31], fill=(24, 27, 32, 255), outline=(176, 186, 196, 255)); d.ellipse([25, 13, 38, 26], fill=shade(col, -70)); d.ellipse([28, 16, 35, 23], fill=col)
    e.ellipse([25, 13, 38, 26], fill=WHITE); d.point([(29, 17), (30, 17)], fill=WHITE)
    d.rectangle([15, 35, 48, 50], fill=(18, 14, 14, 255)); e.rectangle([15, 35, 48, 50], fill=WHITE)
    if denied: text(d, 'NOT ON', 32, 37, col); text(d, 'FILE', 32, 44, col)
    else: text(d, 'SCAN', 32, 37, col); text(d, 'ID', 32, 44, col)
    for i in range(6): d.rectangle([17 + i * 5, 53, 19 + i * 5, 56], fill=(232, 185, 42, 255) if i % 2 else (30, 30, 30, 255))
    grain(im, rnd, 3)
    return im, em


def brigfloor():
    rnd = random.Random(704)
    im = Image.new('RGBA', (64, 64), (118, 118, 110, 255)); d = ImageDraw.Draw(im)
    for _ in range(600):
        c = rnd.randint(90, 140); d.point((rnd.randint(0, 63), rnd.randint(0, 63)), fill=(c, c, c - 6, 255))
    d.line([(0, 0), (63, 0)], fill=(80, 80, 74, 255)); d.line([(0, 0), (0, 63)], fill=(80, 80, 74, 255))
    d.ellipse([40, 44, 46, 48], fill=(60, 60, 56, 255))   # a drain
    return im


def repohook():
    """The Repo Hook on the ground: a launcher with a big barbed hook on the front and a cable drum."""
    im, em, d, e = sprite(42, 20)
    d.rectangle([12, 6, 34, 12], fill=(60, 66, 70, 255), outline=(30, 32, 34, 255))
    d.ellipse([28, 3, 40, 15], fill=(80, 86, 90, 255), outline=(30, 32, 34, 255)); d.ellipse([31, 6, 37, 12], fill=(40, 44, 46, 255))
    d.arc([1, 2, 13, 16], 90, 300, fill=(200, 200, 196, 255), width=2); d.polygon([(2, 4), (0, 0), (5, 3)], fill=(200, 200, 196, 255))
    d.rectangle([20, 12, 24, 18], fill=(40, 40, 40, 255)); d.rectangle([14, 7, 20, 9], fill=(230, 180, 30, 255))
    d.point((30, 9), fill=(255, 60, 40, 255)); e.point((30, 9), fill=WHITE)
    return im, em


def spoon():
    im, em, d, e = sprite(14, 6)
    d.line([(0, 3), (8, 3)], fill=(190, 194, 198, 255)); d.ellipse([8, 0, 13, 5], fill=(200, 204, 208, 255)); d.point((3, 2), fill=(240, 240, 240, 255))
    return im, None


def evidencebox():
    """A grey evidence box with a red seal: Buck's gear."""
    im, em, d, e = sprite(28, 20)
    d.rectangle([1, 4, 26, 19], fill=(120, 124, 120, 255), outline=(60, 62, 60, 255)); d.rectangle([1, 4, 26, 7], fill=(140, 144, 140, 255))
    d.rectangle([10, 9, 17, 14], fill=(220, 50, 40, 255)); text(d, 'EV', 14, 15, (40, 40, 40, 255))
    d.rectangle([20, 1, 25, 4], fill=(200, 190, 150, 255))
    return im, None


# ================================================================ 08 Hostile Takeover

def woodpanel():
    """Executive wood panelling: dark walnut boards, a brass rail, the carpet's edge."""
    rnd = random.Random(801)
    im, em, d, e = new(bg=(84, 52, 34, 255))
    for x in range(0, 64, 16):
        for y in range(64):
            c = 84 + int(10 * math.sin(y * .3 + x) + rnd.randint(-4, 4)); d.line([(x, y), (x + 15, y)], fill=(c, int(c * .62), int(c * .4), 255))
        d.line([(x, 0), (x, 63)], fill=(50, 30, 20, 255))
    d.rectangle([0, 36, 63, 38], fill=(196, 160, 80, 255)); d.line([(0, 36), (63, 36)], fill=(240, 210, 130, 255))
    d.rectangle([0, 60, 63, 63], fill=(60, 30, 40, 255))
    return im, None


def glassoffice():
    """A glass office wall: frosted band with GORGON etched, the office dim behind, a chair's back."""
    rnd = random.Random(802)
    im, em, d, e = new(bg=(60, 70, 78, 255))
    d.rectangle([0, 0, 63, 63], fill=(70, 86, 96, 255))
    d.rectangle([18, 30, 34, 50], fill=(40, 44, 48, 255)); d.rectangle([14, 50, 38, 54], fill=(44, 40, 36, 255))   # a desk chair and desk
    d.rectangle([0, 22, 63, 30], fill=(190, 204, 212, 255)); text(d, 'GORGON', 32, 24, (150, 164, 172, 255))
    for x in (0, 31, 62): d.rectangle([x, 0, x + 1, 63], fill=(160, 166, 170, 255))
    for k in range(5): d.line([(k * 14, 0), (k * 14 + 20, 20)], fill=(110, 130, 142, 255))
    grain(im, rnd, 3)
    return im, None


def boardportrait():
    """A portrait of the Gorgon board on wood panelling: five suits, no faces drawn in, a brass plate."""
    im, em = woodpanel()
    d = ImageDraw.Draw(im)
    d.rectangle([8, 6, 55, 34], fill=(150, 120, 60, 255)); d.rectangle([10, 8, 53, 32], fill=(36, 34, 40, 255))
    for i, x in enumerate((14, 22, 30, 38, 46)):
        d.ellipse([x - 1, 12 + i % 2, x + 5, 18 + i % 2], fill=(170, 150, 130, 255)); d.rectangle([x - 2, 19 + i % 2, x + 6, 32], fill=(30, 32, 50, 255))
        d.polygon([(x + 2, 20), (x + 1, 24), (x + 3, 24)], fill=(160, 30, 30, 255))
    d.rectangle([19, 44, 44, 52], fill=(200, 170, 80, 255)); text(d, 'BOARD', 32, 46, (80, 60, 20, 255))
    return im, None


def gorgonmark():
    """The Gorgon logo on a black lobby wall, lit from below."""
    rnd = random.Random(804)
    im, em, d, e = new(bg=(22, 22, 26, 255))
    d.ellipse([16, 8, 47, 39], outline=(200, 170, 80, 255), width=2)
    for k in range(7):   # snakes for hair
        a = -math.pi + k * math.pi / 6
        d.arc([16 + 14 * math.cos(a) - 6, 22 + 14 * math.sin(a) - 6, 16 + 14 * math.cos(a) + 22, 22 + 14 * math.sin(a) + 6], 0, 180, fill=(200, 170, 80, 255))
    d.ellipse([27, 19, 30, 22], fill=(200, 170, 80, 255)); d.ellipse([34, 19, 37, 22], fill=(200, 170, 80, 255))
    text(d, 'GORGON', 32, 46, (220, 190, 100, 255)); e.rectangle([0, 0, 63, 63], fill=(0, 0, 0, 255))
    for y in range(50, 64): d.line([(0, y), (63, y)], fill=(40 + (y - 50) * 4, 34 + (y - 50) * 3, 26, 255))
    grain(im, rnd, 3)
    return im, None


def boardcarpet():
    rnd = random.Random(805)
    im = Image.new('RGBA', (64, 64), (96, 30, 40, 255)); d = ImageDraw.Draw(im)
    for y in range(0, 64, 16):
        for x in range(0, 64, 16):
            d.polygon([(x + 8, y + 2), (x + 14, y + 8), (x + 8, y + 14), (x + 2, y + 8)], outline=(150, 110, 50, 255))
    grain(im, rnd, 6)
    return im


def visor():
    """Sable's visor filter: a slim tinted lens in a silver frame, a green status dot."""
    im, em, d, e = sprite(26, 12)
    d.rounded_rectangle([1, 2, 24, 9], radius=3, fill=(60, 180, 150, 255), outline=(190, 196, 200, 255))
    d.line([(4, 4), (12, 4)], fill=(170, 240, 220, 255)); d.ellipse([20, 4, 22, 6], fill=(80, 255, 120, 255)); e.ellipse([20, 4, 22, 6], fill=WHITE)
    e.rounded_rectangle([3, 3, 18, 8], radius=2, fill=WHITE)
    return im, em


def desk():
    """An executive desk: dark wood, a green lamp, a nameplate."""
    im, em, d, e = sprite(40, 22)
    d.rectangle([1, 8, 38, 21], fill=(80, 46, 30, 255), outline=(40, 22, 14, 255)); d.rectangle([1, 8, 38, 10], fill=(110, 66, 40, 255))
    d.rectangle([28, 2, 33, 4], fill=(40, 150, 80, 255)); d.line([(30, 5), (30, 8)], fill=(200, 170, 80, 255))
    e.rectangle([28, 2, 33, 4], fill=WHITE)
    d.rectangle([8, 5, 18, 8], fill=(200, 170, 80, 255))
    return im, em


def plant():
    """A potted office plant, gone yellow at the edges."""
    im, em, d, e = sprite(20, 30)
    d.polygon([(5, 22), (15, 22), (13, 29), (7, 29)], fill=(150, 150, 150, 255))
    rnd = random.Random(806)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * .32; L = 12 + rnd.randint(0, 6)
        d.line([(10, 22), (10 + L * math.cos(a), 22 + L * math.sin(a))], fill=rnd.choice([(60, 130, 60, 255), (90, 150, 60, 255), (170, 170, 70, 255)]), width=2)
    return im, None


# ================================================================ 09 Deep Pockets

def rockface(seed=901, base=(92, 78, 64)):
    """Bare rock cut by the drills: chunky faces, drill scars running down."""
    rnd = random.Random(seed)
    im, em, d, e = new(bg=base + (255,))
    for _ in range(40):
        x, y, r = rnd.randint(-4, 64), rnd.randint(-4, 64), rnd.randint(5, 13)
        c = shade(base, rnd.randint(-22, 18)); pts = [(x + r * math.cos(k * 1.1 + rnd.random()), y + r * math.sin(k * 1.1 + rnd.random())) for k in range(6)]
        d.polygon(pts, fill=c); d.line(pts[:3], fill=shade(base, 30))
    for x in (12, 40): d.line([(x, 0), (x + 2, 63)], fill=shade(base, -30), width=2)
    grain(im, rnd, 7)
    return im, None


def orevein():
    """Rock with a seam of glowing ore: whatever the Maiden came here to dig."""
    im, _ = rockface(902, (70, 62, 60))
    em = Image.new('RGBA', (64, 64), (0, 0, 0, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    rnd = random.Random(903)
    pts = [(0, 40)] + [(x, 40 + 9 * math.sin(x * .12) + rnd.randint(-3, 3)) for x in range(6, 70, 6)]
    for w, c in ((7, (120, 40, 140)), (4, (200, 80, 230)), (1, (255, 200, 255))): d.line(pts, fill=c + (255,), width=w)
    e.line(pts, fill=WHITE, width=4)
    for _ in range(10):
        x, y = rnd.randint(4, 60), rnd.randint(8, 60); d.rectangle([x, y, x + 1, y + 1], fill=(220, 120, 255, 255)); e.rectangle([x, y, x + 1, y + 1], fill=WHITE)
    return im, em


def shoring():
    """Timber shoring against rock: two posts and a cap beam, a caged work lamp."""
    im, _ = rockface(904)
    em = Image.new('RGBA', (64, 64), (0, 0, 0, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    for x in (6, 50): d.rectangle([x, 8, x + 7, 63], fill=(120, 84, 48, 255)); d.line([(x + 2, 8), (x + 2, 63)], fill=(150, 108, 64, 255))
    d.rectangle([0, 2, 63, 9], fill=(110, 76, 42, 255)); d.line([(0, 3), (63, 3)], fill=(146, 104, 60, 255))
    d.ellipse([28, 10, 35, 17], fill=(255, 220, 140, 255)); e.ellipse([28, 10, 35, 17], fill=WHITE)
    d.line([(31, 9), (31, 11)], fill=(40, 40, 40, 255)); d.arc([27, 10, 36, 18], 0, 180, fill=(40, 40, 40, 255))
    return im, em


def gravel():
    rnd = random.Random(905)
    im = Image.new('RGBA', (64, 64), (84, 74, 62, 255)); d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63); c = rnd.randint(60, 130)
        d.ellipse([x, y, x + rnd.randint(1, 3), y + rnd.randint(1, 2)], fill=(c, int(c * .88), int(c * .74), 255))
    for y in (20, 44): d.line([(0, y), (63, y)], fill=(70, 50, 30, 255))   # cart rails' sleepers
    return im


def mininglaser():
    """The Mining Laser on the ground: a heavy yellow emitter with a violet crystal and a battery pack."""
    im, em, d, e = sprite(44, 20)
    d.rectangle([8, 5, 32, 13], fill=(210, 170, 30, 255), outline=(110, 80, 10, 255))
    d.polygon([(0, 9), (8, 5), (8, 13)], fill=(60, 60, 60, 255)); d.ellipse([1, 7, 5, 11], fill=(220, 120, 255, 255)); e.ellipse([1, 7, 5, 11], fill=WHITE)
    d.rectangle([32, 3, 42, 15], fill=(60, 64, 68, 255)); d.rectangle([34, 6, 40, 8], fill=(80, 255, 120, 255)); e.rectangle([34, 6, 40, 8], fill=WHITE)
    d.rectangle([18, 13, 22, 19], fill=(40, 40, 40, 255)); d.line([(10, 7), (30, 7)], fill=(240, 210, 80, 255))
    return im, em


def orecart():
    """An ore cart heaped with glowing rock."""
    im, em, d, e = sprite(30, 24)
    d.polygon([(2, 8), (27, 8), (24, 19), (5, 19)], fill=(90, 92, 96, 255), outline=(40, 42, 44, 255))
    rnd = random.Random(906)
    for _ in range(14):
        x, y = rnd.randint(4, 24), rnd.randint(2, 8); c = rnd.choice([(110, 96, 80), (200, 80, 230), (90, 80, 70)])
        d.ellipse([x, y, x + 4, y + 4], fill=c + (255,))
        if c[0] == 200: e.ellipse([x, y, x + 4, y + 4], fill=WHITE)
    for x in (8, 21): d.ellipse([x - 3, 18, x + 3, 23], fill=(30, 30, 30, 255))
    return im, em


def drillbit():
    """A spent drill head, taller than Buck, stood on its end."""
    im, em, d, e = sprite(24, 44)
    d.polygon([(12, 0), (22, 26), (2, 26)], fill=(130, 126, 120, 255), outline=(60, 58, 54, 255))
    for y in range(6, 26, 5): d.line([(12 - y * .4, y), (12 + y * .4, y + 3)], fill=(90, 86, 80, 255))
    d.rectangle([6, 26, 17, 43], fill=(80, 76, 70, 255)); d.rectangle([4, 38, 19, 43], fill=(200, 170, 30, 255))
    return im, None


# ================================================================ 10 Gut Check

def fleshwall():
    """The ship's wall gone to biomass: raw pink tissue over a few plates, glistening, ribbed."""
    rnd = random.Random(1001)
    im, em, d, e = new(bg=(150, 70, 80, 255))
    for _ in range(50):
        x, y, r = rnd.randint(-6, 70), rnd.randint(-6, 70), rnd.randint(5, 12)
        c = rnd.choice([(170, 84, 92), (130, 56, 66), (190, 110, 112), (110, 40, 52)]); d.ellipse([x - r, y - r, x + r, y + r * .8], fill=c + (255,))
    for y in range(4, 64, 12): d.arc([-10, y, 74, y + 10], 200, 340, fill=(100, 34, 46, 255), width=2)   # ribs
    d.polygon([(44, 0), (63, 0), (63, 18), (52, 14)], fill=(90, 96, 100, 255))   # a plate still showing
    for _ in range(30): d.point((rnd.randint(0, 63), rnd.randint(0, 63)), fill=(240, 200, 200, 255))
    grain(im, rnd, 6)
    return im, None


def veins():
    """Tissue threaded with veins that glow a sick yellow-green: the Heart is close."""
    im, _ = fleshwall()
    em = Image.new('RGBA', (64, 64), (0, 0, 0, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    rnd = random.Random(1002)
    def branch(x, y, a, L, w):
        if L < 4 or w < 1: return
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        d.line([(x, y), (x2, y2)], fill=(200, 230, 90, 255), width=w); e.line([(x, y), (x2, y2)], fill=WHITE, width=max(1, w - 1))
        branch(x2, y2, a + rnd.uniform(-.6, -.2), L * .7, w - 1); branch(x2, y2, a + rnd.uniform(.2, .6), L * .7, w - 1)
    branch(32, 63, -math.pi / 2, 22, 4); branch(0, 20, 0, 16, 3)
    return im, em


def biotank():
    """A biomass tank: a glass cylinder full of murky green with something curled up inside."""
    rnd = random.Random(1003)
    im, em, d, e = new()
    panel(d, rnd, (80, 84, 80, 255), seams=False)
    d.rectangle([14, 2, 49, 61], fill=(40, 44, 42, 255))
    d.rounded_rectangle([17, 6, 46, 57], radius=8, fill=(80, 140, 60, 255)); e.rounded_rectangle([17, 6, 46, 57], radius=8, fill=WHITE)
    d.ellipse([24, 20, 40, 40], fill=(150, 90, 90, 255)); d.arc([26, 22, 38, 36], 30, 300, fill=(110, 60, 64, 255), width=2)
    e.ellipse([24, 20, 40, 40], fill=(0, 0, 0, 255))
    for _ in range(12): x, y = rnd.randint(19, 44), rnd.randint(8, 55); d.ellipse([x, y, x + 2, y + 2], outline=(170, 220, 140, 255))
    d.line([(20, 8), (20, 55)], fill=(170, 220, 150, 255))
    return im, em


def fleshfloor():
    rnd = random.Random(1004)
    im = Image.new('RGBA', (64, 64), (120, 56, 62, 255)); d = ImageDraw.Draw(im)
    for _ in range(36):
        x, y, r = rnd.randint(0, 63), rnd.randint(0, 63), rnd.randint(3, 8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(140, 66, 72), (100, 44, 52), (150, 84, 86)]) + (255,))
    grain(im, rnd, 6)
    return im


def foreclosure():
    """The Foreclosure Cannon on the ground: a fat black barrel with a gold GORGON band, a drum magazine."""
    im, em, d, e = sprite(46, 22)
    d.rectangle([6, 5, 34, 15], fill=(36, 36, 40, 255), outline=(14, 14, 16, 255)); d.ellipse([0, 4, 10, 16], fill=(20, 20, 22, 255))
    d.ellipse([2, 6, 8, 14], fill=(255, 120, 40, 255)); e.ellipse([3, 7, 7, 13], fill=WHITE)
    d.rectangle([16, 5, 21, 15], fill=(200, 170, 70, 255))
    d.ellipse([30, 2, 45, 18], fill=(60, 60, 66, 255), outline=(20, 20, 22, 255)); d.ellipse([34, 6, 41, 13], fill=(90, 90, 96, 255))
    d.rectangle([22, 15, 26, 21], fill=(30, 30, 30, 255))
    return im, em


def polyp():
    """A biomass polyp grown out of the floor, glowing at the tip."""
    im, em, d, e = sprite(20, 34)
    d.polygon([(4, 33), (16, 33), (13, 12), (10, 4), (7, 12)], fill=(160, 76, 86, 255), outline=(100, 40, 50, 255))
    d.ellipse([7, 2, 13, 8], fill=(220, 240, 120, 255)); e.ellipse([7, 2, 13, 8], fill=WHITE)
    for y in (14, 20, 26): d.arc([5, y, 15, y + 5], 0, 180, fill=(120, 50, 60, 255))
    return im, em


# ================================================================ 11 Breach of Contract

def cavitystone(seed=1101):
    """The cavity's stone: not rock the Ruin made. Dark, glassy, cut with violet glyphs that light from inside."""
    rnd = random.Random(seed)
    im, em, d, e = new(bg=(34, 30, 44, 255))
    for _ in range(30):
        x, y, r = rnd.randint(-4, 68), rnd.randint(-4, 68), rnd.randint(6, 14)
        d.polygon([(x + r * math.cos(k * 1.26 + seed), y + r * math.sin(k * 1.26 + seed)) for k in range(5)], fill=shade((34, 30, 44), rnd.randint(-8, 16)))
    for gx in (12, 32, 52):
        for gy in (14, 38):
            if rnd.random() < .7:
                g = [(gx + rnd.randint(-4, 4), gy + rnd.randint(-6, 6)) for _ in range(4)]
                d.line(g, fill=(180, 120, 255, 255), width=1); e.line(g, fill=WHITE, width=1)
    grain(im, rnd, 4)
    return im, em


def sealwall():
    """The Seal: a great disc of the cavity stone, ringed with glyphs, a Gorgon survey stake hammered into it."""
    im, em = cavitystone(1102)
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    d.ellipse([4, 4, 59, 59], fill=(30, 24, 40, 255), outline=(200, 150, 255, 255), width=2); e.ellipse([4, 4, 59, 59], outline=WHITE, width=2)
    for k in range(16):
        a = k * math.pi / 8; x, y = 32 + 23 * math.cos(a), 32 + 23 * math.sin(a)
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(220, 180, 255, 255)); e.rectangle([x - 1, y - 1, x + 1, y + 1], fill=WHITE)
    d.ellipse([24, 24, 39, 39], fill=(80, 50, 110, 255)); e.ellipse([27, 27, 36, 36], fill=WHITE)
    d.polygon([(40, 44), (44, 40), (56, 58), (54, 60)], fill=(220, 140, 40, 255))   # the survey stake, orange
    return im, em


def shaftstone():
    rnd = random.Random(1103)
    im = Image.new('RGBA', (64, 64), (40, 36, 50, 255)); d = ImageDraw.Draw(im)
    for _ in range(18):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63); d.line([(x, y), (x + rnd.randint(-10, 10), y + rnd.randint(-10, 10))], fill=(26, 22, 34, 255))
    for _ in range(6): d.point((rnd.randint(0, 63), rnd.randint(0, 63)), fill=(170, 120, 230, 255))
    grain(im, rnd, 4)
    return im


def standingstone():
    """A standing stone in the cavity, glyphs lit down its face."""
    im, em, d, e = sprite(20, 46)
    d.polygon([(4, 45), (16, 45), (17, 8), (11, 0), (5, 6)], fill=(46, 40, 60, 255), outline=(24, 20, 32, 255))
    for y in range(10, 42, 7):
        d.line([(9, y), (12, y + 3), (10, y + 5)], fill=(190, 130, 255, 255)); e.line([(9, y), (12, y + 3), (10, y + 5)], fill=WHITE)
    return im, em


# ================================================================ 12 Final Notice

def choirwall(glow):
    """The Choir: bodies grown into the wall, pale and close, mouths open; the glowing version sings."""
    rnd = random.Random(1201 + glow)
    im, em, d, e = new(bg=(70, 60, 64, 255))
    for row in range(3):
        for k in range(4):
            x, y = 2 + k * 16 + (row % 2) * 8, row * 22 - 4
            d.ellipse([x, y, x + 12, y + 14], fill=(176, 164, 156, 255)); d.rectangle([x + 1, y + 12, x + 11, y + 24], fill=(150, 136, 130, 255))
            d.ellipse([x + 3, y + 5, x + 5, y + 7], fill=(40, 30, 34, 255)); d.ellipse([x + 7, y + 5, x + 9, y + 7], fill=(40, 30, 34, 255))
            d.ellipse([x + 4, y + 9, x + 8, y + 13], fill=(30, 20, 24, 255))
            if glow:
                d.ellipse([x + 4, y + 9, x + 8, y + 13], fill=(255, 220, 160, 255)); e.ellipse([x + 4, y + 9, x + 8, y + 13], fill=WHITE)
    for _ in range(20): d.line([(rnd.randint(0, 63), rnd.randint(0, 63)), (rnd.randint(0, 63), rnd.randint(0, 63))], fill=(110, 80, 86, 255))
    grain(im, rnd, 5)
    return im, (em if glow else None)


def hymnpillar():
    """A pillar of fused bodies around a light, ribs like organ pipes."""
    rnd = random.Random(1203)
    im, em, d, e = new(bg=(60, 52, 58, 255))
    for x in range(4, 64, 8):
        h = 10 + (x * 7) % 18; d.rectangle([x, h, x + 5, 63], fill=(160, 146, 140, 255)); d.line([(x, h), (x, 63)], fill=(200, 190, 184, 255))
        d.ellipse([x, h - 4, x + 5, h + 2], fill=(255, 230, 180, 255)); e.ellipse([x + 1, h - 3, x + 4, h + 1], fill=WHITE)
    grain(im, rnd, 4)
    return im, em


def choirfloor():
    rnd = random.Random(1204)
    im = Image.new('RGBA', (64, 64), (92, 80, 84, 255)); d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63)
        d.arc([x - 6, y - 4, x + 6, y + 4], rnd.randint(0, 180), rnd.randint(181, 360), fill=(120, 104, 108, 255))
    grain(im, rnd, 5)
    return im


def choirpillar():
    """A Choir column standing free: three figures fused back to back, singing."""
    im, em, d, e = sprite(24, 50)
    d.rectangle([5, 10, 18, 49], fill=(160, 146, 140, 255), outline=(90, 80, 82, 255))
    for y in (2, 18, 34):
        d.ellipse([6, y, 17, y + 12], fill=(186, 174, 166, 255)); d.ellipse([10, y + 7, 13, y + 10], fill=(255, 220, 160, 255)); e.ellipse([10, y + 7, 13, y + 10], fill=WHITE)
    return im, em


# ================================================================ output

TEXTURES = {
    'frostwall': frostwall, 'cryopod': lambda: cryopod(True), 'cryopoddark': lambda: cryopod(False), 'coolant': coolant,
    'turbine': turbine, 'conduit': conduit, 'breakercab': breakercab,
    'cinderblock': cinderblock, 'cellbars': lambda: cellbars(False), 'cellbarsopen': lambda: cellbars(True), 'evidencecage': evidencecage,
    'idscan': lambda: idscan(False), 'idscandeny': lambda: idscan(True),
    'woodpanel': woodpanel, 'glassoffice': glassoffice, 'boardportrait': boardportrait, 'gorgonmark': gorgonmark,
    'rockface': rockface, 'orevein': orevein, 'shoring': shoring,
    'fleshwall': fleshwall, 'veins': veins, 'biotank': biotank,
    'cavitystone': cavitystone, 'sealwall': sealwall,
    'choirwall': lambda: choirwall(False), 'choirsing': lambda: choirwall(True), 'hymnpillar': hymnpillar,
}
FLOORS = {'frostplate': frostplate, 'treadplate': treadplate, 'brigfloor': brigfloor, 'boardcarpet': boardcarpet,
          'gravel': gravel, 'fleshfloor': fleshfloor, 'shaftstone': shaftstone, 'choirfloor': choirfloor}
SPRITES = {'cryolance': cryolance, 'openpod': openpod, 'arcwelder': arcwelder, 'toolcart': toolcart,
           'repohook': repohook, 'spoon': spoon, 'evidencebox': evidencebox, 'visor': visor, 'desk': desk, 'plant': plant,
           'mininglaser': mininglaser, 'orecart': orecart, 'drillbit': drillbit, 'foreclosure': foreclosure, 'polyp': polyp,
           'standingstone': standingstone, 'choirpillar': choirpillar}


def main(core):
    tex, spr, flo = (os.path.join(core, k) for k in ('textures', 'sprites', 'floors'))
    def save(folder, name, pair):
        im, em = pair
        im.save(os.path.join(folder, name + '.png'))
        if em is not None: em.save(os.path.join(folder, name + '.em.png'))
        return em is not None
    tdefs = {}
    hull = Image.open(os.path.join(tex, 'hull.png')).convert('RGBA'); crack = Image.open(os.path.join(tex, 'crack_hull.png')).convert('RGBA')
    for k, f in TEXTURES.items():
        pair = f(); assert pair[0].size == (64, 64), k
        tdefs[k] = dict(file=f'textures/{k}.png') | (dict(emissive=f'textures/{k}.em.png') if save(tex, k, pair) else {})
        # its breakable version, for a secret door in a wall of this kind (the same crack and orange tell as Part 1's)
        tdefs['crack_' + k] = dict(file=f'textures/crack_{k}.png') | (
            dict(emissive=f'textures/crack_{k}.em.png') if save(tex, 'crack_' + k, (cracked(pair[0].convert('RGBA'), crack, hull), pair[1])) else {})
    fdefs = {}
    for k, f in FLOORS.items():
        f().save(os.path.join(flo, k + '.png')); fdefs[k] = dict(file=f'floors/{k}.png')
    sdefs = {}
    for k, f in SPRITES.items():
        pair = f(); glow = save(spr, k, pair)
        sdefs[k] = dict(file=f'sprites/{k}.png', w=pair[0].width, h=pair[0].height) | (dict(emissive=f'sprites/{k}.em.png') if glow else {})
    print(f'drew {len(tdefs)} textures, {len(fdefs)} floors, {len(sdefs)} sprites')
    return tdefs, fdefs, sdefs


if __name__ == '__main__':
    main(sys.argv[1])
