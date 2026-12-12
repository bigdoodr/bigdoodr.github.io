"""Shared pieces for the early (playtest) builds of Decks 05 to 12: the legend, the stand-in enemies and gear, and
rule builders. Engine 1.8 vocabulary only, so these decks play on the engine that ships today (web and Apple).

What is a stand-in here, and needs engine work before the deck is final, is listed in DEV_DECKS.md.
"""
import math
PI = math.pi

COOL, WARD, SICK, AMBER, LAB, RED = [.72, .86, 1], [.92, .95, 1], [.7, 1, .78], [1, .8, .5], [.6, 1, .85], [1, .45, .4]
ICE, STEEL, GOLD, VIOLET, FLESH, EMBER = [.6, .85, 1.1], [.8, .85, .9], [1, .85, .55], [.8, .55, 1], [1, .55, .55], [1, .55, .3]

# ---------------- stand-in enemies and gear (core tuning, data only) ----------------
# Enemy behavior is engine code keyed by type name (Combat.swift, EnemyArt.swift). A type the engine doesn't know moves,
# fights and looks like a husk with these numbers. That is enough to test layouts and pacing; each one is on the
# engine list in DEV_DECKS.md with what it is meant to do.
def stand_in_enemies(E):
    husk, crawler, brute = E['husk'], E['crawler'], E['brute']
    boss = lambda hp, **kw: dict(brute, hp=hp, lhp=[80, 80, 80, 80, 80], sever=5, boss=True, **kw)
    return {
        # Deck 05: a pod that failed. Fast and brittle; meant to freeze and shatter (Cryo Lance).
        'thaw': dict(husk, hp=7, lhp=[2, 2, 2, 3, 3], speed=2.1, dmg=10, wind=.3, sever=2),
        # Deck 05 boss: container nine. Meant to speak in Ibarra's voice and the Choir's.
        'nine': boss(300, speed=.95, dmg=24, reach=1.6, r=.7, height=2.0, named='CONTAINER NINE'),
        # Deck 06: a husk with a welding torch fused to one arm. Meant to throw sparks at range.
        'welder': dict(husk, hp=16, speed=1.2, dmg=16, reach=1.05, sever=3),
        # Deck 06 boss: the Foreman, fused into a cargo power loader. Meant to be a loader duel.
        'foreman': boss(340, speed=.8, dmg=28, reach=1.9, r=.8, height=2.2, named='THE FOREMAN'),
        # Deck 07: a riot husk with a shield fused to one arm. Meant to block from the front.
        'riot': dict(brute, hp=30, lhp=[8, 14, 8, 8, 8], speed=1.15, dmg=16, r=.32, height=1.15, sever=3),
        # Deck 07 boss: the Sergeant (Pruitt). Engine 1.10: a stalker (STALKER below); an older engine ignores the
        # `stalker` group and plays him as an ordinary boss.
        'sergeant': boss(280, speed=1.6, dmg=22, reach=1.3, r=.4, height=1.5, named='THE SERGEANT', stalker=STALKER),
        # Deck 08: a middle manager. Meant to buff and summon others.
        'manager': dict(husk, hp=22, speed=1.0, dmg=12, sever=3),
        # Deck 08 boss: the Liaison (Sable), half-turned and still presenting.
        'liaison': boss(320, speed=.9, dmg=22, reach=1.5, r=.55, height=1.8, named='THE LIAISON'),
        # Deck 09: a burrower. Meant to hunt by sound from under the floor.
        'burrower': dict(crawler, hp=9, speed=2.3, dmg=12, sever=2),
        # Deck 09 boss: the Matriarch.
        'matriarch': boss(380, speed=1.0, dmg=30, reach=2.0, r=.9, height=2.2, named='THE MATRIARCH'),
        # Deck 10: a swarmer (tiny, many) and a wall mouth (meant to be part of the wall).
        'swarmer': dict(crawler, hp=4, lhp=[1, 1, 1, 1, 1], speed=2.6, dmg=6, sever=1),
        'wallmouth': dict(brute, hp=34, speed=.35, dmg=20, reach=1.4, r=.4, height=1.2, sever=4),
        # Deck 10 boss: the Heart.
        'heart': boss(420, speed=.3, dmg=26, reach=2.2, r=1.0, height=2.6, named='THE HEART'),
        # Deck 11: a Choir angel.
        'angel': dict(husk, hp=18, speed=1.9, dmg=15, r=.3, height=1.3, sever=3),
        # Deck 12 boss: the Lienholder.
        'lienholder': boss(640, speed=.75, dmg=30, reach=2.4, r=1.1, height=3.0, named='THE LIENHOLDER'),
    }


# Engine 1.10: how the Sergeant hunts (FORMAT.md, "Stalkers"). He starts hunting when Buck gets out of the cell.
STALKER = dict(flag='cellOpen', hearNoise=.5, hearRun=2.5, hearWalk=.2, hearDecay=.6, emergeAt=12, emergeMin=5, emergeMax=14,
               patrolMin=30, patrolMax=60, loseTime=6, huntMax=60, catch=.25, hookMul=6)

# Engine 1.10: the Repo Hook's tuning (weapon 7) and every weapon's alt fire (Casey's designs, Dec 12, 2026). Data only;
# an older engine ignores the hook entry and every `alt` but the torch's.
HOOK = dict(id='hook', name='REPO HOOK', range=9, pull=4.5, damage=4, cooldown=.9, stun=1.4, hazardDamage=60)
ALTS = {
    'cutter': dict(id='vertical', perShot=1, damage=1, cooldown=.5),                       # the beam stands up
    'boomstick': dict(id='both', perShot=2, damage=1.5, cooldown=1.25),                    # both barrels
    'rivet': dict(id='burst', perShot=3, burst=3, damage=1.75, cooldown=.45),              # a three-round burst
    'charges': dict(id='remote', cooldown=.75),                                            # thrown, set off by the next press
    'groovy': dict(id='whirlwind', perShot=8, spin=.45, radius=1.7, damage=9, cooldown=1.2, sfx='sawrev'),   # replaces the unused "rev"
}


def gear(flag, name, sprite):
    """A stand-in for a new weapon or tool: a flag item. It gates the same doors the real one will, but does nothing in
    Buck's hands yet (new weapon behavior is engine code)."""
    return dict(flag=flag, msg=f'{name}  (PROTOTYPE: NOT WIRED UP IN THIS BUILD)', sprite=sprite, height=.22, glow=.8, mapItem=True)


STAND_IN_ITEMS = {
    'cryolance': gear('cryolance', 'THE CRYO LANCE', 'torch'),
    'arcwelder': gear('arcwelder', 'THE ARC WELDER', 'rivetgun'),
    # engine 1.10: the flag item is also weapon 7 (an older engine keeps only the flag)
    'repohook': dict(gear('repohook', 'THE REPO HOOK', 'satchel'), weapon=6, msg='PICKED UP THE REPO HOOK  [7]'),
    'visor': gear('visor', 'THE VISOR FILTER', 'card'),
    'mininglaser': gear('mininglaser', 'THE MINING LASER', 'torch'),
    'foreclosure': gear('foreclosure', 'THE FORECLOSURE CANNON', 'shotgun'),
    'manifest': dict(flag='manifest', msg='CARGO MANIFEST, CONTAINER 09', sprite='book', height=.5, mapItem=True),
    'contract': dict(flag='contract', msg='YOUR CONTRACT. THE FINE PRINT IS SMALL.', sprite='book', height=.5, mapItem=True),
    'spoon': dict(flag='spoon', msg='A BENT SPOON. STANDARD ISSUE.', sprite='card', height=.2, mapItem=True),
    'gear': dict(flag='gear', msg="YOUR GEAR. ALL OF IT. THEY DIDN'T EVEN CLEAN IT.", sprite='satchel', height=.3, glow=.8, mapItem=True),
    'snack': dict(flag='snack', msg='ONE CANDY BAR. STILL IN DATE, SOMEHOW.', sprite='med', height=.26, mapItem=False),
}

# ---------------- legend ----------------
def walls(extra=None):
    w = {
        '#': {'tex': 'hull'}, '=': {'tex': 'hull2'}, 'h': {'tex': 'haz'}, 'b': {'tex': 'blood'}, 's': {'tex': 'scrawl'},
        'v': {'tex': 'vent', 'role': 'vent'}, 'p': {'tex': 'pipe'}, 'T': {'tex': 'tram'},
        'w': {'tex': 'win', 'map': '#3a5a7a'}, 'W': {'tex': 'winmoon', 'map': '#3a5a7a'},
        'F': {'tex': 'floorplan', 'use': 'floorplan', 'light': [.35, .95, 1], 'map': '#5ff6ff'},
        'Q': {'tex': 'save', 'role': 'save', 'light': [1, .3, .85], 'map': '#ff4fd8'},
        'L': {'tex': 'lever', 'use': 'breakGlass', 'light': [1, .6, .2], 'map': '#ffb627',
              'after': {'tex': 'leveron', 'map': '#ffb627', 'use': 'lever'}},
    }
    w.update(extra or {})
    return w


def usewall(tex, use, light, color, after=None, after_use=None):
    d = {'tex': tex, 'use': use, 'light': light, 'map': color}
    if after: d['after'] = dict(tex=after, map='#40ff80', **({'use': after_use} if after_use else {}))
    return d


def objects(extra=None):
    o = {'@': {'start': True}}
    for low, up, dig, t in [('h', 'H', '6', 'husk'), ('c', 'C', '7', 'crawler'), ('s', 'S', '8', 'spitter'), ('x', 'X', '9', 'bloater'),
                            ('z', 'Z', '5', 'brute'), ('r', 'R', '4', 'lurker'), ('y', 'Y', '3', 'sleeper'), ('n', 'N', '1', 'stitcher')]:
        o[low] = {'enemy': t, 'min': 0}; o[up] = {'enemy': t, 'min': 2}; o[dig] = {'enemy': t, 'min': 3}
    o['d'] = {'enemy': 'husk', 'min': 0, 'dormant': True}; o['D'] = {'enemy': 'husk', 'min': 2, 'dormant': True}
    o.update({'+': {'item': 'med'}, '*': {'item': 'medbig'}, 'u': {'item': 'medmax'}, '%': {'item': 'stim'},
              'a': {'item': 'cells'}, 'e': {'item': 'shells'}, 'i': {'item': 'rivets'}, 'o': {'item': 'bombs'}, 'f': {'item': 'fuel'},
              'm': {'item': 'mix'}, '&': {'item': 'armor'}, 'l': {'item': 'log'}, '$': {'item': 'asset'},
              '<': {'item': 'keyB'}, '>': {'item': 'keyY'}, '^': {'item': 'keyR'},
              'K': {'decor': 'crate', 'solid': True, 'r': .38}, 't': {'decor': 'table', 'solid': True, 'r': .42},
              'k': {'decor': 'corpse'}, 'p': {'decor': 'pile'}, 'b': {'decor': 'bunk', 'solid': True, 'r': .42},
              'g': {'decor': 'gurney', 'solid': True, 'r': .4}, 'M': {'decor': 'scanner', 'solid': True, 'r': .5},
              'A': {'decor': 'autopsytable', 'solid': True, 'r': .45}, 'O': {'barrel': True}})
    o.update(extra or {})
    return o


KEYS = {'B': {'color': '#3c78ff'}, 'Y': {'color': '#ffd200'}, 'R': {'color': '#ff3030'}}


def locks(extra=None):
    l = {'none': {'tex': 'door'}, 'secret': {'secret': True},
         'B': {'tex': 'blue', 'needs': {'key': 'B'}, 'denied': 'LOCKED. NEEDS THE BLUE KEYCARD.', 'map': '#3c78ff'},
         'Y': {'tex': 'yel', 'needs': {'key': 'Y'}, 'denied': 'LOCKED. NEEDS THE YELLOW KEYCARD.', 'map': '#ffd200'},
         'R': {'tex': 'lock', 'needs': {'key': 'R'}, 'denied': 'LOCKED. NEEDS THE RED KEYCARD.', 'map': '#ff3030'}}
    l.update(extra or {})
    return l


SECRET_TEX = {'#': 'crack_hull', '=': 'crack_hull2', 'h': 'crack_haz', 'p': 'crack_pipe', 'c': 'crack_clinic', 'g': 'crack_glass',
              'm': 'crack_morgue', 'r': 'crack_reactor', 'k': 'crack_locker', 'o': 'crack_cargo', 'q': 'crack_crew', 'u': 'crack_bridge',
              'n': 'crack_console', 'x': 'crack_cave', 'y': 'crack_cargo2', 'e': 'crack_terrace', 'z': 'crack_rack', 'j': 'crack_shelf',
              'f': 'crack_blood', 'i': 'crack_theater', 't': 'crack_scrawl'}

# ---------------- rules ----------------
def say(line, sub=3.0): return {'say': line, 'sub': sub}
def later(t, *acts): return {'after': t, 'do': list(acts)}
def objective(text, show=None): return {'objective': text, **({'show': show} if show else {})}
def setf(flag, v=True): return {'set': flag, 'value': v}


def r_floorplan(line):
    return {'on': {'event': 'use', 'target': 'floorplan'}, 'do': [
        {'if': {'flag': 'floorplan'}, 'then': [{'msg': 'FLOOR PLAN ALREADY DOWNLOADED'}], 'else': [
            setf('floorplan'), {'floorplan': True}, {'sfx': 'pickup'}, {'msg': 'FLOOR PLAN DOWNLOADED'}, say(line, 3.4)]}]}


def r_ambush(zone, amb, delay=3, cond=None, once=True):
    r = {'on': {'event': 'enterZone', 'zone': zone}, 'do': [{'ambush': amb, 'delay': delay}]}
    if once: r['once'] = True
    if cond: r['if'] = cond
    return r


def r_enter(zone, *acts, cond=None):
    r = {'on': {'event': 'enterZone', 'zone': zone}, 'once': True, 'do': list(acts)}
    if cond: r['if'] = cond
    return r


def r_pickup(item, *acts): return {'on': {'event': 'pickup', 'item': item}, 'do': list(acts)}
def r_log(log_id, *acts): return {'on': {'event': 'pickup', 'item': 'log'}, 'if': {'field': 'log', 'eq': log_id}, 'do': list(acts)}
def r_denied(lock, *acts, cond=None):
    r = {'on': {'event': 'doorDenied', 'lock': lock}, 'once': True, 'do': list(acts)}
    if cond: r['if'] = cond
    return r


def r_counted_use(use, counter, total, flag, each, done):
    """A set of walls to throw (valves, rods, relays): each one turns, counts, and the last one sets `flag`."""
    return {'on': {'event': 'use', 'target': use}, 'do': [
        {'setTile': 'after'}, {'add': counter, 'value': 1}, {'sfx': 'breaker'},
        {'if': {'counter': counter, 'gte': total}, 'then': [setf(flag)] + list(done), 'else': list(each)}]}


def r_boss(enemy, seen_flag, down_flag, sight, kill):
    return [
        {'on': {'event': 'bossSight'}, 'if': {'field': 'enemy', 'eq': enemy}, 'do': [{'if': {'not': {'flag': seen_flag}}, 'then': [
            setf(seen_flag), {'music': 1}] + list(sight)}]},
        {'on': {'event': 'kill'}, 'if': {'field': 'enemy', 'eq': enemy}, 'do': [
            setf(down_flag), {'music': .3}, {'set': 'arenaRed', 'value': False}] + list(kill) + [{'autosave': 'events'}]},
    ]


def r_exit():
    return [{'on': {'event': 'use', 'target': 'breakGlass'}, 'do': [{'setTile': 'after'}, {'sfx': 'glass'}, {'shake': .25}, {'msg': 'GLASS BROKEN'}]},
            {'on': {'event': 'use', 'target': 'lever'}, 'do': [{'sfx': 'breaker'}, {'depart': True}]}]


def paid_in_full(n):
    return dict(id=f'hb.paid_in_full.{n:02d}', name=f'Paid in Full: Deck {n:02d}', points=10,
                desc=f'Reach 100% on Deck {n:02d}.', earned=f'Deck {n:02d} settled in full.',
                on=dict(event='deckClear'), cond={'all': [{'field': 'deck', 'eq': n}, {'field': 'percent', 'gte': 100}]}, line=None)


def tips(a, b, c):
    """Five tips, one per difficulty (Very Easy, Easy, Normal, Hard, Nightmare)."""
    return [a, a, b, c + ' Saves only happen at save stations.', c + ' No saves on this deck: dying starts it over.']
