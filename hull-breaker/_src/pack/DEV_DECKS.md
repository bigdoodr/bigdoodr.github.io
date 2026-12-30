# Decks 05 to 12: early playtest build (packs-dev)

`hull-breaker/packs-dev/` is a playtest build of Decks 05 to 12 that runs on the engine that ships today (engine 1.8,
web and Apple). It is **not for release**: the voices are first takes (Kokoro, no volunteer reads yet), and the new
enemies, bosses and gear are stand-ins (listed below). Decks 01 to 04 and every live packs folder are untouched;
`packs-dev` carries byte-identical copies of Decks 01 to 04 so the folder is complete on its own.

## Playing it

In the browser build, point the game at this folder:

    https://bigdoodr.github.io/hull-breaker/?packs=https://raw.githubusercontent.com/bigdoodr/bigdoodr.github.io/claude/hull-breaker-decks-05-12/hull-breaker/packs-dev/

Deck Select opens a deck once the one before it is cleared. To jump straight in, choose **Enter Code** on the title
screen and type that deck's account number. Each one starts the deck on Normal with the loadout Buck is assumed to
carry by then (all six weapons, the boots, half ammo), and opens the deck in Deck Select from then on:

| Deck | Account number |
| --- | --- |
| 05 | F1P5-D2BK-70T0-YTFP |
| 06 | F7P5-D2BK-70T0-YT9G |
| 07 | F5P5-D2BK-70T0-YTCF |
| 08 | FVP5-D2BK-70T0-YTAR |
| 09 | FSP5-D2BK-70T0-YTF7 |
| 10 | FZP5-D2BK-70T0-YT91 |
| 11 | FXP5-D2BK-70T0-YTCY |
| 12 | FKP5-D2BK-70T0-YTDA |

These codes start without Rhee, so Deck 12 plays the ending where she wasn't woken. The console's `warp` command
doesn't help here: engine 1.8 only warps to the deck you're on or to Deck 01 and answers "IS IN PRODUCTION" for any
other. Letting it warp to any deck in the catalog is a small engine change for a later app update. Achievements
earned with these packs are recorded in that browser like any others.

## Building it

    python3 _src/pack/build_dev.py              # writes hull-breaker/packs-dev (refuses to touch a live packs folder)
    python3 _src/pack/validate_pack.py hull-breaker/packs-dev

- `_src/level/gridkit.py`: a small level kit. Rooms sit on a coarse grid joined by straight corridors, objects are
  placed by a seeded shuffle, and every layout is checked for reachability. Each deck's layout is a page of data that
  can be redrawn by hand once its design settles. Output is the usual `level.json`.
- `_src/pack/devkit.py`: the shared legend, the stand-in enemies and gear (core tuning numbers and flag items only),
  and rule builders.
- `_src/pack/deck05.py` … `deck12.py`: each deck's layout, rules, lines and logs.
- `validate_pack.py` learned two engine 1.8 behaviors it didn't simulate yet: a rule `drop` (the item is picked up on
  the next pass) and an item's `flag` being set on pickup.

Core in this folder is `1.7.51` (core 1.7.0 from packs-1.8, with the soundtrack, plus the stand-ins and the Repo Hook, stalker and alt-fire tuning that engine 1.10 reads and older engines ignore), still `minEngine 1.8`. Decks are `0.1.0`. Each new deck plays its own track from `core/music.json`.

## What was checked

- `validate_pack.py packs-dev`: OK for all twelve decks (integrity, rules simulated to a win, every floor cell and
  object reachable, nothing that counts sits where walking ends the deck).
- The engine's own walkthrough bot (`Walkthrough.swift`, through the web build's `hb.walk`) plays each new deck start
  to finish on all five difficulties and reaches DEPART and the clear screen at 100%. It plays with buddha and infinite
  ammo, so it proves the decks can be finished, not that they're balanced or fun.
- Not checked: how any of it feels by hand, difficulty balance, lighting, and the Apple builds (same engine, same
  packs, but not run).

## Voices, art and payoff scenes (Dec 19)

- **Voices**: every Buck, Moss and Dispatch line and every audio log on Decks 05 to 12 is recorded by
  `_src/voice/dev_vo.py` with the Part 1 pipelines (Buck through the voice lab's BuckDSP, run in Node by
  `voice/buckdsp.mjs` so no browser is needed; Moss on the radio; logs on the recorder). Takes go to
  `_src/pack/dev_raw/`, and `build_dev.py` uses a take where there is one and a silent placeholder where there isn't.
  Speakers from Part 1 keep their voices; new speakers are cast in `dev_vo.py`'s `CAST` (a first casting, easy to change).
  `voice/dev_vo_report.json` has what speech recognition heard for each file.
- **Engine 1.12's new speakers** (Dec 20): Rhee, Nine, Pruitt, Sable and the Lienholder's ten lines (each deck's `VOICED`)
  are recorded too (`dev_vo.py ... speakers`). Engine 1.12 (Apple PR 9, a draft) plays them; until its web build is on
  the site, packs-dev keeps those words as HUD text so the test link still works. `HB_ENGINE=1.12 python3
  _src/pack/build_dev.py` builds the voiced version, which sets Decks 05, 07, 08 and 12 to `minEngine` 1.12.
- **Art**: `pack/art_dev.py` draws each deck's own walls, floors, gear on the ground and props (26 wall textures with
  their breakable versions, 8 floors, 17 sprites), into core because the engine loads art from core only. Each deck's
  `ART` table lays them over its layout (`devkit.apply_art`): a room's outline and pillars, its floor, its props. A
  secret door in a retextured wall gets the cracked version of the same wall, so it hides as Part 1's do.
- **Boss payoffs**: the bosses of Decks 05, 06, 07, 08, 09, 10 and 12 end with a payoff cut scene in the shape of Deck
  04's: Buck walks up to the body, signs it off, a stamp comes down (RECLAIMED, LAID OFF, RELIEVED, DISMISSED,
  DEPLETED, FLATLINED, SATISFIED) and he says his payoff line (`devkit.payoff`, anchored on the body).
- **Alt fire**: the six Part 1 weapons have had their alt fires since engine 1.10 (cutter vertical beam, both barrels,
  rivet burst, remote charges, backburn, whirlwind). The Repo Hook's is set in the tuning as "repossess" (it tears away
  what an enemy holds, or an arm), but the engine has no hook alt fire yet, so it needs an app update.

## Cut scenes and movies (Dec 21)

Built only with `HB_ENGINE=1.15 python3 _src/pack/build_dev.py`. First written for engine 1.13 (Dec 21) and redone from Casey's
Dec 30 notes for engine 1.15, so Decks 05, 06, 07, 09, 11 and 12 set `minEngine` 1.15: the site's web engine has to be 1.15
before a build like this goes on the test link. The default build keeps the earlier text-and-radio versions.

- **Dec 30**: every boss leaves a body for its payoff; Moss and Rhee walk; Rhee's two lines are re-recorded, groggy and
  frightened (`dev_vo.py`'s `RHEE_WAKE`); Deck 07 opens with a new movie of how Buck is arrested (`scenes_dev.capture`, first
  start only); the drill breaks through in a shot of its own; Moss is part ship at the Seal; the Lienholder is there for the
  ending and the Inhibitor puts its core out; cards slide clear of stamps.

- **Story scenes** (`pack/scenes_dev.py`): Rhee waking in her pod (05), meeting Moss in person (06: she comes out,
  limping, and hands Buck the blue card), the contract and its SUPPLEMENTARY BIOMASS stamp (08), the drill going in (09),
  Moss's reveal after the Heart (10), and Moss opening the Seal (11).
- **Movies** (`outro.movie`): End of Part Two (08, 64 s: the tram down the spine, the Ruin, PAST DUE) and the ending
  (12, 76 s: the injection, the drill falling, the Maiden flying away as the moon collapses, the end card, ACCOUNT
  CLOSED, and the "Payment received." stinger). The ending has two versions, with and without Rhee (`rheeRescued`).
- **Lines**: 16 new takes (Buck, Moss in person, Dispatch, Rhee, Nine) in `dev_raw`; Moss in person is her own clean
  voice, not the radio (`dev_vo.py`'s `MOSS_LIVE`). Deck 12's last Moss and Dispatch lines move into the ending.
- **Music**: one score per scene (`pack/dev_music.py`), merged into packs-dev's `core/music.json` and cued from each
  deck's `music.cutscenes`.
- **Previews**: `_src/movie/render_all.sh <wasm> <packs> <outdir>` plays every scene in the engine and writes a
  1280x720 video with the web shell's overlays and the sound (`capture.mjs`, `compose.py`; needs node, Pillow and
  ffmpeg). `_src/movie/walk.mjs` is the bot that plays a deck through.
- **Not done**: the Payment Received achievement isn't awarded
  (a scene can't award one). Moss is "she" throughout (the bible), fixed on Decks 06, 10 and 11.

## Stand-ins and engine work

Everything here plays today with stand-ins. Each line is what the deck is meant to have, and what needs an app update
(App Review 2.5.2: new behavior is engine code, not pack data).

**New enemies** (tuning numbers only; without engine code they move and draw as husks, brutes or crawlers):
- Deck 05: thaws (meant to freeze and shatter under the Cryo Lance); **Container Nine** (boss, meant to speak in
  Ibarra's voice and the Choir's).
- Deck 06: welders (meant to throw sparks at range); **the Foreman** (boss, meant to be a power-loader duel).
- Deck 07: riot husks (meant to block from the front); **the Sergeant** (boss; see Deck 07 below).
- Deck 08: managers (meant to rally others); **the Liaison** (boss, half-turned, presenting).
- Deck 09: burrowers (meant to hunt by sound from under the floor); **the Matriarch** (boss).
- Deck 10: swarmers, wall mouths (meant to be part of the wall); **the Heart** (boss).
- Deck 11: Choir angels. No boss.
- Deck 12: **the Lienholder** (final boss, no phases yet).

**The Repo Hook's alt fire** ("repossess", `devkit.ALTS['hook']`): the hook flies `range` cells; a riot husk's shield,
a welder's torch or the Sergeant's baton is torn away (that enemy fights bare-handed after), anything else loses one limb
(`limb`); a stalker is stunned for `stun` seconds. Cooldown `cooldown`. Engine 1.10's `fireAlt` has `default: break` for
weapon 7, so this is engine work.

**New gear** (flag items that open the same doors the real ones will, but do nothing in Buck's hands): the Cryo Lance
(05), the Arc Welder (06), the Repo Hook (07), Sable's visor filter (08; meant to show hidden text), the Mining Laser
(09), the Foreclosure Cannon (10). Weapons are index-based engine code, so each real one is an engine change.

**Story and presentation**:
- Voices other than Buck, Moss and Dispatch (Rhee, Nine, Pruitt, Sable, the Lienholder) are HUD text. The engine knows
  four speakers (`moss`, `dispatch`, `okafor`, `okafor_live`); new speakers need engine work.
- Moss in person (Deck 06's glass, Deck 10's reveal, Deck 11's Seal) and Deck 12's ending are cut scenes and movies
  with engine 1.13 (above); on older engines they stay text and radio lines.
- The tram exits on Decks 09 to 12 reuse the break-glass lever (a drill-head lift, an artery valve, the Seal, the way out).
- `rheeRescued` is set on Deck 05 and carried to Deck 12 as a story flag. The save code has its own Rhee bit; check
  that a save code made after Deck 05 keeps her (the story flag list in `SaveCode.swift` doesn't include it).
- Achievement ids and points here are provisional and not registered with Game Center or the web store.

## Deck 07, the survival deck

Casey's design (bible, Dec 5, and Casey, Dec 11, 2026): Buck's gear is confiscated and he's put in a cell. Once he
escapes, Pruitt hunts him through the vents and can't be beaten. He chases until Buck reaches a safe room behind
lockdown doors, and a catch is instant death with a cut scene. Regular enemies have to be avoided or kicked. The deck is
puzzles with back-and-forth, until the Repo Hook takes Pruitt down. Before leaving, Buck gets his gear back.

What this build has: Buck starts in Holding Cell 4. A bent spoon in the cell's wiring opens the door. The route runs
back and forth through the Armory, the vents, the Brig, the checkpoint, Cell Block B and Interrogation, the Evidence
Lockers (the Repo Hook) and the three lockdown breakers. The Sergeant is fought on the Firing Range. The Property Room off
the down line has Buck's gear, and the departure lever won't work until he has it.

What it needs from the engine (an app update), none of which a pack can do in engine 1.8, is engine 1.10 (game repo
branch `claude/project-thread-k0y3sr`, not shipped yet). On this branch Deck 07 uses it and sets `minEngine` 1.10, so
it plays only on that engine; every other dev deck stays on 1.8:
- **Weapons taken and given back**: the start rule stashes them (the kick stays), picking up the gear returns them.
- **The stalker**: Pruitt starts hunting from the vents once the cell is open. He hears gunfire, kicks and running,
  can't be hurt by anything but the Repo Hook, never enters a safe room (the checkpoint, the surveillance hub,
  interrogation, the warden's office) and goes back into the vents when he loses Buck. Contact is death. The deck's
  `caught` rule plays the `caught` cut scene (about 5 seconds: a shake, Pruitt's two lines, a DETAINED
  stamp), then the death screen. It has no camera keys, so it holds on Buck's own view wherever the catch happens.
  Turning the camera to face Pruitt would need engine support (a cut scene anchored on the catching enemy).
- **The Repo Hook** (weapon 7): drags enemies toward Buck, stuns Pruitt, throws switches it hits, and a barrel or a
  `hazard` wall it drags him through hurts him (Reel Estate). The Sergeant can be taken down anywhere, not only on the
  range.

## Alternate fire

Engine 1.10 (same branch) adds an alt-fire input everywhere: right click or R, the left trigger on controllers, an ALT
touch button, and a row in Settings > Controls. Kick moves to F or the middle mouse button on a keyboard, and off the
left trigger on controllers. Casey's designs (Dec 12, 2026): the Cutter's beam stands up, the Boomstick fires both
barrels (two shells, 1.5×), the Rivet Driver fires a three-round burst (1.75×), a Charge Bomb waits for the next press
(remote detonation), the Torch keeps its Backburn, and the Groovy whirls a full turn hitting everything around Buck
(replacing the unbuilt Rev). Still open: the Repo Hook's alt fire, and one for each of the other new weapons.

## Engine pointers (hull-breaker-apple, as of engine 1.9 on main)

- `Engine/Combat.swift` `fireWeapon()`: one switch on `player.wpn`; there is no alt input in `GameInput` (`Game.swift`)
  or `Input.swift`, the web shell (`Web/shell.js`, `Web.swift` `hb_tick`) or `HullBreakerApple/ControllerInput.swift`.
- `Engine/Deck03.swift` `fireTorch(alt:)`: the Backburn branch is written; only `fireTorch(alt: false)` is called.
  `Pack/Models.swift` reads `alt` tuning for the torch only; the Groovy's `alt` ("rev": perShot, lunge, damage,
  cooldown, sfx `sawrev`) in core `tuning.json` is not read.
- Safe rooms: `Game.swift` `updateDoors` lets an awake enemy open any plain door ("engine 1.6"), and a lock with
  `needs` turns into a plain door once Buck opens it, so nothing keeps a chaser out today.
- An enemy that can't die blocks 100%: `percent` counts `countedKillTotal`, which includes every enemy not dormant.
- Weapons and boots live in `Loadout` (`Console.swift`) and carry between decks; a stash and return would need to save
  and carry too (`SaveState.swift`, `SaveCode.swift`).
- Rule actions are parsed in `Pack/Rules.swift` (`Action.parse`); the pack validator (`_src/pack/validate_pack.py`)
  needs the same new actions to simulate a deck to its win.
- `Console.swift` `warp` only allows the current deck or Deck 01 ("IS IN PRODUCTION" otherwise).

## Decisions for Casey

- **What each new weapon's alt fire does.** The bible names the weapons' main fire only.
- **Deck 05's coolant timer on Hard and Nightmare.** Not in this build; it needs an engine timer.
- **Story beats written as first drafts**: the dispatch memo that changes with Rhee (05), Moss behind glass (06),
  the spoon escape and the empty interrogation chair (07), Shaw's last log and the "supplementary biomass" contract (08), Moss's reveal (10),
  Moss opening the Seal and going quiet (11), and Rhee's tram at the end if she was woken (12).
- **Achievements**: Thawed Relations, Cat Person, Do Not Open (05); Get Away From My Collateral (06); Dishonorable
  Discharge (07); Fine Print, Severance Package (08); Strike It Rich (09); Snack Break, Cardiac Arrest (10); Ship's
  Repossessed. Mostly., Hard Collections, No Payment Plans (12). Cold Call (05), Reel Estate (07), High Ground (09),
  Discovery and Payment Received need the real gear or scenes and aren't here. New names (Do Not Open, Dishonorable
  Discharge, Severance Package, Strike It Rich, Cardiac Arrest) are placeholders.
