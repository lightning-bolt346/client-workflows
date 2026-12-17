// Keeps a Cloudflare tunnel to the dashboard alive and records its public URL in state/tunnel.json.
// Default: a free "quick tunnel" (no account; the URL changes when the tunnel restarts — the new URL is pushed to the phone if ntfy is set).
// If state/tunnel_token.txt exists (named tunnel from a free Cloudflare account), that is used instead and the URL is fixed.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, STATE, writeJSON, readJSON, notify, config } from '../lib/core.mjs';

const BIN = path.join(ROOT, 'tools', 'cloudflared');
const tokenFile = path.join(STATE, 'tunnel_token.txt');
const fixedUrl = path.join(STATE, 'tunnel_fixed_url.txt');

function start() {
  const port = config().port;
  const token = fs.existsSync(tokenFile) ? fs.readFileSync(tokenFile, 'utf8').trim() : '';
  const args = token ? ['tunnel', '--no-autoupdate', 'run', '--token', token]
    : ['tunnel', '--no-autoupdate', '--url', `http://127.0.0.1:${port}`];
  const ch = spawn(BIN, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  if (token && fs.existsSync(fixedUrl)) writeJSON(path.join(STATE, 'tunnel.json'), { url: fs.readFileSync(fixedUrl, 'utf8').trim(), at: new Date().toISOString(), kind: 'named' });
  const onLine = d => {
    const s = d.toString(); process.stdout.write(s);
    const m = s.match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com/);
    if (m) {
      const prev = readJSON(path.join(STATE, 'tunnel.json'))?.url;
      writeJSON(path.join(STATE, 'tunnel.json'), { url: m[0], at: new Date().toISOString(), kind: 'quick' });
      if (prev !== m[0]) notify('Thapa Autopilot link', `New dashboard link: ${m[0]}`, m[0]);
    }
  };
  ch.stdout.on('data', onLine); ch.stderr.on('data', onLine);
  ch.on('close', code => { console.log('cloudflared exited', code, '- restarting in 10 s'); setTimeout(start, 10e3); });
}
start();
