"""Deck 03 art drawn in code (engine 1.7): every Deck 03 texture and sprite, with glow maps where something lights up.

    python3 art_deck03.py <core dir>        (writes into <core>/textures and <core>/sprites; returns the art.json entries)

Textures are 64x64 in the house style (flat pixel art, a little grain, riveted panels where it's metal). Sprites are
small pickups and props, sized like the ones they sit beside. Glow maps (`.em.png`) are white where a pixel is a
light. Everything is deterministic (fixed seeds), so a rebuild gives the same files.

Textures: the spore growth over a doorway (`sporedoor`), the greenhouse and dome glass, seed racks, tree trunks,
cave rock, grain terraces, a root-strangled wall, Okafor's relay terminal (off and playing), the scrubber valves
(faulted and running), the Atmosphere Control vent console (off and venting), the DO NOT FEED sign, the Root
Chamber door, and breakable versions of glass, racks, rock and terraces.
Sprites: the Purge Torch, a fuel can, Okafor's sample case, the rooter tissue and spore pod core samples, a planter,
the singing plant, and two flame tongues for the torch's stream.
"""
import math, os, random, sys
from PIL import Image, ImageDraw

S = 64
FONT = {  # 3x5 pixel font, rows top to bottom
    'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111',
    'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101', 'I': '111010010010111', 'K': '101101110101101',
    'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100',
    'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010', 'U': '101101101101111', 'V': '101101101101010',
    'W': '101101111111101', 'Y': '101101010010010', 'X': '101101010101101', '-': '000000111000000', '.': '000000000000010',
    '!': '010010010000010', '0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
    ' ': '0' * 15}


def text(d, s, cx, y, col, k=1):
    w = (4 * len(s) - 1) * k; x = cx - w // 2
    for ch in s:
        for i, b in enumerate(FONT[ch]):
            if b == '1': d.rectangle((x + (i % 3) * k, y + (i // 3) * k, x + (i % 3) * k + k - 1, y + (i // 3) * k + k - 1), fill=col)
        x += 4 * k


def new(w=S, h=S, bg=(0, 0, 0, 255)):
    im = Image.new('RGBA', (w, h), bg); em = Image.new('RGBA', (w, h), (0, 0, 0, 255))
    return im, em, ImageDraw.Draw(im), ImageDraw.Draw(em)


def grain(im, rnd, amt=10, box=None):
    px = im.load(); x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a == 0: continue
            n = rnd.randint(-amt, amt); px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)), a)


def panel(d, rnd, col, seams=True, rivets=True):
    """A riveted metal plate in `col`, split into four, like the hull textures."""
    d.rectangle([0, 0, 63, 63], fill=col)
    dark = tuple(max(0, c - 26) for c in col[:3]) + (255,)
    if seams:
        d.line([(0, 31), (63, 31)], fill=dark); d.line([(31, 0), (31, 63)], fill=dark)
    if rivets:
        for x in (4, 27, 36, 59):
            for y in (4, 27, 36, 59): d.point((x, y), fill=(24, 26, 28, 255)); d.point((x + 1, y + 1), fill=(150, 156, 160, 255))


def spore_door():
    rnd = random.Random(303)
    im, em, d, e = new(bg=(34, 30, 16, 255))
    # the old door underneath shows at the top corners: a hint that this used to be a doorway
    d.rectangle([0, 0, 63, 5], fill=(58, 62, 66, 255)); d.rectangle([0, 0, 4, 63], fill=(48, 52, 56, 255)); d.rectangle([59, 0, 63, 63], fill=(48, 52, 56, 255))
    for _ in range(46):   # lumps of growth, darker at the back
        x, y, r = rnd.randint(2, 61), rnd.randint(4, 63), rnd.randint(4, 10)
        c = rnd.choice([(52, 48, 22), (64, 70, 28), (78, 86, 34), (46, 40, 20), (90, 96, 40)])
        d.ellipse([x - r, y - r, x + r, y + r * 0.9], fill=c + (255,))
        d.arc([x - r, y - r, x + r, y + r * 0.9], 200, 320, fill=(120, 128, 60, 255))
    for k in range(6):    # roots roping over the frame
        x0 = rnd.choice([1, 3, 60, 62]); pts = []
        for i in range(12):
            y = i * 6; pts.append((x0 + math.sin(i * 0.9 + k) * 4 + (k - 2.5) * 1.5, y))
        d.line(pts, fill=(70, 46, 22, 255), width=3); d.line(pts, fill=(104, 72, 36, 255), width=1)
    for _ in range(9):    # spore pods: a rim, a pale body, and a glowing center
        x, y, r = rnd.randint(10, 54), rnd.randint(12, 58), rnd.randint(3, 6)
        d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=(60, 54, 20, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 176, 58, 255))
        d.ellipse([x - r + 2, y - r + 2, x + r - 2, y + r - 2], fill=(206, 240, 90, 255))
        e.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=(150, 150, 150, 255))
        e.ellipse([x - r + 2, y - r + 2, x + r - 2, y + r - 2], fill=(255, 255, 255, 255))
    for _ in range(40):   # fine spores in the air
        x, y = rnd.randint(0, 63), rnd.randint(0, 63)
        d.point((x, y), fill=(200, 230, 100, 255)); e.point((x, y), fill=(120, 120, 120, 255))
    return im, em


# ---------------------------------------------------------------- textures

def glasshouse():
    """Greenhouse glass: four panes in white-painted mullions, leaves pressed against the inside, beads of condensation."""
    rnd = random.Random(31)
    im, em, d, e = new(bg=(24, 46, 34, 255))
    for _ in range(26):   # leaves behind the glass, dark and blurred
        x, y, r = rnd.randint(0, 63), rnd.randint(8, 63), rnd.randint(4, 9)
        c = rnd.choice([(34, 72, 40), (44, 92, 48), (30, 60, 36), (58, 110, 54)])
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=c + (255,))
        d.line([(x - r + 2, y), (x + r - 2, y)], fill=(70, 130, 64, 255))
    d.rectangle([0, 0, 63, 63], outline=(190, 198, 192, 255), width=3)
    d.line([(31, 0), (31, 63)], fill=(190, 198, 192, 255), width=3); d.line([(0, 31), (63, 31)], fill=(190, 198, 192, 255), width=3)
    for x0, y0 in ((3, 3), (34, 3), (3, 34), (34, 34)):   # a highlight across each pane
        d.line([(x0 + 2, y0 + 14), (x0 + 14, y0 + 2)], fill=(150, 190, 170, 255)); d.line([(x0 + 4, y0 + 16), (x0 + 16, y0 + 4)], fill=(110, 160, 140, 255))
    for _ in range(60):   # condensation
        x, y = rnd.randint(3, 60), rnd.randint(3, 60)
        if x % 31 > 2 and y % 31 > 2: d.point((x, y), fill=(140, 180, 160, 255))
    grain(im, rnd, 5)
    return im, None


def domeglass():
    """The Orchard Dome's glass: curved ribs against the dark, a few stars, and Ruin's glow low on the left."""
    rnd = random.Random(32)
    im, em, d, e = new(bg=(6, 8, 14, 255))
    d.ellipse([-30, 34, 22, 86], fill=(46, 22, 30, 255)); d.ellipse([-26, 38, 18, 82], fill=(70, 32, 40, 255))   # Ruin, rising
    for _ in range(22):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63); c = rnd.choice([(200, 200, 220), (150, 150, 180), (255, 255, 255)])
        d.point((x, y), fill=c + (255,)); e.point((x, y), fill=(255, 255, 255, 255))
    rib = (84, 92, 100, 255)
    for x in (0, 21, 42, 63): d.line([(x, 0), (x + (32 - x) * 0.18, 63)], fill=rib, width=3)   # the ribs lean in toward the top of the dome
    for y in (16, 40): d.arc([-40, y, 104, y + 60], 200, 340, fill=rib, width=2)
    return im, em


def seedrack():
    """Seed bank racks: four shelves of labelled canisters, one light green, the cold store frosting the edges."""
    rnd = random.Random(33)
    im, em, d, e = new(bg=(58, 64, 70, 255))
    for y in (0, 16, 32, 48):
        d.rectangle([0, y, 63, y + 2], fill=(110, 118, 126, 255)); d.line([(0, y + 3), (63, y + 3)], fill=(30, 34, 38, 255))
        for x in range(2, 62, 10):
            body = rnd.choice([(170, 176, 180), (150, 158, 164), (190, 150, 70)])
            d.rectangle([x, y + 5, x + 7, y + 15], fill=body + (255,)); d.rectangle([x, y + 5, x + 7, y + 6], fill=(80, 86, 92, 255))
            d.rectangle([x + 1, y + 9, x + 6, y + 11], fill=(230, 226, 206, 255)); d.point((x + 2, y + 10), fill=(60, 60, 60, 255)); d.point((x + 4, y + 10), fill=(60, 60, 60, 255))
            if rnd.random() < 0.3:
                d.point((x + 6, y + 13), fill=(90, 255, 120, 255)); e.point((x + 6, y + 13), fill=(255, 255, 255, 255))
    for _ in range(80):   # frost
        x, y = rnd.choice([rnd.randint(0, 5), rnd.randint(58, 63)]), rnd.randint(0, 63)
        d.point((x, y), fill=(210, 226, 236, 255))
    d.rectangle([0, 0, 1, 63], fill=(40, 44, 48, 255)); d.rectangle([62, 0, 63, 63], fill=(40, 44, 48, 255))
    grain(im, rnd, 5)
    return im, em


def bark(seed, base, ridge, knots=0, roots=False):
    rnd = random.Random(seed)
    im, em, d, e = new(bg=base + (255,))
    for x in range(0, 64, 5):   # long vertical ridges, wavering
        pts = [(x + math.sin(y * 0.18 + x) * 1.6 + rnd.uniform(-0.6, 0.6), y) for y in range(0, 65, 4)]
        d.line(pts, fill=ridge + (255,), width=2)
        d.line([(p[0] + 1.5, p[1]) for p in pts], fill=tuple(max(0, c - 22) for c in base) + (255,), width=1)
    for _ in range(knots):
        x, y, r = rnd.randint(10, 54), rnd.randint(10, 54), rnd.randint(4, 7)
        d.ellipse([x - r, y - r - 2, x + r, y + r + 2], fill=tuple(max(0, c - 30) for c in base) + (255,))
        d.ellipse([x - r + 2, y - r, x + r - 2, y + r], fill=ridge + (255,)); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(30, 20, 14, 255))
    if roots:   # aerial roots dropping from above, the fig's
        for k in range(4):
            x0 = 8 + k * 15 + rnd.randint(-3, 3)
            pts = [(x0 + math.sin(y * 0.15 + k * 2) * 3, y) for y in range(0, 65, 4)]
            d.line(pts, fill=(96, 76, 54, 255), width=3); d.line(pts, fill=(130, 104, 74, 255), width=1)
    grain(im, rnd, 8)
    return im, None


def caverock():
    """Fungus Caves: dark wet rock, shelf fungus on it, a few caps that glow faint blue-green."""
    rnd = random.Random(36)
    im, em, d, e = new(bg=(40, 38, 42, 255))
    for _ in range(30):   # rock faces
        x, y, r = rnd.randint(0, 63), rnd.randint(0, 63), rnd.randint(5, 12)
        c = rnd.choice([(48, 46, 50), (34, 32, 36), (56, 52, 54), (44, 42, 48)])
        d.polygon([(x - r, y), (x - r // 3, y - r), (x + r, y - r // 2), (x + r // 2, y + r)], fill=c + (255,))
    for _ in range(10):   # wet streaks
        x = rnd.randint(0, 63); d.line([(x, rnd.randint(0, 30)), (x + rnd.randint(-2, 2), rnd.randint(34, 63))], fill=(64, 66, 74, 255))
    for _ in range(5):    # shelf fungus
        x, y = rnd.randint(6, 56), rnd.randint(8, 58)
        d.pieslice([x - 7, y - 4, x + 7, y + 4], 180, 360, fill=(170, 140, 96, 255)); d.line([(x - 7, y), (x + 7, y)], fill=(110, 84, 54, 255))
    for _ in range(7):    # glowing caps
        x, y = rnd.randint(4, 60), rnd.randint(6, 60)
        d.pieslice([x - 3, y - 3, x + 3, y + 2], 180, 360, fill=(110, 240, 210, 255)); d.line([(x, y), (x, y + 3)], fill=(150, 150, 140, 255))
        e.pieslice([x - 3, y - 3, x + 3, y + 2], 180, 360, fill=(255, 255, 255, 255))
    grain(im, rnd, 7)
    return im, em


def terrace():
    """Grain Terraces: a poured retaining wall, a planting trough on top with ripe wheat leaning over the lip."""
    rnd = random.Random(37)
    im, em, d, e = new(bg=(122, 116, 100, 255))
    for y in (20, 42): d.line([(0, y), (63, y)], fill=(96, 90, 76, 255))   # form lines in the concrete
    for x in (16, 48): d.line([(x, 20), (x, 63)], fill=(104, 98, 84, 255))
    for x in range(3, 62, 7): d.rectangle([x, 56, x + 1, 63], fill=(84, 78, 66, 255))   # weep holes and drip stains
    d.rectangle([0, 0, 63, 14], fill=(70, 50, 32, 255)); d.rectangle([0, 14, 63, 17], fill=(150, 144, 128, 255))   # trough of soil, its lip
    for k in range(26):   # wheat
        x = rnd.randint(0, 63); top = rnd.randint(0, 6); lean = rnd.uniform(-3, 4)
        d.line([(x, 14), (x + lean, top + 6)], fill=(170, 150, 70, 255))
        for j in range(4): d.point((x + lean + (j % 2) - 0.5, top + j), fill=(220, 190, 90, 255))
        if lean > 2.5: d.line([(x + lean, top + 6), (x + lean + 2, 22 + rnd.randint(0, 5))], fill=(190, 166, 80, 255))   # heads hanging over the lip
    grain(im, rnd, 9)
    return im, None


def rootwall():
    """Hull plate split by roots: the plates buckled where they push through, sap weeping from the seams."""
    rnd = random.Random(38)
    im, em, d, e = new()
    panel(d, rnd, (74, 78, 80, 255))
    grain(im, rnd, 8)
    for k in range(5):
        x0, y0 = rnd.randint(-10, 74), -4; pts = [(x0, y0)]
        for i in range(10):
            x0 += rnd.randint(-8, 8); y0 += rnd.randint(6, 10); pts.append((x0, y0))
        d.line(pts, fill=(30, 22, 16, 255), width=6)   # the split in the plate
        d.line(pts, fill=(86, 58, 34, 255), width=4); d.line(pts, fill=(124, 88, 52, 255), width=1)
        for p in pts[2::3]: d.line([p, (p[0] + rnd.randint(-2, 2), p[1] + 6)], fill=(170, 130, 40, 255))   # sap
    return im, None


def relay(on):
    """Okafor's relay: a comms terminal with a red MSG light; playing, a green waveform and PLAYING."""
    rnd = random.Random(39)
    im, em, d, e = new()
    panel(d, rnd, (64, 68, 72, 255)); grain(im, rnd, 6)
    d.rectangle([10, 8, 53, 36], fill=(16, 20, 18, 255)); d.rectangle([12, 10, 51, 34], fill=(6, 22, 12, 255) if on else (24, 8, 10, 255))
    if on:
        pts = [(13 + i, 22 + math.sin(i * 0.7) * (3 + (i * 7) % 5)) for i in range(38)]
        d.line(pts, fill=(80, 255, 130, 255)); e.line(pts, fill=(255, 255, 255, 255))
        text(d, 'PLAYING', 32, 27, (80, 255, 130, 255)); text(e, 'PLAYING', 32, 27, (255, 255, 255, 255))
    else:
        text(d, 'RELAY', 32, 13, (255, 80, 80, 255), 2); text(e, 'RELAY', 32, 13, (255, 255, 255, 255), 2)
        text(d, '1 MSG', 32, 26, (255, 150, 150, 255)); text(e, '1 MSG', 32, 26, (200, 200, 200, 255))
    d.rectangle([22, 42, 41, 50], fill=(30, 32, 34, 255))   # speaker grille
    for x in range(24, 41, 3): d.line([(x, 43), (x, 49)], fill=(70, 74, 78, 255))
    c = (90, 255, 120, 255) if on else (255, 60, 60, 255)
    d.rectangle([46, 44, 49, 47], fill=c); e.rectangle([46, 44, 49, 47], fill=(255, 255, 255, 255))
    return im, em


def scrubvalve(on):
    """A scrubber valve: a big handwheel on a pipe, its status lamp; faulted, tape over the lamp and FAULT."""
    rnd = random.Random(40)
    im, em, d, e = new()
    panel(d, rnd, (58, 62, 66, 255)); grain(im, rnd, 6)
    d.rectangle([0, 40, 63, 50], fill=(90, 96, 100, 255)); d.line([(0, 40), (63, 40)], fill=(130, 136, 140, 255))   # the pipe
    d.rectangle([28, 30, 35, 40], fill=(70, 74, 78, 255))   # the stem
    d.ellipse([16, 12, 47, 34], outline=(200, 40, 34, 255), width=3)   # the wheel
    for a in range(0, 360, 60):
        d.line([(31.5, 23), (31.5 + math.cos(math.radians(a)) * 14, 23 + math.sin(math.radians(a)) * 10)], fill=(200, 40, 34, 255), width=2)
    d.ellipse([28, 20, 35, 26], fill=(60, 60, 62, 255))
    d.rectangle([44, 52, 59, 60], fill=(20, 22, 24, 255))
    if on:
        d.rectangle([46, 54, 57, 58], fill=(80, 255, 120, 255)); e.rectangle([46, 54, 57, 58], fill=(255, 255, 255, 255))
        text(d, 'FLOW', 20, 54, (80, 255, 120, 255)); text(e, 'FLOW', 20, 54, (255, 255, 255, 255))
    else:
        d.rectangle([46, 54, 57, 58], fill=(255, 60, 50, 255)); e.rectangle([46, 54, 57, 58], fill=(255, 255, 255, 255))
        d.polygon([(43, 51), (60, 59), (59, 62), (42, 54)], fill=(190, 180, 150, 255))   # gray tape across the lamp, half off
        text(d, 'FAULT', 20, 54, (255, 80, 60, 255)); text(e, 'FAULT', 20, 54, (255, 255, 255, 255))
    return im, em


def ventconsole(on):
    """Atmosphere Control's vent console: AIR VENT and a lever; venting, VENTING in green and the lever thrown."""
    rnd = random.Random(41)
    im, em, d, e = new()
    panel(d, rnd, (60, 64, 68, 255)); grain(im, rnd, 6)
    d.rectangle([8, 6, 55, 30], fill=(12, 14, 16, 255))
    col = (90, 255, 130, 255) if on else (255, 170, 60, 255)
    text(d, 'AIR', 32, 9, col, 2); text(e, 'AIR', 32, 9, (255, 255, 255, 255), 2)
    text(d, 'VENTING' if on else 'VENT', 32, 21, col); text(e, 'VENTING' if on else 'VENT', 32, 21, (255, 255, 255, 255))
    d.rectangle([26, 36, 37, 58], fill=(24, 26, 28, 255))   # the lever slot
    y = 52 if on else 40
    d.rectangle([28, y - 2, 35, y + 2], fill=(200, 200, 204, 255)); d.rectangle([30, y + 2 if not on else y - 12, 33, y + 12 if not on else y - 2], fill=(150, 150, 156, 255))
    for k, x in enumerate((12, 18, 46, 52)):   # gauges
        lit = on or k < 2
        c = (90, 255, 130, 255) if on else (255, 70, 60, 255)
        d.rectangle([x - 2, 42, x + 2, 46], fill=c if lit else (40, 40, 40, 255))
        if lit: e.rectangle([x - 2, 42, x + 2, 46], fill=(255, 255, 255, 255))
    return im, em


def nofeedsign():
    """DO NOT FEED AFTER LIGHTS-OUT, on a farm notice plate with a bite taken out of its corner."""
    rnd = random.Random(42)
    im, em, d, e = new()
    panel(d, rnd, (60, 64, 68, 255)); grain(im, rnd, 6)
    d.rectangle([5, 10, 58, 52], fill=(222, 210, 120, 255)); d.rectangle([5, 10, 58, 52], outline=(40, 40, 40, 255))
    d.rectangle([7, 12, 56, 18], fill=(40, 40, 40, 255)); text(d, 'NOTICE', 32, 13, (222, 210, 120, 255))
    for i, line in enumerate(('DO NOT FEED', 'AFTER', 'LIGHTS-OUT')): text(d, line, 32, 23 + i * 8, (30, 30, 30, 255))
    d.pieslice([48, 42, 66, 60], 180, 270, fill=(60, 64, 68, 255))   # the bite
    for k in range(4): d.point((50 + k * 2, 51 - (k % 2)), fill=(222, 210, 120, 255))
    return im, None


def rootdoor():
    """The Root Chamber door: a blast door with its lock lamp, strangled in roots that come from under it."""
    rnd = random.Random(43)
    im, em, d, e = new()
    d.rectangle([0, 0, 63, 63], fill=(78, 82, 86, 255)); d.line([(31, 0), (31, 63)], fill=(30, 32, 34, 255), width=2)
    for y in (0, 56):
        for x in range(-8, 64, 8): d.polygon([(x, y), (x + 4, y), (x + 8, y + 7), (x + 4, y + 7)], fill=(230, 160, 40, 255))
    d.rectangle([24, 26, 39, 36], fill=(24, 26, 28, 255)); d.rectangle([28, 29, 35, 33], fill=(255, 60, 50, 255)); e.rectangle([28, 29, 35, 33], fill=(255, 255, 255, 255))
    grain(im, rnd, 7)
    for k in range(6):
        x0 = rnd.randint(0, 63); pts = [(x0, 64)]
        for i in range(7): x0 += rnd.randint(-6, 6); pts.append((x0, 64 - (i + 1) * rnd.randint(6, 9)))
        d.line(pts, fill=(54, 36, 22, 255), width=4); d.line(pts, fill=(100, 70, 40, 255), width=1)
    return im, None


def cracked(base, crack_ref, plain_ref):
    """A breakable version of `base`: the pixels where crack_hull differs from hull (the crack and its tell) laid over it."""
    out = base.copy(); bp, cp, hp = out.load(), crack_ref.load(), plain_ref.load()
    for y in range(S):
        for x in range(S):
            r, g, b = cp[x, y][:3]
            dark, orange = r + g + b < 80, r > 170 and 60 < g < 190 and b < 90
            if (dark or orange) and cp[x, y][:3] != hp[x, y][:3]: bp[x, y] = cp[x, y]   # the crack line and the orange tell, not the grain
    return out


# ---------------------------------------------------------------- sprites

def torch_pickup():
    """The Purge Torch lying on its side: a long nozzle with a pilot, the grip, and an orange fuel tank."""
    im = Image.new('RGBA', (40, 18), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([1, 6, 23, 9], fill=(70, 74, 78, 255)); d.rectangle([1, 6, 3, 9], fill=(40, 42, 44, 255))   # nozzle
    d.rectangle([0, 5, 2, 10], fill=(90, 94, 98, 255)); d.point((1, 11), fill=(120, 200, 255, 255))   # pilot
    d.rectangle([22, 4, 31, 11], fill=(52, 56, 60, 255)); d.rectangle([24, 11, 27, 16], fill=(40, 42, 44, 255))   # body and grip
    d.ellipse([28, 1, 39, 16], fill=(214, 96, 34, 255)); d.ellipse([30, 3, 37, 14], fill=(240, 130, 50, 255))
    d.rectangle([29, 8, 38, 9], fill=(240, 200, 60, 255))   # the tank's hazard band
    return im, None


def fuel_can():
    """A squat red fuel can with a flame mark and a spout."""
    im = Image.new('RGBA', (20, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([2, 5, 17, 21], fill=(170, 34, 28, 255)); d.rectangle([2, 5, 3, 21], fill=(120, 20, 18, 255))
    d.rectangle([5, 2, 12, 4], fill=(60, 60, 62, 255)); d.rectangle([13, 1, 16, 5], fill=(90, 90, 94, 255))   # handle, spout
    d.polygon([(9, 9), (12, 13), (11, 17), (8, 17), (7, 13)], fill=(255, 190, 60, 255)); d.polygon([(9, 12), (10, 15), (9, 16), (8, 15)], fill=(255, 240, 160, 255))
    return im, None


def sample_case():
    """Okafor's sample case, matching the one Buck carries in the payoff: steel, a hazard band, three slots, a green seal."""
    im = Image.new('RGBA', (26, 18), (0, 0, 0, 0)); d = ImageDraw.Draw(im); em = Image.new('RGBA', (26, 18), (0, 0, 0, 255)); e = ImageDraw.Draw(em)
    d.rectangle([9, 0, 16, 2], fill=(58, 64, 69, 255)); d.rectangle([9, 0, 10, 4], fill=(58, 64, 69, 255)); d.rectangle([15, 0, 16, 4], fill=(58, 64, 69, 255))
    d.rectangle([0, 4, 25, 17], fill=(93, 102, 108, 255)); d.rectangle([1, 4, 24, 15], fill=(185, 195, 201, 255)); d.rectangle([1, 4, 24, 5], fill=(226, 232, 236, 255))
    d.rectangle([1, 9, 24, 11], fill=(232, 185, 42, 255))
    for x in (2, 8, 14, 20): d.rectangle([x, 9, x + 2, 11], fill=(27, 27, 27, 255))
    d.rectangle([21, 13, 23, 14], fill=(93, 255, 122, 255)); e.rectangle([21, 13, 23, 14], fill=(255, 255, 255, 255))
    return im, em


def sample_tissue():
    """Sample 1: a sealed specimen jar of rooter tissue, grey flesh shot through with root, an amber lid and a green tag."""
    im = Image.new('RGBA', (16, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); em = Image.new('RGBA', (16, 20), (0, 0, 0, 255)); e = ImageDraw.Draw(em)
    d.rectangle([2, 4, 13, 19], fill=(150, 190, 190, 255)); d.rectangle([3, 5, 12, 18], fill=(110, 150, 150, 255))   # glass, fluid
    d.ellipse([4, 8, 11, 17], fill=(150, 120, 120, 255)); d.ellipse([5, 9, 9, 13], fill=(180, 150, 150, 255))   # the flesh
    for p in [((5, 16), (8, 11), (10, 8)), ((10, 16), (9, 12)), ((4, 12), (7, 13))]: d.line(p, fill=(90, 60, 34, 255))   # roots through it
    d.line([(3, 6), (3, 17)], fill=(200, 230, 230, 255))   # a glint on the glass
    d.rectangle([1, 1, 14, 4], fill=(200, 130, 40, 255)); d.rectangle([1, 1, 14, 1], fill=(240, 180, 70, 255))
    d.rectangle([9, 13, 12, 15], fill=(93, 255, 122, 255)); e.rectangle([9, 13, 12, 15], fill=(255, 255, 255, 255))
    return im, em


def sample_pod():
    """Sample 2: the spore pod's core in a sealed vial: a glowing yellow-green ball in cloudy fluid, a steel cap."""
    im = Image.new('RGBA', (16, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); em = Image.new('RGBA', (16, 20), (0, 0, 0, 255)); e = ImageDraw.Draw(em)
    d.rounded_rectangle([3, 3, 12, 19], 3, fill=(120, 150, 110, 255)); d.rounded_rectangle([4, 4, 11, 18], 3, fill=(70, 96, 60, 255))
    d.ellipse([4, 8, 11, 15], fill=(150, 200, 60, 255)); d.ellipse([5, 9, 10, 14], fill=(210, 255, 90, 255)); d.ellipse([6, 10, 8, 12], fill=(250, 255, 200, 255))
    e.ellipse([4, 8, 11, 15], fill=(160, 160, 160, 255)); e.ellipse([5, 9, 10, 14], fill=(255, 255, 255, 255))
    for x, y in ((5, 6), (9, 5), (10, 16), (6, 17)): d.point((x, y), fill=(200, 240, 120, 255))   # spores drifting in it
    d.rectangle([3, 0, 12, 3], fill=(150, 156, 160, 255)); d.rectangle([3, 0, 12, 0], fill=(200, 206, 210, 255))
    return im, em


def planter():
    """A hydroponic planter: a steel trough on legs, a row of leafy plants, a grow lamp bar over it."""
    rnd = random.Random(44)
    im = Image.new('RGBA', (48, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); em = Image.new('RGBA', (48, 40), (0, 0, 0, 255)); e = ImageDraw.Draw(em)
    d.rectangle([2, 0, 45, 2], fill=(60, 62, 66, 255)); d.rectangle([4, 2, 43, 3], fill=(255, 120, 230, 255)); e.rectangle([4, 2, 43, 3], fill=(255, 255, 255, 255))   # grow lamp
    for x in (3, 44): d.line([(x, 0), (x, 39)], fill=(70, 74, 78, 255), width=2)
    for k in range(7):    # plants
        x = 6 + k * 6; h = rnd.randint(9, 14)
        for j in range(4):
            a = -1.3 + j * 0.85; d.ellipse([x + math.cos(a) * 3 - 3, 26 - h + j * 3 + math.sin(a) * 2 - 2, x + math.cos(a) * 3 + 3, 26 - h + j * 3 + math.sin(a) * 2 + 2],
                                            fill=rnd.choice([(60, 150, 60), (80, 176, 70), (50, 128, 52)]) + (255,))
        d.line([(x, 26), (x, 26 - h + 2)], fill=(50, 110, 40, 255))
    d.rectangle([4, 24, 43, 31], fill=(150, 158, 164, 255)); d.rectangle([4, 24, 43, 25], fill=(200, 206, 210, 255)); d.rectangle([5, 26, 42, 27], fill=(70, 48, 30, 255))
    return im, em


def singing_plant():
    """The singing plant (an original design): a fat potted flytrap with a spotted throat and a curl of tongue, mid-croon."""
    im = Image.new('RGBA', (40, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im); em = Image.new('RGBA', (40, 44), (0, 0, 0, 255)); e = ImageDraw.Draw(em)
    d.polygon([(9, 32), (31, 32), (28, 43), (12, 43)], fill=(160, 84, 50, 255)); d.rectangle([8, 31, 32, 34], fill=(190, 104, 64, 255))   # pot
    d.line([(13, 36), (16, 42)], fill=(110, 56, 34, 255))   # a crack in it
    for side in (-1, 1):   # leaves
        d.polygon([(20, 31), (20 + side * 16, 22), (20 + side * 18, 28), (20 + side * 6, 32)], fill=(54, 120, 48, 255))
    d.rectangle([18, 20, 22, 32], fill=(60, 130, 50, 255))   # stem
    d.ellipse([7, 2, 33, 18], fill=(70, 150, 60, 255))     # upper jaw
    d.ellipse([7, 12, 33, 26], fill=(60, 136, 52, 255))    # lower jaw
    d.ellipse([10, 9, 30, 20], fill=(150, 30, 50, 255))    # the open throat
    d.ellipse([13, 11, 27, 18], fill=(196, 60, 80, 255))
    for x in range(10, 31, 3): d.polygon([(x, 9), (x + 1, 12), (x + 2, 9)], fill=(240, 236, 210, 255)); d.polygon([(x, 20), (x + 1, 17), (x + 2, 20)], fill=(240, 236, 210, 255))
    for x, y in ((12, 5), (18, 4), (25, 6), (14, 23), (24, 23)): d.point((x, y), fill=(230, 210, 90, 255))   # spots
    d.line([(20, 16), (24, 21), (27, 20)], fill=(230, 120, 140, 255), width=2)   # tongue
    d.polygon([(34, 0), (37, 0), (37, 5), (35, 6), (34, 5)], fill=(240, 220, 120, 255)); d.line([(37, 0), (39, 2)], fill=(240, 220, 120, 255))   # a musical note
    e.polygon([(34, 0), (37, 0), (37, 5), (35, 6), (34, 5)], fill=(255, 255, 255, 255))
    return im, em


def flame(seed):
    """A flame tongue for the torch's stream (all glow): white-yellow core, orange body, red tips."""
    rnd = random.Random(seed)
    im = Image.new('RGBA', (10, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(5, 0), (8, 5), (9, 9), (5, 11), (1, 9), (2, 5)], fill=(220, 60, 20, 255))
    d.polygon([(5 + rnd.choice([-1, 1]), 2), (7, 6), (7, 9), (5, 10), (3, 9), (3, 6)], fill=(255, 140, 30, 255))
    d.polygon([(5, 5), (6, 8), (5, 9), (4, 8)], fill=(255, 240, 150, 255))
    return im, None


def main(core):
    tex, spr = os.path.join(core, 'textures'), os.path.join(core, 'sprites')
    def save(folder, name, pair):
        im, em = pair
        im.save(os.path.join(folder, name + '.png'))
        if em is not None: em.save(os.path.join(folder, name + '.em.png'))
        return em is not None
    textures = {'sporedoor': spore_door(), 'glasshouse': glasshouse(), 'domeglass': domeglass(), 'seedrack': seedrack(),
                'trunk': bark(34, (88, 64, 44), (118, 88, 60), knots=2), 'oldtree': bark(35, (78, 62, 46), (110, 92, 70), knots=3, roots=True),
                'caverock': caverock(), 'terrace': terrace(), 'rootwall': rootwall(), 'relay': relay(False), 'relayon': relay(True),
                'scrubvalve': scrubvalve(False), 'scrubvalveon': scrubvalve(True), 'ventconsole': ventconsole(False), 'ventconsoleon': ventconsole(True),
                'nofeedsign': nofeedsign(), 'rootdoor': rootdoor()}
    hull = Image.open(os.path.join(tex, 'hull.png')).convert('RGBA'); crack = Image.open(os.path.join(tex, 'crack_hull.png')).convert('RGBA')
    for k, src in {'crack_glass': 'glasshouse', 'crack_rack': 'seedrack', 'crack_cave': 'caverock', 'crack_terrace': 'terrace'}.items():
        textures[k] = (cracked(textures[src][0], crack, hull), textures[src][1])
    tdefs = {}
    for k, pair in textures.items():
        tdefs[k] = dict(file=f'textures/{k}.png') | (dict(emissive=f'textures/{k}.em.png') if save(tex, k, pair) else {})
    sprites = {'torch': torch_pickup(), 'fuel': fuel_can(), 'samplecase': sample_case(), 'sampleTissue': sample_tissue(),
               'samplePod': sample_pod(), 'planter': planter(), 'singingplant': singing_plant(), 'fire1': flame(1), 'fire2': flame(2)}
    sdefs = {}
    for k, pair in sprites.items():
        glow = save(spr, k, pair)
        sdefs[k] = dict(file=f'sprites/{k}.png', w=pair[0].width, h=pair[0].height) | (dict(emissive='all') if k.startswith('fire') else dict(emissive=f'sprites/{k}.em.png') if glow else {})
    print(f'drew {len(tdefs)} textures, {len(sdefs)} sprites')
    return tdefs, sdefs


if __name__ == '__main__':
    main(sys.argv[1])
