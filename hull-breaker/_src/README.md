# Hull Breaker — source and tools

`../index.html` is the game: the Swift engine compiled to WebAssembly (`../hullbreaker.wasm`) with its JavaScript shell (`shell.js`, `hb.js`, `store.js`, `trailer.js`, and `music.js` for the soundtrack), the fonts, icons, web manifest and service worker. Since Dec 12 it is the engine 1.10 build, which plays `core/music.json` and adds the alt-fire input and what Deck 07 needs (weapons taken and returned, the stalker, the Repo Hook); since Dec 20 it is the engine 1.12 build, which adds the Repo Hook's alt fire, the later decks' weapons (number keys 1 to 0 and -), the visor filter, five new speakers and a console `warp` to any downloaded deck; since Dec 21 it is the engine 1.13 build, which adds Moss and Rhee as cut-scene actors and the shots for Decks 05 to 12's scenes and movies (`spine:N`, `drillfall`, `flyaway`); since Dec 23 it is the engine 1.14 build, whose Super payoff keeps his head whole with a boot-sized bruise for the print; it is built by the app repo's Web workflow (`Web/build.sh`), and every file but `index.html` (which keeps the site's `hb-packs` folder) is copied here. It reads `../packs-1.9/`. Since Dec 2026 it is the one web version; the JavaScript game it replaced is archived in `legacy/js-game/` for the tools below. Jekyll does not publish this `_src` folder; it lives here so future development sessions can rebuild content the same way.

The series bible (story, characters, lore facts, deck outlines, rules for continuity) is kept in the Claude project for Hull Breaker, not in this repo, so the public site doesn't spoil the story.

## Layout

| Path | What it is |
|---|---|
| `level/build_level.py` | Builds Deck 01 as two ASCII layers (geometry + objects) plus zone data → `level.json`. Read its header comments for the character legend. |
| `level/validate.py` | Checks a level: doors sit between floors, nothing inside walls, every object reachable, key progression (B → power → Y → R → override) completes. Renders `map.png`. |
| `level/level.json` | Deck 01 as shipped (also in the packs as `deck-01/level.json`). |
| `voice/stems.py` | Records clean Kokoro takes and pitch marks. `python3 stems.py lab` builds the Buck Voice Lab stems; `python3 stems.py bake <voice> <lines.json> <out.json>` records game lines. `BUCKSEG` holds per-line pauses and phoneme overrides (e.g. "repossessed" = `ɹˌiːpəzˈɛst`). |
| `voice/bake.py` | Renders recorded stems through the Buck Voice Lab DSP in headless Chromium so game audio matches the lab exactly. Edit its `F` path to point at a built lab page. |
| `voice/logs_vo.py` | Records the audio logs: one Kokoro voice per speaker, recorder filter, `SEGS` for pauses, breaths, sighs, gasps and light emotion. `python3 logs_vo.py [log ids…]` re-records only those logs. |
| `voice/pool_vo.py` | Records the casting-pool sample for every English Kokoro voice. |
| `voice/deck03_takes.py` | Puts volunteer takes of Deck 03 logs through the recorder treatment (`log_id=take.mp3`, `--gain`, default −4 dB) into `pack/deck03_raw/`. |
| `voice/logs_text.json` | Deck 01 log headers and scripts (the subtitles). |
| `pages/lab_template.html` | Buck Voice Lab page (fill `__STEMS__` with `lab_stems.json`). Its `BuckDSP` script is the reference voice processor. |
| `pages/review_template.html` | Log voice review page template. |
| `pack/FORMAT.md` | The deck pack format (version 1): what the native apps download and the web game will read. Start here for engine or pack work. |
| `legacy/js-game/` | The retired JavaScript web game (engine 1.3, reading `packs-1.3/` through a link), not published. `dump.py`, `build_preview.py` and the `web/` scripts run it; serve this folder for the tools that take a URL. |
| `pack/dump.py` | Runs the archived JavaScript game (`legacy/js-game/index.html`) in headless Chromium and dumps its data, art, voices, logs and rendered sounds to a raw folder. |
| `pack/extract.py` | Builds `../packs/` (catalog, `core`, `deck-01`) from the dump plus `pack/deck01.py`, Deck 01's rules written as data. |
| `pack/validate_pack.py` | Checks hashes and cross-references, the map, and runs the deck's rules to prove a win and 100% on every difficulty. |
| `pack/parity.py` | Starts the real game on every difficulty and checks it spawns exactly what the pack says. |
| `pack/keep_unchanged.py` | After a re-extract, keeps unchanged media byte-for-byte from the last release and rewrites manifests and the catalog. |

## The web game

`../` serves the Swift engine compiled to WebAssembly with a JavaScript shell, at `bigdoodr.github.io/hull-breaker/`, reading `../packs-1.9/`. It has the Apple apps' screens: the trailer, title menu, Deck Select, Enter Code, Logs, Achievements, Settings, Credits, and the pause menu with Controls and the console. Its source is in the Apple repo (`bigdoodr/hull-breaker-apple`, `Web/` and `Sources/HullBreakerWeb/`); rebuild with `Web/build.sh <site>/hull-breaker` there (or take the `web` artifact from its Web workflow) rather than editing the copies here. The page's `<meta name="hb-packs">` names the pack folder; `?packs=` overrides it for a test.

It keeps everything under `hbw-` keys in the browser. On its first run it brings over the JavaScript game's `hb-` progress (achievements, records, the campaign and carry-over, settings, the logs found) and converts a mid-deck save where the deck's level hasn't changed since (Deck 01); the `hb-` keys are left alone. `../wasm/` (the old beta address) redirects here. Downloaded packs are kept in the browser's Cache Storage (`hb-packs`), so the game starts offline once loaded.

## Pack folders by engine

| Folder | Read by | Notes |
|---|---|---|
| `../packs/` | engine 1.2 TestFlight builds | being retired |
| `../packs-1.3/` | engine 1.3–1.4 builds, and the archived JavaScript game | |
| `../packs-1.5/` | engine 1.5 builds | cut scenes |
| `../packs-1.6/` | engine 1.6 builds | the Super broken part by part, the office valve puzzle, Moss at the locked office. Built from packs-1.5 by `pack/deck02_v16.py` (re-runnable); its voices by `voice/deck02_v16_vo.py`. |
| `../packs-1.7/` | engine 1.7 builds | Deck 03 (Root Cause), the Purge Torch, rooters, Mother Root. Built from packs-1.6 by `pack/build_deck03.py` (re-runnable) with `level/deck03/build_level.py` and `pack/deck03.py`; core 1.5.4, Deck 03 1.0.7. Logs 1–4, 6, 10 and 13 and Okafor's relay are recorded (`voice/deck03_vo.py`), and Buck's and Moss's lines (`voice/deck03_lines_vo.py`); art is drawn by `pack/art_deck03.py` and sound effects made by `pack/sfx_deck03.py`. Volunteer takes go through `voice/deck03_takes.py` (the recorder treatment, then −4 dB so a real voice sits level with Kokoro); Colby's Lindqvist logs 5 and 7 are in (Deck 03 1.0.9), and the four Castellanos and Haddad logs are still placeholders. After any rebuild, run `pack/playtest_dec05.py ../../packs-1.7` (the Nov 29 playtest fixes: magenta save stations, the pipe-knock `clang`, a softer ambient drone, the Super's drops; core 1.5.5). |
| `../packs-1.8/` | engine 1.8 builds (the web game read it until the Dec 30 cut scene notes) | Deck 04 (Bedside Manner), the Groovy, stitchers, the Orderly's card, the Head of Surgery, and the Part One finale movie. Built from packs-1.7 by `pack/build_deck04.py <stage>` (re-runnable; it refuses live folders, so stage elsewhere and copy) with `level/deck04/build_level.py`, `pack/deck04.py`, `pack/art_deck04.py` and `pack/sfx_deck04.py`; core 1.6.0. Voices by `voice/deck04_vo.py`. The four volunteer logs (reyes_start, reyes_sewing, brandt_drawers, brandt_orderlies) are still placeholders. `web/build_wasm_preview.py` builds an artifact preview (one JSON per pack and a fetch shim).. The Dec 15 playtest fixes are applied to it by `pack/playtest_dec15.py` (core 1.7.1, Deck 01 1.3.3, Deck 02 1.2.5, Deck 03 1.0.10, Deck 04 1.0.1). Casey's Dec 22 cut scene notes (the overdue line on the opening's order, the Super's payoff close-up) by `pack/part1_notes_dec22.py ../../packs-1.8 ../../packs-1.9` (Deck 01 1.3.4, Deck 02 1.2.6). |
| `../packs-1.9/` | engine 1.11 and later builds (the apps and the web game) | packs-1.8 plus what engine 1.11 adds: Okafor drawn by the engine in her cut scene (Deck 04 1.1.0, `minEngine` 1.11). Made from packs-1.8 by `pack/playtest_dec15.py ../../packs-1.8 ../../packs-1.9`, which rebuilds it each run; change packs-1.8 and re-run rather than editing it, then run `pack/part1_notes_dec22.py` on both folders and `pack/part1_notes_dec30.py ../../packs-1.9` again. Casey's Dec 30 cut scene notes are only here (Deck 02 1.2.7, Deck 03 1.0.11, Deck 04 1.1.1): the Super's and Mother Root's payoffs for engine 1.15, and Okafor's line about the hatch. |

A fix to Deck 01 or Deck 02 data goes into every folder that TestFlight builds still read (re-run `deck02_v16.py` after changing packs-1.5). `packs-1.3/` no longer needs web fixes now that the JavaScript game is retired.

## Deck packs

`../packs/` is public (GitHub Pages serves it at `bigdoodr.github.io/hull-breaker/packs/`), so a deck's story goes public when its pack is pushed. Packs go up when a deck goes into testing (Casey, Nov 22, 2026). Rebuild and check Deck 01's pack with:

```
cd _src/pack
cp -r ../../packs /tmp/packs_prev
python3 dump.py raw && python3 extract.py raw ../../packs
python3 keep_unchanged.py /tmp/packs_prev ../../packs
python3 validate_pack.py && python3 parity.py
```

The game draws its art and sounds with random grime and noise, so a fresh dump changes every PNG and WAV a little. `keep_unchanged.py` puts the previous release's bytes back for files that already existed, so apps only download what really changed. Name a file after the folders to keep its new version (a texture changed on purpose).

## Buck's voice (locked)

```
BUCK-VOICE {"voice":"michael","pitch":-11,"pace":95,"size":87,"inton":100,"hoarse":37,"growl":55,"breath":61,"grit":54,"low":9.5,"mud":3.5,"pres":6,"bright":5300,"comp":50}
```

Rules learned the hard way:
- Kokoro mispronounces some words; fix with phonemes in `BUCKSEG` (`is_phonemes=True`), not respellings, and confirm with speech recognition after processing.
- Punctuation does not create pauses. Record each side separately and insert silence.
- Buck's growl turns a bare "Ow" into "now". Use "Ouch!".
- Emotion comes only from post-processing (tremble, breath, softer gain, gentle slowdown). Never raise pitch with resampling; it makes voices sound like children.

## Requirements

Python 3 with `kokoro-onnx`, `soundfile`, `pillow`, `praat-parselmouth`, `scipy`, `numpy`, `faster-whisper` (clarity checks), `playwright` (Chromium), and `ffmpeg`. Kokoro model files: `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the `thewh1teagle/kokoro-onnx` GitHub releases (`model-files-v1.0`), placed in `kok/`.
