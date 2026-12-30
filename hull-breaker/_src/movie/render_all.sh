#!/bin/bash
# Renders every cut scene and movie of Decks 05 to 12 to a preview video.  render_all.sh <wasm> <packs> <outdir> [only]
# Needs node, python3 with Pillow, and ffmpeg. Frames go to ${TMPDIR:-/tmp}/mvcap.
# The Sergeant shrugs off fire, so the Deck 07 payoff is filmed from P07, a copy of the packs whose deck-07 has the
# stalker's def taken out (default: the same packs, which may not reach the payoff).
W=$1; P=$2; O=$3; ONLY=$4
HERE=$(cd "$(dirname "$0")" && pwd); CAP=${TMPDIR:-/tmp}/mvcap
mkdir -p $O
run() {  # name deck scene title [capture options...]
  local name=$1 deck=$2 scene=$3 title=$4; shift 4
  [ -n "$ONLY" ] && [[ ",$ONLY," != *",$name,"* ]] && return
  node $HERE/capture.mjs $W $P $deck $scene $CAP/$name "$@" | tail -1
  python3 $HERE/compose.py $CAP/$name $P $O/$name.mp4 "$title"
  rm -f "${CAP:?}"/"${name:?}"/base.rgba
}
# Part 1 (Decks 01 to 04) from P1, the live packs (default packs-1.9 beside these packs). Part 1's bosses fight in parts,
# which capture.mjs wears down; the Head of Surgery's heart is high, so Buck aims up (--look 2).
P0=$P; P=${P1:-$(dirname "$P0")/packs-1.9}
run 01-opening  deck-01 opening          "DECK 01  THE OPENING"
run 02-payoff   deck-02 super_payoff     "DECK 02  THE SUPER: PAYOFF"      --boss super
run 03-payoff   deck-03 root_payoff      "DECK 03  MOTHER ROOT: PAYOFF"    --boss motherroot
run 04-okafor   deck-04 okafor_meet      "DECK 04  OKAFOR" --clear
run 04-payoff   deck-04 surgery_payoff   "DECK 04  HEAD OF SURGERY: PAYOFF" --boss headofsurgery --look 2
run 04-finale   deck-04 finale           "DECK 04  END OF PART ONE"
P=$P0
run 05-rhee     deck-05 rhee_wake        "DECK 05  RHEE WAKES" --clear
run 05-payoff   deck-05 nine_payoff      "DECK 05  NINE: RECLAIMED"       --boss nine
run 06-moss     deck-06 moss_meet        "DECK 06  MOSS, IN PERSON" --clear
run 06-payoff   deck-06 foreman_payoff   "DECK 06  THE FOREMAN: LAID OFF" --boss foreman
run 07-capture deck-07 opening          "DECK 06 TO 07  THE CAPTURE" --clear
run 07-caught   deck-07 caught           "DECK 07  CAUGHT"
P=${P07:-$P}
run 07-payoff   deck-07 sergeant_payoff  "DECK 07  THE SERGEANT: RELIEVED" --boss sergeant
run 08-contract deck-08 contract         "DECK 08  THE CONTRACT" --clear
run 08-payoff   deck-08 liaison_payoff   "DECK 08  THE LIAISON: DISMISSED" --boss liaison
run 08-part2    deck-08 part2            "DECK 08  END OF PART TWO"
run 09-drill    deck-09 drill            "DECK 09  THE DRILL" --clear
run 09-payoff   deck-09 matriarch_payoff "DECK 09  THE MATRIARCH: DEPLETED" --boss matriarch
run 10-payoff   deck-10 heart_payoff     "DECK 10  THE HEART: FLATLINED"  --boss heart
run 10-reveal   deck-10 moss_reveal      "DECK 10  MOSS TELLS HIM"        --boss heart --nth 2
run 11-seal     deck-11 seal_open        "DECK 11  THE SEAL" --clear
run 12-payoff   deck-12 lienholder_payoff "DECK 12  THE LIENHOLDER: SATISFIED" --boss lienholder
run 12-ending   deck-12 ending           "DECK 12  THE ENDING (RHEE WOKEN)" --flags rheeRescued,lienholderDown --clear
run 12-ending-b deck-12 ending           "DECK 12  THE ENDING (RHEE NOT WOKEN)" --flags lienholderDown --clear
