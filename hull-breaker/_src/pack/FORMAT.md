# Hull Breaker deck pack format, version 1 (engine 1.2; additions up to engine 1.12 are marked)

A deck pack is everything one deck needs, as data and media files, with no code. The native apps download packs from GitHub Pages and the web game will read the same files. App Review guideline 2.5.2 forbids downloading code that changes features, so packs only describe a deck in a fixed vocabulary that the engine already understands. New mechanics (an enemy behavior, a weapon, a boss, a new rule verb) need an engine update, and a pack that uses them raises its `minEngine`.

Packs are published from this repo at `https://bigdoodr.github.io/hull-breaker/packs/`. Push a deck's pack only when the deck ships: everything under `packs/` is public, logs included.

## Layout

```
packs/
  catalog.json            what exists, newest versions, the 12-deck list
  core/                   shared by every deck
    manifest.json
    art.json              textures, floors, ceilings, sprites
    sfx.json              sound effects and music loops
    music.json            the soundtrack: scores the engine renders itself (engine 1.9, optional)
    lines.json            Buck's shared lines (kill quips, secrets, weapon pickups, deck clear...)
    tuning.json           difficulty table, enemies, weapons, items, ranks
    achievements.json     series-wide achievements (engine 1.1)
    strings.json          engine messages (ACCESS GRANTED, CHECKPOINT SAVED...)
    textures/ floors/ sprites/ sfx/ voice/
  deck-01/
    manifest.json
    deck.json             identity, intro/outro, legend, locks, state, rules, ambushes, guide
    level.json            the map: geometry and object layers, zones, placed logs and asset tags
    logs.json             audio logs: header, speaker, subtitle text, audio file, archive order
    lines.json            Buck lines only this deck uses
    logs/ voice/
```

A deck may also ship its own `textures/`, `sprites/` and `sfx/` with an `art.json` or `sfx.json` of the same shape; ids it defines win over core ids. Line ids prefixed `core:` always mean core.

## Versioning and downloads

- Every JSON file starts with `"format": 1` where it has a top-level object for it (`catalog`, `manifest`, `deck`). A reader rejects a higher major format.
- `version` is semver per pack. Bump the patch for fixes (a typo, a re-recorded line), minor for added content, major for anything that breaks saves (moved objects, renamed zones).
- `minEngine` is the lowest engine version that can play the pack. An app that is older shows the deck as "Update required" instead of downloading it.
- `requires` names the core version a deck was built against.
- Download order: fetch `catalog.json`; for each pack whose `version` is newer than the cached one, fetch its `manifest.json`, check it against `manifestSha256`, then fetch each file whose `sha256` differs from the cached copy, verify it, and swap the pack in only when every file checks out. tvOS may purge the cache while the app is closed; the app re-downloads on next launch.

### catalog.json

```json
{"format":1, "game":"hull-breaker", "baseUrl":"https://bigdoodr.github.io/hull-breaker/packs/",
 "packs":[{"id":"core","kind":"core","version":"1.0.0","minEngine":"1.0","bytes":5060000,
           "manifest":"core/manifest.json","manifestSha256":"..."},
          {"id":"deck-01","kind":"deck","deck":1, ...}],
 "decks":[{"deck":1,"title":"Repo Day","place":"Docking Ring","blurb":"...","pack":"deck-01"},
          {"deck":2,"title":"Hostile Tenancy", ..., "pack":null}]}
```

`decks` always lists all 12. `pack: null` shows as "In production" in Deck Select.

### manifest.json

`{format, id, kind, version, minEngine, title, [deck, place, requires], bytes, files:[{path, bytes, sha256}]}`. Every file in the pack folder except the manifest is listed.

## Coordinates and shared conventions

- The map is a grid. Cell `(x, y)` covers `x..x+1`, `y..y+1`; entities stand at cell centers (`x+.5`). `y` grows southward. Angles are radians, 0 = east.
- Colors are `"#rrggbb"` or `[r, g, b]` floats (0..1, may exceed 1 for lights).
- Text is English. `{name}` in a message or objective is replaced with that counter's value (`{breakers}`), and engine strings use `{n}`, `{total}`, `{name}`, `{m}`.
- `hash(n)`: `s = sin(n*127.1 + 311.7) * 43758.5453; return s - floor(s)`. Engines must match it bit for bit where it decides placement (Very Easy thinning, light flicker types).

## level.json

| Field | Meaning |
|---|---|
| `w`, `h` | Grid size. |
| `geo` | `h` strings of `w` characters: floor, walls and doors (meanings in `deck.legend`). |
| `obj` | `h` strings: objects standing on floor cells, `' '` for none. |
| `zones` | Rooms: `{id, name, x1, y1, x2, y2, floor, light, power, secret, dark}`. Later zones sit on top of earlier ones where they overlap (the sealed container inside the cargo hold). `floor` names a core floor texture. `light` is the room's lamp color. `power` rooms go dark until the `power` flag is set. `secret` rooms get no banner and no map name. `dark` rooms get fewer, dimmer, flickering lamps. |
| `logs` | `[{x, y, log}]`: which audio log each `l` object plays. |
| `assets` | `[{x, y, name}]`: the name of each `$` asset tag. |
| `doors` | `[{x, y, tex}]`: texture overrides for door cells. Secret doors use a cracked copy of the wall beside them (`crack_hull`, `crack_med`...). |

A door cell takes the floor texture of the zone next to it. The object at `@` is the player start, facing east.

### Lights (engine rule, from zones)

For each zone: a secret zone gets one steady lamp at its center (`[1,.7,.4]`, radius 3.4). Otherwise lamps are spread on a grid with spacing 5 (6.5 if `dark`) and radius 5.6 (4.3 if `dark`), skipping wall cells; each lamp's type comes from `hash(lx*31 + ly*17 + zoneIndex)`: dark rooms 45% dying, 25% flicker, else steady; other rooms 10% dying, 15% flicker. Zones with area 20 or more add a red alarm light at the center (radius `clamp(sqrt(area)*.6, 4, 9)`) and, if `power`, an emergency light that glows only while power is off. Walls with a `light` in the legend put a small steady lamp (radius 2.4) on their first open side. Lamps in `power` zones are at 5% until power is on. While `lightsOut` is set, every lamp but alarms and "keep" lamps drops to 8%. The ceiling over every non-alarm lamp uses `ceiling_lamp`; the rest use `ceiling`.

## deck.json

```json
{"format":1, "id":"deck-01", "deck":1, "title":"Repo Day", "place":"Docking Ring", "ship":"BRIMSTONE MAIDEN", "blurb":"...",
 "intro":{...}, "outro":{...}, "legend":{...}, "locks":{...}, "keys":{...}, "state":{...},
 "rules":[...], "ambushes":{...}, "guide":[...], "mapLegend":[...]}
```

- `intro`: `objective` (shown on the deck card, `\n` for line breaks), `tips` (five strings, one per difficulty), `music` (an sfx id played on the card).
- `outro`: `heading`, `body`, `tease`, `music`, `line` (Buck's sign-off, normally `core:deck_clear`).
- `keys`: keycards this deck uses, with HUD colors. Keycards never carry between decks.

### legend

- `floor`: the floor character (`.`).
- `walls`: character → `{tex, role?, use?, light?, map?, after?}`. `tex` is a texture id. `role` is an engine role: `vent` (ambush spawn point) or `save` (save station). `use` makes the wall usable and names the `use` event it fires. `light` adds a small lamp. `map` is its automap color (default `#5d6873`). `after` is what the wall becomes when a rule runs `setTile: "after"`: `{tex, map?, use?}`. Without `use` the cell can't be used again; with `use` (engine 1.2) it stays usable and fires that use name instead (the departure lever's glass cover becomes the lever).
- `doors`: character → lock id (see `locks`).
- `objects`: character → one of `{start}`, `{enemy, min, dormant?}`, `{item}`, `{decor, solid?, r?}`, `{barrel}`. `min` is the lowest difficulty index the enemy appears on (0 Very Easy … 4 Nightmare). On Very Easy, enemies with `min` 0 are skipped where `hash(cellIndex*.37) < tuning.veryEasyThin`, with `cellIndex = y*w + x`. Bosses (`"boss": true` in the tuning) are never skipped (engine 1.3).

### locks

Lock id → `{tex?, needs?, denied?, map?, secret?, unlocked?}`. A door with `needs` stays shut until the condition is true; walking up to it then opens it for good (texture `unlock`, message `strings.accessGranted`, fires `doorUnlock`). While the condition is false, walking up shows `denied` at most every 3 seconds and fires `doorDenied`. `secret: true` doors look like walls and open with Use; each one counts as a secret. `none` doors open for anyone. `unlocked` (engine 1.6) names the texture the door takes once unlocked, in place of `unlock` (Deck 02's key cabinet keeps its look, lamp gone green). Engine 1.6 also draws a doorway's side walls (jambs) with `hull2`, so a poster or sign beside a door doesn't show again inside it. An enemy whose tuning has `arena: 1` never leaves the zone it started in. Other awake enemies open plain (`none`) doors.

### state

`{"flags": {"power": false, "override": false}, "counters": {"breakers": 0}}`. Every flag and counter a rule reads or writes is declared here, except the engine flags, which always exist and start false:

| Engine flag | What the engine does with it |
|---|---|
| `power` | Lights `power` zones, turns off emergency lights. |
| `lightsOut` | Drops all lamps except alarms to 8%. |
| `arenaRed` | Engine 1.6: red emergency light pulses over a sealed boss arena (see core/tuning.json, boss parts). |
| `alarm` | Turns the red alarm lights on and raises the background music. |

Flags, counters, keys held and zones visited are saved with mid-deck saves.

### rules

A rule is `{"on": event, "if": condition?, "once": bool?, "do": [actions]}`. When the event happens and the condition holds, the actions run in order. `once` rules run at most once per playthrough.

| Event | Fires when |
|---|---|
| `{"event":"start"}` | Play begins after the intro card (not when a save loads). |
| `{"event":"enterZone","zone":id}` | The player first enters that zone. |
| `{"event":"pickup","item":id}` | After the engine applies an item's own effect (keycards are added, weapons equipped). |
| `{"event":"use","target":name}` | The player uses a wall whose legend `use` is `name`. The used cell is the rule's cell. |
| `{"event":"useDecor","decor":id}` | The player presses Use within 1.5 of that decor. |
| `{"event":"doorUnlock","lock":id}` | A locked door of that lock opens. |
| `{"event":"doorDenied","lock":id}` | The player is turned away by that lock. |
| `{"event":"region","zone":id,"minY":n}` | Checked every frame: the player is in the zone (and `y >= minY` if given). |
| `{"event":"kill"}` | An enemy dies. Fields: `enemy` (type), `cause` (`cutter`, `boomstick`, `rivet`, `kick`, `bomb`, `bloater`, `barrel`, `self`), `boss` (bool). Engine 1.1. |
| `{"event":"blast"}` | An explosion finishes. Fields: `source` (`bomb`, `bloater`, `barrel`), `kills` (enemies it killed). Engine 1.1. |
| `{"event":"sever"}` | A limb comes off. Fields: `enemy`, `limb` (`head`, `armL`, `armR`, `legL`, `legR`), `state` (`spit`, `attack`, `other`). Engine 1.1. |
| `{"event":"death"}` | Buck dies. Field: `cause` (`enemy`, `spit`, `bomb`, `bloater`, `barrel`). Engine 1.1. |
| `{"event":"secret"}` | A secret panel opens. Fields: `found`, `total`. Engine 1.1. |
| `{"event":"cheat"}` | A console cheat is used (engine 1.2). Field: `command`. The run is already marked audited, so only `cheat` achievements can fire. |
| `{"event":"bossSight"}` | Buck first sees a boss in line of sight, the moment its boss bar appears (engine 1.4: an older app shows the deck as "Update required"). Field: `enemy` (type). Fires once per run; use a flag in the rule if a loaded save must not repeat it. |
| `{"event":"bossPhase"}` | A boss with `parts` (engine 1.6) loses one and moves to the next. Fields: `enemy` (type), `phase` (the new phase, 2 for the second part and so on), `part` (the new part's `id`), `broke` (the part that just broke). Rules use it for lights, lines, hints and `autosave`. |
| `{"event":"deckClear"}` | The deck is won, before the outro. Fields: `percent`, `time` (seconds), `par`, `underPar` (bool), `damageTaken`, `weapons` (list of `cutter`, `boomstick`, `rivet`, `charges`, `kick` used), `difficulty` (0–4), `deck`. Engine 1.1. |

Conditions: `{"flag":f}`, `{"key":"R"}`, `{"visited":zone}`, `{"counter":c,"gte":n}` (also `eq`, `lte`), `{"difficulty":{"gte":n}}`, `{"not":c}`, `{"all":[...]}`, `{"any":[...]}`.

On the events that carry fields, `{"field":name, ...}` tests one of them (engine 1.1): `"eq"` (number, text or bool), `"gte"`, `"lte"`, `"in"` (list of text), `"subsetOf"` (a list field holds only these), `"eqField"`, `"gteField"`, `"lteField"` (compare with another field, e.g. `{"field":"found","eqField":"total"}`).

Actions (one verb each):

| Action | Effect |
|---|---|
| `{"say":id,"sub":secs}` | Buck says a line (deck `lines.json`, or `core:id`), with a subtitle for `sub` seconds. Rule lines always play, interrupting a quip. A rule line waits for a Moss line to finish rather than cutting it off, and plays at once even over an audio log; a Moss line waits for the log (engine 1.3). |
| `{"msg":text}` | A HUD message (top left, 4 s, at most 4 stacked). |
| `{"objective":text,"show":secs}` | Sets the objective and shows it (default 6 s). |
| `{"sfx":id}` | Plays a core or deck sound, centered. |
| `{"flash":x,"color":[r,g,b]}` / `{"shake":x}` | Screen flash or shake. |
| `{"set":flag,"value":bool}` / `{"add":counter,"value":n}` | Change state. |
| `{"ambush":id,"delay":secs}` | Queue that ambush. Each ambush runs once. |
| `{"autosave":"events"}` | Checkpoint save, if the difficulty saves on events (Very Easy, Easy, Normal). |
| `{"music":x}` | Set the combat music target (0..1) until the engine next changes it. |
| `{"setTile":"after"}` | Replace the rule's cell with its legend `after` wall. |
| `{"after":secs,"do":[...]}` | Run actions later (play time; pausing stops the clock). |
| `{"if":cond,"then":[...],"else":[...]}` | Branch. |
| `{"win":true}` | Clear the deck: records, carry-over, outro. |
| `{"depart":true}` | Open the DEPART DECK NN? screen (engine 1.2): kills, secrets, audio logs and asset tags as found / total, incomplete ones highlighted, and the deck percent; at 100% the header reads ACCOUNT CLOSED IN FULL. **Stay** has the default focus (Back, Esc and Menu also mean Stay): it closes the screen, Buck says the core `departStay` line, the `departStays` total goes up, and the wall can be used again. **Depart** clears the deck exactly like `win`. Play is frozen while the screen is up. |
| `{"achieve":id}` | Give an achievement (engine 1.1). Audited runs earn nothing except achievements marked `cheat`. |
| `{"floorplan":true}` | Swap Gorgon's schematic on the automap for the real layout (engine 1.3; a floor-plan terminal's `use` rule). Saved with the deck. |

The engine does the rest on its own: secret doors, save stations, item pickups and their messages, logs, asset tags, enemy intro lines, kill quips, revives, death, low-health warnings.

### cutscenes (engine 1.5)

`deck.json` may carry `"cutscenes": {id: scene}` and `"intro": {"opening": id}`; the opening plays once when the deck starts fresh (not from a mid-deck save), and the deck's `start` rules run when it ends. The scene sets the flag `opening`, so a `start` rule can skip Buck's usual first line (`{"if":{"flag":"opening"},"then":[],"else":[{"say":...}]}`). Cut scene time is not play time. Pressing Use, Fire or Kick after 0.8 s skips it: spawned enemies appear at their destinations, spoken lines and cards are dropped, and play starts at the `handoff`.

```json
{"duration": 33.0, "blackUntil": 9.6,
 "cam":   [{"t":0,"x":11.2,"y":66.5,"ang":3.14159,"pitch":0,"cut":true}, ...],
 "buck":  [{"t":9.6,"x":3.6,"y":66.5,"view":"front","pose":"walk","flip":false,"hide":false}, ...],
 "steps": [{"t":0.6,"card":"TEXT","speaker":"GORGON DISPATCH"}, {"t":9.4,"cardOff":true}, {"t":11.2,"say":"line_id","sub":3},
           {"t":22.4,"use":"floorplan"}, {"t":26.3,"door":[5,57]}, {"t":26.9,"spawn":{"type":"husk","x":5.5,"y":58.6,"toX":5.6,"toY":56.4,"speed":0.8}},
           {"t":28.0,"sfx":"groan","shake":0.3}],
 "handoff": {"x":4.6,"y":53.6,"ang":1.5708}}
```

- `cam`: keys in time order. The camera moves between keys with a smooth ease; a key with `"cut": true` jumps to its position at its time instead. Angles are radians (0 east, 1.5708 south, -1.5708 north); `pitch` is in frame pixels.
- `buck`: Buck's body as a world sprite. Position moves in a straight line between keys; `view` (`front`, `back`, `side`), `pose` (`idle`, `walk`, `look`, `reach`, `react`, `stompUp`, `stomp`; the last two are side-view poses for a stomp, boot raised and boot down; engine 1.7 adds `carve`, side view with the Cutter held out, and `hold`, front view holding the sample case) and `flip` come from the key just passed; `hide` removes him (the camera takes his place). Buck is drawn by the engine (`BuckArt`), not from the pack, so changes to his body need an app update. His head is `BuckFace`, the same portrait as the HUD and the trailer.
- `steps`: `card` shows typed text (42 characters a second) with an optional `speaker` heading, `cardOff` clears it; before `blackUntil` the screen is black. `say` plays a line (a line may carry `"speaker":"dispatch"`: clean audio, subtitled DISPATCH). `use` fires that wall's use event, so the terminal's own rule runs. `door` opens the door at a cell. `spawn` adds a real enemy (it counts toward kills) that walks in a straight line to `toX`, `toY`; it fights normally from the handoff on. `sfx`, `shake` work as in rules. `stamp` slams a red stamp with that text across the screen (it stays until the scene ends). `gib: "head"` pops the last boss's head off (Deck 02's Super: the body swaps to its headless sprite and the head bursts). Engine 1.7, Mother Root: `gib: "sparks"` throws Cutter sparks and wood chips off her trunk on Buck's side, and `gib: "carve"` does that and swaps the trunk to its carved sprite (the heartwood gone); a skipped scene still leaves her carved, and a deck with no `root_payoff` cut scene leaves her carved from the start.
- `anchor`: `"lastBoss"` makes every `cam`, `buck` and `handoff` coordinate relative to the last boss's body instead of the map, so one scene fits wherever the fight ended. `x` runs from the body toward where Buck stood when it fell, `y` is a quarter turn to the left of that, and `ang` is added to that direction (0 looks along x, away from the body; `3.14159` looks back at it). The scene is hand-placed, so keep it small (about 4 cells around the body) and check the boss's arena for walls.
- The `scene` rule action plays a cut scene when the deck has one with that id, else the first-person `scenes` entry of the same id. A pack may carry both: an engine older than 1.5 ignores `cutscenes` and plays the first-person version, so such a deck can keep its lower `minEngine`.
- `shots`: `[{"t":0,"end":11,"kind":"cockpit"}, ...]` engine-drawn 2D shots that replace the 3D view while `t` is inside them (`ShotArt`, so new kinds need an app update). Kinds: `cockpit` (Buck's ship, the order coming in), `warp` (systems flying by), `arrive` (out of warp, the Maiden and the moon Ruin in the window), `dock` (the approach and the collar), `tunnel` (the connecting tube, Buck walking it). Camera and Buck keys are ignored during a shot, so the 3D scene can start at the time the last shot ends. `blackUntil` may be 0.
- A deck whose pack has cut scenes needs `minEngine` 1.5.

### schematic (engine 1.3)

What the automap knows before Buck explores. `{"hide":[[x1,y1,x2,y2],...], "add":[[x1,y1,x2,y2],...]}`, rectangles inclusive. Gorgon's copy is the real layout (every floor cell outside secret rooms and secret doors), minus `hide`, plus `add`, which may cover solid wall (a hallway on the plan that isn't there). Until the `floorplan` action runs, cells Buck hasn't seen are drawn as faint dots with a faint outline, labeled GORGON'S PLAN. After it runs, and from the start on Very Easy and Easy, the real layout is drawn dimly instead. Secret rooms never appear either way, and the `?` hints don't change. `{}` means Gorgon's copy matches; no `schematic` key means no plan at all (only what Buck has seen).

### par and achievements (engine 1.1)

`par` is the deck's target time in seconds (Rush Job). `achievements` lists the deck's own achievements, in the same shape as `core/achievements.json` below.

### solutions (engine 1.6, tools only)

`"solutions": [["valveFeed", 1], ["valveReturn", 2], ["valveBypass", 0]]`: a puzzle's answer as uses in order, from the deck's starting state. The game ignores it. The walkthrough bot and validate_pack.py never use a listed wall on their own; once every listed wall is in reach they use each one the given number of times, in order. List every wall of the puzzle, even one that needs 0 uses.

### ambushes

`id → {"zones":[...], "spawns":[enemy types]}`. When run, `round(len(spawns) * difficulty.spawn)` enemies (at least 1) drop out of vents on or next to those zones, 1.1 s apart, cycling through the list, preferring vents more than 3 cells from the player.

### guide

The PATH button walks this list and routes to the first step whose `until` is false (a step with no `until` is the last resort). Targets: `{"cell":[x,y]}`, `{"item":id}` (that object's cell), `{"use":name}` (floor beside the first wall with that use), `{"nearestUse":name}` (the closest by path among walls with that use not yet switched to `after`).

## logs.json and lines.json

- Log: `{id, order, header, speaker, text, file, zone}`. `text` is the subtitle, typed out at 42 characters a second. `order` is the pause-menu archive order. Logs are played straight: Buck's quips stay quiet while one plays.
- Line: `{id, text, file, [role, sub]}`. Core lines have a `role` the engine picks from (`kill`, `secretFirst`, `secret`, `tag`, `headshot`, `enemyIntro`, `lowHp`, `death`, `saveFirst`, `stayDown`, `deckClear`, `weapon`, `trailer`, `departStay`). Every Buck line is recorded with the locked BUCK-VOICE settings and whisper-checked before it ships.
- Audio is MP3 (Kokoro takes rendered through the voice lab DSP, and the log recorder filter).

## core/achievements.json (engine 1.1)

`{"format":1, "achievements":[...]}`. Each achievement is a line item on Buck's invoice:

```json
{"id":"hb.foot_the_bill", "name":"Foot the Bill", "points":10, "hidden":false, "status":"live",
 "desc":"Land the final blow with a kick, 50 times.", "earned":"Fifty kicks to settle accounts.",
 "line":"ach_footnote", "progress":{"stat":"kickKills", "target":50}}
{"id":"hb.bulk_discount", ..., "on":{"event":"blast"},
 "if":{"all":[{"field":"source","eq":"bomb"},{"field":"kills","gte":5}]}}
```

- `id`: `hb.` plus snake case; Paid in Full uses `hb.paid_in_full.NN`. IDs and points never change once live in Game Center.
- `points` (1–100), `hidden` (Game Center's hidden setting; the pause menu shows REDACTED), `desc` (before), `earned` (after), `line` (a core line Buck says, at most once every 20 seconds and only if the player hasn't muted it).
- `status`: `live` achievements can be earned with the current engine and are registered with the stores; `planned` ones are defined but can't happen yet (they get registered with the update that makes them earnable).
- Earned either by a running total, `progress: {stat, target, minDifficulty?}`, counted across campaigns and difficulties (stats: `kickKills`, `limbsSevered`, `deaths`, `bodiesKicked`, and `departStays` from engine 1.2; `minDifficulty` counts only runs on that difficulty or harder), or by an event: `on` (one of the field-carrying events above) with an optional `if`. Rules can also give one with `achieve`.
- Audited runs earn nothing unless the achievement has `"cheat": true` (Irregularities Noted, on the `cheat` event). Achievements and running totals are stored apart from the campaign (`hb-achievements` on the web), so New Game never erases them.
- Game Center caps a game at 100 achievements and 1,000 points; the validator checks the total across all packs.

## core/art.json

`{textureSize: 64, textures, floors, ceilings, sprites, procedural}`.

- Texture: `{file, emissive?, crackOf?}`. 64×64 RGB PNG. `emissive` is a same-size mask PNG (white = glows at full brightness in the dark).
- Sprite: `{file, w, h, emissive?}`: RGBA PNG; alpha below 50% is transparent. `emissive` is a mask PNG or `"all"`.
- `procedural` lists what the engine draws itself in version 1: enemies with their severed-limb states, weapon viewmodels, Buck's HUD face and the space backdrop. Enemies are drawn by the engine because each one is tied to behavior code anyway.

World sizes come from `tuning.json` (`height` of items, decor, barrels, enemies, in cell units).

## core/sfx.json

`id → {file, gain, seconds, loop?}`. 22.05 kHz 16-bit mono WAV, normalized; multiply by `gain` to restore the original level, then by distance volume `clamp(1.5/(1 + d*.35), 0, 1)` and pan `clamp(lateral/(d+.3), -1, 1)`. Mix through a compressor (threshold −12 dB, knee 10, ratio 5, attack 3 ms, release 200 ms). `shriek_1_3` means pitch 1.3; `braam_4` is the 4-second swell. `ambient` (28.6 s) and `music` (32 eighth notes at 138 bpm, 6.96 s) loop seamlessly. Music volume follows the engine's combat target and ducks to 40% under Buck and 50% under logs. When core has a `music.json` (engine 1.9), the `music` loop is not played; `ambient` still is.

## core/tuning.json

A difficulty's `save` is `area` (checkpoints in every new area, plus events and stations), `events` (checkpoints after big moments, plus stations), `stations` (save stations only) or `never` (no mid-deck saves at all: stations refuse, and dying restarts the deck; engine 1.2, Nightmare). Enemies may carry `"boss": true` (engine 1.1; read by the `kill` event). The numbers the JavaScript engine has hard-coded: the difficulty table (`dmg`, `hp`, `spd`, `ammo`, `heal`, `spawn`, `cells`, `save`, `revive`, `desc`), enemy stats (`hp`, `lhp` per limb, `speed`, `dmg`, `reach`, `wind`, `r`, `height`, limbs needed to kill), weapons, ammo caps, kick, explosions, revives, items (amounts scaled by the difficulty's ammo or heal factor), decor sizes, drop chances and end-of-deck ranks. Enemy types and weapon behaviors are engine code; their numbers live here so balance changes ship as a core pack update.

The kick (engine 1.3): `kick.damage` is a standing kick and a plain stomp does `damage × 3.2`. With the stomp boots (an item with `"boots": true`), `kick.stomp` applies: `dmgMul` multiplies the stomp, `sleeperKill` kills a sleeper playing dead outright, `keepsDown` means a body killed by a stomp never revives, and `reach` is how close a body on the floor must be. `kick.boots` (core 1.3.1) is the standing kick with the boots: `dmgMul` multiplies `kick.damage` and `push` multiplies the knockback. Kicks with the boots play the `clank` sound.

### Boss parts (engine 1.6)

An enemy may carry `parts`, an ordered list. It is then fought part by part: one life bar each, and only the current part takes real damage. Packs that use it need engine 1.6 (Deck 02 1.2.0 and core 1.4.0, in `packs-1.6/`; older engines read `packs-1.5/` and keep the one-bar fight).

```json
"parts": [{"id": "buffer", "name": "FLOOR BUFFER", "hp": 70, "window": "stun"},
          {"id": "armL", "name": "LEFT ARM", "hp": 85, "regions": ["armL"], "sever": "armL", "window": "swing"}]
```

- `hp` is multiplied by the difficulty's `hp`. `name` shows on the boss bar as `THE SUPER · LEFT ARM 2/5`.
- `regions` (limb names, or `torso`): hits there do full damage while the window is open; other hits do 35%. Empty = any hit. A closed window takes `armor` (default 0.12) of every hit. A blast is an on-target hit times `blastMul` (default 0.5) and never severs a limb.
- `window`: absent = always open; `stun` = while he is stunned after a charge; `vent` = while he vents steam (`ventTime`) or is stunned; `swing` = while he swings and `swingOpen` seconds after; `overheat` = `heatTime` seconds out of every `heatEvery`.
- `sever`: the limb that comes off when the part breaks. Breaking the last part kills him (the `kill` event, with the cause of the final hit).
- Part behavior is engine code keyed on `id`: `buffer` charges (`chargeEvery`, `chargeWindup`, `chargeSpeed`, `chargeTime`, `chargeDmgMul`); a charge into a wall or boiler stuns him for `stunTime`, an open-floor charge for `stumbleTime`. `hoses` vents steam every `steamEvery` (`steamRange`, `steamDmg`); once cut, scalding jets (`scaldEvery`, `scaldJets`, `scaldWarn`, `scaldRadius`, `scaldDmg`) break through the floor round Buck. `tank` makes him berserk.
- In the type's `super` object: `arena: 1` seals every non-secret door next to his zone once Buck is in that zone and has seen him (lock `sealed`); the doors open as plain doors when he dies. Minions come from the zone's vents every `summonEvery`, at most `summonMax` alive. Each minion's death may drop one of `drops` (ammo only for weapons Buck owns) with chance `dropChance`, at most `dropMax × heal` per fight, in place of the usual drop. `breakStagger` is how long he reels when a part breaks.
- Any number in the `super` object may instead be a list with one value per part (the last repeats): `"summonEvery": [16, 13, 11, 10, 8]`.
- Save files (engine 1.6) keep the part, its hit points and which pieces are gone.

## Engine 1.8 additions (Deck 04, core 1.6.0)

Packs that use any of these set `minEngine` 1.8.

- **Items**: `flag` sets that deck flag on pickup and does nothing else (the Research Wing `card`, the `book`). The deck's `pickup` rule does the rest.
- **Weapons**: the sixth weapon, `groovy` (weapon index 5, ammo `mix`). Held fire saws whatever is in front (range about 1.4). A limb it takes off is shredded, not left on the floor, and it shreds limbs lying in front of it. It burns about four mix a second. Kills by it count toward the stat `grooveKills`.
- **Locks**: `saw: true` is a sewn-shut door. It never opens on its own; once `needs` is met, the Groovy's bar cuts it open in about a second (`doorUnlock` fires). Until then Buck gets `denied`.
- **Enemies** (tuning): `carries` names an item dropped where it dies (never thinned on Very Easy). `named` is its name on the boss bar. `flees` (an object; `range`) makes it run from Buck inside its own room and fight only when cornered. A `stitcher` object (`seek`, `sewTime`, `giveRange`, `selfMax`) makes a stitcher. It picks up a severed limb lying within `seek` cells and sews it back onto the nearest wounded body missing that limb, or onto itself. Cutting off both of its arms disarms it, which counts toward the stat `stitchersDisarmed`. Limbs shredded by the Groovy or torn up by a blast can't be used.
- **Boss parts**: a part may be `graft: true`. While the boss's last broken part is a graft and its limb lies on the floor, a stitcher can sew it back, and that part returns with `regraftHp` of its bar. A boss's drops may come from a `surgery` object, like `super` and `root`. The Head of Surgery (`headofsurgery`) is engine code: the parts fight, then in the `heart` part a surgical lamp hunts Buck. It locks on, and after `lampWarn` seconds a strike lands where it shines (`strikeDmg` within `strikeRadius`, every `lampEvery`).
- **Rules**: action `{"drop": item, "cell": [x, y]}` puts an item on the floor (at the rule's cell if `cell` is left out). A `pickup` of a log carries `field: log`, the log's id.
- **Cut scenes**: a step may have `if` (a condition, checked when the step comes due) and `tile: [x, y, texture]` (a wall cell takes that look; it is kept in saves and applied even when the scene is skipped). Buck pose `sign` is drawn as `hold`. Lines with `"speaker": "okafor_live"` are subtitled OKAFOR, timed like Moss. Shot kinds `tramcar`, `spine`, `ruinfall` and `endcard` are the Part One finale's.
- **deck.json**: `outro.movie` names a cut scene that plays when the deck is cleared, before the clear screen. `carryIn` lists story flags from earlier decks that this deck reads; any the campaign holds are set before `start`. `carryCounts: false` keeps `carry` out of completion and off the SAMPLES line. `schematic.labels` (`[[x, y, text]]`) are words on Gorgon's copy; the engine parses them, but the map doesn't draw them yet.
- **guide**: `{"nearestLog": [ids]}` points to the nearest of those logs still lying there, and `{"enemy": type}` to the nearest living enemy of that type, or to what it dropped.
- **Campaign**: story flags travel in the loadout (`story`), and save codes version 2 carry them (see `SaveCode.swift`).

## Engine 1.9 additions (the soundtrack: core 1.7.0 in packs-1.8, 1.5.6 in packs-1.7)

`core/music.json` is the soundtrack as a score, not as audio files: instruments, chords, patterns and cues that the engine renders with its own synth (`MusicRenderer` in HullBreakerCore, the same on every platform) the first time a track is needed. The whole soundtrack is about 27 KB. It is optional and data only, so engines before 1.9 ignore it and the pack keeps `minEngine` 1.8. The file is written by `music.py`; edit that, not the JSON.

```json
{"format": 1, "rate": 32000, "gain": 1.5,
 "instruments": {"pad": {"osc": "saw", "voices": 5, "detune": 22, "env": [1.4, 1.2, 0.85, 2.8], "cutoff": 2400, "chorus": 0.6, "rev": 0.55, "gain": 0.3}, ...},
 "tracks": {"deck-01": {"bpm": 104, "bars": 16, "chords": "Em:2 C:2 G:2 D:2", "levels": {"bed": 0.6, "air": 1},
                        "stems": {"bed": [{"inst": "pad", "play": "chord", "oct": 4}, ...], "drive": [...], "air": [...]}}, ...},
 "cues": {"title": "title", "clear": "clear", "death": "death",
          "decks": {"deck-01": "deck-01", "default": "deck-01"},
          "cutscenes": {"deck-01/opening": "cut-opening", "deck-04/finale": "cut-finale"}}}
```

- **Stems**: every track renders as up to three stereo stems that play in step. `bed` (pads, bass) always plays. `drive` (drums, driving bass, leads) follows the engine's combat level, the same target the old `music` loop used: silent while exploring, up in a fight; on the title screen and in one-shot tracks it is always up. `air` (wind, hiss, pings) is the ambience and follows the Ambience setting. `levels` sets each stem's share (defaults bed 0.85, drive 1, air 0.7). The mix is normalized to peak 0.89, times the track's `master`; `gain` scales playback.
- **Tracks**: `bpm`, `bars` (up to 64), `beats` per bar (default 4), `chords` (`"Am:2 F:2 C:1 G:1"`, bars each, fractions allowed, repeated to fill the track; qualities `m 5 7 m7 maj7 m9 maj9 9 add9 madd9 sus2 sus4 dim aug 6 m6 mmaj7 m7b5 7sus4 m11`, slash bass `C/D`), `transpose`, `loop` (default true; a loop's tail is folded onto its start so it repeats without a seam), `tail` (seconds a one-shot rings on), `reverb` `{size, damp, wet}`, `delay` `{steps, feedback, wet, tone}` (ping-pong, in sixteenths), `pump` `{depth, release}` (sidechain-style ducking on each beat).
- **Parts** (`inst`, `play`, and `oct`, `vel`, `rate` in sixteenths, `len` as a fraction): `chord` and `stab` (the chord, held, or on `rhythm`), `bass` (`rhythm` with `x` root, `o` octave, `f` fifth, `t` third, `-` hold), `arp` (`pattern` of chord-tone indexes), `seq` (`notes`: `E5 - D5 . C5!`, one token per `rate`, `-` ties, `.` rests, `!` accent, `?` soft), `drone` (a held `note`, or each chord's root), `sparse` (`density` random chord tones a bar, the same every render), `drum` (`rhythm`: `x` hit, `X` accent, `g` ghost). `bars` (`"0-7,12-15"`) or `every` with `at` limit a part to some bars.
- **Instruments**: synths (`osc` saw, square, pulse with `pw`, tri, sine, noise; `osc2` with `osc2Semi`, `osc2Cents`, `osc2Mix`; `sub`; `voices`, `detune` in cents, `width`; `env` attack, decay, sustain, release; `cutoff`, `res`, `poles` 2 or 4, `filter` lp, bp or hp, `keytrack`, `fenv` octaves with `fenvAdsr`; `vib` [rate, cents]; `flfo` [rate, octaves]; `bend` semitones over `bendTime`) or drums (`drum`: kick, snare, clap, hat, tom, crash, with `pitch`, `pitchEnd`, `decay`, `tone`, `noise`, `gate`, `snap`). Both take `gain`, `pan`, `rev`, `dly`, `chorus`, `drive` and `pump` (how much the beat ducks it).
- **Cues**: the engine asks for a track by id. `title` plays on the title screen and in the menus, `decks[deck id]` (or `default`) while a deck is played, `cutscenes["deck-01/opening"]` (or a bare scene id) under a cut scene, which then returns to the deck's track; `clear` when a deck is cleared without an outro movie, `death` when Buck dies. A cut scene with no cue keeps the deck's track playing; with no `clear` or `death` cue the music fades out there. A deck may pick its own in `deck.json`: `"music": {"track": "deck-05", "cutscenes": {"opening": "cut-opening"}}`; those ids must be tracks in core's `music.json`.
- **A new deck or cut scene**: write its track in `music.py` (copy a deck track and change the chords, `bpm` and parts), add its cue, run `python3 music.py <packs>/core/music.json` and `remanifest.py <packs> core <version>`. Listen with `hbtool music <music.json> <folder> <track>` from the engine repo. A one-shot cut scene track is timed in bars: pick a `bpm` so the scene's big moments land on bar lines (a 2-second bar is 120 bpm).
- **Players**: the engine sends `track` audio events (`""` fades out). Apple renders off the main thread and plays the stems on `AVAudioPlayerNode`s; the web build renders in a worker (`music.js`, exports `hb_music_load` and `hb_music_render`). Both crossfade over 1.6 s and keep the last two rendered tracks (a 40-second track is about 30 MB as floats).

## Engine 1.10 additions (Deck 07, core 1.7.51 in packs-dev)

Packs that use any of these set `minEngine` 1.10. Core can carry the tuning below and stay at its own `minEngine`:
an older engine ignores it.

- **Rules**: action `{"stashWeapons": true}` takes every weapon Buck has into a stash (he keeps his kick and his ammo;
  a remote charge bomb that is out goes off). `{"returnWeapons": true}` gives the stash back on top of whatever he found
  meanwhile and switches to the best of them. The stash is kept in saves and counts as carried in the loadout, and
  clearing the deck gives it back. New signals: `caught` (field `enemy`): a stalker caught Buck (he dies, cause
  `caught`); `hazard` (fields `enemy`, `hazard`: `barrel` or `wall`): the Repo Hook dragged an enemy into one.
- **level.json zones**: `"safe": true` is a safe room. A stalker never steps into it, never opens a door beside it,
  never comes out of a vent in it, and stops hunting Buck while he's inside.
- **Walls**: role `hazard` (a live panel, a fan) hurts an enemy the Repo Hook drags against it (`hazardDamage`).
- **Enemies** (tuning): a `stalker` object makes an enemy a stalker (the Sergeant). Placed on the map, he starts in the
  vents. Nothing hurts him but the Repo Hook (`hookMul` times its damage) and a hazard he's dragged through. Contact is
  death whatever Buck's health. Numbers, with defaults: `flag` (he waits until this deck flag is set; none: from the
  start), `hearNoise` .5 (a gunshot's or kick's noise × this adds to what he's heard), `hearRun` 2.5 and `hearWalk` .2
  (a second of running or walking), `hearDecay` .6 a second, `emergeAt` 12 (he comes out when he's heard this much, or
  when his patrol comes round, every `patrolMin` 30 to `patrolMax` 60 seconds Buck spends outside safe rooms), out of a
  vent between `emergeMin` 5 and `emergeMax` 14 cells from Buck; he goes back after `loseTime` 6 seconds without seeing
  Buck or `huntMax` 60 seconds of hunting; `catch` .25 (reach past touching), `hookMul` 3.
- **Weapons**: the seventh weapon, `hook` (the Repo Hook, weapon index 6, no ammo). Tuning: a `weapons` entry with
  `id: "hook"` and `range` 9, `pull` 4.5 (cells it drags an enemy toward Buck), `damage` 4, `cooldown` .9, `stun` 1.4
  (how long a hooked stalker reels), `hazardDamage` 60. A hook that hits no enemy throws a `use` wall it lands on
  ("YANKED"), as if Buck used it. An item may have both `flag` and `weapon`: an older engine sets only the flag.
- **Alt fire** (a weapon's `alt` object; everything but the torch's is new in 1.10): `cutter` a vertical beam
  (`perShot` 1, `damage` 1 × the beam's damage, `cooldown` .5); `boomstick` both barrels (`perShot` 2, `damage` 1.5 ×,
  `cooldown` 1.25); `rivet` a burst (`perShot` 3, `burst` 3, `damage` 1.75 ×, `cooldown` .45 after the burst);
  `charges` a remote bomb that goes off on the next alt-fire press (`cooldown` .75); `torch` the Backburn (engine 1.7's
  numbers); `groovy` a whirlwind, a full turn that hits everything within `radius` 1.7 (`perShot` 8, `spin` .45
  seconds, `damage` 9, `cooldown` 1.2; this replaces the never-wired `rev`). The Repo Hook has no alt fire yet.

## Engine 1.11 additions (the Dec 15 playtest fixes: packs-1.9)

All of these are optional. Engines before 1.11 ignore `fronts`, `slices` and `call` and draw and play the deck as before, so
packs-1.8 carries them with `minEngine` unchanged. `actors` changes what a scene shows, so a deck that uses it (Deck 04's
`okafor_meet` in packs-1.9) needs `minEngine` 1.11.

- **level.json `fronts`**: `[{"x": 44, "y": 45, "sides": "N", "back": "hull2"}]`. The wall at that cell shows its picture
  (and its light) only on the listed faces (`N`, `S`, `W`, `E`); every other face shows `back` (default `hull2`), and it can be
  used only from a front. For a panel set in a wall between two rooms, such as a save station, a keypad or the Deck 02 boiler
  valves, so it shows on the side where it's used and the other room sees a plain wall. `after` keeps the same fronts.
- **Wall `slices`** (legend): `{"tex": "trunk", "slices": ["trunk1", "trunk2"]}`. Cells of that wall take turns through the
  list along a run, read left to right as Buck faces the wall (cell `x` on north and south faces, `y` on east and west),
  so a 2x2 trunk shows both halves of one wide picture and a long rack doesn't repeat one picture cell after cell. Draw a
  wide picture that wraps round its ends, cut into 64-pixel slices, so any cell can start the run. `tex` stays the
  wall's texture for older engines, the automap and `after`.
- **Wall `call`** (legend): a core sound the wall plays from where it stands, every `callEvery` seconds (default 4), while
  Buck is within 9 cells and the wall still shows its own picture (until its `after` is set). Deck 03's relay chimes
  `intercom` until Buck plays it.
- **Cut scene `actors`**: another character drawn by the engine, keyed like Buck:
  `{"t": 3.1, "x": 4.06, "y": 64.5, "id": "okafor", "pose": "turn", "talk": true, "hide": false}`. Positions move
  smoothly between keys; `pose`, `talk` and `hide` hold until the next key. Okafor's poses are `turn`, `glass`, `hand` and
  `away`; `talk` moves her mouth (set it while her line plays). New characters need an app update (`OkaforArt` in
  HullBreakerCore draws her).
- **Quips once a campaign**: lines flagged by the engine as first-time quips (the first head off, the Brute's "co-signer")
  play once per campaign, not once per deck. No pack change.
- **Say queue**: a line queued by a `doorDenied` rule is dropped if the lock is open by the time it would play (Deck 03's
  "not until the air's vented" no longer plays after the vent). No pack change.

## Engine 1.12 additions (Decks 05 to 12: packs-dev)

Core can carry all of the tuning below and keep its own `minEngine`: an older engine ignores it. A deck that relies on a
new weapon, the visor's `hidden` messages or a new speaker's voice should set `minEngine` 1.12.

- **Weapons**: four more, by index: `cryolance` 7 (the Cryo Lance), `arcwelder` 8 (the Arc Welder), `mininglaser` 9 (the
  Mining Laser), `foreclosure` 10 (the Foreclosure cannon). Keys 8, 9, 0 and `-` pick them. Save codes already hold 12
  weapons. A flag item whose `flag` is one of those ids (packs-dev's stand-in gear) also gives the weapon, with the message
  core string `got.<id>` (default `PICKED UP THE CRYO LANCE  [8]`); an item may still name `weapon` itself. Each takes a
  `weapons` entry with that `id`; every number in it is read, with these defaults:
  - `cryolance`: `range` 10, `damage` 1.5, `freeze` .4 (cold added per bolt; at 1 the enemy freezes), `freezeTime` 4,
    `cooldown` .55. A frozen enemy shatters on the next hit of anything (kill cause `shatter`). Bosses and stalkers never
    freeze; cold slows a boss. An enemy's `cryo` object can set `mul` (how fast it chills; thaws default to 2.5, so one bolt).
  - `arcwelder`: held fire, `range` 3.2, `damage` 1.1 a tick, `cooldown` .09, `chain` 2.2 (the arc jumps to the nearest
    other enemy that close), `chainDamage` .6.
  - `mininglaser`: `range` 14, `limbDamage` 6, `torsoDamage` 4, `pierce` 6 (enemies one beam goes through), `cooldown` .9.
  - `foreclosure`: a plasma bolt, `speed` 9, `damage` 40 on a direct hit, then a blast of `radius` 3.2 that hurts Buck too
    (`selfDamage` 40 at its center), `cooldown` 2.2.
  - `ammo` (any of them): the ammo type it spends, `perShot` at a time (default 1), with an item and `ammo` max like the
    others. With no `ammo` the weapon fires on its cooldown and the HUD shows no count.
- **The Repo Hook's alt fire** (`hook`'s `alt`, id `repossess`): `range` 6, `cooldown` 1.4, `stun` 1, `limb` 1, `bossLimb`
  .25. A riot husk's shield, a welder's torch or the Sergeant's baton is torn away and that enemy fights bare-handed (its
  hits times `bareMul`, default .5). Anything else loses `limb` limbs; a boss loses `bossLimb` of one limb's strength
  instead; a parts boss takes a yank of 18 on its current part. A stalker is stunned for `stun` seconds (and loses his baton).
- **Enemies** (tuning): `holds` names what an enemy holds (`shield`, `torch`, `baton`, or `none`); `riot`, `welder` and
  `sergeant` hold their shield, torch and baton by default. A shield takes all but `shieldBlock` (.15) of shots from in
  front at its body and arms; blasts, kicks, the hook and the Groovy go past it. What's torn away stays gone in a save.
- **Looks**: the engine draws `thaw`, `nine`, `welder`, `foreman`, `riot`, `sergeant`, `manager`, `liaison`, `burrower`,
  `matriarch`, `swarmer`, `wallmouth`, `heart`, `angel` and `lienholder` as themselves (burrowers and swarmers on the
  crawler's body). Their behavior is still the husk's, crawler's or brute's.
- **Sable's visor filter**: Buck wears it once the deck flag `visorFlag` (default `visor`) is set, for example by picking
  up an item with that flag (the pickup shows core string `got.visor`). While he does:
  - a wall in the legend with `"visor": {"tex": "poster_obey"}` shows that texture instead;
  - deck.json `hidden`: `[{"id": "obey1", "x": 40, "y": 12, "text": "OBEY", "range": 3}]` are messages he reads when he is
    within `range` cells of that cell, can see it and faces it. Each one shows once (`VISOR: OBEY`, core string `visorRead`),
    adds to the counter `hiddenFound` (and `hiddenTotal` is set to how many the deck has), and fires the signal `reveal`
    (fields `id`, `found`, `total`).
- **Signals**: `freeze` (field `enemy`), `shatter` (`enemy`, `by`: what broke it), `repossess` (`enemy`, `gear`), `reveal`.
  Stat `repossessed` counts torn-away gear.
- **Speakers**: a line's `speaker` may be any id. `rhee` (on the radio, with static), `nine` (CONTAINER NINE), `pruitt`,
  `sable` and `lienholder` (THE LIENHOLDER) have names; core string `speaker.<id>` names any other or renames one, and an
  unknown id shows in capitals. They play like Moss: one at a time, after a log, with their name on the subtitle.
- **Save codes**: the `rheeRescued` bit now also comes from the loadout's story flags, and a code gives the flag back.
- **Console**: `warp NN` starts any deck the app or the web build has downloaded, for playtesting.

## Engine 1.15 additions (cut scenes redone from Casey's Dec 30 notes)

- **A scene for newer engines**: a `cutscenes` key may name the engine it needs, `"super_payoff@1.15"`. Engine 1.15 and later
  play it in place of `super_payoff` (of several, the newest they have); an older engine never looks the longer name up and
  plays the plain one. So a live pack can redo a scene with new shots or poses and keep its `minEngine`. Always keep the
  plain key beside it.
- **Shots from Buck's own eyes**: `stomp` (7 s: his boot comes up, comes down on the Super's face at 2.4 s and lifts from 3.5 s
  to show REPOSSESSED pressed into it) and `heartwood` (8 s: both hands pull it out of the trunk, set it in the sample case
  from 4 s, the lid shuts and the seal goes green at 7.25 s). These and `takedown` cut straight in and out, with no dip to black.
- **Other new shots**: `drillbore` (9.6 s: the nest's wall, cracks of light, the bit through it at 2.6 s, the eyes from 5.9 s),
  `takedown` (6.6 s: two riot husks close in, a flash at 2.1 s, the cap leaning over, the baton at 5.8 s), `dragged` (9.1 s: on his
  back down the cell block) and `cellshut` (8.9 s: the door slams at 1.1 s, and whoever shut it folds up into the duct from 3 s).
- **Buck's poses** `sign` (the clipboard in his hand, the pen moving; side and front) and `inject` (side: the Inhibitor's
  injector held out). `sign` used to be drawn as `hold`, so payoffs that already say `sign` are fixed with no pack change.
- **Actor pose `walk`**: Moss (with her limp) and Rhee walk along their path, seen from the front, back or side as the camera
  has them, their steps following the ground they cover; between two `walk` keys in one place they stand. Rhee also has
  `groggy` and `worry`. New actor `moss_ship`: Moss as she is by Deck 11, more ship than herself.
- **Actors `body_<boss>` and `foe_<enemy>`**: a boss's body placed by a scene (`body_lienholder`; pose `dark` once the Inhibitor
  has put its core out; the one on the floor isn't drawn meanwhile), and an enemy that only acts in the scene (`foe_riot`;
  `foe_riot.2` for another).
- **Bosses leave a body**: `nine`, `foreman`, `sergeant`, `liaison`, `matriarch`, `heart` and `lienholder` leave their own body where they
  fall, in play, in saves and in the payoff, in place of the small remains.
- **Scene key `alone`**: true leaves the deck's own enemies out of the picture while the scene plays. A scene anchored on
  `lastBoss` always does.
- **`intro.openingOnce`**: true plays the deck's opening on the first start only, not on every restart (Deck 07, where every
  death starts the deck over).
- **Speakers** `rhee_live` (RHEE, face to face) and `scanner` (ID SCANNER).
- A typed card slides down out of the way when a stamp lands.

## Tools

| Script | Use |
|---|---|
| `dump.py raw` | Runs the shipped `index.html` in headless Chromium and dumps its data, art (as PNG), voice and log MP3s, and every procedural sound rendered offline. |
| `extract.py raw ../../packs` | Builds `core`, `deck-01` and `catalog.json` from the dump plus `deck01.py` (the deck's rules as data). |
| `validate_pack.py` | Checks hashes, every cross-reference, the map layout, and runs the deck's rules to prove the deck can be won and 100% reached on every difficulty. |
| `music.py <packs>/core/music.json` | Writes the soundtrack score (engine 1.9). |
| `playtest_dec15.py ../../packs-1.8 ../../packs-1.9` | The Dec 15 playtest fixes, then packs-1.9 (engine 1.11) made from packs-1.8. Its lines come from `voice/playtest_dec15_vo.py`. |
| `parity.py` | Starts the real game on every difficulty and checks it spawns exactly what the pack describes. |

Later decks are authored as packs directly: a `build_level.py` for the map, a `deckNN.py` for the rules, recorded lines and logs, then `validate_pack.py` before anything ships.

## Engine 1.13 additions (Decks 05 to 12's cut scenes and movies: packs-dev, HB_ENGINE=1.13)

Apple branch `claude/engine-1.13-cutscenes` (not merged yet). An engine older than 1.13 draws an unknown shot kind as the
cockpit and leaves out an actor it doesn't know, so a deck that uses these needs `minEngine` 1.13 (`build_dev.py` sets
it for the decks that carry 1.13 scenes, and only when built with `HB_ENGINE=1.13`).

- **Cut scene `actors` `moss` and `rhee`** (`CrewArt` in HullBreakerCore), keyed like `okafor`. Moss (orange coverall,
  headset, a braced left leg): poses `stand`, `limp` (her walk), `talk` and `away`. Rhee (frosted cryo undersuit):
  poses `shiver`, `point` and `away`. `talk: true` moves the mouth, as for Okafor.
- **Shot kind `spine:N`**: the tram ride down the ship's spine from Deck N to Deck N+1 (the seams and deck numbers
  scroll past for those decks). Plain `spine` is `spine:4`, the Part One finale's.
- **Shot kind `drillfall`**: the drill head dropping through the Ruin's crust, the impact a little past halfway, then
  rock and dust.
- **Shot kind `flyaway`**: the Maiden pulling away from the moon as the Ruin's glow dies and its crater falls in, with
  a dust ring. Timed to its own length, so any `t`/`end` works (Deck 12's ending uses 28 seconds).
- Nothing else changes: these are the same `cutscenes`, `shots`, `actors`, `outro.movie` and `music.cutscenes` keys
  as engines 1.5 to 1.11.

