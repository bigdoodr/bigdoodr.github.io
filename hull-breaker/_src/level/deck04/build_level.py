# Builds Deck 04 (Bedside Manner, Medical and Research) as two ASCII layers plus zones,
# logs, asset names and door textures, in pack level.json form (format 1).
#   python3 build_level.py [out.json]
# Design: the project doc "Deck 04 — Bedside Manner: design" (approved by Casey, Dec 5, 2026).
# Legend (meanings live in _src/pack/deck04.py):
#  walls  # hull  = hull2  h haz  b blood  s scrawl  v vent  w window  W window with moon  p pipe  T tram
#         c clinic tile  x x-ray lightbox wall  g lab glass  O Okafor's lab window (she is behind it)  m morgue drawers
#         F floor-plan terminal  Q save  K pharmacy keypad  I Okafor's intercom  L departure lever
#  doors  D open  X secret  5 stitched shut (cut it: needs the Groovy)  6 pharmacy (code)  7 Research Wing (card)
#         8 down line (Okafor met)  9 service shutter (opens after Okafor)
#  objects  @ start
#   enemies  lowercase = every difficulty, UPPERCASE = Normal and up, digits = Hard and up
#            h/H/6 husk  c/C/7 crawler  s/S/8 spitter  x/X/9 bloater  z/Z/5 brute  d/D dormant husk
#            r/R/4 lurker  y/Y/3 sleeper  n/N/1 stitcher  w the Orderly (stitcher with the card)  B Head of Surgery (boss)
#   items    + Re-Agent stim  * big Re-Agent stim  u revival kit  a cells  e shells  i rivets  o charge bombs  f fuel  m mix  & armor
#            V the Groovy  l audio log  $ asset tag  j the book in the case
#   decor    K crate  t table  k corpse  p remains  b gurney  A autopsy table  M scanner
import json, sys
W, H = 96, 84
G = [['#'] * W for _ in range(H)]
O = [[' '] * W for _ in range(H)]
ZONES = []
FLOORS = ['deckplate', 'tile', 'grating', 'clinic', 'carpet']


def room(zid, name, x1, y1, x2, y2, wall='#', floor=0, light=None, power=False, secret=False, dark=False):
    for y in range(y1 - 1, y2 + 2):
        for x in range(x1 - 1, x2 + 2):
            if x1 <= x <= x2 and y1 <= y <= y2: G[y][x] = '.'
            elif G[y][x] == '#': G[y][x] = wall
    z = dict(id=zid, name=name, x1=x1, y1=y1, x2=x2, y2=y2, floor=FLOORS[floor], power=power, secret=secret, dark=dark)
    if light: z['light'] = light
    ZONES.append(z)


def block(x1, y1, x2, y2, ch):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1): G[y][x] = ch


def wall(x, y, ch):
    assert G[y][x] != '.', ('wall on floor', x, y, ch)
    G[y][x] = ch


def put(s):
    for tok in s.split():
        ch, xy = tok[0], tok[1:]
        x, y = map(int, xy.split(','))
        assert G[y][x] == '.', ('object off floor', ch, x, y, G[y][x])
        assert O[y][x] == ' ', ('dup', ch, x, y, O[y][x])
        O[y][x] = ch


COOL, WARD, SICK, AMBER, LAB, RED = [.72, .86, 1], [.92, .95, 1], [.7, 1, .78], [1, .8, .5], [.6, 1, .85], [1, .45, .4]
# ---------- rooms ----------
room('platform', 'TRAM PLATFORM F', 34, 3, 62, 9, 'h', 2, COOL)
room('downline', 'TRAM PLATFORM F // DOWN LINE', 64, 3, 80, 9, 'h', 2, COOL)
room('lobby', 'MAIN HOSPITAL LOBBY', 32, 11, 62, 28, 'c', 4, WARD, power=True)
room('lounge', "DOCTORS' LOUNGE", 64, 12, 70, 16, '=', 4, AMBER, secret=True)
room('triage', 'TRIAGE', 6, 11, 30, 26, 'c', 3, WARD)
room('ward1', 'WARD 1', 4, 28, 17, 44, 'c', 3, AMBER)
room('ward2', 'WARD 2 // ISOLATION', 19, 28, 30, 44, 'c', 3, SICK, dark=True)
room('linen', 'LINEN CHUTE', 4, 46, 10, 49, '=', 2, secret=True)
room('service', 'SERVICE CORRIDOR', 20, 46, 22, 58, 'p', 2, COOL, dark=True)
room('stash', 'MORGUE ANNEX', 26, 49, 32, 53, 'm', 1, [.6, .7, 1], secret=True)
room('pharmacy', 'PHARMACY', 34, 30, 50, 38, 'c', 3, LAB)
room('records', 'RECORDS VAULT', 52, 30, 60, 36, '=', 4, [.8, .5, 1], secret=True)   # the book in the case
room('pathology', 'PATHOLOGY', 34, 40, 56, 56, 'm', 1, [.7, .85, .95])
room('eastcorr', 'EAST CORRIDOR', 64, 20, 74, 22, 'c', 3, WARD)
room('eastcorr2', 'EAST CORRIDOR', 72, 23, 74, 36, 'c', 3, WARD)
room('imaging', 'IMAGING', 58, 38, 78, 56, 'x', 3, [.55, .75, 1], dark=True)
room('darkroom', 'DARKROOM', 80, 40, 86, 44, '=', 2, RED, secret=True)
room('scrub', 'SCRUB HALL', 64, 58, 78, 66, 'c', 3, WARD)
room('theater1', 'OPERATING THEATER 1', 64, 68, 70, 76, 'c', 3, WARD)
room('theater2', 'OPERATING THEATER 2', 72, 68, 78, 76, 'c', 3, WARD)
room('theater', 'MAIN OPERATING THEATER', 40, 60, 62, 78, 'c', 3, [1, .95, .85])
room('research', 'RESEARCH WING', 16, 60, 38, 74, 'g', 1, LAB)
room('okafor', "OKAFOR'S SEALED LAB", 4, 60, 14, 70, 'g', 1, LAB)

# ---------- obstacles ----------
block(36, 3, 60, 3, 'T')                                        # the up-line tram car Buck rode in on
block(66, 3, 78, 3, 'T')                                        # the down-line car
block(43, 19, 51, 20, '=')                                      # reception desk (the floor-plan terminal is on it)
for x1 in (36, 57): block(x1, 14, x1 + 1, 15, '='); block(x1, 24, x1 + 1, 25, '=')   # lobby pillars
for y in (14, 18, 22): block(9, y, 13, y, '='); block(20, y, 24, y, '=')          # triage curtain bays
for y in (31, 35, 39): block(6, y, 9, y, '=')                   # ward 1 bed partitions
for y in (31, 35, 39): block(27, y, 30, y, '=')                 # ward 2 isolation cubicles
block(37, 32, 47, 32, '='); block(37, 35, 47, 35, '=')          # pharmacy shelving
for x1 in (38, 44, 50): block(x1, 44, x1 + 1, 45, '=')          # pathology lab benches
block(36, 51, 54, 51, 'm')                                      # morgue drawer bank
for x1, y1 in [(61, 42), (69, 42), (61, 50), (69, 50)]:
    block(x1, y1, x1 + 2, y1 + 1, '=')                          # imaging scanners
block(67, 61, 75, 61, '=')                                      # scrub sinks
block(46, 62, 56, 62, '=')                                      # the gallery rail (glass above)
for x1, y1 in [(20, 63), (27, 63), (20, 69), (27, 69), (33, 66)]:
    block(x1, y1, x1 + 2, y1 + 1, '=')                          # research benches

# ---------- doors ----------
for (x, y, c) in [(48, 10, 'D'), (63, 6, '8'), (63, 14, 'X'), (31, 18, 'D'), (10, 27, 'D'), (25, 27, 'D'),
                  (7, 45, 'X'), (21, 45, '9'), (21, 59, '9'), (33, 51, 'X'), (42, 29, '6'), (51, 33, 'X'),
                  (42, 39, 'D'), (57, 48, '5'), (63, 21, '5'), (73, 37, 'D'), (79, 42, 'X'), (70, 57, 'D'),
                  (67, 67, '5'), (75, 67, '5'), (63, 62, 'D'), (39, 66, '7'), (15, 65, 'D')]:
    assert G[y][x] != '.', ('door on floor', x, y)
    G[y][x] = c

# ---------- special walls ----------
for x in range(36, 61):
    if G[2][x] == 'h': wall(x, 2, 'w')
wall(48, 2, 'W')                                                # Ruin through one window
wall(47, 19, 'F')                                               # floor-plan terminal on the reception desk
wall(41, 29, 'K')                                               # pharmacy keypad beside its door
for y in range(61, 70): wall(3, y, 'O')                         # Okafor's lab, behind the glass
wall(3, 65, 'I')                                                # the intercom in the middle of the glass
for x in range(58, 79):
    if G[37][x] == 'x': wall(x, 37, 'x')
for (x, y) in [(35, 10), (31, 22), (49, 29), (57, 44), (77, 57), (30, 59)]: wall(x, y, 'Q')
for y in range(41, 56, 3): wall(33, y, 'm') if G[y][33] in '#m' else None   # morgue drawers on pathology's west wall
wall(81, 6, 'L')                                                # departure lever behind glass
# One or two vents per open room, on a plain wall cell next to its floor (vents clang and crawlers use them).
VENTS = []
for z in ZONES:
    if z['secret']: continue
    cands = [(x, z['y1'] - 1) for x in range(z['x1'] + 1, z['x2'])] + [(x, z['y2'] + 1) for x in range(z['x2'] - 1, z['x1'], -1)]
    cands = [(x, y) for (x, y) in cands if G[y][x] in '#=chpgmx' and G[y - 1][x] not in '.' * 0 + 'DX56789' and G[y + 1][x] not in 'DX56789']
    picks = cands[len(cands) // 4: len(cands) // 4 + 1] + (cands[3 * len(cands) // 4: 3 * len(cands) // 4 + 1] if z['x2'] - z['x1'] > 14 else [])
    VENTS += picks
for (x, y) in VENTS:
    assert G[y][x] not in '.DX56789QFKOILW', ('vent on bad cell', x, y, G[y][x]); wall(x, y, 'v')
for (x, y, c) in [(33, 26, 's'), (5, 15, 'b'), (31, 36, 'b'), (18, 41, 's'), (33, 46, 'b'), (79, 46, 's'), (63, 74, 'b'),
                  (39, 71, 's'), (25, 59, 's'), (61, 79, 'b')]:
    if G[y][x] not in '.DX56789QFKOILWv': wall(x, y, c)

# ---------- objects ----------
put('@48,6 h40,7 c56,6 k38,8 K60,5 K60,8 $61,9 +36,9 e44,5 l52,8')                                          # platform
put('h65,7 H79,8 $79,4 k70,8')                                                                             # down line
put('h34,12 n40,23 h55,26 c52,13 C45,27 Y60,22 s40,13 '
    'l46,22 $32,28 $62,11 $45,16 e33,17 +61,18 a39,27 b52,23 b55,23 k36,21')                                  # lobby
put('$70,12 &66,16 *69,14 m64,12')                                                                         # doctors' lounge
put('h7,12 H29,12 n17,20 N28,24 c8,25 y11,16 Y22,16 Y23,20 615,12 726,25 s29,18 '
    'l18,17 $6,11 $30,26 +28,13 *7,20 e27,20 b10,12 b21,12 b11,25 b22,25 k15,16')                      # triage
put('h5,29 H15,30 y8,33 Y8,37 n15,37 C16,33 x13,29 617,40 r12,35 R6,30 '
    'l14,41 $4,44 $17,28 +16,43 e5,38 b5,32 b5,36 b5,40 k10,38')                                        # ward 1
put('h20,29 H30,29 y29,33 Y29,37 321,30 d23,36 D21,42 n25,34 N20,38 r22,31 R27,43 426,40 s24,29 '
    'l23,40 $19,44 $30,44 +20,32 *24,43 a26,38 b29,32 b29,36 b29,40 k22,35')                            # ward 2
put('$4,46 u10,49 o7,48')                                                                                  # linen chute
put('c21,48 C20,55 $22,52 +21,57')                                                                         # service corridor
put('$26,49 &32,53 m29,51 i27,53')                                                                         # morgue annex
put('h35,31 H49,31 n42,37 N36,34 c48,37 s49,34 l44,36 $34,38 $50,30 +46,34 *38,37 +36,37 e45,31')   # pharmacy
put('j56,33 $60,30 *52,36 o58,36')                                                                         # records vault: the book in the case
put('V41,48 A41,47 h35,41 H55,41 n47,42 N36,47 C40,54 y45,53 Y52,53 x50,49 z36,55 Z55,55 '
    '146,41 645,55 l35,43 l52,46 $34,40 $56,56 $43,53 m42,48 m43,48 +55,45 e38,42 k40,47 k49,55 k37,53') # pathology
put('h65,21 H70,20 n68,22 $74,20 m66,22')                                                                  # east corridor
put('c73,26 C72,33 $74,36 +73,24')                                                                         # east corridor (south leg)
put('w76,54 h59,39 H77,39 n60,47 N66,47 n74,47 C76,45 r59,55 R67,55 S60,53 x65,53 z74,40 '
    '166,40 773,51 d72,53 D59,45 l66,45 $58,38 $78,56 m60,40 m76,40 +77,52 e62,55 a72,39 M61,41 M69,41') # imaging
put('$86,40 u84,44 &80,44 m82,42')                                                                         # darkroom
put('h65,59 H77,59 n71,63 N65,65 s66,60 S76,60 x71,65 l64,64 $78,58 $64,66 m70,64 +68,59 e74,64')   # scrub hall
put('n66,70 N69,74 h64,73 l67,72 $70,76 m64,76 +65,69 A67,71')                                           # theater 1
put('n75,70 N77,74 h72,73 $78,76 *74,69 e77,69 A75,71')                                            # theater 2
put('B51,70 m41,61 m61,61 m41,77 m61,77 +44,77 +58,77 *51,77 e41,69 e61,69 $40,78 $62,60 A51,74')         # main theater
put('h17,61 H37,61 n24,67 N31,67 C36,73 s25,61 S30,73 x37,68 616,68 l23,62 l31,71 $16,74 $38,60 '
    '+18,66 *34,62 e36,72 a17,70 m26,73')                                                                  # research wing
put('$14,70 +13,61 k12,69')                                                                          # observation room

# ---------- logs (placement order = cell order) and asset names ----------
LOGS = {(52, 8): 'adeyemi_triage', (46, 22): 'sable_reclass', (18, 17): 'reyes_start', (14, 41): 'adeyemi_ward1',
        (23, 40): 'adeyemi_ward2', (44, 36): 'reyes_sewing', (35, 43): 'okafor_autopsy', (52, 46): 'brandt_drawers',
        (66, 45): 'brandt_orderlies', (64, 64): 'whitcombe_reattach', (67, 72): 'whitcombe_last',
        (23, 62): 'okafor_specs', (31, 71): 'okafor_choir'}
ASSETS = {(61, 9): 'Tram platform clock', (79, 4): 'Down-line signal box', (32, 28): 'Hospital directory board',
          (62, 11): 'Lobby defibrillator station', (45, 16): 'Admissions terminal', (70, 12): 'Lounge espresso machine',
          (6, 11): 'Triage sorting tags', (30, 26): 'Crash cart', (4, 44): 'Ward 1 nurse call panel', (17, 28): 'IV pump rack', (19, 44): 'Isolation air handler', (30, 44): 'Negative-pressure gauge', (4, 46): 'Laundry cart', (22, 52): 'Service lift motor', (26, 49): 'Cold-store body tray',
          (34, 38): 'Dispensary robot', (50, 30): 'Controlled-substance safe', (60, 30): 'Records microfiche reader', (34, 40): 'Morgue drawer bank', (56, 56): 'Bone saw',
          (43, 53): 'Specimen fridge', (74, 20): 'Linen cart',
          (74, 36): 'Wheelchair rack', (58, 38): 'X-ray tube head', (78, 56): 'MRI coil',
          (86, 40): 'Film developer',
          (78, 58): 'Autoclave', (64, 66): 'Scrub sink sensor', (70, 76): 'Anesthesia cart',
          (78, 76): 'Surgical light head', (40, 78): 'Gallery microphone', (62, 60): 'Instrument tray',
          (16, 74): 'Centrifuge', (38, 60): 'Cell incubator', (14, 70): 'Decon hatch controls'}
SECRET_TEX = {'#': 'crack_hull', '=': 'crack_hull2', 'c': 'crack_clinic', 'g': 'crack_glass', 'm': 'crack_morgue',
              'x': 'crack_clinic', 'p': 'crack_pipe', 'h': 'crack_haz'}


def zone_at(x, y):
    """The zone a cell belongs to; later zones sit on top of earlier ones, as in the game."""
    return next((z['id'] for z in ZONES[::-1] if z['x1'] <= x <= z['x2'] and z['y1'] <= y <= z['y2']), None)


def main(out):
    logs, assets, doors = [], [], []
    for y in range(H):
        for x in range(W):
            if O[y][x] == 'l': logs.append(dict(x=x, y=y, log=LOGS[(x, y)]))
            if O[y][x] == '$': assets.append(dict(x=x, y=y, name=ASSETS[(x, y)]))
            if G[y][x] == 'X':   # a secret door wears a cracked copy of the wall beside it
                side = next(G[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if G[y + dy][x + dx] not in '.X')
                doors.append(dict(x=x, y=y, tex=SECRET_TEX.get(side, 'crack_hull')))
    assert len(logs) == len(LOGS) and len(assets) == len(ASSETS), (len(logs), len(LOGS), len(assets), len(ASSETS))
    level = dict(w=W, h=H, geo=[''.join(r) for r in G], obj=[''.join(r) for r in O], zones=ZONES, logs=logs, assets=assets, doors=doors)
    json.dump(level, open(out, 'w'))
    print('built', out, f'{len(ZONES)} zones, {len(logs)} logs, {len(assets)} asset tags, {len(doors)} secret doors')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'level.json')
