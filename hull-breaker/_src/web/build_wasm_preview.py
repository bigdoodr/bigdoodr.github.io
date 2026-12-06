"""Build a preview folder of the web (WASM) game for a claude.ai artifact, from a web build and a pack folder.

    python3 build_wasm_preview.py <web build dir> <packs dir> <out dir> [--open-through N]

An artifact holds at most a few hundred files, so each pack goes into one JSON file (`packs/<id>.json`, every file
base64 by path) and a small fetch shim in the page answers the shell's pack requests from them. The checksums
still match because the bytes are the same. The service worker is left out. `--open-through N` marks decks 1..N
as cleared on a fresh browser, so Deck Select opens the deck under test straight away (a player's own record wins).
"""
import base64, json, os, shutil, sys

web, packs, out = (os.path.abspath(a) for a in sys.argv[1:4])
open_through = int(sys.argv[sys.argv.index('--open-through') + 1]) if '--open-through' in sys.argv else 0

if os.path.exists(out): shutil.rmtree(out)
os.makedirs(os.path.join(out, 'packs'))
for f in os.listdir(web):
    if f in ('sw.js', 'index.html') or f.startswith('.'): continue
    s = os.path.join(web, f)
    (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, os.path.join(out, f))

cat = json.load(open(os.path.join(packs, 'catalog.json')))
ids = []
for p in cat['packs']:
    pid = p['id']; d = os.path.join(packs, pid)
    if not os.path.isdir(d): continue
    files = {}
    for root, _, names in os.walk(d):
        for n in names:
            full = os.path.join(root, n)
            files[os.path.relpath(full, d).replace(os.sep, '/')] = base64.b64encode(open(full, 'rb').read()).decode()
    json.dump(files, open(os.path.join(out, 'packs', pid + '.json'), 'w'), separators=(',', ':'))
    ids.append(pid)
shutil.copy(os.path.join(packs, 'catalog.json'), os.path.join(out, 'packs', 'catalog.json'))

shim = """<script>
// Preview only: pack files come from one bundle per pack (packs/<id>.json); no service worker.
(() => {
  const real = window.fetch.bind(window), base = new URL('packs/', location.href).href, cache = {};
  const bundle = (id) => cache[id] || (cache[id] = real(base + id + '.json').then((r) => r.json()));
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? new URL(input, location.href).href : input.url;
    if (url.startsWith(base) && !url.startsWith(base + 'catalog.json')) {
      const rest = url.slice(base.length).split('?')[0], i = rest.indexOf('/');
      const b = await bundle(rest.slice(0, i)), data = b[rest.slice(i + 1)];
      if (data === undefined) return new Response('', { status: 404 });
      const bin = atob(data), u8 = new Uint8Array(bin.length);
      for (let k = 0; k < bin.length; k++) u8[k] = bin.charCodeAt(k);
      return new Response(u8, { status: 200 });
    }
    return real(input, init);
  };
  // the viewer refuses service workers; Safari threw on the shell's register() when this was left undefined
  try { Object.defineProperty(navigator, 'serviceWorker', { value: { register: () => Promise.resolve(), getRegistrations: () => Promise.resolve([]) }, configurable: true }); } catch (e) {}
  const open = %d;
  try { if (open && !localStorage.getItem('hbw-campaign')) localStorage.setItem('hbw-campaign', JSON.stringify({ cleared: Array.from({ length: open }, (_, k) => k + 1), audited: {} })); } catch (e) {}
})();
</script>
""" % open_through
page = open(os.path.join(web, 'index.html'), encoding='utf-8').read()
import re
page, n = re.subn(r'<meta name="hb-packs" content="[^"]*">', '<meta name="hb-packs" content="packs/">', page)
assert n == 1, 'hb-packs meta not found'
page = page.replace('<script type="module" src="shell.js"></script>', shim + '<script type="module" src="shell.js"></script>', 1)
page = page.replace('<link rel="manifest" href="manifest.webmanifest">\n', '')
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(out) for f in fs)
print(f'preview in {out}: packs {", ".join(ids)}; {sum(len(fs) for _, _, fs in os.walk(out))} files, {total / 1048576:.1f} MB')
