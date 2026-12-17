# Viral Reviewwala house style (approved by the user, Dec 2026)

This is the DEFAULT look and sound of every long-form video. Use it unless the client's brief for that video explicitly asks for something different; the brief always wins on the points it covers. Working reference project: `projects/2026-12-03_dec2026-releases/` (its `05_edit/make_timeline.py` is the template, copied to `_TEMPLATE/05_edit/make_timeline.py`).

## Picture
- **Base framing:** face-cam alternates 1.0 / 1.12 at cuts and about every 7 s inside long takes (`lf paper --zooms 1.12,1.0`).
- **Zooms are never jumps:** every framing change eases over **1.0 s** (`RAMP = 1.0`).
- **Opening:** 1 s push-in from the first frame. **Every film/section start:** gentle 1 s push-in out of the dip.
- **Punch-ins (hooks):** ~1.22x, 1 s in, hold ~2.5 s, ease out. Use on: hook lines in the intro ("dhamakedaar", "lekin sirf...", "sabse zyada exciting"), the strongest opinion lines, Top-5 excitement, the outro question, and under every big text card. `PUNCH` list in make_timeline.
- **Section changes:** light leak (warm bloom, 0.8 s, strength 0.75) + soft mouse click (-10 dB) on every section change; replaces the old dip to black. Real jump cuts inside a take get a lighter leak (0.5 s, 0.5) + click. Never dissolve between two face shots (ghosting). Auto-placed by the leak pass in make_timeline.
- **Silence cuts:** only real silence (`lf paper` checks audio energy, -38 dBFS). Never cut inside a phrase even if whisper missed words.

## B-roll (official trailers)
- Shot matches the exact words (name said = that person on screen; "Doctor Doom" = Doom himself). Read the trailer contact sheets (`03_assets/trailers/<name>_index/sheet_*.jpg`) before choosing in-points.
- **Never show the same trailer moment twice** (enforced by `USED` in `safe_in`). Reserve the hero shot for the line that names it: put that `B(...)` line first in its section.
- No black/white frames: `safe_in` skips YAVG < thr and > 228. Drop a shot that still fades; use his face instead.
- Crop away letterbox and platform bugs (Prime Video top-left: zoom 1.3 toward bottom-right). Shots 1-3 s, muted.

## Graphics (Remotion components in the longform engine)
- **Nothing on or near his face.** Face occupies the centre; cards go left/right edges, lower third, or full-screen.
- **Name-drops:** every person or film he names gets a visual at that word: `PHOTO` (single person; `wide=True` for landscape photos), `ROW` (several names in one breath), `POSTER` (film title open), `CAST` (lower third).
- **Text cards = TextHit "style B":** 50% top-to-bottom dim over the shot, text at chest height (57%), letters glide from wide tracking (60) to tight (~0.7 s expo-out), 0.4 s ease in/out, gold rule + gold sub line. Slow push-in under it.
- **Release-date card (DateCard):** film name large (Oswald, uppercase) over gold date + platform logo on a white chip, or THEATRES; gold bar grows, plate wipes in, smooth fade out. One per film, lower-left.
- **OTT section opener:** `OttOpener` full-screen: "OTT" title with posters drifting behind, real platform logos. No "THEATRES" on it.
- **Subscribe (client rule):** big white centre `SubscribeBar` (logo, name, handle, like, Subscribe -> Subscribed, bell) at chest height, 3.6 s, cursor clicks like/subscribe/bell with SFX. **At least one every 2 min from 1:05** (first 5 min included). **Only while he is on camera talking**: never over B-roll, photos, posters or full-screen cards. Auto-placed by the bar pass in make_timeline (`BARS`). The old small top-right `SubscribeClick` is retired.
- **End card:** `EndCard`, 12 s after the last word: KEEP WATCHING GOOD CINEMA, dashed WATCH NEXT box (YouTube end-screen slot), round logo + name + handle, and a bottom COMMENT strip with his outro question + 3 hero posters, so it is never empty. Same layout as the client's first long video (`reference/past_editor/8_Underrated_Netflix_Movies_FINAL.mp4` 515-528 s).
- **Countdown/Top-5:** `CountdownCard` full-screen, anchor on a unique phrase ("number five", not "five").
- Palette: graphite #0E0F12 plates, off-white #F4F1EA, one accent December-gold #E8B04A (change accent per video only if the brief or topic calls for it). Type: Oswald.
- Logos: official SVG/PNG; light-coloured logos need a dark fill or a contrasting chip.

## Subtitles
- **OFF by default (client, Dec 2026): no burned-in subtitles** (`"ass": None`). Only if a brief asks for them again:
- Continuous through the whole video, romanised Hinglish, `*key words*` in gold and larger. Oswald 74 / key 88, outline 4.6, shadow 3, back box &H60000000, margin 46. Shown over full-screen cards too.
- Write captions from what he actually says (listen where whisper is unsure); check names and every line after paper-edit changes.

## Sound
- **Voice: Adobe Podcast Enhance v2 (client rule)**, speech 50 %, music/background 10 %, on the *edited* voice (after paper edit), then only a light chain (highpass 70, comp 2.5:1, light de-ess). Never re-denoise on top. See PLAYBOOK step 7.
- **Music:** Epidemic Sound, one bed per section matched to the film's mood; 1.5 s crossfades between beds; every bed ~**23-24 dB under the voice** from the first second to the last (`lf levels`, target 24). All beds on the ducked bus. No louder intro.
- **SFX:** Epidemic premium set in `04_audio/sfx/` (`es_whoosh_mid`, `es_lowhit`, `es_glasspop1`, `es_click1`, `es_chime`, `es_dark_impact`, `es_riser`). Whole SFX bus 5 dB lower than the old default; signature hits (e.g. a villain reveal) audible: metal hit -6, riser -16 after the bus trim.
- Final: -14 LUFS integrated, true peak <= -1 dBTP.

## Review loop with the user
1. Live progress page while rendering (`lf progress`, open http://127.0.0.1:8765 in the built-in browser).
2. After a render: QA + agent's own frame review, then **playable preview clips of every changed moment** (`lf clips` -> publish as an artifact) before calling it final.
3. Style choices the user might want to compare (e.g. text card looks): mock 2-3 options in one artifact and ask, before rendering.

## Client round 1 on Maatrubhumi (2026-12-04): lasting rules
- Zoom: 2.5 s slow push, hold >= 8 s, out on a cut.
- Memes: funny 4th-wall meme images, 50/50 split (meme left, face right), never full screen, never plain stock.
- SFX: few and premium only; a click on every light leak.
- Headings on the exact spoken word.
- Hook: trailer action montage + "<FILM> REVIEW 😭" title.

## Client round 2 (Dalimb vs Scene, 2026-12-06): lasting rules
- Zoom rhythm: wide ~4 s -> slow 2 s push to 1.25x -> hold >= 8 s -> slow 2 s pull back to 1.0 -> repeat (smooth ramps, never on a jump).
- Headings and the subscribe bar sit BELOW his face (chest, ~79-80% height), never across the face.
- VS/split cards: the actor's face must be clear and recognisable (pick a sharp close-up, no platform logo).

## Additions 2026-12-08
- SFX must be heard (earshot) before use; classic modern-YouTube set only; drop anything that does not fit. Modern attention riser into a hit on the hook.
- No A-roll flash between consecutive B-roll shots (merge gaps < 0.6 s).
- Visuals cinematic and story-driven (AE/motion-design grade), never classroom-style.
- Subscribe/end card: always the house SubscribeBar + EndCard (src/house/).

## Additions 2026-12-16
- Face cam stays as shot: no background blur, dim or grade. If a card needs contrast, put a solid plate behind the words, not a dim over him.
- Never use `_library/sfx/riser.wav`.
