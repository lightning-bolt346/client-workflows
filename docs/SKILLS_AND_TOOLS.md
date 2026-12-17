# Skills, Tools and Commands: what this PC has and how the client work uses it

This is the setup map for a teammate. It answers four questions:
1. What does the machine have (skills, CLIs, connectors, commands)?
2. What does each client folder actually use, and why?
3. Which commands do I run?
4. Where is the full list of skills?

Full list of all 300 skills (each with what it does and when to use it): [SKILLS_CATALOG.md](SKILLS_CATALOG.md).

> Honesty note. The per-client "used" sections below come from what the client files in this repo name (playbooks, READMEs, scripts). Skills are normally picked automatically by `auto-skill-router`, so many skills are used without ever being written in a file. Where a skill is only a recommendation and not named in a client file, it says so.

---

## 1. How the setup works (one minute)

| Piece | What it is | Why it exists |
|---|---|---|
| `~/.agents/` (the "hub") | One folder holding all global rules (`AGENTS.md`), all skills (`skills/<name>/SKILL.md`), scripts and MCP profiles. | Single source of truth. Edit here only. |
| Apps that read the hub | Claude Code, Codex, Copilot, OpenCode, Antigravity/Gemini. | Every app sees the same skills and rules. |
| `sync-ai` | Re-links the hub into every app. | Run after adding or changing a skill. Also runs by itself. |
| `auto-skill-router` | A skill that picks 1 primary + up to 2 supporting skills for a task, then applies a quality gate. | You never have to name a skill. |
| Lean global core | Context7 (docs lookup), earshot (audio ears), token-saver, superpowers, rtk. | Everything else is installed per project to save RAM and tokens. |

Teammate setup is NOT in this repo: skills live in `~/.agents` on the owner's Mac. To use the same skills, get that folder (or the skill sources listed in the catalog) and run the commands in section 3.

## 2. What each client folder uses

### 2.1 Thapa Movie (Viral Reviewwala), Hinglish movie channel

Folders: `Long form/` (manual pipeline), `autopilot-test/` (unattended pipeline), `Roast Videos/`, `channel assets and info/`.

| Need | Skill / tool | Why |
|---|---|---|
| Whole long-form commentary edit, from brief link and raw footage to a ready 4K/1080p master | **`longform-commentary-edit`** skill (`~/.agents/skills/longform-commentary-edit/`) with its `lf.py` engine | This is the pipeline. `Long form/CLAUDE.md` says to run every job through it. |
| Transcription, word times, silence cuts | `whisper` / `mlx_whisper` (inside `lf ingest`, also `vtrans`) | Word-level times drive cuts, captions and graphic timing. |
| Sound judgment (levels, timing, sync, realness) | **`earshot`** (MCP + skill) | The agent cannot hear; earshot measures music vs voice level and checks sync. |
| Music and SFX | Epidemic Sound connector, `sound-and-music-sync`, `add-sfx`, `real-sound` | Music bed per section, SFX on transitions, music 22-26 dB under voice. |
| Graphics cards, date cards, text hits, end card | Remotion/React components (`longform-engine`), `remotion-best-practices` | Code-rendered, repeatable graphics. |
| Trailers and reference downloads | `yt-dlp`, `scenedetect`, ffmpeg contact sheets | Pick exact trailer moments by reading contact sheets. |
| Cut-outs / mattes | `rembg` (see `Roast Videos/tools/clean_matte*.py`) | Remove backgrounds for posters and cast. |
| Login-walled links (Drive, frame.io, WeTransfer) | Claude in Chrome | The user is already signed in. |
| Voice cleanup (client rule) | Adobe Podcast Enhance through Claude in Chrome | Client wants this exact voice treatment; ask before downloading. |
| Preview clips for review | Private artifact page (`lf clips`) | Client and editor watch before final export. |
| Trend / topic research for roast videos | `last30days` skill (named in `Roast Videos/reference_notes/00_ROAST_EDIT_PLAYBOOK.md`) | What is trending now. |
| Unattended runs | `autopilot-test/` + `node bin/ap.mjs note | file | ask` | Stage workers report to a dashboard; `ask` pauses for the user. |
| Final loudness | ffmpeg `ebur128`, `alimiter` | Target about -14 LUFS, true peak -1 dBTP or lower. |

Rules that always apply: read `CLIENT.md`, `STYLE.md`, `LEARNINGS.md`, `PLAYBOOK.md` first (in that order). Corrections are appended to `LEARNINGS.md` the same day.

### 2.2 TRON asset management client, short reels (9:16)

Folders: `TRON_reel_kit/` (reusable kit), `Finals/`, `work_monsella/`.

| Need | Skill / tool | Why |
|---|---|---|
| Graphics system (sign cards, chips, diagram, recap, captions) | Remotion (`TRON_reel_kit/remotion/V2.tsx`), `pnpm install` first | Deterministic, re-renderable motion graphics. |
| Pause-tight cut from silences | `scripts/cut.py` | Fast talking-head cut. |
| Grade + concat | `scripts/render_base.py` (ffmpeg) | Consistent look. |
| Mix voice, music, SFX to -14 LUFS | `scripts/mix2.py` | Consistent loudness. |
| Reference reels study (3 fps frame reads, cuts, loudness) | ffmpeg / ffprobe, whisper transcripts, `00_MASTER_PLAYBOOK_refs_07-13.md` | Learn hooks and pacing from reference reels. |
| SFX | Epidemic Sound + earshot-made sounds (kit `sfx/`) | Client rejected chimes and bubbly pops. |
| Background removal | `rembg` | Cut-out hosts and objects. |
| Reference downloads | `yt-dlp` | Pull reference reels for analysis. |

Kit assets that ARE in the repo (consistent every video): brand logos, approved end card, licensed track, SFX set.

### 2.3 DailyKickOff, YouTube rugby channel (trial sample)

Folder: `Trial_Dirtiest_Rugby_Moves/` (the `HANDOFF.md` and `Analysis/STYLE_BIBLE.md` hold the process).

| Need | Skill / tool | Why |
|---|---|---|
| Whole build | `uv run --with opencv-python-headless --with numpy --with pillow --with scipy python 07_Project/build.py` | One Python script: OpenCV + ffmpeg, cached per shot. |
| Edit list | `07_Project/edl.json` (v1), `make_edl_v2.py`, `make_edl_v3.py` | Every shot, crop, voice placement and sound in one machine-readable file. |
| Sync check | `check_sync_v3.py` | Proves picture matches voice-over. |
| Frame review | `stills_v2.py out.jpg t1 t2 ...` | Look at stills around every cut and text hit. |
| Sound | ffmpeg + numpy mix, Epidemic Sound downloads, earshot | Music 18-22 dB under voice, master -14 LUFS. |

Rules: real footage only, no AI video, no invented facts, client files stay in the folder, a person must listen to the full mix before sending.

### 2.4 Skills named inside client files (hard evidence)

`longform-commentary-edit` (Thapa Long form), `last30days` (Roast playbook), `earshot` (Thapa, TRON, DailyKickOff). Everything else is routed automatically.

## 3. Commands

### 3.1 Shell aliases (all verified present on this Mac)

| Command | What it does | Why |
|---|---|---|
| `ai-find <word>` | Searches skills, CLIs, plugins, MCP profiles and docs. | Never claim something is missing before running this. |
| `sync-ai` | Re-links hub skills into every app. | After adding or editing a skill. |
| `ai-doctor` | Health check (expect 0 failed). | After any setup change. |
| `ai-log "msg"` | Writes a non-skill change into the changelog. | Record MCP, plugin, hook, CLI or rule changes. |
| `vtrans` | Local transcription (`mlx-whisper`, word-level JSON + `.srt`; English or Romanized Hinglish). | Free, on-device. Script: `~/.agents/scripts/transcribe_hinglish.py`. |
| `vprep` | Media prep (proxies). Cleanup: `~/.agents/scripts/media_prep.sh prune <project>`. | Keep proxies and caches from filling the disk. |
| `pack <web\|game\|automation\|mobile\|codeintel\|snapcn\|research> <dir>` | Installs a per-project tool pack. | Keep global setup lean. |
| `newgame Name` | New game project from template. | Games. |
| `cc` / `oc` | Start Claude Code / OpenCode. | Shortcuts. |

### 3.2 Command-line tools installed

| Tool | Why |
|---|---|
| `ffmpeg`, `ffprobe` | Cut, grade, mix, loudness (`ebur128`), contact sheets, probing. |
| `yt-dlp`, `gallery-dl` | Download references and image sets. |
| `mlx_whisper` (via `vtrans`) | Transcription on Apple Silicon. |
| `scenedetect`, `auto-editor` | Shot detection, silence cutting. |
| `rembg` | Background removal. |
| `earshot` | Make and judge sound (MCP + CLI). |
| `rg`, `rtk` | Fast search; compact shell output (`rtk bypass <cmd>` for raw). |
| `gh` | GitHub (this repo was created with it). |
| `pnpm`, `bun`, `uv` | Package managers. Prefer these (shared stores, small disk use). |

### 3.3 Thapa long-form pipeline (`lf`)

Always use the full command (zsh aliases fail inside agents):

```
LF = uv run --no-project -q --with numpy python ~/.agents/skills/longform-commentary-edit/scripts/lf.py
```

| Step | Command | Why |
|---|---|---|
| New project | `LF new "<Long form folder>" <YYYY-MM-DD_slug> --doc <url> --raw <path or url>` | Copies `_TEMPLATE` (approved timeline, SFX, logos). |
| Transcribe | `LF ingest` | Whisper + gap fill. |
| Paper edit | `LF paper` | Cuts only real silence (< -38 dBFS). |
| Trailers | `LF trailer` | One per film, with contact sheets. |
| Progress page | `LF progress .` then open http://127.0.0.1:8765 | Live build view. |
| Build | `LF build . 2>&1 \| tee 06_renders/build.log` (in a Terminal tab, never a background job) | Renders the edit. |
| Levels | `LF levels` | Music 22-26 dB under voice in every section. |
| QA | `LF qa` | Must PASS, then look at frames yourself. |
| Preview clips | `LF clips --at "Name:start:dur" ...` | Private preview page. |
| Cleanup | `LF prune` | Moves old render media to the Trash (asks first). |

Final loudness fix (from the PLAYBOOK): re-limit audio, copy video, then verify about -14 LUFS and true peak <= -1 dBTP.

### 3.4 Autopilot (unattended Thapa pipeline)

| Command | Why |
|---|---|
| `node ../../bin/ap.mjs note "<one line>"` | Progress note to the dashboard. |
| `node ../../bin/ap.mjs file <path> "<label>"` | Show a file on the dashboard. |
| `node ../../bin/ap.mjs ask "<question>"` | Pause the job until the user answers. |

### 3.5 TRON and DailyKickOff

| Command | Why |
|---|---|
| `pnpm install` in `TRON_reel_kit/remotion` | Before rendering the graphics. |
| `python3 TRON_reel_kit/scripts/cut.py`, `render_base.py`, `mix2.py` | Cut, grade, mix. |
| `uv run -q --with opencv-python-headless --with numpy --with pillow --with scipy python 07_Project/build.py [--scale 2]` | DailyKickOff build (`--scale 2` is 4K). |

## 4. Connectors and plugins seen on this Mac

| Item | Why it matters for client work |
|---|---|
| Claude in Chrome | Login-walled downloads, Adobe Podcast Enhance upload. |
| Epidemic Sound connector | Licensed music and SFX search and download. |
| earshot (MCP) | Measure, compare, critique and make sound. |
| Context7 (MCP) | Check library docs before using an API. |
| superpowers, token-saver (plugins) | Planning/debug/verification skills; compact tool output. |
| Other connectors available in Claude (Adobe, Figma, Canva, invideo, Higgsfield, ElevenLabs, HyperFrames, Frame.io, Firecrawl, Gmail, Drive) | Available when needed; the client playbooks only require Chrome, Epidemic Sound and earshot. |

Never send client footage to free or unknown-retention AI services.

## 5. Skills by job type (where to look in the catalog)

These are real installed skills. They are recommendations, routed automatically. Not all are named in client files.

| Job | Skills to look at |
|---|---|
| Talking-head or commentary edit | `longform-commentary-edit`, `video-use`, `reels-motion-craft` |
| Code-rendered graphics | `remotion-best-practices`, `remotion-captions`, `remotion-kinetic-typography`, `hyperframes`, `openfilm` |
| Sound | `earshot`, `sound-and-music-sync`, `real-sound`, `add-sfx`, `sound-design-film` |
| Grade and finish | `color-grading-finishing`, `ffmpeg-skill` |
| Reverse-engineer a reference video | `analyze-video`, `rea-video`, `reverse-any-video`, `watch` |
| Direction and shot planning | `film-direction`, `cinematic-director`, `video-director` |
| Long session | `handoff` (writes `HANDOFF.md`), `auto-skill-router` |

## 6. Keeping this doc fresh

- Regenerate the catalog after skill changes: copy `~/.agents/SKILLS_GUIDE.md` (auto-generated from the real `SKILL.md` files) over `docs/SKILLS_CATALOG.md`.
- Command or workflow changes belong in the client's own `PLAYBOOK.md` and `LEARNINGS.md`; update the matching table here.
