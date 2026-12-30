"""Deck 07, Lockdown (Security and Brig). Early playtest build. Engine 1.10 (MIN_ENGINE below).

Casey's design (Dec 11, 2026): Buck's gear is confiscated and he's put in a cell. Once he escapes, the deck is survival
horror: he hides from the Sergeant, who can't be beaten, while he goes back and forth through the deck solving puzzles,
until he finds the Repo Hook, which takes the Sergeant down. Before he leaves, he gets his gear back.

Progression here: Buck starts in Holding Cell 4 off the Armory. A bent spoon in the wiring opens the cell. Through the
vent junction to the Brig (blue card), the checkpoint (floor plan), Cell Block B and Interrogation (yellow card), then
the Evidence Lockers (the Repo Hook). Three lockdown breakers (the Armory, Lockdown Control, the Warden's Office) lift
the lockdown, the Sergeant goes down on the Firing Range, the Property Room past the down line has Buck's gear, and
only then does the departure lever work.

Engine 1.10 (Dec 12, 2026): the start rule stashes Buck's weapons (he keeps his kick) and picking up his gear gives
them back. The Sergeant is a stalker: he starts hunting from the vents once the cell is open, hears gunfire and
running, can't be hurt by anything but the Repo Hook (or a barrel it drags him through), and never steps into a safe
room (the checkpoint, the surveillance hub, interrogation and the warden's office). Contact is death. The Repo Hook
is weapon 7. Riot husks still fight like brutes.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 7
MIN_ENGINE = '1.10'   # stashWeapons, returnWeapons, safe zones, the stalker and the Repo Hook
FRONTS = [(39, 11, 'W')]   # the ID scanner by the tram platform shows on the platform side only (Part 1 playtest fixes, Dec 15)
SAFE = ('checkpoint', 'surveillance', 'interrogation', 'warden')


def build_level():
    lv = Level(94, 60, seed=7)
    R = lv.room
    R('smoking', 'SMOKING ROOM', 0, 0, 6, 5, '=', 4, AMBER, secret=True)
    R('platform', 'TRAM PLATFORM H', 1, 0, 20, 5, 'h', 2, COOL)
    R('checkpoint', 'SECURITY CHECKPOINT', 2, 0, 14, 9, 'n', 1, WARD)
    R('surveillance', 'SURVEILLANCE HUB', 3, 0, 12, 8, 'n', 4, [.6, .8, 1], dark=True)
    R('closet', 'CAMERA CLOSET', 4, 0, 6, 5, '=', 2, AMBER, secret=True)
    R('vents', 'VENT JUNCTION', 0, 1, 12, 8, 'p', 2, [.6, .7, .6], dark=True)
    R('brig', 'BRIG', 1, 1, 16, 10, '=', 1, STEEL)
    R('cellblock', 'CELL BLOCK B', 2, 1, 14, 9, '=', 1, STEEL, dark=True)
    R('interrogation', 'INTERROGATION', 3, 1, 12, 8, 'c', 1, [1, .9, .7])
    R('armory', 'ARMORY', 0, 2, 12, 8, 'h', 2, RED)
    R('evidence', 'EVIDENCE LOCKERS', 1, 2, 14, 9, 'k', 1, AMBER)
    R('lockdown', 'LOCKDOWN CONTROL', 2, 2, 14, 9, 'n', 2, RED)
    R('warden', "WARDEN'S OFFICE", 3, 2, 12, 8, '=', 4, AMBER)
    R('holding', 'HOLDING CELL 0', 4, 2, 6, 5, '=', 1, STEEL, secret=True)
    R('lockerroom', "GUARDS' SHOWERS", 1, 3, 6, 5, 'c', 1, WARD, secret=True)
    R('range', 'FIRING RANGE', 2, 3, 16, 11, 'h', 2, [1, .8, .6])
    R('downline', 'TRAM PLATFORM H // DOWN LINE', 3, 3, 14, 5, 'h', 2, COOL)
    R('cell', 'HOLDING CELL 4', 0, 3, 6, 5, '=', 1, STEEL, dark=True)
    R('property', 'PROPERTY ROOM', 4, 3, 12, 7, 'k', 1, AMBER)

    L = lv.link
    L('platform', 'checkpoint', 'D', name='SECURITY ACCESS')
    L('checkpoint', 'surveillance', 'D'); L('platform', 'brig', 'D', name='BRIG STAIRS')
    L('checkpoint', 'cellblock', '1', name='CELL BLOCK STAIRS')      # blue
    L('cellblock', 'interrogation', 'D')
    L('vents', 'brig', 'D', at='a', name='VENT CRAWL'); L('vents', 'armory', 'D', name='VENT CRAWL')
    L('brig', 'evidence', '2', name='EVIDENCE CAGE')                 # yellow
    L('evidence', 'lockdown', 'D'); L('lockdown', 'warden', 'D')
    L('lockdown', 'range', '4', name='RANGE DOOR')                   # lockdown lifted, and the Repo Hook in hand
    L('range', 'downline', '5', name='DOWN-LINE STAIRS')             # once the Sergeant is down
    L('cell', 'armory', '6', at='a', name='CELL CORRIDOR')            # the spoon in the wiring
    L('downline', 'property', 'D', name='PROPERTY CAGE')
    L('platform', 'smoking', 'X', at='b'); L('surveillance', 'closet', 'X', at='b')
    L('warden', 'holding', 'X', at='b'); L('range', 'lockerroom', 'X', at='b')

    # the brig and cell block are rows of cells: short wall stubs with gaps
    for z in ('brig', 'cellblock'):
        x1, y1, x2, y2 = lv.rect[z]
        for x in range(x1 + 3, x2 - 1, 4):
            for ys in ((y1, y1 + 2), (y2 - 2, y2)):
                if not any(lv._near_opening(x, y, 1) for y in range(ys[0], ys[1] + 1)): lv.block(x, ys[0], x, ys[1], '=')
    x1, y1, x2, y2 = lv.rect['range']
    for y in (y1 + 3, y2 - 3):
        for x in range(x1 + 3, x2 - 3, 4):
            if not lv._near_opening(x, y, 1) and not lv._near_opening(x + 1, y, 1): lv.block(x, y, x + 1, y, 'h')
    x1, y1, x2, y2 = lv.rect['platform']
    for x in range(x1, x2 + 1): lv.G[y1 - 1][x] = 'T'
    x1, y1, x2, y2 = lv.rect['downline']
    for x in range(x1, x2 + 1): lv.G[y2 + 1][x] = 'T'

    lv.use('checkpoint', 'F', 'n', .3); lv.use('checkpoint', 'Q', 'e', .7)
    lv.use('checkpoint', 'M', 'w', .5)
    lv.use('surveillance', 'C', 'n', .5)
    lv.use('interrogation', 'E', 'e', .5)
    for z, side in (('lockdown', 'e'), ('warden', 'n'), ('armory', 'w')): lv.use(z, 'J', side, .5)
    lv.use('brig', 'Q', 'w', .7); lv.use('lockdown', 'Q', 'w', .5); lv.use('range', 'Q', 'w', .5)
    lv.use('downline', 'L', 'n', .7)
    lv.use('cell', 'P', 'w', .5)
    lv.paint('brig', 's', 's', (.5,)); lv.paint('vents', 'b', 'n', (.5,)); lv.paint('range', 'b', 'e', (.3,))
    lv.vents()

    F = lv.fill
    F('cell', '@@.6,.5 ;@.2,.2 $:Cell_4_tally_marks')
    F('property', 'G@.5,.5 q h K K $:Confiscated_contraband_bin l:reyes_property + e a i')
    F('platform', 'h c k $:Lockdown_klaxon l:pruitt_lockdown + e')
    F('smoking', '$:Ashtray_(full) % &')
    F('checkpoint', 'q h C t t $:Body_scanner_arch $:Contraband_bin l:reyes_checkpoint + e a')
    F('surveillance', 'q h c t $:Camera_feed_tape l:moss_cameras + e')
    F('closet', '$:Spare_camera_lens u o')
    F('vents', 'h c C 2 x k k $:Pruitt_dog_tags l:pruitt_vents + * e')
    F('brig', '<@.5,.5 q Q h 2 c k $:Cell_key_ring $:Prisoner_tally_marks l:okoro_brig + e a')
    F('cellblock', 'q Q 2 h H c k $:Bunk_carving_(PRUITT_WAS_RIGHT) l:okoro_cells + e a')
    F('interrogation', '>@.5,.5 q h t $:Interrogation_lamp l:pruitt_interview + e')
    F('armory', 'q Q 2 h K K O $:Empty_rifle_rack $:Riot_shield_(dented) l:okoro_armory * e e a i')
    F('evidence', '?@.5,.5 q Q h c K K $:Evidence_bag_(container_9_sample) $:Seized_still l:reyes_evidence + e a')
    F('lockdown', 'q Q 2 h C t $:Lockdown_board l:pruitt_breakers + * e a')
    F('warden', 'q h t K $:Warden_nameplate $:Commendation_(framed) l:sable_security + e')
    F('holding', '$:Holding_cell_bunk_note u &')
    F('lockerroom', '$:Shower_drain_(clogged) * a')
    F('range', '!@.5,.6 q Q 2 h c O O K $:Paper_target_(shredded) $:Range_master_whistle l:pruitt_range + + * e e a a i')
    F('downline', 'q h Q c $:Down-line_signal_box_(security) + e')
    for z in lv.zones:   # engine 1.10: the Sergeant never comes in
        if z['id'] in SAFE: z['safe'] = True
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'zones': {**{z: {'wall': 'cinderblock', 'floor': 'brigfloor'} for z in ('checkpoint', 'brig', 'lockdown', 'warden')},
              **{z: {'wall': 'cellbars', 'floor': 'brigfloor'} for z in ('cellblock', 'cell', 'holding')},
              'evidence': {'wall': 'evidencecage', 'floor': 'brigfloor'}, 'property': {'wall': 'evidencecage', 'floor': 'brigfloor'}},
    'decor': {'K': 'evidencebox'},
}

DECK = {
    'deck': N, 'title': 'Lockdown', 'place': 'Security and Brig', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Sergeant Pruitt locked the ship down. Then he went into the vents.',
    'intro': {
        'objective': 'Lift the security lockdown.\nSergeant Pruitt is somewhere in the vents.',
        'tips': tips('Riot husks carry shields. Go around them, or take the shield arm.',
                     'Riot husks block from the front. Flank them or take the shield arm.',
                     'Riot husks hold doorways. Charge Bombs go over shields.'),
        'music': 'braam_3',
        # Dec 30: the capture movie, on the first start only: every death starts this deck over (engine 1.15 `openingOnce`)
        **({'opening': 'opening', 'openingOnce': True} if ENGINE_113 else {}),
    },
    'outro': {'heading': 'DECK 07 OF 12 CLEARED', 'body': "Pruitt's lockdown is lifted. Buck rides up toward the Executive Deck, where Gorgon kept the paperwork.",
              'tease': 'Deck 08: Hostile Takeover. Executive Deck.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({
            'n': {'tex': 'console'}, 'k': {'tex': 'locker'}, 'c': {'tex': 'clinic'},
            'M': usewall('idscan', 'idScan', [1, .4, .4], '#ff5a5a', after='idscandeny', after_use='idScanAgain'),
            'C': usewall('screenM', 'cameras', [.5, .8, 1], '#5ab0ff', after='screenM', after_use='camerasAgain'),
            'E': usewall('labintercom', 'prisoner', [1, .85, .6], '#ffd27a', after='labintercomoff'),
            'J': usewall('brk', 'breaker', [1, .5, .3], '#ff8c4a', after='brkon'),
            'P': usewall('keypad', 'cellWiring', [1, .4, .4], '#ff5a5a', after='keypadon', after_use='cellWiringAgain'),
        }),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'range', '5': 'rangeDown', '6': 'cellDoor'},
        'objects': objects({'q': {'enemy': 'riot', 'min': 0}, 'Q': {'enemy': 'riot', 'min': 2}, '2': {'enemy': 'riot', 'min': 3},
                            '!': {'enemy': 'sergeant', 'min': 0}, '?': {'item': 'repohook'}, '>': {'item': 'keyY'},
                            ';': {'item': 'spoon'}, 'G': {'item': 'gear'}}),
    },
    'locks': locks({
        'range': {'tex': 'masterdoor', 'needs': {'all': [{'flag': 'lockdown'}, {'flag': 'repohook'}]},
                  'denied': 'FIRING RANGE. SEALED BY ORDER OF SGT. D. PRUITT.', 'map': '#ff8c4a'},
        'cellDoor': {'tex': 'masterdoor', 'needs': {'flag': 'cellOpen'}, 'denied': 'HOLDING CELL 4. OCCUPANT: HAMMERSMITH, B. (CONTRACTOR).', 'map': '#ff5a5a'},
        'rangeDown': {'tex': 'bulkhead', 'needs': {'flag': 'sergeantDown'}, 'denied': 'DOWN LINE. HELD UNTIL THE RANGE IS CLEAR.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'idScan': False, 'cameras': False, 'prisoner': False, 'lockdown': False, 'repohook': False,
                        'sergeantSeen': False, 'sergeantDown': False, 'arenaRed': False,
                        'spoon': False, 'cellOpen': False, 'gear': False},
              'counters': {'breakers': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [
            {'stashWeapons': True},
            {'msg': 'SECURITY CHECKPOINT: CONTRACTOR DETAINED. PERSONAL PROPERTY CONFISCATED.'}, later(2.4, say('start', 3)),
            later(6, say('moss_lockdown', 5)), objective('Get out of the cell.', 7)]},
        r_pickup('spoon', say('spoon', 2.4), objective('There\'s a wiring panel by the cell door.')),
        {'on': {'event': 'use', 'target': 'cellWiring'}, 'do': [
            {'if': {'flag': 'spoon'}, 'then': [
                {'setTile': 'after'}, setf('cellOpen'), {'sfx': 'breaker'}, {'flash': .5, 'color': [1, .7, .3]},
                {'msg': 'SPOON IN THE WIRING. SPARKS. THE CELL DOOR SLIDES OPEN.'}, later(1.6, say('cell_open', 2.6)),
                later(4.6, say('moss_stalker', 6)),
                objective('Lift the lockdown. Stay out of the Sergeant\'s way.'), {'autosave': 'events'}],
             'else': [{'msg': 'A WIRING PANEL, SCREWED SHUT. YOU\'D NEED SOMETHING THIN AND METAL.'}]}]},
        {'on': {'event': 'use', 'target': 'cellWiringAgain'}, 'do': [{'msg': 'THE PANEL IS FRIED. SO IS THE SPOON.'}]},
        r_floorplan('floorplan'),
        {'on': {'event': 'use', 'target': 'idScan'}, 'do': [
            {'setTile': 'after'}, setf('idScan'), {'sfx': 'denied'}, {'msg': 'ID SCAN: B. HAMMERSMITH. CONTRACTOR. NOT ON FILE. DETAIN.'},
            later(1.5, {'msg': 'SUBJECT ALREADY IN CUSTODY. ENTRY LOGGED.'}), later(3, say('moss_scan', 3))]},
        {'on': {'event': 'use', 'target': 'idScanAgain'}, 'do': [{'msg': 'ENTRY ALREADY LOGGED.'}]},
        {'on': {'event': 'use', 'target': 'cameras'}, 'do': [
            setf('cameras'), {'sfx': 'static'}, {'msg': 'CAMERA 14, VENT JUNCTION: SOMETHING IN UNIFORM, ON ALL FOURS.'},
            later(2.5, say('cameras', 3)), later(6, say('moss_pruitt', 5)),
            objective('Three lockdown breakers: Lockdown Control, the Warden\'s Office, and the Armory past the vents.')]},
        {'on': {'event': 'use', 'target': 'camerasAgain'}, 'do': [{'msg': 'CAMERA 14: EMPTY NOW.'}]},
        r_pickup('keyB', say('blue', 2), objective('Cell Block B is down the stairs from the checkpoint.')),
        r_ambush('cellblock', 'cellblock', 3), r_ambush('vents', 'vents', 2), r_ambush('armory', 'armory', 2.5),
        {'on': {'event': 'use', 'target': 'prisoner'}, 'do': [
            {'setTile': 'after'}, setf('prisoner'), {'sfx': 'intercom'},
            {'msg': 'THROUGH THE GLASS, A PRISONER LEANS IN: "GOT A SMOKE? NO? THEN WE\'VE GOT NOTHING TO TALK ABOUT."'},
            later(3.6, {'msg': 'THE CHAIR IS EMPTY. IT WAS EMPTY THE WHOLE TIME.'}), later(6, say('prisoner', 3))]},
        r_pickup('keyY', say('yellow', 2), objective('The Evidence Lockers are through the cage in the Brig.')),
        r_pickup('repohook', say('hook', 3), later(3.2, say('moss_hook', 4)),
                 objective('The Repo Hook can hurt Pruitt. Drag him through a barrel if you can.'), {'autosave': 'events'}),
        # engine 1.10: the Sergeant caught Buck. The engine signals `caught` just before Buck dies, so the scene plays first
        # and the death screen follows it.
        {'on': {'event': 'caught'}, 'do': [{'scene': 'caught'}]},
        r_counted_use('breaker', 'breakers', 3, 'lockdown',
                      each=[{'msg': 'LOCKDOWN BREAKER THROWN: {breakers} OF 3'}],
                      done=[{'msg': 'LOCKDOWN LIFTED. RANGE DOOR RELEASED.'}, {'sfx': 'powerup'}, {'sfx': 'klaxon'},
                            say('lockdown_off', 2.4), later(2.6, say('moss_range', 4)),
                            objective('The Firing Range is off Lockdown Control. Pruitt will be there.'), {'ambush': 'lockdown', 'delay': 3}, {'autosave': 'events'}]),
        r_denied('range', say('moss_rangeshut', 3.4)),
        r_enter('range', {'set': 'arenaRed', 'value': True}),
        *r_boss('sergeant', 'sergeantSeen', 'sergeantDown',
                sight=[voiced('pruitt_bounds', 'A PARADE-GROUND VOICE: "CONTRACTOR. YOU ARE OUT OF BOUNDS."', 2.4), later(2.5, say('boss_sergeant', 2.6)),
                       {'if': {'flag': 'repohook'}, 'then': [objective('Put Sergeant Pruitt down.')],
                        'else': [objective('You can\'t hurt him. Get to a safe room.')]}],
                kill=[{'scene': 'sergeant_payoff'},   # the payoff scene says payoff_sergeant
                       later(2.6, say('moss_sergeantdown', 5)),
                      objective('The down line is past the range.')]),
        r_enter('downline', say('downline', 3), objective('Your gear is in the Property Room, off the down line.'), {'ambush': 'downline', 'delay': 2},
                later(4, say('dispatch_memo', 6))),
        r_enter('property', say('property', 3), cond={'not': {'flag': 'gear'}}),
        r_pickup('gear', {'returnWeapons': True}, say('gear', 3), objective('Back to the down line. Break the glass and pull the lever.'), {'autosave': 'events'}),
        {'on': {'event': 'use', 'target': 'breakGlass'}, 'do': [
            {'if': {'flag': 'gear'}, 'then': [{'setTile': 'after'}, {'sfx': 'glass'}, {'shake': .25}, {'msg': 'GLASS BROKEN'}],
             'else': [say('nogear', 2.6), objective('Your gear is in the Property Room, past the down line.')]}]},
        {'on': {'event': 'use', 'target': 'lever'}, 'do': [{'sfx': 'breaker'}, {'depart': True}]},
    ],
    'ambushes': {
        'cellblock': {'zones': ['cellblock'], 'spawns': ['riot', 'husk', 'crawler']},
        'vents': {'zones': ['vents'], 'spawns': ['crawler', 'crawler', 'lurker']},
        'armory': {'zones': ['armory'], 'spawns': ['riot', 'riot', 'husk']},
        'lockdown': {'zones': ['lockdown', 'evidence'], 'spawns': ['riot', 'husk', 'spitter', 'riot']},
        'downline': {'zones': ['downline'], 'spawns': ['riot', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'flag': 'spoon'}, 'to': {'item': 'spoon'}},
        {'until': {'flag': 'cellOpen'}, 'to': {'use': 'cellWiring'}},
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'repohook'}, 'to': {'item': 'repohook'}},
        {'until': {'flag': 'lockdown'}, 'to': {'nearestUse': 'breaker'}},
        {'until': {'flag': 'sergeantDown'}, 'to': {'enemy': 'sergeant'}},
        {'until': {'flag': 'gear'}, 'to': {'item': 'gear'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'par': 1800,
    # The catch can happen anywhere, so the scene has no camera or Buck keys: it holds on Buck's own view, Pruitt in his face,
    # and the deck's own coordinates never come into it. It fades out by itself and the death screen comes up after it.
    'cutscenes': {
        **({'opening': scenes_dev.capture(lv.rect['platform'], (39, 11), (11, 51))} if ENGINE_113 else {}),
        'sergeant_payoff': payoff(0.4, 'RELIEVED', 'payoff_sergeant'),   # Dec 19: Buck signs off on the body (devkit.payoff)
        'caught': {'duration': 5.2, 'steps': [
            {'t': 0.0, 'sfx': 'clang', 'shake': 0.7},
            {'t': 2.3, 'sfx': 'stamp', 'stamp': 'DETAINED'},
            {'t': 4.5, 'sfx': 'thud', 'shake': 0.4},
        ] + ([] if ENGINE_112 else [   # Dec 30: with his voice there are no cards, which only repeated the captions over the stamp
            {'t': 0.5, 'card': 'CONTRACTOR. YOU ARE DETAINED.', 'speaker': 'SGT. D. PRUITT'}, {'t': 2.9, 'cardOff': True},
            {'t': 3.0, 'card': 'HOLD STILL. THIS GOES ON YOUR RECORD.', 'speaker': 'SGT. D. PRUITT'}]) + ([{'t': 0.5, 'say': 'pruitt_detained', 'sub': 2.2}, {'t': 3.0, 'say': 'pruitt_record', 'sub': 2.4}] if ENGINE_112 else [])},
    },
    'achievements': [
        paid_in_full(N),
        dict(id='hb.dishonorable_discharge', name='Dishonorable Discharge', points=10, desc='Beat the Sergeant.',
             earned='Sergeant Pruitt, relieved of duty.', on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'sergeant'}, line=None),
        # engine 1.10: the bible's idea, dragging Pruitt into a hazard with the Repo Hook (a barrel on the range will do)
        dict(id='hb.reel_estate', name='Reel Estate', points=10, desc='Drag Sergeant Pruitt into a hazard with the Repo Hook.',
             earned='Location, location, location.', on=dict(event='hazard'), cond={'field': 'enemy', 'eq': 'sergeant'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['BREAKER', '#ff8c4a'], ['CAMERAS', '#5ab0ff'], ['FLOOR PLAN', '#5ff6ff']],
}

LINES = {
    'start': "Arrested by dead men. And they still took my belt.",
    # Dec 30: the capture movie (the deck's opening, scenes_dev.capture)
    'buck_capture1': "I'm a professional. Scanners love me.",
    'buck_capture2': "Lady, I'm the one with the paperwork.",
    'spoon': "A spoon. I've escaped from worse with less.",
    'cell_open': "Nobody bills me for this cell.",
    'property': "Property Room. They tagged my stuff.",
    'gear': "Hello, gorgeous. Miss me?",
    'nogear': "Not leaving without my gear.",
    'floorplan': "Gorgon's plan calls the brig a wellness suite.",
    'cameras': "Pruitt. Or what's wearing his uniform.",
    'blue': 'Blue card. Cell block.',
    'prisoner': "Don't smoke. Never been so glad.",
    'yellow': "Yellow. Evidence lockers.",
    'hook': "Repo hook. Now we're talking my language.",
    'lockdown_off': "Lockdown's lifted. Somebody's gonna be mad.",
    'boss_sergeant': "I'm not on your roster, Sarge.",
    'payoff_sergeant': "At ease.",
    'downline': "Up to the executives. Finally, people I can bill.",
}
MOSS = {
    'moss_capture1': "Next stop's Security. Pruitt locked it down, then he stopped answering. The scanner on that platform still works. Keep walking. Don't look at it.",
    'moss_capture2': "Buck? Your signal's moving, Buck. Why is your signal moving?",
    'moss_lockdown': "Buck? You're in a cell. Pruitt's lockdown takes every contractor's kit. Then he went into the vents. He never came out.",
    'moss_stalker': "You can't fight him, Buck. Not with a spoon. If you hear him in the ducts, get behind a door and wait.",
    'moss_scan': "Contractor. Not on file. That's the funniest thing I've heard in a month.",
    'moss_pruitt': "That's him. He's been in the ducts for weeks. Three lockdown breakers lift his seal. Don't go near the vents if you can help it.",
    'moss_hook': "A repo hook. Of course Gorgon kept one in evidence. Pruitt's range is sealed till the lockdown's off.",
    'moss_range': "Range door's open. He's waiting there, Buck. He always liked the range.",
    'moss_rangeshut': "Range stays sealed till the lockdown's lifted. And you'll want something with reach in there.",
    'moss_sergeantdown': "He kept us safe for a long time. Longer than anybody. Down line's past the range.",
}
DISPATCH = {
    'dispatch_memo': "Agent Hammersmith. Damage to company security assets will be itemized. Proceed to the Executive Deck.",
}
# Engine 1.12's new speakers (devkit.voiced): spoken with HB_ENGINE=1.12, HUD text otherwise. Recorded by voice/dev_vo.py.
VOICED = {
    'pruitt_bounds': ('pruitt', 'Contractor. You are out of bounds.'),
    'pruitt_detained': ('pruitt', 'Contractor. You are detained.'),
    'scan_detain': ('scanner', 'Contractor. Not on file. Detain.'),   # Dec 30: the ID scanner, out loud (engine 1.15)
    'pruitt_record': ('pruitt', 'Hold still. This goes on your record.'),
}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
SCENES_113 = ENGINE_113
ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}

LOGS = [
    ('pruitt_lockdown', 'SGT. D. PRUITT',
     "This is Sergeant Pruitt. As of now this ship is in lockdown. Nobody moves between decks. Nobody opens a container. If you have a problem with that, bring it to me in person."),
    ('reyes_checkpoint', 'CORPORAL T. REYES',
     "Checkpoint log. The scanner flagged three crew as not on file. They were on file yesterday. Sarge says stop asking the scanner questions it can't answer."),
    ('moss_cameras', 'MOSS',
     "If you're watching these tapes, skip to camera fourteen. Don't watch it at night. Don't watch it alone. I wish I hadn't."),
    ('pruitt_vents', 'SGT. D. PRUITT',
     "It's quiet in the ducts. It can't sing to me in here. I can hear it in the walls, but it's far away. I'm going to stay in here a while. I'm going to keep watch."),
    ('okoro_brig', 'GUARD E. OKORO',
     "Prisoner count, brig. Eleven at oh-six-hundred. Eleven at noon. Fourteen at eighteen-hundred. The new ones won't say how they got in. They just smile and say it's warm."),
    ('okoro_cells', 'GUARD E. OKORO',
     "Somebody carved PRUITT WAS RIGHT in every bunk in Block B. I checked the cameras. Nobody went in. The carving's fresh."),
    ('pruitt_interview', 'SGT. D. PRUITT',
     "Interview with loader M. Ibarra. Subject states container nine called him by name. Subject states it promised him warmth. Subject asks to go back. Request denied."),
    ('okoro_armory', 'GUARD E. OKORO',
     "Armory's empty. Sarge took every rifle into the vents. I asked what he needed them for. He said he wasn't sure yet, but he would be."),
    ('reyes_evidence', 'CORPORAL T. REYES',
     "Seized at the cargo yard: one repossession hook, contractor issue. The owner's on the manifest as Hammersmith, B. Not aboard. Not yet."),
    ('pruitt_breakers', 'SGT. D. PRUITT',
     "Three breakers, three rooms. Lockdown Control, the Warden's Office, the Armory. If you throw all three, you're letting it walk. Don't. Unless you're the one who's coming to end it."),
    ('sable_security', 'CORWIN SABLE, GORGON LIAISON',
     "Memo to Security. The lockdown is unauthorized and interferes with recovery. Sergeant Pruitt is relieved. Please return the ship to normal operations. Gorgon thanks you for your service."),
    ('reyes_property', 'CORPORAL T. REYES',
     "Property log. Contractor kit, one set, tagged and caged. Cutter, scattergun, rivet driver, charges, a torch, and a chainsaw with a disco ball on it. I'm not asking."),
    ('pruitt_range', 'SGT. D. PRUITT',
     "(Heavy breathing. A whistle, then a calm drill-sergeant voice.) Range is hot. Range is always hot. Contractor, step up to the line."),
]
