// Runs headless Claude Code (`claude -p`, stream-json) inside a job folder and mirrors its stream into events.jsonl.
// Uses the user's existing Claude Code login. Sessions are resumable (--resume) so fixes don't rebuild context.
import { spawn } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { ROOT, addEvent, config, getJob, saveJob } from './core.mjs';

export const CLAUDE = process.env.CLAUDE_BIN || path.join(process.env.HOME, '.local/bin/claude');
const BUDGET = { acut: 1.5, voice: 1.2, direction: 1.5, assets: 2.5, build: 6, render: 0.6, upload: 0.4, learn: 0.8, chat: 0.6, fix: 2.5, doc: 0.3, fetch: 2 };
const running = new Map(); // jobId -> child

const SYSTEM = fs.readFileSync(path.join(ROOT, 'rules', 'AGENT_SYSTEM.md'), 'utf8');

const short = (s, n = 400) => { s = typeof s === 'string' ? s : JSON.stringify(s); return s.length > n ? s.slice(0, n) + ' …' : s; };

export function roleModel(job, role) {
  const c = config();
  const r = { ...(c.roles[role] || c.roles.chat), ...((job.modelOverrides || {})[role] || {}) };
  // Hard guard from the user's rules: Opus only at low effort; Haiku never for creative roles.
  if (/opus/.test(r.model)) r.effort = 'low';
  if (/haiku/.test(r.model) && ['direction', 'build', 'acut', 'chat', 'learn', 'assets', 'fix'].includes(role)) r.model = 'claude-sonnet-5-5';
  return r;
}

export function isRunning(jobId) { return running.has(jobId); }
export function stopAgent(jobId) { const c = running.get(jobId); if (c) { try { process.kill(-c.pid, 'SIGTERM'); } catch { c.kill('SIGTERM'); } } }

/**
 * @param {object} o {jobId, role, prompt, sessionKey (where to store/resume the session), resume (bool), cwd, label}
 */
export function runAgent(o) {
  const job = getJob(o.jobId);
  const { model, effort } = roleModel(job, o.role);
  const cwd = o.cwd || path.join(ROOT, 'jobs', o.jobId);
  const args = ['-p', o.prompt, '--model', model, '--effort', effort, '--output-format', 'stream-json', '--verbose',
    '--permission-mode', 'bypassPermissions', '--append-system-prompt', SYSTEM, '--add-dir', path.join(ROOT, 'rules'), path.join(ROOT, 'engine'),
    path.join(ROOT, '..', 'Long form', '_library')];
  // Hard dollar cap per run so a stuck agent can't burn credits (config.budgets overrides).
  const cap = (config().budgets || {})[o.role] ?? BUDGET[o.role] ?? 1.5;
  args.push('--max-budget-usd', String(cap));
  if (o.extraArgs) args.push(...o.extraArgs);
  const prev = o.resume && job.sessions?.[o.sessionKey];
  if (prev) args.push('--resume', prev);
  const pidDir = path.join(ROOT, 'state', 'agents');
  for (const f of fs.existsSync(pidDir) ? fs.readdirSync(pidDir) : []) {
    if (fs.readFileSync(path.join(pidDir, f), 'utf8').trim() !== o.jobId) continue;
    try { process.kill(parseInt(f), 0); return Promise.resolve({ ok: false, code: -1, text: 'another agent is already running for this job; not starting a second one', limited: false, stderr: '' }); }
    catch { fs.rmSync(path.join(pidDir, f), { force: true }); }
  }
  addEvent(o.jobId, { type: 'agent_start', role: o.role, model, effort, label: o.label || o.role, resumed: !!prev });

  return new Promise(resolve => {
    const child = spawn(CLAUDE, args, { cwd, detached: true, env: { ...process.env, AUTOPILOT_JOB: o.jobId }, stdio: ['ignore', 'pipe', 'pipe'] });
    running.set(o.jobId, child);
    // remember the agent so a restarted worker can stop it (no orphan agents running twice)
    fs.mkdirSync(path.join(ROOT, 'state', 'agents'), { recursive: true });
    fs.writeFileSync(path.join(ROOT, 'state', 'agents', `${child.pid}.pid`), o.jobId);
    let buf = '', sessionId = prev || null, result = null, stderr = '';
    child.stdout.on('data', d => {
      buf += d.toString();
      let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i); buf = buf.slice(i + 1);
        if (!line.trim()) continue;
        let m; try { m = JSON.parse(line); } catch { continue; }
        if (m.session_id) sessionId = m.session_id;
        if (m.type === 'assistant') {
          for (const b of m.message?.content || []) {
            if (b.type === 'text' && b.text.trim()) addEvent(o.jobId, { type: 'assistant', role: o.role, text: b.text });
            else if (b.type === 'tool_use') addEvent(o.jobId, { type: 'tool', role: o.role, name: b.name, input: short(b.input?.command || b.input?.description || b.input?.file_path || b.input, 300) });
          }
        } else if (m.type === 'user') {
          for (const b of m.message?.content || []) {   // log short successful results too (click/wait script answers) so failures are diagnosable
            if (b.type !== 'tool_result' || b.is_error) continue;
            const t = Array.isArray(b.content) ? b.content.map(x => x.text || '').join(' ') : String(b.content || '');
            if (/^(OK|SKIP|GO|BUSY|WAITING|STALLED|SIZE_MISMATCH|NOT_STARTED|CLICKED|CLICKED_ANYWAY|NO_ROW|NO_BUTTON)\b/m.test(t.trim())) addEvent(o.jobId, { type: 'result', role: o.role, text: short(t.trim().split('\n')[0], 160) });
          }
          for (const b of m.message?.content || []) if (b.type === 'tool_result' && b.is_error) addEvent(o.jobId, { type: 'tool_error', role: o.role, text: short(Array.isArray(b.content) ? b.content.map(x => x.text || '').join(' ') : b.content, 300) });
        } else if (m.type === 'result') {
          result = m;
        } else if (m.type === 'rate_limit_event' && m.rate_limit_info?.status && m.rate_limit_info.status !== 'allowed') {
          addEvent(o.jobId, { type: 'system', text: `Usage limit: ${m.rate_limit_info.status}${m.rate_limit_info.resetsAt ? ' — resets ' + new Date(m.rate_limit_info.resetsAt * 1000).toLocaleString() : ''}` });
        }
      }
    });
    child.stderr.on('data', d => { stderr += d.toString(); if (stderr.length > 20000) stderr = stderr.slice(-20000); });
    child.on('close', code => {
      running.delete(o.jobId); fs.rmSync(path.join(ROOT, 'state', 'agents', `${child.pid}.pid`), { force: true });
      const j = getJob(o.jobId);
      if (sessionId) { j.sessions = j.sessions || {}; j.sessions[o.sessionKey] = sessionId; }
      if (result) {
        const u = result.usage || {};
        const acc = (j.usage[o.role] = j.usage[o.role] || { runs: 0, cost: 0, input: 0, output: 0, cacheRead: 0 });
        acc.runs++; acc.cost += result.total_cost_usd || 0; acc.input += (u.input_tokens || 0) + (u.cache_creation_input_tokens || 0);
        acc.output += u.output_tokens || 0; acc.cacheRead += u.cache_read_input_tokens || 0;
      }
      saveJob(j);
      const ok = code === 0 && result && !result.is_error && result.subtype === 'success';
      const limited = /usage limit|rate limit|limit reached|resets? at/i.test((result?.result || '') + stderr);
      addEvent(o.jobId, { type: 'agent_end', role: o.role, ok, code, cost: result?.total_cost_usd, turns: result?.num_turns, text: ok ? short(result.result, 1500) : short(result?.result || stderr || `exit ${code}`, 800) });
      resolve({ ok, code, sessionId, text: result?.result || '', limited, stderr });
    });
  });
}

// Called once when the worker starts: stop agents left over from a previous worker process.
export function killOrphans() {
  const d = path.join(ROOT, 'state', 'agents'); if (!fs.existsSync(d)) return 0; let n = 0;
  for (const f of fs.readdirSync(d)) { const pid = parseInt(f); try { process.kill(-pid, 'SIGTERM'); n++; } catch { try { process.kill(pid, 'SIGTERM'); n++; } catch {} } fs.rmSync(path.join(d, f), { force: true }); }
  return n;
}
