// Runs the Buck Voice Lab's BuckDSP (pages/lab_template.html) in Node instead of headless Chromium: same code, same output.
//   node buckdsp.mjs <in.json> <out.json>     in: {clips:[stems.dry() output], texts:[...], P:{BUCK_VOICE}}; out: [base64 int16 PCM]
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const page = fs.readFileSync(path.join(here, '..', 'pages', 'lab_template.html'), 'utf8');
const a = page.indexOf('var BuckDSP='), b = page.indexOf('</script>', a);
if (a < 0 || b < 0) throw new Error('BuckDSP not found in lab_template.html');
const BuckDSP = new Function(page.slice(a, b) + '\nreturn BuckDSP;')();
const [inp, out] = process.argv.slice(2);
const { clips, texts, P } = JSON.parse(fs.readFileSync(inp, 'utf8'));
const res = clips.map((c, i) => {
  const y = BuckDSP.render(BuckDSP.decodeClip(c), P, texts[i]);
  const s = new Int16Array(y.length);
  for (let k = 0; k < y.length; k++) s[k] = Math.max(-32767, Math.min(32767, Math.round(y[k] * 32767)));
  return Buffer.from(s.buffer).toString('base64');
});
fs.writeFileSync(out, JSON.stringify(res));
