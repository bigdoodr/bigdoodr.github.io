"""Casey's Dec 22 notes on Part 1's cut scenes (the scenes review page), applied to built pack folders. Re-runnable.

    python3 part1_notes_dec22.py ../../packs-1.8 ../../packs-1.9

- Deck 01's opening: Gorgon's order says PAYMENTS: 90 DAYS OVERDUE, so Buck's "Ninety days overdue" has something to point
  to (the same line is in opening01.py's CARD).
- Deck 02's Super payoff (super_payoff02.py): the camera goes close on his head as the boot comes down and stays there as
  it lifts; the crush is a thud, and the print shows as the boot lifts. Engine 1.14 draws the head whole with a
  boot-sized bruise for the print; older engines read the same keys and draw the old crushed head, so minEngine stays.

Then rewrites both packs' manifests and catalog entries with new versions (playtest_dec15.py's VERSIONS has them too)."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERSIONS = {'deck-01': '1.3.4', 'deck-02': '1.2.6'}
LINE = 'PAYMENTS: 90 DAYS OVERDUE\n'

for root in map(os.path.abspath, sys.argv[1:]):
    p = os.path.join(root, 'deck-01', 'deck.json'); deck = json.load(open(p, encoding='utf-8'))
    for st in deck['cutscenes']['opening']['steps']:
        if 'card' in st and LINE not in st['card']:
            st['card'] = st['card'].replace('STATUS: DELINQUENT\n', 'STATUS: DELINQUENT\n' + LINE)
            assert LINE in st['card'], 'the order card changed shape'
    json.dump(deck, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
    subprocess.run([sys.executable, os.path.join(HERE, 'super_payoff02.py'), root], check=True)
    for pid, ver in VERSIONS.items():
        subprocess.run([sys.executable, os.path.join(HERE, 'remanifest.py'), root, pid, ver], check=True)
