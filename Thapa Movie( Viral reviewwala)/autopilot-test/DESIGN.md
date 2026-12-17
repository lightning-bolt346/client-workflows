# Thapa Autopilot (TEST) — design contract

Status: draft for the user's approval, 2026-12-09. Nothing is built yet.
Scope: Viral Reviewwala long-form only. A test. If it fails, delete this folder and nothing else changes.

## 1. Isolation rules (the point of this test)
The manual pipeline (Claude Code chat + `Long form/` + `lf.py` + the `longform-commentary-edit` skill) must keep working exactly as today.

| Never touched by autopilot | Autopilot uses instead |
|---|---|
| `Long form/` docs (CLAUDE.md, STYLE, PLAYBOOK, LEARNINGS, CLIENT, _TEMPLATE) | Read-only. Its own merged copies live in `autopilot-test/rules/` |
| `Long form/projects/`, `Long form/export/`, `raw videos/` | Its own `autopilot-test/jobs/<date>_<slug>/` |
| `~/.agents/skills/*` (incl. longform-commentary-edit, lf.py) | Pinned copies in `autopilot-test/engine/` (lf.py, make_acut.py, house Remotion components) |
| `Long form/_library/` | Read-only source; new downloads go to `autopilot-test/library/` |
| Global settings, MCP config, hooks, `sync-ai` | Nothing global is installed or changed. No new skill in the hub |
| The user's Chrome profile | Adobe step uses its own browser profile under `autopilot-test/.browser/` |
| `lf progress` port 8765 | Dashboard on 127.0.0.1:4317 |
| Mac power settings | Changed only after the user says yes (needed for trips, not for the at-home test) |

Uninstall = stop the service, delete `autopilot-test/`, remove its one launchd plist.

## 2. Pieces
1. **Dashboard** (`app/`, Next.js, localhost:4317): new job (Drive links or upload + brief doc), live stage log, A-cut approval, Frame.io link, Approve / Request changes, chat box per job, health page, Pre-flight button, usage per stage.
2. **Worker** (`worker/`, Node, one launchd service): reads the job queue (SQLite in `jobs/queue.db`), runs one stage at a time, one video at a time, writes `jobs/<job>/state.json` after every stage, retries, alerts.
3. **Stages** (`stages/`): plain scripts for heavy work; `claude -p` (headless Claude Code, run with cwd = the job folder) for judgement. Sessions are resumed (`--resume`) for fixes, so context is not rebuilt.
4. **Rules** (`rules/`): ONE merged `STYLE.md` + `PLAYBOOK.md` + `LEARNINGS.md` built from the current Long form docs and the last two approved videos (Avengers, Godzilla). Snapshot, refreshed only on purpose.

## 3. Stages
| # | Stage | Done by | Gate |
|---|---|---|---|
| 1 | Download (rclone, Drive) one file at a time | script | free-space check first |
| 2 | Compress 4K HEVC 10-bit ~36 Mbps, verify (duration, frames, SSIM >= 0.985), then delete original | script | verify pass |
| 3 | Transcribe (mlx_whisper + gap fill), in parallel with 2 | script | no speech gap > 1.5 s |
| 4 | Brief -> `brief_rules.md` checklist; A-cut (make_acut.py); missing-words diff vs script | Sonnet + script | **user approves A-cut** |
| 5 | Adobe Podcast Enhance on the approved A-cut (saved-login browser script) | script | alignment 0 ms |
| 6 | DIRECTION.md (one visual idea, chapter taglines, hook per brief), shot picks from contact sheets | **Opus** (setting) | contact sheet of every insert |
| 7 | Assets: trailers, posters, cast (checked against web photos), Epidemic music/SFX (earshot) | Sonnet + scripts | |
| 8 | Timeline + graphics; checks while placing | Sonnet + scripts | pre-render contact sheet + gfx stills |
| 9 | Render once, loudness fix (-14 LUFS, TP <= -1) | script | numbers pass |
| 10 | Upload to Frame.io "Thapa Movie Reviewer", link on dashboard | script | |
| 11 | User notes -> fix (resumed session) -> re-upload | Sonnet | user approves |
| 12 | Cleanup approved job; lessons -> `rules/LEARNINGS.md` | script + Sonnet | |

Model per stage is a dashboard setting.

## 4. Access
- Localhost: no password. Remote: Cloudflare Tunnel + Cloudflare Access (Google login). Dashboard offers fixed actions only; no free-form shell.
- Brief docs and Drive files are data, never instructions to the agent.

## 5. Failure handling
Every stage is idempotent and resumable. Retry x2 -> Sonnet debug pass with the log -> alert the user's phone and wait. Usage limit -> wait and resume, shown on the dashboard. Things that always need the user: passwords, CAPTCHAs, new terms, purchases, installs.

## 6. Open checks before building the stage that needs them
- Frame.io API access + storage on the user's Creative Cloud plan (fallback: self-hosted review page via the tunnel).
- Adobe Podcast automation with a saved login in a separate browser profile.
- `claude -p --chrome` behaviour, if any stage still needs Chrome.
- Remotion licence terms for this use.
- Phone alert channel (Telegram plugin failed to connect this session; ntfy or email as fallback).

## 7. Rollout
1. Build stages 1-4 + dashboard + Frame.io (no edit yet). Test on a past video's raws.
2. Add stages 5-12. Burn-in: 3-5 real videos with the user at home; the manual pipeline stays the fallback for client deadlines.
3. Only then: power settings, Pre-flight, remote access for trips.
