# Viral Reviewwala — CURRENT house style (autopilot snapshot, 2026-12-09)

Merged from Long form/STYLE.md + LEARNINGS.md + the two most recent approved videos (Avengers Doomsday x X-Men, approved instantly; Godzilla x Kong: Supernova). Where older notes disagree, the newer one wins and is written here. Older originals: `_orig/`.

**Authority order:** 1) the client's brief for THIS video (every instruction = acceptance criterion; a beat-by-beat hook in the brief is built EXACTLY), 2) the reference YouTuber pattern (`ref_REFERENCE_NOTES.md` §A), 3) this file, 4) your own creative judgement. If the brief and this file conflict, ask the user (multiple choice) before editing.

## Fixed house parts (never change without the user)
- **Format:** 16:9, 1080p master at the camera fps (usually 30), face-cam anchored. No burned-in subtitles.
- **Hook (0-5 s must grab):** no logo intro, no long title card. A modern attention riser from frame 1 into an impact. Trailer's strongest shots cut to his first lines; kinetic words land on his voice. Face appears on line 1 unless the brief says otherwise. The old "<FILM> REVIEW 😭" title is NOT a rule.
- **Chapters:** chapter card per section (number + TITLE + Hinglish tagline), light leak (full warm flash peaking on the cut, then sweeping left -> right, ~0.8 s) + soft click on every chapter change. Leaks get time to settle; nothing overlaps a leak. Never dissolve face-to-face.
- **Zoom rhythm on the face:** wide ~4 s -> slow 2 s push to ~1.18-1.25 -> hold >= 8 s -> slow pull back on a cut. Every framing change eased; never a jump zoom. Punch-in (~1.22, hold ~2.5 s) on hook lines and the strongest opinion lines.
- **Subscribe:** house `SubscribeBar` (engine/house) — big white centre bar at chest height (~79% down), logo + name + handle, cursor clicks Like -> Subscribe -> Subscribed -> bell with SFX, 3.6 s. At least every 2:00 starting ~1:05. ONLY while he is on camera talking (never over B-roll, posters, cards). Last one ends before the end card.
- **End card:** house `EndCard`, 12 s after his last word: KEEP WATCHING GOOD CINEMA, dashed WATCH NEXT slot (YouTube end-screen), round logo + name + handle, bottom COMMENT strip with his outro question + 3 hero posters. Never empty.
- **Voice:** Adobe Podcast Enhance (v2, speech track) on the APPROVED A-cut only, then a light chain (HPF 70, comp 2.5:1, light de-ess). No extra denoiser. Verify alignment 0 ms by cross-correlation.
- **Mix:** music beds 22-26 dB under the voice from the first second (no loud intro), 1.5 s crossfades, one bed per section matched to mood, all on the ducked bus. Master -14 LUFS, true peak <= -1 dBTP (4x oversampled limiter).

## Picture rules
- Nothing on or near his face. Cards: left/right thirds, below the chin (~79%), or full-screen. Face 60-70% of frame -> DESK layout (graphic left ~1180 px, face in a right panel) for explainers.
- **Trailer B-roll:** full-screen, muted, matches the MEANING of the line (not just a noun; if nothing fits, stay on his face). A name said = that exact person/character on screen (verify faces against a web photo; never from memory). Hero shot reserved for the line that names it. Never reuse a trailer moment. Clip STARTS on the picked frame (a0 = t - 0.15); start from the first bright frame (no fade-ins). No black/white frames, no platform logos (delogo on the SOURCE frame), no letterbox bars (cropdetect), no burned-in subtitles (widen bars with drawbox). One clean shot per insert; never chain into the next trailer shot (title cards, BUY NOW, white flashes). Trailer motion NEVER freezes while on screen: slow it (>= 0.5x) or pick a longer shot.
- Back-to-back B-roll: never flash the A-roll between them (merge gaps < 0.6 s).
- Overlays (name tag, label) live inside their parent shot and end before that shot cuts.
- Names/films: every person or film he names gets a visual on that word (photo, poster, cast lower third, row of posters). Posters/cast from official sources; cast heads never cropped (object-position centre 14%).
- Headings land on the exact spoken word (words.json time). No subtitle-like text that repeats his sentences.
- Memes (reviews/comedy beats): funny, fourth-wall, 50/50 (meme left, face right), never full screen, never plain stock.

## Creative layer (per video, in DIRECTION.md)
- One visual idea per video, from the script's meaning (Avengers = "case file" evidence; Godzilla = cinematic investigation). Taglines on chapter cards. Cinematic, story-driven, AE/motion-designer grade; entertain, don't teach. Never classroom or template look.
- Motion system (TRON takeaways): expo-out entries (cubic-bezier .16,1,.3,1), exits 0.2 s, blur-in words 10->0 px over 6 f, highlight block wipes in before its word, counters linear ~1.1 s, Ken Burns 1.03->1.13 on stills. Nothing static > 1.5 s.
- Type: Anton (titles/claims), Montserrat 600 (labels), one italic serif for emotional words, max one per section. Oswald has no arrow glyphs. Palette per video; brand colours (red #EA0F14, yellow #F7D34C, cream, black) only when they fit.
- Grade: natural skin; footage may be graded to the video's mood.
- Video-type patterns: review (memes 50/50, verdict on face) · release list (date cards, OTT opener, countdown on unique phrase) · recap (character map first) · VS (clear faces on split cards) · explainer/theory (case-file evidence, THEORY stamp) · trailer breakdown (brief beat map literal, theory stamps).

## Sound
- Few SFX, premium, classic modern-YouTube only. LISTEN to every SFX and music cue with earshot before placing it; if it does not fit the moment, leave it out. Rejected: whoosh_soft, the generic riser, horror stingers, record scratch, cash, clock, laugh, rimshot, pencil. Click on every light leak. Silence (~0.6 s) before big reveals. Music/SFX synced to trailer cuts in the hook.
- Music: Epidemic Sound first (connector), else `_library/music`.

## Workflow rules
- Compress raws first; transcribe in parallel. A-cut UNEDITED for word review; Adobe only after the user approves it.
- Check every cue while placing (contact sheet of one frame per insert + stills of each graphic + earshot per SFX). Render ONCE. No post-render review pass.
- Feedback = for the next video unless the user says "re-render" (in autopilot: a "Request changes" note IS a re-render request).
