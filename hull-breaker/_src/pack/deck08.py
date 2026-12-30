"""Deck 08, Hostile Takeover (Executive Deck). Early playtest build. Engine 1.8 vocabulary.

Progression: download the floor plan in the Executive Lobby, find the blue card in the Cubicle Farm (through Human
Resources, below the platform), open the Liaison Suite from the lobby and take Sable's visor filter, use it to open the
Records Archive and take the contract and the yellow card, open the Wellness Spa from the lobby, bring the comms back
with three relays (the Spa, the Comms Array and the First Officer's Quarters off the archive), then go down from the
Comms Array to the Boardroom, put the Liaison down, look at the Observation Gallery's monitor wall and take the down line.

Stand-ins (DEV_DECKS.md): managers and the Liaison fight like husks and brutes; the visor is a flag item that opens
the archive (the real one should show hidden text on the walls); the Liaison doesn't present slides yet.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 8
PLUSH = [1, .9, .75]


def build_level():
    lv = Level(94, 60, seed=8)
    R = lv.room
    R('washroom', 'EXECUTIVE WASHROOM', 0, 0, 6, 5, 'c', 1, WARD, secret=True)
    R('platform', 'TRAM PLATFORM I', 1, 0, 20, 5, 'h', 2, COOL)
    R('lobby', 'EXECUTIVE LOBBY', 2, 0, 14, 9, 'u', 4, PLUSH)
    R('spa', 'WELLNESS SPA', 3, 0, 14, 9, 'c', 1, [.7, 1, .95])
    R('pool', 'PLUNGE POOL', 4, 0, 6, 5, 'c', 1, [.5, .9, 1], secret=True)
    R('cubicles', 'CUBICLE FARM', 0, 1, 14, 9, 'q', 4, WARD, dark=True)
    R('hr', 'HUMAN RESOURCES', 1, 1, 12, 8, 'q', 4, WARD)
    R('suite', 'LIAISON SUITE', 2, 1, 14, 9, 'u', 4, GOLD)
    R('comms', 'COMMS ARRAY', 3, 1, 14, 9, 'n', 2, [.6, .8, 1])
    R('closet', 'SUPPLY CLOSET', 0, 2, 6, 5, '=', 2, AMBER, secret=True)
    R('shaw', "FIRST OFFICER'S QUARTERS", 1, 2, 12, 8, 'q', 4, AMBER)
    R('archive', 'RECORDS ARCHIVE', 2, 2, 14, 9, 'j', 4, [1, .85, .6], dark=True)
    R('boardroom', 'BOARDROOM', 3, 2, 16, 10, 'u', 4, PLUSH)
    R('bar', 'PRIVATE BAR', 4, 2, 6, 5, 'u', 4, AMBER, secret=True)
    R('downline', 'TRAM PLATFORM I // DOWN LINE', 2, 3, 14, 5, 'h', 2, COOL)
    R('gallery', 'OBSERVATION GALLERY', 3, 3, 16, 7, 'u', 4, [.7, .8, 1])

    L = lv.link
    L('platform', 'lobby', 'D', name='EXECUTIVE ACCESS')
    L('platform', 'hr', 'D', name='HR STAIRS'); L('cubicles', 'hr', 'D', at='a')
    L('lobby', 'suite', '1', name='SUITE STAIRS')                    # blue
    L('suite', 'archive', '4', name='ARCHIVE STAIRS')                # Sable's visor
    L('shaw', 'archive', 'D', at='a')
    L('lobby', 'spa', '2', name='SPA PASSAGE')                       # yellow
    L('spa', 'comms', 'D', name='SPA STAIRS')
    L('comms', 'boardroom', '6', name='BOARDROOM STAIRS')            # comms back, contract in hand
    L('boardroom', 'gallery', '5', name='GALLERY STAIRS')            # once the Liaison is down
    L('downline', 'gallery', 'D', at='a')
    L('platform', 'washroom', 'X', at='b'); L('spa', 'pool', 'X', at='b')
    L('cubicles', 'closet', 'X', at='b'); L('boardroom', 'bar', 'X', at='b')

    x1, y1, x2, y2 = lv.rect['cubicles']
    for y in range(y1 + 2, y2 - 1, 3):
        for x in range(x1 + 2, x2 - 1, 4):
            if not lv._near_opening(x, y, 1) and not lv._near_opening(x + 1, y, 1): lv.block(x, y, x + 1, y, 'q')
    x1, y1, x2, y2 = lv.rect['archive']
    for x in range(x1 + 2, x2 - 1, 3):
        if not any(lv._near_opening(x, y, 1) for y in range(y1 + 2, y2 - 1)): lv.block(x, y1 + 2, x, y2 - 2, 'j')
    x1, y1, x2, y2 = lv.rect['boardroom']
    lv.block(x1 + 5, y1 + 4, x2 - 5, y1 + 5, 'u')            # the boardroom table
    x1, y1, x2, y2 = lv.rect['platform']
    for x in range(x1, x2 + 1): lv.G[y1 - 1][x] = 'T'
    x1, y1, x2, y2 = lv.rect['downline']
    for x in range(x1, x2 + 1): lv.G[y2 + 1][x] = 'T'
    lv.windows('gallery', 's', 'w', moon='W')

    lv.use('lobby', 'F', 'n', .3); lv.use('lobby', 'Q', 'e', .3)
    for z, side in (('spa', 'n'), ('comms', 'e'), ('shaw', 'w')): lv.use(z, 'J', side, .5)
    lv.use('hr', 'Q', 'e', .5); lv.use('archive', 'Q', 'e', .5); lv.use('comms', 'Q', 'n', .2); lv.use('gallery', 'Q', 'e', .5)
    lv.use('gallery', 'M', 'n', .5)
    lv.use('hr', 'E', 'n', .5)
    lv.use('downline', 'L', 'w', .5)
    lv.paint('cubicles', 's', 's', (.5,)); lv.paint('boardroom', 'b', 'e', (.5,))
    lv.vents()

    F = lv.fill
    F('platform', '@@.12,.5 h c k $:Executive_shuttle_timetable l:receptionist_welcome + e')
    F('washroom', '$:Gold_faucet % &')
    F('lobby', 'q h C t t $:Gorgon_logo_sculpture $:Reception_bell l:sable_welcome + e a')
    F('spa', 'q Q 2 h c x $:Eucalyptus_steam_valve $:Robe_(monogrammed) l:volkov_spa + * e')
    F('pool', '$:Pool_float_(swan) u o')
    F('hr', 'q h t t k $:Exit_interview_form $:Morale_poster l:hr_memo + e a')
    F('cubicles', 'q Q 2 h H c k k <@.5,.5 $:Stapler_(red) $:Quarterly_targets_chart l:intern_cubicles + e a')
    F('closet', '$:Box_of_pens_(company) * a a')
    F('suite', 'q Q h t K ?@.5,.5 $:Sable_cufflinks $:Ruin_survey_globe l:sable_suite + * e')
    F('archive', 'q Q 2 h c ;@.5,.5 >@.5,.3 $:Filing_cabinet_K-9 $:Shredder_(jammed) l:archivist_archive + e a')
    F('shaw', 'q h b t $:Shaw_service_medal $:Family_photo_(Shaw) l:shaw_final + * e')
    F('comms', 'q Q 2 h c C $:Dish_alignment_readout $:Dispatch_handset l:varga_comms + e a')
    F('boardroom', '!@.5,.75 q Q h 2 c $:Boardroom_gavel $:Quarterly_projection_slide l:sable_board + + * e e a a i')
    F('bar', '$:Single_malt_(1,000_years) u &')
    F('gallery', 'q h Q c $:Monitor_wall_remote l:moss_gallery + e')
    F('downline', 'q h Q c $:Down-line_signal_box_(executive) + e')
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'walls': {'u': 'woodpanel'},
    'zones': {'cubicles': {'wall': 'glassoffice'}, 'hr': {'wall': 'glassoffice'}, 'shaw': {'wall': 'glassoffice'},
              'boardroom': {'wall': 'boardportrait'}},
    'floors': {'carpet': 'boardcarpet'},
    'decor': {'t': 'desk', 'K': 'plant'},
}

DECK = {
    'deck': N, 'title': 'Hostile Takeover', 'place': 'Executive Deck', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': "Gorgon's liaison office, where the real contract is kept.",
    'intro': {
        'objective': "Find the real contract in Gorgon's records.\nThe Liaison's office is somewhere on this deck.",
        'tips': tips('Managers call others to them. Take them out first.',
                     'Managers rally the others. Drop them first.',
                     'Managers rally the others. Drop them first, and from range.'),
        'music': 'braam_3',
    },
    'outro': {'heading': 'DECK 08 OF 12 CLEARED', 'body': "Part Two is closed. Buck has the contract and the truth in it. Below the ship, the drill is still turning.",
              'tease': 'Deck 09: Deep Pockets. Mining Operations.', 'music': 'braam_4', 'line': 'core:deck_clear'},

    'legend': {
        'floor': '.',
        'walls': walls({
            'u': {'tex': 'bridge'}, 'q': {'tex': 'crew'}, 'n': {'tex': 'console'}, 'c': {'tex': 'pooltile'}, 'j': {'tex': 'shelf'},
            'J': usewall('relay', 'relay', [.5, .8, 1], '#5ab0ff', after='relayon'),
            'M': usewall('screenM', 'monitors', [.6, .8, 1], '#9ad8ff', after='screenC', after_use='monitorsAgain'),
            'E': usewall('term', 'hrTerminal', [.8, 1, .6], '#b8ff4a', after='term', after_use='hrAgain'),
        }),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'visor', '5': 'galleryDown', '6': 'board'},
        'objects': objects({'q': {'enemy': 'manager', 'min': 0}, 'Q': {'enemy': 'manager', 'min': 2}, '2': {'enemy': 'manager', 'min': 3},
                            '!': {'enemy': 'liaison', 'min': 0}, '?': {'item': 'visor'}, ';': {'item': 'contract'}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'visor': {'tex': 'researchdoor', 'needs': {'flag': 'visor'}, 'denied': 'RECORDS ARCHIVE. THE DOOR HAS NO HANDLE YOU CAN SEE.', 'map': '#b8a0ff'},
        'board': {'tex': 'masterdoor', 'needs': {'all': [{'flag': 'comms'}, {'flag': 'contract'}]},
                  'denied': 'BOARDROOM. IN SESSION. BRING THE CONTRACT, AND GET THE LINE TO DISPATCH UP.', 'map': '#ffd27a'},
        'galleryDown': {'tex': 'bulkhead', 'needs': {'flag': 'liaisonDown'}, 'denied': 'OBSERVATION GALLERY. MEETING IN PROGRESS.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'visor': False, 'contract': False, 'comms': False, 'hrTerminal': False, 'monitors': False,
                        'liaisonSeen': False, 'liaisonDown': False, 'arenaRed': False},
              'counters': {'relays': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_exec', 5)),
                                           objective("Find Sable's office. The lobby is ahead.", 7)]},
        r_floorplan('floorplan'),
        r_enter('lobby', later(1, say('moss_lobby', 4)), objective('The Liaison Suite needs a blue card. Try the offices below the platform.')),
        {'on': {'event': 'use', 'target': 'hrTerminal'}, 'do': [
            {'setTile': 'after'}, setf('hrTerminal'), {'sfx': 'beep'},
            {'msg': 'HR RECORD: B. HAMMERSMITH. STATUS: INDEPENDENT CONTRACTOR. BENEFITS: NONE. NEXT OF KIN: N/A.'},
            later(2.4, say('hr', 3))]},
        {'on': {'event': 'use', 'target': 'hrAgain'}, 'do': [{'msg': 'YOUR FILE IS UNCHANGED.'}]},
        r_ambush('cubicles', 'cubicles', 3),
        r_pickup('keyB', say('blue', 2), objective('The Liaison Suite is down the stairs from the lobby.')),
        r_pickup('visor', say('visor', 3), later(3.2, say('moss_visor', 4)), objective('The Records Archive is below the suite.'), {'autosave': 'events'}),
        r_denied('visor', say('moss_archive', 3)),
        r_pickup('contract', *([{'scene': 'contract'}, later(.3, say('moss_contract', 6))] if ENGINE_113 else   # Dec 21: Buck reads his file
                               [say('contract', 3.4), later(3.6, say('moss_contract', 6))]),
                 {'achieve': 'hb.fine_print'}, {'autosave': 'events'}),
        r_pickup('keyY', say('yellow', 2), objective('The Wellness Spa is off the lobby. The comms are past it.')),
        r_ambush('spa', 'spa', 2.5), r_ambush('archive', 'archive', 3),
        r_counted_use('relay', 'relays', 3, 'comms',
                      each=[{'msg': 'COMMS RELAY ONLINE: {relays} OF 3'}],
                      done=[{'msg': 'COMMS RESTORED. ONE INCOMING MESSAGE.'}, {'sfx': 'intercom'}, later(1.4, say('dispatch_comms', 6)),
                            later(8, say('comms_on', 3)), objective('The Boardroom is down the stairs from the Comms Array.'),
                            {'ambush': 'comms', 'delay': 3}, {'autosave': 'events'}]),
        r_denied('board', say('moss_board', 4)),
        r_enter('boardroom', {'set': 'arenaRed', 'value': True}),
        *r_boss('liaison', 'liaisonSeen', 'liaisonDown',
                sight=[voiced('sable_sit', 'A SMOOTH VOICE: "MR. HAMMERSMITH. THANK YOU FOR COMING IN. PLEASE, SIT."', 3.2), later(2.5, say('boss_liaison', 2.6)),
                       objective('Put the Liaison down.')],
                kill=[{'scene': 'liaison_payoff'},   # the payoff scene says payoff_liaison
                       later(2.6, say('moss_liaisondown', 4)),
                      objective('The Observation Gallery is past the boardroom. So is the down line.')]),
        {'on': {'event': 'use', 'target': 'monitors'}, 'do': [
            {'setTile': 'after'}, setf('monitors'), {'sfx': 'static'},
            {'msg': 'EVERY MONITOR SHOWS THE SAME THING: THE DRILL SHAFT, AND SOMETHING SINGING AT THE BOTTOM OF IT.'},
            later(3, say('monitors', 3)), later(6.4, say('moss_monitors', 5))]},
        {'on': {'event': 'use', 'target': 'monitorsAgain'}, 'do': [{'msg': 'THE SINGING IS LOUDER WITH THE SOUND OFF.'}]},
        r_enter('downline', say('downline', 3), objective('Break the glass and pull the departure lever.'), {'ambush': 'downline', 'delay': 2}),
        *r_exit(),
    ],
    'ambushes': {
        'cubicles': {'zones': ['cubicles'], 'spawns': ['manager', 'husk', 'husk']},
        'spa': {'zones': ['spa'], 'spawns': ['manager', 'bloater', 'husk']},
        'archive': {'zones': ['archive'], 'spawns': ['lurker', 'manager', 'crawler']},
        'comms': {'zones': ['comms', 'spa'], 'spawns': ['manager', 'husk', 'spitter', 'manager']},
        'downline': {'zones': ['downline', 'gallery'], 'spawns': ['manager', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'flag': 'visor'}, 'to': {'item': 'visor'}},
        {'until': {'flag': 'contract'}, 'to': {'item': 'contract'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'comms'}, 'to': {'nearestUse': 'relay'}},
        {'until': {'flag': 'liaisonDown'}, 'to': {'enemy': 'liaison'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        'liaison_payoff': payoff(0.55, 'DISMISSED', 'payoff_liaison'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.fine_print', name='Fine Print', points=10, desc='Find the real contract in the Records Archive.',
             earned='Read it. Wish you hadn\'t.', rule=True, line=None),
        dict(id='hb.severance_package', name='Severance Package', points=10, desc='Beat the Liaison.',
             earned='Corwin Sable, let go.', on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'liaison'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['RELAY', '#5ab0ff'], ['MONITORS', '#9ad8ff'], ['FLOOR PLAN', '#5ff6ff']],
}

LINES = {
    'start': "Executive deck. Carpet's nicer. Smell's the same.",
    'floorplan': "Gorgon's plan says the boardroom is a chapel. Close enough.",
    'hr': "No next of kin. Accurate.",
    'blue': 'Blue card. The suite.',
    'visor': "Sable's glasses. Everything looks different. Worse, mostly.",
    'contract': "Supplementary biomass. That's us. That's the crew. That's me.",
    'yellow': "Yellow. The spa. Of course there's a spa.",
    'comms_on': "Commission revised. Real funny.",
    'boss_liaison': "I'm not here to sign anything.",
    'payoff_liaison': "Your contract's terminated.",
    'monitors': "That's where we're going. Isn't it.",
    'downline': "Down to the mine. Down to whatever's singing.",
}
MOSS = {
    'moss_exec': "The executive deck. Sable lived up here. Didn't come down much, even before.",
    'moss_lobby': "Sable's suite is below the lobby. Blue card. HR kept spares in the cubicles.",
    'moss_visor': "He wore those all the time. Said the archive door only opens for people who can see it.",
    'moss_archive': "That's the archive. You won't find a handle unless you see like Sable.",
    'moss_contract': "Supplementary biomass. They sent us here to feed it, Buck. All of us. The crew, the miners. And you.",
    'moss_board': "Boardroom's sealed. Bring the contract, and get the comms back up. Three relays.",
    'moss_liaisondown': "That's the end of Sable. He'd have filed a complaint.",
    'moss_monitors': "The drill went down through Ruin's crust and found that. It's been calling up the shaft ever since.",
}
DISPATCH = {
    'dispatch_comms': "Agent Hammersmith. The client has reviewed your progress. Please disregard any documents you may have found. Your commission has been revised.",
}
# Engine 1.12's new speakers (devkit.voiced): spoken with HB_ENGINE=1.12, HUD text otherwise. Recorded by voice/dev_vo.py.
VOICED = {
    'sable_sit': ('sable', 'Mister Hammersmith. Thank you for coming in. Please, sit.'),
}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}

LOGS = [
    ('receptionist_welcome', 'RECEPTION // RECORDED GREETING',
     "Welcome to the Executive Deck of the Brimstone Maiden, a Gorgon Consolidated vessel. Please wait to be seen. Your time is valuable to us. Your patience is appreciated."),
    ('sable_welcome', 'CORWIN SABLE, GORGON LIAISON',
     "To the crew. I know these are hard days. Gorgon is aware of the situation and a recovery team is on its way. In the meantime, please continue your duties. Everything is proceeding as planned."),
    ('hr_memo', 'HUMAN RESOURCES',
     "Reminder. Crew who report hearing singing should be logged as fatigued, not ill. Fatigue is not a covered condition. Please do not use the word Choir in official reports."),
    ('intern_cubicles', 'INTERN P. LANG',
     "Day nine. Nobody's come up from below in a week, but the targets still update every morning. Someone's still hitting them. The numbers are going up. I don't think it's us."),
    ('volkov_spa', 'TECH S. VOLKOV',
     "Came up to fix the spa's steam line. Executives. The ship's falling apart and the spa has to be eucalyptus. I left a relay half wired in the wall. Someone else can finish it."),
    ('sable_suite', 'CORWIN SABLE, GORGON LIAISON',
     "Personal note. The visor works. When I wear it I can see the archive door, and the text under the text. I can see what they really sent us here for. I'm not sure I want to take it off."),
    ('archivist_archive', 'RECORDS ARCHIVE // INDEX',
     "File K-9. Contract between Gorgon Consolidated and the Brimstone Maiden crew. Schedule C: supplementary biomass. See also: the 2,800 relief miners, consignment, delivery on arrival."),
    ('shaw_final', 'FIRST OFFICER K. SHAW',
     "Captain Varga went down the shaft this morning. She said she wanted to see it for herself. She hasn't called. I'm the ranking officer now, and I'm going down after her. If you're Gorgon, you knew. If you're not, run."),
    ('varga_comms', 'CAPT. I. VARGA',
     "Brimstone Maiden to Gorgon Dispatch. The cargo isn't cargo. The drill found something under Ruin and it's awake. Requesting evacuation. Dispatch, respond. Dispatch, please respond."),
    ('sable_board', 'CORWIN SABLE, GORGON LIAISON',
     "Minutes of the final board meeting. Present: myself. Agenda: delivery. Motion to proceed carried, one vote to none. It's very warm in here now. I don't think I'll need the visor anymore."),
    ('moss_gallery', 'MOSS',
     "I come up here sometimes to look at the monitors. They all show the shaft. I know it's calling. I know it knows my name. I just want to be the one who decides when I answer."),
]

# Dec 21 (engine 1.13): Buck reads his own file, and the End of Part Two movie (scenes_dev.py)
SCENES_113 = ENGINE_113
if ENGINE_113:
    DECK['cutscenes'].update(contract=scenes_dev.contract((46.5, 35.5)), part2=scenes_dev.part2())   # the contract lies at the archive's (.5, .3)
    DECK['outro']['movie'] = 'part2'
    LINES.update({'buck_part2a': "Then they can come and collect it.",
                  'buck_part2b': "Supplementary. I've been called worse. Never in writing."})
    MOSS.update({'moss_part2a': "Biomass. They wrote us down like inventory. Shaw. Varga. Me. You.",
                 'moss_part2b': "Buck. There's singing on the radio again. Ignore it. I am."})
    DISPATCH.update({'dispatch_part2': "Agent Hammersmith. Records show you opened a confidential personnel file. Your classification is unchanged. Proceed to Mining Operations."})
    VOICED.update({'nine_part2': ('nine', "Collateral in transit.")})
    SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
    ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}
