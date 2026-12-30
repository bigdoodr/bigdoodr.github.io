"""Deck 11, Breach of Contract (The Cavity Shaft). Early playtest build (Part Three: rougher). Engine 1.8 vocabulary.

Progression: from the Shaft Foot, Varga's survey (the floor plan) is at her camp on the ledge; the blue card is in the
Bone Garden off the Bore Cavern; open the Echo Gallery for the yellow card; open the Choir Approach; strike the three
tuning stones (the Bore Cavern, the Echo Gallery, the Choir Approach) so the Seal answers; Moss opens the Seal from the
other side and her radio goes quiet; go through. No boss on this deck.

Stand-ins (DEV_DECKS.md): angels fight like husks; the tuning stones are use walls; Moss opening the Seal is text.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 11
CAVE, CHOIR = [.75, .7, .9], [.85, .75, 1.1]


def build_level():
    lv = Level(94, 60, seed=11)
    R = lv.room
    R('tent', "SHAW'S TENT", 0, 0, 6, 5, 'x', 5, AMBER, secret=True)
    R('shaftfoot', 'SHAFT FOOT', 1, 0, 16, 6, 'x', 5, CAVE)
    R('ledge', 'SHAFT LEDGE', 2, 0, 14, 7, 'x', 5, CAVE, dark=True)
    R('camp', "VARGA'S CAMP", 3, 0, 12, 8, 'x', 5, AMBER)
    R('bonegarden', 'BONE GARDEN', 0, 1, 14, 9, 'x', 5, [.9, .85, .75], dark=True)
    R('cavern', 'BORE CAVERN', 1, 1, 16, 10, 'x', 5, CAVE)
    R('echo', 'ECHO GALLERY', 2, 1, 14, 9, 'x', 5, CHOIR)
    R('approach', 'CHOIR APPROACH', 3, 1, 14, 9, 'x', 5, CHOIR)
    R('pocket', 'SURVEY POCKET', 4, 1, 6, 5, 'x', 5, AMBER, secret=True)
    R('fossils', 'FOSSIL BED', 2, 2, 6, 5, 'x', 5, CAVE, secret=True)
    R('sealroom', 'THE SEAL', 3, 2, 14, 9, 'x', 5, [1, .85, .6])
    R('beyond', 'BEYOND THE SEAL', 3, 3, 14, 6, 'x', 5, CHOIR)

    L = lv.link
    L('shaftfoot', 'ledge', 'D', name='LEDGE PATH'); L('ledge', 'camp', 'D', name='LEDGE PATH')
    L('shaftfoot', 'cavern', 'D', name='BORE HOLE'); L('bonegarden', 'cavern', 'D', at='a')
    L('cavern', 'echo', '1', name='SURVEY GATE')                     # blue
    L('echo', 'approach', '2', name='CHOIR GATE')                    # yellow
    L('approach', 'sealroom', 'D')
    L('sealroom', 'beyond', '4', name='THE SEAL')                    # Moss opens it
    L('shaftfoot', 'tent', 'X', at='b'); L('approach', 'pocket', 'X', at='b'); L('echo', 'fossils', 'X', at='b')

    lv.pillars('cavern', 'x', step=5, inset=3); lv.pillars('echo', 'x', step=4, inset=2); lv.pillars('bonegarden', 'x', step=4, inset=2)

    lv.use('camp', 'F', 'n', .5); lv.use('camp', 'Q', 'e', .5)
    for z, side in (('cavern', 's'), ('echo', 'n'), ('approach', 'e')): lv.use(z, 'S', side, .5)
    lv.use('cavern', 'Q', 'w', .3); lv.use('approach', 'Q', 'n', .3); lv.use('sealroom', 'Q', 'w', .5)
    lv.use('sealroom', 'G', 'e', .5)
    lv.use('beyond', 'L', 'e', .5)
    lv.vents()

    F = lv.fill
    F('shaftfoot', '@@.12,.5 h c k $:Drill_bit_fragment l:shaw_shaft + e')
    F('tent', '$:Shaw_service_pistol_(empty) & *')
    F('ledge', 'q Q 2 c k $:Climbing_rope_(cut) l:varga_ledge + e')
    F('camp', 'h t K $:Survey_tripod $:Varga_captain_cap l:varga_camp + * e a')
    F('bonegarden', 'q Q 2 h c k k <@.5,.5 $:Fossil_ribcage $:Miner_lamp_(still_lit) l:okonkwo_bones + e a')
    F('cavern', 'q Q 2 h C k $:Bore_wall_core $:Gorgon_survey_flag l:geologist_cavern + * e a')
    F('echo', 'q Q 2 c >@.5,.5 $:Echo_stone l:moss_echo + e a')
    F('fossils', '$:Fossil_(not_from_Ruin) u o')
    F('approach', 'q Q 2 h c C $:Choir_relief_carving l:varga_approach + + e a')
    F('pocket', '$:Survey_notebook_(Varga) % *')
    F('sealroom', 'q Q h c $:Gorgon_seal_plate $:Footprints_(going_in) l:sable_seal + * e a')
    F('beyond', 'q Q c $:Warm_stone l:unknown_beyond + e')
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'walls': {'x': 'cavitystone'},
    'zones': {'sealroom': {'wall': 'sealwall'}},
    'floors': {'soil': 'shaftstone'},
    'decor': {'K': 'standingstone', 't': 'standingstone'},
}

DECK = {
    'deck': N, 'title': 'Breach of Contract', 'place': 'The Cavity Shaft', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Down the drill shaft, into whatever was waiting under Ruin.',
    'intro': {
        'objective': 'Reach the Seal at the bottom of the shaft.\nMoss says she can open it.',
        'tips': tips('Angels are fast and they sing. Hit them while they sing.',
                     'Angels are fast. Their singing tells you where they are.',
                     'Angels come from every side. There is no boss here, only the climb down.'),
        'music': 'braam_5_5',
    },
    'outro': {'heading': 'DECK 11 OF 12 CLEARED', 'body': 'The Seal is open. The radio is quiet. Buck walks on alone, toward the singing.',
              'tease': 'Deck 12: Final Notice. The Choir.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({'x': {'tex': 'caverock'},
                        'S': usewall('hatchinjector', 'stone', [.8, .7, 1.2], '#c8a0ff', after='hatch'),
                        'G': usewall('gorgonseal', 'seal', [1, .85, .5], '#ffd27a', after='gorgonseal', after_use='sealAgain')}),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'seal'},
        'objects': objects({'q': {'enemy': 'angel', 'min': 0}, 'Q': {'enemy': 'angel', 'min': 2}, '2': {'enemy': 'angel', 'min': 3},
                            '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'seal': {'tex': 'gorgonseal', 'needs': {'flag': 'sealOpen'}, 'denied': 'THE SEAL. GORGON CONSOLIDATED. DO NOT BREACH.', 'map': '#ffd27a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'tuned': False, 'sealOpen': False, 'mossGone': False},
              'counters': {'stones': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_shaft', 5)), objective("Varga's camp is up on the ledge.", 7)]},
        r_floorplan('floorplan'),
        r_pickup('keyB', say('blue', 2), objective('The survey gate is in the Bore Cavern.')),
        r_pickup('keyY', say('yellow', 2), objective('The Choir Approach is past the Echo Gallery.')),
        r_ambush('ledge', 'ledge', 2), r_ambush('cavern', 'cavern', 3), r_ambush('echo', 'echo', 2.5), r_ambush('approach', 'approach', 3),
        r_enter('approach', later(1, say('moss_stones', 5))),
        r_counted_use('stone', 'stones', 3, 'tuned',
                      each=[{'msg': 'THE STONE RINGS. {stones} OF 3.'}, {'sfx': 'choir_faint'}],
                      done=[{'msg': 'ALL THREE STONES RING TOGETHER. SOMETHING ANSWERS FROM BEHIND THE SEAL.'}, {'sfx': 'choir_faint'},
                            say('tuned', 2.4), objective('Go to the Seal.'), {'autosave': 'events'}]),
        {'on': {'event': 'use', 'target': 'seal'}, 'do': [
            {'if': {'flag': 'tuned'}, 'then': [
                {'setTile': 'after'}, setf('sealOpen'),
                *([setf('mossGone'), {'scene': 'seal_open'}] if ENGINE_113 else   # Dec 21: Moss walks into the light (scenes_dev.py)
                  [{'sfx': 'hatch'}, {'shake': .7},
                   say('moss_seal', 5), later(5.4, say('moss_goodbye', 4)), later(9.6, {'sfx': 'static'}, setf('mossGone'), {'msg': 'RADIO: NO SIGNAL'}),
                   later(11, say('alone', 3))]),
                objective('Go through the Seal.'), {'ambush': 'seal', 'delay': 4}, {'autosave': 'events'}],
             'else': [{'msg': 'THE SEAL DOES NOT MOVE. THE STONES ARE SILENT.'}, say('seal_shut', 2.4)]}]},
        {'on': {'event': 'use', 'target': 'sealAgain'}, 'do': [{'msg': 'THE SEAL STANDS OPEN.'}]},
        r_enter('beyond', say('beyond', 3), objective('Pull the lever to go on.')),
        *r_exit(),
    ],
    'ambushes': {
        'ledge': {'zones': ['ledge'], 'spawns': ['angel', 'crawler']},
        'cavern': {'zones': ['cavern'], 'spawns': ['angel', 'angel', 'husk']},
        'echo': {'zones': ['echo'], 'spawns': ['angel', 'lurker', 'angel']},
        'approach': {'zones': ['approach'], 'spawns': ['angel', 'angel', 'angel']},
        'seal': {'zones': ['sealroom'], 'spawns': ['angel', 'angel', 'brute', 'angel']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'tuned'}, 'to': {'nearestUse': 'stone'}},
        {'until': {'flag': 'sealOpen'}, 'to': {'use': 'seal'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'par': 1500,
    'achievements': [paid_in_full(N)],
    'mapLegend': [['SAVE', '#ff4fd8'], ['TUNING STONE', '#c8a0ff'], ['THE SEAL', '#ffd27a'], ['SURVEY', '#5ff6ff']],
}

LINES = {
    'start': "Bottom of the shaft. Nobody's ever been billed this far down.",
    'floorplan': "Varga's survey. She mapped it all the way to the Seal.",
    'blue': "Blue card. Varga's survey gate.",
    'yellow': 'Yellow. The Choir Approach.',
    'tuned': "That's not an echo. That's an answer.",
    'seal_shut': "Not yet. The stones first.",
    'alone': "Moss? Moss. Okay. Just me, then.",
    'beyond': "Warm in here. Way too warm.",
}
MOSS = {
    'moss_shaft': "You're at the bottom. Varga camped on the ledge. Her survey will get you to the Seal.",
    'moss_stones': "The stones were here before Gorgon. Strike all three and the Seal will hear you. Then I'll do the rest.",
    'moss_seal': "I'm on the other side, Buck. I've been on the other side a while. I'm opening it now.",
    'moss_goodbye': "It's warm here. It's kind. Don't let it be kind to you. Goodbye, Buck.",
}
SPEAKERS = {k: 'moss' for k in MOSS}
ALL_LINES = {**LINES, **MOSS}

LOGS = [
    ('shaw_shaft', 'FIRST OFFICER K. SHAW',
     "Made it to the bottom. The captain's rope was cut, clean, from below. Something wanted her down here and didn't want her climbing back."),
    ('varga_ledge', 'CAPT. I. VARGA',
     "The angels don't attack if you hum along. I hummed all the way down the ledge. I'm not sure I'll be able to stop."),
    ('varga_camp', 'CAPT. I. VARGA',
     "Survey complete. The shaft opens on a cavity the size of a city. The drill found it. Gorgon's surveyors found it first, years ago. They put a seal on it and wrote it down as an asset."),
    ('okonkwo_bones', 'MINER J. OKONKWO',
     "The four from Tunnel 4. I found them in the garden. They're part of the garden now. They told me it doesn't hurt. They told me to stay."),
    ('geologist_cavern', 'GEOLOGIST H. BRANDT-LEE',
     "The bore cavern isn't rock. It's shell. We drilled through the shell of something. Gorgon knew. The survey flag here is twenty years old."),
    ('moss_echo', 'MOSS',
     "Buck, if you find this, it means I've gone through. The Echo Gallery repeats what you say, a little changed. I said my name and it said it back as a number."),
    ('varga_approach', 'CAPT. I. VARGA',
     "The carvings show a ship coming down. They show the crew going in. They show it every time. This has happened before. Gorgon has done this before."),
    ('sable_seal', 'CORWIN SABLE, GORGON LIAISON',
     "Survey note, filed twenty years ago, countersigned last month. Seal intact. Asset dormant. Recommend delivery of biomass to wake it. Projected return: considerable."),
    ('unknown_beyond', 'UNKNOWN',
     "(Many voices, very close, very kind.) Welcome. You have come so far to collect. We have been waiting to settle the account."),
]

# Dec 21 (engine 1.13): Moss opens the Seal and walks into the light (scenes_dev.py)
SCENES_113 = ENGINE_113
if ENGINE_113:
    _seal = next((x, y) for y, row in enumerate(lv.G) for x, c in enumerate(row) if c == '4')
    _panel = next((x, y) for y, row in enumerate(lv.G) for x, c in enumerate(row) if c == 'G')
    DECK['cutscenes'] = {**DECK.get('cutscenes', {}), 'seal_open': scenes_dev.seal_open(_panel, _seal, lv.rect['beyond'])}
