"""Deck 05, Cold Storage (Cryo Vaults). Early playtest build: layout, rules, lines and logs. Engine 1.8 vocabulary.

Progression: download the floor plan in Vault Control, take the blue card off the tech in Pod Row B, open Pod Row C and go
through Row D to the Coolant Plant, open the three coolant valves (the Manifest Office's maglock runs on that circuit),
read container nine's manifest and take the yellow card, open the Container Yard from Row D and put Nine down, then go
up through the Manifest Office to the down line. The Cryo Lance prototype is in the Thaw Bay, off Row A.
Optional: wake Rhee in her pod in Row C (rheeRescued). She leaves the red card: a shortcut through the relief crew
lockers straight into the Container Yard, and her log.

Stand-ins (DEV_DECKS.md): thaws and Nine fight like husks; the Cryo Lance is a flag item; no coolant timer on Hard+;
other voices (Rhee, Nine) are HUD text for now.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'level'))
from gridkit import Level  # noqa: E402
from devkit import *       # noqa: E402,F401,F403
import scenes_dev          # noqa: E402

N = 5
ICEBLUE = [.55, .8, 1.1]


def build_level():
    lv = Level(94, 60)
    R = lv.room
    R('nook', 'OBSERVATION NOOK', 0, 0, 6, 4, '=', 4, AMBER, secret=True)
    R('platform', 'TRAM PLATFORM E', 1, 0, 22, 5, 'h', 2, COOL)
    R('downline', 'TRAM PLATFORM E // DOWN LINE', 3, 0, 14, 5, 'h', 2, COOL)
    R('rowA', 'POD ROW A', 0, 1, 14, 9, 'k', 1, ICEBLUE, dark=True)
    R('control', 'VAULT CONTROL', 1, 1, 14, 9, 'n', 2, WARD)
    R('rowB', 'POD ROW B', 2, 1, 14, 9, 'k', 1, ICEBLUE)
    R('manifest', 'MANIFEST OFFICE', 3, 1, 11, 7, 'o', 4, AMBER)
    R('samplelab', 'SAMPLE LAB', 4, 1, 6, 5, 'c', 3, LAB, secret=True)
    R('thaw', 'THAW BAY', 0, 2, 14, 9, 'h', 1, [1, .7, .5])
    R('rowC', 'POD ROW C', 1, 2, 14, 9, 'k', 1, ICEBLUE, dark=True)
    R('rowD', 'POD ROW D', 2, 2, 14, 9, 'k', 1, ICEBLUE)
    R('coolant', 'COOLANT PLANT', 3, 2, 14, 9, 'p', 2, ICE)
    R('stash', "SUPERVISOR'S STASH", 4, 2, 6, 5, '=', 2, AMBER, secret=True)
    R('catpod', 'PET STORAGE', 0, 3, 6, 5, 'k', 1, ICEBLUE, secret=True)
    R('lockers', 'RELIEF CREW LOCKERS', 1, 3, 12, 8, 'k', 2, COOL)
    R('yard', 'CONTAINER YARD', 2, 3, 16, 11, 'o', 2, [.9, .8, .7])
    R('cradle', "CONTAINER NINE'S CRADLE", 3, 3, 12, 8, 'y', 2, RED, dark=True)

    L = lv.link
    L('platform', 'control', 'D', name='VAULT ACCESS')
    L('control', 'rowA', 'D'); L('control', 'rowB', 'D')
    L('control', 'rowC', '1', name='ROW C STAIRS')            # blue
    L('rowA', 'thaw', 'D'); L('rowC', 'rowD', 'D'); L('rowD', 'coolant', 'D')
    L('rowB', 'manifest', '4', name='OFFICE CORRIDOR')        # maglock on the coolant circuit
    L('manifest', 'downline', '6', name='DOWN-LINE STAIRS')   # opens once Nine is down
    L('rowD', 'yard', '2', name='YARD GATE')                  # yellow
    L('rowC', 'lockers', '3', name='LOCKER CORRIDOR')         # red (Rhee's card)
    L('lockers', 'yard', 'D', name='LOCKER CORRIDOR')
    L('yard', 'cradle', '5')                                  # opens once Nine is down
    L('rowA', 'nook', 'X', at='a'); L('manifest', 'samplelab', 'X', at='a')
    L('coolant', 'stash', 'X', at='a'); L('thaw', 'catpod', 'X', at='a')

    # pod banks (the sleepers Buck doesn't touch) and the yard's container stacks
    for z in ('rowA', 'rowB', 'rowC', 'rowD'):
        x1, y1, x2, y2 = lv.rect[z]
        for x in range(x1 + 2, x2 - 1, 3):
            lv.block(x, y1 + 2, x, y1 + 3, 'k'); lv.block(x, y2 - 3, x, y2 - 2, 'k')
    x1, y1, x2, y2 = lv.rect['yard']
    for (fx, fy) in ((.25, .3), (.7, .3), (.25, .72), (.7, .72)):
        x, y = lv.rel('yard', fx, fy); lv.block(x, y, x + 1, y, 'o')
    x1, y1, x2, y2 = lv.rect['coolant']
    lv.block(x1 + 4, y1 + 3, x2 - 4, y1 + 3, 'p')

    # walls with a job
    for x in range(lv.rect['platform'][0], lv.rect['platform'][2] + 1): lv.G[lv.rect['platform'][1] - 1][x] = 'T'
    for x in range(lv.rect['downline'][0], lv.rect['downline'][2] + 1): lv.G[lv.rect['downline'][1] - 1][x] = 'T'
    lv.windows('nook', 'n', 'w', moon='W')
    U = {}
    U['floorplan'] = lv.use('control', 'F', 'n', .3)
    lv.use('control', 'Q', 'e', .5); lv.use('rowD', 'Q', 's', .5); lv.use('coolant', 'Q', 'n', .2)
    U['rhee'] = lv.use('rowC', 'P', 'w', .5)
    for t, side in ((.2, 's'), (.8, 's'), (.5, 'e')): lv.use('coolant', 'V', side, t)
    lv.use('samplelab', 'E', 'e', .5)
    U['cat'] = lv.use('catpod', 'C', 'w', .5)
    lv.use('downline', 'L', 'e', .5)
    lv.paint('rowA', 'b', 's'); lv.paint('thaw', 's', 's', (.5,)); lv.paint('yard', 'b', 'w', (.5,)); lv.paint('lockers', 's', 'n', (.5,))
    lv.vents()

    F = lv.fill
    F('platform', '@@.1,.5 h c k $:Platform_departure_board l:kowalczyk_platform + e')
    F('nook', '$:Telescope_eyepiece & *')
    F('control', 'H d k t $:Vault_temperature_display $:Thaw_alarm_panel l:kowalczyk_coolant + a e')
    F('rowA', 'q q Q 2 c k k $:Pod_status_lights l:ansari_failed + e')
    F('rowB', 'q h Q 6 k <@.5,.5 $:Pod_B14_nameplate l:ibarra_moved + e a')
    F('thaw', 'q Q h C 2 g g k ?@.5,.5 $:Thaw_bay_heat_lamps $:Defrost_rack l:kowalczyk_lance + * e')
    F('catpod', '$:Cat_food_tin_(sealed) %')
    F('rowC', 'q q Q c 2 h k $:Row_C_pod_ledger l:ansari_rows + e')
    F('rowD', 'q Q h C S 2 6 k $:Coolant_flow_meter $:Pod_D01_nameplate + a e')
    F('coolant', 'h H c q Q 7 x $:Coolant_pump_housing $:Pressure_gauge_cluster l:kowalczyk_valves + * e a K K O')
    F('stash', '$:Supervisor_hip_flask u o')
    F('manifest', 'h Q q t t >@.5,.5 $:Manifest_printer $:Customs_stamp l:manifest_nine l:sable_cold + e')
    F('samplelab', '$:Blood_sample_centrifuge + &')
    F('lockers', 'q h K K b b $:Relief_crew_photo_board l:rhee_berth & * e a')
    F('yard', '!@.5,.5 q Q 2 c O O K K $:Container_crane_controls $:Yard_forklift $:Container_08_seal l:ibarra_yard + + * e e a a i')
    F('cradle', 'q Q c k k $:Cradle_restraint_clamp $:Broken_container_lock l:nine_cradle + e')
    F('downline', 'q h Q c $:Down-line_signal_box + e')
    return lv, U


lv, USES = build_level()
POD_FRONT = (USES['rhee'][0] + 1, USES['rhee'][1])     # the pod is on Row C's west wall: Rhee steps out east of it

ART = {   # Dec 19: the deck's own look (art_dev.py, devkit.apply_art)
    'zones': {**{z: {'wall': 'cryopod', 'floor': 'frostplate'} for z in ('rowB', 'rowD')},
              **{z: {'wall': 'cryopoddark', 'floor': 'frostplate'} for z in ('rowA', 'rowC')},
              'thaw': {'wall': 'frostwall', 'floor': 'frostplate'}, 'coolant': {'wall': 'coolant', 'floor': 'frostplate'},
              'lockers': {'wall': 'frostwall'}, 'control': {'floor': 'frostplate'}},
    'decor': {'g': 'openpod'},
}

DECK = {
    'deck': N, 'title': 'Cold Storage', 'place': 'Cryo Vaults', 'ship': 'BRIMSTONE MAIDEN',
    'blurb': 'Twenty-eight hundred relief miners were sleeping here. Were.',
    'intro': {
        'objective': 'Restore the vault coolant before the pods thaw.\nFind out what container nine is.',
        'tips': tips('Thaws are pods that already failed. They are fast and they break easily.',
                     'Thaws are fast and fragile. The sleepers in the pods are not targets.',
                     'Thaws come in packs. Keep your back to a wall.'),
        'music': 'braam_2_5',
    },
    'outro': {'heading': 'DECK 05 OF 12 CLEARED', 'body': 'The vaults hold their cold. Buck rides down toward Engineering, where the lights have never gone off.',
              'tease': 'Deck 06: Overtime. Engineering Core.', 'music': 'braam_4', 'line': 'core:deck_clear'},
    'legend': {
        'floor': '.',
        'walls': walls({
            'k': {'tex': 'locker'}, 'n': {'tex': 'console'}, 'o': {'tex': 'cargo'}, 'y': {'tex': 'cargo2'}, 'c': {'tex': 'clinic'},
            'P': usewall('labglass', 'rheePod', [.6, .9, 1.2], '#9ad8ff', after='hatchopen'),
            'V': usewall('valve', 'valve', [.4, .7, 1], '#4aa8ff', after='valveopen'),
            'E': usewall('term', 'bloodTest', [.8, 1, .6], '#b8ff4a', after='term', after_use='bloodTestAgain'),
            'C': usewall('labglass', 'catPod', [.6, .9, 1.2], '#9ad8ff', after='labglass', after_use='catAgain'),
        }),
        'doors': {'D': 'none', 'X': 'secret', '1': 'B', '2': 'Y', '3': 'R', '4': 'coolant', '5': 'cradle', '6': 'downLine'},
        'objects': objects({'q': {'enemy': 'thaw', 'min': 0}, 'Q': {'enemy': 'thaw', 'min': 2}, '2': {'enemy': 'thaw', 'min': 3},
                            '!': {'enemy': 'nine', 'min': 0}, '?': {'item': 'cryolance'}, '>': {'item': 'keyY'}}),
    },
    'locks': locks({
        'coolant': {'tex': 'pwr', 'needs': {'flag': 'coolant'}, 'denied': 'MAGLOCK OFFLINE. IT RUNS ON THE COOLANT CIRCUIT.', 'map': '#4aa8ff'},
        'cradle': {'tex': 'bulkhead', 'needs': {'flag': 'nineDown'}, 'denied': 'CRADLE BAY. SEALED FROM INSIDE THE YARD.', 'map': '#ff4030'},
        'downLine': {'tex': 'pwr', 'needs': {'flag': 'nineDown'}, 'denied': 'DOWN LINE. HELD WHILE THE YARD ALARM IS UP.', 'map': '#ff8c1a'},
    }),
    'keys': KEYS,
    'state': {'flags': {'floorplan': False, 'coolant': False, 'manifest': False, 'cryolance': False, 'nineSeen': False, 'nineDown': False,
                        'rheeRescued': False, 'cat': False, 'bloodTest': False, 'arenaRed': False},
              'counters': {'valves': 0}},
    'carryIn': ['rheeRescued'],      # a replay keeps the flag from an earlier rescue
    'carry': ['rheeRescued'],
    'carryCounts': False,
    'rules': [
        {'on': {'event': 'start'}, 'do': [say('start', 3), later(3.4, say('moss_arrive', 5)),
                                           objective('Vault Control is south of the platform. Find out why the vaults are warming up.', 7)]},
        r_floorplan('floorplan'),
        r_enter('control', later(1, say('moss_coolant', 5)), objective('The coolant plant is past Pod Row D. Row C needs a blue card: try the techs in Row B.')),
        r_ambush('rowA', 'rowA', 3), r_ambush('rowC', 'rowC', 4), r_ambush('thaw', 'thaw', 2.5),
        r_pickup('keyB', say('blue', 2)),
        r_pickup('cryolance', say('lance', 3), later(3.2, say('moss_lance', 4)), {'autosave': 'events'}),
        {'on': {'event': 'pickup', 'item': 'cryolance'}, 'do': [{'achieve': 'hb.cold_call'}], 'if': {'difficulty': {'gte': 99}}},   # placeholder: needs the real Lance
        r_enter('coolant', objective('Open all three coolant valves.'), later(1, say('moss_valves', 3.4))),
        r_counted_use('valve', 'valves', 3, 'coolant',
                      each=[{'msg': 'COOLANT VALVE OPEN: {valves} OF 3'}],
                      done=[{'msg': 'COOLANT RESTORED'}, {'sfx': 'powerup'}, say('coolant_on', 2.4), later(2.6, say('moss_coolant_on', 4)),
                            objective('The Manifest Office maglock is live. It is off Pod Row B.'), {'ambush': 'coolant', 'delay': 3}, {'autosave': 'events'}]),
        r_denied('coolant', say('moss_maglock', 3)),
        r_log('manifest_nine', setf('manifest'), later(.5, say('manifest', 3)), later(4, say('moss_manifest', 5)),
              objective('Take the yellow card. The Container Yard gate is off Pod Row D.')),
        r_pickup('keyY', say('yellow', 2)),
        r_enter('yard', objective('Something is loose in the yard.'), {'set': 'arenaRed', 'value': True}),

        # Rhee, in her pod in Row C (optional). She leaves the red card and goes back to sleep in the warm.
        {'on': {'event': 'use', 'target': 'rheePod'}, 'do': [
            {'setTile': 'after'}, {'sfx': 'hatch'}, setf('rheeRescued'), {'achieve': 'hb.thawed_relations'},
            *([{'scene': 'rhee_wake'},   # Dec 21 (engine 1.13): she steps out, talks, points the way and goes back in
               later(.2, {'drop': 'keyR', 'cell': list(POD_FRONT)}), later(.6, say('rhee_woken', 3)), later(4, say('moss_rhee', 4))]
              if ENGINE_113 else
              [voiced('rhee_wake1', 'RHEE: "You\'re not Pruitt. Good. Pruitt\'s not Pruitt anymore either."', 3.4),
               later(3.5, voiced('rhee_wake2', 'RHEE: "Red card. My lockers go straight through to the yard. Don\'t open nine."', 3.6)),
               later(3.6, {'drop': 'keyR', 'cell': list(POD_FRONT)}), later(7.5, say('rhee_woken', 3)),
               later(11, say('moss_rhee', 4))]),
            {'autosave': 'events'}]},
        r_pickup('keyR', say('red', 2)),

        # Nine.
        *r_boss('nine', 'nineSeen', 'nineDown',
                sight=[voiced('nine_door', 'IT TALKS IN A LOADER\'S VOICE: "OPEN THE DOOR, IBARRA."', 2.4), later(2.5, say('boss_nine', 2.6)),
                       objective('Put container nine down.')],
                kill=[{'scene': 'nine_payoff'},   # the payoff scene says payoff_nine
                       later(2.6, voiced('nine_warm', 'A CHORUS, VERY FAINT: "IT IS WARM. IT IS KIND."', 2.6)), later(5, say('moss_ninedown', 4)),
                      objective('The down line is up the stairs from the Manifest Office.')]),
        r_enter('cradle', later(.5, say('cradle', 3))),

        # Homage: the blood-sample terminal, and the cat.
        {'on': {'event': 'use', 'target': 'bloodTest'}, 'do': [
            {'setTile': 'after'}, setf('bloodTest'), {'sfx': 'beep'},
            {'msg': 'SAMPLE 1: CLEAN.  SAMPLE 2: CLEAN.  SAMPLE 3: CLEAN.'}, later(2, {'msg': 'SAMPLE 4: THE DISH IS EMPTY. THE LID IS OPEN.'}),
            later(4.4, say('bloodtest', 3))]},
        {'on': {'event': 'use', 'target': 'bloodTestAgain'}, 'do': [{'msg': 'NO SAMPLES LEFT TO TEST.'}]},
        {'on': {'event': 'use', 'target': 'catPod'}, 'do': [
            {'setTile': 'after'}, setf('cat'), {'msg': 'POD 00: ONE CAT. VITALS GOOD. TAG SAYS "BOSS."'}, later(1.2, say('cat', 3)),
            later(4.6, say('moss_cat', 3)), {'achieve': 'hb.cat_person'}]},
        {'on': {'event': 'use', 'target': 'catAgain'}, 'do': [{'msg': 'STILL ASLEEP. STILL PURRING.'}]},

        # Leaving: Dispatch's memo depends on Rhee.
        r_enter('downline', say('downline', 3), objective('Break the glass and pull the departure lever.'), {'ambush': 'downline', 'delay': 2},
                {'if': {'flag': 'rheeRescued'}, 'then': [later(4, say('dispatch_rhee', 6))], 'else': [later(4, say('dispatch_norhee', 6))]}),
        *r_exit(),
    ],
    'ambushes': {
        'rowA': {'zones': ['rowA'], 'spawns': ['thaw', 'thaw', 'crawler']},
        'rowC': {'zones': ['rowC'], 'spawns': ['thaw', 'husk', 'thaw']},
        'thaw': {'zones': ['thaw'], 'spawns': ['thaw', 'thaw', 'husk', 'crawler']},
        'coolant': {'zones': ['coolant', 'rowD'], 'spawns': ['thaw', 'thaw', 'husk', 'spitter', 'thaw']},
        'downline': {'zones': ['downline'], 'spawns': ['thaw', 'husk', 'crawler']},
    },
    'guide': [
        {'until': {'key': 'B'}, 'to': {'item': 'keyB'}},
        {'until': {'flag': 'coolant'}, 'to': {'nearestUse': 'valve'}},
        {'until': {'flag': 'manifest'}, 'to': {'nearestLog': ['manifest_nine']}},
        {'until': {'key': 'Y'}, 'to': {'item': 'keyY'}},
        {'until': {'flag': 'nineDown'}, 'to': {'enemy': 'nine'}},
        {'to': {'use': 'breakGlass'}},
    ],
    'cutscenes': {
        **({'rhee_wake': scenes_dev.rhee_wake(USES['rhee'])} if ENGINE_113 else {}),
        'nine_payoff': payoff(0.7, 'RECLAIMED', 'payoff_nine'),   # Dec 19: Buck signs off on the body (devkit.payoff)
    },
    'par': 1800,
    'achievements': [
        paid_in_full(N),
        dict(id='hb.thawed_relations', name='Thawed Relations', points=10, desc='Wake Rhee in Pod Row C.', earned='Off the manifest, still on the ship.', rule=True, line=None),
        dict(id='hb.cat_person', name='Cat Person', points=5, hidden=True, desc='Find the cat in the cryo pod.', earned='Let sleeping cats lie.', rule=True, line=None),
        dict(id='hb.container_nine', name='Do Not Open', points=10, desc='Put container nine down.', earned='Container nine, closed.',
             on=dict(event='kill'), cond={'field': 'enemy', 'eq': 'nine'}, line=None),
    ],
    'mapLegend': [['SAVE', '#ff4fd8'], ['COOLANT', '#4aa8ff'], ['RHEE', '#9ad8ff'], ['FLOOR PLAN', '#5ff6ff']],
}
# Cold Call needs a real Cryo Lance (freeze, then shatter). The placeholder rule above can never fire; drop it until then.
DECK['rules'] = [r for r in DECK['rules'] if not (r.get('if') == {'difficulty': {'gte': 99}})]

LINES = {
    'start': "Cold storage. Nobody told me to bring a sweater.",
    'floorplan': "Gorgon's plan has the cargo cradle down as parking. Real cute.",
    'blue': 'Blue. Row C, here I come.',
    'lance': "Cryo lance. Says don't point at face. Whose face?",
    'coolant_on': "There. Everybody stay asleep.",
    'manifest': "Loaded at the client's request. The client's my client.",
    'yellow': 'Yellow card. The yard it is.',
    'red': "Rhee's card. Shortcut.",
    'rhee_woken': "Back to sleep, Rhee. I'll take it from here.",
    'boss_nine': "I'm here to collect. Not to open.",
    'payoff_nine': 'Delivery refused.',
    'cradle': "Restraints on the inside. They built it a crib.",
    'bloodtest': "Not touching that one. Not with anything.",
    'cat': "Somebody loved you enough to freeze you. Sleep tight, Boss.",
    'downline': "Out here nobody hears you file a complaint.",
}
MOSS = {
    'moss_arrive': "Cryo vaults. Twenty-eight hundred relief miners, still asleep. Try not to wake anybody up.",
    'moss_coolant': "Vault temperature's climbing. If the coolant goes, they don't wake up. They thaw. Coolant plant's past Row D.",
    'moss_lance': "That's a prototype. The techs used it on pods that went bad. Don't ask me how I know.",
    'moss_valves': "Three valves. Open all three.",
    'moss_coolant_on': "Temperature's dropping. They'll keep. The office maglock is back up.",
    'moss_maglock': "Office runs off the coolant circuit. Get the valves first.",
    'moss_manifest': "Nine came aboard because Gorgon asked for it. Gorgon knew, Buck. They knew before we ever got here.",
    'moss_rhee': "Rhee's alive? Okay. Okay. That's one.",
    'moss_ninedown': "Yard's quiet. Down line's up the stairs from the office.",
    'moss_cat': "Leave it asleep. Best decision anybody made down there.",
}
DISPATCH = {
    'dispatch_rhee': "Agent Hammersmith. Fee deducted: unauthorized thaw of company personnel. Commission revised.",
    'dispatch_norhee': "Agent Hammersmith. Bonus applied: asset preserved in storage. Commission revised.",
}
# Engine 1.12's new speakers (devkit.voiced): spoken with HB_ENGINE=1.12, HUD text otherwise. Recorded by voice/dev_vo.py.
VOICED = {
    # Dec 30 (Casey: she sounded cheerful and wide awake for somebody just out of cryo): groggy, slow and frightened, and in
    # person, not on the radio (voice/dev_vo.py RHEE_WAKE)
    'rhee_wake1': ('rhee_live', "You're... you're not Pruitt. Good. Pruitt isn't Pruitt anymore."),
    'rhee_wake2': ('rhee_live', "Take my red card. My lockers go straight through to the yard. Don't open container nine. Please."),
    'nine_door': ('nine', 'Open the door, Ibarra.'),
    'nine_warm': ('nine', 'It is warm. It is kind.'),
}
SPEAKERS = {**{k: 'moss' for k in MOSS}, **{k: 'dispatch' for k in DISPATCH}, **{k: sp for k, (sp, _) in VOICED.items()}}
ALL_LINES = {**LINES, **MOSS, **DISPATCH, **{k: t for k, (_, t) in VOICED.items()}}

LOGS = [   # (id, speaker, text), in archive order
    ('kowalczyk_platform', 'CRYO TECH A. KOWALCZYK',
     "Vault crew, this is Kowalczyk. The up-line tram is locked out from Medical. Nobody comes down and nobody goes up. The pods don't care. Keep the coolant moving and the pods won't care for another twenty years."),
    ('kowalczyk_coolant', 'CRYO TECH A. KOWALCZYK',
     "Coolant pressure is down eleven percent and falling. Something is in the lines. If it drops below forty, the pods don't wake. They warm. I've seen what comes out of a pod that warms. You don't want to wake up like that."),
    ('ansari_failed', 'VAULT MEDIC P. ANSARI',
     "Row A, pods four through nineteen. Failed. I logged them as thaws because I don't have a better word. They come out fast. They don't feel cold. When you hit them they break like ice on a pond."),
    ('ibarra_moved', 'LOADER M. IBARRA',
     "They moved nine down here, to the yard, where it's cold. Rhee signed for it. I carried it. It knows my name. I don't know how it knows my name. I keep checking the label and the label is just a number."),
    ('kowalczyk_lance', 'CRYO TECH A. KOWALCZYK',
     "The lance is for pods that go bad. Point, hold, and the thing inside stops moving long enough to break. Nobody calls it a weapon. Accounting would have a fit."),
    ('ansari_rows', 'VAULT MEDIC P. ANSARI',
     "Row C is stable. I checked every face. Twenty-eight hundred people, and every one of them signed up to wake up somewhere with a sky. I promised them I'd keep the lights cold. I'm keeping my promise."),
    ('kowalczyk_valves', 'CRYO TECH A. KOWALCZYK',
     "Three valves, three loops. Feed, return, bypass. I opened them by hand when the board went dark. Then I heard the yard gate. I'm going to close my eyes in a pod for a while. Somebody wake me when it's over."),
    ('manifest_nine', 'MANIFEST // CONTAINER 09',
     "Consignee: Gorgon Consolidated, Asset Division. Loaded at the client's request. Handling: keep cold. Do not open. Do not ventilate. Do not record contents. Any crew who requests access is to be reassigned."),
    ('sable_cold', 'CORWIN SABLE, GORGON LIAISON',
     "Memo to the vault supervisor. The relief workforce will remain in storage until the recovery team arrives. A thaw is a cost. A worker in storage is an asset. Please keep the distinction in mind."),
    ('rhee_berth', 'CARGO MASTER J. RHEE',
     "I took myself off the manifest. Climbed into an empty pod in Row C and set it for one year. If you're hearing this, somebody woke me early. I hope they had a good reason. I hope it wasn't nine."),
    ('ibarra_yard', 'LOADER M. IBARRA',
     "It's warm in the yard now. The cold doesn't reach it anymore. It said it's kind. It said everybody's already inside and they're waiting for me. I'm going to open the door. Rhee, I'm sorry."),
    ('nine_cradle', 'UNKNOWN',
     "(The recording is warm static. Under it, many voices sing one note. Then a calm voice, very close.) Thank you for the delivery. Payment will follow."),
]

SCENES_113 = ENGINE_113   # Dec 21: Rhee's wake scene (scenes_dev.py) needs engine 1.13
