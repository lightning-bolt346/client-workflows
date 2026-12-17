import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill} from '@remotion/renderer';
import path from 'path';
const root = process.argv[2]; const out = process.argv[3]; const times = process.argv.slice(4).map(Number);
const serveUrl = await bundle({entryPoint: path.join(root, 'src/Root.tsx')});
const comp = await selectComposition({serveUrl, id: 'Main'});
for (const t of times) {
  await renderStill({serveUrl, composition: comp, frame: Math.round(t * 30), output: `${out}/f_${String(t).padStart(6,'0')}.jpg`, imageFormat: 'jpeg', scale: 0.5});
  console.log('ok', t);
}
