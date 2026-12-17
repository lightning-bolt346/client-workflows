# HANDOFF: Thapa Autopilot (read this first, any Claude account)

Last updated: 2026-12-09. Status: TEST platform, running on this Mac. Built and tested up to the Adobe voice step.

## 1. What this is
This is a self-hosted platform for the client **Viral Reviewwala** (Thapa Movie, a Hinglish movie-review YouTube channel). The editor:
- pastes Drive links or uploads the raw footage and a brief doc (from a phone or the Mac);
- the Mac then downloads, compresses with a verify step, transcribes, and makes an A-cut with a word check;
- the A-cut goes to Frame.io, and the editor approves it or requests changes;
- then come Adobe Podcast voice cleaning, creative direction, assets, the edit build (Remotion), one render, and the final upload to Frame.io for approval or changes;
- after approval, a lessons-learned step runs.

**Isolation rule (from the user):** this is a separate test. It must NEVER change the manual pipeline:
- `../Long form/`, `~/.agents/skills/` and the global config are READ-ONLY from here;
- everything new lives in `autopilot-test/`.

## 2. Where everything is (all under `~/Work/02_Clients/Thapa Movie( Viral reviewwala)/`)
| What | Path |
|---|---|
| Design contract | `autopilot-test/DESIGN.md` |
| House style (merged, current; overrides the old Dec STYLE) | `autopilot-test/rules/STYLE.md` |
| Per-stage steps for agents | `autopilot-test/rules/PLAYBOOK.md` |
| System prompt given to every stage agent | `autopilot-test/rules/AGENT_SYSTEM.md` |
| Client facts, past lessons, client instructions, reference notes | `autopilot-test/rules/` (CLIENT.md, LEARNINGS*.md, ref_*.md, client_instructions_*.txt) |
| Original manual-pipeline docs (read-only) | `Long form/CLIENT.md`, `Long form/LEARNINGS.md`, `Long form/reference/REFERENCE_NOTES.md`, `channel assets and info/instructions.txt` |
| Approved style references (last two videos) | `Long form/projects/` (Avengers Doomsday x X-Men, Godzilla x Kong Supernova 2026-12-09) |
| Reusable assets, trailers, logos, SFX (reuse, don't re-download) | `Long form/_library`, `Long form/projects/*`, `movie and industry details and assets`, `channel assets and info`, `trailer_contact_sheets`; indexed in `autopilot-test/state/library_index.json` (rebuilt every 6 h) |
| Edit engine (pinned copies) | `autopilot-test/engine/` (scripts/lf.py, make_acut.py, acut_tools.py, compress_raw.sh; edit_template = Godzilla Remotion project; house = SubscribeBar, LightLeak, EndCard) |
| Code | `app/server.mjs` (dashboard + API), `app/public/` (UI), `worker/worker.mjs` (job runner), `lib/` (core, agent, stages, library), `bin/ap.mjs` (agent ↔ dashboard bridge), `ops/` (tunnel, install, uninstall) |
| Jobs (one folder per video) | `autopilot-test/jobs/<date_slug_hex>/` (job.json state, events.jsonl log, 00_inbox … 07_export) |
| Config: models, Frame.io ids, ports | `autopilot-test/state/config.json` (defaults in `lib/core.mjs`) |
| Password for remote access | `autopilot-test/ACCESS.txt` (never print it in chat) |
| Logs | `autopilot-test/logs/{web,worker,tunnel}.log` |

## 3. House style in one paragraph (full version: rules/STYLE.md)
- **Hook:** build the brief's hook literally, no logo intro.
- **Chapters:** each has a light leak plus a click.
- **Zoom:** a zoom rhythm on the A-roll.
- **SubscribeBar:** every ~2:00 from ~1:05, on the face only.
- **EndCard:** 12 s.
- **Voice:** cleaned with Adobe Podcast.
- **Mix:** music sits 22–26 dB under the voice; master to −14 LUFS / −1 dBTP.
- **Trailer footage:** never freezes.
- **A-roll:** no flashes on the A-roll.
- **SFX:** check every one with earshot.
- **QA:** checks happen BEFORE the render, never after.
- **Feedback:** applies to the next videos unless the user says "re-render".
- **Docs and raws:** never delete docs or text; ask before deleting raws.
- **Doc vs style conflicts:** ask the user, with multiple-choice options.
- **Look:** avoid the "AI slop" look.

## 4. Model rules (user's orders)
- **Opus 5.5:** ONLY at low effort (direction).
- **Sonnet 5.5:** medium or high, for most work (acut, voice, assets, build at high, chat, fix, learn).
- **Haiku 5.5:** basic worker jobs only (render runner, Frame.io upload, reading docs). Never give it creative work or decisions.
- **Enforcement:** `lib/agent.mjs` `roleModel()` enforces these rules. The user can change models per job or globally in the UI.

## 5. How it runs
- **Services:** three launchd services (`com.thapa.autopilot.web` / `.worker` / `.tunnel`) start at login and restart on crash.
- **Restart one:** `launchctl kickstart -k gui/$(id -u)/com.thapa.autopilot.worker`
- **Reinstall:** `zsh ops/install.sh`
- **Remove:** `zsh ops/uninstall.sh` (keeps the jobs).
- **Dashboard:** `http://127.0.0.1:4317` (no password locally).
- **Phone access:** a Cloudflare quick tunnel (`tools/cloudflared`). The URL changes when the tunnel restarts and is shown in Dashboard → Health and in `state/tunnel.json`. Remote access needs the password.
- **How Claude is run:** the worker runs `~/.local/bin/claude -p` headless with `--permission-mode bypassPermissions` and stream-json, and resumes sessions per stage. The voice stage adds `--chrome` (Claude in Chrome drives Adobe Podcast in the user's signed-in Chrome; always select the **macOS** browser).
- **Gates:** acut_review and review wait for Approve / Request changes. Agents ask questions through `node bin/ap.mjs ask "…"`.

## 6. IF YOU SWITCH CLAUDE ACCOUNTS: do these, in order
1. **Log in:** in a terminal, `claude` → `/login` with the new account. The worker uses that login, and the Health page shows "Claude logged in".
2. **Connectors:** in claude.ai settings on the new account, connect **Frame.io** (Adobe) and install/sign in the **Claude in Chrome** extension in the Mac's Chrome. Optional: Epidemic Sound, Google Drive.
3. **Frame.io ids:** if the new account sees a different Frame.io account, update `frameio` in `state/config.json` (account id, project id, folder id). The current values are:
   - account `b50be40d-2a1d-425a-b519-69e70246825f`
   - project `b1016928-46a8-4c4a-8202-31a1a12c73e4`
   - test folder "Autopilot (test)" `602a3699-d9e7-4fc6-81ef-7f49640d0627`
4. **Adobe Podcast:** Chrome must be signed in to Adobe Podcast (the user's paid Creative Cloud plan).
5. **Restart the worker** (command above), then press Retry on any stuck step in the dashboard.
6. **Nothing else** is tied to the account: rules, style, engine, jobs and assets are all files in this folder.

## 7. Tested vs not tested (2026-12-09 dry run, job `2026-12-09_autopilot-dry-run_9ee8`)
- **Tested OK:**
  - intake (links + chunked upload) → compress + SSIM verify → transcribe → A-cut (Sonnet) → Frame.io upload;
  - Request changes → fix → re-upload; chat; remote login and the CSRF guard; video streaming; mobile layout.
- **Adobe voice:** in progress at handoff. Claude uploaded both halves to Adobe in Chrome; the cleaned file is not yet confirmed. The job is set to pause after the voice step.
- **NOT tested:** direction, assets, build, render, deliver, wrapup. Run them with a real video.
- **Known issues fixed:**
  - transcription running twice at once;
  - re-encoding already-small files;
  - a step marked done without its output;
  - Chrome flag missing on resumed runs;
  - which-browser question.

## 8. Open items for the user
- **Mac power:** sleep is 1 min and auto-restart is off. Before travelling the user should run `sudo pmset -a sleep 0 autorestart 1` (not done; needs their password).
- **Phone push:** notifications are optional; set `ntfyTopic` in config.
- **Remotion licence:** check it if the client is a company.
- **Fixed phone URL:** for a URL that doesn't change, put a named-tunnel token in `state/tunnel_token.txt` and the URL in `state/tunnel_fixed_url.txt` (needs a free Cloudflare account).

## 9. Working rules for any Claude session here
- **Asking:** if you need anything from the user, stop and ask briefly. Don't spend tokens waiting or polling.
- **Downloads:** check folders before downloading; the user often drops files in themselves.
- **Effort:** keep token use low.
- **Secrets:** never read `.env*` files or raw media binaries; never print the password.

## 10. Changes 2026-12-09 evening (session 2)
- **Owner guide** (plain English): `OWNER_GUIDE.md`. Secrets and links (private): `.env.local`.
- **Auto-approve:** a per-job `autoApprove` flag (New job form) makes the gates auto-pass and sends a push alert (`worker.mjs` gate block).
- **Budget caps:** every `claude -p` run gets `--max-budget-usd` (defaults `BUDGET` in `lib/agent.mjs`; override with `config.budgets`).
- **Drive:** gdown pinned to 6.5.2; `--remaining-ok` was removed upstream and is replaced by `--continue`.
- **Adobe voice:** the user chose their NORMAL Chrome via the Claude extension (2026-12-09). `tools/adobe/enhance.mjs` (separate profile) exists but is unused.
- **Phone alerts:** ntfy topic is in config and `.env.local`. The tunnel pushes every new link.
- **Power:** launchd `com.thapa.autopilot.awake` (`caffeinate -ims`, no sudo). Full travel mode is `ops/travel_on.sh` / `travel_off.sh` (sudo pmset, the user types the password).
- **Fixed URL not needed:** ntfy delivers the new quick-tunnel link. A Cloudflare named tunnel also needs a domain.
- **Drive raws via Chrome (user rule):** intake runs the `fetch` role (Haiku low, `--chrome`, $2 cap). Files come down one at a time into ~/Downloads. `tools/wait_download.sh` polls every 30 s with no tokens and moves each finished file into 00_inbox. It then starts `tools/pre_encode.mjs` in the background (one at a time via lockf), so compression overlaps the next download. compress() reuses `00_inbox/.pre/<name>.mp4` and still verifies it (duration, frames, SSIM). gdown is no longer used for raws.
- **Drive inventory + order (user rule):**
  - The fetch agent first writes `00_inbox/.drive_manifest.tsv` (name, MB, type, in Drive order), then downloads.
  - `wait_download.sh` returns OK, WAITING, STALLED (no progress for 5 min), SIZE_MISMATCH (more than 5% off Drive's size) or NOT_STARTED. The agent retries a file up to 3 times.
  - The worker then checks every manifest item exists at the right size.
  - Clip order (`clipOrder()`): intro/hook first, then the 1 2 3 4 numbers in file names, outro/end last; with no numbers, Drive's order from the manifest.
- **Duplicate-download fix (2026-12-09):**
  - **Cause:** worker restarts left the old detached `claude -p` alive, so 2 fetch agents ran at once, and Chrome made "6 (1).mp4" copies. Also, the old wait script matched names loosely ("5" matched "15") and missed Chrome's "Unconfirmed *.crdownload" partials.
  - **Fix:** agent PIDs go to `state/agents/*.pid`, and `killOrphans()` runs on worker start. `wait_download.sh` has `pre` (SKIP, BUSY or GO before any click) and `wait` modes, matches exact names, treats any .crdownload as busy, and trashes Chrome's duplicate copies. compress waits for a running pre-encode instead of encoding twice.
  - **Rule:** after a worker restart, check `pgrep -f "claude -p"` shows at most 1.
- **Test log:** every issue found while watching live runs, with cause and fix, is in `TEST_LOG.md`. Keep it updated.
