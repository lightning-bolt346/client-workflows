// Thapa Autopilot dashboard. Vanilla JS, no build. Routes: #/ · #/new · #/job/<id> · #/settings · #/ops
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const safeUrl = u => (/^https?:\/\//i.test(u || '') ? esc(u) : '#');
const linkify = s => esc(s).replace(/https?:\/\/[^\s<]+/g, u => `<a href="${u}" target="_blank" rel="noopener">${u.length > 56 ? u.slice(0, 53) + '…' : u}</a>`);
const md = s => linkify(s).replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>').replace(/`([^`\n]+)`/g, '<code>$1</code>').replace(/^#{1,4} (.+)$/gm, '<b>$1</b>');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const money = n => '$' + (n || 0).toFixed(2);
const ago = iso => { if (!iso) return ''; const s = (Date.now() - Date.parse(iso)) / 1000; return s < 45 ? 'just now' : s < 3600 ? `${Math.round(s / 60)} min ago` : s < 86400 ? `${Math.floor(s / 3600)} h ago` : `${Math.floor(s / 86400)} d ago`; };
const dur = ms => { if (!(ms >= 0)) return ''; const s = Math.round(ms / 1000); if (s < 60) return `${s}s`; const m = Math.floor(s / 60); if (m < 60) return `${m}m ${String(s % 60).padStart(2, '0')}s`; return `${Math.floor(m / 60)}h ${String(m % 60).padStart(2, '0')}m`; };
const clock = iso => { const d = new Date(iso); const t = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false }); return d.toDateString() === new Date().toDateString() ? t : d.toLocaleDateString([], { month: 'short', day: 'numeric' }) + ' ' + t; };

// ---------------------------------------------------------------- network
const setOffline = v => { $('#offline').hidden = !v; };
const api = async (p, o = {}) => {
  let r;
  try { r = await fetch(p, { ...o, headers: { 'x-ap': '1', ...(o.body && typeof o.body === 'string' ? { 'content-type': 'application/json' } : {}), ...(o.headers || {}) } }); }
  catch (e) { setOffline(true); throw e; }
  setOffline(false);
  if (r.status === 401) { location.href = '/'; throw new Error('login'); }
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
};
const post = (p, b) => api(p, { method: 'POST', body: JSON.stringify(b) });
const toast = (m, ms = 2800) => { const t = $('#toast'); t.textContent = m; t.hidden = false; clearTimeout(toast.h); toast.h = setTimeout(() => t.hidden = true, ms); };

// ---------------------------------------------------------------- render helpers (no flicker)
const cache = new WeakMap();
function setHTML(el, html) { if (!el || cache.get(el) === html) return; cache.set(el, html); el.innerHTML = html; }
// keyed list patch: only touches rows whose HTML changed
function patchList(box, items, tag = 'div') {
  const have = new Map($$(':scope>*', box).map(c => [c.dataset.k, c]));
  items.forEach((it, i) => {
    let el = have.get(it.key); have.delete(it.key);
    if (!el) { el = document.createElement(tag); el.dataset.k = it.key; }
    if (cache.get(el) !== it.html) { cache.set(el, it.html); el.innerHTML = it.html; }
    const cls = it.cls || ''; if (el.className !== cls) el.className = cls;
    if (box.children[i] !== el) box.insertBefore(el, box.children[i] || null);
  });
  have.forEach(el => el.remove());
}

// polling that pauses when the tab is hidden
let VIEW = 0; const polls = []; const cleanups = [];
function every(fn, ms) {
  let busy = false;
  const run = async () => { if (document.hidden || busy) return; busy = true; try { await fn(); } catch {} busy = false; };
  polls.push({ id: setInterval(run, ms), run });
}
document.addEventListener('visibilitychange', () => { if (!document.hidden) polls.forEach(p => p.run()); });
function teardown() { polls.forEach(p => clearInterval(p.id)); polls.length = 0; cleanups.splice(0).forEach(f => f()); $('#view').onclick = null; $('#dock').onclick = null; setHTML($('#dock'), ''); $('#dock').classList.remove('show'); }

// ---------------------------------------------------------------- domain helpers
const ROLE_LABEL = { acut: 'A-cut', voice: 'Voice cleaning', direction: 'Creative direction', assets: 'Assets, music, SFX', build: 'Edit build', render: 'Render', upload: 'Frame.io upload', learn: 'Lessons', chat: 'Chat', fix: 'Fixes & debugging', doc: 'Reading docs' };
const STEP_ROLES = ['acut', 'voice', 'direction', 'assets', 'build', 'render', 'upload', 'learn'];
const MODELS = [['claude-opus-5-5', 'Opus 5.5'], ['claude-sonnet-5-5', 'Sonnet 5.5'], ['claude-haiku-5-5', 'Haiku 5.5']];
const modelName = m => { const x = String(m || '').match(/claude-(\w+)-(\d+)-(\d+)/); return x ? `${x[1][0].toUpperCase()}${x[1].slice(1)} ${x[2]}.${x[3]}` : m; };
const DOING = { intake: 'Downloading footage', compress: 'Compressing footage', transcribe: 'Transcribing the speech', acut: 'Cutting the A-cut', voice: 'Cleaning the voice', direction: 'Planning the edit', assets: 'Finding music, SFX and assets', build: 'Building the edit', render: 'Rendering', deliver: 'Uploading to Frame.io', wrapup: 'Wrapping up' };
const needsOwner = j => j.status !== 'cancelled' && (!!j.question || ['waiting', 'needs_you'].includes(j.status));
const costOf = j => j.cost ?? Object.values(j.usage || {}).reduce((s, u) => s + (u.cost || 0), 0);

// plain-English status: { tone: need|bad|run|done|idle, text }
function info(j, stages, pct) {
  const cur = stages.find(s => s.id === j.current); const label = cur ? cur.label : j.current;
  if (j.status === 'cancelled') return { tone: 'idle', text: 'Cancelled' };
  if (j.status === 'done' || j.current === 'finished') return { tone: 'done', text: 'Done' };
  if (j.question) return { tone: 'need', text: 'Waiting for you: Claude has a question' };
  if (j.status === 'needs_you') return { tone: 'bad', text: `Stuck on “${label}”. Tap to retry` };
  if (j.status === 'waiting') return { tone: 'need', text: j.current === 'acut_review' ? 'Waiting for you: approve the A-cut' : j.current === 'review' ? 'Waiting for you: approve the final video' : 'Waiting for you' };
  if (j.status === 'draft') return { tone: 'idle', text: 'Draft: not started yet' };
  if (j.status === 'waiting_limit') return { tone: 'idle', text: 'Claude usage limit reached. Retrying by itself soon' };
  if (j.paused) return { tone: 'idle', text: `Paused at “${label}”${j.live ? ' — ' + j.live : ''}` };
  if (j.status === 'queued') return { tone: 'run', text: `Starting: ${label}` };
  return { tone: 'run', text: (DOING[j.current] || label) + (j.live ? ` — ${j.live}` : pct != null ? ` — ${pct}%` : '') };
}
const toneSeg = { need: 'waiting', bad: 'failed', run: 'running', idle: 'paused', done: 'done' };
const strip = (stages, at, label) => `<div class="strip" role="img" aria-label="${esc(label)}">${stages.map((s, i) => `<i class="seg ${esc(at(s, i))}${s.kind === 'gate' ? ' gate' : ''}"></i>`).join('')}</div>`;

// ---------------------------------------------------------------- shell
let STATE = null;
function paintHealth() {
  const h = STATE?.health; const p = $('#healthPill'); if (!h) return;
  const [cls, txt] = !h.worker_alive ? ['bad', 'Worker down'] : !h.claude_logged_in ? ['bad', 'Claude logged out'] : h.warnings.length ? ['warn', `${h.warnings.length} to fix`] : ['ok', 'All good'];
  p.className = 'pill ' + cls; p.lastElementChild.textContent = txt;
}
let UIV = null;
async function refreshState() {
  STATE = await api('/api/state');
  if (UIV && STATE.uiVersion && STATE.uiVersion !== UIV) { location.reload(); return STATE; }  // dashboard updated on the Mac: load the new version by itself
  UIV = UIV || STATE.uiVersion; paintHealth(); return STATE;
}

// ---------------------------------------------------------------- HOME
function jobRow(j, stages) {
  const i = info(j, stages); const ci = stages.findIndex(s => s.id === j.current);
  const at = (s, k) => i.tone === 'done' ? 'done' : ci < 0 ? 'pending' : k < ci ? 'done' : k === ci ? toneSeg[i.tone] : 'pending';
  const step = i.tone === 'done' ? 'Finished' : ci >= 0 ? `Step ${ci + 1} of ${stages.length} · ${stages[ci].label}` : '';
  const need = i.tone === 'need' || i.tone === 'bad';
  return { key: j.id, cls: `job ${i.tone === 'need' ? 'need' : i.tone === 'bad' ? 'bad' : ''} tone-${i.tone}`, html: `<a href="#/job/${esc(j.id)}">
    <div class="job-top"><h3>${esc(j.title)}</h3><span class="when">${esc(ago(j.updated))}</span></div>
    <p class="say">${esc(i.text)}</p>
    ${strip(stages, at, step || i.text)}
    <div class="job-meta"><span>${esc(step)}</span>${need ? '<span class="go">Open <span aria-hidden="true">→</span></span>' : `<span class="num">${money(costOf(j))}</span>`}</div></a>` };
}
async function viewHome(tok) {
  $('#view').innerHTML = `<div class="page-head"><div><p class="eyebrow">Viral Reviewwala · long form</p><h1>Videos</h1></div><a class="btn primary" href="#/new">New video</a></div>
    <div id="warn"></div>
    <section id="needsSec" hidden><h2 class="sec need">Needs you</h2><div id="needs" class="jobs"></div></section>
    <section><h2 class="sec" id="allH">All videos</h2><div id="all" class="jobs"></div></section>`;
  const paint = () => {
    if (tok !== VIEW || !STATE) return;
    const h = STATE.health, stages = STATE.stages;
    const jobs = STATE.jobs.filter(j => j.kind !== 'ops').sort((a, b) => Date.parse(b.updated || 0) - Date.parse(a.updated || 0));
    const need = jobs.filter(needsOwner), rest = jobs.filter(j => !needsOwner(j));
    setHTML($('#warn'), !h.worker_alive || !h.claude_logged_in
      ? `<a class="banner bad" href="#/settings"><b>${!h.worker_alive ? 'The editing worker is not running.' : 'Claude is logged out on the Mac.'}</b> Nothing will move until this is fixed. Tap for details.</a>`
      : h.warnings.length ? `<a class="banner" href="#/settings"><b>${h.warnings.length} thing${h.warnings.length > 1 ? 's' : ''} to fix before you travel.</b> ${esc(h.warnings[0])}${h.warnings.length > 1 ? ' …' : ''}</a>` : '');
    $('#needsSec').hidden = !need.length;
    patchList($('#needs'), need.map(j => jobRow(j, stages)));
    $('#allH').textContent = need.length ? 'Everything else' : 'All videos'; $('#allH').parentElement.hidden = !rest.length && !!need.length;
    if (rest.length) patchList($('#all'), rest.map(j => jobRow(j, stages)));
    else $('#all').innerHTML = need.length ? '' : '<div class="empty">No videos yet.<br>Add the Drive links and the brief, and the Mac does the rest.<br><a class="btn primary" href="#/new">New video</a></div>';
  };
  try { await refreshState(); } catch { setHTML($('#all'), '<div class="empty">Connecting to the Mac…</div>'); }
  paint();
  every(async () => { await refreshState(); paint(); }, 10000);
}

// ---------------------------------------------------------------- NEW JOB
function modelList() {
  const roles = STATE?.roles || {};
  return STEP_ROLES.filter(r => roles[r]).map(r => `<div class="m"><b>${esc(ROLE_LABEL[r])}</b><span>${esc(modelName(roles[r].model))} · ${esc(roles[r].effort)}</span></div>`).join('');
}
async function viewNew(tok) {
  if (!STATE) { try { await refreshState(); } catch {} }
  $('#view').innerHTML = `<a class="back" href="#/">← All videos</a><p class="eyebrow">Step 1 · Brief</p><h1>New video</h1>
    <form id="nf" autocomplete="off">
      <label class="l" for="f-title">Title</label><input id="f-title" type="text" name="title" placeholder="e.g. Dhurandhar 2 review" required>
      <label class="l" for="f-type">Video type</label>
      <select id="f-type" name="type"><option value="">Let Claude decide from the brief</option><option>Review</option><option>Release list / recommendations</option><option>Recap</option><option>VS / comparison</option><option>Explainer / theory</option><option>Trailer breakdown</option><option>Other</option></select>
      <label class="l" for="f-links">Raw footage <small>Drive or any links, one per line</small></label>
      <textarea id="f-links" name="links" placeholder="https://drive.google.com/drive/folders/…"></textarea>
      <div class="drop" data-target="raw">Or upload raw video files<input type="file" multiple accept="video/*" hidden></div><div class="up" data-for="raw"></div>
      <label class="l" for="f-brief">Brief doc link</label><input id="f-brief" type="text" name="briefLink" inputmode="url" placeholder="https://docs.google.com/document/d/…">
      <div class="drop" data-target="brief">Or upload the brief (docx, pdf, txt)<input type="file" accept=".doc,.docx,.pdf,.txt,.md,.rtf" hidden></div><div class="up" data-for="brief"></div>
      <label class="l" for="f-assets">Extra assets <small>trailers, clips, images (links)</small></label>
      <textarea id="f-assets" name="assetLinks" placeholder="YouTube trailer, Instagram post, image links…"></textarea>
      <div class="drop" data-target="asset">Or upload assets (images, clips, music, memes)<input type="file" multiple hidden></div><div class="up" data-for="asset"></div>
      <label class="l" for="f-notes">Notes for the editor</label><textarea id="f-notes" name="notes" placeholder="Anything the client said, style wishes, deadlines…"></textarea>
      <p class="eyebrow" style="margin-top:34px">Step 2 · How it runs</p>
      <label class="switch"><input type="checkbox" id="auto"><span class="trk"></span><span><b>Auto-approve</b><span class="d">No stops. I'll review at the end. The A-cut and the final video are approved automatically.</span></span></label>
      <label class="l">Which AI does each step</label>
      <div class="card"><div class="models">${modelList() || '<span class="sub">Loading…</span>'}</div><p class="sub" style="margin:10px 0 0">Change the defaults in <a href="#/settings">Settings</a>, or per video from the video page.</p></div>
      <div class="formbar"><button class="btn primary big" id="go">Start editing</button></div><p class="sub" id="nfmsg" role="status" style="text-align:center"></p>
    </form>`;
  const picked = { raw: [], brief: [], asset: [] };
  const renderPicked = t => setHTML($(`.up[data-for=${t}]`), picked[t].map((f, i) => `<div class="picked"><span class="nm">${esc(f.name)}</span><span class="sub num">${f.size > 1e9 ? (f.size / 1e9).toFixed(1) + ' GB' : (f.size / 1e6).toFixed(0) + ' MB'}</span><button type="button" class="x" data-rm="${t}:${i}" aria-label="Remove ${esc(f.name)}">×</button></div><div class="bar"><i id="pb_${t}_${i}"></i></div>`).join(''));
  $$('.drop').forEach(d => {
    const inp = $('input', d), t = d.dataset.target;
    d.onclick = () => inp.click();
    inp.onchange = () => { picked[t] = [...picked[t], ...inp.files]; inp.value = ''; renderPicked(t); };
    d.ondragover = e => { e.preventDefault(); d.classList.add('on'); }; d.ondragleave = () => d.classList.remove('on');
    d.ondrop = e => { e.preventDefault(); d.classList.remove('on'); picked[t] = [...picked[t], ...e.dataTransfer.files]; renderPicked(t); };
  });
  $('#nf').onclick = e => { const x = e.target.closest('[data-rm]'); if (!x) return; const [t, i] = x.dataset.rm.split(':'); picked[t].splice(+i, 1); renderPicked(t); };
  $('#nf').onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    if (!fd.links.trim() && !picked.raw.length) return toast('Add raw footage links or upload the raw files');
    const go = $('#go'); go.disabled = true; go.classList.add('busy'); go.textContent = 'Creating…'; $('#nfmsg').textContent = '';
    try {
      const { id } = await post('/api/jobs', { ...fd, autoApprove: $('#auto').checked });
      for (const t of ['brief', 'asset', 'raw']) for (const [i, f] of picked[t].entries()) {
        go.textContent = `Uploading ${f.name}…`; $('#nfmsg').textContent = 'Keep this page open until uploads finish.';
        await uploadFile(id, t, f, p => { const b = $(`#pb_${t}_${i}`); if (b) b.style.width = (p * 100).toFixed(1) + '%'; });
      }
      await post(`/api/jobs/${id}/cmd`, { type: 'start' });
      location.hash = `#/job/${id}`;
    } catch (err) { $('#nfmsg').textContent = err.message; go.disabled = false; go.classList.remove('busy'); go.textContent = 'Start editing'; }
  };
}

// chunked, resumable upload (works through the Cloudflare tunnel's 100 MB body limit)
async function uploadFile(id, target, file, onp) {
  const CH = 32 * 1024 * 1024;
  const q = `target=${target}&name=${encodeURIComponent(file.name)}&total=${file.size}`;
  const { have, complete } = await api(`/api/jobs/${id}/upload_status?${q}`);
  if (complete) { onp(1); return; }
  let off = have || 0;
  while (off < file.size) {
    const blob = file.slice(off, Math.min(file.size, off + CH));
    let tries = 0;
    for (;;) {
      try {
        const r = await fetch(`/api/jobs/${id}/upload?${q}&offset=${off}`, { method: 'PUT', body: blob, headers: { 'x-ap': '1' } });
        const j = await r.json();
        if (r.status === 409) { off = j.have; break; }
        if (!r.ok) throw new Error(j.error);
        off = j.size; break;
      } catch (e) { if (++tries > 5) throw e; await new Promise(r => setTimeout(r, 2000 * tries)); }
    }
    onp(off / file.size);
  }
}

// ---------------------------------------------------------------- JOB PAGE
const TECH = new Set(['tool', 'tool_error', 'progress', 'agent_start', 'agent_end']);
const SIGNIFICANT = new Set(['stage_done', 'gate', 'question', 'error', 'frameio', 'system', 'file', 'stage']);

async function viewJob(id, tok, ops = false) {
  let job = await api(`/api/jobs/${id}`); if (tok !== VIEW) return;
  try { await refreshState(); } catch {}
  const stages = STATE?.stages || [];
  let evFrom = 0, evs = [], locals = [], busy = null, hold = null, chosen = null, heroVisible = true, limit = 60;
  let tech = localStorage.getItem('ap_tech') === '1';

  $('#view').innerHTML = ops
    ? `<a class="back" href="#/settings">← Settings</a><p class="eyebrow">Talk to Claude about the platform</p><h1>Ops console</h1>
       <div class="chat"><label class="l" for="msg" style="margin-top:0">Ask anything about the platform, jobs or the Mac</label><div class="inner"><textarea id="msg" rows="1" placeholder="e.g. why did the last job fail?"></textarea><button class="btn primary" data-act="chat">Send</button></div></div>
       <div class="feedhead"><h2 class="sec">Conversation</h2><label class="tog"><input type="checkbox" id="tech"> Technical log</label></div><div id="feed"></div><button class="btn ghost older" data-act="older" hidden>Show older</button>`
    : `<a class="back" href="#/">← All videos</a>
       <div class="jobgrid"><div class="cola">
         <section id="hero" class="hero"></section><div id="heroAct" class="actions"></div><div id="ask"></div>
         <section id="player" class="player"></section>
         <div class="chat"><label class="l" for="msg" style="margin-top:0">Message Claude about this video</label><div class="inner"><textarea id="msg" rows="1" placeholder="e.g. use the Kong roar trailer shot on the hook line"></textarea><button class="btn primary" data-act="chat">Send</button></div></div>
       </div><div class="colb">
         <h2 class="sec" style="margin-top:30px">Stages</h2><ol id="tl" class="tl"></ol>
         <div class="feedhead"><h2 class="sec">Activity</h2><label class="tog"><input type="checkbox" id="tech"> Technical log</label></div>
         <div id="feed"></div><button class="btn ghost older" data-act="older" hidden>Show older</button>
         <details class="more" id="more"><summary>Add material, models, cost</summary><div class="morebody" id="moreBody"></div></details>
       </div></div>`;
  const tc = $('#tech'); tc.checked = tech;
  tc.onchange = () => { tech = tc.checked; localStorage.setItem('ap_tech', tech ? '1' : '0'); limit = 60; renderFeed(); };
  const msg = $('#msg');
  msg.oninput = () => { msg.style.height = 'auto'; msg.style.height = Math.min(160, msg.scrollHeight) + 'px'; };
  msg.onkeydown = e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) sendChat(); };

  // ----- derived state
  const stageStatus = s => (job.stages?.[s.id] || {}).status || 'pending';
  const pctNow = () => {
    if (job.status !== 'running' || !['intake', 'compress', 'transcribe'].includes(job.current)) return null;
    const started = Date.parse(job.stages?.[job.current]?.started || 0);
    for (let k = evs.length - 1; k >= 0 && k > evs.length - 60; k--) {
      const e = evs[k]; if (e.type !== 'progress') continue;
      if (Date.parse(e.t) < started || Date.now() - Date.parse(e.t) > 120e3) return null;
      const m = String(e.text).match(/(\d{1,3}(?:\.\d+)?)\s*%/); return m && +m[1] <= 100 ? Math.round(+m[1]) : null;
    }
    return null;
  };
  const lastFrame = () => (job.frameio || []).slice(-1)[0];
  const primary = () => {
    if (ops || job.status === 'cancelled' || job.status === 'done') return null;
    const cur = job.current, st = job.stages?.[cur] || {};
    if (job.question) return { key: 'ans', label: 'Answer the question', need: true };
    if (job.status === 'needs_you') return { key: 'retry', label: 'Retry this step', need: true, busy: 'Retrying…', done: 'Retrying', cmd: { type: 'retry', stage: cur }, opt: j => { if (j.current === cur && j.status === 'needs_you') { j.status = 'queued'; j.error = null; } } };
    if (cur === 'acut_review' && st.status === 'waiting') return { key: 'approve', label: 'Approve A-cut', need: true, busy: 'Approving…', done: 'A-cut approved', cmd: { type: 'approve_acut' }, opt: j => { if (j.current === 'acut_review') { j.status = 'queued'; j.stages.acut_review.status = 'done'; } } };
    if (cur === 'review' && st.status === 'waiting') return { key: 'approve', label: 'Approve final video', need: true, busy: 'Approving…', done: 'Final approved', cmd: { type: 'approve_final' }, opt: j => { if (j.current === 'review') { j.status = 'queued'; j.stages.review.status = 'done'; } } };
    if (job.paused) { const d = job.status === 'draft'; return { key: 'resume', label: d ? 'Start editing' : 'Resume', busy: 'Starting…', done: d ? 'Started' : 'Resumed', cmd: { type: d ? 'start' : 'resume' }, opt: j => { j.paused = false; j.status = 'queued'; } }; }
    return null;
  };
  const atGate = () => (job.current === 'acut_review' || job.current === 'review') && job.stages?.[job.current]?.status === 'waiting';

  // ----- renderers
  const renderHero = () => {
    if (ops) return;
    const i = info(job, stages, pctNow()); const ci = stages.findIndex(s => s.id === job.current);
    const kick = i.tone === 'done' ? 'Finished' : ci >= 0 ? `Step ${ci + 1} of ${stages.length} · ${stages[ci].label}` : esc(job.current);
    const bits = [`Updated ${ago(job.updated)}`, `<span class="num">${money(costOf(job))}</span> of Claude so far`, job.autoApprove ? 'Auto-approve on' : ''].filter(Boolean);
    setHTML($('#hero'), `<div class="tone-${i.tone}"><div class="kick"><i class="dotl"></i>${esc(kick)}</div><h1>${esc(job.title)}</h1>
      <p class="say">${esc(i.text)}</p>
      ${strip(stages, s => { const x = stageStatus(s); return x === 'waiting_user' ? 'waiting' : x; }, kick)}
      <div class="hero-meta">${bits.map(b => `<span>${b}</span>`).join('')}</div>
      ${job.status === 'needs_you' && job.error ? `<details class="errbox"><summary>What went wrong</summary>${esc(job.error.slice(0, 700))}</details>` : ''}</div>`);
  };
  const btn = (a, cls) => `<button class="btn ${cls || ''} ${busy === a.key ? 'busy' : ''}" data-act="primary" ${busy ? 'disabled' : ''}>${esc(busy === a.key ? a.busy || 'Working…' : a.label)}</button>`;
  const renderActions = () => {
    if (ops) return;
    const a = primary(), f = lastFrame(); const parts = [];
    if (a) parts.push(btn(a, 'primary big'));
    if (atGate()) parts.push('<button class="btn big" data-act="changes">Request changes</button>');
    if (!job.paused && ['running', 'queued'].includes(job.status)) parts.push(`<button class="btn ${busy === 'pause' ? 'busy' : ''}" data-act="pause" ${busy ? 'disabled' : ''}>Pause</button>`);
    if (f) parts.push(`<a class="btn" href="${safeUrl(f.url)}" target="_blank" rel="noopener">Open in Frame.io</a>`);
    setHTML($('#heroAct'), parts.join(''));
  };
  const renderDock = () => {
    const a = primary(); const show = !!(a && a.need && !heroVisible);
    setHTML($('#dock'), show ? btn(a, 'primary big') : ''); $('#dock').classList.toggle('show', show);
  };
  const renderAsk = () => {
    if (ops) return;
    const q = job.question || '';
    setHTML($('#ask'), q ? `<div class="ask"><div class="kick" style="color:var(--amber)">Claude is asking you</div><p class="q">${linkify(q)}</p>
      <textarea id="ans" placeholder="Type your answer…" rows="3"></textarea><button class="btn primary big block" data-act="answer">Send answer</button></div>` : '');
  };
  const renderPlayer = () => {
    if (ops) return;
    const vids = (job.files || []).filter(f => /\.(mp4|mov)$/i.test(f.path));
    const fr = (job.frameio || []).slice().reverse();
    let sel = vids.find(v => v.path === chosen) || vids.filter(v => v.path.startsWith('07_export')).slice(-1)[0] || vids[vids.length - 1];
    const src = sel ? `/api/jobs/${encodeURIComponent(id)}/file?path=${encodeURIComponent(sel.path)}&v=${encodeURIComponent(sel.at || '')}` : '';
    setHTML($('#player'), `${vids.length > 1 ? `<div class="vtabs">${vids.map(v => `<button class="vtab ${v === sel ? 'on' : ''}" data-act="video" data-path="${esc(v.path)}">${esc(v.label || v.path)}</button>`).join('')}</div>` : ''}
      ${sel ? `<video controls playsinline preload="metadata" src="${src}"></video>` : '<div class="noVideo">The preview shows up here as soon as the A-cut is ready.</div>'}
      ${fr.length ? `<div class="links">${fr.slice(0, 4).map(f => `<a href="${safeUrl(f.url)}" target="_blank" rel="noopener">Frame.io · ${esc(f.label)} ↗</a>`).join('')}</div>` : ''}`);
  };
  const renderTimeline = () => {
    if (ops) return;
    const now = Date.now(); const u = job.usage || {};
    const words = { done: 'Done', running: 'Working now', waiting: 'Waiting for you', waiting_user: 'Waiting for your answer', failed: 'Failed', skipped: 'Skipped', pending: 'Not started' };
    const rows = stages.map(s => {
      const x = job.stages?.[s.id] || {}, st = x.status || 'pending';
      const d = x.started ? (x.ended ? Date.parse(x.ended) - Date.parse(x.started) : ['running', 'waiting_user'].includes(st) ? now - Date.parse(x.started) : null) : null;
      const c = s.role && u[s.role]?.cost;
      return { key: s.id, cls: `${st} ${job.current === s.id ? 'cur' : ''}`, html: `<button data-act="stage" data-stage="${esc(s.id)}"><span class="node"></span><span class="tl-main"><b>${esc(s.label)}</b><small>${esc(words[st] || st)}${d != null ? ` · <span class="num">${dur(d)}</span>` : ''}${x.attempts > 1 ? ` · try ${x.attempts}` : ''}</small></span>${c ? `<span class="tl-cost num">${money(c)}</span>` : ''}</button>` };
    });
    const extra = (u.chat?.cost || 0) + (u.fix?.cost || 0);
    if (extra) rows.push({ key: '_extra', cls: 'done', html: `<button data-act="usage"><span class="node"></span><span class="tl-main"><b>Chat &amp; fixes</b><small>Between steps</small></span><span class="tl-cost num">${money(extra)}</span></button>` });
    patchList($('#tl'), rows, 'li');
  };
  const evRow = (e, k) => {
    const tm = `<time>${esc(clock(e.t))}</time>`; const row = (cls, inner) => ({ key: k, cls: `ev ${cls}`, html: `${tm}<div class="t">${inner}</div>` });
    const clampBox = (cls, who, text, f = linkify) => { const long = String(text).length > 240; return { key: k, cls: `ev ${cls}`, html: `${tm}<div class="${long ? 'clamp' : ''}"><div class="box"><span class="who">${who}</span><div class="txt">${f(text)}</div>${long ? '<span class="more">Read more</span>' : ''}</div></div>` }; };
    switch (e.type) {
      case 'stage': return { key: k, cls: 'ev stage', html: `${tm}<div class="t">${esc(String(e.text).replace(/^[▶✓✅\s]+/, ''))}</div>` };
      case 'stage_done': return row('donel', `✓ ${esc(String(e.text).replace(/^[✓✅\s]+/, ''))}`);
      case 'note': return row('note', linkify(e.text));
      case 'system': return row('sys', linkify(e.text));
      case 'user': return clampBox('you', 'You', e.text);
      case 'assistant': return clampBox('claude', 'Claude', e.text, md);
      case 'question': return clampBox('askev', 'Claude asks', e.text);
      case 'gate': return clampBox('gate', 'Your turn', e.text);
      case 'error': return clampBox('err', 'Problem', e.text);
      case 'frameio': return row('sys', `Frame.io · ${esc(e.label)}: <a href="${safeUrl(e.url)}" target="_blank" rel="noopener">open ↗</a>`);
      case 'file': return row('sys', `New file: <a href="#" data-open="${esc(e.path)}">${esc(e.label)}</a>`);
      case 'tool': return { key: k, cls: 'ev tech', html: `${tm}<div class="t">› ${esc(e.name)} ${esc(e.input)}</div>` };
      case 'tool_error': return { key: k, cls: 'ev tech', html: `${tm}<div class="t">✗ ${esc(String(e.text).slice(0, 200))}</div>` };
      case 'progress': return { key: k, cls: 'ev tech good', html: `${tm}<div class="t">${esc(e.label || '')} ${esc(e.text)}</div>` };
      case 'agent_start': return { key: k, cls: 'ev tech good', html: `${tm}<div class="t">Claude · ${esc(e.label)} · ${esc(modelName(e.model))} / ${esc(e.effort)}${e.resumed ? ' · resumed' : ''}</div>` };
      case 'agent_end': return { key: k, cls: 'ev tech good', html: `${tm}<div class="t">${e.ok ? 'finished' : 'stopped'}${e.turns ? ` · ${e.turns} turns` : ''}${e.cost ? ` · ≈${money(e.cost)}` : ''}</div>` };
      default: return row('sys', linkify(e.text || e.type));
    }
  };
  const renderFeed = () => {
    const all = evs.map((e, i) => [e, 'e' + i]).concat(locals.map((e, i) => [e, 'l' + i])).filter(([e]) => tech || !TECH.has(e.type));
    const out = []; // collapse runs of progress lines with the same label into the latest one
    for (const [e, k] of all) { const p = out[out.length - 1]; if (e.type === 'progress' && p && p[0].type === 'progress' && p[0].label === e.label) out[out.length - 1] = [e, p[1]]; else out.push([e, k]); }
    const shown = out.slice(-limit).reverse();
    if (shown.length) patchList($('#feed'), shown.map(([e, k]) => evRow(e, k)));
    else $('#feed').innerHTML = '<div class="sub" style="padding:10px 0">Nothing here yet.</div>';
    const o = $('.older'); if (o) o.hidden = out.length <= limit;
  };
  const renderAll = () => { renderHero(); renderActions(); renderAsk(); renderPlayer(); renderTimeline(); renderFeed(); renderDock(); renderUsage(); };

  // ----- "more" panel (built once on first open, usage refreshed live)
  const renderUsage = () => {
    const box = $('#usageBox'); if (!box) return;
    const rows = Object.entries(job.usage || {}); const tot = rows.reduce((s, [, x]) => s + (x.cost || 0), 0);
    setHTML(box, rows.length ? `<table><tr><th>Step</th><th class="r">Runs</th><th class="r">≈ API $</th></tr>${rows.map(([k, x]) => `<tr><td>${esc(ROLE_LABEL[k] || k)}</td><td class="r num">${x.runs}</td><td class="r num">${(x.cost || 0).toFixed(2)}</td></tr>`).join('')}<tr><td><b>Total</b></td><td></td><td class="r num"><b>${tot.toFixed(2)}</b></td></tr></table>
      <p class="sub" style="margin:8px 0 0">API-equivalent estimates. On your Claude plan this counts against usage limits, not money.</p>` : '<p class="sub">No Claude usage yet.</p>');
  };
  const buildMore = () => {
    const ov = job.modelOverrides || {};
    $('#moreBody').innerHTML = `<h4>Add material</h4>
      <textarea id="addLinks" placeholder="Links: raw footage, trailers, images. One per line."></textarea>
      <div class="row" style="margin-top:10px"><button class="btn" id="addRaw">Add as raw footage</button><button class="btn" id="addAsset">Add as assets</button></div>
      <div class="drop" data-target="asset">Upload assets (images, clips, music)<input type="file" multiple hidden></div><div class="up" data-for="asset"></div>
      <div class="drop" data-target="raw">Upload more raw footage<input type="file" multiple accept="video/*" hidden></div><div class="up" data-for="raw"></div>
      ${job.userFiles?.length ? `<p class="sub" style="margin-top:10px">Already uploaded: ${job.userFiles.map(esc).join(' · ')}</p>` : ''}
      <p class="sub">After adding material, tell Claude in the message box what it is for.</p>
      <h4>Models for this video</h4>${modelRows(STATE?.roles || {}, ov)}<button class="btn" id="saveM" style="margin-top:12px">Save for this video</button>
      <h4>Cost so far</h4><div id="usageBox"></div>
      <h4>Danger zone</h4><button class="btn danger" id="cancelJob">Cancel this video</button><span class="sub" style="margin-left:10px">Files are kept.</span>`;
    bindModelRows($('#moreBody'));
    renderUsage();
    $('#addRaw').onclick = async () => { const t = $('#addLinks').value.trim(); if (!t) return; await post(`/api/jobs/${id}/cmd`, { type: 'add_links', text: t }); toast('Added. Raw footage will be downloaded'); $('#addLinks').value = ''; };
    $('#addAsset').onclick = async () => { const t = $('#addLinks').value.trim(); if (!t) return; await post(`/api/jobs/${id}/cmd`, { type: 'chat', text: `New asset links for this video (download them into 03_assets/user/ and use them where they fit):\n${t}` }); toast('Sent to Claude'); $('#addLinks').value = ''; };
    $$('.drop', $('#moreBody')).forEach(d => { const inp = $('input', d); d.onclick = () => inp.click();
      inp.onchange = async () => { const t = d.dataset.target, box = $(`.up[data-for=${t}]`, $('#moreBody'));
        try { for (const f of inp.files) { box.innerHTML = `<div class="picked"><span class="nm">${esc(f.name)}</span></div><div class="bar"><i></i></div>`; await uploadFile(id, t, f, p => { $('i', box).style.width = (p * 100) + '%'; }); }
          box.innerHTML = '<div class="sub" style="margin-top:8px;color:var(--ok)">Uploaded ✓</div>';
          if (t === 'raw') await post(`/api/jobs/${id}/cmd`, { type: 'add_links', text: '' }); } catch (e) { box.innerHTML = `<div class="sub" style="color:var(--bad)">${esc(e.message)}</div>`; } inp.value = ''; }; });
    $('#saveM').onclick = async () => { await post(`/api/jobs/${id}/cmd`, { type: 'set_models', overrides: readModelRows($('#moreBody')) }); toast('Saved for this video'); };
    $('#cancelJob').onclick = async () => { if (confirm('Cancel this video? Files are kept.')) { await post(`/api/jobs/${id}/cmd`, { type: 'cancel' }); reload(); } };
  };
  if (!ops) { let built = false; $('#more').ontoggle = () => { if ($('#more').open && !built) { built = true; buildMore(); } }; }

  // ----- actions
  const exec = async a => {
    if (busy) return;
    if (a.key === 'ans') { const t = $('#ans'); if (t) { t.scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); t.focus({ preventScroll: true }); } return; }
    busy = a.key; renderActions(); renderDock();
    try { await post(`/api/jobs/${id}/cmd`, a.cmd); toast(a.done || 'Done'); if (a.opt) { hold = { until: Date.now() + 6000, fn: a.opt }; a.opt(job); } }
    catch (e) { toast(e.message, 4500); }
    busy = null; renderAll(); setTimeout(reload, 800); setTimeout(reload, 3000);
  };
  const sendAnswer = async () => {
    const t = $('#ans'), text = t?.value.trim(); if (!text) { t?.focus(); return toast('Type your answer first'); }
    const b = $('[data-act=answer]'); b.classList.add('busy'); b.disabled = true;
    try { await post(`/api/jobs/${id}/cmd`, { type: 'answer', text }); toast('Answer sent'); hold = { until: Date.now() + 6000, fn: j => { j.question = null; } }; job.question = null; locals.push({ t: new Date().toISOString(), type: 'user', text }); }
    catch (e) { toast(e.message, 4500); b.classList.remove('busy'); b.disabled = false; return; }
    renderAll(); setTimeout(reload, 800); setTimeout(reload, 3000);
  };
  const sendChat = async () => {
    const text = msg.value.trim(); if (!text) return;
    msg.value = ''; msg.oninput(); const l = { t: new Date().toISOString(), type: 'user', text }; locals.push(l); renderFeed();
    try { await post(`/api/jobs/${id}/cmd`, { type: 'chat', text }); toast('Sent to Claude'); }
    catch (e) { toast(e.message, 4500); locals = locals.filter(x => x !== l); msg.value = text; renderFeed(); }
  };
  const onClick = e => {
    const op = e.target.closest('[data-open]'); if (op) { e.preventDefault(); window.open(`/api/jobs/${encodeURIComponent(id)}/file?path=${encodeURIComponent(op.dataset.open)}`, '_blank'); return; }
    const cl = e.target.closest('.clamp'); if (cl && !e.target.closest('a')) { cl.classList.toggle('open'); return; }
    const t = e.target.closest('[data-act]'); if (!t) return;
    switch (t.dataset.act) {
      case 'primary': { const a = primary(); if (a) exec(a); break; }
      case 'changes': changesSheet(id, () => { hold = null; setTimeout(reload, 800); }); break;
      case 'pause': exec({ key: 'pause', busy: 'Pausing…', done: 'Paused', cmd: { type: 'pause' }, opt: j => { j.paused = true; } }); break;
      case 'stage': stageSheet(id, t.dataset.stage, job, stages, () => setTimeout(reload, 800)); break;
      case 'video': chosen = t.dataset.path; setHTML($('#player'), ''); renderPlayer(); break;
      case 'answer': sendAnswer(); break;
      case 'chat': sendChat(); break;
      case 'older': limit += 80; renderFeed(); break;
      case 'usage': { const m = $('#more'); m.open = true; m.scrollIntoView({ behavior: RM ? 'auto' : 'smooth' }); break; }
    }
  };
  $('#view').onclick = onClick; $('#dock').onclick = onClick;

  // ----- data
  const reload = async () => {
    if (ops || tok !== VIEW) return;
    const j = await api(`/api/jobs/${id}`); if (tok !== VIEW) return;
    job = j; if (hold && Date.now() < hold.until) hold.fn(job);
    renderAll();
  };
  const pollEvents = async () => {
    const r = await api(`/api/jobs/${id}/events?from=${evFrom}`); if (tok !== VIEW) return;
    evFrom = r.next;
    if (r.events.length) { locals = []; evs.push(...r.events); if (evs.length > 3000) evs.splice(0, evs.length - 3000); renderFeed(); if (!ops && r.events.some(e => SIGNIFICANT.has(e.type))) reload(); }
    if (!ops) { renderHero(); renderTimeline(); }  // keeps durations and percentages ticking without touching unchanged DOM
  };
  if (!ops) { const io = new IntersectionObserver(([en]) => { heroVisible = en.isIntersecting; renderDock(); }); io.observe($('#heroAct')); cleanups.push(() => io.disconnect()); }
  renderAll();
  await pollEvents().catch(() => {});
  every(pollEvents, 3000);
  if (!ops) every(reload, 15000);
}

function sheet(html) {
  const s = document.createElement('div'); s.className = 'sheet'; s.innerHTML = `<div class="box" role="dialog" aria-modal="true">${html}</div>`;
  document.body.appendChild(s);
  const close = () => { s.remove(); document.removeEventListener('keydown', key); };
  const key = e => { if (e.key === 'Escape') close(); };
  document.addEventListener('keydown', key);
  s.onclick = e => { if (e.target === s) close(); };
  $$('[data-x]', s).forEach(b => b.onclick = close);
  return { el: s, close };
}
function changesSheet(id, done) {
  const s = sheet(`<b>What should change?</b><p class="sub" style="margin:6px 0 0">Be specific. Timestamps help, e.g. “2:14 wrong actor, use the Kong close-up”.</p>
    <textarea id="chg" style="margin-top:12px;min-height:150px" placeholder="One note per line"></textarea>
    <div class="grid"><button class="btn primary big" id="chgGo">Send changes</button><button class="btn" data-x>Close</button></div>`);
  $('#chg', s.el).focus();
  $('#chgGo', s.el).onclick = async e => { const t = $('#chg', s.el).value.trim(); if (!t) return; e.target.classList.add('busy');
    try { await post(`/api/jobs/${id}/cmd`, { type: 'request_changes', text: t }); s.close(); toast('Changes sent. Claude is on it'); done?.(); } catch (err) { e.target.classList.remove('busy'); toast(err.message, 4500); } };
}
function stageSheet(id, stage, job, stages, done) {
  const def = stages.find(x => x.id === stage) || {}, st = job.stages?.[stage] || {};
  const s = sheet(`<b>${esc(def.label)}</b><p class="sub" style="margin:6px 0 0">Status: ${esc((st.status || 'pending').replace('_', ' '))}${st.attempts ? ` · tried ${st.attempts}×` : ''}</p>
    <div class="grid"><button class="btn" data-c="retry">Retry this step</button><button class="btn" data-c="rerun_from">Redo from here</button><button class="btn" data-c="skip">Skip this step</button><button class="btn" data-c="stop_after">Pause after this step</button><button class="btn ghost" data-x>Close</button></div>`);
  $$('[data-c]', s.el).forEach(b => b.onclick = async () => {
    const c = b.dataset.c;
    if (!['retry', 'stop_after'].includes(c) && !confirm(c === 'skip' ? 'Skip this step?' : 'Redo this step and everything after it?')) return;
    b.classList.add('busy');
    try { await post(`/api/jobs/${id}/cmd`, { type: c, stage }); s.close(); toast('Done'); done?.(); } catch (e) { b.classList.remove('busy'); toast(e.message, 4500); }
  });
}

// model tables (per-video overrides and global defaults share these)
function modelRows(roles, ov = {}) {
  return Object.entries(roles).map(([k, v]) => { const x = { ...v, ...(ov[k] || {}) };
    return `<div class="mrow" data-role="${esc(k)}"><span>${esc(ROLE_LABEL[k] || k)}</span>
      <select class="m" aria-label="${esc(ROLE_LABEL[k] || k)} model">${MODELS.map(([m, l]) => `<option value="${m}" ${x.model === m ? 'selected' : ''}>${l}</option>`).join('')}</select>
      <select class="e" aria-label="${esc(ROLE_LABEL[k] || k)} effort">${['low', 'medium', 'high'].map(e => `<option ${x.effort === e ? 'selected' : ''}>${e}</option>`).join('')}</select></div>`; }).join('');
}
function bindModelRows(root) {
  $$('.mrow', root).forEach(r => { const m = $('.m', r), e = $('.e', r); const sync = () => { if (/opus/.test(m.value)) { e.value = 'low'; e.disabled = true; } else e.disabled = false; }; m.onchange = sync; sync(); });
}
function readModelRows(root) { const o = {}; $$('.mrow', root).forEach(r => { o[r.dataset.role] = { model: $('.m', r).value, effort: $('.e', r).value }; }); return o; }

// ---------------------------------------------------------------- SETTINGS / HEALTH
function svc(cls, name, detail, state) { return `<div class="svc ${cls}"><i class="dotl"></i><div class="nm"><b>${esc(name)}</b><span>${detail}</span></div><span class="st">${esc(state)}</span></div>`; }
async function viewSettings(tok) {
  $('#view').innerHTML = `<a class="back" href="#/">← All videos</a><p class="eyebrow">System</p><h1>Settings</h1><div id="sHealth"></div><div id="sPhone"></div><div id="sModels"></div><div id="sMore"></div>`;
  // health re-renders on each poll; phone/models/more render once so edits are never wiped
  const paintHealth2 = () => {
    if (tok !== VIEW || !STATE) return;
    const h = STATE.health;
    setHTML($('#sHealth'), `
      ${h.warnings.length ? `<div class="banner ${!h.worker_alive || !h.claude_logged_in ? 'bad' : ''}" style="margin-top:0"><b>To fix:</b><br>${h.warnings.map(esc).join('<br>')}</div>` : '<div class="banner" style="margin-top:0;border-color:rgba(143,191,154,.5);background:rgba(143,191,154,.08)"><b style="color:var(--ok)">Everything looks good.</b></div>'}
      <h2 class="sec">Services</h2><div class="card" style="padding:4px 16px">
        ${svc('', 'Dashboard', 'You are looking at it', 'Running')}
        ${svc(h.worker_alive ? '' : 'bad', 'Editing worker', h.worker_busy_with ? `Busy with ${esc(h.worker_busy_with)}` : 'Does the downloading, cutting and rendering', h.worker_alive ? 'Running' : 'Not running')}
        ${svc(h.claude_logged_in ? '' : 'bad', 'Claude login', h.claude_logged_in ? 'The AI that does the editing' : 'On the Mac, open a terminal, run <code>claude</code> then <code>/login</code>', h.claude_logged_in ? 'Logged in' : 'Logged out')}
        ${svc(h.tunnel_url ? '' : 'warn', 'Remote link (tunnel)', h.tunnel_url ? `<a href="${safeUrl(h.tunnel_url)}" target="_blank" rel="noopener">${esc(h.tunnel_url)}</a>${h.tunnel_seen ? ` · seen ${esc(ago(h.tunnel_seen))}` : ''}` : 'No link yet. It appears here when the tunnel starts', h.tunnel_url ? 'Live' : 'None')}
        ${svc(/Low disk/.test(h.warnings.join()) ? 'bad' : '', 'Disk space', 'Free on the Mac', `${h.disk_free_gb} GB`)}
        ${svc(h.mac_sleep_minutes === 0 ? '' : 'warn', 'Mac sleep', h.mac_sleep_minutes === 0 ? 'Never sleeps' : `Sleeps after ${h.mac_sleep_minutes ?? '?'} min. Before travelling run <code>sudo pmset -a sleep 0 autorestart 1</code>`, h.mac_sleep_minutes === 0 ? 'Good' : 'Fix')}
        ${svc(h.restart_after_power_loss ? '' : 'warn', 'Restart after power cut', 'The Mac starts itself again if the power goes', h.restart_after_power_loss ? 'On' : 'Off')}
        ${svc(h.ffmpeg && h.whisper ? '' : 'bad', 'Video tools', `ffmpeg ${h.ffmpeg ? 'ok' : 'missing'} · whisper ${h.whisper ? 'ok' : 'missing'} · ${h.library_items} library assets indexed`, h.ffmpeg && h.whisper ? 'Ready' : 'Missing')}
      </div>
      <div class="row" style="margin-top:12px"><button class="btn" id="chk">Check again</button>${h.tunnel_url ? '<button class="btn" id="cp">Copy remote link</button>' : ''}</div>`);
  };
  const paintStatic = () => {
    const topic = STATE.ntfyTopic || '', t = encodeURIComponent(topic);
    $('#sPhone').innerHTML = `<h2 class="sec">Phone alerts</h2><div class="card">
        <p style="margin:0">Get a ping on your phone the moment a video needs you: an approval, a question, or a problem.</p>
        ${topic ? `<ol class="steps"><li>Install the free <b>ntfy</b> app (App Store or Google Play).</li>
          <li>Subscribe to the topic <code>${esc(topic)}</code>. Tap to do it automatically:<div class="row" style="margin-top:8px"><a class="btn primary" href="ntfy://ntfy.sh/${t}">Open in ntfy app</a><a class="btn" href="https://ntfy.sh/${t}" target="_blank" rel="noopener">ntfy.sh/${esc(topic)}</a></div></li>
          <li>Allow notifications when your phone asks.</li></ol><p class="sub" style="margin:0">Anyone who knows the topic name can read the alerts, so keep it private.</p>`
          : '<div class="notice" style="margin-top:12px">Alerts are off because no topic is set. On the Mac, set <code>ntfyTopic</code> in <code>state/config.json</code> to a long private word (like <code>thapa-9f3k2x7q</code>), then reload this page for the setup steps.</div>'}
        <p class="why">Why ntfy and not browser notifications? The tunnel link changes whenever it restarts, and browser push breaks each time it does. ntfy does not depend on the link, and it sends you the new link too.</p></div>`;
    $('#sModels').innerHTML = `<h2 class="sec">Default AI models</h2><div class="card" id="gm">${modelRows(STATE.roles)}<button class="btn" id="saveG" style="margin-top:12px">Save defaults</button>
        <p class="sub" style="margin:10px 0 0">Rules: Opus always runs at low effort. Haiku never does creative work. Each video can override these on its own page.</p></div>`;
    bindModelRows($('#gm'));
    $('#sMore').innerHTML = `<h2 class="sec">More</h2><div class="row"><a class="btn" href="#/ops">Ops console (ask Claude about the platform)</a>${STATE.local ? '' : '<button class="btn danger" id="out">Sign out</button>'}</div>`;
  };
  try { await refreshState(); } catch { $('#sHealth').innerHTML = '<div class="empty">Connecting to the Mac…</div>'; return; }
  paintHealth2(); paintStatic();
  every(async () => { await refreshState(); paintHealth2(); }, 15000);
  $('#view').onclick = async e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.id === 'chk') { b.classList.add('busy'); try { STATE.health = await api('/api/health'); paintHealth(); paintHealth2(); toast('Checked'); } catch (er) { toast(er.message); } if (b.isConnected) b.classList.remove('busy'); }
    if (b.id === 'cp') { try { await navigator.clipboard.writeText(STATE.health.tunnel_url); toast('Link copied'); } catch { prompt('Copy this link', STATE.health.tunnel_url); } }
    if (b.id === 'saveG') { b.classList.add('busy'); try { await post('/api/config/models', { roles: readModelRows($('#gm')) }); toast('Defaults saved'); refreshState(); } catch (er) { toast(er.message); } b.classList.remove('busy'); }
    if (b.id === 'out') { await api('/api/logout'); location.href = '/'; }
  };
}

// ---------------------------------------------------------------- router
async function route() {
  teardown(); const tok = ++VIEW; window.scrollTo(0, 0);
  const h = location.hash || '#/';
  try {
    if (h.startsWith('#/new')) await viewNew(tok);
    else if (h.startsWith('#/job/')) await viewJob(decodeURIComponent(h.slice(6)), tok);
    else if (h.startsWith('#/ops')) await viewJob('ops', tok, true);
    else if (h.startsWith('#/settings')) await viewSettings(tok);
    else await viewHome(tok);
  } catch (e) { if (tok === VIEW) $('#view').innerHTML = `<div class="empty">${esc(e.message === 'Failed to fetch' ? "Can't reach the Mac. It will retry when you reload." : e.message)}<br><a class="btn" href="#/">Back to videos</a></div>`; }
}
window.addEventListener('hashchange', route);
route();
