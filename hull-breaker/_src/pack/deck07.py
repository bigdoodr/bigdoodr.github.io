"""Deck 07, Lockdown (Security and Brig). Early playtest build. Engine 1.8 vocabulary.

Progression: download the floor plan at the Security Checkpoint, take the blue card off the guard in the Brig, open
Cell Block B from the checkpoint and take the yellow card in Interrogation, open the Evidence Lockers from the Brig
(the Repo Hook prototype is there), throw the three lockdown breakers (Lockdown Control, the Warden's Office and the
Armory, which is through the vent junction off the Brig) to lift Pruitt's lockdown, then fight the Sergeant on the
Firing Range and take the down line.

Stand-ins (DEV_DECKS.md): riot husks and the Sergeant fight like brutes; the Sergeant doesn't stalk the vents yet; the
Repo Hook is a flag item that, with the lockdown lifted, opens the range. The bible's gear confiscation at the
checkpoint isn't in this build (it needs engine work, and it conflicts with "weapons are never taken away").
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403

N = 7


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
    lv.use('downline', 'L', 'e', .5)
    lv.paint('brig', 's', 's', (.5,)); lv.paint('vents', 'b', 'n', (.5,)); lv.paint('range', 'b', 'e', (.3,))
    lv.vents()

    F = lv.fill
    F('platform', '@@.12,.5 h c k $:Lockdown_klaxon l:pruitt_lockdown + e')
    F('smoking', '$:Ashtray_(full) % &')
    F('checkpoint', 'q h C t t $:Body_scanner_arch $:Contraband_bin l:reyes_checkpoint + e a')
    F('surveillance', 'q h c t $:Camera_feed_tape l:moss_cameras + e')
    F('closet', '$:Spare_camera_lens u o')
    F('vents', 'h c C 2 x k k $:Pruitt_dog_tags l:pruitt_vents + * e')
    F('brig', 'q Q h 2 c k <@.5,.5 $:Cell_key_ring $:Prisoner_tally_marks l:okoro_brig + e a')
    F('cellblock', 'q Q 2 h H c k $:Bunk_carving_(PRUITT_WAS_RIGHT) l:okoro_cells + e a')
    F('interrogation', 'q h t >@.5,.5 $:Interrogation_lamp l:pruitt_interview + e')
    F('armory', 'q Q 2 h K K O $:Empty_rifle_rack $:Riot_shield_(dented) l:okoro_armory * e e a i')
    F('evidence', 'q Q h c K K ?@.5,.5 $:Evidence_bag_(container_9_sample) $:Seized_still l:reyes_evidence + e a')
    F('lockdown', 'q Q 2 h C t $:Lockdown_board l:pruitt_breakers + * e a')
    F('warden', 'q h t K $:Warden_nameplate $:Commendation_(framed) l:sable_security + e')
    F('holding', '$:Holding_cell_bunk_note u &')
    F('lockerroom', '$:Shower_drain_(clogged) * a')
    F('range', '!@.5,.6 q Q 2 h c O O K $:Paper_target_(shredded) $:Range_master_whistle l:pruitt_range + + * e e a a i')
    F('downline', 'q h Q c $:Down-line_signal_box_(security) + e')
    return lv


lv = build_level()

DECK = {
    'deck': N, 'title': 'Lockdown', 'place': 'Security and Brig', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Sergeant Pruitt locked the ship down. Then he went into the vents.',
    'intro': {
        'objective': 'Lift the security lockdown.\nSergeant Pruitt is somewhere in the vents.',
        'tips': tips('Riot husks carry shields. Go around them, or take the shield arm.',
                     'Riot husks block from the front. Flank them or take the shield arm.',
                     'Riot husks hold doorways. Charge Bombs go over shields.'),
        'music': 'braam_3',
    },
    'outro': {'heading': 'DECK 07 OF 12 CLEARED', 'body': "Pruitt's lockdown is lifted. Buck rides up toward the Executive Deck, where Gorgon kept the paperwork.",
              'tease': 'Deck 08: Hostile Takeover. Executive Deck.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({
            'n': {'tex': 'console'}, 'k': {'tex': 'locker'}, 'c': {'tex': 'clinic'},
            'M': usewall('keypad', 'idScan', [1, .4, .4], '#ff5a5a', after='keypadon', after_use='idScanAgain'),
            'C': usewall('screenM', 'cameras', [.5, .8, 1], '#5ab0ff', after='screenM', after_use='camerasAgain'),
            'E': usewall('labintercom', 'prisoner', [1, .85, .6], '#ffd27a', after='labintercomoff'),
            'J': usewall('brk', 'breaker', [1, .5, .3], '#ff8c4a', after='brkon'),
        }),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'range', '5': 'rangeDown'},
        'objects': objects({'q': {'enemy': 'riot', 'min': 0}, 'Q': {'enemy': 'riot', 'min': 2}, '2': {'enemy': 'riot', 'min': 3},
                            '!': {'enemy': 'sergeant', 'min': 0}, '?': {'item': 'repohook'}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'range': {'tex': 'masterdoor', 'needs': {'all': [{'flag': 'lockdown'}, {'flag': 'repohook'}]},
                  'denied': 'FIRING RANGE. SEALED BY ORDER OF SGT. D. PRUITT.', 'map': '#ff8c4a'},
        'rangeDown': {'tex': 'bulkhead', 'needs': {'flag': 'sergeantDown'}, 'denied': 'DOWN LINE. HELD UNTIL THE RANGE IS CLEAR.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'idScan': False, 'cameras': False, 'prisoner': False, 'lockdown': False, 'repohook': False,
                        'sergeantSeen': False, 'sergeantDown': False, 'arenaRed': False},
              'counters': {'breakers': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_lockdown', 5)),
                                           objective('Get through the Security Checkpoint.', 7)]},
        r_floorplan('floorplan'),
        {'on': {'event': 'use', 'target': 'idScan'}, 'do': [
            {'setTile': 'after'}, setf('idScan'), {'sfx': 'denied'}, {'msg': 'ID SCAN: B. HAMMERSMITH. CONTRACTOR. NOT ON FILE. DETAIN.'},
            later(1.5, {'msg': 'NO GUARDS ON DUTY TO DETAIN. ENTRY LOGGED.'}), later(3, say('moss_scan', 3))]},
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
        r_pickup('repohook', say('hook', 3), later(3.2, say('moss_hook', 4)), {'autosave': 'events'}),
        r_counted_use('breaker', 'breakers', 3, 'lockdown',
                      each=[{'msg': 'LOCKDOWN BREAKER THROWN: {breakers} OF 3'}],
                      done=[{'msg': 'LOCKDOWN LIFTED. RANGE DOOR RELEASED.'}, {'sfx': 'powerup'}, {'sfx': 'klaxon'},
                            say('lockdown_off', 2.4), later(2.6, say('moss_range', 4)),
                            objective('The Firing Range is off Lockdown Control. Pruitt will be there.'), {'ambush': 'lockdown', 'delay': 3}, {'autosave': 'events'}]),
        r_denied('range', say('moss_rangeshut', 3.4)),
        r_enter('range', {'set': 'arenaRed', 'value': True}),
        *r_boss('sergeant', 'sergeantSeen', 'sergeantDown',
                sight=[{'msg': 'A PARADE-GROUND VOICE: "CONTRACTOR. YOU ARE OUT OF BOUNDS."'}, later(2.5, say('boss_sergeant', 2.6)),
                       objective('Put Sergeant Pruitt down.')],
                kill=[say('payoff_sergeant', 2.4), later(2.6, say('moss_sergeantdown', 5)),
                      objective('The down line is past the range.')]),
        r_enter('downline', say('downline', 3), objective('Break the glass and pull the departure lever.'), {'ambush': 'downline', 'delay': 2},
                later(4, say('dispatch_memo', 6))),
        *r_exit(),
    ],
    'ambushes': {
        'cellblock': {'zones': ['cellblock'], 'spawns': ['riot', 'husk', 'crawler']},
        'vents': {'zones': ['vents'], 'spawns': ['crawler', 'crawler', 'lurker']},
        'armory': {'zones': ['armory'], 'spawns': ['riot', 'riot', 'husk']},
        'lockdown': {'zones': ['lockdown', 'evidence'], 'spawns': ['riot', 'husk', 'spitter', 'riot']},
        'downline': {'zones': ['downline'], 'spawns': ['riot', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'repohook'}, 'to': {'item': 'repohook'}},
        {'until': {'flag': 'lockdown'}, 'to': {'nearestUse': 'breaker'}},
        {'until': {'flag': 'sergeantDown'}, 'to': {'enemy': 'sergeant'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.dishonorable_discharge', name='Dishonorable Discharge', points=10, desc='Beat the Sergeant.',
             earned='Sergeant Pruitt, relieved of duty.', on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'sergeant'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['BREAKER', '#ff8c4a'], ['CAMERAS', '#5ab0ff'], ['FLOOR PLAN', '#5ff6ff']],
}

LINES = {
    'start': "Security. Everybody's under arrest. Nobody's left to do the arresting.",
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
    'moss_lockdown': "Pruitt locked the whole deck down when nine got loose. Then he went into the vents. He never came out.",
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
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH}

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
    ('pruitt_range', 'SGT. D. PRUITT',
     "(Heavy breathing. A whistle, then a calm drill-sergeant voice.) Range is hot. Range is always hot. Contractor, step up to the line."),
]
