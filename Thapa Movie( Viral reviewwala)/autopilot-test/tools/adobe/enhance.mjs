// Adobe Podcast "Enhance Speech" without a model: drives the real Chrome app with its own saved Adobe login.
// The profile lives in autopilot-test/state/adobe-profile (never the user's everyday Chrome profile).
//
//   node enhance.mjs login                      opens Chrome on podcast.adobe.com; sign in once, then close the window
//   node enhance.mjs probe                      writes the page's buttons/inputs to state/adobe-probe.json (for selector fixes)
//   node enhance.mjs run <out_dir> <file>...    enhances each file, saves "<name>_adobe.<ext>" into out_dir
//
// Exit codes: 0 ok · 2 bad args · 3 not signed in (needs the user) · 4 Adobe page changed / timed out · 5 download failed
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..');
const PROFILE = path.join(ROOT, 'state', 'adobe-profile');
const URL = 'https://podcast.adobe.com/enhance';
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

async function open(headless = false) {
  fs.mkdirSync(PROFILE, { recursive: true });
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    channel: 'chrome', headless, acceptDownloads: true, viewport: { width: 1360, height: 900 },
    args: ['--disable-session-crashed-bubble', '--no-first-run'],
  });
  const page = ctx.pages()[0] || await ctx.newPage();
  page.setDefaultTimeout(60e3);
  return { ctx, page };
}

async function signedIn(page) {
  await page.goto(URL, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(6000);
  const signIn = page.getByRole('button', { name: /^sign in$/i }).or(page.getByRole('link', { name: /^sign in$/i }));
  if (await signIn.first().isVisible().catch(() => false)) return false;
  return /podcast\.adobe\.com/.test(page.url());
}

async function enhanceOne(page, file, outDir) {
  log('upload', path.basename(file));
  await page.goto(URL, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(4000);
  const input = page.locator('input[type=file]').first();
  await input.waitFor({ state: 'attached', timeout: 60e3 });
  await input.setInputFiles(file);
  // Processing can take minutes for long files: wait for a Download control to appear.
  const dl = page.getByRole('button', { name: /download/i }).or(page.getByText(/^download$/i)).first();
  await dl.waitFor({ state: 'visible', timeout: 45 * 60e3 });
  await page.waitForTimeout(3000);
  // Prefer the separate speech track (no background mixed back in), as the house style asks.
  const want = page.getByText(/separate speech track/i).first();
  const wait = page.waitForEvent('download', { timeout: 10 * 60e3 });
  if (await want.isVisible().catch(() => false)) await want.click();
  else { await dl.click(); await page.waitForTimeout(1500); if (await want.isVisible().catch(() => false)) await want.click(); }
  const d = await wait;
  const ext = path.extname(d.suggestedFilename()) || '.wav';
  const out = path.join(outDir, path.basename(file, path.extname(file)) + '_adobe' + ext);
  await d.saveAs(out);
  if (!fs.existsSync(out) || fs.statSync(out).size < 10_000) { const e = new Error('download empty'); e.code = 5; throw e; }
  log('saved', out, Math.round(fs.statSync(out).size / 1e6) + ' MB');
  return out;
}

const [mode, outDir, ...files] = process.argv.slice(2);
let ctx;
try {
  if (mode === 'login') {
    ({ ctx } = await open(false));
    const page = ctx.pages()[0];
    await page.goto(URL);
    log('Sign in to Adobe in this Chrome window, then close it.');
    await new Promise(r => ctx.on('close', r));
    process.exit(0);
  }
  if (mode === 'probe') {
    let page; ({ ctx, page } = await open(false));
    const ok = await signedIn(page);
    const items = await page.evaluate(() => [...document.querySelectorAll('button,a,[role=button],input')].slice(0, 200)
      .map(e => ({ tag: e.tagName, type: e.type || '', text: (e.innerText || e.getAttribute('aria-label') || '').trim().slice(0, 60) })).filter(x => x.text || x.tag === 'INPUT'));
    fs.writeFileSync(path.join(ROOT, 'state', 'adobe-probe.json'), JSON.stringify({ signedIn: ok, url: page.url(), items }, null, 1));
    log('signedIn', ok, 'items', items.length); await ctx.close(); process.exit(ok ? 0 : 3);
  }
  if (mode === 'run') {
    if (!outDir || !files.length) { console.error('usage: run <out_dir> <file>...'); process.exit(2); }
    fs.mkdirSync(outDir, { recursive: true });
    let page; ({ ctx, page } = await open(false));
    if (!(await signedIn(page))) { console.error('NOT_SIGNED_IN: run `node tools/adobe/enhance.mjs login` and sign in once.'); await ctx.close(); process.exit(3); }
    for (const f of files) await enhanceOne(page, path.resolve(f), path.resolve(outDir));
    await ctx.close(); process.exit(0);
  }
  console.error('modes: login | probe | run <out_dir> <file>...'); process.exit(2);
} catch (e) {
  console.error('ADOBE_FAIL', e.code || '', e.message);
  try { await ctx?.close(); } catch {}
  process.exit(e.code === 5 ? 5 : 4);
}
