"""Deck 12, Final Notice (The Choir). Early playtest build (Part Three: rougher). Engine 1.8 vocabulary.

Progression: through the Choir Nave to the Pews; the blue card is in the Echo of the Vaults; open the Echo of the Bridge
for the yellow card; open the Chancel; break the three liens (the two echoes and the Chancel) that hold the
Lienholder's seat shut; put the Lienholder down; take the way out. If Buck woke Rhee on Deck 05 (`rheeRescued`, carried
in), she is waiting with a tram at the end.

Stand-ins (DEV_DECKS.md): the Lienholder fights like a brute (no phases yet); the ending is HUD text and voice lines,
not a cut scene; the post-credits "Payment received." is the outro tease line.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 12
CHOIR, GILT = [.85, .75, 1.1], [1, .85, .6]


def build_level():
    lv = Level(94, 60, seed=12)
    R = lv.room
    R('threshold', 'THE THRESHOLD', 1, 0, 14, 6, 'x', 5, CHOIR)
    R('nave', 'CHOIR NAVE', 2, 0, 16, 10, 'z', 5, CHOIR)
    R('hall', 'HALL OF ACCOUNTS', 3, 0, 12, 8, 'j', 4, GILT, dark=True)
    R('alcove', 'FORGOTTEN ALCOVE', 0, 1, 6, 5, 'x', 5, AMBER, secret=True)
    R('vaults', 'ECHO OF THE VAULTS', 1, 1, 14, 9, 'k', 1, ICE)
    R('pews', 'THE PEWS', 2, 1, 16, 9, 'z', 4, CHOIR)
    R('bridge', 'ECHO OF THE BRIDGE', 3, 1, 14, 9, 'u', 4, WARD)
    R('captain', "CAPTAIN'S ECHO", 4, 1, 6, 5, 'u', 4, AMBER, secret=True)
    R('crypt', 'CRYPT OF CONTRACTS', 1, 2, 6, 5, 'j', 4, GILT, secret=True)
    R('chancel', 'THE CHANCEL', 2, 2, 14, 9, 'z', 5, VIOLET)
    R('vestry', 'VESTRY', 3, 2, 6, 5, 'z', 4, AMBER, secret=True)
    R('seat', "THE LIENHOLDER'S SEAT", 2, 3, 18, 11, 'z', 5, [1, .6, .9])
    R('wayout', 'THE WAY OUT', 3, 3, 12, 6, 'h', 2, COOL)

    L = lv.link
    L('threshold', 'nave', 'D'); L('nave', 'hall', 'D')
    L('nave', 'pews', 'D', name='NAVE STEPS'); L('vaults', 'pews', 'D', at='a')
    L('pews', 'bridge', '1', name='BRIDGE ECHO DOOR')                # blue
    L('pews', 'chancel', '2', name='CHANCEL STEPS')                  # yellow
    L('chancel', 'seat', '4', name='THE LAST DOOR')                  # the liens are broken
    L('seat', 'wayout', '5', name='THE WAY OUT')                     # once the Lienholder is down
    L('vaults', 'alcove', 'X', at='b'); L('bridge', 'captain', 'X', at='b')
    L('chancel', 'crypt', 'X', at='b'); L('chancel', 'vestry', 'X', at='b')

    lv.pillars('nave', 'z', step=4, inset=2); lv.pillars('seat', 'z', step=5, inset=3)
    x1, y1, x2, y2 = lv.rect['pews']
    for y in range(y1 + 2, y2 - 1, 2):
        for (a, b) in ((x1 + 2, x1 + 5), (x2 - 5, x2 - 2)):
            if not any(lv._near_opening(x, y, 1) for x in range(a, b + 1)): lv.block(a, y, b, y, 'z')
    x1, y1, x2, y2 = lv.rect['wayout']
    for x in range(x1, x2 + 1): lv.G[y2 + 1][x] = 'T'

    for z, side in (('vaults', 'w'), ('bridge', 'n'), ('chancel', 's')): lv.use(z, 'J', side, .5)
    lv.use('nave', 'Q', 'n', .7); lv.use('pews', 'Q', 's', .5); lv.use('chancel', 'Q', 'w', .5); lv.use('seat', 'Q', 'w', .5)
    lv.use('wayout', 'L', 'e', .5)
    lv.vents()

    F = lv.fill
    F('threshold', '@@.12,.5 h c $:Buck_invoice_(unpaid) l:varga_threshold + e')
    F('nave', 'q Q 2 h c C $:Choir_robe_(crew_uniform) l:okafor_nave + * e a')
    F('hall', 'q h $:Ledger_(every_name_aboard) $:Gorgon_seal_stamp l:sable_ledger + e a')
    F('alcove', '$:Child_drawing_(the_ship) u &')
    F('vaults', 'q Q 2 k k <@.5,.5 $:Pod_nameplate_(RHEE) l:kowalczyk_echo + e a')
    F('pews', 'q Q 2 h c k $:Hymnal_(every_page_blank) l:ibarra_pews + * e a')
    F('bridge', 'q Q 2 h >@.5,.5 $:Helm_(no_one_at_it) l:varga_bridge + e a')
    F('captain', '$:Captain_log_(last_page) % *')
    F('crypt', '$:Contract_(original) u o')
    F('chancel', 'q Q 2 h c C $:Altar_(cargo_container) l:pruitt_chancel + * e a')
    F('vestry', '$:Choir_bell & a')
    F('seat', '!@.5,.55 q Q 2 c C $:The_Lienholder_seal l:lienholder_terms + + * * e e a a i')
    F('wayout', 'h c $:Tram_ticket_(one_way) + e')
    return lv


lv = build_level()

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'walls': {'z': 'choirwall', 'x': 'cavitystone'},
    'zones': {'nave': {'wall': 'choirsing'}, 'chancel': {'wall': 'choirsing'}, 'seat': {'wall': 'choirsing'}, 'pews': {'wall': 'hymnpillar'}},
    'floors': {'soil': 'choirfloor'},
    'decor': {'K': 'choirpillar', 't': 'choirpillar'},
}

DECK = {
    'deck': N, 'title': 'Final Notice', 'place': 'The Choir', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Every account comes due.',
    'intro': {
        'objective': 'Find the Lienholder.\nClose the account.',
        'tips': tips('Everything here is an echo of something you already beat.',
                     'Everything here is an echo of something you already beat. Echoes still bite.',
                     'Save your heavy ammo for the Lienholder.'),
        'music': 'braam_6',
    },
    'outro': {'heading': 'ACCOUNT CLOSED', 'body': "The Choir is silent. The Brimstone Maiden is still out there, mostly. Buck goes home to file the paperwork.",
              'tease': 'Payment received.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({'x': {'tex': 'caverock'}, 'z': {'tex': 'chapel'}, 'j': {'tex': 'shelf'}, 'k': {'tex': 'locker'}, 'u': {'tex': 'bridge'},
                        'J': usewall('gorgonseal', 'lien', [1, .5, .9], '#ff6ad8', after='crack_chapel')}),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'liens', '5': 'lienDown'},
        'objects': objects({'q': {'enemy': 'angel', 'min': 0}, 'Q': {'enemy': 'thaw', 'min': 2}, '2': {'enemy': 'riot', 'min': 3},
                            '!': {'enemy': 'lienholder', 'min': 0}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'liens': {'tex': 'masterdoor', 'needs': {'flag': 'liensBroken'}, 'denied': 'THE LAST DOOR. HELD BY THREE LIENS.', 'map': '#ff6ad8'},
        'lienDown': {'tex': 'bulkhead', 'needs': {'flag': 'lienholderDown'}, 'denied': 'THE WAY OUT. NOT WHILE THE ACCOUNT IS OPEN.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'liensBroken': False, 'lienholderSeen': False, 'lienholderDown': False, 'rheeRescued': False, 'arenaRed': False},
              'counters': {'liens': 0}},
    'carryIn': ['rheeRescued'],
    'carry': [],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, {'msg': 'THE RADIO HISSES. NOBODY IS ON IT.'}),
                                           objective('Go into the Choir.', 7)]},
        r_enter('nave', later(.8, say('nave', 3))),
        r_pickup('keyB', say('blue', 2)),
        r_pickup('keyY', say('yellow', 2), objective('Break the three liens. The Chancel is below the Pews.')),
        r_ambush('vaults', 'vaults', 2.5), r_ambush('bridge', 'bridge', 2.5), r_ambush('chancel', 'chancel', 3),
        r_counted_use('lien', 'liens', 3, 'liensBroken',
                      each=[{'msg': 'LIEN BROKEN: {liens} OF 3'}, {'sfx': 'stamp'}],
                      done=[{'msg': 'ALL LIENS RELEASED. THE LAST DOOR IS OPEN.'}, {'sfx': 'stamp'}, {'shake': .6}, say('liens', 2.4),
                            objective('The last door is off the Chancel.'), {'ambush': 'liens', 'delay': 3}, {'autosave': 'events'}]),
        r_enter('seat', {'set': 'arenaRed', 'value': True}),
        *r_boss('lienholder', 'lienholderSeen', 'lienholderDown',
                sight=[voiced('lienholder_due', 'EVERY VOICE AT ONCE: "MR. HAMMERSMITH. YOUR ACCOUNT IS PAST DUE."', 3), later(2.5, say('boss_lienholder', 2.6)),
                       objective('Close the account.')],
                kill=[{'scene': 'lienholder_payoff'},   # the payoff scene says payoff_lienholder
                       {'shake': 1.0},
                      later(2.6, {'msg': 'THE CHOIR GOES QUIET. FOR THE FIRST TIME IN WEEKS, NOTHING IS SINGING.'}),
                      *([] if ENGINE_113 else [later(6, say('moss_last', 5)), later(11.5, say('moss_reply', 2.4))]),   # Dec 21: in the ending movie
                      objective('Take the way out.')]),
        r_enter('wayout', objective('Pull the lever. Go home.'),
                {'if': {'flag': 'rheeRescued'},
                 'then': [later(.5, voiced('rhee_tram', 'RHEE, ON THE RADIO: "HAMMERSMITH. IT\'S RHEE. I\'VE GOT A TRAM WARMING UP AT THE VAULTS. MOVE IT."', 4)),
                          later(4.6, say('rhee_reply', 3))],
                 'else': [later(.5, say('alone_end', 3))]},
                *([] if ENGINE_113 else [later(8, say('dispatch_final', 5)), later(13.4, say('mostly', 3))])),   # Dec 21: in the ending movie
        *r_exit(),
    ],
    'ambushes': {
        'vaults': {'zones': ['vaults'], 'spawns': ['thaw', 'thaw', 'angel']},
        'bridge': {'zones': ['bridge'], 'spawns': ['manager', 'riot', 'angel']},
        'chancel': {'zones': ['chancel'], 'spawns': ['angel', 'welder', 'angel']},
        'liens': {'zones': ['chancel', 'pews'], 'spawns': ['angel', 'burrower', 'swarmer', 'angel', 'brute']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'liensBroken'}, 'to': {'nearestUse': 'lien'}},
        {'until': {'flag': 'lienholderDown'}, 'to': {'enemy': 'lienholder'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        'lienholder_payoff': payoff(1.1, 'SATISFIED', 'payoff_lienholder'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.ships_repossessed_mostly', name="Ship's Repossessed. Mostly.", points=25, desc='Finish the campaign.',
             earned='Mostly.', on=dict(event='deckClear'), cond={'field': 'deck', 'eq': 12}, line=None),
        dict(id='hb.hard_collections', name='Hard Collections', points=25, desc='Clear Deck 12 on Hard or Nightmare.',
             earned='Collected the hard way.', on=dict(event='deckClear'),
             cond={'all': [{'field': 'deck', 'eq': 12}, {'field': 'difficulty', 'gte': 3}]}, line=None),
        dict(id='hb.no_payment_plans', name='No Payment Plans', points=50, desc='Clear Deck 12 on Nightmare.',
             earned='Paid up front.', on=dict(event='deckClear'),
             cond={'all': [{'field': 'deck', 'eq': 12}, {'field': 'difficulty', 'eq': 4}]}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['LIEN', '#ff6ad8']],
}

LINES = {
    'start': "Final notice. For somebody.",
    'nave': "It's singing. It's singing my name.",
    'blue': 'Blue card. Even down here.',
    'yellow': 'Yellow. The Chancel.',
    'liens': "Liens released. Your turn.",
    'boss_lienholder': "I'm the one who collects.",
    'payoff_lienholder': "Account closed.",
    'moss_reply': "Thanks, Moss. Rest easy.",
    'rhee_reply': "On my way, Rhee. Keep it warm.",
    'alone_end': "Long ride home. Nobody to bill for it.",
    'mostly': "Ship's repossessed. Mostly.",
}
MOSS = {
    'moss_last': "Buck. Still here. A little. It's quiet now. It's quiet everywhere. Go home.",
}
DISPATCH = {
    'dispatch_final': "Agent Hammersmith. Your commission has been revised.",
}
# Engine 1.12's new speakers (devkit.voiced): spoken with HB_ENGINE=1.12, HUD text otherwise. Recorded by voice/dev_vo.py.
VOICED = {
    'lienholder_due': ('lienholder', 'Mister Hammersmith. Your account is past due.'),
    'rhee_tram': ('rhee', "Hammersmith. It's Rhee. I've got a tram warming up at the vaults. Move it."),
}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}

LOGS = [
    ('varga_threshold', 'CAPT. I. VARGA',
     "I'm at the threshold. I can hear every one of them. Shaw. Okafor. Ibarra. Pruitt. They're all in there, and they're all singing, and they all sound happy. I'm going in. I'm the captain. It's my crew."),
    ('okafor_nave', 'DR. N. OKAFOR',
     "The Choir isn't a creature. It's a ledger. Every life it takes in, it keeps, and it keeps the account open. Gorgon didn't sell us to it. Gorgon took out a loan against us."),
    ('sable_ledger', 'CORWIN SABLE, GORGON LIAISON',
     "Final statement. Collateral delivered in full. Lienholder satisfied. The Maiden and her crew are hereby assigned. I signed it myself. I'm in the ledger too, now. Page one."),
    ('kowalczyk_echo', 'CRYO TECH A. KOWALCZYK',
     "(An echo of the vaults. Cold air.) I kept them cold. Twenty-eight hundred. I kept every one of them cold. Tell me I kept them cold."),
    ('ibarra_pews', 'LOADER M. IBARRA',
     "I opened the door. I'm sorry, Rhee. It's warm in here, and it's kind, and it's a lie. If you're the one who came to collect, collect."),
    ('varga_bridge', 'CAPT. I. VARGA',
     "(An echo of the bridge.) This is Captain Varga of the Brimstone Maiden. If anyone hears this, the ship isn't lost. The ship was sold. Somebody come and take it back."),
    ('pruitt_chancel', 'SGT. D. PRUITT',
     "Three liens hold the seat. Break them and it has to come down to meet you. I'd do it myself, but I'm not myself. Contractor. Finish it."),
    ('lienholder_terms', 'THE LIENHOLDER',
     "Terms of settlement. The collateral is retained. The borrower is retained. The collector is retained. All accounts remain open. Forever. Please sign below."),
]

# Dec 21 (engine 1.13): the ending movie (scenes_dev.py): the Inhibitor into the core, the drill dropped down the shaft,
# the Maiden flying away from Ruin, Moss's last words and Buck's one quiet line, the end card and the stinger.
SCENES_113 = ENGINE_113
if ENGINE_113:
    DECK['cutscenes']['ending'] = scenes_dev.ending(scenes_dev.C(*lv.rel('seat', .5, .55)))
    DECK['outro']['movie'] = 'ending'
    DECK['outro']['tease'] = 'Thanks for playing.'
    LINES.update({'buck_inject': "Paid in full."})
    VOICED.update({'rhee_end': ('rhee', "Vaults are holding, Hammersmith. Twenty-eight hundred, still cold. Still breathing."),
                   'nine_received': ('nine', "Payment received.")})
    SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
    ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}
