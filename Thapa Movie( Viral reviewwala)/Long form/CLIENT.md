# Client: Viral Reviewwala (long-form)

Channel: youtube.com/@Viralreviewwala. Hinglish face-cam movie content: reviews, trailer reactions, theories, OTT recommendations (Bollywood, South, Hollywood). Shot on a poster-wall set, lav mic, 16:9, 3 to 11 min.

## Hard rules (in priority order)
1. **The doc the client sends for each video.** Every instruction in it is an acceptance criterion: timings, overlay text, effects, sound notes, "avoid" lists. Copy them into `02_research/brief_rules.md` and tick each one off in QA.
2. **His YouTube reference** (`reference/ref_youtuber/`, FlickVerse "Flick the News 108"). What it establishes:
   - Start on his face with a short teaser hook. No logo intro, no long title card.
   - His face anchors the video. Jump cuts alternate framings on sentence changes.
   - Information sits *beside* his face: posters and photos flanking him, a bold name label at the bottom, small fact labels for numbers.
   - Trailer B-roll is full-screen and muted under his voice, chosen for what he is saying.
   - Hard cuts, a calm music bed well under the voice, no burned-in subtitles.
   - Measured: 13 to 17 cuts/min after the intro, median shot 2.4 s.
3. **Craft gate** of the `longform-commentary-edit` skill (zero glitches, voice first, verified facts).

Everything else follows the approved house style in `STYLE.md` (picture, graphics, subtitles, sound, review loop) unless the brief says otherwise. Per-video choices (accent colour, music per section, which films get which visuals) go in `05_edit/DIRECTION.md`.

## Inputs you may use (not rules)
- Brand kit: `../channel assets and info/brand/`. Logo (`logo_circle.png`), banner, and the colours his thumbnails use (red #EA0F14, yellow #F7D34C, cream, black). Use them when they fit the video; never force them.
- His past brief, written for the "8 Underrated Netflix Movies" video: `../channel assets and info/instructions.txt`. It shows his taste: friend-style, face anchor, 105 to 112% punch-ins, key-word captions only, mostly hard cuts, restrained SFX, natural skin, no spoilers, end-screen space.
- Analysis of the reference and the past editor's cut: `reference/REFERENCE_NOTES.md`.

## Never repeat (from the past editor's cut, measured)
Cutting into trailer fade frames (black blinks); 1-frame white flash transitions; NETFLIX watermark and letterbox bars visible; an 8 s title card after the hook; a static single framing; captions in some sections but not others; a squashed mix (LRA 2) with music under every second; a subscribe pop-up before any value; ending on a white frame.

## Delivery
1080p master (4K only if the brief asks) at the camera's fps, stems, Hinglish + English SRT, chapters, sources. Finals are copied to `export/`.
