// Read-only index of assets already on this Mac (manual pipeline library + past projects), so stages reuse instead of re-downloading.
import fs from 'node:fs';
import path from 'node:path';
import { CLIENT, LONGFORM, STATE, writeJSON } from './core.mjs';

const KIND = [[/trailers?\//i, 'trailer'], [/posters?\//i, 'poster'], [/cast\//i, 'cast'], [/music\//i, 'music'], [/sfx\//i, 'sfx'],
  [/leaks?\//i, 'light_leak'], [/logos?\//i, 'logo'], [/fonts?\//i, 'font'], [/brand\//i, 'brand'], [/comics?\//i, 'comic'], [/stills?\//i, 'still']];
const EXT = /\.(mp4|mov|mkv|webm|m4a|mp3|wav|aif|aiff|png|jpe?g|webp|svg|ttf|otf|gif)$/i;

function walk(dir, out, depth = 0) {
  if (depth > 7) return;
  let ents = []; try { ents = fs.readdirSync(dir, { withFileTypes: true }); } catch { return; }
  for (const e of ents) {
    if (e.name.startsWith('.') || e.name === 'node_modules' || e.name.startsWith('_tx') || e.name === 'autopilot-test') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (!/^(01_raw|06_renders|07_export|original|compressed|proxy|frames|_bundle|pieces|chunks)$/.test(e.name)) walk(p, out, depth + 1); }
    else if (EXT.test(e.name)) {
      let st; try { st = fs.statSync(p); } catch { continue; }   // skips broken symlinks
      const rel = path.relative(CLIENT, p);
      const kind = (KIND.find(([re]) => re.test(rel)) || [null, 'other'])[1];
      out.push({ path: p, rel, kind, name: e.name, mb: +(st.size / 1e6).toFixed(1) });
    }
  }
}

export function buildLibraryIndex() {
  const out = [];
  for (const d of [path.join(LONGFORM, '_library'), path.join(LONGFORM, 'projects'), path.join(CLIENT, 'movie and industry details and assets'),
    path.join(CLIENT, 'channel assets and info'), path.join(CLIENT, 'trailer_contact_sheets')]) walk(d, out);
  const idx = { built: new Date().toISOString(), note: 'READ-ONLY sources. Copy into the job folder; never edit or delete originals.', count: out.length, items: out };
  writeJSON(path.join(STATE, 'library_index.json'), idx);
  return idx;
}
