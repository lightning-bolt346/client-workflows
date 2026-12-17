// Thapa Autopilot worker: advances jobs stage by stage, one heavy pipeline at a time, handles dashboard commands.
// Crash-safe: all state lives in jobs/<id>/job.json; on restart every "running" stage is simply re-run (stages are idempotent).
import fs from 'node:fs';
import { execSync } from 'node:child_process';
import path from 'node:path';
import { ROOT, STATE, STAGES, STAGE_IDS, listJobs, getJob, saveJob, addEvent, takeCommands, heartbeat, notify, config, jobDir, readJSON, freeGB, readEvents } from '../lib/core.mjs';
import { runAgent, isRunning, stopAgent, killOrphans } from '../lib/agent.mjs';
import { intake, compress, transcribe } from '../lib/stages.mjs';
import { buildLibraryIndex } from '../lib/library.mjs';

const log = (...a) => console.log(new Date().toISOString(), ...a);
let pipelineJob = null;            // job id whose stage is currently executing
const chatBusy = new Set();         // job ids with a chat agent running
const ingest = new Map();           // job id -> {running: Promise, again: bool}

const stageDef = id => STAGES.find(s => s.id === id);
const dashUrl = () => readJSON(path.join(STATE, 'tunnel.json'), {})?.url || 'http://127.0.0.1:4317';

function appendNotes(jobId, who, text) {
  fs.appendFileSync(path.join(jobDir(jobId), 'user_notes.md'), `\n## ${new Date().toISOString()} (${who})\n${text}\n`);
}

// ------------------------------------------------------------ agents with job context
function agent(job, o) {
  return runAgent({ jobId: job.id, cwd: job.kind === 'ops' ? ROOT : undefined, ...o });
}

function preflight(job, stage) {
  const chromeUp = () => { try { return !!execSync('pgrep -x "Google Chrome"', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch { return false; } };
  const needsChrome = stage === 'voice' || (job.links || []).some(u => /drive\.google\.com/.test(u));
  if (needsChrome && !chromeUp()) return 'Google Chrome is closed on the Mac. Open Chrome (with the Claude extension on), then press Retry.';
  const gb = freeGB(); if (gb < config().minFreeGB) return `Only ${gb.toFixed(0)} GB free on the Mac (need ${config().minFreeGB}). Free some space, then press Retry.`;
  return null;
}

const FRAMEIO = () => config().frameio;
async function uploadFrameio(job, relFile, label) {
  const abs = path.join(jobDir(job.id), relFile);
  if (!fs.existsSync(abs)) throw new Error(`upload: ${relFile} missing`);
  const f = FRAMEIO();
  const size = fs.statSync(abs).size;
  const name = `${job.id.split('_').slice(1, -1).join('_') || job.id} — ${label}${path.extname(relFile)}`;
  const r = await agent(job, { role: 'upload', sessionKey: `upload_${Date.now()}`, label: `Frame.io: ${label}`,
    prompt: `Upload ONE file to Frame.io with the Frame MCP tools (use ToolSearch "upload_media" / "get_upload_status" to load them; call mandatory_init first with include_accounts=false if the tools require it).
account_id: ${f.account_id}
folder_id: ${f.folder_id}
local_path: ${abs}
file_size: ${size}
name: ${name}
Call upload_media once (action="file"), save its upload_script to agent/upload.sh and run it with bash (timeout 600000 ms, re-run only failed parts). Then poll get_upload_status until upload_complete. Then read the file with read_assets action get_file and output exactly one line: FRAMEIO_URL: <its view_url>. Never create shares. Never call upload_media twice.` });
  const m = (r.text || '').match(/FRAMEIO_URL:\s*(\S+)/);
  if (!m) throw new Error('Frame.io upload did not return a link: ' + (r.text || '').slice(0, 300));
  const j = getJob(job.id); j.frameio = [...(j.frameio || []), { label, url: m[1], file: relFile, at: new Date().toISOString() }]; saveJob(j);
  addEvent(job.id, { type: 'frameio', label, url: m[1] });
  return m[1];
}

function jobBrief(job) {
  return `Job: "${job.title}"${job.type ? ` (type hint: ${job.type})` : ''}. Job folder = your cwd. User notes so far: see user_notes.md (if present).`;
}

const PROMPTS = {
  acut: job => `${jobBrief(job)}\nStage: acut. Follow ../../rules/PLAYBOOK.md section "acut" exactly. Raw clips are 01_raw/NN.mp4 with transcripts in 02_research. When finished, the files 05_edit/aroll.json, 05_edit/acut_report.md and 06_renders/acut_preview.mp4 must exist.`,
  voice: job => `${jobBrief(job)}\nStage: voice (A-cut is approved). Follow ../../rules/PLAYBOOK.md section "voice". Output: 04_audio/voice/voice_adobe.wav (48 kHz mono, same length as 04_audio/voice/voice_edit.wav, alignment checked).`,
  direction: job => `${jobBrief(job)}\nStage: direction. Follow ../../rules/PLAYBOOK.md section "direction". Read ../../rules/STYLE.md first. Outputs: 05_edit/DIRECTION.md and 05_edit/beats.csv. Be decisive and specific to this video.`,
  assets: job => `${jobBrief(job)}\nStage: assets. FIRST read 05_edit/DIRECTION.md and 05_edit/beats.csv (written by the direction stage; they say exactly which visuals are needed). Follow ../../rules/PLAYBOOK.md section "assets". Before finishing, list any beat whose asset is still missing in 02_research/sources.md under "MISSING". Library index: ../../state/library_index.json (READ-ONLY sources, copy what you use). User-provided assets: 03_assets/user/. Output: assets in 03_assets + 04_audio, logged in 02_research/sources.md.`,
  build: job => `${jobBrief(job)}\nStage: build. Follow ../../rules/PLAYBOOK.md section "build" and every rule in ../../rules/STYLE.md + the newest sections of ../../rules/LEARNINGS.md. Voice: 04_audio/voice/voice_adobe.wav. Do all pre-render checks. Output: everything ready + 05_edit/RENDER.md with exact commands for one full render into 06_renders/ and a final file in 07_export/.`,
  render: job => `${jobBrief(job)}\nStage: render. Run the commands in 05_edit/RENDER.md exactly, then the loudness fix and check from ../../rules/PLAYBOOK.md section "render". If a command fails, report the exact error and stop (do not improvise edits).`,
  learn: job => `${jobBrief(job)}\nStage: wrapup. Read user_notes.md. Append any NEW lasting lesson (not already in ../../rules/LEARNINGS.md) under a heading "## ${new Date().toISOString().slice(0, 10)} autopilot: ${job.title}". If there is nothing new, write nothing. Reply with the lines you added.`,
};

function postChecks(job, stageId) {
  if (getJob(job.id).question) { const e = new Error('Waiting for your answer'); e.question = true; throw e; }
  for (const f of EXPECT[stageId] || []) if (!fs.existsSync(path.join(jobDir(job.id), f))) throw new Error(`${stageDef(stageId).label}: expected output ${f} is missing`);
}

const EXTRA_ARGS = { voice: ['--chrome'] }; // stages that drive the user's Chrome (Claude in Chrome)

const EXPECT = { // files a stage must leave behind
  acut: ['05_edit/aroll.json', '06_renders/acut_preview.mp4'],
  voice: ['04_audio/voice/voice_adobe.wav'],
  direction: ['05_edit/DIRECTION.md'],
  build: ['05_edit/RENDER.md'],
};

async function runStage(job, stageId) {
  const J = jobDir(job.id);
  const ctx = { agent: o => agent(job, o), queueTranscribe: () => queueIngest(job.id) };
  switch (stageId) {
    case 'intake': return intake(job, ctx);
    case 'compress': return compress(job, ctx);
    case 'transcribe': return withIngestLock(job.id, () => transcribe(getJob(job.id)));
    case 'deliver': {
      const exp = path.join(J, '07_export');
      const f = fs.readdirSync(exp).filter(n => /\.mp4$/i.test(n)).map(n => ({ n, t: fs.statSync(path.join(exp, n)).mtimeMs })).sort((a, b) => b.t - a.t)[0];
      if (!f) throw new Error('No export in 07_export to upload');
      const v = (getJob(job.id).revisions || []).length + 1;
      const url = await uploadFrameio(job, `07_export/${f.n}`, `v${v}`);
      notify(`Thapa: ${job.title} v${v} ready for review`, url, dashUrl());
      return;
    }
    case 'wrapup': {
      await agent(job, { role: 'learn', sessionKey: 'learn', label: 'Save lessons', prompt: PROMPTS.learn(job) });
      cleanupJob(job);
      return;
    }
    default: {
      const def = stageDef(stageId);
      const resume = !!(getJob(job.id).sessions || {})[stageId];
      const extra = stageId === 'voice' ? ' Use Claude in Chrome (the user is signed in to Adobe there). Several browsers may be connected: call list_connected_browsers and select_browser for the macOS browser on THIS Mac (never the Windows one) without asking.' : '';
      const r = await agent(job, { role: def.role, sessionKey: stageId, resume, label: def.label, prompt: PROMPTS[stageId](job) + extra, extraArgs: EXTRA_ARGS[stageId] });
      if (r.limited) { const e = new Error('Usage limit reached'); e.limited = true; throw e; }
      if (!r.ok) throw new Error(`${def.label} agent failed: ${(r.text || r.stderr || '').slice(0, 600)}`);
      postChecks(job, stageId);
      if (stageId === 'acut') {
        try { await uploadFrameio(job, '06_renders/acut_preview.mp4', 'A-cut'); }
        catch (e) { addEvent(job.id, { type: 'note', text: 'Frame.io upload of the A-cut failed; you can watch it on the dashboard. ' + e.message.slice(0, 200) }); }
        notify(`Thapa: A-cut ready — ${job.title}`, 'Approve it on the dashboard', dashUrl());
      }
    }
  }
}

// All whisper runs for a job go through one chain, so the background run (during compression) and the
// transcribe stage never overlap. Background requests are coalesced: at most one queued behind the running one.
function withIngestLock(jobId, fn) {
  const q = ingest.get(jobId) || { chain: Promise.resolve(), pending: false };
  ingest.set(jobId, q);
  const p = q.chain.then(fn, fn);
  q.chain = p.catch(() => {});
  return p;
}
function queueIngest(jobId) {
  const q = ingest.get(jobId) || { chain: Promise.resolve(), pending: false };
  ingest.set(jobId, q);
  if (q.pending) return;
  q.pending = true;
  withIngestLock(jobId, () => { q.pending = false; return transcribe(getJob(jobId)); })
    .catch(e => addEvent(jobId, { type: 'note', text: 'background transcription (will retry in the transcribe step): ' + e.message.slice(0, 200) }));
}

function cleanupJob(job) {
  // Move bulky media to the macOS Trash (recoverable). Keeps exports, docs, transcripts, edit code.
  const J = jobDir(job.id); const trash = path.join(process.env.HOME, '.Trash', `autopilot_${job.id}`);
  fs.mkdirSync(trash, { recursive: true });
  let moved = 0;
  for (const sub of ['00_inbox', '01_raw', '06_renders']) {
    const d = path.join(J, sub); if (!fs.existsSync(d)) continue;
    for (const f of fs.readdirSync(d)) {
      const p = path.join(d, f);
      const st = fs.lstatSync(p);
      if (st.isSymbolicLink()) { fs.unlinkSync(p); continue; }   // links to user folders: only the link goes
      if (st.isFile() && st.size > 5e6) { fs.mkdirSync(path.join(trash, sub), { recursive: true }); fs.renameSync(p, path.join(trash, sub, f)); moved += st.size; }
    }
  }
  addEvent(job.id, { type: 'note', text: `Cleanup: moved ${(moved / 1e9).toFixed(1)} GB of raw/render media to the Trash (recoverable). Export, docs and edit files kept.` });
}

// ------------------------------------------------------------ commands from the dashboard
function resetFrom(job, stageId) {
  const i = STAGE_IDS.indexOf(stageId); if (i < 0) return;
  for (const s of STAGE_IDS.slice(i)) job.stages[s] = { status: 'pending', attempts: 0 };
  job.current = stageId; job.status = 'queued'; job.error = null;
}

async function handleCommands(job) {
  for (const c of takeCommands(job.id)) {
    job = getJob(job.id);
    log(job.id, 'cmd', c.type, c.stage || '');
    switch (c.type) {
      case 'pause': job.paused = true; stopAgent(job.id); addEvent(job.id, { type: 'system', text: 'Paused.' }); break;
      case 'resume': job.paused = false; job.waitUntil = null; addEvent(job.id, { type: 'system', text: 'Resumed.' }); break;
      case 'retry': if (c.stage && job.stages[c.stage]) { job.stages[c.stage] = { status: 'pending', attempts: 0 }; job.current = c.stage; job.status = 'queued'; job.error = null; job.question = null; job.paused = false; addEvent(job.id, { type: 'system', text: `Retrying ${c.stage}.` }); } break;
      case 'rerun_from': if (job.stages[c.stage]) { resetFrom(job, c.stage); job.paused = false; addEvent(job.id, { type: 'system', text: `Re-running from ${c.stage}.` }); } break;
      case 'skip': if (job.stages[c.stage]) { job.stages[c.stage].status = 'skipped'; if (job.current === c.stage) advance(job); addEvent(job.id, { type: 'system', text: `Skipped ${c.stage}.` }); } break;
      case 'stop_after': job.stopAfter = c.stage || null; addEvent(job.id, { type: 'system', text: c.stage ? `Will pause after "${stageDef(c.stage)?.label}".` : 'Pause-after cleared.' }); break;
      case 'set_models': job.modelOverrides = c.overrides || {}; addEvent(job.id, { type: 'system', text: 'Model settings updated for this job.' }); break;
      case 'add_links': {
        job.links = [...(job.links || []), ...(c.links || [])];
        const early = STAGE_IDS.indexOf(job.current) <= STAGE_IDS.indexOf('acut') || job.status === 'draft';
        if (early) { if (job.stages.intake.status !== 'pending') resetFrom(job, 'intake'); addEvent(job.id, { type: 'system', text: `New raw footage added${c.links?.length ? ` (${c.links.length} link(s))` : ''}; re-running from download.` }); }
        else { job.pendingChat = [...(job.pendingChat || []), `The user added raw footage${c.links?.length ? ': ' + c.links.join(' ') : ' (uploaded into 00_inbox/)'}. The A-cut is already past; ask the user (ap.mjs ask) whether to redo the A-cut with it or use it only as extra material.`]; }
        break;
      }
      case 'approve_acut':
        if (job.current === 'acut_review') { job.stages.acut_review.status = 'done'; advance(job); addEvent(job.id, { type: 'system', text: '✅ A-cut approved. Continuing.' }); }
        break;
      case 'approve_final':
        if (job.current === 'review') { job.stages.review.status = 'done'; advance(job); addEvent(job.id, { type: 'system', text: '✅ Final approved. Wrapping up.' }); }
        break;
      case 'request_changes': {
        const note = (c.text || '').trim(); if (!note) break;
        appendNotes(job.id, 'change request', note);
        job.revisions = [...(job.revisions || []), { at: new Date().toISOString(), note, stage: job.current }];
        addEvent(job.id, { type: 'user', text: `Change request: ${note}` });
        if (job.current === 'acut_review') { job.stages.acut.status = 'pending'; job.stages.acut.attempts = 0; job.current = 'acut'; job.stages.acut_review.status = 'pending'; job.pendingFix = note; }
        else if (job.current === 'review') { job.current = 'fix'; job.pendingFix = note; job.stages.review.status = 'pending'; }
        else { job.pendingChat = [...(job.pendingChat || []), `(change request) ${note}`]; }
        job.status = 'queued';
        break;
      }
      case 'answer': {
        appendNotes(job.id, 'answer', c.text || ''); addEvent(job.id, { type: 'user', text: c.text });
        const q = job.question; job.question = null; job.paused = false;
        if (job.stages[job.current]?.status === 'waiting_user') { job.stages[job.current].status = 'pending'; job.pendingFix = `The user answered your question "${q}": ${c.text}`; }
        break;
      }
      case 'chat': {
        appendNotes(job.id, 'chat', c.text || ''); addEvent(job.id, { type: 'user', text: c.text });
        job.pendingChat = [...(job.pendingChat || []), c.text];
        break;
      }
      case 'cancel': stopAgent(job.id); job.status = 'cancelled'; job.paused = true; addEvent(job.id, { type: 'system', text: 'Job cancelled (files kept).' }); break;
    }
    saveJob(job);
  }
}

function advance(job) {
  const i = STAGE_IDS.indexOf(job.current);
  if (job.stopAfter && job.stopAfter === job.current) { job.paused = true; job.stopAfter = null; addEvent(job.id, { type: 'system', text: `Paused after "${stageDef(job.current)?.label}" as you asked. Press Resume to continue.` }); }
  let n = i + 1;
  while (n < STAGE_IDS.length && ['done', 'skipped'].includes(job.stages[STAGE_IDS[n]].status)) n++;
  if (n >= STAGE_IDS.length) { job.current = 'finished'; job.status = 'done'; addEvent(job.id, { type: 'system', text: '🎬 Job finished.' }); return; }
  job.current = STAGE_IDS[n]; job.status = 'queued';
}

// ------------------------------------------------------------ chat (Claude-Code-like, per job)
async function runChat(job) {
  const msgs = job.pendingChat || []; if (!msgs.length) return;
  job.pendingChat = []; job.chatAcked = 0; saveJob(job);
  chatBusy.add(job.id);
  try {
    const isOps = job.kind === 'ops';
    const prompt = isOps
      ? `Message from the user on the Autopilot dashboard (ops console; cwd = the autopilot app folder; jobs are in jobs/):\n\n${msgs.join('\n\n')}\n\nAnswer briefly. You may inspect and fix the platform itself (lib/, worker/, app/), but never touch anything outside this folder except reading. After changing platform code, tell the user that the service restarts automatically (launchd) and run: launchctl kickstart -k gui/$(id -u)/com.thapa.autopilot.worker (or .web).`
      : `Message from the user on the dashboard about this job (current stage: ${job.current}, status: ${job.status}):\n\n${msgs.join('\n\n')}\n\nAnswer briefly like a senior editor. You may inspect files and make changes inside this job folder. To change the pipeline flow use: node ../../bin/ap.mjs cmd <retry|rerun_from|skip|pause|resume> <stage>. If the user uploaded assets, they are in 03_assets/user/. Do not start a full render here; if a re-render is needed, use: node ../../bin/ap.mjs cmd rerun_from render.`;
    await agent(job, { role: 'chat', sessionKey: 'chat', resume: true, label: 'Chat', prompt });
  } finally { chatBusy.delete(job.id); }
}

// ------------------------------------------------------------ main loop
async function step(job) {
  const def = stageDef(job.current);
  if (job.current === 'fix') {  // revision after a final review
    pipelineJob = job.id;
    try {
      const r = await agent(job, { role: 'fix', sessionKey: 'build', resume: true, label: 'Apply change request',
        prompt: `${jobBrief(job)}\nThe user requested changes after watching the render:\n\n${job.pendingFix}\n\nFollow ../../rules/PLAYBOOK.md section "fix". Update 05_edit/RENDER.md for one new render.` });
      job = getJob(job.id);
      if (!r.ok) throw new Error('fix agent failed: ' + (r.text || '').slice(0, 300));
      job.pendingFix = null; for (const s of ['render', 'deliver', 'review']) job.stages[s] = { status: 'pending', attempts: 0 };
      job.current = 'render'; saveJob(job);
    } catch (e) { job = getJob(job.id); job.status = 'needs_you'; job.error = e.message; saveJob(job); addEvent(job.id, { type: 'error', text: e.message }); }
    finally { pipelineJob = null; }
    return;
  }
  if (!def) return;
  const st = job.stages[job.current];
  if (def.kind === 'gate') {
    if (job.autoApprove) { st.status = 'done'; addEvent(job.id, { type: 'system', text: `✅ Auto-approved (${def.id === 'acut_review' ? 'A-cut' : 'final'}): auto-approve is on for this job.` }); notify(def.id === 'acut_review' ? 'A-cut auto-approved' : 'Final video ready', job.title); advance(job); saveJob(job); return; }
    if (st.status !== 'waiting') { st.status = 'waiting'; job.status = 'waiting'; saveJob(job); addEvent(job.id, { type: 'gate', stage: def.id, text: def.id === 'acut_review' ? 'A-cut ready. Watch it, then Approve or Request changes.' : 'Final video ready. Approve or Request changes.' }); }
    return;
  }
  if (['done', 'skipped'].includes(st.status)) { advance(job); saveJob(job); return; }
  if (st.status === 'failed' || st.status === 'waiting_user') return;
  if (def.id === 'intake' || def.id === 'voice') {   // $0 preflight: fail early with a clear question instead of mid-way
    const pf = preflight(job, def.id);
    if (pf) { job.status = 'needs_you'; job.question = pf; job.stages[def.id].status = 'waiting_user'; saveJob(job); addEvent(job.id, { type: 'question', text: pf }); notify('Thapa Autopilot needs you', pf); return; }
  }
  pipelineJob = job.id;
  st.status = 'running'; st.attempts = (st.attempts || 0) + 1; st.started = new Date().toISOString();
  job.status = 'running'; saveJob(job);
  addEvent(job.id, { type: 'stage', stage: def.id, text: `▶ ${def.label}${st.attempts > 1 ? ` (attempt ${st.attempts})` : ''}` });
  try {
    if (job.pendingFix && def.kind === 'agent') {
      appendNotes(job.id, 'fix for this stage', job.pendingFix);
      const r = await agent(job, { role: 'fix', sessionKey: def.id, resume: true, label: `${def.label} (changes)`,
        prompt: `${jobBrief(job)}\nRedo stage "${def.id}" with this from the user:\n\n${job.pendingFix}\n\nKeep everything else. Same outputs as before (see ../../rules/PLAYBOOK.md section "${def.id}").${def.id === 'voice' ? ' Use Claude in Chrome: list_connected_browsers, then select_browser for the macOS browser on THIS Mac.' : ''}`, extraArgs: EXTRA_ARGS[def.id] });
      if (!r.ok) throw new Error(`${def.label} (changes) failed: ${(r.text || '').slice(0, 400)}`);
      const j2 = getJob(job.id); j2.pendingFix = null; saveJob(j2);
      postChecks(job, def.id);
      if (def.id === 'acut') await uploadFrameio(getJob(job.id), '06_renders/acut_preview.mp4', `A-cut r${(j2.revisions || []).length}`).catch(e => addEvent(job.id, { type: 'note', text: 'Frame.io upload failed: ' + e.message.slice(0, 200) }));
    } else {
      await runStage(job, def.id);
    }
    job = getJob(job.id); job.stages[def.id].status = 'done'; job.stages[def.id].ended = new Date().toISOString(); job.error = null;
    addEvent(job.id, { type: 'stage_done', stage: def.id, text: `✓ ${def.label}` });
    advance(job); saveJob(job);
  } catch (e) {
    job = getJob(job.id); const s = job.stages[def.id];
    if (e.limited) { s.status = 'pending'; s.attempts--; job.waitUntil = new Date(Date.now() + 20 * 60e3).toISOString(); job.status = 'waiting_limit'; addEvent(job.id, { type: 'system', text: 'Claude usage limit reached; retrying in 20 min.' }); }
    else if (e.question) { s.status = 'waiting_user'; job.status = 'needs_you'; notify(`Thapa: question on ${job.title}`, job.question || '', dashUrl()); }
    else if (job.paused) { s.status = 'pending'; s.attempts--; }
    else if (s.attempts <= config().retries) { s.status = 'pending'; job.waitUntil = new Date(Date.now() + 30e3 * s.attempts).toISOString(); addEvent(job.id, { type: 'error', text: `${def.label}: ${e.message.slice(0, 900)} — retrying.` }); }
    else if (!s.debugged && def.kind !== 'gate') {
      s.debugged = true; s.status = 'pending'; saveJob(job);
      addEvent(job.id, { type: 'error', text: `${def.label} failed ${s.attempts}x. Asking Claude to diagnose.` });
      const r = await agent(job, { role: 'fix', sessionKey: `debug_${def.id}`, label: `Debug ${def.label}`,
        prompt: `Pipeline stage "${def.id}" keeps failing in this job folder. Error:\n${e.message.slice(0, 3000)}\n\nDiagnose and fix the cause INSIDE this job folder (bad input file, missing asset, wrong path, broken script copy). Do not edit ../../lib, ../../worker or anything in "Long form". If it cannot be fixed without the user (login, missing footage, Google quota), run node ../../bin/ap.mjs ask "<what you need>". Reply with what you found.` });
      job = getJob(job.id); job.stages[def.id].attempts = 0;
      if (job.question) { job.stages[def.id].status = 'waiting_user'; job.status = 'needs_you'; }
    } else {
      s.status = 'failed'; job.status = 'needs_you'; job.error = e.message;
      addEvent(job.id, { type: 'error', text: `${def.label} failed: ${e.message.slice(0, 1200)}` });
      notify(`Thapa: ${job.title} needs you`, `${def.label} failed`, dashUrl());
    }
    saveJob(job);
  } finally { pipelineJob = null; }
}

async function tick() {
  heartbeat('worker', { pipelineJob, chats: [...chatBusy] });
  const jobs = listJobs();
  for (const j of jobs) await handleCommands(j);
  for (const j0 of listJobs()) {
    const j = getJob(j0.id);
    // instant $0 status reply while an agent is busy on this job (the real chat answer follows when it is free)
    if (j.pendingChat?.length && isRunning(j.id) && (j.chatAcked || 0) < j.pendingChat.length) {
      const inbox = path.join(jobDir(j.id), '00_inbox');
      const vids = fs.existsSync(inbox) ? fs.readdirSync(inbox).filter(f => /\.(mp4|mov|mkv|m4v)$/i.test(f) && !f.startsWith('.')).length : 0;
      const man = path.join(inbox, '.drive_manifest.tsv');
      const total = fs.existsSync(man) ? fs.readFileSync(man, 'utf8').split('\n').filter(l => /\tvideo/.test(l)).length : 0;
      const evp = path.join(jobDir(j.id), 'events.jsonl'); const last = readEvents(j.id, Math.max(0, (fs.existsSync(evp) ? fs.statSync(evp).size : 0) - 30000)).events.filter(e => e && e.t).filter(e => ['tool', 'note', 'assistant'].includes(e.type)).slice(-1)[0];
      const ago = last ? Math.round((Date.now() - Date.parse(last.t)) / 60e3) : '?';
      addEvent(j.id, { type: 'assistant', role: 'status', text: `Still working: ${stageDef(j.current)?.label || j.current}.${j.current === 'intake' && total ? ` Raw videos in: ${vids} of ${total}.` : ''} Last activity ${ago} min ago. Your message is queued; the agent answers it when this step finishes.` });
      j.chatAcked = j.pendingChat.length; saveJob(j);
    }
    if (j.pendingChat?.length && !chatBusy.has(j.id) && !isRunning(j.id) && chatBusy.size < 2) runChat(j).catch(e => addEvent(j.id, { type: 'error', text: 'chat: ' + e.message }));
  }
  if (pipelineJob) return;
  const now = Date.now();
  const next = listJobs().filter(j => j.kind !== 'ops' && !j.paused && !['done', 'cancelled'].includes(j.status) && j.current !== 'finished'
    && !(j.waitUntil && Date.parse(j.waitUntil) > now) && !chatBusy.has(j.id) && !isRunning(j.id))
    .sort((a, b) => a.created.localeCompare(b.created))
    .find(j => { const st = j.stages[j.current]; return j.current === 'fix' || (st && !['failed', 'waiting_user'].includes(st.status) && !(stageDef(j.current)?.kind === 'gate' && st.status === 'waiting')); });
  if (next) step(next).catch(e => { log('step crash', e); pipelineJob = null; });
}

// startup guard: only ONE worker may ever run (two workers = duplicate downloads, encodes and agent spend)
{
  const lock = path.join(STATE, 'worker.lock');
  const other = parseInt(fs.existsSync(lock) ? fs.readFileSync(lock, 'utf8') : '');
  let alive = false; if (other && other !== process.pid) { try { process.kill(other, 0); alive = true; } catch {} }
  if (alive) { console.error(`another worker (pid ${other}) is running; exiting`); process.exit(0); }
  fs.writeFileSync(lock, String(process.pid));
}
// startup: any stage left "running" by a crash goes back to pending
for (const j of listJobs()) {
  let changed = false;
  for (const s of Object.values(j.stages || {})) if (s.status === 'running') { s.status = 'pending'; s.attempts = Math.max(0, (s.attempts || 1) - 1); changed = true; }
  if (changed) { j.status = 'queued'; saveJob(j); addEvent(j.id, { type: 'system', text: 'Worker restarted; resuming the interrupted stage.' }); }
}
try { buildLibraryIndex(); } catch (e) { log('library index', e.message); }
setInterval(() => { try { buildLibraryIndex(); } catch {} }, 6 * 3600e3);
log('worker up, root', ROOT); { const n = killOrphans(); if (n) log(`stopped ${n} leftover agent(s) from the previous worker`); }
let ticking = false;
setInterval(async () => { if (ticking) return; ticking = true; try { await tick(); } catch (e) { log('tick', e); } finally { ticking = false; } }, 2000);
process.on('unhandledRejection', e => log('unhandled', e));
