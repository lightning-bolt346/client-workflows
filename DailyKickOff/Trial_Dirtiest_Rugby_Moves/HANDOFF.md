# V3 STATE (read first)
User on v2: graphics sounds too weak/cheap and not synced; asked if picture matches voice. V3 = picture audited shot by shot against VO + sound rebuilt.
- Run: `python3 07_Project/make_edl_v3.py`, then `uv run -q --with opencv-python-headless --with numpy --with pillow --with scipy python 07_Project/build_v3.py`. Sync test: `uv run -q --with numpy --with scipy python 07_Project/check_sync_v3.py`.
- Graphic sounds are placed automatically from the animation data in audio(); cue list: 07_Project/cue_sheet_v3.json.
- Exports: 08_Exports/DailyKickOff_Sample_1080p_v3{,_review,_phone}.mp4. 4K not rendered; wait for approval.
- Known: Dowson, Croft, Fofana portraits show club kit; teaser fouls (14.3-15.2, 20.6-21.7, 71.9-73.6) are other matches on purpose.

# V2 STATE (11 Dec 2026), read this first
User on v1: "good, but not the level the reference videos were". V2 rebuilt from REF3 (Uy7Tl2QAqXE) opening, whose script has the same structure.
- Edit list: `07_Project/make_edl_v2.py` (change this, run it; writes edl_v2.json). Render: `uv run -q --with opencv-python-headless --with numpy --with pillow --with scipy python 07_Project/build_v2.py` (~1 min at 1080p; only changed shots re-render). Graphics: `07_Project/gfx.py`. Check frames: `07_Project/stills_v2.py out.jpg t1 t2 ...`.
- New in v2: article cards (RugbyDump, SA Rugby Mag, RugbyPass, real wording), newspaper flicker, words that change typeface every 3 frames, player cutouts, flag scoreboards, Paris drone, commentary subtitles, 86 shots (v1: 58).
- Exports: 08_Exports/DailyKickOff_Sample_1080p_v2{,_review,_phone}.mp4. 4K (`--scale 2`) not rendered or tested for v2; do it after approval.
- Photo/drone credits required in the video description: 06_Graphics/CREDITS.md.
- Flicker page body text is our own generic copy, not a quoted article.

# HANDOFF: DailyKickOff trial edit, "Dirtiest Rugby Moves"
Root: /Users/satyamv/Work/02_Clients/DailyKickOff/Trial_Dirtiest_Rugby_Moves

## Goal
A ~97 s, 16:9 YouTube sample in the channel's style, to win the client. The user approved the edit: keep credits low, automate everything possible, use AI only for decisions.

## Status
- DONE: reference study, shot plan, voice timing, music and effects downloaded, machine-readable edit list.
- DONE: `07_Project/build.py` works. The 1080p draft is rendered and frame-checked: `08_Exports/DailyKickOff_Sample_1080p_review.mp4` (97 s, -14 LUFS, -1.7 dBTP).
- NEXT 1: a person watches and listens to the whole review copy. Nobody has heard the mix yet.
- NEXT 2: 4K master. Run `uv run -q --with opencv-python-headless --with numpy --with pillow --with scipy python 07_Project/build.py --scale 2`. It resumes from cached shots if interrupted.
- To change something: edit `07_Project/edl.json` or the MOVE table in build.py, delete that shot from `07_Project/cache/<scale>/` (sNN.mp4, counted from 0), run again.
- `07_Project/edl.json` now overrides the build plan text below.

## Read in this order
1. `07_Project/edl.json`: every shot, crop, voice placement, text, sound (seconds).
2. `DailyKickOff_Style_Bible.pdf` (source `Analysis/STYLE_BIBLE.md`): section 7 text motion, 8 transitions, 9 sound, 13 settings, 14 mistakes, 16 final checks.
3. `Analysis/NOTES_sources.md`: what each clip shows and when.
Folders: `02_VoiceOver`, `04_Source_Footage` (A-F), `05_Audio/music` (3), `05_Audio/sfx` (10).

## Build plan (one script, 07_Project/build.py)
1. Python + OpenCV, run with `uv run --with opencv-python-headless --with numpy --with pillow python`. Decode each shot through ffmpeg, apply crop + slow push with cv2.warpAffine, grade, text, then pipe to ffmpeg. Scale factor option: 1080p drafts, 4K final.
2. Frame count per shot = round(end*24) - round(start*24), so nothing drifts.
3. Grade: match exposure, slightly lower colour, deeper blacks, soft vignette, 3-5% grain with a fixed seed.
4. Text: Montserrat 800 (`~/Library/Fonts/Montserrat-Variable.ttf`, set the weight), blue #277CE7 with soft glow. At 1080p: tags 54 px capital height, left 65, baseline 970. Title 54 px capitals, baselines 517 and 603.
5. Light leaks at 17.9 and 82.6, real cut at peak brightness. One-frame impact zoom at 53.5. Everything else is a plain cut.
6. Sound: ffmpeg/numpy mix. Music 18-22 dB under the voice. No voice from 48.1 to 64.7: real match sound from clip D leads. Master -14 LUFS, peak under -1 dBTP.
7. Draft at 1080p, check stills at 6 frames before, on and after each cut and text (max 15 frames per sheet), fix, then export 4K + 1080p review copy to 08_Exports.

## Check these, they are estimates
- Shot starts come from 1 fps and 9 fps sheets (about 0.1 s accurate). Test each for a stray broadcast cut. Cuts found in D: 43.08 50.56 56.96 65.04 67.84 101.40 131.16 135.92 203.80 211.96 5438.32 5449.00 5457.40 5458.92 5464.68 5468.40 5483.36 5485.84 5502.48 5515.72 5520.36 5557.76.
- The film 73.10 shot starts after the 5515.72 cut: confirm it shows Dowson.
- Shots slower than 0.5 may look choppy: raise the speed or try frame interpolation.
- Commentary wording is from an automatic transcript: check by ear.
- Clip B may contain repeated frames around 16.8-17.7 and 20.3-20.9.

## Rules
- Real footage only, no AI video, no invented facts. Keep client files on this Mac and inside this folder.
- Chapter 2 voice-over was never recorded, so the sample ends on Roos's smile.
- Facts checked: 11 Mar 2012, France 22-24 England, clock 73:30 and 15-24 at the hit. The stamp was by Tom Croft, Dowson's own teammate.
- No logo file was supplied: rebuild the small white mark from a reference frame or ask the client.
- Not settled: Epidemic Sound licence for the client's channel, and broadcast footage rights. Treat as a private sample.
- A person must listen to the full mix before it is sent.
- Downloads: Epidemic links expire in about a minute. Never scan other clients' session logs for them.

## Prompt for the next agent
"Read HANDOFF.md and 07_Project/edl.json in this folder. Write 07_Project/build.py as described, render a 1080p draft, check the stills, fix problems, then export the 4K master and 1080p review copy to 08_Exports. Do not redo the analysis."
