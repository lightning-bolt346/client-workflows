import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const out = process.argv[2]; const times = process.argv.slice(3).map(Number);
const serveUrl = await bundle({entryPoint: path.resolve('src/Root.tsx')});
const comp = await selectComposition({serveUrl, id: process.env.COMP||'Main'});
for (const t of times) await renderStill({serveUrl, composition: comp, frame: Math.round(t*30), output: `${out}/${String(t).padStart(5,'0')}.jpg`, imageFormat: 'jpeg', scale: 0.4});
