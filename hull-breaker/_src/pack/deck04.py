"""Deck 04's rules, written as pack data (Bedside Manner, Medical and Research). The finale of Part 1.

Design: the project doc "Deck 04 — Bedside Manner: design" (approved by Casey, Dec 5, 2026).
Engine 1.8 vocabulary on top of 1.7 (to be added to FORMAT.md with the engine work):
  - a lock may carry `saw: true`: the doorway is sewn shut with sinew, and only the Groovy cuts it. The engine
    opens it when the Groovy saws it (and fires `doorUnlock`); `needs` says what the validator may assume.
  - the `pickup` event for an audio log carries the field `log` (its id), so a rule can react to one log.
  - `carryIn`: campaign story flags copied into deck flags when the deck starts (Okafor's samples from Deck 03).
    They are false when the deck starts from a code that lacks them; nothing on the route may depend on them.
  - an enemy type with `carries: item` drops that item when it dies (the Orderly and the Research Wing card).
  - the `drop` action puts an item on the floor at a cell (the decon hatch passing supplies out).
  - cut scene steps may carry `if` (any rule condition): the step runs only when it holds.
  - cut scene step `tile: [x, y, tex]` swaps one wall's texture (Okafor's poses behind the glass, the hatch).
  - `outro.movie`: a cut scene that plays after DEPART is confirmed and before the deck-clear screen (Part 1's finale).
  - new cut scene shots: `tramcar`, `spine`, `ruinfall`, `endcard`; new Buck poses `sit` and `sign`.
  - lines may carry the speakers `okafor_live` (bf_emma through the intercom filter) and `okafor` (recorder filter, as in Deck 03).
  - new hints `groovy` and `stitcher`; new stats `grooveKills` and `stitchersDisarmed`; the `kill` event's cause may be `groovy`.

Progression: hear Adeyemi's two halves of the pharmacy code (Ward 1 and Ward 2, any order), open the Pharmacy and
go through its back door into Pathology for the Groovy, saw through the stitched door into Imaging, take the Research
Wing card off the Orderly, beat the Head of Surgery in the main theater, open the Research Wing with the card, meet
Okafor at her glass (the Inhibitor), then take the service shutter back through Ward 2 and Triage to the down line.
"""

import math
PI = math.pi

SAMPLES = ['sampleTissue', 'samplePod', 'sampleHeartwood']
INTERCOM = (3, 65)      # Okafor's intercom, in the middle of her glass (level/deck04/build_level.py)
HATCH = (4, 67)         # the floor cell in front of the decon hatch, where her supplies land

DECK = {
    'deck': 4,
    'title': 'Bedside Manner',
    'place': 'Medical and Research',
    'ship': 'BRIMSTONE MAIDEN',
    'intro': {
        'objective': 'Find Dr. Okafor.\nShe is sealed in her lab at the far end of the Research Wing.',
        'tips': [
            'Stitchers sew loose limbs back on. Cut off both needle arms and they can\'t.',
            'Stitchers sew loose limbs back on. Cut off both needle arms and they can\'t.',
            'Take a stitcher\'s needle arms first. Stomp loose limbs so nothing can reuse them.',
            'Take a stitcher\'s needle arms first. Saves only happen at save stations.',
            'Take a stitcher\'s needle arms first. No saves on this deck: dying starts it over.',
        ],
        'music': 'braam_2_5',
    },
    'outro': {
        'heading': 'DECK 04 OF 12 CLEARED',
        'body': 'Part One is closed. Buck carries a cure that isn\'t ready, down a ship that isn\'t finished with him. Eight decks to go.',
        'tease': 'Deck 05: Cold Storage. Cryo Vaults.',
        'music': 'braam_4',
        'line': 'core:deck_clear',
        'movie': 'finale',                       # engine 1.8: Part 1's closing movie, after DEPART and before this card
    },

    'legend': {
        'floor': '.',
        'walls': {
            '#': {'tex': 'hull'}, '=': {'tex': 'hull2'}, 'h': {'tex': 'haz'}, 'b': {'tex': 'blood'},
            's': {'tex': 'scrawl'}, 'v': {'tex': 'vent', 'role': 'vent'}, 'p': {'tex': 'pipe'}, 'T': {'tex': 'tram'},
            'w': {'tex': 'win', 'map': '#3a5a7a'}, 'W': {'tex': 'winmoon', 'map': '#3a5a7a'},
            'c': {'tex': 'clinic'}, 'x': {'tex': 'lightbox', 'light': [.5, .7, 1]}, 'g': {'tex': 'labglass'},
            'm': {'tex': 'morguedrawers'},
            'O': {'tex': 'okaforglass', 'light': [.6, 1, .85], 'map': '#78ffc8'},
            'F': {'tex': 'floorplan', 'use': 'floorplan', 'light': [.35, .95, 1], 'map': '#5ff6ff'},
            'Q': {'tex': 'save', 'role': 'save', 'light': [1, .3, .85], 'map': '#ff4fd8'},
            'K': {'tex': 'keypad', 'use': 'keypad', 'light': [1, .8, .2], 'map': '#ffd23a',
                  'after': {'tex': 'keypadon', 'map': '#40ff80', 'use': 'keypadDone'}},
            'I': {'tex': 'labintercom', 'use': 'intercom', 'light': [.6, 1, .85], 'map': '#ffffff',
                  'after': {'tex': 'labintercomoff', 'map': '#78ffc8', 'use': 'intercomAgain'}},
            'L': {'tex': 'lever', 'use': 'breakGlass', 'light': [1, .6, .2], 'map': '#ffb627',
                  'after': {'tex': 'leveron', 'map': '#ffb627', 'use': 'lever'}},
        },
        'doors': {'D': 'none', 'X': 'secret', '5': 'stitched', '6': 'pharmacy', '7': 'research', '8': 'downLine', '9': 'shutter'},
        'objects': {
            '@': {'start': True},
            'h': {'enemy': 'husk', 'min': 0}, 'c': {'enemy': 'crawler', 'min': 0}, 's': {'enemy': 'spitter', 'min': 0},
            'x': {'enemy': 'bloater', 'min': 0}, 'z': {'enemy': 'brute', 'min': 0}, 'd': {'enemy': 'husk', 'min': 0, 'dormant': True},
            'r': {'enemy': 'lurker', 'min': 0}, 'y': {'enemy': 'sleeper', 'min': 0}, 'n': {'enemy': 'stitcher', 'min': 0},
            'w': {'enemy': 'orderly', 'min': 0}, 'B': {'enemy': 'headofsurgery', 'min': 0},
            'H': {'enemy': 'husk', 'min': 2}, 'C': {'enemy': 'crawler', 'min': 2}, 'S': {'enemy': 'spitter', 'min': 2},
            'X': {'enemy': 'bloater', 'min': 2}, 'Z': {'enemy': 'brute', 'min': 2}, 'D': {'enemy': 'husk', 'min': 2, 'dormant': True},
            'R': {'enemy': 'lurker', 'min': 2}, 'Y': {'enemy': 'sleeper', 'min': 2}, 'N': {'enemy': 'stitcher', 'min': 2},
            '6': {'enemy': 'husk', 'min': 3}, '7': {'enemy': 'crawler', 'min': 3}, '8': {'enemy': 'spitter', 'min': 3},
            '9': {'enemy': 'bloater', 'min': 3}, '5': {'enemy': 'brute', 'min': 3}, '4': {'enemy': 'lurker', 'min': 3},
            '3': {'enemy': 'sleeper', 'min': 3}, '1': {'enemy': 'stitcher', 'min': 3},
            '+': {'item': 'stim'}, '*': {'item': 'stimbig'}, 'u': {'item': 'medmax'}, 'a': {'item': 'cells'}, 'e': {'item': 'shells'},
            'i': {'item': 'rivets'}, 'o': {'item': 'bombs'}, 'f': {'item': 'fuel'}, 'm': {'item': 'mix'}, '&': {'item': 'armor'},
            'V': {'item': 'groovy'}, 'j': {'item': 'book'}, 'l': {'item': 'log'}, '$': {'item': 'asset'},
            'K': {'decor': 'crate', 'solid': True, 'r': .38}, 't': {'decor': 'table', 'solid': True, 'r': .42},
            'k': {'decor': 'corpse'}, 'p': {'decor': 'pile'}, 'b': {'decor': 'gurney', 'solid': True, 'r': .4},
            'A': {'decor': 'autopsytable', 'solid': True, 'r': .45}, 'M': {'decor': 'scanner', 'solid': True, 'r': .5},
        },
    },

    'locks': {
        'none': {'tex': 'door'},
        'secret': {'secret': True},
        # engine 1.8: sinew sewn across the doorway. Only the Groovy cuts it.
        'stitched': {'tex': 'stitchdoor', 'saw': True, 'needs': {'flag': 'groovy'}, 'denied': 'SEWN SHUT. YOU NEED SOMETHING WITH TEETH.', 'map': '#d04060'},
        'pharmacy': {'tex': 'pharmdoor', 'needs': {'flag': 'pharmacyOpen'}, 'denied': 'PHARMACY. ACCESS CODE REQUIRED AT THE KEYPAD.', 'map': '#ffd23a'},
        'research': {'tex': 'researchdoor', 'needs': {'all': [{'flag': 'card'}, {'flag': 'bossDown'}]}, 'denied': 'RESEARCH WING. CARD ACCESS ONLY. NO ENTRY DURING SURGERY.', 'map': '#3a8cff'},
        'downLine': {'tex': 'pwr', 'needs': {'flag': 'metOkafor'}, 'denied': 'DOWN LINE. HOLD FOR CLEARANCE.', 'map': '#ff8c1a'},
        'shutter': {'tex': 'shutter', 'needs': {'flag': 'metOkafor'}, 'denied': 'SERVICE SHUTTER. LOCKED FROM THE RESEARCH WING.', 'map': '#ff8c1a'},
    },
    'keys': {},

    'state': {'flags': {'floorplan': False, 'codeA': False, 'codeB': False, 'pharmacyOpen': False, 'groovy': False, 'card': False,
                        'bossSeen': False, 'bossDown': False, 'metOkafor': False, 'inhibitor': False, 'firstStim': False,
                        'book': False, 'sampleTissue': False, 'samplePod': False, 'sampleHeartwood': False},
              'counters': {'samples': 0}},
    # engine 1.8: Okafor's samples come in from the campaign (Deck 03's `carry`); the Inhibitor goes out to it.
    'carryIn': SAMPLES,
    'carry': ['inhibitor'],
    'carryCounts': False,

    # Gorgon's copy: the whole Research Wing and Okafor's lab are a storage block, and the service corridor isn't there.
    'schematic': {
        'hide': [[3, 59, 39, 75], [19, 45, 23, 59]],
        'add': [[18, 62, 30, 70]],
        'labels': [[24, 66, 'STORAGE // NO ACCESS']],
    },

    'rules': [
        {'on': {'event': 'start'}, 'do': [
            {'say': 'start', 'sub': 3},
            {'after': 3.4, 'do': [{'say': 'moss_arrive', 'sub': 5}]},
            {'objective': 'Get into the hospital. The Pharmacy is south of the lobby.', 'show': 7},
            # Okafor's samples, carried down from Deck 03 (engine 1.8 carryIn)
            {'if': {'flag': 'sampleTissue'}, 'then': [{'add': 'samples', 'value': 1}]},
            {'if': {'flag': 'samplePod'}, 'then': [{'add': 'samples', 'value': 1}]},
            {'if': {'flag': 'sampleHeartwood'}, 'then': [{'add': 'samples', 'value': 1}]},
        ]},
        {'on': {'event': 'use', 'target': 'floorplan'}, 'do': [
            {'if': {'flag': 'floorplan'}, 'then': [{'msg': 'FLOOR PLAN ALREADY DOWNLOADED'}], 'else': [
                {'set': 'floorplan', 'value': True}, {'floorplan': True}, {'sfx': 'pickup'}, {'msg': 'FLOOR PLAN DOWNLOADED'},
                {'say': 'floorplan', 'sub': 3.4}]}]},
        {'on': {'event': 'enterZone', 'zone': 'lobby'}, 'once': True, 'do': [{'ambush': 'lobby', 'delay': 5}]},
        {'on': {'event': 'enterZone', 'zone': 'triage'}, 'once': True, 'do': [{'ambush': 'triage', 'delay': 3}]},
        {'on': {'event': 'enterZone', 'zone': 'ward2'}, 'once': True, 'do': [{'ambush': 'ward2', 'delay': 4}]},

        # The pharmacy code: Adeyemi left half in each ward (engine 1.8: the log pickup carries its id).
        {'on': {'event': 'pickup', 'item': 'log'}, 'if': {'field': 'log', 'eq': 'adeyemi_ward1'}, 'do': [
            {'set': 'codeA', 'value': True}, {'msg': 'PHARMACY CODE: 4 1 _ _'},
            {'if': {'flag': 'codeB'}, 'then': [{'objective': 'You have the whole code. The Pharmacy keypad is south of the lobby.'}],
             'else': [{'objective': 'Adeyemi left the other half of the code in Ward 2.'}]}]},
        {'on': {'event': 'pickup', 'item': 'log'}, 'if': {'field': 'log', 'eq': 'adeyemi_ward2'}, 'do': [
            {'set': 'codeB', 'value': True}, {'msg': 'PHARMACY CODE: _ _ 2 0'},
            {'if': {'flag': 'codeA'}, 'then': [{'objective': 'You have the whole code. The Pharmacy keypad is south of the lobby.'}],
             'else': [{'objective': 'Adeyemi left the other half of the code in Ward 1.'}]}]},
        {'on': {'event': 'use', 'target': 'keypad'}, 'do': [
            {'if': {'all': [{'flag': 'codeA'}, {'flag': 'codeB'}]}, 'then': [
                {'setTile': 'after'}, {'set': 'pharmacyOpen', 'value': True}, {'sfx': 'key'}, {'msg': 'CODE 4120 ACCEPTED'},
                {'say': 'pharmacy_open', 'sub': 2}, {'objective': 'Through the Pharmacy. Its back door leads to Pathology.'},
                {'ambush': 'pharmacy', 'delay': 4}, {'autosave': 'events'}],
             'else': [
                {'msg': 'ACCESS CODE REQUIRED'},
                {'if': {'any': [{'flag': 'codeA'}, {'flag': 'codeB'}]}, 'then': [{'msg': 'YOU HAVE HALF OF IT.'}],
                 'else': [{'say': 'pharmacy_nocode', 'sub': 3.4}, {'after': 3.6, 'do': [{'say': 'moss_code', 'sub': 3.6}]}]},
                {'objective': 'Find the pharmacy code. The ward nurses kept it: try Ward 1 and Ward 2, off Triage.'}]}]},
        {'on': {'event': 'use', 'target': 'keypadDone'}, 'do': [{'msg': 'PHARMACY OPEN'}]},

        # The Groovy.
        {'on': {'event': 'pickup', 'item': 'groovy'}, 'do': [
            {'set': 'groovy', 'value': True}, {'hint': 'groovy'},
            {'objective': 'Cut through the stitched door on the east side of Pathology, into Imaging.'},
            {'ambush': 'pathology', 'delay': 2.5}, {'autosave': 'events'}]},
        {'on': {'event': 'doorDenied', 'lock': 'stitched'}, 'once': True, 'do': [{'say': 'moss_stitched', 'sub': 3.4}]},
        {'on': {'event': 'doorUnlock', 'lock': 'stitched'}, 'once': True, 'do': [{'say': 'stitch_door', 'sub': 1.8}]},
        {'on': {'event': 'enterZone', 'zone': 'imaging'}, 'once': True, 'do': [
            {'objective': 'The Research Wing needs a card. An orderly in Imaging is wearing one.'},
            {'after': 1.5, 'do': [{'say': 'moss_card', 'sub': 3.4}]}, {'ambush': 'imaging', 'delay': 6}]},

        # The Orderly carries the Research Wing card (engine 1.8 `carries`; it drops when it dies).
        {'on': {'event': 'pickup', 'item': 'card'}, 'do': [
            {'set': 'card', 'value': True}, {'say': 'card', 'sub': 2.2},
            {'objective': 'The Research Wing is through the main Operating Theater, south of the Scrub Hall.'}, {'autosave': 'events'}]},
        {'on': {'event': 'enterZone', 'zone': 'scrub'}, 'once': True, 'do': [{'ambush': 'scrub', 'delay': 3}]},

        # The Head of Surgery.
        {'on': {'event': 'bossSight'}, 'if': {'field': 'enemy', 'eq': 'headofsurgery'}, 'do': [{'if': {'not': {'flag': 'bossSeen'}}, 'then': [
            {'set': 'bossSeen', 'value': True}, {'say': 'boss_surgery', 'sub': 2.4}, {'music': 1},
            {'objective': 'Cut off her grafted arms. Don\'t let the stitchers sew them back on.'},
            {'after': 3, 'do': [{'msg': 'SHRED OR STOMP A FALLEN ARM BEFORE A STITCHER REACHES IT.'}]}]}]},
        {'on': {'event': 'bossPhase'}, 'if': {'field': 'enemy', 'eq': 'headofsurgery'}, 'do': [
            {'if': {'field': 'part', 'eq': 'heart'}, 'then': [
                {'set': 'lightsOut', 'value': True}, {'msg': 'THE LAMP FOLLOWS YOU. HER HEART IS OPEN.'}, {'autosave': 'events'}]}]},
        {'on': {'event': 'kill'}, 'if': {'field': 'enemy', 'eq': 'headofsurgery'}, 'do': [
            {'set': 'bossDown', 'value': True}, {'set': 'lightsOut', 'value': False}, {'set': 'arenaRed', 'value': False},
            {'music': .3}, {'scene': 'surgery_payoff'},
            {'after': 1, 'do': [{'say': 'moss_bossdown', 'sub': 3.6}]},
            {'objective': 'The Research Wing door is on the theater\'s west wall.'}, {'autosave': 'events'}]},
        {'on': {'event': 'doorDenied', 'lock': 'research'}, 'if': {'not': {'flag': 'card'}}, 'once': True, 'do': [{'say': 'moss_research', 'sub': 3}]},
        {'on': {'event': 'enterZone', 'zone': 'research'}, 'once': True, 'do': [
            {'objective': "Okafor's lab is at the west end of the Research Wing."}, {'ambush': 'research', 'delay': 3}]},

        # Okafor, through the glass (engine 1.8: the meeting is a cut scene whose sample lines depend on what Buck carried).
        {'on': {'event': 'use', 'target': 'intercom'}, 'do': [
            {'setTile': 'after'}, {'scene': 'okafor_meet'},
            {'set': 'metOkafor', 'value': True}, {'set': 'inhibitor', 'value': True},
            {'msg': 'THE INHIBITOR: ONE DOSE. NOT READY.'},
            # what she passes back out through the hatch (none of it counts toward 100%)
            {'if': {'counter': 'samples', 'gte': 1}, 'then': [{'drop': 'stim', 'cell': list(HATCH)}]},
            {'if': {'counter': 'samples', 'gte': 2}, 'then': [{'drop': 'stim', 'cell': list(HATCH)}]},
            {'if': {'counter': 'samples', 'gte': 3}, 'then': [
                {'drop': 'stimbig', 'cell': list(HATCH)}, {'drop': 'armor', 'cell': list(HATCH)}, {'achieve': 'hb.second_opinion'}]},
            {'after': .6, 'do': [{'say': 'moss_okafor', 'sub': 3}]},
            {'after': 4, 'do': [{'say': 'moss_shutter', 'sub': 3.4}]},
            {'objective': 'Take the service shutter north of the Research Wing back to the tram.'},
            {'autosave': 'events'}]},
        {'on': {'event': 'use', 'target': 'intercomAgain'}, 'do': [{'say': 'okafor_again', 'sub': 3}]},

        # The way back: the service shutter, Ward 2, Triage, the lobby.
        {'on': {'event': 'enterZone', 'zone': 'triage'}, 'if': {'flag': 'metOkafor'}, 'do': [{'ambush': 'return_triage', 'delay': 2}]},
        {'on': {'event': 'enterZone', 'zone': 'lobby'}, 'if': {'flag': 'metOkafor'}, 'do': [{'ambush': 'return_lobby', 'delay': 2.5}]},
        {'on': {'event': 'doorDenied', 'lock': 'downLine'}, 'once': True, 'do': [{'say': 'moss_notyet', 'sub': 2.6}]},
        {'on': {'event': 'enterZone', 'zone': 'downline'}, 'do': [
            {'say': 'moss_downline', 'sub': 3},
            {'objective': 'Break the glass and pull the departure lever.'},
            {'ambush': 'downline', 'delay': 2}]},

        # Re-Agent stims: Buck's line on the first one.
        {'on': {'event': 'pickup', 'item': 'stim'}, 'if': {'not': {'flag': 'firstStim'}}, 'do': [{'set': 'firstStim', 'value': True}, {'say': 'stim', 'sub': 2.8}]},
        {'on': {'event': 'pickup', 'item': 'stimbig'}, 'if': {'not': {'flag': 'firstStim'}}, 'do': [{'set': 'firstStim', 'value': True}, {'say': 'stim', 'sub': 2.8}]},

        # Homage: the book in the case (records vault secret). Buck won't read it aloud.
        {'on': {'event': 'pickup', 'item': 'book'}, 'do': [
            {'set': 'book', 'value': True}, {'msg': 'A BOOK IN A GLASS CASE. THE LABEL SAYS DO NOT READ ALOUD.'},
            {'say': 'book1', 'sub': 3.4}, {'after': 3.8, 'do': [{'say': 'book2', 'sub': 3.2}]}, {'achieve': 'hb.overdue'}]},

        # Leaving the deck.
        {'on': {'event': 'use', 'target': 'breakGlass'}, 'do': [
            {'setTile': 'after'}, {'sfx': 'glass'}, {'shake': .25}, {'msg': 'GLASS BROKEN'},
        ]},
        {'on': {'event': 'use', 'target': 'lever'}, 'do': [{'sfx': 'breaker'}, {'depart': True}]},
    ],

    'ambushes': {
        'lobby': {'zones': ['lobby'], 'spawns': ['husk', 'crawler', 'husk']},
        'triage': {'zones': ['triage'], 'spawns': ['stitcher', 'husk', 'crawler']},
        'ward2': {'zones': ['ward2'], 'spawns': ['sleeper', 'husk', 'crawler']},
        'pharmacy': {'zones': ['pharmacy', 'lobby'], 'spawns': ['stitcher', 'husk', 'husk', 'crawler']},
        'pathology': {'zones': ['pathology'], 'spawns': ['stitcher', 'stitcher', 'husk', 'husk', 'crawler', 'spitter']},
        'imaging': {'zones': ['imaging'], 'spawns': ['stitcher', 'husk', 'crawler', 'crawler', 'bloater']},
        'scrub': {'zones': ['scrub'], 'spawns': ['stitcher', 'husk', 'spitter']},
        'research': {'zones': ['research'], 'spawns': ['stitcher', 'husk', 'crawler', 'spitter']},
        'return_triage': {'zones': ['triage', 'ward2'], 'spawns': ['stitcher', 'stitcher', 'husk', 'husk', 'crawler', 'spitter', 'bloater']},
        'return_lobby': {'zones': ['lobby'], 'spawns': ['stitcher', 'husk', 'husk', 'crawler', 'brute']},
        'downline': {'zones': ['downline'], 'spawns': ['husk', 'stitcher', 'crawler', 'spitter']},
    },

    'guide': [
        {'until': {'all': [{'flag': 'codeA'}, {'flag': 'codeB'}]}, 'to': {'nearestLog': ['adeyemi_ward1', 'adeyemi_ward2']}},
        {'until': {'flag': 'pharmacyOpen'}, 'to': {'use': 'keypad'}},
        {'until': {'flag': 'groovy'}, 'to': {'item': 'groovy'}},
        {'until': {'flag': 'card'}, 'to': {'enemy': 'orderly'}},
        {'until': {'flag': 'bossDown'}, 'to': {'cell': [51, 68]}},
        {'until': {'flag': 'metOkafor'}, 'to': {'use': 'intercom'}},
        {'to': {'use': 'breakGlass'}},
    ],

    'par': 1800,   # 30:00, a placeholder until Casey's own runs (Deck 03 was set the same way)

    'achievements': [
        dict(id='hb.paid_in_full.04', name='Paid in Full: Deck 04', points=10,
             desc='Reach 100% on Deck 04.', earned='Deck 04 settled in full.',
             on=dict(event='deckClear'), cond={'all': [{'field': 'deck', 'eq': 4}, {'field': 'percent', 'gte': 100}]}, line=None),
        dict(id='hb.malpractice', name='Malpractice', points=10,
             desc='Beat the Head of Surgery.', earned='The Head of Surgery, discharged.',
             on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'headofsurgery'}, line='ach_malpractice'),
        dict(id='hb.hands_on_approach', name='Hands-On Approach', points=10,
             desc='Kill 25 enemies with the Groovy.', earned='Twenty-five, by hand.',
             progress=dict(stat='grooveKills', target=25), line='ach_hands_on'),
        dict(id='hb.second_opinion', name='Second Opinion', points=10,
             desc="Deliver all three of Okafor's samples.", earned='Samples delivered. The doctor will see you now.',
             rule=True, line='ach_second_opinion'),
        dict(id='hb.loose_threads', name='Loose Threads', points=5,
             desc='Take both needle arms off 10 stitchers before they finish a stitch.', earned='Ten stitchers, out of work.',
             progress=dict(stat='stitchersDisarmed', target=10), line='ach_loose_threads'),
        dict(id='hb.overdue', name='Overdue', points=5, hidden=True,
             desc='Find the book in the records vault.', earned='Checked out. Never returned.', rule=True, line='ach_overdue'),
    ],

    'mapLegend': [['SAVE', '#ff4fd8'], ['STITCHED', '#d04060'], ['PHARMACY', '#ffd23a'], ['RESEARCH', '#3a8cff'],
                  ['SHUTTER', '#ff8c1a'], ['OKAFOR', '#78ffc8'], ['FLOOR PLAN', '#5ff6ff']],
}

# ---------------- lines ----------------
LINES = {   # BUCK-VOICE, drafts from the approved design (Dec 5)
    'start': "Bedside manner. Let's see if they take my insurance.",
    'floorplan': 'Storage. Sure. Gorgon keeps a whole lab in storage.',
    'pharmacy_nocode': 'Need the code. Somebody wrote it down. Somebody always does.',
    'pharmacy_open': 'Prescription filled.',
    'stim': "Glows green. That's either medicine or a lawsuit.",
    'stitch_door': 'Elective surgery.',
    'card': 'Thanks for holding my place.',
    'boss_surgery': "I'd like a second opinion.",
    'payoff_surgery': 'Discharged.',
    'book1': 'Says do not read aloud. First sensible paperwork on this ship.',
    'book2': 'Lorem... ipsum... something. Close enough.',
    # the Okafor scene
    'buck_name': 'Buck Hammersmith. Gorgon Repossession.',
    'buck_come': 'Come with me.',
    'buck_leave': 'Account stays open, Doc.',
    # the finale movie
    'buck_final1': "Ship's repossessed.",
    'buck_final2': 'Still a few rooms to check.',
}
MOSS = {    # af_bella, radio filter
    'moss_arrive': "Medical's been sealed since the lockdown. If Okafor's alive, she's at the far end, past the Research Wing.",
    'moss_code': 'Pharmacy runs on a code. The nurses always kept it written down somewhere.',
    'moss_stitched': "Somebody sewed that door shut. You'll need something with teeth.",
    'moss_card': 'Research Wing is card-locked. Imaging staff carried those.',
    'moss_bossdown': 'Surgery is clear. The Research Wing is through the back of the theater.',
    'moss_research': "That's the Research Wing. You'll need a card.",
    'moss_okafor': 'Gorgon built her a cage and called it a lab.',
    'moss_shutter': "Service shutter's open now. It's the fast way back to the tram.",
    'moss_notyet': 'Not yet. You came down here for the doctor.',
    'moss_downline': "Down-line platform. Cryo's the next stop.",
    'moss_final1': "Next stop's cryo. Two thousand eight hundred people asleep down there.",
    'moss_final2': "Hope they're still asleep.",
    'moss_mostly': 'Mostly?',
}
OKAFOR = {  # bf_emma; live through the intercom filter (okafor_live), not the recorder filter
    'okafor_hello': 'You restarted the tram. Stay on that side of the glass.',
    'okafor_gorgon': 'Gorgon. Of course they sent someone.',
    'okafor_specs': ("Gorgon sent the specs for this lab before we reached Ruin. Containment for live tissue. A surgical suite with "
                     "restraint points. They knew what we would find, and they built me a room to keep it in."),
    'okafor_choir': ("Every patient said it before they turned. They hear singing. Near the end they stop calling it singing. "
                     "They call it the Choir, and they say it's glad we came."),
    'okafor_hatch': "There's a hatch in the wall, to your left. Go to it. I can't hand you anything through the glass.",   # Dec 30
    'okafor_samples0': "You didn't bring the case. It doesn't matter now. I worked with what I had.",
    'okafor_samples1': "You brought some of it. It's more than I had. Put the case in the hatch.",
    'okafor_samples3': "All three. The heartwood. That's what the roots were feeding on. It tells me the Inhibitor works the way I hoped.",
    'okafor_inhibitor': ("It stops tissue from hearing the song, and tissue that can't hear it dies. In a dish. I don't know what it "
                         "does to anything bigger. It isn't ready. If you find whatever is singing, put it there."),
    'okafor_stay': "I've had my hands in this since the first patient. I can't promise you I'm clean, and I won't carry it onto the tram to find out.",
    'okafor_again': 'Go. And keep that injector cold.',
    'okafor_final': "Hammersmith. When you find whatever is singing, don't listen to it. Everyone who listened went to it.",
}
DISPATCH = {    # bf_alice, clean
    'dispatch_final': ("Agent Hammersmith. The client notes your contact with medical personnel, and your possession of an "
                       "unregistered biological asset. Do not administer it. Retain it intact for collection. Commission revised."),
}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'okafor_live' for k in OKAFOR}, **{k: 'dispatch' for k in DISPATCH}}

# Core lines (BUCK-VOICE): the Groovy pickup, the first stitch, achievement reactions.
CORE_LINES = {
    'get_groovy': "Now that's what I call a hands-on approach.",
    'stitcher_stitch': "Somebody's billing for that procedure.",
    'ach_malpractice': "Malpractice suit's in the mail.",
    'ach_hands_on': 'Saw that coming.',
    'ach_second_opinion': "Doctor's orders.",
    'ach_loose_threads': 'Snip snip.',
    'ach_overdue': "Late fee's on Gorgon.",
}

LOG_ORDER = ['adeyemi_triage', 'sable_reclass', 'reyes_start', 'adeyemi_ward1', 'adeyemi_ward2', 'reyes_sewing', 'okafor_autopsy',
             'brandt_drawers', 'brandt_orderlies', 'whitcombe_reattach', 'whitcombe_last', 'okafor_specs', 'okafor_choir']
VOLUNTEER_LOGS = ['reyes_start', 'reyes_sewing', 'brandt_drawers', 'brandt_orderlies']

# ---------------- cut scenes ----------------
# Okafor through the glass: map coordinates (no anchor). Buck stands in front of the intercom (3, 65), facing west.
# Her poses are texture swaps on the glass cell beside the intercom (engine 1.8 `tile`); the hatch is the cell below.
_ok = lambda t, tex: {'t': t, 'tile': [3, 64, tex]}
OKAFOR_MEET = {
    'duration': 66.0,
    'cam': [
        {'t': 0.0, 'x': 9.5, 'y': 66.2, 'ang': PI + .12, 'cut': True},           # over Buck's shoulder as he walks up
        {'t': 3.0, 'x': 7.6, 'y': 66.0, 'ang': PI + .08},
        {'t': 3.1, 'x': 5.0, 'y': 64.4, 'ang': PI, 'cut': True},                 # close on the glass: Okafor
        {'t': 15.0, 'x': 5.0, 'y': 64.4, 'ang': PI},
        {'t': 15.1, 'x': 6.2, 'y': 63.0, 'ang': PI - .55, 'cut': True},          # the two of them, side on
        {'t': 31.0, 'x': 6.0, 'y': 63.1, 'ang': PI - .5},
        {'t': 31.1, 'x': 6.6, 'y': 66.3, 'ang': PI - .22, 'cut': True},          # the hatch: the case goes in, the injector comes out
        {'t': 47.0, 'x': 6.4, 'y': 66.3, 'ang': PI - .2},
        {'t': 47.1, 'x': 5.0, 'y': 64.4, 'ang': PI, 'cut': True},                # on her again: she stays
        {'t': 58.0, 'x': 5.1, 'y': 64.5, 'ang': PI},
        {'t': 58.1, 'x': 8.5, 'y': 65.5, 'ang': PI, 'cut': True},                # wide: Buck turns away
        {'t': 66.0, 'x': 8.6, 'y': 65.5, 'ang': PI},
    ],
    'buck': [
        {'t': 0.0, 'x': 7.0, 'y': 65.5, 'view': 'back', 'pose': 'idle'},
        {'t': 1.6, 'x': 7.0, 'y': 65.5, 'view': 'back', 'pose': 'walk'},       # Dec 6: a walking pace (he crept before)
        {'t': 2.8, 'x': 4.6, 'y': 65.5, 'view': 'back', 'pose': 'idle'},
        {'t': 3.1, 'x': 4.6, 'y': 65.5, 'view': 'back', 'pose': 'idle', 'hide': True},
        {'t': 15.1, 'x': 4.6, 'y': 65.5, 'view': 'side', 'pose': 'idle', 'flip': True},
        {'t': 31.1, 'x': 4.6, 'y': 66.8, 'view': 'side', 'pose': 'reach', 'flip': True},
        {'t': 40.0, 'x': 4.6, 'y': 66.8, 'view': 'front', 'pose': 'hold'},
        {'t': 47.1, 'x': 4.6, 'y': 65.5, 'view': 'back', 'pose': 'idle', 'hide': True},
        {'t': 58.1, 'x': 4.6, 'y': 65.5, 'view': 'back', 'pose': 'idle'},
        {'t': 61.5, 'x': 4.6, 'y': 65.5, 'view': 'front', 'pose': 'walk'},
        {'t': 62.9, 'x': 7.4, 'y': 65.6, 'view': 'front', 'pose': 'walk'},
        {'t': 63.0, 'x': 7.4, 'y': 65.6, 'view': 'front', 'pose': 'walk', 'hide': True},
    ],
    'steps': [
        {'t': 0.2, 'sfx': 'intercom'},
        _ok(3.1, 'okafor_turn'),
        {'t': 3.6, 'say': 'okafor_hello', 'sub': 3},
        {'t': 7.0, 'say': 'buck_name', 'sub': 2.4},
        _ok(9.6, 'okafor_glass'),
        {'t': 9.8, 'say': 'okafor_gorgon', 'sub': 2.6},
        {'t': 15.4, 'say': 'okafor_specs', 'sub': 11},
        _ok(23.0, 'okafor_hand'),
        {'t': 26.8, 'say': 'okafor_choir', 'sub': 9},
        # the samples (engine 1.8 step `if`)
        {'t': 31.4, 'sfx': 'hatch', 'tile': [3, 67, 'hatchopen']},
        {'t': 32.2, 'if': {'counter': 'samples', 'eq': 0}, 'say': 'okafor_samples0', 'sub': 4},
        {'t': 32.2, 'if': {'all': [{'counter': 'samples', 'gte': 1}, {'counter': 'samples', 'lte': 2}]}, 'say': 'okafor_samples1', 'sub': 4},
        {'t': 32.2, 'if': {'counter': 'samples', 'gte': 3}, 'say': 'okafor_samples3', 'sub': 5.4},
        {'t': 37.8, 'sfx': 'hatch'},
        {'t': 38.4, 'sfx': 'key', 'tile': [3, 67, 'hatchinjector']},
        {'t': 39.0, 'say': 'okafor_inhibitor', 'sub': 9},
        {'t': 40.0, 'tile': [3, 67, 'hatch']},
        _ok(47.1, 'okafor_glass'),
        {'t': 47.4, 'say': 'buck_come', 'sub': 1.6},
        _ok(49.4, 'okafor_away'),
        {'t': 49.6, 'say': 'okafor_stay', 'sub': 7.6},
        _ok(58.1, 'okafor_hand'),
        {'t': 58.6, 'say': 'buck_leave', 'sub': 2.4},
    ],
    'handoff': {'x': 7.6, 'y': 65.5, 'ang': 0.0},
}

# The Head of Surgery's payoff, anchored on her body (it hangs from the gantry; she ends slumped on the table).
SURGERY_PAYOFF = {
    'anchor': 'lastBoss', 'duration': 10.6,
    'cam': [
        {'t': 0.0, 'x': 5.0, 'y': 1.2, 'ang': PI - .22},
        {'t': 2.8, 'x': 4.2, 'y': .9, 'ang': PI - .16},
        {'t': 2.9, 'x': 1.4, 'y': 1.9, 'ang': -PI / 2, 'cut': True},             # side on: Buck takes the chart off the gantry
        {'t': 6.6, 'x': 1.4, 'y': 1.8, 'ang': -PI / 2},
        {'t': 6.7, 'x': 2.6, 'y': .2, 'ang': PI, 'cut': True},                   # close: he signs it and the stamp lands
        {'t': 10.5, 'x': 2.5, 'y': .2, 'ang': PI},
        {'t': 10.6, 'x': 2.2, 'y': .6, 'ang': 0.0, 'cut': True},
    ],
    'buck': [
        {'t': 0.0, 'x': 3.8, 'y': -.3, 'view': 'back', 'pose': 'walk'},
        {'t': 2.8, 'x': 1.3, 'y': -.1, 'view': 'back', 'pose': 'idle'},
        {'t': 2.9, 'x': 1.2, 'y': 0.0, 'view': 'side', 'pose': 'reach', 'flip': True},
        {'t': 4.4, 'x': 1.2, 'y': 0.0, 'view': 'side', 'pose': 'sign', 'flip': True},
        {'t': 6.7, 'x': 1.3, 'y': 0.0, 'view': 'front', 'pose': 'sign'},
        {'t': 9.4, 'x': 1.3, 'y': 0.0, 'view': 'front', 'pose': 'idle'},
    ],
    'steps': [
        {'t': 0.0, 'sfx': 'groan', 'shake': .4},
        {'t': .8, 'sfx': 'gantry'},
        {'t': 3.4, 'sfx': 'clank'},
        {'t': 5.0, 'sfx': 'pen'},
        {'t': 7.4, 'stamp': 'DISCHARGED'},
        {'t': 7.6, 'sfx': 'stamp', 'shake': .25},
        {'t': 8.0, 'say': 'payoff_surgery', 'sub': 2},
    ],
    'handoff': {'x': 2.2, 'y': .6, 'ang': 0.0},
}

# The Part 1 finale movie (engine 1.8 `outro.movie`): about 90 seconds, all engine-drawn shots, like Deck 01's opening.
FINALE = {
    # Dec 6: tightened from 92 s after Casey's run (long silent shots between the lines)
    'duration': 72.0, 'blackUntil': 0.6,
    'shots': [
        {'t': 0.6, 'end': 22.0, 'kind': 'tramcar'},       # Buck seated in the car, the Inhibitor's green light in his hand
        {'t': 22.0, 'end': 32.0, 'kind': 'spine'},        # out through the window and along the spine; the tram sinks past dark decks
        {'t': 32.0, 'end': 52.0, 'kind': 'ruinfall'},     # past the hull, down to Ruin and the drill scar; faint singing
        {'t': 52.0, 'end': 62.0, 'kind': 'tramcar'},      # back in the car
        {'t': 62.0, 'end': 72.0, 'kind': 'endcard'},      # HULL BREAKER / END OF PART ONE / ACCOUNT REMAINS OPEN
    ],
    'cam': [], 'buck': [],
    'steps': [
        {'t': 0.6, 'sfx': 'tram_depart', 'shake': .3},
        {'t': 4.0, 'say': 'okafor_final', 'sub': 6.4},
        {'t': 12.0, 'say': 'moss_final1', 'sub': 4.3},
        {'t': 17.4, 'say': 'moss_final2', 'sub': 1.8},
        {'t': 32.5, 'sfx': 'choir_faint'},
        {'t': 37.0, 'say': 'dispatch_final', 'sub': 14.9},
        {'t': 53.5, 'say': 'buck_final1', 'sub': 1.8},
        {'t': 55.6, 'say': 'moss_mostly', 'sub': 1.4},
        {'t': 57.3, 'say': 'buck_final2', 'sub': 2.2},
        {'t': 62.0, 'card': 'HULL BREAKER'},
        {'t': 64.8, 'card': 'END OF PART ONE'},
        {'t': 68.0, 'stamp': 'ACCOUNT REMAINS OPEN'},
        {'t': 68.2, 'sfx': 'stamp', 'shake': .2},
    ],
}

DECK['cutscenes'] = {'okafor_meet': OKAFOR_MEET, 'surgery_payoff': SURGERY_PAYOFF, 'finale': FINALE}
DECK['scenes'] = {
    # first-person fallbacks, as in Deck 03
    'surgery_payoff': {'target': 'lastBossKill', 'steps': [
        {'t': 0, 'camera': 'faceTarget', 'dur': .6}, {'t': 1, 'say': 'payoff_surgery', 'sub': 2}, {'t': 3, 'end': True}]},
}
