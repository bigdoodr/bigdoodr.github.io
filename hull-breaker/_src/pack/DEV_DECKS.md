# Decks 05 to 12: early playtest build (packs-dev)

`hull-breaker/packs-dev/` is a playtest build of Decks 05 to 12 that runs on the engine that ships today (engine 1.8,
web and Apple). It is **not for release**: every voice line and audio log is a short silent placeholder, and the new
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

Core in this folder is `1.6.50` (core 1.6.0 plus the stand-ins), still `minEngine 1.8`. Decks are `0.1.0`.

## What was checked

- `validate_pack.py packs-dev`: OK for all twelve decks (integrity, rules simulated to a win, every floor cell and
  object reachable, nothing that counts sits where walking ends the deck).
- The engine's own walkthrough bot (`Walkthrough.swift`, through the web build's `hb.walk`) plays each new deck start
  to finish on all five difficulties and reaches DEPART and the clear screen at 100%. It plays with buddha and infinite
  ammo, so it proves the decks can be finished, not that they're balanced or fun.
- Not checked: how any of it feels by hand, difficulty balance, lighting, and the Apple builds (same engine, same
  packs, but not run).

## Stand-ins and engine work

Everything here plays today with stand-ins. Each line is what the deck is meant to have, and what needs an app update
(App Review 2.5.2: new behavior is engine code, not pack data).

**New enemies** (tuning numbers only; without engine code they move and draw as husks, brutes or crawlers):
- Deck 05: thaws (meant to freeze and shatter under the Cryo Lance); **Container Nine** (boss, meant to speak in
  Ibarra's voice and the Choir's).
- Deck 06: welders (meant to throw sparks at range); **the Foreman** (boss, meant to be a power-loader duel).
- Deck 07: riot husks (meant to block from the front); **the Sergeant** (boss, meant to stalk through the vents and be
  unbeatable until the Repo Hook).
- Deck 08: managers (meant to rally others); **the Liaison** (boss, half-turned, presenting).
- Deck 09: burrowers (meant to hunt by sound from under the floor); **the Matriarch** (boss).
- Deck 10: swarmers, wall mouths (meant to be part of the wall); **the Heart** (boss).
- Deck 11: Choir angels. No boss.
- Deck 12: **the Lienholder** (final boss, no phases yet).

**New gear** (flag items that open the same doors the real ones will, but do nothing in Buck's hands): the Cryo Lance
(05), the Arc Welder (06), the Repo Hook (07), Sable's visor filter (08; meant to show hidden text), the Mining Laser
(09), the Foreclosure Cannon (10). Weapons are index-based engine code, so each real one is an engine change.

**Story and presentation**:
- Voices other than Buck, Moss and Dispatch (Rhee, Nine, Pruitt, Sable, the Lienholder) are HUD text. The engine knows
  four speakers (`moss`, `dispatch`, `okafor`, `okafor_live`); new speakers need engine work.
- Moss in person (Deck 06's glass, Deck 10's reveal, Deck 11's Seal) is text and radio lines, not a character or a cut
  scene.
- Deck 12's ending is lines and HUD text; "Payment received." is the outro's tease line, not a post-credits scene.
- The tram exits on Decks 09 to 12 reuse the break-glass lever (a drill-head lift, an artery valve, the Seal, the way out).
- `rheeRescued` is set on Deck 05 and carried to Deck 12 as a story flag. The save code has its own Rhee bit; check
  that a save code made after Deck 05 keeps her (the story flag list in `SaveCode.swift` doesn't include it).
- Achievement ids and points here are provisional and not registered with Game Center or the web store.

## Decisions for Casey

- **Deck 07 gear confiscation.** The bible has Buck's gear taken at the checkpoint, but the series rule is that weapons
  are never taken away. This build leaves it out. Keep the rule, or make an exception (engine work either way)?
- **Deck 05's coolant timer on Hard and Nightmare.** Not in this build; it needs an engine timer.
- **Story beats written as first drafts**: the dispatch memo that changes with Rhee (05), Moss behind glass (06),
  the empty interrogation chair (07), Shaw's last log and the "supplementary biomass" contract (08), Moss's reveal (10),
  Moss opening the Seal and going quiet (11), and Rhee's tram at the end if she was woken (12).
- **Achievements**: Thawed Relations, Cat Person, Do Not Open (05); Get Away From My Collateral (06); Dishonorable
  Discharge (07); Fine Print, Severance Package (08); Strike It Rich (09); Snack Break, Cardiac Arrest (10); Ship's
  Repossessed. Mostly., Hard Collections, No Payment Plans (12). Cold Call (05), Reel Estate (07), High Ground (09),
  Discovery and Payment Received need the real gear or scenes and aren't here. New names (Do Not Open, Dishonorable
  Discharge, Severance Package, Strike It Rich, Cardiac Arrest) are placeholders.
