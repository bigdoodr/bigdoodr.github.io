"""Deck 09, Deep Pockets (Mining Operations). Early playtest build (Part Three: rougher). Engine 1.8 vocabulary.

Progression: floor plan in Ore Processing; blue card in the Miner Dorms (below the platform); open the Crew Lift from
Ore Processing; Drill Control and the Assay Lab beyond it hold the Mining Laser prototype and the yellow card; open
Tunnel 4 from the Crew Lift; restart the drill at three bore valves (the Smelter, Tunnel 4 and the Haul Road) so it cuts
into the nest under Burrower Flats; put the Matriarch down; ride the drill-head lift down.

Stand-ins (DEV_DECKS.md): burrowers and the Matriarch fight like crawlers and brutes (they should hunt by sound from
under the floor); the Mining Laser is a flag item.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 9
DUST = [1, .8, .6]


def build_level():
    lv = Level(94, 60, seed=9)
    R = lv.room
    R('platform', 'TRAM PLATFORM K', 0, 0, 16, 5, 'h', 2, COOL)
    R('oreproc', 'ORE PROCESSING', 1, 0, 14, 9, 'p', 2, DUST)
    R('smelter', 'SMELTER', 2, 0, 14, 9, 'h', 2, EMBER)
    R('slagheap', 'SLAG HEAP', 3, 0, 6, 5, 'x', 5, EMBER, secret=True)
    R('dorms', 'MINER DORMS', 0, 1, 12, 8, 'q', 4, WARD, dark=True)
    R('lift', 'CREW LIFT', 1, 1, 12, 8, 'h', 2, STEEL)
    R('drillctl', 'DRILL CONTROL', 2, 1, 14, 9, 'n', 2, AMBER)
    R('assay', 'ASSAY LAB', 3, 1, 12, 8, 'c', 3, LAB)
    R('cache', "PROSPECTOR'S CACHE", 0, 2, 6, 5, 'x', 5, DUST, secret=True)
    R('tunnels', 'TUNNEL 4', 1, 2, 14, 9, 'x', 5, DUST, dark=True)
    R('flats', 'BURROWER FLATS', 2, 2, 16, 10, 'x', 5, [.9, .7, .5])
    R('haulroad', 'HAUL ROAD', 3, 2, 14, 9, 'x', 5, DUST)
    R('vein', 'GOLD VEIN', 4, 2, 6, 5, 'x', 5, GOLD, secret=True)
    R('nest', 'THE NEST', 2, 3, 16, 10, 'x', 5, FLESH, dark=True)
    R('drillhead', 'DRILL-HEAD LIFT', 3, 3, 12, 6, 'h', 2, COOL)

    L = lv.link
    L('platform', 'oreproc', 'D'); L('oreproc', 'smelter', 'D')
    L('platform', 'dorms', 'D', name='DORM STAIRS')
    L('oreproc', 'lift', '1', name='LIFT GATE')                      # blue
    L('lift', 'drillctl', 'D'); L('drillctl', 'assay', 'D')
    L('lift', 'tunnels', '2', name='TUNNEL 4 MOUTH')                 # yellow
    L('tunnels', 'flats', 'D'); L('flats', 'haulroad', 'D')
    L('flats', 'nest', '4', name='BORE HOLE')                        # the drill opens it
    L('nest', 'drillhead', '5', name='LIFT CAGE')                    # once the Matriarch is down
    L('smelter', 'slagheap', 'X', at='b'); L('dorms', 'cache', 'X', at='b'); L('haulroad', 'vein', 'X', at='b')

    lv.pillars('flats', 'x', step=5, inset=3); lv.pillars('nest', 'x', step=5, inset=3); lv.pillars('tunnels', 'x', step=4, inset=2)
    x1, y1, x2, y2 = lv.rect['platform']
    for x in range(x1, x2 + 1): lv.G[y1 - 1][x] = 'T'

    lv.use('oreproc', 'F', 'n', .3); lv.use('oreproc', 'Q', 'e', .3)
    for z, side in (('smelter', 'n'), ('tunnels', 'w'), ('haulroad', 'e')): lv.use(z, 'V', side, .5)
    lv.use('lift', 'Q', 'w', .5); lv.use('drillctl', 'Q', 'n', .5); lv.use('haulroad', 'Q', 's', .5)
    lv.use('drillhead', 'L', 'e', .5)
    lv.vents()

    F = lv.fill
    F('platform', '@@.12,.5 h c $:Ore_cart_(empty) l:foreman_shift + e')
    F('oreproc', 'q h C K K O $:Conveyor_belt_sign $:Ore_sample_(warm) l:geologist_ore + e a')
    F('smelter', 'q Q 2 h x O $:Crucible_ladle l:smelter_heat + * e')
    F('slagheap', '$:Fused_hard_hat u o')
    F('dorms', 'q h b b b <@.5,.5 $:Bunk_photo_(Ruin_sunrise) l:miner_dorms + e a')
    F('cache', '$:Prospector_pan & * a')
    F('lift', 'q h c $:Lift_safety_card + e')
    F('drillctl', 'q Q h C t t $:Drill_depth_counter $:Emergency_stop_(taped) l:geologist_depth + e a')
    F('assay', 'q h t ?@.5,.5 >@.5,.3 $:Core_sample_tray l:assay_choir + * e')
    F('tunnels', 'q Q 2 c C k $:Tunnel_marker_(4) l:miner_tunnel + e a')
    F('flats', 'q Q 2 c C x k $:Burrow_hole_cast l:geologist_burrow + + e a i')
    F('haulroad', 'q Q c 2 O K $:Haul_truck_tire $:Ore_scale_ticket l:sable_ore + * e a')
    F('vein', '$:Gold_nugget_(real) u %')
    F('nest', '!@.5,.6 q Q 2 c C $:Shed_carapace $:Egg_case_(cold) l:varga_nest + + * e e a a')
    F('drillhead', 'q h c $:Drill_bit_(worn) + e')
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'walls': {'x': 'rockface'},
    'zones': {'vein': {'wall': 'orevein'}, 'tunnels': {'wall': 'shoring'}, 'nest': {'wall': 'orevein'}},
    'floors': {'soil': 'gravel'},
    'decor': {'K': 'orecart', 't': 'drillbit'},
}

DECK = {
    'deck': N, 'title': 'Deep Pockets', 'place': 'Mining Operations', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'The drill platform and the tunnels it cut into Ruin.',
    'intro': {
        'objective': 'Restart the drill and cut down to whatever is nesting under the flats.\nThen take the drill-head lift down.',
        'tips': tips('Burrowers come up out of the floor. Keep moving.',
                     'Burrowers come up from below. Keep moving and watch the dirt.',
                     'Burrowers hunt by sound. Walk when you can.'),
        'music': 'braam_3',
    },
    'outro': {'heading': 'DECK 09 OF 12 CLEARED', 'body': 'The drill head drops. Below the mine the rock turns soft and warm, and the ship begins to change around Buck.',
              'tease': 'Deck 10: Gut Check. The Biomass Decks.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({'x': {'tex': 'caverock'}, 'q': {'tex': 'crew'}, 'n': {'tex': 'console'}, 'c': {'tex': 'clinic'},
                        'V': usewall('valve', 'bore', [1, .6, .3], '#ffb060', after='valveopen')}),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'bore', '5': 'nestDown'},
        'objects': objects({'q': {'enemy': 'burrower', 'min': 0}, 'Q': {'enemy': 'burrower', 'min': 2}, '2': {'enemy': 'burrower', 'min': 3},
                            '!': {'enemy': 'matriarch', 'min': 0}, '?': {'item': 'mininglaser'}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'bore': {'tex': 'hatch', 'needs': {'flag': 'drill'}, 'denied': 'SOLID ROCK. THE DRILL HAS TO CUT THROUGH FIRST.', 'map': '#ffb060'},
        'nestDown': {'tex': 'bulkhead', 'needs': {'flag': 'matriarchDown'}, 'denied': 'LIFT CAGE. SOMETHING IS HOLDING IT SHUT.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'mininglaser': False, 'drill': False, 'matriarchSeen': False, 'matriarchDown': False, 'arenaRed': False},
              'counters': {'bores': 0}},
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_mine', 5)), objective('Get into Ore Processing.', 7)]},
        r_floorplan('floorplan'),
        r_enter('oreproc', later(1, say('moss_lift', 4)), objective('The Crew Lift needs a blue card. The dorms are below the platform.')),
        r_pickup('keyB', say('blue', 2)),
        r_pickup('mininglaser', say('laser', 3), later(3.2, say('moss_laser', 4)), {'autosave': 'events'}),
        r_pickup('keyY', say('yellow', 2), objective('Tunnel 4 is below the Crew Lift. The drill needs three bore valves opened.')),
        r_ambush('tunnels', 'tunnels', 2.5), r_ambush('flats', 'flats', 3),
        r_counted_use('bore', 'bores', 3, 'drill',
                      each=[{'msg': 'BORE VALVE OPEN: {bores} OF 3'}],
                      done=[{'msg': 'DRILL RESTARTED. CUTTING.'},
                            *([{'scene': 'drill'}, later(.3, say('moss_drill', 4))] if ENGINE_113 else   # Dec 21: a look at the bore hole
                              [{'sfx': 'powerup'}, {'shake': .6}, say('drill_on', 2.4), later(2.6, say('moss_drill', 4))]), objective('The drill cut a hole in the floor of Burrower Flats.'),
                            {'ambush': 'drill', 'delay': 3}, {'autosave': 'events'}]),
        r_enter('nest', {'set': 'arenaRed', 'value': True}),
        *r_boss('matriarch', 'matriarchSeen', 'matriarchDown',
                sight=[{'msg': 'THE GROUND HEAVES. SOMETHING VERY LARGE TURNS TOWARD THE NOISE.'}, later(2.5, say('boss_matriarch', 2.6)),
                       objective('Put the Matriarch down.')],
                kill=[{'scene': 'matriarch_payoff'},   # the payoff scene says payoff_matriarch
                       later(2.6, say('moss_matriarchdown', 4)), objective('The drill-head lift is past the nest.')]),
        r_enter('drillhead', say('drillhead', 3), objective('Break the glass and pull the lift lever.'), {'ambush': 'drillhead', 'delay': 2},
                later(4, say('dispatch_memo', 6))),
        *r_exit(),
    ],
    'ambushes': {
        'tunnels': {'zones': ['tunnels'], 'spawns': ['burrower', 'burrower', 'crawler']},
        'flats': {'zones': ['flats'], 'spawns': ['burrower', 'burrower', 'husk', 'burrower']},
        'drill': {'zones': ['flats', 'haulroad'], 'spawns': ['burrower', 'brute', 'burrower', 'spitter']},
        'drillhead': {'zones': ['drillhead'], 'spawns': ['burrower', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'drill'}, 'to': {'nearestUse': 'bore'}},
        {'until': {'flag': 'matriarchDown'}, 'to': {'enemy': 'matriarch'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        'matriarch_payoff': payoff(0.9, 'DEPLETED', 'payoff_matriarch'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.strike_it_rich', name='Strike It Rich', points=10, desc='Beat the Matriarch.', earned='The Matriarch, evicted.',
             on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'matriarch'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['BORE VALVE', '#ffb060'], ['FLOOR PLAN', '#5ff6ff']],
}

LINES = {
    'start': "The mine. Gorgon's favorite place. Mine.",
    'floorplan': "Gorgon's plan stops at Tunnel 4. The tunnels don't.",
    'blue': 'Blue card. Crew lift.',
    'laser': "Mining laser. Cuts rock. Cuts anything.",
    'yellow': 'Yellow. Tunnel 4.',
    'drill_on': "Drill's cutting. Hope it doesn't hit anything important.",
    'boss_matriarch': "Ma'am, you're behind on rent.",
    'payoff_matriarch': "Evicted.",
    'drillhead': "Going down. Further than anybody should.",
}
MOSS = {
    'moss_mine': "Mining Operations. The drill platform's right above the shaft. You're close now, Buck.",
    'moss_lift': "Crew lift needs a blue card. The miners bunked below the platform.",
    'moss_laser': "That cut the shaft. Every meter of it. Now it's yours.",
    'moss_drill': "Drill's through. It opened the nest. Whatever's in there is awake now.",
    'moss_matriarchdown': "That was guarding the way down. The drill-head lift goes all the way to the bottom.",
}
DISPATCH = {'dispatch_memo': "Agent Hammersmith. Descent below the drill platform voids all coverage. Please confirm."}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH}

LOGS = [
    ('foreman_shift', 'MINE FOREMAN R. OYELARAN',
     "Shift change is cancelled. Nobody comes up, nobody goes down. Drill stays parked till the captain says otherwise. Keep the dust down and the radios off. The radios are singing."),
    ('geologist_ore', 'GEOLOGIST H. BRANDT-LEE',
     "The ore from below six hundred meters is warm when it comes up. Not geothermal warm. Body warm. It cools in an hour, the way a body would."),
    ('smelter_heat', 'SMELTER TECH A. NAVARRO',
     "We melted down a load from the deep seam and the slag moved. I'm not putting that in a report. I'm putting it in the furnace again."),
    ('miner_dorms', 'MINER J. OKONKWO',
     "Twelve of us in this bunk room and eight came back from Tunnel 4. The other four are still down there. They call up the shaft at night. They sound happy."),
    ('geologist_depth', 'GEOLOGIST H. BRANDT-LEE',
     "Depth eleven hundred. The drill went through the crust into something hollow. Then the something hollow closed around the drill bit, gently, like a hand."),
    ('assay_choir', 'ASSAY LAB // SAMPLE 4471',
     "Composition: iron, nickel, carbon, unknown protein. The protein is the same in every sample. The protein is the same as the samples Dr. Okafor sent up from Medical."),
    ('miner_tunnel', 'MINER J. OKONKWO',
     "There's something under the flats. It hears the drill. When the drill stops, it stops. When the drill starts, it comes up to see."),
    ('geologist_burrow', 'GEOLOGIST H. BRANDT-LEE',
     "The burrows are too regular. Hexagonal. Something built them. Something is still building them, under the flats, around a larger chamber."),
    ('sable_ore', 'CORWIN SABLE, GORGON LIAISON',
     "Memo to Mining. Production targets stand. The deep seam is to be worked regardless of personnel losses. Personnel losses are expected and budgeted for."),
    ('varga_nest', 'CAPT. I. VARGA',
     "I went past the nest on my way down. It let me pass. It knew where I was going. Everything down here knows where I'm going. Shaw, if you follow me, don't."),
]

# Dec 21 (engine 1.13): a look at the bore hole as the drill breaks through (scenes_dev.py)
SCENES_113 = ENGINE_113
if ENGINE_113:
    _hole = next((x, y) for y, row in enumerate(lv.G) for x, c in enumerate(row) if c == '4')
    DECK['cutscenes']['drill'] = scenes_dev.drill(lv.rect['flats'], _hole)
