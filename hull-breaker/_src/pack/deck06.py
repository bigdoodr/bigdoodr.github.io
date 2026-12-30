"""Deck 06, Overtime (Engineering Core). Early playtest build. Engine 1.8 vocabulary.

Progression: download the floor plan in the concourse, go through the Turbine Hall to Moss's workshop and meet Moss
through the glass (she slides out the blue card; with engine 1.13 she comes out, limping, and hands it over), open the Reactor Ring, seat the three fuel rods (Reactor Control, the
Fuel Rod Store, the Heat Exchangers) to bring the switchgear back, take the yellow card in the Switchgear room, open the
Power Loader Bay from Reactor Control and put the Foreman down, then take the down line. The Arc Welder prototype is
in the Welding Shop, off the Break Room.

Stand-ins (DEV_DECKS.md): welders and the Foreman fight like husks and brutes; the Arc Welder is a flag item; Moss is a
voice behind glass, not a character on screen.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 6


def build_level():
    lv = Level(94, 60, seed=6)
    R = lv.room
    R('platform', 'TRAM PLATFORM G', 0, 0, 20, 5, 'h', 2, COOL)
    R('concourse', 'ENGINEERING CONCOURSE', 1, 0, 14, 9, 'p', 2, AMBER)
    R('turbine', 'TURBINE HALL', 2, 0, 16, 10, 'p', 2, EMBER)
    R('workshop', "MOSS'S WORKSHOP", 3, 0, 12, 8, '=', 4, GOLD)
    R('tanaka', "TANAKA'S OFFICE", 4, 0, 6, 5, '=', 4, AMBER, secret=True)
    R('breakroom', 'BREAK ROOM', 0, 1, 12, 8, 'q', 4, WARD)
    R('ring', 'REACTOR RING', 1, 1, 16, 10, 'r', 2, EMBER)
    R('rodstore', 'FUEL ROD STORE', 2, 1, 12, 8, 'r', 2, SICK)
    R('exchangers', 'HEAT EXCHANGERS', 3, 1, 14, 9, 'p', 2, EMBER, dark=True)
    R('volkov', "VOLKOV'S BUNK", 4, 1, 6, 5, 'q', 4, AMBER, secret=True)
    R('welding', 'WELDING SHOP', 0, 2, 14, 9, 'h', 2, EMBER)
    R('control', 'REACTOR CONTROL', 1, 2, 14, 9, 'n', 2, WARD)
    R('switchgear', 'SWITCHGEAR', 2, 2, 12, 8, 'p', 2, STEEL, dark=True)
    R('storage', 'PARTS CAGE', 3, 2, 6, 5, '=', 2, AMBER, secret=True)
    R('slag', 'SLAG PIT', 0, 3, 6, 5, 'h', 2, EMBER, secret=True)
    R('loaderbay', 'POWER LOADER BAY', 1, 3, 16, 11, 'h', 2, [1, .75, .45])
    R('downline', 'TRAM PLATFORM G // DOWN LINE', 2, 3, 14, 5, 'h', 2, COOL)

    L = lv.link
    L('platform', 'concourse', 'D', name='ENGINEERING ACCESS')
    L('concourse', 'turbine', 'D'); L('turbine', 'workshop', 'D', name='WORKSHOP PASSAGE')
    L('concourse', 'ring', '1', name='RING STAIRS')                # blue
    L('breakroom', 'ring', 'D', at='a'); L('ring', 'rodstore', 'D'); L('rodstore', 'exchangers', 'D')
    L('breakroom', 'welding', 'D'); L('ring', 'control', 'D')
    L('control', 'switchgear', '4', name='SWITCHGEAR CORRIDOR')    # live once the rods are seated
    L('control', 'loaderbay', '2', name='LOADER BAY RAMP')         # yellow
    L('loaderbay', 'downline', '5', name='DOWN-LINE STAIRS')       # once the Foreman is down
    L('workshop', 'tanaka', 'X', at='b'); L('exchangers', 'volkov', 'X', at='b')
    L('switchgear', 'storage', 'X', at='b'); L('welding', 'slag', 'X', at='b')

    lv.pillars('turbine', 'p', step=5, inset=3); lv.pillars('ring', 'r', step=5, inset=3); lv.pillars('loaderbay', 'h', step=5, inset=3)
    x1, y1, x2, y2 = lv.rect['platform']
    for x in range(x1, x2 + 1): lv.G[y1 - 1][x] = 'T'
    x1, y1, x2, y2 = lv.rect['downline']
    for x in range(x1, x2 + 1): lv.G[y2 + 1][x] = 'T'

    U = {}
    lv.use('concourse', 'F', 'n', .3); lv.use('concourse', 'Q', 'e', .5)
    U['moss'] = lv.use('workshop', 'G', 'e', .5)
    for z, side in (('control', 'w'), ('rodstore', 's'), ('exchangers', 'e')): lv.use(z, 'J', side, .5)
    lv.use('ring', 'Q', 'n', .2); lv.use('control', 'Q', 'e', .5); lv.use('loaderbay', 'Q', 'w', .5)
    lv.use('breakroom', 'E', 'w', .5)
    lv.use('downline', 'L', 'e', .5)
    lv.paint('turbine', 's', 'n', (.5,)); lv.paint('loaderbay', 'b', 'e', (.5,)); lv.paint('welding', 'b', 'w', (.5,))
    lv.vents()

    F = lv.fill
    F('platform', '@@.12,.5 h c k $:Platform_shift_clock l:tanaka_platform + e')
    F('concourse', 'q h C k t $:Union_notice_board $:Hard_hat_rack l:dunleavy_overtime + a e')
    F('turbine', 'q Q h 2 c C x K K O O $:Turbine_blade_(cracked) $:Lockout_tag l:volkov_turbine + * e a')
    F('workshop', 'h t t K $:Radio_set_(warm) $:Coffee_mug_(MOSS) l:moss_workshop + e a')
    F('tanaka', '$:Chief_engineer_hard_hat u o &')
    F('breakroom', 'q h Q k t t b $:Vending_machine_(dark) $:Birthday_cake_(old) l:dunleavy_break + e')
    F('ring', 'q Q 2 h H c x O O $:Reactor_dome_viewport $:Radiation_dosimeter l:tanaka_ring + + e a')
    F('rodstore', 'q Q h c K K $:Fuel_rod_crane_hook l:volkov_rods + e')
    F('exchangers', 'q Q 2 h c C x O $:Steam_gauge_(redlined) $:Exchanger_coil_tag l:tanaka_heat * e a')
    F('volkov', '$:Volkov_pinup_calendar & %')
    F('welding', 'q Q 2 h K t ?@.5,.5 $:Welding_mask $:Spark_screen l:volkov_welder + e a')
    F('slag', '$:Slag_ingot o *')
    F('control', 'q Q h C 2 t t k $:SCRAM_button_(pressed) $:Control_rod_display l:sable_overtime + e a')
    F('switchgear', 'q Q 2 h x >@.5,.5 $:Breaker_panel_7B l:tanaka_switch + e')
    F('storage', '$:Spare_power_cell u a a')
    F('loaderbay', '!@.5,.5 q Q 2 h c K K O O $:Power_loader_(empty) $:Foreman_clipboard l:dunleavy_loader + + * e e a a i')
    F('downline', 'q h Q c $:Down-line_signal_box_(engineering) + e')
    return lv, U


lv, USES = build_level()
MOSS_FRONT = (USES['moss'][0] - 1, USES['moss'][1])   # Moss's window is on the workshop's east wall: the card lands west of it
MEET_DROP = (USES['moss'][0] - 3, USES['moss'][1])    # engine 1.13: the card lands where Buck stands in the scene

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'zones': {'turbine': {'wall': 'turbine'}, 'concourse': {'wall': 'conduit'}, 'exchangers': {'wall': 'conduit'},
              'switchgear': {'wall': 'breakercab'}},
    'floors': {'grating': 'treadplate'},
    'decor': {'K': 'toolcart'},
}

DECK = {
    'deck': N, 'title': 'Overtime', 'place': 'Engineering Core', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Something has clocked in at the reactor and it is not on the payroll.',
    'intro': {
        'objective': 'Find Moss. She says she is in a workshop past the Turbine Hall.\nThe reactor is running hot.',
        'tips': tips('Welders keep their torches. Close the distance fast.',
                     'Welders hit hard up close. Take an arm and the torch goes with it.',
                     'Welders come in pairs here. Use doorways.'),
        'music': 'braam_3',
    },
    'outro': {'heading': 'DECK 06 OF 12 CLEARED', 'body': "The reactor holds. Moss " + ('limps back behind' if ENGINE_113 else 'stays behind') + " her glass. Buck rides down toward Security, where Pruitt locked the ship and then went quiet.",
              'tease': 'Deck 07: Lockdown. Security and Brig.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({
            'q': {'tex': 'crew'}, 'r': {'tex': 'reactor'}, 'n': {'tex': 'console'},
            'G': usewall('labglass', 'mossWindow', [1, .85, .5], '#ffd27a', after='labglass', after_use='mossAgain'),
            'J': usewall('junction', 'rod', [.6, 1, .6], '#7dff7a', after='junctionon'),
            'E': usewall('term', 'vending', [1, .5, .3], '#ff8c4a', after='term', after_use='vendingAgain'),
        }),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'reactor', '5': 'loaderDown'},
        'objects': objects({'q': {'enemy': 'welder', 'min': 0}, 'Q': {'enemy': 'welder', 'min': 2}, '2': {'enemy': 'welder', 'min': 3},
                            '!': {'enemy': 'foreman', 'min': 0}, '?': {'item': 'arcwelder'}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'reactor': {'tex': 'pwr', 'needs': {'flag': 'reactor'}, 'denied': 'SWITCHGEAR DARK. SEAT THE FUEL RODS FIRST.', 'map': '#7dff7a'},
        'loaderDown': {'tex': 'bulkhead', 'needs': {'flag': 'foremanDown'}, 'denied': 'DOWN LINE. HELD FOR THE SHIFT FOREMAN.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'metMoss': False, 'reactor': False, 'arcwelder': False, 'foremanSeen': False, 'foremanDown': False,
                        'vending': False, 'arenaRed': False},
              'counters': {'rods': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_hello', 5)),
                                           objective('Find Moss in her workshop, past the Turbine Hall.', 7)]},
        r_floorplan('floorplan'),
        r_enter('turbine', later(1, say('moss_turbine', 4))),
        r_enter('workshop', objective('Moss is behind the glass on the far wall.'), later(.6, say('moss_glass', 3))),
        {'on': {'event': 'use', 'target': 'mossWindow'}, 'do': [
            setf('metMoss'),
            *([{'setTile': 'after'}, {'scene': 'moss_meet'},   # Dec 21 (engine 1.13): she comes out, limping, and hands him the card (scenes_dev.py)
               later(.2, {'drop': 'keyB', 'cell': list(MEET_DROP)}, {'sfx': 'key'}), later(.6, say('met_moss', 3))]
              if ENGINE_113 else
              [{'sfx': 'intercom'}, {'setTile': 'after'},
               {'msg': 'MOSS, THROUGH THE GLASS: "Don\'t. I\'ve been down here a long time. Trust me, you don\'t want to see me."'},
               later(3.6, {'msg': 'MOSS: "Blue card. Reactor Ring. Seat three rods before the core cooks us both."'}),
               later(3.8, {'drop': 'keyB', 'cell': list(MOSS_FRONT)}, {'sfx': 'key'}),
               later(7, say('met_moss', 3))]),
            objective('Open the Reactor Ring from the concourse. Seat the three fuel rods.'), {'autosave': 'events'}]},
        {'on': {'event': 'use', 'target': 'mossAgain'}, 'do': [{'msg': 'MOSS: "Go. I\'ll be on the radio."'}]},
        r_pickup('keyB', say('blue', 2)),
        r_ambush('ring', 'ring', 3), r_ambush('exchangers', 'exchangers', 2.5), r_ambush('welding', 'welding', 2),
        r_enter('control', later(.8, say('moss_rods', 4))),
        r_counted_use('rod', 'rods', 3, 'reactor',
                      each=[{'msg': 'FUEL ROD SEATED: {rods} OF 3'}],
                      done=[{'msg': 'REACTOR STABLE. SWITCHGEAR LIVE.'}, {'sfx': 'powerup'}, say('reactor_on', 2.4), later(2.6, say('moss_reactor', 4)),
                            objective('The Switchgear room is off Reactor Control. The yellow card should be there.'), {'ambush': 'reactor', 'delay': 3}, {'autosave': 'events'}]),
        r_denied('reactor', say('moss_switch', 3)),
        r_pickup('arcwelder', say('welder', 3), later(3.2, say('moss_welder', 4)), {'autosave': 'events'}),
        r_pickup('keyY', say('yellow', 2), later(2.4, say('moss_loader', 4)), objective('The Power Loader Bay ramp is in Reactor Control.')),
        r_enter('loaderbay', {'set': 'arenaRed', 'value': True}),
        *r_boss('foreman', 'foremanSeen', 'foremanDown',
                sight=[{'msg': 'THE LOADER\'S SPEAKER: "SHIFT\'S NOT OVER. NOBODY CLOCKS OUT."'}, later(2.5, say('boss_foreman', 2.6)),
                       objective('Put the Foreman down.')],
                kill=[{'scene': 'foreman_payoff'},   # the payoff scene says payoff_foreman
                       later(2.6, say('moss_foremandown', 4)),
                      objective('The down line is past the loader bay.')]),
        {'on': {'event': 'use', 'target': 'vending'}, 'do': [
            {'setTile': 'after'}, setf('vending'), {'sfx': 'clank'}, {'msg': 'OUT OF ORDER. IT TAKES YOUR COIN ANYWAY.'}, later(1.6, say('vending', 3))]},
        {'on': {'event': 'use', 'target': 'vendingAgain'}, 'do': [{'msg': 'STILL OUT OF ORDER.'}]},
        r_enter('downline', say('downline', 3), objective('Break the glass and pull the departure lever.'), {'ambush': 'downline', 'delay': 2},
                later(4, say('dispatch_memo', 6))),
        *r_exit(),
    ],
    'ambushes': {
        'ring': {'zones': ['ring'], 'spawns': ['welder', 'husk', 'crawler']},
        'exchangers': {'zones': ['exchangers'], 'spawns': ['welder', 'spitter', 'husk']},
        'welding': {'zones': ['welding'], 'spawns': ['welder', 'welder', 'crawler']},
        'reactor': {'zones': ['control', 'ring'], 'spawns': ['welder', 'husk', 'brute', 'welder']},
        'downline': {'zones': ['downline'], 'spawns': ['welder', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'flag': 'metMoss'}, 'to': {'use': 'mossWindow'}},
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'flag': 'reactor'}, 'to': {'nearestUse': 'rod'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'foremanDown'}, 'to': {'enemy': 'foreman'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        **({'moss_meet': scenes_dev.moss_meet(USES['moss'], (71, 9), lv.rect['workshop'])} if ENGINE_113 else {}),
        'foreman_payoff': payoff(0.8, 'LAID OFF', 'payoff_foreman'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.get_away_from_my_collateral', name='Get Away From My Collateral', points=10, desc='Beat the Foreman.',
             earned='The Foreman, off the clock.', on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'foreman'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['FUEL ROD', '#7dff7a'], ['MOSS', '#ffd27a'], ['FLOOR PLAN', '#5ff6ff']],
}

LINES = {
    'start': "Engineering. Smells like overtime.",
    'floorplan': "Gorgon's plan shows this all as office space. Sure it does.",
    'met_moss': "Fine. Keep your secrets, Moss.",
    'blue': 'Blue card. Reactor Ring.',
    'reactor_on': "Core's stable. That's a first.",
    'welder': "Arc welder. Doesn't say don't point it at things.",
    'yellow': "Yellow. Loader bay.",
    'boss_foreman': "Your shift's over, pal.",
    'payoff_foreman': "Clocked out.",
    'vending': "Gorgon even repossesses the vending machines.",
    'downline': "Next stop, Security. Can't wait.",
}
MOSS = {
    'moss_hello': "Buck. You made it to Engineering. My workshop's past the Turbine Hall. Come find me.",
    'moss_turbine': "Turbines are dead. The things in here aren't. Keep moving.",
    'moss_glass': "I'm behind the glass. Use the window. Don't try the door.",
    'moss_rods': "Three rod sockets. One here, one in the store, one in the heat exchangers.",
    'moss_reactor': "Core temperature's falling. Switchgear's live. Yellow card's in there somewhere.",
    'moss_switch': "No power to the switchgear till those rods are in.",
    'moss_welder': "Volkov built that. He'd want somebody to use it.",
    'moss_loader': "Loader bay's down the ramp from Control. Something's still driving the big loader.",
    'moss_foremandown': "Dunleavy. He ran the loader crew. He was a good boss. Go, Buck. Down line's past the bay.",
}
# Dec 21: Moss in person (moss_meet, engine 1.13): her own voice, clean, not through the radio (voice/dev_vo.py)
MOSS_LIVE = {
    'moss_meet1': "Buck Hammersmith. You're taller than you sound on the radio.",
    'moss_meet2': "Caught it on a loader. It's nothing.",
    'moss_meet3': "Blue card. Reactor Ring. Seat three rods before the core cooks us both. I'll keep the doors talking to you.",
}
if ENGINE_113:   # the scene's own lines, only in the 1.13 build
    LINES.update({'buck_meet1': "What's with the leg?", 'buck_meet2': "Stay off that leg."})
    MOSS['moss_meet0'] = "Hold on. Still me. Still the orange suit. Don't shoot."
else:
    MOSS_LIVE = {}
DISPATCH = {
    'dispatch_memo': "Agent Hammersmith. Overtime for this sector is not approved. Your hours are being reviewed.",
}
SPEAKERS = {**{k: 'moss' for k in {**MOSS, **MOSS_LIVE}}, **{k: 'dispatch' for k in DISPATCH}}
ALL_LINES = {**LINES, **MOSS, **MOSS_LIVE, **DISPATCH}

LOGS = [
    ('tanaka_platform', 'CHIEF ENGINEER B. TANAKA',
     "Engineering, this is Tanaka. Medical says don't let anybody up from the vaults. Fine. Nobody goes down the line either. We hold the core and we wait for the relief team. That's the job."),
    ('dunleavy_overtime', 'SHIFT FOREMAN G. DUNLEAVY',
     "Loader crew, listen. Gorgon wants the cargo moved by the end of the shift, and the shift doesn't end until it's moved. I know. I know. Double time, on me. Just keep your hands inside the cage."),
    ('volkov_turbine', 'TECH S. VOLKOV',
     "Turbine three cracked a blade at oh-two-hundred. I tagged it out. At oh-three-hundred someone took the tag off and spun it back up. Nobody on the crew did it. I asked all of them. Some of them answered."),
    ('moss_workshop', 'MOSS',
     "Note to self. Keep the door welded. Keep the radio warm. If anybody comes down, talk to them through the glass. Don't let them see. Don't let them see."),
    ('dunleavy_break', 'SHIFT FOREMAN G. DUNLEAVY',
     "Happy birthday, Kenji. Sorry about the cake. We'll do a real one when the relief team's here. Hey. Hey, who left the loader running?"),
    ('tanaka_ring', 'CHIEF ENGINEER B. TANAKA',
     "Pulled three rods to cool her down. Put them where I could reach them. If you're reading this and the core's hot, put them back. Control, the store, the heat exchangers. One each."),
    ('volkov_rods', 'TECH S. VOLKOV',
     "The rod store's warm. It's never warm. The dosimeter says normal. The walls say otherwise. I can hear the pipes breathing."),
    ('tanaka_heat', 'CHIEF ENGINEER B. TANAKA',
     "Heat exchangers are running backward. Something is pulling heat out of the core and sending it downward. Down is the drill shaft. Down is Ruin."),
    ('volkov_welder', 'TECH S. VOLKOV',
     "Arc welder, mark two. Fuses steel at ten meters. Fuses other things too. I'm leaving it on the bench. If I come back wrong, use it on me."),
    ('sable_overtime', 'CORWIN SABLE, GORGON LIAISON',
     "Memo to Engineering. Recovery hours are not billable. Any crew member who stops work without authorization will be considered to have resigned. The loaders will continue."),
    ('tanaka_switch', 'CHIEF ENGINEER B. TANAKA',
     "Yellow card's in the switchgear. I locked myself in the cage with it. Dunleavy's out there in the big loader. He keeps saying the shift's not over. He keeps saying my name."),
    ('dunleavy_loader', 'SHIFT FOREMAN G. DUNLEAVY',
     "(The loader's speaker crackles.) Load the cargo. Load the cargo. Nobody clocks out. Everybody's inside now, and it's warm, and the shift never has to end."),
]

SCENES_113 = ENGINE_113   # Dec 21: Moss in person (scenes_dev.py) needs engine 1.13
