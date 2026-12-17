# Autopilot playbook (per stage)

Job folder layout: `00_inbox/` (downloads, uploads) · `00_brief/` (brief.txt + original doc) · `01_raw/NN.mp4` (compressed, verified) · `02_research/` (transcripts: `NN.hi.json`, `NN.words.json`, `NN.hi.transcript.txt`, `NN.wav`) · `03_assets/` (trailers, posters, cast, gfx_public, user) · `04_audio/` (voice, music, sfx) · `05_edit/` · `06_renders/` · `07_export/` · `job.json` (state, do not edit by hand) · `user_notes.md` (everything the user typed for this job).

Scripts already done before you: intake, compress (HEVC, SSIM-verified), transcribe (`engine/scripts/lf.py ingest`: whisper large-v3-turbo hi+en, gap fill). Commands: `LF` = `uv run --no-project -q --with numpy python ../../engine/scripts/lf.py`.

## acut (Sonnet)
1. Read `00_brief/brief.txt` fully. Write `02_research/brief_rules.md`: every explicit instruction as a checkbox (timings, overlay text, effects, sound notes, avoid lists, hook beat map verbatim).
2. Read every `02_research/NN.hi.transcript.txt` (+ `.en` as a hint). Rebuild the intended script order. For each sentence keep the single best take; drop false starts, retakes, repeated hooks and dead air. NEVER drop a sentence that appears only once. The recorded script is the source of truth when it differs from the brief.
3. Copy `../../engine/scripts/make_acut.py` to `05_edit/make_acut.py`, fill `KEEP` (word-snapped ranges per clip key, e.g. "01"), run it with `uv run --no-project -q --with numpy python 05_edit/make_acut.py`. It writes `05_edit/aroll.json` + `05_edit/acut.txt`.
4. Run `uv run --no-project -q --with numpy python ../../engine/scripts/acut_tools.py check .` (word coverage vs transcript + brief script lines) and read `05_edit/acut_report.md`. Fix KEEP for anything dropped by mistake. Then `... acut_tools.py render .` -> `06_renders/acut_preview.mp4` (720p).
5. `ap.mjs file 06_renders/acut_preview.mp4 "A-cut preview"` and `ap.mjs file 05_edit/acut_report.md "A-cut word report"`. Summary: total length, what was dropped and why, any brief line not found in the footage.

## voice (Sonnet)
Adobe Podcast Enhance on the APPROVED A-cut (STYLE.md Sound). Steps:
1. `uv run --with numpy --with scipy python ../../engine/scripts/acut_tools.py voice .` (plain python3 lacks numpy) -> `04_audio/voice/voice_edit.wav` + MP3 halves < 10 MB split at a silence.
2. In the user's NORMAL Chrome via Claude in Chrome (always pick the macOS browser): open https://podcast.adobe.com/enhance, upload both halves, click "Download separate speech track". Chrome downloads are allowed; files land in ~/Downloads (`mdfind -name esv2`, or newest *.wav/*.mp3). Click ONLY "Download separate speech track" (never the mix with background/music). Move each file into `04_audio/voice/adobe/` with `zsh ../../tools/wait_download.sh wait 04_audio/voice/adobe "<exact file name>"` (no sleep loops). Temp files go in the job folder, never /tmp. Be efficient: screenshots at scale 0.5, no exploring; max 25 browser actions, then `ap.mjs ask` with the reason.
3. Check alignment by cross-correlation (expect 0 ms), join into `04_audio/voice/voice_adobe.wav` (48k mono, same length as the edit). Never fall back silently to the uncleaned voice.

## direction (Opus, low effort)
Read: STYLE.md, the last LEARNINGS sections, `ref_DIRECTION_avengers.md`, `ref_VIDEO_godzilla.md`, brief_rules.md, acut.txt. Classify the video type. Write `05_edit/DIRECTION.md`: story in one line, ONE visual idea, chapter table (A-cut time, title, Hinglish tagline), hook frame plan (exactly the brief's beat map if it has one), look (palette hex, type, grade), motion, transitions, sound vocabulary per section, things not in the footage. Then `05_edit/beats.csv` (time, words, intent, visual, source, graphic, sound) with a visual change every 3-5 s unless the moment needs a hold. Keep it specific to this video; no template thinking.

## assets (Sonnet)
From `05_edit/DIRECTION.md` + `05_edit/beats.csv` (always read them first): trailers (official channels only; list yt-dlp results with --flat-playlist and pick the official id), posters, cast photos (verify each face against a web photo), logos, comic art. Library first (`../../state/library_index.json`, copy into `03_assets/`). Trailer contact sheets: `LF trailer . <url-or-file> --name <n>`. Music/SFX: Epidemic Sound connector, then `_library/music|sfx`; LISTEN with earshot (describe/rank) before choosing. Log every asset in `02_research/sources.md`.

## build (Sonnet, high)
Copy `../../engine/edit_template/` into `05_edit/` (python cue scripts + `remotion/`; house SubscribeBar/LightLeak/EndCard are in `../../engine/house/`, copy into `05_edit/remotion/src/house/`). Write the cue sheet anchored to exact words (words from aroll + words.json), every rule in STYLE.md "Picture rules". Pre-render checks (mandatory, cheap): one frame per trailer insert in a labelled contact sheet that you LOOK at against the spoken word; Remotion stills of every graphic type; earshot on each SFX; subscribe bars only over face; no A-roll flash gaps < 0.6 s; overlays clamped to parent shots. Fix before rendering. Write the mix script (beds 22-26 dB under voice). `cd 05_edit/remotion && pnpm install --prefer-offline` once. Do NOT render the full video in this stage; leave `05_edit/RENDER.md` with the exact render + mux commands.

## render (Haiku)
Run the commands in `05_edit/RENDER.md` exactly (one render). Then loudness fix: `ffmpeg -i <master> -map 0:v -map 0:a -c:v copy -af "aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=disabled,aresample=48000" -c:a aac -b:a 320k -movflags +faststart 07_export/<slug>_master_1080p.mp4`, verify with ebur128 (≈ -14 LUFS, TP <= -1). Register the export with `ap.mjs file`.

## deliver (Haiku)
Upload the newest file in `07_export/` (or the A-cut preview when the prompt says so) to Frame.io with the Frame MCP `upload_media` (action=file, account/folder ids given in the prompt; run the returned upload_script; poll get_upload_status until complete). Print the file's Frame.io view URL in the summary as `FRAMEIO_URL: <url>`. Never create public shares.

## fix (Sonnet) — user "Request changes"
Read `user_notes.md` (latest note) and any Frame.io comments given in the prompt. Change only what was asked, keep every house rule, re-run the pre-render checks for the changed parts, update RENDER.md. Summary lists each note -> what changed.

## wrapup (Sonnet)
Append new lessons from this job's user notes to `../../rules/LEARNINGS.md` (date, what was wrong, the rule now). Then the worker cleans up.
