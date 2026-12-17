// Script stages (no LLM): intake, compress+verify, transcribe. All idempotent: rerunning skips finished work.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { ROOT, addEvent, jobDir, getJob, saveJob, freeGB, config } from './core.mjs';

const BIN = path.join(process.env.HOME, '.local/bin');
const VIDEO = /\.(mp4|mov|mkv|m4v|mxf|avi|mts)$/i;
const DOC = /\.(docx?|pdf|txt|md|rtf|odt)$/i;

export function run(cmd, args, { cwd, jobId, label, quiet = false, timeoutMs = 0 } = {}) {
  return new Promise((resolve, reject) => {
    const env = { ...process.env, PATH: `${BIN}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${process.env.PATH || ''}` };
    const ch = spawn(cmd, args, { cwd, env, stdio: ['ignore', 'pipe', 'pipe'] });
    let out = '', err = '', lastLog = 0;
    const onData = (d, isErr) => {
      const s = d.toString(); if (isErr) err = (err + s).slice(-30000); else out = (out + s).slice(-200000);
      if (!quiet && jobId && Date.now() - lastLog > 4000) {
        const line = s.split(/[\r\n]/).map(x => x.trim()).filter(Boolean).pop();
        if (line) { addEvent(jobId, { type: 'progress', label, text: line.slice(0, 200) }); lastLog = Date.now(); }
      }
    };
    ch.stdout.on('data', d => onData(d, false)); ch.stderr.on('data', d => onData(d, true));
    let timer = timeoutMs ? setTimeout(() => ch.kill('SIGKILL'), timeoutMs) : null;
    ch.on('error', e => { if (timer) clearTimeout(timer); reject(e); });
    ch.on('close', code => {
      if (timer) clearTimeout(timer);
      if (code === 0) resolve({ out, err });
      else reject(Object.assign(new Error(`${path.basename(cmd)} exited ${code}: ${(err || out).slice(-1500)}`), { out, err }));
    });
  });
}
const ff = p => path.join(BIN, p);

export async function probe(file) {
  const { out } = await run(ff('ffprobe'), ['-v', 'error', '-show_entries', 'format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames', '-of', 'json', file], { quiet: true });
  const j = JSON.parse(out); const v = (j.streams || []).find(s => s.codec_type === 'video') || {};
  const a = (j.streams || []).find(s => s.codec_type === 'audio');
  const [n, d] = (v.r_frame_rate || '30/1').split('/').map(Number);
  return { duration: +j.format?.duration || 0, bitrate: +j.format?.bit_rate || 0, codec: v.codec_name, width: v.width, height: v.height, fps: d ? n / d : 30, frames: +v.nb_frames || 0, hasAudio: !!a };
}

const natural = (a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: 'base' });
// Clip order: intro/hook first, then the 1 2 3 4 numbering in the names, outro/end last.
// If the names carry no numbers, use the Drive order recorded in .drive_manifest.tsv by the download agent.
function clipOrder(inbox) {
  const man = path.join(inbox, '.drive_manifest.tsv');
  const listed = fs.existsSync(man) ? fs.readFileSync(man, 'utf8').split('\n').map(l => l.split('\t')[0].trim()).filter(Boolean) : [];
  const rank = n => /^(intro|hook|cold ?open)/i.test(n) ? 0 : /^(outro|end)/i.test(n) ? 2 : 1;
  const num = n => { const m = path.parse(n).name.match(/\d+/); return m ? +m[0] : null; };
  return (a, b) => {
    if (rank(a) !== rank(b)) return rank(a) - rank(b);
    const na = num(a), nb = num(b);
    if (na !== null && nb !== null && na !== nb) return na - nb;
    const ia = listed.indexOf(a), ib = listed.indexOf(b);
    if (ia >= 0 && ib >= 0) return ia - ib;
    return natural(a, b);
  };
}

function gdriveId(u) { const m = u.match(/\/d\/([A-Za-z0-9_-]{20,})/) || u.match(/[?&]id=([A-Za-z0-9_-]{20,})/) || u.match(/folders\/([A-Za-z0-9_-]{20,})/); return m && m[1]; }

// ---------------------------------------------------------------- intake
export async function intake(job, ctx) {
  const J = jobDir(job.id);
  const c = config();
  if (freeGB() < c.minFreeGB) throw new Error(`Only ${freeGB().toFixed(0)} GB free (need ${c.minFreeGB}). Approve/clean an old job first.`);
  // 1. brief
  const briefTxt = path.join(J, '00_brief', 'brief.txt');
  if (!fs.existsSync(briefTxt)) {
    if (job.briefLink && /docs\.google\.com\/document/.test(job.briefLink)) {
      const id = gdriveId(job.briefLink);
      await run('/usr/bin/curl', ['-sSL', '-o', briefTxt, `https://docs.google.com/document/d/${id}/export?format=txt`], { quiet: true }).catch(() => {});
      const head = fs.existsSync(briefTxt) ? fs.readFileSync(briefTxt, 'utf8').slice(0, 600).toLowerCase() : '';
      if (!head || head.includes('<html')) {
        fs.rmSync(briefTxt, { force: true });
        addEvent(job.id, { type: 'note', text: 'Brief doc is not public; reading it through the Google Drive connector.' });
        const r = await ctx.agent({ role: 'doc', sessionKey: 'doc', label: 'Read brief doc',
          prompt: `Read the Google Doc ${job.briefLink} with the Google Drive connector tools (search with ToolSearch "read_file_content" if needed). Save its full plain text, unchanged, to 00_brief/brief.txt. Do not summarise. Reply DONE or the exact error.` });
        if (!fs.existsSync(briefTxt)) throw new Error('Could not read the brief doc: ' + (r.text || '').slice(0, 300));
      }
    } else if (job.briefLink && /drive\.google\.com/.test(job.briefLink)) {
      await run(path.join(BIN, 'uvx'), ['gdown@6.5.2', '--fuzzy', job.briefLink, '-O', path.join(J, '00_brief') + '/'], { jobId: job.id, label: 'brief' });
    }
    // uploaded brief docs (docx/pdf/txt) -> text
    for (const f of fs.readdirSync(path.join(J, '00_brief'))) {
      if (fs.existsSync(briefTxt)) break;
      const p = path.join(J, '00_brief', f);
      if (/\.(txt|md)$/i.test(f)) fs.copyFileSync(p, briefTxt);
      else if (/\.(docx?|rtf|odt)$/i.test(f)) await run('/usr/bin/textutil', ['-convert', 'txt', '-output', briefTxt, p], { quiet: true });
      else if (/\.pdf$/i.test(f)) await ctx.agent({ role: 'doc', sessionKey: 'doc', label: 'Read brief PDF', prompt: `Extract the full text of 00_brief/${f} (Read tool) and save it unchanged to 00_brief/brief.txt. Reply DONE.` });
    }
  }
  if (!fs.existsSync(briefTxt) && job.notes) fs.writeFileSync(briefTxt, `(No brief doc. User notes:)\n${job.notes}\n`);
  // 2. raw links
  const inbox = path.join(J, '00_inbox');
  for (const link of job.links || []) {
    const u = link.trim(); if (!u) continue;
    const marker = path.join(inbox, `.done_${Buffer.from(u).toString('base64url').slice(0, 60)}`);
    if (fs.existsSync(marker)) continue;
    if (u.startsWith('/') || u.startsWith('~')) {
      const p = u.replace(/^~/, process.env.HOME);
      if (!fs.existsSync(p)) throw new Error(`Local path not found: ${p}`);
      const items = fs.statSync(p).isDirectory() ? fs.readdirSync(p).filter(f => VIDEO.test(f)).map(f => path.join(p, f)) : [p];
      for (const it of items) { const dst = path.join(inbox, path.basename(it)); if (!fs.existsSync(dst)) fs.symlinkSync(it, dst); }
    } else if (/drive\.google\.com/.test(u)) {
      // Drive raws come down through the user's normal Chrome (Claude in Chrome), one file at a time: much faster than CLI tools.
      addEvent(job.id, { type: 'note', text: `Downloading from Google Drive in Chrome, one file at a time: ${u.slice(0, 80)}` });
      const have = fs.readdirSync(inbox).filter(f => VIDEO.test(f)).join(', ') || 'none';
      const r = await ctx.agent({ role: 'fetch', sessionKey: 'fetch', label: 'Drive download (Chrome)', extraArgs: ['--chrome'],
        prompt: `Stage: download raw videos from Google Drive using Claude in Chrome (the user's normal Chrome; if asked which browser, pick the macOS one). Open a NEW tab at ${u}.
STEP A - INVENTORY FIRST (before any download): switch Drive to list view, scroll to the bottom so every row loads, read all rows with get_page_text/read_page (one screenshot at scale 0.3 only to double-check the count). Write 00_inbox/.drive_manifest.tsv: one line per item, Drive's top-to-bottom order, "<exact name incl. extension><TAB><size in MB as shown><TAB>video|doc". Include docs (.docx/.pdf). Missing extension in Drive's display? Use the real one from the download.
STEP B - DOWNLOAD each manifest item, strictly ONE at a time, in this exact loop:
 1. Run: zsh ../../tools/wait_download.sh pre 00_inbox "<exact name>"   (Bash timeout 600000)
    SKIP = already have it, go to the next item. BUSY = run pre again (never click while BUSY). GO = continue.
 2. Click with the fixed script, never by hand: read ../../tools/drive_click.js once, replace __NAME__ with the exact name, run it with javascript_tool in your Drive tab. It selects the row, clicks Download and clicks "Download anyway" itself.
    CLICKED or CLICKED_ANYWAY = go to step 3. NO_ROW/NO_BUTTON = take ONE screenshot (scale 0.3), click by hand once (row, toolbar Download, then "Download anyway"), go to step 3.
 3. Run: zsh ../../tools/wait_download.sh wait 00_inbox "<exact name>" <MB from manifest>   (Bash timeout 600000)
    OK = next item. WAITING = run wait again. STALLED/SIZE_MISMATCH/NOT_STARTED = go back to step 1 for the same file (max 3 tries, then ap.mjs ask).
 Docs: same loop; afterwards move them into 00_brief.
TOKEN RULES: no screenshots while waiting; never use gdown, curl or CLI downloaders.
TABS: open exactly one tab for this job and close it with tabs_close_mcp when done. Waiting is done ONLY by the wait script (never a bare sleep command).
Reply with: manifest count, downloaded count, anything skipped.` });
      const man = path.join(inbox, '.drive_manifest.tsv');
      const rows = fs.existsSync(man) ? fs.readFileSync(man, 'utf8').split('\n').map(l => l.split('\t')).filter(r => r[0] && r[0].trim()) : [];
      const where = n => [path.join(inbox, n), path.join(J, '01_raw', n), path.join(J, '00_brief', n)].find(p => fs.existsSync(p));
      const missing = rows.length ? rows.filter(r => !where(r[0].trim())).map(r => r[0].trim()) : ['(no Drive inventory written)'];
      for (const r of rows) { const f = where(r[0].trim()), mb = parseFloat(r[1]); if (f && mb > 1 && ![1e6, 1048576].some(u => Math.abs(fs.statSync(f).size / u - mb) / mb <= 0.05) && !fs.lstatSync(f).isSymbolicLink()) missing.push(`${r[0].trim()} (size ${(fs.statSync(f).size / 1e6).toFixed(0)} MB, Drive says ${mb})`); }
      addEvent(job.id, { type: 'note', text: `Drive inventory: ${rows.length} items; missing or incomplete: ${missing.length ? missing.join(', ') : 'none'}` });
      if (!r.ok || missing.length) throw new Error('Drive download in Chrome incomplete. Missing: ' + missing.slice(0, 10).join(', ') + '. ' + (r.text || '').slice(0, 200));
    } else if (/^https?:\/\//.test(u)) {
      await run(path.join(BIN, 'yt-dlp'), ['-o', path.join(inbox, '%(title).80s.%(ext)s'), '--no-playlist', u], { jobId: job.id, label: 'download' });
    } else throw new Error(`Unrecognised raw link: ${u}`);
    fs.writeFileSync(marker, new Date().toISOString());
  }
  // gdown --folder makes a subfolder: flatten videos up into the inbox
  const flatten = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) { if (!e.name.startsWith(".")) flatten(p); } else if (d !== inbox && VIDEO.test(e.name)) fs.renameSync(p, path.join(inbox, e.name)); } };
  flatten(inbox);
  // stray docs in the inbox -> brief folder
  for (const f of fs.readdirSync(inbox)) if (DOC.test(f) && !f.startsWith('.')) fs.renameSync(path.join(inbox, f), path.join(J, '00_brief', f));
  for (const f of fs.readdirSync(inbox)) if (f.startsWith('_enc_')) fs.rmSync(path.join(inbox, f), { force: true }); // leftovers of an interrupted encode
  const vids = fs.readdirSync(inbox).filter(f => VIDEO.test(f) && !f.startsWith('.')).sort(clipOrder(inbox));
  const done = fs.readdirSync(path.join(J, '01_raw')).filter(f => VIDEO.test(f));
  if (!vids.length && !done.length) throw new Error('No raw video yet. Add Drive links or upload the raw files on the dashboard, then press Retry.');
  // clip order is fixed once assigned (a rerun after a crash must never renumber clips); new files are appended
  const j = getJob(job.id); const order = j.rawOrder || [];
  for (const v of vids) if (!order.includes(v)) order.push(v);
  j.rawOrder = order; saveJob(j);
  addEvent(job.id, { type: 'note', text: `Raw clips (${order.length}, in this order): ${order.join(', ')}${fs.existsSync(briefTxt) ? ' · brief found' : ' · NO brief'}` });
}

// ---------------------------------------------------------------- compress + verify (+ transcription in parallel)
function bitrateFor(h) { return h >= 2000 ? 36 : h >= 1400 ? 18 : h >= 1000 ? 10 : 6; }

async function ssimWindows(a, b, dur, jobId) {
  const scores = [];
  for (const f of [0.15, 0.5, 0.85]) {
    const t = Math.max(0, dur * f - 2.5).toFixed(2);
    const { err } = await run(ff('ffmpeg'), ['-nostdin', '-hide_banner', '-ss', t, '-t', '5', '-i', a, '-ss', t, '-t', '5', '-i', b, '-lavfi',
      '[0:v]scale=1920:-2:flags=bicubic,format=yuv420p[x];[1:v]scale=1920:-2:flags=bicubic,format=yuv420p[y];[x][y]ssim', '-f', 'null', '-'], { quiet: true });
    const m = err.match(/All:([0-9.]+)/); if (m) scores.push(+m[1]);
  }
  return scores.length ? Math.min(...scores) : 0;
}

// Pre-encode one raw right after it lands (runs while the next Drive file downloads). compress() reuses the result and still verifies it.
export async function preEncode(srcAbs) {
  const dir = path.join(path.dirname(srcAbs), '.pre'); fs.mkdirSync(dir, { recursive: true });
  const name = path.basename(srcAbs), out = path.join(dir, name + '.mp4'), ok = out + '.ok';
  if (fs.existsSync(ok)) return;
  const info = await probe(srcAbs); if (!info.duration) return;
  const srcMbps = (info.bitrate || 0) / 1e6;
  if ((info.codec === 'hevc' && srcMbps <= bitrateFor(info.height || 1080) + 8) || (srcMbps && srcMbps <= 8)) return; // compress() will just copy it
  const target = Math.max(4, Math.round(Math.min(bitrateFor(info.height || 1080), srcMbps ? srcMbps * 0.55 : 99)));
  await run(ff('ffmpeg'), ['-nostdin', '-y', '-hide_banner', '-loglevel', 'error', '-i', srcAbs, '-map', '0:v:0', '-map', '0:a?', '-c:v', 'hevc_videotoolbox',
    '-profile:v', 'main10', '-pix_fmt', 'p010le', '-b:v', `${target}M`, '-maxrate', `${Math.round(target * 1.33)}M`, '-bufsize', `${target * 2}M`, '-tag:v', 'hvc1',
    '-c:a', 'copy', '-movflags', '+faststart', out], { quiet: true });
  fs.writeFileSync(ok, JSON.stringify({ target, at: new Date().toISOString() }));
}

export async function compress(job, ctx) {
  const J = jobDir(job.id); const inbox = path.join(J, '00_inbox');
  const order = getJob(job.id).rawOrder || [];
  const report = []; let saved = 0;
  for (let i = 0; i < order.length; i++) {
    const src = path.join(inbox, order[i]);
    const key = String(i + 1).padStart(2, '0');
    const dst = path.join(J, '01_raw', `${key}.mp4`);
    if (fs.existsSync(dst)) { report.push({ key, src: order[i], skipped: true }); ctx.queueTranscribe(); continue; }
    if (!fs.existsSync(src)) throw new Error(`Raw clip ${order[i]} disappeared from the inbox before it was compressed`);
    const isLink = fs.lstatSync(src).isSymbolicLink();
    const info = await probe(src);
    if (!info.duration) throw new Error(`${order[i]} is not a readable video`);
    // target: ~half the camera bitrate (74 Mbps 4K -> 36), capped by resolution; never re-encode files that are already small
    const srcMbps = (info.bitrate || 0) / 1e6;
    const target = Math.max(4, Math.round(Math.min(bitrateFor(info.height || 1080), srcMbps ? srcMbps * 0.55 : 99)));
    const tmp = path.join(inbox, `_enc_${key}.mp4`); // outside 01_raw so the parallel transcriber never sees half-written files
    let ssim = 1, mode = 'encode';
    if ((info.codec === 'hevc' && srcMbps <= bitrateFor(info.height || 1080) + 8) || (srcMbps && srcMbps <= 8)) {
      mode = 'copy';
      if (isLink) fs.symlinkSync(fs.realpathSync(src), dst); else fs.renameSync(src, dst);
    } else {
      const pre = path.join(inbox, '.pre', order[i] + '.mp4');
      // a background pre-encode of this file may still be running: wait for it instead of encoding twice
      for (let w = 0; w < 360 && fs.existsSync(pre) && !fs.existsSync(pre + '.ok'); w++) await new Promise(r => setTimeout(r, 10e3));
      if (fs.existsSync(pre) && !fs.existsSync(pre + '.ok')) fs.rmSync(pre, { force: true });
      if (fs.existsSync(pre + '.ok') && !fs.existsSync(tmp)) { fs.renameSync(pre, tmp); fs.rmSync(pre + '.ok', { force: true }); addEvent(job.id, { type: 'note', text: `Using the copy of ${order[i]} compressed during download; verifying it` }); }
      else addEvent(job.id, { type: 'note', text: `Compressing ${order[i]} (${(info.bitrate / 1e6).toFixed(0)} Mbps ${info.codec} ${info.height}p -> HEVC ${target} Mbps)` });
      if (!fs.existsSync(tmp)) await run(ff('ffmpeg'), ['-nostdin', '-y', '-hide_banner', '-loglevel', 'error', '-stats', '-i', src, '-map', '0:v:0', '-map', '0:a?', '-c:v', 'hevc_videotoolbox',
        '-profile:v', 'main10', '-pix_fmt', 'p010le', '-b:v', `${target}M`, '-maxrate', `${Math.round(target * 1.33)}M`, '-bufsize', `${target * 2}M`, '-tag:v', 'hvc1',
        '-c:a', 'copy', '-movflags', '+faststart', tmp], { jobId: job.id, label: `compress ${key}` });
      const o = await probe(tmp);
      if (Math.abs(o.duration - info.duration) > 0.15) throw new Error(`Verify failed for ${order[i]}: duration ${o.duration} vs ${info.duration}`);
      if (info.frames && o.frames && Math.abs(o.frames - info.frames) > 1) throw new Error(`Verify failed for ${order[i]}: frames ${o.frames} vs ${info.frames}`);
      if (info.hasAudio && !o.hasAudio) throw new Error(`Verify failed for ${order[i]}: audio missing`);
      ssim = await ssimWindows(src, tmp, info.duration, job.id);
      if (ssim < 0.985) throw new Error(`Verify failed for ${order[i]}: SSIM ${ssim.toFixed(4)} < 0.985 (kept the original)`);
      const before = fs.statSync(src).size, after = fs.statSync(tmp).size;
      if (after >= before * 0.95) {           // no real saving: keep the original instead
        fs.rmSync(tmp); mode = 'copy'; ssim = 1;
        if (isLink) fs.symlinkSync(fs.realpathSync(src), dst); else fs.renameSync(src, dst);
      } else {
        fs.renameSync(tmp, dst); saved += before - after;
        if (!isLink) fs.rmSync(src); // only our own downloaded/uploaded copy; local source folders are never touched
      }
    }
    const r = { key, src: order[i], mode, ssim: +ssim.toFixed(4), duration: +info.duration.toFixed(2), sourceMB: Math.round((info.bitrate * info.duration) / 8e6), outMB: Math.round(fs.statSync(dst).size / 1e6) };
    report.push(r);
    addEvent(job.id, { type: 'note', text: `✓ ${key} ${mode === 'copy' ? 'already compact, kept as is' : `verified SSIM ${r.ssim}, ${r.sourceMB} MB -> ${r.outMB} MB`}` });
    ctx.queueTranscribe(); // start whisper on finished clips while the next one encodes
  }
  fs.writeFileSync(path.join(J, '02_research', 'compress_report.json'), JSON.stringify(report, null, 1));
  if (saved > 0) addEvent(job.id, { type: 'note', text: `Storage saved: ${(saved / 1e9).toFixed(1)} GB` });
}

export async function transcribe(job) {
  const J = jobDir(job.id);
  await run(path.join(BIN, 'uv'), ['run', '--no-project', '-q', '--with', 'numpy', 'python', path.join(ROOT, 'engine/scripts/lf.py'), 'ingest', J],
    { jobId: job.id, label: 'transcribe', cwd: J });
  // sanity: last word near clip end, no big holes
  const issues = [];
  for (const f of fs.readdirSync(path.join(J, '02_research')).filter(f => f.endsWith('.words.json'))) {
    const w = JSON.parse(fs.readFileSync(path.join(J, '02_research', f), 'utf8'));
    if (!w.length) { issues.push(`${f}: no words`); continue; }
    for (let i = 1; i < w.length; i++) if (w[i].s - w[i - 1].e > 4) issues.push(`${f}: ${(w[i].s - w[i - 1].e).toFixed(1)} s gap at ${w[i - 1].e}s`);
  }
  if (issues.length) addEvent(job.id, { type: 'note', text: 'Transcript gaps to check (may be real pauses): ' + issues.slice(0, 8).join('; ') });
}
