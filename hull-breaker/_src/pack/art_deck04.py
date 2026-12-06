"""Deck 04 art drawn in code (engine 1.8): every new Deck 04 texture, floor and sprite, with glow maps where
something lights up. Same house style and helpers as art_deck03.py; deterministic (fixed seeds).

    python3 art_deck04.py <core dir>        (writes into <core>/textures, floors and sprites; returns art.json entries)

Textures: clinic tile, the X-ray lightbox wall, lab glass, morgue drawers, Okafor's window (empty lab, and Okafor in
four poses: turning, at the glass, hand on the glass, turned away), the pharmacy keypad (locked and accepted), her lab
intercom (live and done), the decon hatch (shut, open, the injector in the tray), the stitched door, the pharmacy and
Research Wing doors, the service shutter, and breakable clinic and morgue walls.
Floor: clinic linoleum. Sprites: the Groovy, a mix can, the Re-Agent stims, the Research Wing card, the book in its
case, a gurney, an autopsy table, a scanner, and the Inhibitor.
"""
import math, os, random, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_deck03 import FONT, text, new, grain, panel, cracked  # noqa: E402

FONT.update({'4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001010010010',
             '8': '111101111101111', '9': '111101111001111'})

S = 64
GREEN = (120, 255, 140)


def clinic():
    """Hospital wall: white tile, a green stripe at waist height, a grubby skirting."""
    rnd = random.Random(401)
    im, em, d, e = new(bg=(196, 202, 198, 255))
    for y in range(0, 64, 8):
        for x in range(0, 64, 8):
            c = 186 + rnd.randint(-6, 8); d.rectangle([x, y, x + 7, y + 7], fill=(c, c + 4, c + 2, 255))
            d.line([(x, y + 7), (x + 7, y + 7)], fill=(150, 156, 152, 255)); d.line([(x + 7, y), (x + 7, y + 7)], fill=(150, 156, 152, 255))
    d.rectangle([0, 34, 63, 39], fill=(52, 130, 96, 255)); d.line([(0, 34), (63, 34)], fill=(90, 170, 130, 255))
    d.rectangle([0, 58, 63, 63], fill=(70, 74, 72, 255))
    for _ in range(5):   # stains
        x, y = rnd.randint(0, 60), rnd.randint(40, 58); d.ellipse([x, y, x + rnd.randint(3, 8), y + rnd.randint(2, 5)], fill=(150, 140, 110, 255))
    grain(im, rnd, 4)
    return im, None


def lightbox():
    """Imaging: a wall of X-ray lightboxes, films clipped up: an arm with too many joints, a ribcage, stitches as bright lines."""
    rnd = random.Random(402)
    im, em, d, e = new(bg=(40, 44, 50, 255))
    for x0 in (2, 33):
        d.rectangle([x0, 4, x0 + 28, 52], fill=(150, 190, 230, 255)); e.rectangle([x0, 4, x0 + 28, 52], fill=(200, 200, 200, 255))
        d.rectangle([x0 + 2, 6, x0 + 26, 50], fill=(20, 28, 40, 255)); e.rectangle([x0 + 2, 6, x0 + 26, 50], fill=(0, 0, 0, 255))
        d.rectangle([x0 + 10, 3, x0 + 18, 6], fill=(170, 170, 176, 255))   # the clip
    bone = (210, 226, 240, 255)
    d.line([(9, 10), (11, 24), (8, 36), (12, 47)], fill=bone, width=2)     # an arm with an extra joint
    for y in (24, 36): d.ellipse([7, y - 2, 13, y + 2], fill=bone)
    for i in range(6): d.arc([37, 10 + i * 6, 57, 22 + i * 6], 200, 340, fill=bone)   # ribs
    d.line([(47, 9), (47, 48)], fill=bone, width=2)
    for y in range(14, 44, 4): d.line([(14, y), (17, y + 2)], fill=(255, 120, 120, 255))   # sutures across the shoulder
    d.rectangle([0, 55, 63, 63], fill=(60, 64, 70, 255)); text(d, 'IMAGING', 32, 57, (150, 200, 240, 255))
    grain(im, rnd, 4, (0, 52, 64, 64))
    return im, em


def labglass():
    """Research Wing partitions: tinted glass in steel frames, a biohazard label, the lab lit green behind it."""
    rnd = random.Random(403)
    im, em, d, e = new(bg=(26, 52, 46, 255))
    for _ in range(14):
        x, y = rnd.randint(4, 58), rnd.randint(8, 56); d.rectangle([x, y, x + rnd.randint(4, 10), y + rnd.randint(3, 6)], fill=(40, 80, 70, 255))
    d.rectangle([0, 0, 63, 63], outline=(150, 158, 164, 255), width=3); d.line([(31, 0), (31, 63)], fill=(150, 158, 164, 255), width=2)
    for x0 in (4, 35): d.line([(x0 + 2, 20), (x0 + 16, 6)], fill=(120, 190, 170, 255))
    d.ellipse([40, 40, 54, 54], fill=(230, 190, 40, 255)); d.ellipse([44, 44, 50, 50], fill=(30, 30, 30, 255))
    grain(im, rnd, 4)
    return im, None


def morguedrawers():
    """Steel morgue drawers, two by three, handles and name cards; one card reads NO NAME."""
    rnd = random.Random(404)
    im, em, d, e = new(bg=(120, 126, 132, 255))
    for row in range(3):
        for col in range(2):
            x, y = 2 + col * 31, 2 + row * 21
            d.rectangle([x, y, x + 28, y + 18], fill=(150, 156, 162, 255), outline=(80, 86, 92, 255))
            d.rectangle([x + 9, y + 12, x + 19, y + 14], fill=(70, 74, 78, 255))
            d.rectangle([x + 3, y + 3, x + 13, y + 8], fill=(226, 222, 206, 255))
    text(d, 'NO', 10, 47, (60, 60, 60, 255))
    d.line([(36, 44), (58, 60)], fill=(110, 40, 36, 255))   # something dragged from the bottom drawer
    grain(im, rnd, 6)
    return im, None


def okafor_window(pose):
    """Okafor's lab through her observation window: benches and sample fridges lit green, and (unless pose is None) the
    doctor herself, half-length, in a lab coat, hair tied back. Poses: turn, glass, hand, away."""
    rnd = random.Random(405)
    im, em, d, e = new(bg=(18, 40, 34, 255))
    d.rectangle([0, 40, 63, 63], fill=(30, 60, 52, 255))                         # the bench
    for x in (4, 46):
        d.rectangle([x, 12, x + 14, 40], fill=(60, 92, 84, 255)); d.rectangle([x + 2, 14, x + 12, 24], fill=(120, 230, 170, 255))
        e.rectangle([x + 2, 14, x + 12, 24], fill=(140, 140, 140, 255))         # fridge windows glow
    for x in range(8, 60, 9): d.rectangle([x, 36, x + 3, 40], fill=(140, 220, 180, 255))   # sample jars
    if pose:
        skin, coat, hair = (104, 66, 46, 255), (226, 232, 230, 255), (26, 20, 18, 255)
        cx = 32 if pose != 'away' else 30
        if pose == 'away':
            d.rectangle([cx - 10, 30, cx + 10, 63], fill=coat); d.ellipse([cx - 7, 12, cx + 7, 30], fill=hair)
            d.ellipse([cx - 4, 8, cx + 4, 15], fill=hair)                          # the knot of hair, from behind
        else:
            d.rectangle([cx - 11, 32, cx + 11, 63], fill=coat); d.polygon([(cx - 4, 32), (cx, 40), (cx + 4, 32)], fill=(70, 90, 110, 255))
            d.ellipse([cx - 7, 13, cx + 7, 31], fill=skin); d.chord([cx - 8, 10, cx + 8, 24], 180, 360, fill=hair)
            d.ellipse([cx - 4, 6, cx + 4, 13], fill=hair)
            if pose != 'turn':
                d.point((cx - 3, 21), fill=(20, 14, 10, 255)); d.point((cx + 3, 21), fill=(20, 14, 10, 255))
                d.line([(cx - 2, 26), (cx + 2, 26)], fill=(60, 36, 28, 255))
            else:
                d.point((cx + 3, 21), fill=(20, 14, 10, 255))                       # in profile, turning to look
            d.line([(cx - 11, 45), (cx + 11, 45)], fill=(200, 206, 204, 255)); d.rectangle([cx + 5, 36, cx + 8, 40], fill=(60, 120, 200, 255))  # pen
            if pose == 'hand':
                d.rectangle([cx + 11, 25, cx + 17, 30], fill=skin)                  # palm flat on the glass (Dec 6: life-size)
                for k, top in enumerate((22, 21, 21, 22)): d.line([(cx + 11 + k * 2, top), (cx + 11 + k * 2, 24)], fill=skin)
                d.line([(cx + 12, 31), (cx + 16, 34)], fill=skin, width=3)          # her forearm
    for x0 in (2, 34): d.line([(x0 + 2, 18), (x0 + 18, 2)], fill=(150, 210, 190, 255))   # glass glare over everything
    d.rectangle([0, 0, 63, 63], outline=(140, 148, 154, 255), width=2)
    grain(im, rnd, 3)
    return im, em


def keypad(ok):
    """The pharmacy keypad on clinic tile: a 3x4 pad and a screen, red LOCKED or green 4120."""
    im = clinic()[0]; em = Image.new('RGBA', (S, S), (0, 0, 0, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    d.rectangle([18, 8, 46, 54], fill=(54, 58, 64, 255), outline=(30, 32, 36, 255))
    col = (90, 255, 120, 255) if ok else (255, 70, 60, 255)
    d.rectangle([21, 11, 43, 19], fill=(10, 14, 12, 255)); text(d, '4120' if ok else 'CODE', 32, 13, col)
    e.rectangle([22, 12, 42, 18], fill=(220, 220, 220, 255))
    for r in range(4):
        for c in range(3): d.rectangle([22 + c * 7, 23 + r * 7, 26 + c * 7, 27 + r * 7], fill=(150, 156, 162, 255))
    d.ellipse([29, 50, 35, 53], fill=col); e.ellipse([29, 50, 35, 53], fill=(255, 255, 255, 255))
    return im, em


def labintercom(on):
    """Okafor's intercom beside the glass: a grille, a TALK button, a green light while she can hear you."""
    im = labglass()[0]; em = Image.new('RGBA', (S, S), (0, 0, 0, 255)); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    d.rectangle([18, 14, 46, 50], fill=(70, 76, 82, 255), outline=(34, 36, 40, 255))
    for y in range(18, 34, 3): d.line([(22, y), (42, y)], fill=(30, 32, 36, 255))
    d.rectangle([24, 38, 40, 45], fill=(170, 40, 36, 255)); text(d, 'TALK', 32, 39, (240, 230, 220, 255))
    col = (120, 255, 150, 255) if on else (60, 80, 70, 255)
    d.ellipse([29, 7, 35, 12], fill=col)
    if on: e.ellipse([29, 7, 35, 12], fill=(255, 255, 255, 255))
    return im, em


def hatch(state):
    """The decon hatch under her window: a steel drawer with hazard edges; open, or open with the injector in the tray."""
    rnd = random.Random(406)
    im, em, d, e = new(bg=(70, 76, 82, 255))
    panel(d, rnd, (96, 102, 108, 255), seams=False)
    for i in range(0, 64, 8): d.polygon([(i, 0), (i + 4, 0), (i, 4)], fill=(230, 190, 40, 255))
    d.rectangle([10, 30, 54, 52], fill=(40, 44, 48, 255) if state != 'shut' else (120, 126, 132, 255), outline=(30, 32, 36, 255))
    if state == 'shut': d.rectangle([26, 38, 38, 41], fill=(60, 64, 68, 255))
    else:
        d.rectangle([12, 44, 52, 52], fill=(150, 156, 162, 255))
        if state == 'injector':
            d.rectangle([20, 40, 42, 44], fill=(200, 206, 210, 255)); d.rectangle([24, 41, 36, 43], fill=GREEN + (255,))
            d.line([(42, 42), (48, 42)], fill=(220, 220, 220, 255)); e.rectangle([24, 41, 36, 43], fill=(255, 255, 255, 255))
    text(d, 'DECON', 32, 20, (230, 190, 40, 255))
    return im, em


def stitchdoor():
    """A doorway sewn shut: a steel door frame with sinew laced across it in big crossed stitches, flesh bulging between."""
    rnd = random.Random(407)
    im, em, d, e = new(bg=(70, 30, 34, 255))
    d.rectangle([0, 0, 63, 5], fill=(58, 62, 66, 255)); d.rectangle([0, 0, 4, 63], fill=(48, 52, 56, 255)); d.rectangle([59, 0, 63, 63], fill=(48, 52, 56, 255))
    for _ in range(30):
        x, y, r = rnd.randint(6, 57), rnd.randint(8, 62), rnd.randint(4, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(120, 50, 56), (150, 70, 72), (100, 40, 46), (170, 90, 86)]) + (255,))
    for y in range(10, 62, 9):   # crossed stitches, frame to frame
        d.line([(4, y), (59, y + 6)], fill=(230, 210, 190, 255), width=2); d.line([(4, y + 6), (59, y)], fill=(230, 210, 190, 255), width=2)
        for x in (4, 59): d.ellipse([x - 2, y - 2, x + 2, y + 8], fill=(40, 20, 20, 255))
    grain(im, rnd, 6)
    return im, None


def door(name, stripe, label):
    """A hospital door: a steel panel with a window strip, a colored stripe and a label."""
    rnd = random.Random(sum(map(ord, name)))
    im, em, d, e = new(bg=(120, 126, 130, 255))
    panel(d, rnd, (128, 134, 138, 255))
    d.rectangle([22, 8, 41, 22], fill=(30, 44, 52, 255), outline=(60, 64, 70, 255))
    d.rectangle([0, 30, 63, 37], fill=stripe + (255,)); text(d, label, 32, 31, (250, 250, 250, 255))
    d.rectangle([48, 40, 54, 48], fill=(40, 40, 44, 255))
    e.rectangle([49, 41, 53, 43], fill=(255, 255, 255, 255)); d.rectangle([49, 41, 53, 43], fill=stripe + (255,))
    grain(im, rnd, 4)
    return im, em


def shutter():
    """The service shutter: a roller door in hazard paint."""
    rnd = random.Random(408)
    im, em, d, e = new(bg=(150, 120, 40, 255))
    for y in range(0, 64, 6):
        d.rectangle([0, y, 63, y + 4], fill=(176, 142, 50, 255)); d.line([(0, y + 5), (63, y + 5)], fill=(90, 70, 24, 255))
    for i in range(-64, 64, 12): d.line([(i, 63), (i + 16, 47)], fill=(30, 30, 30, 255), width=4)
    grain(im, rnd, 6)
    return im, None


def clinic_floor():
    """Clinic linoleum, 64x64: speckled pale green squares."""
    rnd = random.Random(409)
    im = Image.new('RGBA', (S, S), (150, 170, 160, 255)); d = ImageDraw.Draw(im)
    for y in (0, 32):
        for x in (0, 32):
            c = (150, 172, 160) if (x + y) % 64 == 0 else (136, 156, 148); d.rectangle([x, y, x + 31, y + 31], fill=c + (255,))
    for _ in range(300):
        x, y = rnd.randint(0, 63), rnd.randint(0, 63); d.point((x, y), fill=(110, 124, 118, 255))
    return im


# ---------------------------------------------------------------- sprites

def sprite(w, h): return new(w, h, bg=(0, 0, 0, 0))


def groovy():
    """The Groovy on the ground: a chainsaw gauntlet, the bar and chain out front, the cuff and pull-cord behind."""
    im, em, d, e = sprite(44, 18)
    d.rectangle([2, 4, 18, 15], fill=(160, 40, 30, 255), outline=(60, 14, 10, 255))        # motor housing
    d.rectangle([5, 7, 14, 12], fill=(40, 40, 44, 255)); d.line([(3, 2), (8, 4)], fill=(200, 200, 200, 255))
    d.rectangle([18, 7, 41, 12], fill=(190, 196, 200, 255)); d.ellipse([37, 7, 43, 12], fill=(190, 196, 200, 255))
    for x in range(18, 42, 2): d.point((x, 6), fill=(80, 80, 84, 255)); d.point((x, 13), fill=(80, 80, 84, 255))
    d.rectangle([0, 9, 3, 13], fill=(90, 66, 40, 255))                                     # leather cuff
    return im, None


def mix_can():
    im, em, d, e = sprite(14, 18)
    d.rectangle([2, 4, 12, 17], fill=(200, 60, 40, 255), outline=(90, 20, 14, 255)); d.rectangle([8, 0, 11, 4], fill=(230, 190, 40, 255))
    text(d, 'MIX', 7, 9, (250, 240, 220, 255))
    return im, None


def stim(big):
    """A Re-Agent stim: a syringe of glowing green; the big one is a three-pack in a clip."""
    w = 22 if big else 16; im, em, d, e = sprite(w, 12)
    for k in range(3 if big else 1):
        y = 2 + k * 3 if big else 4
        d.rectangle([2, y, 11, y + 2], fill=(220, 230, 226, 255)); d.rectangle([3, y, 10, y + 2], fill=GREEN + (255,))
        e.rectangle([3, y, 10, y + 2], fill=(255, 255, 255, 255))
        d.line([(12, y + 1), (w - 2, y + 1)], fill=(210, 214, 216, 255)); d.point((0, y + 1), fill=(160, 160, 164, 255))
    return im, em


def card():
    im, em, d, e = sprite(14, 10)
    d.rectangle([0, 0, 13, 9], fill=(40, 110, 230, 255), outline=(20, 50, 120, 255)); d.rectangle([2, 2, 5, 6], fill=(230, 220, 200, 255))
    d.line([(7, 3), (11, 3)], fill=(240, 240, 240, 255)); d.line([(7, 5), (11, 5)], fill=(240, 240, 240, 255))
    e.rectangle([0, 0, 13, 9], fill=(110, 110, 110, 255))
    return im, em


def book():
    """The book in the case: a dark, ugly, leather-bound thing behind glass, on a little stand. No markings to copy."""
    im, em, d, e = sprite(20, 22)
    d.rectangle([0, 0, 19, 21], outline=(170, 190, 200, 255))
    d.rectangle([4, 5, 15, 16], fill=(70, 46, 34, 255), outline=(30, 18, 12, 255))
    d.line([(6, 8), (13, 8)], fill=(110, 80, 60, 255)); d.ellipse([8, 10, 11, 13], fill=(120, 30, 30, 255))
    d.rectangle([5, 17, 14, 20], fill=(90, 70, 50, 255))
    return im, None


def gurney():
    im, em, d, e = sprite(30, 16)
    d.rectangle([1, 4, 28, 8], fill=(220, 224, 226, 255), outline=(140, 146, 150, 255)); d.rectangle([2, 2, 9, 4], fill=(240, 240, 240, 255))
    d.rectangle([10, 4, 22, 8], fill=(150, 60, 56, 255))
    for x in (4, 25): d.line([(x, 9), (x, 14)], fill=(110, 116, 120, 255)); d.ellipse([x - 1, 13, x + 1, 15], fill=(30, 30, 30, 255))
    return im, None


def autopsytable():
    im, em, d, e = sprite(30, 18)
    d.rectangle([1, 5, 28, 9], fill=(196, 202, 206, 255), outline=(110, 116, 120, 255)); d.line([(2, 7), (27, 7)], fill=(150, 156, 160, 255))
    d.rectangle([13, 10, 16, 17], fill=(120, 126, 130, 255)); d.rectangle([8, 3, 20, 5], fill=(150, 40, 40, 255))
    return im, None


def scanner():
    im, em, d, e = sprite(30, 26)
    d.ellipse([2, 0, 27, 24], fill=(214, 218, 222, 255), outline=(120, 126, 130, 255)); d.ellipse([9, 7, 20, 18], fill=(20, 24, 30, 255))
    d.rectangle([0, 20, 29, 25], fill=(170, 176, 180, 255)); d.point((24, 4), fill=(60, 160, 255, 255)); e.point((24, 4), fill=(255, 255, 255, 255))
    return im, em


def inhibitor():
    """The Inhibitor: a steel injector with a green window, used on the HUD's item row and in the finale."""
    im, em, d, e = sprite(22, 8)
    d.rectangle([2, 2, 15, 5], fill=(190, 196, 200, 255), outline=(90, 96, 100, 255)); d.rectangle([5, 3, 12, 4], fill=GREEN + (255,))
    e.rectangle([5, 3, 12, 4], fill=(255, 255, 255, 255)); d.line([(16, 3), (21, 3)], fill=(220, 220, 220, 255)); d.rectangle([0, 2, 2, 5], fill=(60, 60, 64, 255))
    return im, em


def main(core):
    tex, spr, flo = (os.path.join(core, k) for k in ('textures', 'sprites', 'floors'))
    def save(folder, name, pair):
        im, em = pair
        im.save(os.path.join(folder, name + '.png'))
        if em is not None: em.save(os.path.join(folder, name + '.em.png'))
        return em is not None
    textures = {'clinic': clinic(), 'lightbox': lightbox(), 'labglass': labglass(), 'morguedrawers': morguedrawers(),
                'okaforglass': okafor_window(None), 'okafor_turn': okafor_window('turn'), 'okafor_glass': okafor_window('glass'),
                'okafor_hand': okafor_window('hand'), 'okafor_away': okafor_window('away'),
                'keypad': keypad(False), 'keypadon': keypad(True), 'labintercom': labintercom(True), 'labintercomoff': labintercom(False),
                'hatch': hatch('shut'), 'hatchopen': hatch('open'), 'hatchinjector': hatch('injector'), 'stitchdoor': stitchdoor(),
                'pharmdoor': door('pharmdoor', (220, 170, 30), 'PHARMACY'), 'researchdoor': door('researchdoor', (40, 110, 230), 'RESEARCH'),
                'shutter': shutter()}
    hull = Image.open(os.path.join(tex, 'hull.png')).convert('RGBA'); crack = Image.open(os.path.join(tex, 'crack_hull.png')).convert('RGBA')
    for k, src in {'crack_clinic': 'clinic', 'crack_morgue': 'morguedrawers'}.items():
        textures[k] = (cracked(textures[src][0], crack, hull), textures[src][1])
    tdefs = {k: dict(file=f'textures/{k}.png') | (dict(emissive=f'textures/{k}.em.png') if save(tex, k, pair) else {}) for k, pair in textures.items()}
    clinic_floor().save(os.path.join(flo, 'clinic.png'))
    sprites = {'groovy': groovy(), 'mix': mix_can(), 'stim': stim(False), 'stimbig': stim(True), 'card': card(), 'book': book(),
               'gurney': gurney(), 'autopsytable': autopsytable(), 'scanner': scanner(), 'inhibitor': inhibitor()}
    sdefs = {}
    for k, pair in sprites.items():
        glow = save(spr, k, pair)
        sdefs[k] = dict(file=f'sprites/{k}.png', w=pair[0].width, h=pair[0].height) | (dict(emissive=f'sprites/{k}.em.png') if glow else {})
    print(f'drew {len(tdefs)} textures, 1 floor, {len(sdefs)} sprites')
    return tdefs, {'clinic': {'file': 'floors/clinic.png'}}, sdefs


if __name__ == '__main__':
    main(sys.argv[1])
