"""Scores for the cut scenes and movies of the playtest Decks 05 to 12 (Dec 21), in music.py's format and with its
instruments: each is timed to its scene (scenes_dev.py) the way music.py times Part 1's. build_dev.py adds them to
packs-dev's core music.json and points each deck's scenes at them (deck.json `music.cutscenes`), with HB_ENGINE=1.13.
Everything here is original, written for the game and rendered by the engine's synth."""

def mel(spec):
    out = []
    for tok in spec.split():
        n, l = tok.split(":"); l = int(l)
        out += [n] + ["-" if n != "." else "."] * (l - 1)
    return out

def seq(spec, rate=2, at=0, bars_total=None, steps=16):
    toks = ["."] * int(at * steps / rate) + mel(spec)
    if bars_total:
        n = int(bars_total * steps / rate)
        toks = (toks + ["."] * n)[:n]
    return " ".join(toks)

def P(inst, play, **kw):
    d = {"inst": inst, "play": play}; d.update(kw); return d

FOUR = "x...x...x...x..."
BACK = "....x.......x..."
OFFH = "..x...x...x...x."
T = {}

# Boss payoffs, 10.6 s (Decks 05 to 12, devkit.payoff): a bar is 2.47 s, so the stamp (7.4 s) lands on bar 3.
T["cut-pay-dev"] = {
    "bpm": 97.297, "bars": 5, "loop": False, "tail": 5, "chords": "Em:1 C:1 B:1 E:2",
    "stems": {"bed": [
        P("padDark", "chord", oct=4, bars="0-2", vel=0.8), P("bassPulse", "bass", oct=2, rhythm="x...x...x...x.x.", bars="0-2"),
        P("tom", "drum", rhythm="........x.x.xxxx", bars="2"), P("riser2", "seq", rate=16, notes=". . B3 - ."),
        P("boom", "drum", rhythm="x...............", bars="3"), P("crash", "drum", rhythm="x...............", bars="3"),
        P("brass", "chord", oct=4, bars="3-4"), P("pad", "chord", oct=4, bars="3-4"),
        P("kick", "drum", rhythm=FOUR, bars="3"), P("snareBig", "drum", rhythm=BACK, bars="3"),
    ]},
}
# Deck 07, caught by Pruitt (about 5 s): one hit and a held, falling chord.
T["cut-caught"] = {
    "bpm": 100, "bars": 2, "loop": False, "tail": 4, "chords": "Cm:1 Ab:1",
    "stems": {"bed": [P("boom", "drum", rhythm="x...............", bars="0"), P("stab", "chord", oct=4, bars="0"),
                      P("padDark", "chord", oct=3, bars="0-1"), P("subdrone", "drone", oct=1)],
              "air": [P("groanSyn", "drone", note="C3", vel=0.7)]},
}
# Deck 07, the capture movie (Dec 30), 52 s at 81.9 bpm (a bar is 2.93 s): the tram 0-4, the empty platform 4-6, the klaxon on
# bar 7 (20.5 s), the husks 7-9, the hit on bar 10 (29.3 s), the long drag 11-14 under a heartbeat, and the cell door on
# bar 15 (43.95 s).
T["cut-capture"] = {
    "bpm": 81.911, "bars": 18, "loop": False, "tail": 5, "chords": "Em:2 C:1 D:1 Em:2 F:1 Em:1 F:1 B:1 Em:1 F:1 Em:2 F:1 Em:3",
    "stems": {"bed": [
        P("pad", "chord", oct=4, bars="0-3", vel=0.8), P("bassSoft", "bass", oct=2, rhythm="x.......x.......", bars="0-3"),
        P("arp", "arp", oct=4, pattern="0 2 1 2", rate=1, bars="0-3", vel=0.6), P("hat", "drum", rhythm=OFFH, bars="1-3", vel=0.6),
        P("subdrone", "drone", oct=1, bars="4-6,10-17"), P("bell", "seq", rate=4, notes=" ".join(["."] * 16 + "B4 . . . C5 . . . B4 . F4 .".split() + ["."] * 44)),
        P("bassPulse", "bass", oct=2, rhythm="x.x.x.x.x.x.xxxx", bars="7-9"), P("tom", "drum", rhythm="x..x..x.x..x..x.", bars="7-8"),
        P("tom", "drum", rhythm="x.x.x.x.xxxxxxxx", bars="9"), P("brass", "chord", oct=3, bars="7-9"),
        P("boom", "drum", rhythm="x...............", bars="7,10,15"), P("crash", "drum", rhythm="x...............", bars="10"), P("stab", "chord", oct=4, bars="10,15"),
        P("heart", "drum", rhythm="x..x....x..x....", bars="11-14", vel=0.8), P("padDark", "chord", oct=3, bars="11-17"), P("choir", "chord", oct=4, bars="13-14", vel=0.5),
    ], "air": [P("groanSyn", "drone", note="E3", vel=0.5)]},
}
# Deck 05, Rhee wakes, 23 s at 80 bpm (a bar is 3 s): cold glass and a little warmth when she points the way.
T["cut-rhee"] = {
    "bpm": 80, "bars": 8, "loop": False, "tail": 4, "master": 0.6, "chords": "F#m:1 Dmaj7:1 F#m:1 Bm9:1 E:1 Dmaj7:1 Bm9:1 F#m:1",
    "stems": {"bed": [P("pad", "chord", oct=4, vel=0.65), P("subdrone", "drone", oct=1),
                      P("glass", "arp", oct=5, pattern="0 2 1 3", rate=4, bars="3-6", vel=0.55), P("bell", "sparse", oct=5, density=0.3, rate=4)],
              "air": [P("hiss", "drone", note="F#5")]},
}
# Deck 06, Moss in person, 30 s at 80 bpm: warm under the talk, uneasy under the limp (the bVI in the turn).
T["cut-moss"] = {
    "bpm": 80, "bars": 10, "loop": False, "tail": 4, "master": 0.6, "chords": "Am:2 Fmaj7:2 C:2 G:1 E7:1 Am:2",
    "stems": {"bed": [P("pad", "chord", oct=4, vel=0.6), P("bassSoft", "bass", oct=2, rhythm="x.......x.......", vel=0.55),
                      P("arpSoft", "arp", oct=5, pattern="0 1 2 1", rate=4, bars="2-7", vel=0.5),
                      P("glass", "seq", rate=2, notes=seq("E5:4 D5:2 C5:2 B4:6 .:2 C5:4 A4:4 G4:4 B4:4 A4:8", at=4, bars_total=10))],
              "air": [P("hiss", "drone", note="A5")]},
}
# Deck 08, the contract, 11.6 s at 72.7 bpm (a bar is 3.3 s): reading, then the stamp on bar 2 (6.6 s).
T["cut-contract"] = {
    "bpm": 72.727, "bars": 4, "loop": False, "tail": 4, "chords": "Bbm:1 Gb:1 F:2",
    "stems": {"bed": [P("padDark", "chord", oct=4, bars="0-1"), P("bell", "seq", rate=4, notes="F5 . Db5 . Bb4 . . . F5 . Db5 . C5 . . . ."),
                      P("heart", "drum", rhythm="x.......x.......", bars="0-1", vel=0.6),
                      P("boom", "drum", rhythm="x...............", bars="2"), P("stab", "chord", oct=4, bars="2"),
                      P("strings", "chord", oct=4, bars="2-3", vel=0.7), P("subdrone", "drone", oct=1, bars="2-3")]},
}
# Deck 09, the drill, 9.6 s at 184.6 bpm (a bar is 1.3 s): the motor building to the break-through on bar 2 (2.6 s).
T["cut-drill"] = {
    "bpm": 184.615, "bars": 7, "loop": False, "tail": 3, "chords": "Dm:2 Bb:2 A:3",
    "stems": {"bed": [P("bassPulse", "bass", oct=2, rhythm="xxxxxxxxxxxxxxxx", bars="0-1"), P("tom", "drum", rhythm="x.x.x.x.xxxxxxxx", bars="1"),
                      P("riser", "seq", rate=16, notes="D3 - . . ."), P("kickBig", "drum", rhythm="x...x...x...x...", bars="2-6"),
                      P("boom", "drum", rhythm="x...............", bars="2"), P("crash", "drum", rhythm="x...............", bars="2"),
                      P("brass", "chord", oct=3, bars="2-4"), P("bass", "bass", oct=2, rhythm="xoxoxoxoxoxoxoxo", bars="2-6")]},
}
# Deck 10, Moss tells him, 21.6 s at 70 bpm (a bar is 3.43 s): quiet, a slow fall in the bass.
T["cut-reveal"] = {
    "bpm": 70, "bars": 7, "loop": False, "tail": 5, "master": 0.55, "chords": "Am:1 G:1 C:1 G:1 F:1 Dm:1 E:1",
    "stems": {"bed": [P("pad", "chord", oct=4, vel=0.6), P("bassSoft", "bass", oct=2, rhythm="x...............", vel=0.55),
                      P("strings", "chord", oct=5, bars="3-6", vel=0.5), P("bell", "sparse", oct=5, density=0.25, rate=4)],
              "air": [P("wind", "drone", note="A2", vel=0.4)]},
}
# Deck 11, the Seal, 17.4 s at 76 bpm (a bar is 3.16 s): the choir swells as the Seal opens (bar 1), thins as the radio
# dies (bar 3), and the last bars are only the drone.
T["cut-seal"] = {
    "bpm": 75.95, "bars": 6, "loop": False, "tail": 5, "chords": "Dm:1 Bb:1 Gm:1 A:1 Dm:2",
    "stems": {"bed": [P("padDark", "chord", oct=4, bars="0"), P("choir", "chord", oct=4, bars="1-3"), P("boom", "drum", rhythm="x...............", bars="1"),
                      P("glass", "arp", oct=5, pattern="0 1 2 3", rate=4, bars="1-2", vel=0.5), P("subdrone", "drone", oct=1)],
              "air": [P("groanSyn", "drone", note="D3", vel=0.4)]},
}
# Deck 08, End of Part Two, 64 s at 120 bpm: the tram 0-9, the spine 10-14, Ruin 15-21, the tram 22-26, the end card 27-31.
B2 = 32
T["cut-part2"] = {
    "bpm": 120, "bars": B2, "loop": False, "tail": 6, "pump": {"depth": 0.3, "release": 0.5},
    "chords": "Em:2 C:2 G:2 D:2 Em:2 C:1 B:1 Am:2 C:2 B:1 Em:1 C:1 D:1 Em:2 C:1 D:1 Em:2 C:2 Am:1 B:1 Em:2 C:1 B:1",
    "stems": {"bed": [
        P("pad", "chord", oct=4, bars="0-9,22-31", vel=0.8), P("padDark", "chord", oct=4, bars="10-21"),
        P("bassSoft", "bass", oct=2, rhythm="x.......x.......", bars="0-9,22-31"),
        P("arp", "arp", oct=4, pattern="0 2 1 2", rate=1, bars="0-9,22-26", vel=0.8),
        P("kick", "drum", rhythm=FOUR, bars="2-9,22-26"), P("hat", "drum", rhythm=OFFH, bars="2-9,22-26"),
        P("tom", "drum", rhythm="x..x..x.x..x..x.", bars="10-14"), P("subdrone", "drone", oct=1, bars="10-21"),
        P("choir", "chord", oct=4, bars="15-21", vel=0.8), P("heart", "drum", rhythm="x..x............", bars="15-21"),
        P("crash", "drum", rhythm="x...............", bars="10,15,27"),
        P("boom", "drum", rhythm="x...............", bars="27"), P("brass", "chord", oct=4, bars="27-31"),
        P("lead", "seq", rate=2, notes=seq("B4:4 E5:4 G5:4 F#5:2 E5:2 D5:6 B4:2 C5:4 A4:4 B4:8", at=27, bars_total=B2)),
    ], "air": [P("wind", "drone", note="E2", vel=0.5)]},
}
# Deck 12, the ending, 76 s at 120 bpm: the core 0-5, the drill falling 6-11 (the hit on bar 10, 20 s), the Maiden flying
# home 12-25 (the theme, in the major at last), the end card 26-32 with the choir, and the stinger 33-37: only a low
# drone and one bell before "Payment received."
B3 = 38
T["cut-ending"] = {
    "bpm": 120, "bars": B3, "loop": False, "tail": 6, "pump": {"depth": 0.3, "release": 0.5},
    "chords": "Am:2 F:2 Dm:1 E:1 Am:2 F:1 E:1 Bb:1 A:1 C:2 G:2 Am:2 F:2 C:2 G:2 F:1 G:1 C:2 F:2 G:2 C:3 Am:2 F:2 C:2",
    "stems": {"bed": [
        P("padDark", "chord", oct=4, bars="0-11"), P("heart", "drum", rhythm="x..x............", bars="0-5"),
        P("subdrone", "drone", oct=1, bars="0-11,33-37"), P("tom", "drum", rhythm="x..x..x.x..x..x.", bars="6-9"),
        P("riser2", "seq", rate=16, notes=" ".join(["."] * 8 + ["A3", "-"] + ["."] * 28)),
        P("boom", "drum", rhythm="x...............", bars="10,26"), P("crash", "drum", rhythm="x...............", bars="10,12,20,26"),
        P("pad", "chord", oct=4, bars="12-32", vel=0.85), P("bassSoft", "bass", oct=2, rhythm="x.......x.......", bars="12-32"),
        P("arp", "arp", oct=4, pattern="0 1 2 1", rate=1, bars="12-25", vel=0.8),
        P("kick", "drum", rhythm=FOUR, bars="14-25"), P("hat", "drum", rhythm=OFFH, bars="14-25"),
        P("lead", "seq", rate=2, notes=seq("E5:4 G5:4 C6:4 B5:2 G5:2 A5:6 F5:2 G5:4 E5:4 D5:4 C5:4 E5:4 G5:4 C6:4 D6:4 E6:8", at=16, bars_total=B3)),
        P("choir", "chord", oct=4, bars="26-32"), P("brass", "chord", oct=4, bars="26"),
        P("glass", "seq", rate=2, notes=seq("C6:4 B5:2 G5:2 A5:4 E5:4 F5:4 G5:4 C5:8", at=26, bars_total=B3)),
        P("bell", "seq", rate=4, notes=" ".join(["."] * (35 * 4) + ["A4"] + ["."] * 11)),
    ], "air": [P("wind", "drone", note="A2", vel=0.5)]},
}

# Which scene plays which score, per deck (deck.json music.cutscenes).
CUES = {
    'deck-05': {'rhee_wake': 'cut-rhee', 'nine_payoff': 'cut-pay-dev'},
    'deck-06': {'moss_meet': 'cut-moss', 'foreman_payoff': 'cut-pay-dev'},
    'deck-07': {'opening': 'cut-capture', 'caught': 'cut-caught', 'sergeant_payoff': 'cut-pay-dev'},
    'deck-08': {'contract': 'cut-contract', 'part2': 'cut-part2', 'liaison_payoff': 'cut-pay-dev'},
    'deck-09': {'drill': 'cut-drill', 'matriarch_payoff': 'cut-pay-dev'},
    'deck-10': {'moss_reveal': 'cut-reveal', 'heart_payoff': 'cut-pay-dev'},
    'deck-11': {'seal_open': 'cut-seal'},
    'deck-12': {'ending': 'cut-ending', 'lienholder_payoff': 'cut-pay-dev'},
}
