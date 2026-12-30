"""The story scenes and movies of the playtest Decks 05 to 12 (Dec 21, engine 1.13): written as cut scene data
(FORMAT.md: cutscenes), placed from each deck's own level so they stay right if a room moves. Redone Dec 30 from Casey's notes, for engine 1.15.

    rhee_wake (05)   Rhee steps out of her pod in Row C, says her piece, points the way and goes back to sleep.
    capture (07)     Dec 30: how Buck gets from the tram to Holding Cell 4 (the deck's opening movie).
    moss_meet (06)   Moss comes out from behind her glass, limping, and hands Buck the blue card (bible: she meets him in
                     person, limping, and calls it nothing).
    contract (08)    Buck reads his own file in the archive: SUPPLEMENTARY BIOMASS.
    part2 (08)       The End of Part Two movie (the deck's outro movie), in the shape of Deck 04's finale.
    drill (09)       A look at the bore hole as the restarted drill breaks through to the nest.
    moss_reveal (10) After the Heart, Moss tells Buck the truth on the radio (anchored on the Heart's body).
    seal_open (11)   Moss opens the Seal and walks into the light; the radio goes quiet.
    ending (12)      The ending movie: the Inhibitor, the drill dropped down the shaft, the Maiden flying away, the end
                     card (the relief miners alive or not, from rheeRescued) and the stinger, "Payment received."

The scenes use engine 1.15's walks (actor pose `walk`), bodies and shots; build_dev.py builds them only with HB_ENGINE=1.15
(devkit.ENGINE_113, devkit.SCENE_ENGINE)."""
import math

PI = math.pi


def C(x, y): return (x + .5, y + .5)                       # a cell's middle
def ang(fx, fy, tx, ty): return round(math.atan2(ty - fy, tx - fx), 3)
def cam(t, x, y, a, cut=False, pitch=None):
    d = dict(t=t, x=round(x, 2), y=round(y, 2), ang=round(a, 3))
    if cut: d['cut'] = True
    if pitch is not None: d['pitch'] = pitch
    return d
def buck(t, x, y, view='back', pose='idle', flip=False, hide=False):
    d = dict(t=t, x=round(x, 2), y=round(y, 2), view=view, pose=pose)
    if flip: d['flip'] = True
    if hide: d['hide'] = True
    return d
def actor(t, who, x, y, pose, talk=False, hide=False):
    d = dict(t=t, id=who, x=round(x, 2), y=round(y, 2), pose=pose)
    if talk: d['talk'] = True
    if hide: d['hide'] = True
    return d
def say(t, line, sub): return dict(t=t, say=line, sub=sub)


# ---------------- Deck 05: Rhee wakes ----------------
def rhee_wake(pod):
    """`pod`: the pod's wall cell on Row C's west wall. Rhee walks out east of it, into the aisle, holding herself up; the
    camera watches from the aisles north and south of it (the pod pillars stand either side of hers), and goes to her face
    when she tells him about Pruitt. Then she walks back in and the pod shuts (Casey, Dec 30: she slid in and out)."""
    px, py = C(*pod)
    rx, ry = px + 1.0, py                                    # Rhee, out of the pod
    bx, by = px + 2.15, py                                   # Buck, facing her (west)
    mid = (rx + bx) / 2
    side = dict(view='side', flip=True)
    return {
        'alone': True, 'duration': 23.4,
        'cam': [cam(0, mid, py - 3.0, PI / 2 + .04, cut=True), cam(6.1, mid, py - 2.5, PI / 2 + .02),
                cam(6.2, bx - .15, by + .1, ang(bx - .15, by + .1, rx, ry), cut=True), cam(9.9, bx - .25, by + .08, ang(bx - .25, by + .08, rx, ry)),
                cam(10.0, mid - .1, py + 2.7, -PI / 2 + .03, cut=True), cam(19.0, mid - .1, py + 2.3, -PI / 2 + .02),
                cam(19.1, bx + .5, by, PI, cut=True), cam(23.4, bx + .3, by, PI)],
        'buck': [buck(0, bx, by, pose='idle', **side), buck(.3, bx, by, pose='reach', **side), buck(1.4, bx, by, pose='idle', **side),
                 buck(6.2, bx, by, pose='idle', hide=True, **side), buck(10.0, bx, by, pose='idle', **side),
                 buck(19.1, bx, by, pose='idle', hide=True, **side)],
        'actors': [actor(0, 'rhee', px + .15, py, 'groggy', hide=True), actor(1.0, 'rhee', px + .15, ry, 'walk'), actor(3.2, 'rhee', rx, ry, 'groggy'),
                   actor(4.1, 'rhee', rx, ry, 'groggy', talk=True), actor(7.0, 'rhee', rx, ry, 'worry', talk=True), actor(9.7, 'rhee', rx, ry, 'worry'),
                   actor(10.6, 'rhee', rx, ry, 'groggy', talk=True), actor(12.4, 'rhee', rx, ry, 'point', talk=True), actor(15.0, 'rhee', rx, ry, 'worry', talk=True),
                   actor(18.8, 'rhee', rx, ry, 'worry'), actor(19.7, 'rhee', rx, ry, 'walk'), actor(22.0, 'rhee', px + .1, ry, 'walk'),
                   actor(22.05, 'rhee', px + .1, ry, 'walk', hide=True)],
        'steps': [dict(t=.2, sfx='hatch', shake=.2), dict(t=.8, sfx='whoosh'), say(3.5, 'rhee_wake1', 6.3),
                  say(10.1, 'rhee_wake2', 8.8), dict(t=22.1, sfx='hatch', shake=.1)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=PI),
    }


# ---------------- Deck 06: Moss in person ----------------
def moss_meet(window, opening, room):
    """`window`: Moss's glass on the workshop's east wall; she comes in through the `opening` beside it and goes back the same
    way, down the passage and out of sight (Dec 30: on her feet, not sliding)."""
    wx, wy = C(*window)
    x1, y1, x2, y2 = room
    bx, by = wx - 3.2, wy + .4                                # Buck, facing the glass
    hx, hy = C(*opening)                                      # the way Moss comes in
    mx, my = wx - 2.15, wy + .7                               # where she stops, a step from Buck
    side = (bx + mx) / 2, max(my, by) + 2.1                   # a two-shot from the south
    return {
        'alone': True, 'duration': 30.6,
        'cam': [cam(0, bx - 2.4, by + .2, .06, cut=True), cam(5.2, bx - 1.9, by + .2, .08),
                cam(5.3, bx - 1.2, by + 1.9, ang(bx - 1.2, by + 1.9, hx, hy), cut=True), cam(8.1, bx - 1.0, by + 1.8, ang(bx - 1.0, by + 1.8, mx, my)),
                cam(8.2, side[0], side[1], -PI / 2, cut=True), cam(16.2, side[0] + .1, side[1] - .2, -PI / 2),
                cam(16.3, bx - .05, by + .05, ang(bx - .05, by + .05, mx, my), cut=True), cam(23.1, bx + .1, by + .05, ang(bx + .1, by + .05, mx, my)),
                cam(23.2, side[0], side[1], -PI / 2, cut=True), cam(25.7, side[0] + .1, side[1] - .1, -PI / 2),
                cam(25.8, bx - 1.2, by + 1.9, ang(bx - 1.2, by + 1.9, hx, hy), cut=True), cam(30.6, bx + .4, by + 1.6, ang(bx + .4, by + 1.6, hx, hy))],
        'buck': [buck(0, bx, by, 'back', 'idle'), buck(.5, bx, by, 'back', 'reach'), buck(1.4, bx, by, 'back', 'idle'),
                 buck(8.2, bx, by, 'side', 'idle'), buck(16.3, bx, by, 'side', 'idle', hide=True),
                 buck(23.2, bx, by, 'side', 'reach'), buck(24.4, bx, by, 'side', 'idle'), buck(25.8, bx, by, 'back', 'idle')],
        'actors': [actor(0, 'moss', hx + 1.6, hy, 'limp', hide=True), actor(5.3, 'moss', hx + 1.6, hy, 'walk'),
                   actor(7.0, 'moss', hx - .7, hy - .1, 'walk'), actor(8.1, 'moss', mx, my, 'walk'), actor(8.4, 'moss', mx, my, 'stand', talk=True), actor(11.9, 'moss', mx, my, 'stand'),
                   actor(13.8, 'moss', mx, my, 'limp', talk=True), actor(16.1, 'moss', mx, my, 'stand'),
                   actor(16.5, 'moss', mx, my, 'talk', talk=True), actor(23.0, 'moss', mx, my, 'stand'),
                   actor(25.6, 'moss', mx, my, 'walk'),   # Dec 30 (Casey: she slid): she walks, limping, both ways
                   actor(27.0, 'moss', hx - .7, hy - .1, 'walk'), actor(30.6, 'moss', hx + 4.4, hy, 'walk')],
        'steps': [dict(t=.2, sfx='intercom'), say(.9, 'moss_meet0', 4.3), dict(t=5.4, sfx='hatch', shake=.15),
                  say(8.4, 'moss_meet1', 3.4), say(12.2, 'buck_meet1', 1.2), say(13.8, 'moss_meet2', 2.3),
                  say(16.5, 'moss_meet3', 6.4), dict(t=23.6, sfx='key'), say(24.0, 'buck_meet2', 1.5)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=0.0),
    }


# ---------------- Deck 07: how Buck gets arrested (Dec 30) ----------------
def capture(room, scan, cell):
    """Deck 07's opening movie, new on Dec 30 (Casey: show how Buck ends up in the cell): the tram, Tram Platform H (`room`),
    the ID scanner (`scan`, its wall cell) calling him in, the riot husks, Pruitt's baton, the ride on his back and the door.
    The dead still work the desk; the one in the cap goes home through the ceiling. `cell`: where the deck starts him."""
    x1, y1, x2, y2 = room
    sx, sy = C(*scan)
    my = (y1 + y2 + 1) / 2                                   # the middle of the platform
    ex = x2 - 1.6                                            # where the scanner stops him
    F = lambda t, n, x, y, pose='walk', hide=False: actor(t, 'foe_riot' + (f'.{n}' if n else ''), x, y, pose, hide=hide)
    return {
        'alone': True, 'duration': 51.8, 'blackUntil': .6,
        'cam': [cam(13.4, x1 + 3.2, my + .7, -.03, cut=True), cam(17.6, x1 + 12.6, my + .4, -.02),
                cam(17.7, sx - 2.0, sy - .35, ang(sx - 2.0, sy - .35, sx, sy), cut=True), cam(21.0, sx - 1.5, sy - .25, ang(sx - 1.5, sy - .25, sx, sy)),
                cam(21.1, x2 + .5, my - .5, PI - .08, cut=True), cam(24.6, x2 + .3, my - .5, PI - .08),
                cam(24.7, ex + .3, y2 + .75, ang(ex + .3, y2 + .75, ex - .9, my), cut=True), cam(27.2, ex + .1, y2 + .65, ang(ex + .1, y2 + .65, ex - .8, my))],
        'buck': [buck(13.4, x1 + 5.2, my, 'back', 'walk'), buck(17.6, ex, my, 'back', 'idle'), buck(17.7, ex, my, 'back', 'idle', hide=True),
                 buck(21.1, ex, my, 'front', 'look'), buck(24.7, ex, my, 'side', 'react', flip=True)],
        'actors': [F(0, 0, x1 + 4, my - 1.2, hide=True), F(21.1, 0, ex - 6.4, my + 1.0), F(24.6, 0, ex - 3.0, my + .5), F(27.2, 0, ex - 1.5, my + .1),
                   F(0, 2, x1 + 4, my + 1.2, hide=True), F(21.4, 2, ex - 6.9, my - 1.5), F(24.6, 2, ex - 3.6, my - 1.0), F(27.2, 2, ex - 2.3, my - .5),
                   F(0, 3, x2 + .4, my, hide=True), F(24.7, 3, x2 + .3, my - .6), F(27.2, 3, ex + 1.1, my - .3)],
        'shots': [dict(t=.6, end=13.4, kind='tramcar'), dict(t=27.2, end=33.8, kind='takedown'), dict(t=33.8, end=42.9, kind='dragged'),
                  dict(t=42.9, end=51.8, kind='cellshut')],
        'steps': [dict(t=.6, sfx='tram_depart', shake=.3), say(1.2, 'moss_capture1', 9.1), say(10.4, 'buck_capture1', 3.0),
                  dict(t=13.4, sfx='hatch'), dict(t=17.7, sfx='beep'), say(18.1, 'scan_detain', 4.2), dict(t=19.4, sfx='denied', tile=[scan[0], scan[1], 'idscandeny']),
                  dict(t=21.3, sfx='klaxon', shake=.2), say(22.3, 'buck_capture2', 2.5), dict(t=24.8, sfx='klaxon'), dict(t=25.4, sfx='groan'), dict(t=26.4, sfx='step'),
                  dict(t=29.3, sfx='hit', shake=.9), dict(t=29.5, sfx='static'), say(30.6, 'pruitt_detained', 2.3), dict(t=33.0, sfx='thud', shake=.9),
                  dict(t=34.8, sfx='static'), say(35.2, 'moss_capture2', 4.7), dict(t=38.4, sfx='heart'), dict(t=40.6, sfx='heart'), dict(t=41.6, sfx='whisper'),
                  dict(t=43.95, sfx='clang', shake=.7), dict(t=45.9, sfx='sever'), dict(t=47.0, sfx='clank', shake=.15), dict(t=48.2, sfx='clank', shake=.15),
                  dict(t=50.9, tile=[scan[0], scan[1], 'idscan']), dict(t=49.0, stamp='DETAINED'), dict(t=49.1, sfx='stamp', shake=.25)],
        'handoff': dict(x=cell[0] + .5, y=cell[1] + .5, ang=0.0),
    }


# ---------------- Deck 08: the contract, and the End of Part Two ----------------
def contract(at):
    """`at`: where the contract lay (Buck has just picked it up there)."""
    bx, by = at
    cx, cy = bx + 1.7, by + 1.1
    return {
        'alone': True, 'duration': 14.0,
        'cam': [cam(0, cx, cy, ang(cx, cy, bx, by), cut=True), cam(14.0, cx - .4, cy - .3, ang(cx - .4, cy - .3, bx, by))],
        'buck': [buck(0, bx, by, 'front', 'sign'), buck(12.6, bx, by, 'front', 'idle')],
        'steps': [dict(t=.3, sfx='pickup'),
                  dict(t=.8, card="GORGON CONSOLIDATED. PERSONNEL ANNEX 7.\nHAMMERSMITH, B. REPOSSESSION AGENT. CONTRACTOR.\nSTATUS ON ARRIVAL: SUPPLEMENTARY BIOMASS.",
                       speaker='THE REAL CONTRACT'),
                  dict(t=6.4, cardOff=True), dict(t=6.6, stamp='SUPPLEMENTARY BIOMASS'), dict(t=6.8, sfx='stamp', shake=.2),
                  say(7.7, 'contract', 5.6)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=round(ang(cx, cy, bx, by) + PI, 3)),
    }


def part2():
    """Deck 08's outro movie, in the shape of Deck 04's finale: the down line, the Maiden's spine (Deck 08 to 09), Ruin, the
    tram again, and the end card."""
    return {
        'duration': 64.0, 'blackUntil': .6,
        'shots': [dict(t=.6, end=20.0, kind='tramcar'), dict(t=20.0, end=30.0, kind='spine:8'), dict(t=30.0, end=44.0, kind='ruinfall'),
                  dict(t=44.0, end=54.0, kind='tramcar'), dict(t=54.0, end=64.0, kind='endcard')],
        'steps': [dict(t=.6, sfx='tram_depart', shake=.3), say(3.0, 'dispatch_part2', 10.5), say(14.0, 'moss_part2a', 6.1),
                  say(20.4, 'buck_part2a', 1.8), dict(t=30.5, sfx='choir_faint'), say(33.0, 'nine_part2', 4.2),
                  say(44.6, 'moss_part2b', 4.6), say(49.6, 'buck_part2b', 4.3),
                  dict(t=54.0, card='HULL BREAKER'), dict(t=56.8, card='END OF PART TWO'), dict(t=60.0, stamp='PAST DUE'),
                  dict(t=60.2, sfx='stamp', shake=.2)],
    }


# ---------------- Deck 09: the drill breaks through ----------------
def drill(room, hole):
    """The restarted drill breaks through into Burrower Flats (the engine's `drillbore` shot, 9 s: Casey couldn't make out
    anything in the old view of a door opening): the nest's wall in the dark, the light coming through the cracks, the bit
    bursting out at 2.6 s, and then the eyes. The bore hole (`hole`, a door) is open when play comes back."""
    x1, y1, x2, y2 = room
    hx, hy = C(*hole)
    cx, cy = hx + .4, y2 + 1.2                               # in the passage to the hole
    return {
        'alone': True, 'duration': 9.6,
        'cam': [cam(0, cx - .4, cy - .6, ang(cx - .4, cy - .6, hx, hy), cut=True), cam(9.6, cx - .4, cy + .6, ang(cx - .4, cy + .6, hx, hy))],
        'buck': [buck(0, cx, cy - 3, 'front', 'idle', hide=True)],
        'shots': [dict(t=0, end=9.6, kind='drillbore')],
        'steps': [dict(t=0, sfx='powerup', shake=.3), dict(t=.8, sfx='sawrev'), dict(t=1.7, shake=.6, sfx='groan'),
                  dict(t=2.6, sfx='explode', shake=1.0), dict(t=2.7, door=list(hole)), dict(t=3.4, sfx='sawrev', shake=.4), dict(t=4.6, sfx='thud'),
                  say(4.9, 'drill_on', 3.8), dict(t=6.0, sfx='shriek_1_2'), dict(t=7.4, sfx='shriek_0_5')],
    }


# ---------------- Deck 10: Moss tells him ----------------
def moss_reveal():
    """Anchored on the Heart's body: Buck stands by it while Moss talks on the radio."""
    return {
        'anchor': 'lastBoss', 'duration': 23.0,
        'cam': [cam(0, 5.0, .9, PI - .05, cut=True), cam(12.1, 4.3, .7, PI - .02),
                cam(12.2, 2.7, 2.6, -PI / 2, cut=True), cam(23.0, 2.75, 2.3, -PI / 2)],
        'buck': [buck(0, 2.8, .4, 'front', 'idle'), buck(5.6, 2.8, .4, 'front', 'look'),
                 buck(12.2, 2.8, .4, 'side', 'idle'), buck(19.1, 2.8, .4, 'side', 'look')],
        'steps': [dict(t=.6, sfx='static'), say(1.0, 'moss_reveal1', 4.3), say(5.6, 'moss_reveal2', 6.3),
                  say(12.4, 'moss_reveal', 6.5), say(19.3, 'reveal_reply', 3.1)],
        'handoff': dict(x=2.8, y=.4, ang=0.0),
    }


# ---------------- Deck 11: the Seal opens ----------------
def seal_open(panel, door, beyond):
    """`panel`: the Seal's wall where Buck stands; `door`: the Seal itself; `beyond`: the room past it."""
    px, py = C(*panel)
    dx, dy = C(*door)
    bx1, by1, bx2, by2 = beyond
    bx, by = px - 1.0, py                                    # Buck, at the panel
    lookx, looky = dx, dy - 3.0                              # looking down the passage at the Seal
    return {
        'alone': True, 'duration': 19.0,
        'cam': [cam(0, bx - 1.8, by + 1.1, ang(bx - 1.8, by + 1.1, px, py), cut=True), cam(3.0, bx - 1.6, by + .9, ang(bx - 1.6, by + .9, px, py)),
                cam(3.1, lookx, looky, PI / 2, cut=True), cam(5.4, lookx, looky + .5, PI / 2),
                cam(5.5, dx + .4, dy + .5, PI / 2 + .2, cut=True), cam(8.6, dx + .38, dy + .6, PI / 2 + .16), cam(13.7, dx + .3, dy + .9, PI / 2 + .08),
                cam(13.8, bx - 2.0, by + .3, ang(bx - 2.0, by + .3, bx, by), cut=True), cam(19.0, bx - 1.8, by + .3, ang(bx - 1.8, by + .3, bx, by))],
        'buck': [buck(0, bx, by, 'side', 'reach'), buck(1.4, bx, by, 'side', 'idle'), buck(3.1, bx, by, 'side', 'idle', hide=True),
                 buck(13.8, bx, by, 'front', 'idle'), buck(16.4, bx, by, 'front', 'look')],
        'actors': [actor(0, 'moss_ship', dx, by1 + 1.2, 'stand', hide=True), actor(3.6, 'moss_ship', dx, by1 + 1.2, 'stand'),   # Dec 30: more ship than herself by now
                   actor(5.9, 'moss_ship', dx, by1 + 1.2, 'stand', talk=True), actor(8.4, 'moss_ship', dx, by1 + 1.2, 'walk', talk=True),
                   actor(13.0, 'moss_ship', dx, by2 + .4, 'walk'), actor(13.7, 'moss_ship', dx, by2 + .4, 'walk', hide=True)],
        'steps': [dict(t=0, sfx='hatch', shake=.7), say(.6, 'moss_seal', 5.0), dict(t=3.4, sfx='gantry', shake=.5), dict(t=3.5, door=list(door)),
                  say(6.2, 'moss_goodbye', 4.8), dict(t=11.3, sfx='static'), dict(t=11.5, card='RADIO: NO SIGNAL'),
                  dict(t=13.6, cardOff=True), say(14.2, 'alone', 4.2)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=PI / 2),
    }


# ---------------- Deck 12: the ending ----------------
def ending(core):
    """Deck 12's outro movie. `core`: where the Lienholder sat, the Choir's core."""
    kx, ky = core
    bx, by = kx + 1.45, ky                                   # Buck, at the core, facing it (west)
    return {
        'alone': True, 'duration': 76.0, 'blackUntil': .8,
        # Dec 30 (Casey: he walked backwards, and nothing was there): he walks up with his back to us, the Lienholder slumped at
        # its table with the core still lit in its chest, and the Inhibitor puts the light out
        'cam': [cam(0, kx + .7, ky + 4.0, -PI / 2 - .06, cut=True), cam(4.4, kx + .7, ky + 3.4, -PI / 2 - .08),
                cam(4.5, kx + .8, ky + 2.5, -PI / 2, cut=True), cam(6.9, kx + .8, ky + 2.3, -PI / 2),
                cam(7.0, kx - .05, ky + 1.75, -PI / 2, cut=True), cam(8.9, kx - .05, ky + 1.55, -PI / 2),
                cam(9.0, kx + .8, ky + 2.6, -PI / 2, cut=True), cam(12.0, kx + .9, ky + 2.8, -PI / 2)],
        'buck': [buck(0, kx + 1.5, ky + 2.8, 'back', 'walk'), buck(4.4, bx, by + .3, 'back', 'idle'),
                 buck(4.5, bx, by + .15, 'side', 'idle', flip=True), buck(5.0, bx, by + .15, 'side', 'walk', flip=True), buck(5.5, bx - .55, by + .15, 'side', 'inject', flip=True),
                 buck(7.0, bx - .55, by + .15, 'side', 'inject', flip=True, hide=True), buck(9.0, bx - .1, by + .15, 'side', 'idle', flip=True)],
        'actors': [actor(0, 'body_lienholder', kx, ky, 'lit'), actor(7.6, 'body_lienholder', kx, ky, 'dark')],
        'shots': [dict(t=12.0, end=24.0, kind='drillfall'), dict(t=24.0, end=52.0, kind='flyaway'),
                  dict(t=52.0, end=66.0, kind='endcard'), dict(t=66.0, end=76.0, kind='endcard')],
        'steps': [dict(t=.8, sfx='heart'), dict(t=3.2, sfx='heart'), dict(t=5.9, sfx='hit', shake=.4), dict(t=6.5, sfx='heart'), dict(t=7.3, sfx='roar', shake=.9),
                  dict(t=7.7, sfx='drain'), dict(t=8.3, sfx='choir_faint'), say(9.0, 'buck_inject', 1.6), dict(t=10.6, sfx='explode', shake=1.0),
                  dict(t=12.2, sfx='gantry'), dict(t=16.4, sfx='groan'), dict(t=19.4, sfx='explode', shake=1.0), dict(t=20.0, sfx='thud'),
                  dict(t=24.6, sfx='tram_depart'),
                  dict(t=27.0, say='rhee_end', sub=5.2, **{'if': {'flag': 'rheeRescued'}}),
                  say(32.6, 'moss_last', 6.1), say(39.0, 'moss_reply', 2.4), say(41.8, 'dispatch_final', 4.0), say(46.3, 'mostly', 2.5),
                  dict(t=52.4, card='HULL BREAKER'), dict(t=55.2, card='THE END'),
                  dict(t=58.0, card='2,800 RELIEF MINERS: ALIVE', **{'if': {'flag': 'rheeRescued'}}),
                  dict(t=58.0, card='2,800 RELIEF MINERS: STATUS UNKNOWN', **{'if': {'not': {'flag': 'rheeRescued'}}}),
                  dict(t=61.4, stamp='ACCOUNT CLOSED'), dict(t=61.6, sfx='stamp', shake=.2), dict(t=65.6, cardOff=True), dict(t=65.8, stamp=''),
                  dict(t=70.0, sfx='whisper'), say(70.8, 'nine_received', 4.1)],
    }
