# Viral Reviewwala long-form: step-by-step PLAYBOOK (for any model, written for Sonnet)

Follow these steps in order. Do not improvise the style: it is fixed in `STYLE.md` and coded in `_TEMPLATE/05_edit/make_timeline.py`. Your job is to fill the **PER VIDEO** parts, run the pipeline, and check. Reference job (approved by the client, copy its patterns): `projects/2026-12-03_dec2026-releases/`.

Shorthand used below (always use the full command, zsh aliases fail):
`LF` = `uv run --no-project -q --with numpy python ~/.agents/skills/longform-commentary-edit/scripts/lf.py`
(numpy is required: without it lf silently skips voice lip-sync compensation.)

## 0. Read (once)
`CLIENT.md` -> `STYLE.md` -> `LEARNINGS.md` (every past mistake) -> this file. Then the client's brief for this video. The brief overrides STYLE.md only on the points it names.

## 1. Inputs
- `ls "raw videos" projects export reference` first. The user often drops files in already. Never download what exists.
- Login-walled links (Drive, frame.io, WeTransfer): Claude-in-Chrome (user is signed in). Ask the user only if blocked.

## 2. New project
`LF new "<this folder>" <YYYY-MM-DD_slug> --doc <doc url> --raw <raw path or url>` (copies `_TEMPLATE`, including the approved timeline, components wiring, SFX, logos, fonts).

## 3. Ingest + paper edit
- `LF ingest` (whisper + gap fill). Check: no gap > 1.5 s inside speech, last word ≈ clip end.
- `LF paper` (cuts only real silence quieter than -38 dBFS). Never cut inside a phrase.
- Read the transcript fully. Write each line's intent; mark name-drops, film titles, hook lines, the outro question.

## 4. Assets
- Trailers: `LF trailer` per film (1080p is enough). Read the contact sheets `03_assets/trailers/<name>_index/sheet_*.jpg` before choosing in-points.
- Posters, cast photos, logos into `03_assets/` (posters/, cast/, gfx_public/logos). Official sources only.
- Music + SFX: Epidemic Sound connector. One bed per section matched to the film's mood. Premium SFX already in `04_audio/sfx/`.

## 5. Fill make_timeline.py (search "PER VIDEO")
- `TR` trailer sources + crops, `NAMES` film titles, the CUES block (B, PHOTO, ROW, CAST, POSTER, DATE, TextHit per line, anchored to words with `at(...)`), `MUSIC`, `PUNCH` hook words, the EndCard question + 3 hero posters.
- Rules (all enforced or checked by the script, do not disable them):
  - Visual matches the exact word (name said = that person; "Doctor Doom" = Doom). Hero shot reserved for the line that names it (put that B line first in its section).
  - Never the same trailer moment twice (`USED`). No black/white frames (`safe_in`).
  - Nothing on or near his face. Cards go on the left/right edges or lower third, or full-screen.
  - Light leaks + clicks, subscribe bars (every ~110 s from 1:05, face-only) and zooms are placed **automatically** by the passes at the bottom. Do not hand-place them.
- Run `python3 05_edit/make_timeline.py`. It must print `overlaps: 0`, list the bar times (gap <= 2:00), and give the light-leak count.

## 6. New graphics?
Only if the brief needs a new card type: add it to `~/Work/04_VideoLab/longform-engine/gfx/src/components/News.tsx`, register it in `registry.ts`, run `npx tsc --noEmit`. If it is full-screen, add it to `FULLSCREEN` in lf.py. If it is a semi-transparent full-frame overlay, add it to `DIMMERS`. Otherwise the alpha guard aborts the build.

## 7. Voice (Adobe Podcast Enhance, client rule)
1. First run `LF build --only audio` once so `06_renders/audio/voice_raw.wav` (the edited voice) exists.
2. Make `04_audio/voice/voice_edit_for_adobe.wav` from it (mono 48k). Split it at a silence near the middle into two MP3 160k files, each under 10 MB (Chrome upload limit).
3. Claude-in-Chrome -> https://podcast.adobe.com/enhance (v2). Upload both with `file_upload` on the hidden file input. Wait until both show a duration.
4. **Ask the user before downloading** (filenames + size). Download each one. They land in ~/Downloads or the project root, named `*-esv2-50p-bg-10p-music-10p.mp3`. Find them with `mdfind`.
5. Check alignment against your halves by cross-correlation (expect 0 ms). Join with ffmpeg concat into `04_audio/voice/voice_adobe.wav` (48k mono). The length must equal the edit.
6. `tl.voice.file` in make_timeline already points there, with the light chain. Do not add a denoiser.
(The Adobe MCP `media_enhance_speech` can't return the file. Don't use it.)

## 8. Render (never as a background Bash job)
- Progress page: `run_in_terminal` -> `LF progress .`, then open http://127.0.0.1:8765 in the built-in browser for the user.
- Build: `run_in_terminal` (new tab, project cwd) -> `LF build . 2>&1 | tee 06_renders/build.log`. Read it with `read_terminal`. Terminal tabs survive chat restarts. Background jobs die and leave broken pieces.
- If the log says `picture frame count != timeline`: lf now re-encodes short pieces automatically. Just rerun the build.
- `LF levels` (music 22-26 dB under the voice in every section, including the first 10 s).

## 9. Final loudness fix + export
The master is `07_export/<slug>_master_1080p.mp4`. Always re-limit the audio and copy the video:
```
ffmpeg -i 07_export/<slug>_master_1080p.mp4 -map 0:v -map 0:a -c:v copy -af "aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=disabled,aresample=48000" -c:a aac -b:a 320k -movflags +faststart "../../export/<slug>_master_1080p.mp4"
```
Verify with `ebur128=peak=true`: about -14 LUFS, true peak <= -1 dBTP.

## 10. QA (you must look, numbers are not enough)
`LF qa` PASS, then extract frames and look at them yourself:
- every subscribe bar (on the chest, not the face; never over B-roll)
- 3+ light leaks, every DateCard / TextHit / PhotoCard, the end card
- the first 10 s (music level, opening push-in)
- no subtitles anywhere (unless the brief asked)
Then `LF clips --at "Name:start:dur" ...` -> publish the playable preview page as a private artifact for the user.

## 11. Report
Tick every brief item one by one. Say what you verified and what you did not. Give the export path. Do not say "done" before the QA above. After the client approves: `LF prune` (asks first, moves old render media to the Trash; never deletes docs).

## 12. Corrections
Every user/client correction: append it to `LEARNINGS.md` the same day. Lasting style -> `STYLE.md` + `_TEMPLATE/05_edit/make_timeline.py`. Pipeline bug -> fix lf.py and `ai-log` it.

## Mistakes we already made (do not repeat)
- Music loud at the start (a bed on the non-ducked bus). Every bed goes on the ducked bus, and you measure it.
- Words cut at 9:12 (silence cut from whisper gaps only). lf paper checks energy now.
- Same trailer shot twice; Russo Brothers shown instead of the person named; Doom shot not on the "Doctor Doom" line.
- Sudden zooms. Every framing change eases over 1 s.
- Captions written from whisper instead of what he says (if subtitles are ever turned back on).
- Old Remotion code reused (cache): the gfx cache key now includes the code stamp. After editing a component, the build re-renders.
- Rendering without a live progress page, or without showing preview clips before calling it final.
