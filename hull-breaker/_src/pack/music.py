# Writes Hull Breaker's soundtrack score (core/music.json). Everything here is original: chords, lines and sounds
# are written for the game and rendered by the engine's own synth (MusicRenderer); nothing is sampled.
#   python3 music.py <packs>/core/music.json
# Listen with the engine: hbtool music <music.json> <out-folder> [track ...] (HB_STEMS=1 writes each stem too).
import json, sys, copy

# ---- instruments -------------------------------------------------------------------------------------------------
INSTR = {
  # pads
  "pad":      {"osc": "saw", "voices": 5, "detune": 22, "width": 0.9, "env": [1.4, 1.2, 0.85, 2.8], "cutoff": 1500, "res": 0.12, "keytrack": 0.3, "flfo": [0.07, 0.35], "chorus": 0.6, "rev": 0.55, "gain": 0.30},
  "padDark":  {"osc": "saw", "voices": 5, "detune": 14, "width": 0.9, "env": [2.5, 1.5, 0.9, 3.5], "cutoff": 700, "res": 0.2, "poles": 4, "flfo": [0.05, 0.6], "chorus": 0.5, "rev": 0.65, "gain": 0.36},
  "glass":    {"osc": "tri", "osc2": "sine", "osc2Semi": 12, "osc2Mix": 0.4, "voices": 3, "detune": 9, "width": 0.8, "env": [0.9, 1.5, 0.7, 3.0], "cutoff": 4000, "chorus": 0.7, "rev": 0.7, "dly": 0.25, "gain": 0.26},
  "choir":    {"osc": "saw", "voices": 7, "detune": 16, "width": 1.0, "env": [1.8, 1, 0.9, 3], "cutoff": 900, "res": 0.55, "filter": "bp", "vib": [4.6, 9], "flfo": [0.11, 0.5], "chorus": 0.8, "rev": 0.8, "gain": 0.42},
  "strings":  {"osc": "saw", "voices": 4, "detune": 12, "width": 0.7, "env": [0.6, 1.0, 0.85, 1.6], "cutoff": 2400, "res": 0.05, "keytrack": 0.4, "vib": [5.2, 7], "chorus": 0.4, "rev": 0.5, "gain": 0.26},
  # bass
  "bass":     {"osc": "saw", "sub": 0.6, "env": [0.003, 0.25, 0.55, 0.06], "cutoff": 420, "res": 0.25, "poles": 4, "fenv": 2.6, "fenvAdsr": [0.001, 0.14, 0.0, 0.08], "drive": 0.35, "pump": 0.7, "rev": 0.0, "gain": 0.55},
  "bassSoft": {"osc": "saw", "sub": 0.8, "env": [0.01, 0.4, 0.7, 0.15], "cutoff": 300, "res": 0.15, "poles": 4, "fenv": 1.4, "fenvAdsr": [0.005, 0.3, 0.0, 0.2], "pump": 0.4, "rev": 0.05, "gain": 0.5},
  "bassPulse":{"osc": "square", "sub": 0.5, "env": [0.002, 0.12, 0.3, 0.05], "cutoff": 520, "res": 0.35, "poles": 4, "fenv": 2.2, "fenvAdsr": [0.001, 0.09, 0.0, 0.05], "drive": 0.5, "pump": 0.5, "gain": 0.45},
  "subdrone": {"osc": "sine", "osc2": "tri", "osc2Semi": 12, "osc2Mix": 0.15, "env": [3, 1, 1, 4], "cutoff": 400, "flfo": [0.09, 0.4], "rev": 0.2, "gain": 0.5},
  # leads and arps
  "arp":      {"osc": "pulse", "pw": 0.3, "env": [0.002, 0.14, 0.25, 0.12], "cutoff": 1600, "res": 0.3, "fenv": 1.8, "fenvAdsr": [0.001, 0.12, 0.1, 0.1], "keytrack": 0.5, "dly": 0.45, "rev": 0.3, "gain": 0.20},
  "arpSoft":  {"osc": "tri", "osc2": "pulse", "osc2Mix": 0.25, "env": [0.004, 0.25, 0.2, 0.2], "cutoff": 2600, "dly": 0.55, "rev": 0.45, "gain": 0.22},
  "pluck":    {"osc": "saw", "voices": 2, "detune": 8, "width": 0.6, "env": [0.001, 0.22, 0.0, 0.2], "cutoff": 900, "res": 0.4, "fenv": 3.0, "fenvAdsr": [0.001, 0.18, 0.0, 0.15], "dly": 0.5, "rev": 0.35, "gain": 0.26},
  "lead":     {"osc": "saw", "voices": 3, "detune": 11, "width": 0.4, "osc2": "square", "osc2Semi": 12, "osc2Mix": 0.18, "env": [0.02, 0.4, 0.75, 0.35], "cutoff": 3000, "res": 0.2, "fenv": 1.0, "fenvAdsr": [0.01, 0.5, 0.3, 0.3], "vib": [5.4, 14], "dly": 0.4, "rev": 0.4, "gain": 0.24},
  "bell":     {"osc": "sine", "osc2": "sine", "osc2Semi": 24, "osc2Cents": 17, "osc2Mix": 0.5, "env": [0.001, 1.6, 0.0, 1.6], "cutoff": 8000, "dly": 0.5, "rev": 0.7, "gain": 0.25},
  "brass":    {"osc": "saw", "voices": 4, "detune": 10, "width": 0.7, "env": [0.06, 0.5, 0.8, 0.5], "cutoff": 900, "res": 0.1, "fenv": 1.8, "fenvAdsr": [0.08, 0.6, 0.2, 0.4], "drive": 0.2, "rev": 0.45, "chorus": 0.3, "gain": 0.30},
  "stab":     {"osc": "saw", "voices": 4, "detune": 14, "width": 0.8, "env": [0.002, 0.35, 0.0, 0.3], "cutoff": 1400, "res": 0.2, "fenv": 2.0, "fenvAdsr": [0.001, 0.2, 0.0, 0.2], "rev": 0.5, "dly": 0.3, "gain": 0.28},
  "zap":      {"osc": "saw", "bend": 24, "bendTime": 0.12, "env": [0.001, 0.25, 0.0, 0.15], "cutoff": 2400, "res": 0.4, "dly": 0.4, "rev": 0.4, "gain": 0.16},
  # atmosphere
  "wind":     {"osc": "noise", "env": [3, 1, 1, 4], "cutoff": 500, "res": 0.6, "filter": "bp", "flfo": [0.06, 1.4], "rev": 0.5, "gain": 0.30},
  "hiss":     {"osc": "noise", "env": [2, 1, 1, 3], "cutoff": 5500, "res": 0.3, "filter": "hp", "flfo": [0.13, 0.5], "rev": 0.3, "gain": 0.05},
  "ping":     {"osc": "sine", "env": [0.002, 1.2, 0.0, 1.2], "cutoff": 6000, "dly": 0.6, "rev": 0.8, "gain": 0.22},
  "groanSyn": {"osc": "saw", "voices": 3, "detune": 40, "width": 1, "env": [2, 2, 0.6, 3], "cutoff": 300, "res": 0.7, "filter": "bp", "flfo": [0.2, 0.8], "vib": [0.3, 60], "rev": 0.7, "gain": 0.25},
  "riser":    {"osc": "noise", "env": [6, 0.1, 1, 0.3], "cutoff": 300, "res": 0.5, "filter": "bp", "fenv": 4.0, "fenvAdsr": [6, 0.1, 1, 0.3], "rev": 0.5, "gain": 0.22},
  # drums
  "kick":     {"drum": "kick", "pitch": 140, "pitchEnd": 46, "decay": 0.38, "snap": 0.5, "gain": 0.9, "rev": 0.02},
  "kickBig":  {"drum": "kick", "pitch": 120, "pitchEnd": 38, "decay": 0.7, "snap": 0.4, "gain": 1.0, "rev": 0.15},
  "snare":    {"drum": "snare", "pitch": 185, "tone": 0.45, "noise": 1.0, "gate": 0.26, "cutoff": 6000, "gain": 0.55, "rev": 0.35},
  "snareBig": {"drum": "snare", "pitch": 170, "tone": 0.5, "noise": 1.0, "gate": 0.36, "cutoff": 5000, "gain": 0.65, "rev": 0.6},
  "clap":     {"drum": "clap", "decay": 0.16, "cutoff": 1500, "gain": 0.5, "rev": 0.4},
  "hat":      {"drum": "hat", "decay": 0.04, "cutoff": 8500, "gain": 0.20, "rev": 0.05, "pan": 0.2},
  "hatOpen":  {"drum": "hat", "decay": 0.22, "cutoff": 7500, "gain": 0.14, "rev": 0.1, "pan": 0.2},
  "tom":      {"drum": "tom", "pitch": 95, "decay": 0.45, "noise": 0.1, "gain": 0.55, "rev": 0.4, "pan": -0.2},
  "tomHi":    {"drum": "tom", "pitch": 150, "decay": 0.35, "noise": 0.1, "gain": 0.5, "rev": 0.4, "pan": 0.25},
  "crash":    {"drum": "crash", "decay": 2.2, "cutoff": 5200, "gain": 0.22, "rev": 0.3, "pan": -0.15},
  "boom":     {"drum": "kick", "pitch": 90, "pitchEnd": 28, "decay": 1.8, "snap": 0.2, "gain": 1.0, "rev": 0.6},
}

I = copy.deepcopy(INSTR)
I["wind"]["gain"] = 1.0
I["hiss"]["gain"] = 0.12
I["pad"]["cutoff"] = 2400
I["riser2"] = dict(I["riser"], env=[3.8, 0.1, 1, 0.4], fenvAdsr=[3.8, 0.1, 1, 0.4])
I["riser5"] = dict(I["riser"], env=[4.8, 0.1, 1, 0.4], fenvAdsr=[4.8, 0.1, 1, 0.4])
I["siren"] = {"osc": "square", "env": [0.05, 0.3, 0.8, 0.4], "cutoff": 1800, "res": 0.2, "vib": [3.0, 30], "dly": 0.3, "rev": 0.6, "gain": 0.11}
I["heart"] = {"drum": "kick", "pitch": 70, "pitchEnd": 40, "decay": 0.35, "snap": 0.1, "gain": 0.7, "rev": 0.25}

def mel(spec):
    """'E5:4 D5:2 .:2' (note:length in tokens) -> seq tokens."""
    out = []
    for tok in spec.split():
        n, l = tok.split(":")
        l = int(l)
        out += [n] + ["-" if n != "." else "."] * (l - 1)
    return out

def seq(spec, rate=2, at=0, bars_total=None, steps=16):
    """A seq part's notes string: `spec` starting at bar `at` (rests before it, and after it to the end)."""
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

# ---- title and menus: the series theme --------------------------------------------------------------------------
TITLE_LEAD = "E5:4 D5:2 C5:2 B4:4 G4:2 A4:2 C5:4 B4:2 A4:2 G4:4 E4:4 A4:4 G4:2 E4:2 G4:2 A4:2 C5:4 B4:8 D5:4 B4:4"
T["title"] = {
    "bpm": 96, "bars": 16, "chords": "Am:2 F:2 C:2 G:2",
    "reverb": {"size": 0.85, "damp": 0.4, "wet": 0.32}, "delay": {"steps": 3, "feedback": 0.4, "wet": 0.3}, "pump": {"depth": 0.5, "release": 0.55},
    "stems": {
        "bed": [P("pad", "chord", oct=4), P("bassSoft", "bass", oct=2, rhythm="x-------x-------"),
                P("arp", "arp", oct=4, pattern="0 1 2 3 2 1 0 1", rate=1, voicing="root", bars="4-15")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("snare", "drum", rhythm=BACK), P("hat", "drum", rhythm=OFFH),
                  P("bass", "bass", oct=2, rhythm="xxoxxxoxxxoxxxox"),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(TITLE_LEAD))],
        "air": [P("wind", "drone", note="A3"), P("ping", "sparse", oct=6, density=0.6, rate=2)],
    },
}

# ---- decks ------------------------------------------------------------------------------------------------------
# Deck 01, Repo Day (Docking Ring): a working day on a dead ship. Bright minor, steady pulse.
T["deck-01"] = {
    "bpm": 104, "bars": 16, "chords": "Em:2 C:2 G:2 D:2",
    "pump": {"depth": 0.45, "release": 0.5}, "delay": {"steps": 3, "feedback": 0.4, "wet": 0.28},
    "stems": {
        "bed": [P("pad", "chord", oct=4), P("bassSoft", "bass", oct=2, rhythm="x.......x...x..."),
                P("arpSoft", "arp", oct=4, pattern="0 1 2 1 0 2 1 2", rate=2, bars="8-15")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("snare", "drum", rhythm=BACK), P("hat", "drum", rhythm=OFFH),
                  P("hat", "drum", rhythm="x.x.x.x.x.x.x.x.", vel=0.4, bars="8-15"),
                  P("bass", "bass", oct=2, rhythm="xoxoxoxoxoxoxoxo"),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "B4:3 E5:3 G5:2 F#5:4 E5:2 D5:2 E5:6 G4:2 C5:4 B4:2 G4:2 "
                      "D5:3 G5:3 B5:2 A5:4 G5:2 F#5:2 F#5:6 E5:2 D5:4 A4:4"))],
        "air": [P("wind", "drone", note="E3", vel=0.8), P("ping", "sparse", oct=6, density=0.4, rate=4)],
    },
}
# Deck 02, Hostile Tenancy: half-time and heavier; the A major chord keeps it uneasy.
T["deck-02"] = {
    "bpm": 92, "bars": 16, "chords": "Dm:2 Bb:2 Gm:2 A:2",
    "pump": {"depth": 0.4, "release": 0.6},
    "stems": {
        "bed": [P("padDark", "chord", oct=4), P("bassSoft", "bass", oct=2, rhythm="x.......x..x...."),
                P("pluck", "arp", oct=4, pattern="0 2 1 3 2 1 3 2", rate=2, bars="4-15")],
        "drive": [P("kickBig", "drum", rhythm="x.........x....."), P("snareBig", "drum", rhythm="........x......."),
                  P("hat", "drum", rhythm="xgxgxgxgxgxgxgxg"),
                  P("tom", "drum", rhythm="........x...x...", every=4, at=3), P("tomHi", "drum", rhythm="..........x...x.", every=4, at=3),
                  P("bassPulse", "bass", oct=2, rhythm="x.xox.xox.xox.xo"),
                  P("brass", "stab", oct=4, rhythm="x.....x.......x.", bars="8-15"),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "A5:4 F5:2 D5:2 E5:4 F5:2 E5:2 D5:8 .:4 F5:2 D5:2 "
                      "G5:4 F5:2 D5:2 Bb4:4 D5:4 C#5:8 E5:4 A5:4"))],
        "air": [P("wind", "drone", note="D3"), P("groanSyn", "drone", note="D2", vel=0.5)],
    },
}
# Deck 03, Root Cause: slow, wet and wrong. Drones, glass, a low lead.
T["deck-03"] = {
    "bpm": 84, "bars": 16, "chords": "C#m:4 Amaj7:2 F#m:2",
    "reverb": {"size": 0.9, "damp": 0.45, "wet": 0.38}, "pump": {"depth": 0.3, "release": 0.7},
    "stems": {
        "bed": [P("padDark", "chord", oct=4), P("subdrone", "drone", oct=1),
                P("glass", "sparse", oct=5, density=0.5, rate=4)],
        "drive": [P("kickBig", "drum", rhythm="x.......x.x....."), P("snareBig", "drum", rhythm="........x......."),
                  P("hat", "drum", rhythm=OFFH, vel=0.7),
                  P("bass", "bass", oct=2, rhythm="x..x..x.x..x..x."),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "G#4:8 B4:4 C#5:4 E5:6 D#5:2 C#5:8 E5:8 C#5:4 A4:4 F#4:12 .:4"))],
        "air": [P("groanSyn", "drone", note="C#3", vel=0.8), P("wind", "drone", note="G#2"), P("hiss", "drone", note="C#5")],
    },
}
# Deck 04, Bedside Manner: the medical deck. Monitor pings over a clean, cold groove.
T["deck-04"] = {
    "bpm": 100, "bars": 16, "chords": "Bm:2 G:2 Em:2 F#:2",
    "pump": {"depth": 0.45, "release": 0.5},
    "stems": {
        "bed": [P("pad", "chord", oct=4, vel=0.9), P("bassSoft", "bass", oct=2, rhythm="x.......x......."),
                P("bell", "seq", rate=4, notes=seq("B5:2 .:2 F#5:2 .:2 D5:4 .:4 G5:2 .:6 .:8", rate=4))],
        "drive": [P("kick", "drum", rhythm=FOUR), P("clap", "drum", rhythm=BACK), P("hat", "drum", rhythm=OFFH),
                  P("bass", "bass", oct=2, rhythm="x.xox.xox.xox.xo"),
                  P("arp", "arp", oct=4, pattern="0 1 2 3", rate=1, bars="4-15", vel=0.8),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "F#5:4 D5:2 B4:2 C#5:4 D5:4 B4:8 D5:4 G5:4 G5:4 F#5:2 E5:2 D5:4 B4:4 A#4:8 C#5:4 F#5:4"))],
        "air": [P("hiss", "drone", note="B5"), P("ping", "sparse", oct=6, density=1, rate=4)],
    },
}
# Deck 05, Cold Storage: frozen and slow. Glass and bells, a soft beat.
T["deck-05"] = {
    "bpm": 76, "bars": 16, "chords": "F#m9:2 Dmaj7:2 Bm9:2 C#m7:2",
    "reverb": {"size": 0.92, "damp": 0.25, "wet": 0.4},
    "stems": {
        "bed": [P("glass", "chord", oct=4), P("subdrone", "drone", oct=1), P("bell", "sparse", oct=5, density=0.7, rate=4)],
        "drive": [P("kick", "drum", rhythm="x.........x....."), P("snare", "drum", rhythm="........x......."),
                  P("hat", "drum", rhythm="x.x.x.x.x.x.x.x.", vel=0.6), P("bassSoft", "bass", oct=2, rhythm="x...x...x...x..."),
                  P("arpSoft", "arp", oct=5, pattern="0 2 1 3", rate=2, bars="8-15")],
        "air": [P("wind", "drone", note="F#3"), P("hiss", "drone", note="F#5")],
    },
}
# Deck 06, Overtime: fast and mechanical, the factory floor.
T["deck-06"] = {
    "bpm": 118, "bars": 16, "chords": "Gm:2 Eb:2 Cm:2 D:2",
    "pump": {"depth": 0.5, "release": 0.45},
    "stems": {
        "bed": [P("pad", "chord", oct=4, vel=0.85), P("bassSoft", "bass", oct=2, rhythm="x..x..x.x..x..x.")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("clap", "drum", rhythm=BACK), P("hat", "drum", rhythm="xgxgXgxgxgxgXgxg"),
                  P("tom", "drum", rhythm="..........x.x.xx", every=4, at=3),
                  P("bassPulse", "bass", oct=2, rhythm="xxoxxxoxxxoxxxox"),
                  P("zap", "sparse", oct=5, density=0.8, rate=2),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "D5:2 G5:2 A#5:2 A5:2 G5:4 D5:4 G5:2 A#5:2 C6:2 A#5:2 G5:8 "
                      "C5:2 D#5:2 G5:2 F5:2 D#5:4 C5:4 F#5:4 A5:4 D6:8"))],
        "air": [P("hiss", "drone", note="G5"), P("wind", "drone", note="G2", vel=0.6)],
    },
}
# Deck 07, Lockdown: alarms; a two-tone siren drifts over the beat.
T["deck-07"] = {
    "bpm": 112, "bars": 16, "chords": "Cm:2 Ab:2 Fm:2 G:2",
    "pump": {"depth": 0.45, "release": 0.5},
    "stems": {
        "bed": [P("padDark", "chord", oct=4), P("bassSoft", "bass", oct=2, rhythm="x.......x.x.....")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("snareBig", "drum", rhythm=BACK), P("hat", "drum", rhythm=OFFH),
                  P("tom", "drum", rhythm="........x.x.x.x.", every=4, at=3), P("tomHi", "drum", rhythm="............x.x.", every=4, at=3),
                  P("bass", "bass", oct=2, rhythm="xxoxxxoxxxoxxxox"),
                  P("arp", "arp", oct=4, pattern="0 1 2 1", rate=1, bars="8-15")],
        "air": [P("siren", "seq", rate=8, notes="G5 - D5 - G5 - D5 - " + " ".join(["."] * 24)),
                P("wind", "drone", note="C3", vel=0.6)],
    },
}
# Deck 08, Hostile Takeover: the corporate deck. Slick ninths, a smooth lead.
T["deck-08"] = {
    "bpm": 98, "bars": 16, "chords": "Bbm9:2 Gbmaj7:2 Ebm9:2 F7sus4:1 F:1",
    "pump": {"depth": 0.4, "release": 0.5}, "delay": {"steps": 3, "feedback": 0.45, "wet": 0.3},
    "stems": {
        "bed": [P("pad", "chord", oct=4), P("bassSoft", "bass", oct=2, rhythm="x.......x..x...."),
                P("arpSoft", "arp", oct=5, pattern="0 1 2 3 4 3 2 1", rate=2, bars="4-15")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("snare", "drum", rhythm=BACK), P("hat", "drum", rhythm="xgxgxgxgxgxgxgxg"),
                  P("bass", "bass", oct=2, rhythm="x.xox.xox.xox.xo"),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "Db5:4 F5:2 Ab5:2 C6:6 Bb5:2 Bb5:4 Ab5:2 F5:2 Db5:8 "
                      "Gb5:4 F5:2 Eb5:2 Db5:4 Bb4:4 C5:6 Eb5:2 A4:8"))],
        "air": [P("hiss", "drone", note="Bb5"), P("ping", "sparse", oct=6, density=0.5, rate=4)],
    },
}
# Deck 09, Deep Pockets: vast and low, a pedal under modal chords.
T["deck-09"] = {
    "bpm": 88, "bars": 16, "chords": "Dm:4 C/D:2 Bb/D:2",
    "reverb": {"size": 0.92, "damp": 0.3, "wet": 0.4},
    "stems": {
        "bed": [P("padDark", "chord", oct=4), P("choir", "chord", oct=4, vel=0.7, bars="8-15"), P("subdrone", "drone", oct=1)],
        "drive": [P("kickBig", "drum", rhythm="x.......x......."), P("snareBig", "drum", rhythm="........x......."),
                  P("tom", "drum", rhythm="..........x...x.", every=2, at=1),
                  P("bassSoft", "bass", oct=2, rhythm="x...x...x...x..."),
                  P("brass", "seq", rate=2, bars="8-15", notes=seq(
                      "D5:6 F5:2 A5:8 G5:6 E5:2 C5:8 D5:4 F5:4 E5:4 D5:4 A4:16"))],
        "air": [P("wind", "drone", note="D3"), P("groanSyn", "drone", note="A2", vel=0.4)],
    },
}
# Deck 10, Gut Check: queasy. A half-diminished turn and wobbling strings.
T["deck-10"] = {
    "bpm": 80, "bars": 16, "chords": "Am:2 Bm7b5:2 Fmaj7:2 E7:2",
    "stems": {
        "bed": [P("strings", "chord", oct=4, vel=0.9), P("bassSoft", "bass", oct=2, rhythm="x.......x.......")],
        "drive": [P("kick", "drum", rhythm="x.....x...x....."), P("snare", "drum", rhythm=BACK), P("hat", "drum", rhythm=OFFH),
                  P("bass", "bass", oct=2, rhythm="x..x..x.x..x..x."),
                  P("pluck", "arp", oct=4, pattern="0 1 2 3 2 1", rate=2, bars="8-15")],
        "air": [P("groanSyn", "drone", note="E3", vel=0.8), P("wind", "drone", note="A2", vel=0.7)],
    },
}
# Deck 11, Breach of Contract: slow and grave, with a choir.
T["deck-11"] = {
    "bpm": 72, "bars": 16, "chords": "Em:2 Cmaj7:2 Am:2 B:2",
    "reverb": {"size": 0.9, "damp": 0.35, "wet": 0.4},
    "stems": {
        "bed": [P("choir", "chord", oct=4), P("subdrone", "drone", oct=1), P("bell", "sparse", oct=5, density=0.4, rate=8)],
        "drive": [P("kickBig", "drum", rhythm="x.........x....."), P("snareBig", "drum", rhythm="........x......."),
                  P("crash", "drum", rhythm="x...............", every=4, at=0), P("hat", "drum", rhythm=OFFH, vel=0.6),
                  P("bassSoft", "bass", oct=2, rhythm="x.......x.......")],
        "air": [P("wind", "drone", note="E3"), P("hiss", "drone", note="E5")],
    },
}
# Deck 12, the last deck: fast and big, the theme's chords at double pace.
T["deck-12"] = {
    "bpm": 124, "bars": 16, "chords": "Am:1 F:1 C:1 G:1 Am:1 F:1 Dm:1 E:1",
    "pump": {"depth": 0.5, "release": 0.45},
    "stems": {
        "bed": [P("pad", "chord", oct=4), P("strings", "chord", oct=5, vel=0.6, bars="8-15"),
                P("bassSoft", "bass", oct=2, rhythm="x.......x.......")],
        "drive": [P("kick", "drum", rhythm=FOUR), P("snareBig", "drum", rhythm=BACK), P("hat", "drum", rhythm="xgxgXgxgxgxgXgxg"),
                  P("crash", "drum", rhythm="x...............", every=8, at=0),
                  P("bass", "bass", oct=2, rhythm="xxoxxxoxxxoxxxox"),
                  P("brass", "stab", oct=4, rhythm="x.....x.....x...", bars="0-7"),
                  P("lead", "seq", rate=2, bars="8-15", notes=seq(
                      "E5:4 A5:4 C6:4 A5:2 F5:2 G5:6 E5:2 D5:4 B4:4 C5:2 E5:2 A5:4 A5:4 C6:4 D6:4 A5:2 F5:2 G#5:8"))],
        "air": [P("wind", "drone", note="A2", vel=0.6), P("hiss", "drone", note="A5")],
    },
}

# ---- results ----------------------------------------------------------------------------------------------------
T["clear"] = {
    "bpm": 90, "bars": 8, "chords": "Cmaj7:2 Am7:2 Fmaj7:2 G6:2", "pump": {"depth": 0.2, "release": 0.6},
    "stems": {
        "bed": [P("pad", "chord", oct=4), P("glass", "arp", oct=5, pattern="0 2 1 3", rate=4),
                P("bassSoft", "bass", oct=2, rhythm="x.......x.......")],
        "air": [P("hiss", "drone", note="C5")],
    },
}
T["death"] = {
    "bpm": 60, "bars": 2, "loop": False, "tail": 6, "chords": "Am:1 Fm:1",
    "stems": {"bed": [P("boom", "drum", rhythm="x...............", bars="0"), P("crash", "drum", rhythm="x...............", bars="0"),
                      P("stab", "chord", oct=3, bars="0"), P("padDark", "chord", oct=4, vel=0.6),
                      P("choir", "chord", oct=4, vel=0.5), P("subdrone", "drone", oct=1, vel=0.6)]},
}

# ---- cut scenes (one-shots, timed to each scene) -----------------------------------------------------------------
# Deck 01 opening, 53.5 s at 120 bpm (a bar is 2 s): cockpit 0-7, the jump 8-10, arrival at 11.5, docking 12-15,
# the tunnel 16-20, then a low drone from 21 that leaves room for the clank and groan near the end.
B = 27
T["cut-opening"] = {
    "bpm": 120, "bars": B, "loop": False, "tail": 5,
    "chords": "Am:2 F:2 C:2 G:2 F:1 G:1 E:1.5 Am:1.5 Fmaj7:2 E:1 Dm:2 Bb:2 A:1 Am:6",
    "stems": {"bed": [
        P("pad", "chord", oct=4, bars="0-20"), P("padDark", "chord", oct=4, bars="21-26", vel=0.5),
        P("brass", "chord", oct=4, bars="11"),
        P("glass", "seq", rate=2, notes=seq("E5:4 D5:2 C5:2 B4:4 G4:2 A4:2 C5:4 B4:2 A4:2 G4:4 E4:4", at=4, bars_total=B)),
        P("bassSoft", "bass", oct=2, rhythm="x.......x.......", bars="0-7,11-20"),
        P("riser2", "seq", rate=16, notes=" ".join(["."] * 6 + ["A3", "-"] + ["."] * 19)),
        P("crash", "drum", rhythm="x...............", bars="8"), P("crash", "drum", rhythm="........x.......", bars="11"),
        P("boom", "drum", rhythm="........x.......", bars="11"),
        P("kick", "drum", rhythm=FOUR, bars="8-10"), P("snare", "drum", rhythm=BACK, bars="9-10"),
        P("hat", "drum", rhythm="x.x.x.x.x.x.x.x.", bars="8-10"),
        P("bass", "bass", oct=2, rhythm="xoxoxoxoxoxoxoxo", bars="8-10"),
        P("arp", "arp", oct=4, pattern="0 1 2 1", rate=1, bars="8-10"),
        P("arpSoft", "arp", oct=5, pattern="0 1 2 3", rate=2, bars="12-15", vel=0.8),
        P("heart", "drum", rhythm="x..x............", bars="16-20", vel=0.6),
        P("subdrone", "drone", oct=1, bars="16-26", vel=0.45), P("groanSyn", "drone", note="A2", vel=0.3, bars="21-26"),
    ], "air": [P("wind", "drone", note="A3", vel=0.5)]},
}
# Deck 02 super payoff, 11.6 s at 96 bpm: build for two bars, the hit on bar 2 (5.0 s).
T["cut-super"] = {
    "bpm": 96, "bars": 5, "loop": False, "tail": 5, "chords": "Dm:1 Bb:0.5 A:0.5 D:1 Bb:1 D:1",
    "stems": {"bed": [
        P("padDark", "chord", oct=4, bars="0-1"), P("riser5", "seq", rate=16, notes="A3 - . . ."),
        P("bassPulse", "bass", oct=2, rhythm="x.x.x.x.xxxxxxxx", bars="0-1"),
        P("tom", "drum", rhythm="........x.x.xxxx", bars="1"),
        P("boom", "drum", rhythm="x...............", bars="2"), P("crash", "drum", rhythm="x...............", bars="2"),
        P("brass", "chord", oct=4, bars="2-4"), P("pad", "chord", oct=4, bars="2-4"),
        P("kick", "drum", rhythm=FOUR, bars="2-3"), P("snareBig", "drum", rhythm=BACK, bars="2-3"),
        P("bass", "bass", oct=2, rhythm="xoxoxoxoxoxoxoxo", bars="2-3"),
    ]},
}
# Deck 03 root payoff, 12.4 s (a bar is 2.6 s): the cut lands on bar 2 (5.2 s). Stays minor.
T["cut-root"] = {
    "bpm": 92.3077, "bars": 5, "loop": False, "tail": 5, "chords": "C#m:1 A:0.5 G#:0.5 C#m:1 A:1 C#m:1",
    "reverb": {"size": 0.9, "damp": 0.4, "wet": 0.38},
    "stems": {"bed": [
        P("padDark", "chord", oct=4, vel=0.7), P("riser5", "seq", rate=16, notes="G#3 - . . ."),
        P("heart", "drum", rhythm="x..x....x..x....", bars="0-1", vel=0.6), P("tom", "drum", rhythm="........x.x.xxxx", bars="1", vel=0.5),
        P("stab", "chord", oct=4, bars="2"),
        P("boom", "drum", rhythm="x...............", bars="2"), P("crash", "drum", rhythm="x...............", bars="2"),
        P("choir", "chord", oct=4, bars="2-4"), P("subdrone", "drone", oct=1),
        P("kickBig", "drum", rhythm="x.......x.x.....", bars="2-3"), P("snareBig", "drum", rhythm="........x.......", bars="2-3"),
    ], "air": [P("groanSyn", "drone", note="C#3", vel=0.6)]},
}
# Deck 04 meeting Dr. Okafor, 66 s at 80 bpm (a bar is 3 s): quiet and uneasy under the dialogue.
T["cut-okafor"] = {
    "bpm": 80, "bars": 22, "loop": False, "tail": 4, "master": 0.6, "chords": "Bm:2 Gmaj7:2 Em9:2 F#7sus4:1 F#:1",
    "stems": {"bed": [
        P("pad", "chord", oct=4, vel=0.7), P("subdrone", "drone", oct=1),
        P("bassSoft", "bass", oct=2, rhythm="x...............", vel=0.6),
        P("bell", "sparse", oct=5, density=0.4, rate=4), P("glass", "arp", oct=5, pattern="0 2 1 3", rate=4, bars="8-19", vel=0.6),
    ], "air": [P("hiss", "drone", note="B5")]},
}
# Deck 04 surgery payoff, 10.6 s (a bar is 2.47 s): a monitor-beat build, the stamp on bar 3 (7.4 s), resolved.
T["cut-surgery"] = {
    "bpm": 97.297, "bars": 5, "loop": False, "tail": 5, "chords": "Bm:1 G:1 F#:1 B:2",
    "stems": {"bed": [
        P("pad", "chord", oct=4, bars="0-2", vel=0.8), P("heart", "drum", rhythm="x.......x.......", bars="0-2"),
        P("bell", "seq", rate=4, notes="B5 . F#5 . B5 . F#5 . B5 F#5 B5 F#5 . . . . . . . ."),
        P("riser2", "seq", rate=16, notes=". A#3 - . ."),
        P("boom", "drum", rhythm="x...............", bars="3"), P("crash", "drum", rhythm="x...............", bars="3"),
        P("brass", "chord", oct=4, bars="3-4"), P("strings", "chord", oct=5, bars="3-4", vel=0.7),
        P("kick", "drum", rhythm=FOUR, bars="3"), P("clap", "drum", rhythm=BACK, bars="3"),
    ]},
}
# Deck 04 finale, 72 s at 120 bpm: the tramcar 0-10, the spine 11-15, the ruin falling 16-25, the tramcar 26-30,
# and the end card from bar 31 (62 s) with the theme.
B = 36
T["cut-finale"] = {
    "bpm": 120, "bars": B, "loop": False, "tail": 6, "pump": {"depth": 0.35, "release": 0.5},
    "chords": "Am:2 F:2 C:2 G:2 Am:2 E:1 Dm:2 Bb:2 A:1 Am:1 F:1 C:1 G:1 Am:1 F:1 Dm:1 E:1 Am:1 E:1 F:2 G:2 E:1 Am:2 F:1 G:1 Am:1",
    "stems": {"bed": [
        P("pad", "chord", oct=4, bars="0-10,16-30", vel=0.85), P("padDark", "chord", oct=4, bars="11-15"),
        P("bassSoft", "bass", oct=2, rhythm="x.......x.......", bars="0-10,26-35"),
        P("arp", "arp", oct=4, pattern="0 1 2 1", rate=1, bars="0-10,26-30", vel=0.85),
        P("kick", "drum", rhythm=FOUR, bars="2-10,26-30"), P("hat", "drum", rhythm=OFFH, bars="2-10,26-30"),
        P("tom", "drum", rhythm="x..x..x.x..x..x.", bars="11-15"), P("subdrone", "drone", oct=1, bars="11-15"),
        P("riser2", "seq", rate=16, notes=" ".join(["."] * 14 + ["A3", "-"] + ["."] * 20)),
        P("kickBig", "drum", rhythm=FOUR, bars="16-25"), P("snareBig", "drum", rhythm=BACK, bars="16-25"),
        P("hat", "drum", rhythm="xgxgXgxgxgxgXgxg", bars="16-25"), P("crash", "drum", rhythm="x...............", bars="16,20,24,31"),
        P("bass", "bass", oct=2, rhythm="xxoxxxoxxxoxxxox", bars="16-25"), P("brass", "chord", oct=4, bars="16-25", vel=0.8),
        P("lead", "seq", rate=2, notes=seq("E5:4 A5:4 C6:4 A5:2 F5:2 G5:6 E5:2 D5:4 B4:4 C5:2 E5:2 A5:4 A5:4 C6:4 D6:4 A5:2 F5:2 G#5:8",
                                           at=16, bars_total=B)),
        P("boom", "drum", rhythm="x...............", bars="31"), P("choir", "chord", oct=4, bars="31-35"),
        P("brass", "chord", oct=4, bars="31"),
        P("glass", "seq", rate=2, notes=seq("E5:4 D5:2 C5:2 B4:4 G4:2 A4:2 C5:4 A4:4 B4:4 D5:4 A4:8", at=31, bars_total=B)),
    ], "air": [P("wind", "drone", note="A2", vel=0.6)]},
}

# Bed levels picked so the combat layer lifts the music about 5 dB over exploring (see an.py); ambience a bit up.
BED = {"deck-01": 0.6, "deck-02": 0.4, "deck-03": 0.3, "deck-04": 0.75, "deck-05": 0.3, "deck-06": 0.6, "deck-07": 0.7, "deck-08": 0.55, "deck-09": 0.3, "deck-10": 0.4, "deck-11": 0.3, "deck-12": 0.75}
for k, v in BED.items():
    T[k]["levels"] = {"bed": max(0.45, v), "air": 1.0}
DECKS = {f"deck-{n:02d}": f"deck-{n:02d}" for n in range(1, 13)}
DECKS["default"] = "deck-01"
score = {
    "format": 1,
    "note": "Hull Breaker's soundtrack, written for the game and rendered by the engine's synth (engine 1.9). See FORMAT.md.",
    "rate": 32000, "gain": 1.5,
    "instruments": I, "tracks": T,
    "cues": {
        "title": "title", "clear": "clear", "death": "death", "decks": DECKS,
        "cutscenes": {"deck-01/opening": "cut-opening", "deck-02/super_payoff": "cut-super", "deck-03/root_payoff": "cut-root",
                      "deck-04/okafor_meet": "cut-okafor", "deck-04/surgery_payoff": "cut-surgery", "deck-04/finale": "cut-finale"},
    },
}
out = json.dumps(score, separators=(",", ":"))
open(sys.argv[1] if len(sys.argv) > 1 else "music.json", "w").write(out + "\n")
print(len(T), "tracks,", len(out), "bytes")
