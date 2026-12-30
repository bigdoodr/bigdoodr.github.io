"""The story scenes and movies of the playtest Decks 05 to 12 (Dec 21, engine 1.13): written as cut scene data
(FORMAT.md: cutscenes), placed from each deck's own level so they stay right if a room moves.

    rhee_wake (05)   Rhee steps out of her pod in Row C, says her piece, points the way and goes back to sleep.
    moss_meet (06)   Moss comes out from behind her glass, limping, and hands Buck the blue card (bible: she meets him in
                     person, limping, and calls it nothing).
    contract (08)    Buck reads his own file in the archive: SUPPLEMENTARY BIOMASS.
    part2 (08)       The End of Part Two movie (the deck's outro movie), in the shape of Deck 04's finale.
    drill (09)       A look at the bore hole as the restarted drill breaks through to the nest.
    moss_reveal (10) After the Heart, Moss tells Buck the truth on the radio (anchored on the Heart's body).
    seal_open (11)   Moss opens the Seal and walks into the light; the radio goes quiet.
    ending (12)      The ending movie: the Inhibitor, the drill dropped down the shaft, the Maiden flying away, the end
                     card (the relief miners alive or not, from rheeRescued) and the stinger, "Payment received."

The Moss and Rhee actors, the drillfall and flyaway shots and `spine:N` need engine 1.13; build_dev.py builds these only
with HB_ENGINE=1.13 (devkit.ENGINE_113)."""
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
    """`pod`: the pod's wall cell on Row C's west wall. Rhee steps out east of it, into the aisle; the camera watches
    from the aisles north and south of it (the pod pillars stand either side of hers)."""
    px, py = C(*pod)
    rx, ry = px + .95, py                                   # Rhee, just out of the pod
    bx, by = px + 2.05, py                                   # Buck, facing her (west)
    mid = (rx + bx) / 2
    return {
        'duration': 13.8,
        'cam': [cam(0, mid, py - 3.1, PI / 2 + .04, cut=True), cam(5.7, mid, py - 2.6, PI / 2 + .02),
                cam(5.8, mid - .1, py + 3.1, -PI / 2 + .03, cut=True), cam(11.1, mid - .1, py + 2.7, -PI / 2 + .02),
                cam(11.2, bx + .3, by, PI, cut=True), cam(13.8, bx + .15, by, PI)],
        'buck': [buck(0, bx, by, 'side', 'idle', flip=True), buck(.3, bx, by, 'side', 'reach', flip=True), buck(1.5, bx, by, 'side', 'idle', flip=True),
                 buck(11.2, bx, by, 'side', 'idle', flip=True, hide=True)],
        'actors': [actor(0, 'rhee', px + .2, py, 'shiver', hide=True), actor(1.0, 'rhee', rx - .35, ry, 'shiver'),
                   actor(1.6, 'rhee', rx, ry, 'shiver', talk=True), actor(5.7, 'rhee', rx, ry, 'shiver'),
                   actor(6.0, 'rhee', rx, ry, 'point', talk=True), actor(11.0, 'rhee', rx, ry, 'shiver'),
                   actor(12.0, 'rhee', rx, ry, 'away'), actor(13.2, 'rhee', px + .3, ry, 'away'), actor(13.3, 'rhee', px + .3, ry, 'away', hide=True)],
        'steps': [dict(t=.2, sfx='hatch', shake=.2), dict(t=.8, sfx='whoosh'), say(1.6, 'rhee_wake1', 4.1),
                  say(6.0, 'rhee_wake2', 5.0), dict(t=12.6, sfx='hatch')],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=PI),
    }


# ---------------- Deck 06: Moss in person ----------------
def moss_meet(window, room):
    """`window`: Moss's glass on the workshop's east wall; she comes out through the hatch beside it."""
    wx, wy = C(*window)
    x1, y1, x2, y2 = room
    bx, by = wx - 3.2, wy + .4                                # Buck, facing the glass
    hx, hy = wx - .7, min(y2 + .5, wy + 1.6)                  # where Moss comes out
    mx, my = wx - 2.15, wy + .7                               # where she stops, a step from Buck
    side = (bx + mx) / 2, max(my, by) + 2.1                   # a two-shot from the south
    return {
        'duration': 27.0,
        'cam': [cam(0, bx - 2.4, by + .2, .06, cut=True), cam(5.2, bx - 1.9, by + .2, .08),
                cam(5.3, bx - 1.2, by + 1.9, ang(bx - 1.2, by + 1.9, hx, hy), cut=True), cam(8.1, bx - 1.0, by + 1.8, ang(bx - 1.0, by + 1.8, mx, my)),
                cam(8.2, side[0], side[1], -PI / 2, cut=True), cam(16.2, side[0] + .1, side[1] - .2, -PI / 2),
                cam(16.3, bx + .35, by + .05, ang(bx + .35, by + .05, mx, my), cut=True), cam(23.1, bx + .45, by + .05, ang(bx + .45, by + .05, mx, my)),
                cam(23.2, side[0], side[1], -PI / 2, cut=True), cam(27.0, side[0] + .1, side[1] - .1, -PI / 2)],
        'buck': [buck(0, bx, by, 'back', 'idle'), buck(.5, bx, by, 'back', 'reach'), buck(1.4, bx, by, 'back', 'idle'),
                 buck(8.2, bx, by, 'side', 'idle'), buck(16.3, bx, by, 'side', 'idle', hide=True),
                 buck(23.2, bx, by, 'side', 'reach'), buck(24.4, bx, by, 'side', 'idle')],
        'actors': [actor(0, 'moss', hx, hy, 'limp', hide=True), actor(5.6, 'moss', hx, hy, 'limp'),
                   actor(8.0, 'moss', mx, my, 'limp'), actor(8.4, 'moss', mx, my, 'stand', talk=True), actor(11.9, 'moss', mx, my, 'stand'),
                   actor(13.8, 'moss', mx, my, 'limp', talk=True), actor(16.1, 'moss', mx, my, 'stand'),
                   actor(16.5, 'moss', mx, my, 'talk', talk=True), actor(23.0, 'moss', mx, my, 'stand'),
                   actor(25.4, 'moss', mx, my, 'away'), actor(26.9, 'moss', mx + .5, my + .3, 'away')],
        'steps': [dict(t=.2, sfx='intercom'), say(.9, 'moss_meet0', 4.3), dict(t=5.4, sfx='hatch', shake=.15),
                  say(8.4, 'moss_meet1', 3.4), say(12.2, 'buck_meet1', 1.2), say(13.8, 'moss_meet2', 2.3),
                  say(16.5, 'moss_meet3', 6.4), dict(t=23.6, sfx='key'), say(24.0, 'buck_meet2', 1.5)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=0.0),
    }


# ---------------- Deck 08: the contract, and the End of Part Two ----------------
def contract(at):
    """`at`: where the contract lay (Buck has just picked it up there)."""
    bx, by = at
    cx, cy = bx + 1.7, by + 1.1
    return {
        'duration': 14.0,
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
    """A look into Burrower Flats (`room`) at the bore hole (`hole`, the door the drill opens) while Buck is elsewhere."""
    x1, y1, x2, y2 = room
    hx, hy = C(*hole)
    cx, cy = hx + .4, y2 + 1.2                               # in the passage to the hole
    return {
        'duration': 9.6,
        'cam': [cam(0, cx - .4, cy - .6, ang(cx - .4, cy - .6, hx, hy), cut=True), cam(9.6, cx - .4, cy + .6, ang(cx - .4, cy + .6, hx, hy))],
        'buck': [buck(0, cx, cy - 3, 'front', 'idle', hide=True)],
        'steps': [dict(t=0, sfx='powerup', shake=.5), dict(t=1.0, sfx='sawrev'), dict(t=2.2, shake=.8, sfx='groan'),
                  dict(t=3.2, sfx='explode', shake=1.0), dict(t=3.3, door=list(hole)), dict(t=4.4, sfx='thud'),
                  say(5.2, 'drill_on', 3.8)],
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
        'duration': 19.0,
        'cam': [cam(0, bx - 1.8, by + 1.1, ang(bx - 1.8, by + 1.1, px, py), cut=True), cam(3.0, bx - 1.6, by + .9, ang(bx - 1.6, by + .9, px, py)),
                cam(3.1, lookx, looky, PI / 2, cut=True), cam(13.7, lookx, looky + 1.0, PI / 2),
                cam(13.8, bx - 2.0, by + .3, ang(bx - 2.0, by + .3, bx, by), cut=True), cam(19.0, bx - 1.8, by + .3, ang(bx - 1.8, by + .3, bx, by))],
        'buck': [buck(0, bx, by, 'side', 'reach'), buck(1.4, bx, by, 'side', 'idle'), buck(3.1, bx, by, 'side', 'idle', hide=True),
                 buck(13.8, bx, by, 'front', 'idle'), buck(16.4, bx, by, 'front', 'look')],
        'actors': [actor(0, 'moss', dx, by1 + 1.6, 'away', hide=True), actor(4.6, 'moss', dx, by1 + 1.4, 'away'),
                   actor(11.0, 'moss', dx, by2 - .2, 'away'), actor(11.3, 'moss', dx, by2 - .2, 'away', hide=True)],
        'steps': [dict(t=0, sfx='hatch', shake=.7), say(.6, 'moss_seal', 5.0), dict(t=3.4, sfx='gantry', shake=.5), dict(t=3.5, door=list(door)),
                  say(6.2, 'moss_goodbye', 4.8), dict(t=11.3, sfx='static'), dict(t=11.5, card='RADIO: NO SIGNAL'),
                  dict(t=13.6, cardOff=True), say(14.2, 'alone', 4.2)],
        'handoff': dict(x=round(bx, 2), y=round(by, 2), ang=PI / 2),
    }


# ---------------- Deck 12: the ending ----------------
def ending(core):
    """Deck 12's outro movie. `core`: where the Lienholder sat, the Choir's core."""
    kx, ky = core
    bx, by = kx + 1.2, ky                                    # Buck, at the core, facing it (west)
    return {
        'duration': 76.0, 'blackUntil': .8,
        'cam': [cam(0, kx + .2, ky + 3.6, -PI / 2 - .3, cut=True), cam(4.8, kx + .6, ky + 3.0, -PI / 2 - .22),
                cam(4.9, bx + 2.3, by + .6, PI - .2, cut=True), cam(12.0, bx + 1.8, by + .45, PI - .18)],
        'buck': [buck(0, kx + 1.6, ky + 2.2, 'front', 'walk'), buck(3.4, bx, by + .2, 'front', 'hold'),
                 buck(4.9, bx, by, 'side', 'idle', flip=True), buck(5.4, bx, by, 'side', 'reach', flip=True),
                 buck(8.6, bx, by, 'side', 'idle', flip=True)],
        'shots': [dict(t=12.0, end=24.0, kind='drillfall'), dict(t=24.0, end=52.0, kind='flyaway'),
                  dict(t=52.0, end=66.0, kind='endcard'), dict(t=66.0, end=76.0, kind='endcard')],
        'steps': [dict(t=.8, sfx='heart'), dict(t=5.8, sfx='hit', shake=.4), dict(t=6.4, sfx='heart'), dict(t=7.0, sfx='roar', shake=.9),
                  dict(t=8.0, sfx='choir_faint'), say(9.0, 'buck_inject', 1.6), dict(t=10.6, sfx='explode', shake=1.0),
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
