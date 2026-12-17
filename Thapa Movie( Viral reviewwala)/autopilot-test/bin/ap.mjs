#!/usr/bin/env node
// Tiny bridge so a stage agent can talk to the dashboard. Usage (from inside a job folder):
//   node ../../bin/ap.mjs note "text" | file <path> "label" | ask "question"
import path from 'node:path';
import fs from 'node:fs';
import { addEvent, getJob, saveJob, JOBS } from '../lib/core.mjs';

const jobId = process.env.AUTOPILOT_JOB || path.basename(process.cwd());
if (!fs.existsSync(path.join(JOBS, jobId, 'job.json'))) { console.error('not inside a job folder'); process.exit(1); }
const [cmd, a, b] = process.argv.slice(2);
if (cmd === 'note') addEvent(jobId, { type: 'note', text: String(a || '').slice(0, 500) });
else if (cmd === 'file') {
  const abs = path.resolve(process.cwd(), a || '');
  const rel = path.relative(path.join(JOBS, jobId), abs);
  if (rel.startsWith('..') || !fs.existsSync(abs)) { console.error('file must exist inside the job folder'); process.exit(1); }
  const j = getJob(jobId); j.files = (j.files || []).filter(f => f.path !== rel); j.files.push({ path: rel, label: b || path.basename(rel), at: new Date().toISOString() }); saveJob(j);
  addEvent(jobId, { type: 'file', path: rel, label: b || path.basename(rel) });
} else if (cmd === 'ask') {
  const j = getJob(jobId); j.question = String(a || '').slice(0, 1000); saveJob(j);
  addEvent(jobId, { type: 'question', text: j.question });
} else if (cmd === 'cmd') {
  // e.g. ap.mjs cmd retry build | ap.mjs cmd rerun_from assets | ap.mjs cmd pause
  const { pushCommand } = await import('../lib/core.mjs');
  const target = process.argv[5] || jobId;
  pushCommand(target, { type: a, stage: b, by: 'agent' });
} else { console.error('usage: note|file|ask|cmd'); process.exit(2); }
console.log('ok');
