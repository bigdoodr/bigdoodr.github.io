// node walk.mjs <wasm> <packsDir> <deckId> [difficulties=0,1,2,3,4] [seed=1] [mode=0]
import { HB } from './hb.mjs';
import fs from 'fs'; import path from 'path';
const [wasm, packs, deck, diffs = '0,1,2,3,4', seed = '1', mode = '0'] = process.argv.slice(2);
const quiet = !process.env.HB_LOG;
const hb = await HB.load(fs.readFileSync(wasm), quiet ? () => {} : (s) => console.log('[hb]', s));
const putDir = (rel) => { const abs = path.join(packs, rel);
  for (const f of fs.readdirSync(abs)) { const r = path.join(rel, f); const a = path.join(packs, r);
    if (fs.statSync(a).isDirectory()) putDir(r); else hb.put(r, fs.readFileSync(a)); } };
hb.put('catalog.json', fs.readFileSync(path.join(packs, 'catalog.json')));
putDir('core'); putDir(deck);
let fail = 0;
for (const d of diffs.split(',').map(Number)) {
  hb.open(deck, d, Number(seed));
  const t0 = Date.now();
  const r = hb.walk(d, Number(seed), Number(mode));
  const st = hb.state();
  const last = r.log.slice(-3).join(' | ');
  console.log(`${deck} diff ${d}: ${r.ok ? 'OK' : 'FAIL'} (${((Date.now()-t0)/1000).toFixed(1)}s) ${last}`);
  if (process.env.HB_FULL) console.log(r.log.join('\n'));
  if (!r.ok) fail++;
}
process.exit(fail ? 1 : 0);
