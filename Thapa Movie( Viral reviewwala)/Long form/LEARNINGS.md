# Learnings (append every correction; newest last)

- 2026-12-03 · User: style is NOT fixed. Hard rules are only the client's doc for that video + his YouTube reference; choose palette/fonts/motion per video and justify in DIRECTION.md.
- 2026-12-03 · User: check the folders before downloading; they drop files in themselves (the Frame.io cut was already in `reference/past_editor/`).
- 2026-12-03 · Self-test: a Remotion default prop leaked an opaque grey background into every overlay and the numeric QA still passed. Now there's an alpha guard in `lf gfx`, and the visual review of the gfx stills is part of the gate.
- 2026-12-03 · Music/SFX: Epidemic Sound connector is available and preferred; confirm the plan covers the client's channel before publishing.
- 2026-12-03 · Transcription: whisper's hallucination-silence-threshold silently DROPPED 10 s of real speech (cast list in clip 05). Removed from lf ingest. Always scan transcripts for gaps > 1.5 s inside speech and re-transcribe those windows.
- 2026-12-03 · Whisper drops phrases even without the hallucination flag (clip 05, 29–40 s again). `lf ingest` now runs gap_fill: any hole > 1.5 s with speech energy (> −45 dB) is re-transcribed in a window and merged.
- 2026-12-03 · Gap-fill can leave words out of time order; `lf ingest` now sorts words. Always sanity-check: last word ≈ clip end.
- 2026-12-03 · Section changes between two face clips: use dip (8 f), never dissolve (ghosted double face).
- 2026-12-03 · Trailer in-points: `make_timeline.py` auto-shifts B-roll off dark frames (yavg < 30) to avoid black flashes; title cards on dark backgrounds need a lower threshold.
- 2026-12-03 · Cue words that repeat ("फाइव" in "season five" vs "number five") must use a unique phrase; check every CountdownCard still.
- 2026-12-03 · Prime Video trailers carry a top-left bug that clashes with our watermark: reframe 1.16× toward bottom-right.
- 2026-12-03 · Host recorded no mid-video subscribe line and skipped Emily in Paris: used a subscribe pop; Emily left out (never show a title he doesn't talk about).
- 2026-12-03 · User: never show the same trailer moment twice; make_timeline enforces it (USED in safe_in).
- 2026-12-03 · User: nothing on or near the face. Big text callouts are full-screen opaque cards, not overlays on the face.
- 2026-12-03 · User: music too loud at the start and overall; beds at -33 LUFS-matched, 1.5 s crossfades, SFX bus -5 dB.
- 2026-12-03 · Wide (landscape) photos need PhotoCard wide=True or the portrait crop hides the people.
- 2026-12-03 · Subscribe = SubscribeClick (cursor, click, bell), 4 times per long video, never over a poster.
- 2026-12-03 · After editing a Remotion component, delete 06_renders/gfx/_bundle or the old code is reused.
- 2026-12-03 · Start-of-video music was loud because the non-ducked "music_free" bus ignored adelay and played the end-screen bed at 0:00. Keep every bed on the ducked bus; measure music vs voice per 10 s before delivery.
- 2026-12-03 · Silence cuts must check audio energy, not just whisper gaps (9:12 lost real words). lf paper now only cuts gaps quieter than -38 dBFS.
- 2026-12-03 · Jump zooms read as sudden: ease every framing change over 1.5 s (aroll push ramp).
- 2026-12-03 · Text cards (client pick "B"): 50% dim, text at chest height, letters glide from wide tracking to tight, 0.4 s fades. Reserve the hero trailer shot (e.g. Doom) for the line that names it before other cues.
- 2026-12-03 · Show fixes as playable clips in an artifact before the full delivery.
- 2026-12-03 · Zoom style approved: 1 s eased ramps; opening push-in; push-in at each film's start; punch-ins (~1.22x, hold ~2.5 s) on hook lines, Top 5 excitement, outro question and under every text card.
- 2026-12-03 · Client round 2: (1) voice via Adobe Podcast Enhance, (2) no subtitles, (3) light leak + mouse click on cuts, (4) subscribe at least every 2 min incl. first 5 min, (5) subscribe only on his face, never over B-roll, as the big centre bar, (6) end card like his first long video and never empty. All now default in STYLE.md + template.
- 2026-12-03 · Adobe connector `media_enhance_speech` starts a job but cannot return the file (no poll tool, output not in CC). Use podcast.adobe.com/enhance in Claude-in-Chrome: Chrome upload limit 10 MB per file, so split the voice at a silence into MP3 160k halves (<10 MB each). Adobe output is sample-aligned with the input (0 ms); join halves and set `tl.voice.file`.
- 2026-12-03 · Adobe downloads land in ~/Downloads OR the project root (Chrome remembers the last folder): `mdfind` for `*-esv2-*` and move into 04_audio/voice/.
- 2026-12-03 · Background renders die when the chat session restarts and leave short-but-readable pieces (2-4 frames) -> "picture frame count != timeline". Run `lf build` in a Terminal-panel tab (run_in_terminal), never as a background Bash job. lf now re-checks every cached piece's frame count.
- 2026-12-03 · System python3 lacks numpy -> lf silently skips voice latency compensation. Always run lf as `uv run --no-project -q --with numpy python ~/.agents/skills/longform-commentary-edit/scripts/lf.py ...`.
- 2026-12-03 · New full-screen components must be added to `FULLSCREEN` in lf.py (EndCard was blocked by the alpha guard); semi-transparent full-frame overlays (TextHit, LightLeak) go in `DIMMERS`.
- 2026-12-03 · Final AAC peaked 0.0 dBFS although the mix was limited. Final step: re-limit with 4x oversampling (`aresample=192000,alimiter=limit=0.74,...,aresample=48000`) and copy the video; verify true peak <= -1 dBTP with ebur128.

## 2026-12-03 Panchayat S1-4 recap (user round on v1)
- Faces were cut in trailer B-roll: never corner-zoom to hide the platform logo. Show the trailer full frame and remove the logo with ffmpeg `delogo` (boxes in make_timeline `WM`).
- Trailer shots are only ~0.7-1.5 s: a 2.4 s window mixes scenes (irrelevant) and many tiny inserts read as glitch cuts. Use ONE shot per insert (index.json shots), slow it to >= 0.5x, drop if still < ~1.4 s, and keep inserts sparse and word-matched.
- Cast photos: object-position 'center 14%' so heads are never cropped.
- Cues must be clamped to their own section so nothing spills into the next film.

## 2026-12-03 Panchayat S5 review, round 3 (user)
- Every B-roll must land on its exact word (anchor on the word's whisper start), and every name-drop must show THAT character. Build a character map from the contact sheets first, and check a labelled frame grid of every insert after the render.
- Big lower-middle TextHit lines that repeat his words read as SUBTITLES to the client. Keep only chapter cards, the title card and cast name cards.
- Light leak = full warm flash peaking on the cut, then the leak light sweeps left -> right and clears (~0.8 s). Generator: s5-review/05_edit/make_leaks.py. The stock leak file is mostly black, with only 2-4-frame bursts: use one bright frame as a panned texture, not its motion.

## 2026-12-04 Maatrubhumi round 1 (client)
- B-roll must match the MEANING, not a noun: no mountain shot on "itna serious subject". If nothing fits, stay on his face.
- Memes: never plain stock photos that just illustrate the phrase. Use real meme-style images that break the 4th wall and are funny (client generates them with ChatGPT from our prompt list), shown 50/50 (meme left, his face right), never full screen.
- SFX: only a few, premium and motivated (hook hits, text whoosh, light-leak click, subscribe). No random record scratch / cash / laugh / clock / pencil / rimshot.
- Every light leak gets an audible click (kept out of the de-stack).
- Big headings land exactly on the word he says (use the words.json time), never "near" it.
- Zooms: slow 2.5 s push, then hold at least 8 s; zoom back out on a cut. No quick alternating jump-zooms.
- Hook: open on the trailer's craziest action, hard cuts, title "<FILM> REVIEW 😭" slam. Not a static poster.
- 2026-12-04 SYNC BUG: a pre-cleaned voice file (voice_local/voice_adobe) is tied to the intro length. Changing INTRO without remaking it put the voice 2.5 s early. Fix: remake from 06_renders/audio/voice_raw.wav after any timing change; make_timeline now refuses to build when lengths differ. Also compensate filter latency (afftdn chain = 25 ms) and verify by cross-correlation (0 ms).
- 2026-12-05 Panchayat S6: Saansad Ji = Swanand Kirkire (Wikipedia cast list), in-character at S4 trailer 82.7 s; Vidhayak Ji = Pankaj Jha (S3 83.5 sunglasses, S4 82.0). Use in-character trailer stills for split cards, not red-carpet photos.
- Raw files can arrive misnamed (clip 2 came as "PLAYBOOK.mp4"): check durations + transcript before assuming.
- 2026-12-05 B() picks the shot containing tin+0.2: on sub-second trailer shots that lands on the NEXT shot (Vidhayak Ji came out as a crowd). Contact-sheet labels can also be off. Always verify by extracting the mid-frame of every trailer insert from timeline.json before rendering.
- End-screen: the last subscribe bar must finish before the end gap, or it shows over black.

## 2026-12-06 Dalimb vs Scene
- The Remotion engine `~/Work/04_VideoLab/longform-engine` was deleted outside our commands (not in Trash). Graphics are now drawn by `projects/2026-12-06_dalim-vs-scene/05_edit/make_gfx.py` (PIL → ProRes 4444 alpha, sets `clip` on every cue); `lf gfx` skips Remotion when every cue has a clip. Copy make_gfx.py into new projects; run it AFTER make_timeline.py.
- Trailer delogo must run on the SOURCE frame (put it in the broll `crop` field as `iw:ih:0:0,delogo=...`); `grade` runs after scaling and the boxes fall outside.
- Shots with burned-in subtitles: widen the letterbox with drawbox bands instead of zooming (zoom left subtitle remnants).
- Oswald has no arrow glyphs (↑↓ render as boxes): write words instead.

## 2026-12-08 Avengers Doomsday x X-Men (user, new direction)
- Workflow: compress raws first (4K HEVC 10-bit ~36 Mbps, SSIM >= 0.985), then an UNEDITED A-cut for word review, plus a ~20 s fully styled sample with options, in one artifact. Adobe Podcast Enhance runs only after the user approves the A-cut (hard rule, every video).
- Creative bar: read the script for meaning and build a visual idea per video (taglines on chapter cards, kinetic type, evidence-style graphics). Borrow the TRON motion system (expo-out, blur-in words, highlight block before word, counters). The "<FILM> REVIEW 😭" title is NOT a rule.
- First 5 s must hook: loud riser from frame 1 into an impact; music/SFX synced to trailer cuts.
- Every overlay (name card, label) is clamped to its parent shot and ends before that shot cuts; it never carries onto the next shot or his face.
- Official trailer shots often fade in from black: cut inserts from the first bright frame (measure YAVG per 0.1 s), not from the scenedetect shot start. Old 16:9 trailers can carry letterbox bars (cropdetect, then crop before cover-scale).
- lf paper --drop leaves stray words and the dropped audio; use 05_edit/make_acut.py (word-snapped KEEP ranges + energy-based silence trim + blip filter) instead. Whisper stretches words over pauses, so silence must be found by energy.
- Shell gotchas: ffmpeg inside `while read` needs -nostdin; zsh won't run a command stored in a variable (use a script or function).

## 2026-12-08 (full edit, Avengers Doomsday x X-Men)
- Trailer inserts: never chain into the next trailer shot automatically. It pulled title cards ("TRUST A FEW", "the world is changing"), end cards (BUY NOW) and white flashes. Use one clean shot; if it is short, hold its last frame with the Ken Burns push still running (or loop it in panels).
- A shot index time is the cut START. Pick the MIDDLE of the shot you saw on the sheet, then verify with a 3-frame sheet (15/50/85%) per insert against the spoken word. A first pass had 9 wrong subjects (Hawkeye for "Steve", Beast for "Doom", lab shots for "Charles/Erik").
- Letterboxed trailers (X-Men 2000, X2): crop the bars (cropdetect) before any panel use.
- Face 60–70%: use the DESK layout (graphic left 1180 px, face in a right panel) for explainers. Trailer and comic inserts stay full-screen.
- Low-res comic art (~250 px): framed card over a blurred copy, never full-frame. Missing art becomes a typographic card, never an empty frame.
- Adobe Podcast: never click near the sliders. Use the "Download separate speech track" button (speech only, cleanest). Chrome saves to ~/Downloads. Check alignment by cross-correlation (got 0 ms).

## 2026-12-08 (Doomsday x X-Men v2, client approved instantly)
- Feedback is for NEXT videos unless the user says "re-render". Do not re-render on feedback alone.
- QA BEFORE render (check each cue/graphic/SFX while placing it), never a review pass after render. Saves credits.
- SFX: only classic, modern-YouTube SFX (no cliche/random/horror-sounding ones). Before placing any SFX or music, LISTEN with earshot (describe/rank/find) and check it fits the moment; if it does not, leave it out. whoosh_soft and the generic riser were rejected.
- Hook riser: use the attention risers current creators use (modern tension riser into a hit), not random ones.
- Back-to-back B-roll/trailer shots: never let the A-roll flash for a few frames between them. Merge gaps < ~0.6 s into continuous B-roll.
- Visuals (not text) must be cinematic and realistic, AE/motion-designer grade, built to make the viewer feel the story; entertain, don't teach.
- House SubscribeBar + EndCard live in projects/2026-12-08_avengers-doomsday-xmen/05_edit/remotion/src/house/ (recovered engine source). Reuse them.

## 2026-12-09 (Godzilla x Kong: Supernova, trailer-breakdown video)
- Contact sheets made with ffmpeg `fps=1/N` label frame n at n*N, but the frame shown is at n*N + N/2. Add the half step before picking trailer times (this caused wrong shots: baby Suko for Kong, lava for Kong's face).
- Trailer clips must START on the picked frame (a0 = t - 0.15), not be centred on it, or they open on the previous shot.
- Pre-render QA that works and is cheap: one frame from every insert in a single contact sheet + 6 remotion stills of the graphics. Caught 11 wrong shots before the only render.
- yt-dlp `ytsearch1:` can return the wrong trailer (it fetched Supernova for "New Empire"). List results with --flat-playlist and pick the official id.
- Scripted talk-through videos (not live reactions): put chapter cards in 2 s gaps between takes so the card never covers his speech.

## 2026-12-09 Review sweep (user's past messages, lessons not written down before)
- Hook: when the brief gives a beat-by-beat hook (times, lines, shots), build it EXACTLY as written. No own experiments there (Godzilla: user had to ask "do the starting as he asked"). Creative freedom only where the brief is silent.
- Trailer motion never stops while a B-roll is on screen (user, 2026-12-08). This REPLACES the older "hold the last frame with Ken Burns" idea: if a shot is too short, slow it (>= 0.5x) or pick a longer shot; never a freeze.
- Light leaks need settle time: let each leak finish before the next cue starts; nothing overlaps a leak.
- Lip sync drifted partway through part 1 (2026-12-04 and 2026-12-08). Before rendering, check A/V offset per raw clip (cross-correlate camera audio vs voice track) at the start AND end of every clip.
- Doc vs house style conflict: ask the user in multiple choice BEFORE editing (2026-12-03).
- Compression: ~5% saving was rejected; target large savings (4K HEVC 10-bit ~36 Mbps, SSIM >= 0.985). Transcribe in parallel with compression so assets can start early.
- Count the raw clips that exist; never wait for a clip number that was not delivered.
- "Looks AI slop, not thoughtful" (Panchayat recap v1): every visual needs a reason tied to the line; one visual idea per video, written in DIRECTION.md before building.
- Cleanup: never delete docs/text; keep reusable cast photos, posters, logos, SFX in `_library`; ask before deleting raws of a video the client may still revise.

## 2026-12-16 NO SMOKING (user, on A-cut samples)
- Never use `_library/sfx/riser.wav` again. For a riser use a tonal one that suits the moment.
- Do not blur, dim or darken the background behind his face. Keep the raw picture as shot.
- A sample or preview must never join two separate parts of a take. It read as a mistake (2-3 sentences seemed skipped). Play the A-cut in order.
- Show a photo of each crew/cast member at the moment he names them, with a clean, premium graphic.
- Check each cue while building; deliver once, on an artifact. No review pass after the full render.
- For this job: stop after the A-cut, hand the user the voice file, and wait for the Adobe-cleaned file (the user cleans it).

## 2026-12-17 (NO SMOKING)
- No subtitles of any kind unless the user asks: no burned-in captions and no SRT files.
