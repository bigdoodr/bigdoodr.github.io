"""Deck 10, Gut Check (The Biomass Decks). Early playtest build (Part Three: rougher). Engine 1.8 vocabulary.

Progression: the drill-head lift opens on a platform the biomass has grown over. Floor plan and the vending machine in
the Crew Mess; blue card in the Stomach Hall; open the Swallowed Armory from the Lung Gallery for the Foreclosure
Cannon prototype and the yellow card; open the Nerve Junction; cut the three ganglia (Stomach Hall, Lung Gallery, Nerve
Junction) so the Heart can't feel Buck coming; put the Heart down; Moss shows himself; take the artery out.

Stand-ins (DEV_DECKS.md): swarmers, wall mouths and the Heart fight like crawlers and brutes; the Foreclosure Cannon is
a flag item; the walls don't move or breathe yet; Moss's reveal is text, not a scene.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 10
MEAT = [1, .55, .55]


def build_level():
    lv = Level(94, 60, seed=10)
    R = lv.room
    R('platform', 'OVERGROWN PLATFORM', 1, 0, 18, 5, 'f', 5, MEAT)
    R('ribbed', 'RIBBED CORRIDOR', 2, 0, 14, 7, 'f', 5, MEAT, dark=True)
    R('mess', 'CREW MESS', 3, 0, 12, 8, 'q', 4, WARD)
    R('pantry', 'PANTRY', 4, 0, 6, 5, 'q', 4, AMBER, secret=True)
    R('pocket', 'GASTRIC POCKET', 0, 1, 6, 5, 'f', 5, SICK, secret=True)
    R('stomach', 'STOMACH HALL', 1, 1, 16, 10, 'f', 5, SICK)
    R('lung', 'LUNG GALLERY', 2, 1, 14, 9, 'f', 5, [1, .7, .75])
    R('armory', 'SWALLOWED ARMORY', 3, 1, 12, 8, 'h', 2, RED)
    R('marrow', 'MARROW CHAMBER', 1, 2, 6, 5, 'f', 5, FLESH, secret=True)
    R('nerve', 'NERVE JUNCTION', 2, 2, 14, 9, 'f', 5, VIOLET, dark=True)
    R('vestige', 'VESTIGIAL ORGAN', 3, 2, 6, 5, 'f', 5, FLESH, secret=True)
    R('heart', 'HEART CHAMBER', 2, 3, 16, 10, 'b', 5, RED)
    R('artery', 'ARTERY', 3, 3, 12, 5, 'f', 5, RED)

    L = lv.link
    L('platform', 'ribbed', 'D'); L('ribbed', 'mess', 'D')
    L('platform', 'stomach', 'D', name='GULLET'); L('stomach', 'lung', 'D', name='SPHINCTER')
    L('lung', 'armory', '1', name='ARMORY DOOR')                     # blue
    L('lung', 'nerve', '2', name='SPINAL PASSAGE')                   # yellow
    L('nerve', 'heart', '4', name='AORTA')                           # the ganglia are cut
    L('heart', 'artery', '5', name='ARTERY VALVE')                   # once the Heart is down
    L('mess', 'pantry', 'X', at='b'); L('stomach', 'pocket', 'X', at='b')
    L('nerve', 'marrow', 'X', at='b'); L('nerve', 'vestige', 'X', at='b')

    lv.pillars('stomach', 'f', step=5, inset=3); lv.pillars('heart', 'b', step=5, inset=3)

    lv.use('mess', 'F', 'n', .3); lv.use('mess', 'Q', 'e', .5); lv.use('mess', 'E', 's', .5)
    for z, side in (('stomach', 'w'), ('lung', 'n'), ('nerve', 'e')): lv.use(z, 'G', side, .5)
    lv.use('lung', 'Q', 's', .2); lv.use('nerve', 'Q', 'w', .5); lv.use('heart', 'Q', 'w', .5)
    lv.use('artery', 'L', 'e', .5)
    lv.paint('ribbed', 'b', 'n', (.3, .7)); lv.paint('lung', 'b', 'e', (.5,))
    lv.vents()

    F = lv.fill
    F('platform', '@@.12,.5 h c k $:Tram_sign_(grown_over) l:okafor_biomass + e')
    F('ribbed', 'q Q 2 h c k $:Rib_(ship_steel) l:moss_ribs + e')
    F('mess', 'h t t k $:Mess_tray_(half_eaten) $:Duty_roster_(last_day) l:cook_mess + e a')
    F('pantry', '$:Canned_peaches u &')
    F('stomach', 'q Q 2 h x C k <@.5,.5 $:Digested_hard_hat $:Gorgon_badge_(dissolving) l:okafor_stomach + * e a')
    F('pocket', '$:Swallowed_wedding_ring * o')
    F('lung', 'q Q 2 s c k $:Air_sac_(breathing) l:volkov_lung + e a')
    F('armory', 'q h K ?@.5,.5 >@.5,.3 $:Rifle_rack_(overgrown) l:pruitt_armory * e e a i')
    F('marrow', '$:Bone_lattice_sample u a')
    F('nerve', 'q Q 2 h s C $:Nerve_bundle_(humming) l:okafor_nerve + * e a')
    F('vestige', '$:Old_crew_patch % &')
    F('heart', '!@.5,.55 q Q 2 c C $:Valve_flap $:Pacemaker_(ship_issue) l:varga_heart + + * e e a a i')
    F('artery', 'q h c $:Arterial_wall_sample + e')
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'walls': {'f': 'fleshwall'},
    'zones': {'nerve': {'wall': 'veins'}, 'heart': {'wall': 'veins'}, 'artery': {'wall': 'veins'}, 'mess': {'wall': 'biotank'}},
    'floors': {'soil': 'fleshfloor'},
    'decor': {'t': 'polyp'},
}

DECK = {
    'deck': N, 'title': 'Gut Check', 'place': 'The Biomass Decks', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'The ship is becoming a body. You are inside it.',
    'intro': {
        'objective': 'Find the heart of the biomass and stop it.\nThe ganglia let it feel you coming.',
        'tips': tips('Swarmers come in dozens. Keep your back clear.',
                     'Swarmers come in numbers. Cutters and charges clear rooms.',
                     'Wall mouths bite anything that passes. Stay off the walls.'),
        'music': 'braam_5_5',
    },
    'outro': {'heading': 'DECK 10 OF 12 CLEARED', 'body': 'The heart has stopped. Moss is not who Buck thought. The artery runs down toward the shaft and the Choir.',
              'tease': 'Deck 11: Breach of Contract. The Cavity Shaft.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({'f': {'tex': 'rootwall'}, 'q': {'tex': 'crew'},
                        'G': usewall('rootdoor', 'ganglion', [1, .4, .8], '#ff6ad8', after='blood'),
                        'E': usewall('term', 'vending', [1, .5, .3], '#ff8c4a', after='term', after_use='vendingAgain')}),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'aorta', '5': 'heartDown'},
        'objects': objects({'q': {'enemy': 'swarmer', 'min': 0}, 'Q': {'enemy': 'wallmouth', 'min': 2}, '2': {'enemy': 'swarmer', 'min': 3},
                            '!': {'enemy': 'heart', 'min': 0}, '?': {'item': 'foreclosure'}, '>': {'item': 'keyY'}, 'j': {'item': 'snack'}}),
    },
    'locks': locks({
        'aorta': {'tex': 'stitchdoor', 'needs': {'flag': 'numb'}, 'denied': 'THE AORTA CLENCHES SHUT. IT CAN FEEL YOU.', 'map': '#ff6ad8'},
        'heartDown': {'tex': 'sporedoor', 'needs': {'flag': 'heartDown'}, 'denied': 'THE VALVE IS PUMPING. NOTHING GETS THROUGH.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'foreclosure': False, 'numb': False, 'heartSeen': False, 'heartDown': False, 'vending': False,
                        'snack': False, 'mossRevealed': False, 'arenaRed': False},
              'counters': {'ganglia': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_biomass', 5)), objective('Find a way through the biomass.', 7)]},
        r_floorplan('floorplan'),
        {'on': {'event': 'use', 'target': 'vending'}, 'do': [
            {'setTile': 'after'}, setf('vending'), {'sfx': 'clank'}, {'msg': 'THE MACHINE STILL WORKS. ONE CANDY BAR DROPS.'},
            {'drop': 'snack', 'cell': None}, later(1.4, say('vending', 3)), {'achieve': 'hb.snack_break'}]},
        {'on': {'event': 'use', 'target': 'vendingAgain'}, 'do': [{'msg': 'SOLD OUT.'}]},
        r_pickup('keyB', say('blue', 2), objective('The Swallowed Armory is off the Lung Gallery.')),
        r_pickup('foreclosure', say('cannon', 3), later(3.2, say('moss_cannon', 4)), {'autosave': 'events'}),
        r_pickup('keyY', say('yellow', 2), objective('Cut the three ganglia. The Nerve Junction is below the Lung Gallery.')),
        r_ambush('stomach', 'stomach', 3), r_ambush('lung', 'lung', 2.5), r_ambush('nerve', 'nerve', 2.5),
        r_counted_use('ganglion', 'ganglia', 3, 'numb',
                      each=[{'msg': 'GANGLION CUT: {ganglia} OF 3'}, {'sfx': 'splat'}],
                      done=[{'msg': 'THE WALLS GO SLACK. THE AORTA OPENS.'}, {'sfx': 'heart'}, {'shake': .5}, say('numb', 2.4),
                            later(2.6, say('moss_numb', 4)), objective('The aorta is open, off the Nerve Junction.'), {'ambush': 'numb', 'delay': 3},
                            {'autosave': 'events'}]),
        r_enter('heart', {'set': 'arenaRed', 'value': True}),
        *r_boss('heart', 'heartSeen', 'heartDown',
                sight=[{'msg': 'THE WHOLE ROOM BEATS. EVERY BEAT SAYS YOUR NAME.'}, later(2.5, say('boss_heart', 2.6)), objective('Stop the Heart.')],
                kill=[{'scene': 'heart_payoff'},   # the payoff scene says payoff_heart
                       setf('mossRevealed'),
                      *([later(.4, {'scene': 'moss_reveal'})] if ENGINE_113 else   # Dec 21: Moss tells him, in a scene of its own
                        [later(3, {'msg': 'MOSS: "Buck. I need to tell you something. I\'ve been part of this for weeks."'}),
                         later(6.5, {'msg': 'MOSS: "That\'s why the glass. I\'m more ship than me now. I\'m still me. For now."'}),
                         later(10, say('moss_reveal', 5)), later(15.5, say('reveal_reply', 3))]),
                      objective('The artery leads down to the shaft.')]),
        r_enter('artery', say('artery', 3), objective('Pull the valve lever to go down.'), {'ambush': 'artery', 'delay': 2},
                later(4, say('dispatch_memo', 6))),
        *r_exit(),
    ],
    'ambushes': {
        'stomach': {'zones': ['stomach'], 'spawns': ['swarmer', 'swarmer', 'swarmer', 'husk']},
        'lung': {'zones': ['lung'], 'spawns': ['swarmer', 'spitter', 'swarmer']},
        'nerve': {'zones': ['nerve'], 'spawns': ['swarmer', 'swarmer', 'lurker']},
        'numb': {'zones': ['nerve', 'lung'], 'spawns': ['swarmer', 'brute', 'swarmer', 'bloater']},
        'artery': {'zones': ['artery'], 'spawns': ['swarmer', 'swarmer', 'husk']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'numb'}, 'to': {'nearestUse': 'ganglion'}},
        {'until': {'flag': 'heartDown'}, 'to': {'enemy': 'heart'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        'heart_payoff': payoff(1.0, 'FLATLINED', 'payoff_heart'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.snack_break', name='Snack Break', points=5, hidden=True, desc='Use the vending machine in the Biomass Decks.',
             earned='Still in date, somehow.', rule=True, line=None),
        dict(id='hb.cardiac_arrest', name='Cardiac Arrest', points=10, desc='Stop the Heart.', earned='Flatlined.',
             on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'heart'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['GANGLION', '#ff6ad8'], ['FLOOR PLAN', '#5ff6ff']],
}
# a `drop` with no cell lands at the rule's own cell, which is a wall here: put it in front of the machine instead
_vx, _vy = next((x, y) for y, row in enumerate(lv.G) for x, ch in enumerate(row) if ch == 'E')
for r in DECK['rules']:
    if r['on'].get('target') == 'vending':
        for a in r['do']:
            if 'drop' in a: a['cell'] = [_vx, _vy - 1]

LINES = {
    'start': "The ship's alive. Great. More tenants.",
    'floorplan': "Gorgon's plan still shows a crew mess. It's a crew mess, all right.",
    'vending': "Gorgon missed one. Lunch is on them.",
    'blue': 'Blue card. Still works. Gross.',
    'cannon': "Foreclosure cannon. Now that's a closing argument.",
    'yellow': 'Yellow. Spine passage.',
    'numb': "It can't feel me now. Let's see how it likes that.",
    'boss_heart': "Your account is past due.",
    'payoff_heart': "Flatlined.",
    'reveal_reply': "You're still you, Moss. Stay on the radio.",
    'artery': "Down the artery. Down to the Choir.",
}
MOSS = {
    'moss_biomass': "This used to be the mess deck and the stores. The ship's growing a body down here, Buck. You're in it.",
    'moss_cannon': "Pruitt put that in the armory. He said it was for the day the ship tried to eat him.",
    'moss_numb': "It's numb. It can't feel you coming. The aorta's open.",
    'moss_reveal': "I'll open the way for you at the bottom of the shaft. After that, I don't think I'll be on the radio much longer.",
}
DISPATCH = {'dispatch_memo': "Agent Hammersmith. Biological growth aboard company property is a tenant improvement. Do not damage it further."}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH}

LOGS = [
    ('okafor_biomass', 'DR. N. OKAFOR',
     "It isn't an infection. It's a construction. The protein from the deep seam is building something out of the ship, the way a cell builds a body. We're not patients. We're materials."),
    ('moss_ribs', 'MOSS',
     "I walked these corridors every day for two years. Now they have ribs. I touched one. It was warm. It was me, a little. I think it was me."),
    ('cook_mess', 'COOK L. PETROSYAN',
     "Last day of service. I made the soup anyway. Nobody came. I left it on the stove. When I came back the stove was part of the wall, and the soup was gone."),
    ('okafor_stomach', 'DR. N. OKAFOR',
     "The hall digests anything metal or alive. It doesn't digest paper. Gorgon's badges come out the other end whole. Even the ship knows what isn't food."),
    ('volkov_lung', 'TECH S. VOLKOV',
     "The air scrubbers are lungs now. They breathe in on the hour. I timed it. When they breathe in, you can hear singing from below."),
    ('pruitt_armory', 'SGT. D. PRUITT',
     "Put the cannon in here and sealed it. When the ship comes for me, I want something with stopping power. Nobody gets repossessed on my watch."),
    ('okafor_nerve', 'DR. N. OKAFOR',
     "Three ganglia. They carry everything the Heart feels. Cut them and it's blind and deaf. I could do it. I'm not sure I want to. It's beautiful, and it's killing us."),
    ('varga_heart', 'CAPT. I. VARGA',
     "The Heart pumps something down the shaft. Not blood. Us. A little of everyone, every beat. I've stopped being afraid of it. That should frighten me more than it does."),
]

# Dec 21 (engine 1.13): Moss tells Buck the truth, voiced, in a scene by the Heart's body (scenes_dev.py)
SCENES_113 = ENGINE_113
if ENGINE_113:
    DECK['cutscenes']['moss_reveal'] = scenes_dev.moss_reveal()
    MOSS.update({'moss_reveal1': "Buck. I need to tell you something. I've been part of this for weeks.",
                 'moss_reveal2': "The leg was never a loader. It's the singing. I'm more ship than me now. I'm still me. For now."})
    SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}}
    ALL_LINES = {**LINES, **MOSS, **DISPATCH}
