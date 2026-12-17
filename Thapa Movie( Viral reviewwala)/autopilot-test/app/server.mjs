// Thapa Autopilot dashboard server. No dependencies. Localhost = no password; anything else (Cloudflare tunnel) = password.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFile } from 'node:child_process';
import { ROOT, STATE, STAGES, listJobs, getJob, saveJob, createJob, readEvents, pushCommand, jobDir, safeId, freeGB, config, saveConfig, readJSON, writeJSON, heartbeat, liveStatus } from '../lib/core.mjs';

const PORT = config().port;
const STATIC = path.join(ROOT, 'app', 'public');

// ------------------------------------------------------------ secrets / auth
const SECRETS = path.join(STATE, 'secrets.json');
function secrets() {
  let s = readJSON(SECRETS);
  if (!s) {
    const pw = crypto.randomBytes(9).toString('base64url');
    const salt = crypto.randomBytes(16).toString('hex');
    s = { salt, hash: crypto.scryptSync(pw, salt, 32).toString('hex'), cookieKey: crypto.randomBytes(32).toString('hex') };
    writeJSON(SECRETS, s); fs.chmodSync(SECRETS, 0o600);
    const acc = path.join(ROOT, 'ACCESS.txt');
    fs.writeFileSync(acc, `Thapa Autopilot remote password (only needed from your phone / outside this Mac):\n${pw}\n\nChange it: delete state/secrets.json and this file, then restart the web service; a new password is written here.\n`);
    fs.chmodSync(acc, 0o600);
  }
  return s;
}
const SEC = secrets();
const sign = v => crypto.createHmac('sha256', SEC.cookieKey).update(v).digest('base64url');
function isLocal(req) {
  const ra = req.socket.remoteAddress || '';
  const loop = ra === '127.0.0.1' || ra === '::1' || ra === '::ffff:127.0.0.1';
  const host = (req.headers.host || '').split(':')[0];
  return loop && !req.headers['cf-connecting-ip'] && !req.headers['x-forwarded-for'] && !req.headers['cf-ray'] && ['127.0.0.1', 'localhost', '[::1]'].includes(host);
}
function authed(req) {
  if (isLocal(req)) return true;
  const m = (req.headers.cookie || '').match(/(?:^|;\s*)ap_s=([^;]+)/); if (!m) return false;
  const [exp, sig] = decodeURIComponent(m[1]).split('.');
  return sig && sign(exp) === sig && +exp > Date.now();
}
const attempts = new Map();
function clientIp(req) { return req.headers['cf-connecting-ip'] || req.socket.remoteAddress; }

// ------------------------------------------------------------ helpers
const send = (res, code, body, type = 'application/json') => {
  res.writeHead(code, { 'content-type': type, 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer' });
  res.end(typeof body === 'string' || Buffer.isBuffer(body) ? body : JSON.stringify(body));
};
const readBody = (req, max = 1e6) => new Promise((resolve, reject) => {
  let b = ''; req.on('data', d => { b += d; if (b.length > max) { reject(new Error('too big')); req.destroy(); } });
  req.on('end', () => { try { resolve(b ? JSON.parse(b) : {}); } catch { reject(new Error('bad json')); } });
});
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.mp4': 'video/mp4', '.mov': 'video/quicktime', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.m4a': 'audio/mp4', '.md': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.json': 'application/json', '.csv': 'text/plain; charset=utf-8', '.webmanifest': 'application/manifest+json' };

function serveFile(req, res, abs) {
  let st; try { st = fs.statSync(abs); } catch { return send(res, 404, { error: 'not found' }); }
  const type = MIME[path.extname(abs).toLowerCase()] || 'application/octet-stream';
  const range = req.headers.range && req.headers.range.match(/bytes=(\d*)-(\d*)/);
  const base = { 'content-type': type, 'accept-ranges': 'bytes', 'cache-control': 'private, max-age=60', 'x-content-type-options': 'nosniff' };
  if (range) {
    let start = range[1] ? +range[1] : st.size - +range[2]; let end = range[1] && range[2] ? +range[2] : st.size - 1;
    if (!range[1]) end = st.size - 1;
    if (start >= st.size || start < 0) { res.writeHead(416, { 'content-range': `bytes */${st.size}` }); return res.end(); }
    end = Math.min(end, st.size - 1);
    res.writeHead(206, { ...base, 'content-range': `bytes ${start}-${end}/${st.size}`, 'content-length': end - start + 1 });
    fs.createReadStream(abs, { start, end }).pipe(res);
  } else { res.writeHead(200, { ...base, 'content-length': st.size }); fs.createReadStream(abs).pipe(res); }
}
function inside(base, rel) { const abs = path.resolve(base, rel || ''); if (abs !== base && !abs.startsWith(base + path.sep)) throw new Error('path outside job'); return abs; }

// ------------------------------------------------------------ health (cached)
let healthCache = { at: 0, data: null };
const sh = (cmd, args) => new Promise(r => execFile(cmd, args, { timeout: 15000 }, (e, out) => r(e ? '' : String(out))));
async function health() {
  if (Date.now() - healthCache.at < 60e3 && healthCache.data) return healthCache.data;
  const hb = readJSON(path.join(STATE, 'worker.heartbeat.json'));
  const pm = await sh('/usr/bin/pmset', ['-g']);
  const auth = await sh(path.join(process.env.HOME, '.local/bin/claude'), ['auth', 'status']);
  const tunnel = readJSON(path.join(STATE, 'tunnel.json'));
  const num = k => { const m = pm.match(new RegExp(`\\n\\s*${k}\\s+(\\d+)`)); return m ? +m[1] : null; };
  const data = {
    disk_free_gb: +freeGB().toFixed(1),
    worker_alive: !!hb && Date.now() - Date.parse(hb.at) < 30e3, worker_busy_with: hb?.pipelineJob || null,
    claude_logged_in: /"loggedIn":\s*true/.test(auth),
    tunnel_url: tunnel?.url || null, tunnel_seen: tunnel?.at || null,
    mac_sleep_minutes: num('sleep'), restart_after_power_loss: num('autorestart') === 1,
    ffmpeg: fs.existsSync(path.join(process.env.HOME, '.local/bin/ffmpeg')), whisper: fs.existsSync(path.join(process.env.HOME, '.local/bin/mlx_whisper')),
    library_items: readJSON(path.join(STATE, 'library_index.json'))?.count || 0,
  };
  const warn = [];
  if (!data.worker_alive) warn.push('Worker is not running');
  if (!data.claude_logged_in) warn.push('Claude Code is not logged in');
  if (data.disk_free_gb < config().minFreeGB) warn.push(`Low disk: ${data.disk_free_gb} GB`);
  if (data.mac_sleep_minutes !== 0) warn.push('Mac can sleep (fix before travelling)');
  if (!data.restart_after_power_loss) warn.push('Mac will not restart after a power cut (fix before travelling)');
  if (!data.tunnel_url) warn.push('No remote link yet');
  data.warnings = warn; data.ok = warn.length === 0;
  healthCache = { at: Date.now(), data };
  return data;
}

// ------------------------------------------------------------ routes
const CMD_TYPES = new Set(['pause', 'resume', 'start', 'retry', 'rerun_from', 'skip', 'approve_acut', 'approve_final', 'request_changes', 'answer', 'chat', 'cancel', 'set_models', 'add_links', 'stop_after']);
const STAGE_SET = new Set(STAGES.map(s => s.id));

function ensureOps() {
  const p = path.join(jobDir('ops'), 'job.json');
  if (fs.existsSync(p)) return;
  fs.mkdirSync(path.join(jobDir('ops'), 'commands'), { recursive: true });
  writeJSON(p, { id: 'ops', kind: 'ops', title: 'Ops console', created: '0000', status: 'idle', current: 'none', paused: false, stages: {}, sessions: {}, usage: {}, frameio: [] });
}
ensureOps();

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://x');
    const p = url.pathname;
    // public: login page assets + login API
    if (p === '/api/login' && req.method === 'POST') {
      const ip = clientIp(req); const a = attempts.get(ip) || { n: 0, t: Date.now() };
      if (Date.now() - a.t > 15 * 60e3) { a.n = 0; a.t = Date.now(); }
      if (a.n >= 10) return send(res, 429, { error: 'Too many attempts. Try again in 15 minutes.' });
      const { password } = await readBody(req);
      const ok = typeof password === 'string' && crypto.timingSafeEqual(crypto.scryptSync(password, SEC.salt, 32), Buffer.from(SEC.hash, 'hex'));
      if (!ok) { a.n++; attempts.set(ip, a); return send(res, 401, { error: 'Wrong password' }); }
      attempts.delete(ip);
      const exp = String(Date.now() + 30 * 864e5);
      res.setHeader('set-cookie', `ap_s=${encodeURIComponent(exp + '.' + sign(exp))}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${30 * 86400}${isLocal(req) ? '' : '; Secure'}`);
      return send(res, 200, { ok: true });
    }
    if (!authed(req)) {
      if (p.startsWith('/api/')) return send(res, 401, { error: 'login required' });
      return serveFile(req, res, path.join(STATIC, p === '/manifest.webmanifest' ? 'manifest.webmanifest' : 'login.html'));
    }
    if (req.method === 'POST' && req.headers['x-ap'] !== '1') return send(res, 403, { error: 'missing header' }); // CSRF guard

    if (p === '/' || p === '/index.html') return serveFile(req, res, path.join(STATIC, 'index.html'));
    if (/^\/(app\.js|app\.css|manifest\.webmanifest|icon\.svg)$/.test(p)) return serveFile(req, res, path.join(STATIC, p.slice(1)));
    if (p === '/api/logout') { res.setHeader('set-cookie', 'ap_s=; Path=/; Max-Age=0'); return send(res, 200, { ok: true }); }

    if (p === '/api/state') {
      const jobs = listJobs().map(j => ({ id: j.id, kind: j.kind, title: j.title, status: j.status, current: j.current, paused: j.paused, created: j.created, updated: j.updated,
        question: j.question || null, error: j.error || null, live: liveStatus(j), frameio: (j.frameio || []).slice(-1)[0] || null,
        cost: Object.values(j.usage || {}).reduce((s, u) => s + (u.cost || 0), 0) }));
      const uiVersion = ['app.js', 'app.css', 'index.html'].map(f => { try { return fs.statSync(path.join(STATIC, f)).mtimeMs; } catch { return 0; } }).join('-');
      return send(res, 200, { uiVersion, jobs, stages: STAGES, health: await health(), local: isLocal(req), roles: config().roles, ntfyTopic: config().ntfyTopic });
    }
    if (p === '/api/health') { healthCache.at = 0; return send(res, 200, await health()); }
    if (p === '/api/config/models' && req.method === 'POST') {
      const { roles } = await readBody(req); const c = config();
      for (const [k, v] of Object.entries(roles || {})) {
        if (!c.roles[k] || !/^claude-(opus|sonnet|haiku)-[\w-]+$/.test(v.model || '') || !['low', 'medium', 'high'].includes(v.effort)) continue;
        c.roles[k] = { model: v.model, effort: /opus/.test(v.model) ? 'low' : v.effort };
      }
      saveConfig(c); return send(res, 200, { ok: true, roles: c.roles });
    }
    if (p === '/api/jobs' && req.method === 'POST') {
      const b = await readBody(req);
      const links = String(b.links || '').split(/\s+/).map(s => s.trim()).filter(Boolean).slice(0, 50);
      const job = createJob({ title: String(b.title || '').slice(0, 120), links, briefLink: String(b.briefLink || '').trim().slice(0, 500), notes: String(b.notes || '').slice(0, 20000), type: String(b.type || '').slice(0, 40) });
      job.autoApprove = !!b.autoApprove;
      job.paused = true; job.status = 'draft'; saveJob(job);   // starts when the dashboard sends "start" (after uploads finish)
      if (b.notes) fs.writeFileSync(path.join(jobDir(job.id), 'user_notes.md'), `## Brief notes from the user\n${b.notes}\n`);
      if (b.assetLinks) fs.writeFileSync(path.join(jobDir(job.id), '03_assets', 'user', 'LINKS.txt'), String(b.assetLinks).slice(0, 20000));
      return send(res, 200, { id: job.id });
    }
    const m = p.match(/^\/api\/jobs\/([A-Za-z0-9_-]+)(\/[a-z_]+)?$/);
    if (m) {
      const id = safeId(m[1]); const sub = m[2] || '';
      const job = getJob(id); if (!job) return send(res, 404, { error: 'no job' });
      const J = jobDir(id);
      if (!sub) {
        const exports = fs.existsSync(path.join(J, '07_export')) ? fs.readdirSync(path.join(J, '07_export')).filter(f => /\.(mp4|mov)$/i.test(f)).map(f => ({ path: `07_export/${f}`, label: f })) : [];
        const acut = fs.existsSync(path.join(J, '06_renders/acut_preview.mp4')) ? [{ path: '06_renders/acut_preview.mp4', label: 'A-cut preview' }] : [];
        const userFiles = fs.existsSync(path.join(J, '03_assets/user')) ? fs.readdirSync(path.join(J, '03_assets/user')).filter(f => !f.startsWith('.')) : [];
        return send(res, 200, { ...job, live: liveStatus(job), files: [...acut, ...(job.files || []), ...exports].filter((f, i, a) => a.findIndex(x => x.path === f.path) === i), userFiles });
      }
      if (sub === '/events') { const from = +url.searchParams.get('from') || 0; return send(res, 200, readEvents(id, from)); }
      if (sub === '/file') return serveFile(req, res, inside(J, url.searchParams.get('path')));
      if (sub === '/cmd' && req.method === 'POST') {
        const b = await readBody(req, 50000);
        if (!CMD_TYPES.has(b.type)) return send(res, 400, { error: 'bad command' });
        if (b.stage && !STAGE_SET.has(b.stage)) return send(res, 400, { error: 'bad stage' });
        const cmd = { type: b.type === 'start' ? 'resume' : b.type, stage: b.stage, text: typeof b.text === 'string' ? b.text.slice(0, 20000) : undefined };
        if (b.type === 'add_links') cmd.links = String(b.text || '').split(/\s+/).filter(Boolean).slice(0, 50);
        if (b.type === 'set_models') cmd.overrides = b.overrides || {};
        if (b.type === 'start') { const j = getJob(id); j.status = 'queued'; saveJob(j); }
        pushCommand(id, cmd);
        return send(res, 200, { ok: true });
      }
      if (sub === '/upload' && req.method === 'PUT') {
        const target = { raw: '00_inbox', asset: '03_assets/user', brief: '00_brief' }[url.searchParams.get('target')];
        const name = path.basename(String(url.searchParams.get('name') || '')).replace(/[^\w.\- ()]+/g, '_').slice(0, 120);
        const offset = +url.searchParams.get('offset') || 0; const total = +url.searchParams.get('total') || 0;
        if (!target || !name || name.startsWith('.')) return send(res, 400, { error: 'bad upload' });
        if (freeGB() < 5) return send(res, 507, { error: 'Mac disk almost full' });
        const dir = path.join(J, target); fs.mkdirSync(dir, { recursive: true });
        const part = path.join(dir, `.${name}.part`);
        const have = fs.existsSync(part) ? fs.statSync(part).size : 0;
        if (offset !== have) return send(res, 409, { error: 'offset mismatch', have });
        await new Promise((resolve, reject) => { const ws = fs.createWriteStream(part, { flags: 'a' }); req.pipe(ws); ws.on('finish', resolve); ws.on('error', reject); req.on('error', reject); });
        const size = fs.statSync(part).size;
        if (total && size >= total) { fs.renameSync(part, path.join(dir, name)); return send(res, 200, { done: true, size }); }
        return send(res, 200, { done: false, size });
      }
      if (sub === '/upload_status') {
        const target = { raw: '00_inbox', asset: '03_assets/user', brief: '00_brief' }[url.searchParams.get('target')];
        const name = path.basename(String(url.searchParams.get('name') || '')).replace(/[^\w.\- ()]+/g, '_').slice(0, 120);
        const part = path.join(J, target || '', `.${name}.part`);
        return send(res, 200, { have: fs.existsSync(part) ? fs.statSync(part).size : 0, complete: fs.existsSync(path.join(J, target || '', name)) });
      }
    }
    send(res, 404, { error: 'not found' });
  } catch (e) {
    send(res, e.message === 'path outside job' || e.message === 'bad job id' ? 400 : 500, { error: e.message });
  }
});
server.requestTimeout = 0; server.headersTimeout = 60e3;  // big uploads
server.listen(PORT, '127.0.0.1', () => console.log(`dashboard http://127.0.0.1:${PORT}`));
setInterval(() => heartbeat('web'), 10e3);
