// Shared state helpers for the Thapa Autopilot (web + worker). No dependencies.
// Storage model: one folder per job. job.json = state (written atomically), events.jsonl = append-only log/chat,
// commands/*.json = requests from the dashboard to the worker (the worker deletes them after handling).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const JOBS = path.join(ROOT, 'jobs');
export const STATE = path.join(ROOT, 'state');
export const LOGS = path.join(ROOT, 'logs');
export const CLIENT = path.resolve(ROOT, '..');                 // "Thapa Movie( Viral reviewwala)" (read-only for us)
export const LONGFORM = path.join(CLIENT, 'Long form');          // manual pipeline (read-only for us)
for (const d of [JOBS, STATE, LOGS]) fs.mkdirSync(d, { recursive: true });

export const STAGES = [
  { id: 'intake',     label: 'Download & sort',        kind: 'script' },
  { id: 'compress',   label: 'Compress + verify',      kind: 'script' },
  { id: 'transcribe', label: 'Transcribe',             kind: 'script' },
  { id: 'acut',       label: 'A-cut + word check',     kind: 'agent', role: 'acut' },
  { id: 'acut_review',label: 'Your A-cut approval',    kind: 'gate' },
  { id: 'voice',      label: 'Adobe voice clean',      kind: 'agent', role: 'voice' },
  { id: 'direction',  label: 'Creative direction',     kind: 'agent', role: 'direction' },
  { id: 'assets',     label: 'Assets, music, SFX',     kind: 'agent', role: 'assets' },
  { id: 'build',      label: 'Edit build + checks',    kind: 'agent', role: 'build' },
  { id: 'render',     label: 'Render + loudness',      kind: 'agent', role: 'render' },
  { id: 'deliver',    label: 'Upload to Frame.io',     kind: 'agent', role: 'upload' },
  { id: 'review',     label: 'Your review',            kind: 'gate' },
  { id: 'wrapup',     label: 'Cleanup + learnings',    kind: 'agent', role: 'learn' },
];
export const STAGE_IDS = STAGES.map(s => s.id);

const DEFAULT_CONFIG = {
  // Model routing (user rule): Opus only at low; Sonnet medium/high; Haiku only for worker chores.
  roles: {
    acut:      { model: 'claude-sonnet-5-5', effort: 'medium' },
    voice:     { model: 'claude-sonnet-5-5', effort: 'medium' },
    direction: { model: 'claude-opus-5-5',   effort: 'low' },
    assets:    { model: 'claude-sonnet-5-5', effort: 'medium' },
    build:     { model: 'claude-sonnet-5-5', effort: 'high' },
    render:    { model: 'claude-haiku-5-5',  effort: 'low' },
    upload:    { model: 'claude-haiku-5-5',  effort: 'low' },
    learn:     { model: 'claude-sonnet-5-5', effort: 'medium' },
    chat:      { model: 'claude-sonnet-5-5', effort: 'medium' },
    fix:       { model: 'claude-sonnet-5-5', effort: 'medium' },
    doc:       { model: 'claude-haiku-5-5',  effort: 'low' },
  },
  frameio: { account_id: 'b50be40d-2a1d-425a-b519-69e70246825f', project_id: 'b1016928-46a8-4c4a-8202-31a1a12c73e4', folder_id: '602a3699-d9e7-4fc6-81ef-7f49640d0627' },
  minFreeGB: 25,
  retries: 2,
  ntfyTopic: '',          // optional phone push (ntfy.sh); empty = off
  port: 4317,
};
export function config() {
  const p = path.join(STATE, 'config.json');
  let c = {};
  try { c = JSON.parse(fs.readFileSync(p, 'utf8')); } catch { writeJSON(p, DEFAULT_CONFIG); }
  return { ...DEFAULT_CONFIG, ...c, roles: { ...DEFAULT_CONFIG.roles, ...(c.roles || {}) }, frameio: { ...DEFAULT_CONFIG.frameio, ...(c.frameio || {}) } };
}
export function saveConfig(c) { writeJSON(path.join(STATE, 'config.json'), c); }

export function writeJSON(p, obj) {
  const tmp = `${p}.${process.pid}.${Date.now()}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 1));
  fs.renameSync(tmp, p);
}
export function readJSON(p, dflt = null) { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch { return dflt; } }

export const jobDir = id => path.join(JOBS, id);
export function safeId(id) { if (!/^[a-z0-9][a-z0-9_-]{2,80}$/i.test(id || '')) throw new Error('bad job id'); return id; }

export function listJobs() {
  return fs.readdirSync(JOBS).filter(n => !n.startsWith('.') && fs.existsSync(path.join(JOBS, n, 'job.json')))
    .map(n => readJSON(path.join(JOBS, n, 'job.json'))).filter(Boolean)
    .sort((a, b) => (b.created || '').localeCompare(a.created || ''));
}
export const getJob = id => readJSON(path.join(jobDir(safeId(id)), 'job.json'));
export function saveJob(job) { job.updated = new Date().toISOString(); writeJSON(path.join(jobDir(job.id), 'job.json'), job); }

export function slugify(s) { return (s || 'video').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'video'; }

const PROJECT_DIRS = ['00_inbox', '00_brief', '01_raw', '02_research', '03_assets/trailers', '03_assets/posters', '03_assets/cast', '03_assets/gfx_public',
  '03_assets/user', '04_audio/music', '04_audio/sfx', '04_audio/voice', '05_edit', '06_renders', '07_export', 'commands', 'agent'];

export function createJob({ title, links = [], briefLink = '', notes = '', type = '' }) {
  const id = `${new Date().toISOString().slice(0, 10)}_${slugify(title)}_${crypto.randomBytes(2).toString('hex')}`;
  const d = jobDir(id);
  for (const s of PROJECT_DIRS) fs.mkdirSync(path.join(d, s), { recursive: true });
  const job = {
    id, title: title || 'Untitled video', type, notes, links, briefLink,
    created: new Date().toISOString(), status: 'queued', current: 'intake', paused: false,
    stages: Object.fromEntries(STAGES.map(s => [s.id, { status: 'pending', attempts: 0 }])),
    sessions: {}, frameio: [], usage: {}, modelOverrides: {}, revisions: [],
  };
  saveJob(job);
  addEvent(id, { type: 'system', text: `Job created: ${job.title}` });
  return job;
}

export function addEvent(id, ev) {
  const line = JSON.stringify({ t: new Date().toISOString(), ...ev }) + '\n';
  fs.appendFileSync(path.join(jobDir(id), 'events.jsonl'), line);
}
export function readEvents(id, fromByte = 0) {
  const p = path.join(jobDir(id), 'events.jsonl');
  let size = 0; try { size = fs.statSync(p).size; } catch { return { events: [], next: 0 }; }
  if (fromByte >= size) return { events: [], next: size };
  const fd = fs.openSync(p, 'r'); const len = size - fromByte; const buf = Buffer.alloc(len);
  fs.readSync(fd, buf, 0, len, fromByte); fs.closeSync(fd);
  const text = buf.toString('utf8'); const lastNl = text.lastIndexOf('\n');
  const usable = lastNl >= 0 ? text.slice(0, lastNl + 1) : '';
  const events = usable.split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  return { events, next: fromByte + Buffer.byteLength(usable) };
}

export function pushCommand(id, cmd) {
  const d = path.join(jobDir(safeId(id)), 'commands');
  fs.mkdirSync(d, { recursive: true });
  writeJSON(path.join(d, `${Date.now()}_${crypto.randomBytes(3).toString('hex')}.json`), { ...cmd, at: new Date().toISOString() });
}
export function takeCommands(id) {
  const d = path.join(jobDir(id), 'commands');
  let files = []; try { files = fs.readdirSync(d).filter(f => f.endsWith('.json')).sort(); } catch { return []; }
  const out = [];
  for (const f of files) { const c = readJSON(path.join(d, f)); fs.rmSync(path.join(d, f), { force: true }); if (c) out.push(c); }
  return out;
}

export function freeGB(p = ROOT) { try { const s = fs.statfsSync(p); return (s.bavail * s.bsize) / 1e9; } catch { return -1; } }

export function heartbeat(name, extra = {}) { writeJSON(path.join(STATE, `${name}.heartbeat.json`), { at: new Date().toISOString(), pid: process.pid, ...extra }); }

export async function notify(title, body = '', url = '') {
  const c = config();
  if (!c.ntfyTopic) return;
  try {
    await fetch(`https://ntfy.sh/${encodeURIComponent(c.ntfyTopic)}`, { method: 'POST', body: body || title, headers: { Title: title.slice(0, 120), ...(url ? { Click: url } : {}) } });
  } catch { /* phone push is best effort */ }
}

// Exact, file-based status line for the dashboard (no guessing, no model). Shown under the job title.
export function liveStatus(job) {
  try {
    const J = jobDir(job.id), inbox = path.join(J, '00_inbox'), raw = path.join(J, '01_raw');
    const vid = f => /\.(mp4|mov|mkv|m4v)$/i.test(f) && !f.startsWith('.');
    const ls = d => (fs.existsSync(d) ? fs.readdirSync(d) : []);
    const agentAlive = ls(path.join(ROOT, 'state', 'agents')).some(f => { try { return fs.readFileSync(path.join(ROOT, 'state', 'agents', f), 'utf8').trim() === job.id && (process.kill(parseInt(f), 0), true); } catch { return false; } });
    const parts = [];
    if (job.current === 'intake') {
      const man = path.join(inbox, '.drive_manifest.tsv');
      const rows = fs.existsSync(man) ? fs.readFileSync(man, 'utf8').split('\n').map(l => l.split('\t')).filter(r => r[2] === 'video') : [];
      const have = ls(inbox).filter(vid).length + ls(raw).filter(vid).length;
      if (!rows.length) parts.push(agentAlive ? 'Listing the Drive folder' : 'Waiting to list the Drive folder');
      else {
        const dl = path.join(process.env.HOME, 'Downloads');
        const part = ls(dl).find(f => f.endsWith('.crdownload'));
        const next = rows.map(r => r[0]).find(n => !fs.existsSync(path.join(inbox, n)) && !fs.existsSync(path.join(raw, n)));
        parts.push(`Raw videos in: ${Math.min(have, rows.length)} of ${rows.length}`);
        if (part) parts.push(`downloading ${next || 'next file'}: ${(fs.statSync(path.join(dl, part)).size / 1e6).toFixed(0)} MB so far`);
        else if (next) parts.push(agentAlive ? `starting ${next}` : `next: ${next}`);
      }
      const pre = ls(path.join(inbox, '.pre')).filter(f => f.endsWith('.ok')).length;
      if (pre) parts.push(`${pre} already compressed`);
    } else if (job.current === 'compress') {
      parts.push(`Compressed and verified: ${ls(raw).filter(vid).length} of ${(job.rawOrder || []).length}`);
    }
    const stIdle = job.stages?.[job.current]?.status === 'running' && !agentAlive && ['agent'].includes(STAGES.find(s => s.id === job.current)?.kind);
    if (stIdle) parts.push('agent not running (restarting)');
    return parts.join(' · ') || null;
  } catch { return null; }
}
