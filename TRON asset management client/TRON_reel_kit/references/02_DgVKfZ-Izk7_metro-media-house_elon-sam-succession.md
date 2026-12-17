# Reference 02: Metro Media House, "Elon vs Sam: real-life Succession" (DgVKfZ-Izk7)

Source: https://www.instagram.com/reel/DgVKfZ-Izk7/ · @metromedia.house · posted 2026-11-29 · 2.6k likes
Local files: `references/DgVKfZ-Izk7/` (`video.mp4`, `frames_5fps/` 425 frames, `sheets/` 22 larger contact sheets, `transcript/`, `rea/` tool breakdown)
How this was studied: every frame at 5 fps (f_0001 = 0.0 s, frame n = (n-1)/5 s) read through 22 timestamped sheets (rebuilt at 380 px tiles because the video is 16:9), plus ffprobe, PySceneDetect, ebur128, stem separation and a local Whisper transcript. Facts I saw are plain. Inferences are marked **(inferred)**.

---

## 1. Spec

| | |
|---|---|
| Format | **1916×1078, 16:9 landscape**, 25 fps (not 9:16 like the other references) |
| Length | 85.0 s (the last 4 s are the CTA card; the Whisper repeats after 84.7 s are a hallucination on music, ignore them) |
| Cuts | 58 hard cuts, average shot ≈ 1.4 s, many 0.6–0.9 s |
| Words | 284 words in 84.5 s → ≈ 202 wpm |
| Loudness | -14.3 LUFS integrated, LRA 3.0 LU, true peak -0.6 dBFS |
| Voice | Male narrator, flat and steady. The tool flags it as TTS; I could not listen, so treat it as **(inferred) synthetic or heavily processed** |
| Music | Present. Tool estimate: ≈146 BPM, F major, about -22 LUFS (≈ 7 LU under the voice), cinematic-trailer style, ends with the video |
| SFX | 25 hits, 21 distinct sounds: whooshes on cuts and card moves, pops on text, a few clicks and risers |
| Topic | OpenAI founder story: Sam Altman is not the founder, Elon Musk is → a "real life Succession" of money, boardroom coup and return → "comment STORY" for a PDF of more founder stories |

## 2. One-line verdict

A **documentary-trailer** edit: a fast voice-over with one literal visual metaphor for almost every phrase, every second word-by-word captions, and a different transition style per segment. It reads as expensive because nothing repeats: money, globe, crowd, chessboard, explosion, maze, countdown clock, calendar flip, night-vision code, burning dollars, each lands once.

## 3. Structure (story beats)

| Time | Beat | What happens |
|---|---|---|
| 0.0–3.8 | **Hook** | Green ChatGPT-coloured card; Sam Altman cut-out pixel-resolves in with the OpenAI knot behind him, then "Sam Altman is not the founder of OpenAI." The flip comes at "This man is" (Elon on a stage, OpenAI knot halo around his head) |
| 3.8–7.0 | Frame the story | Two-shot of Elon and Sam shrinks into a card on grey, splits and spins apart, then a pinwheel wipe opens on a dark dinner scene: "the closest thing we have to real life Succession" |
| 7.0–11.4 | **Pull quote** | Succession clip, Logan Roy: stacked condensed caps "YOU'RE NOT A KILLER. YOU HAVE TO BE" → red inverted flash → giant blood-red "A KILLER" with the clip inside the letter gaps |
| 11.4–24.6 | Who did what | Elon first: "bankrolled" (cash), "the one company on Earth" (globe), "no single person" (crowd), "was ever supposed to control" (chessboard), "OpenAI" (clouds), "a non-profit with a kill switch" ('End' key, explosion), "to fire even the CEO", "the safest structure" (maze), "anyone ever built." |
| 24.6–34.0 | The betrayal | "Elon basically tried to take the whole thing for himself" (Twitter HQ sink), "when Sam said no, he pulled his money and walked away like it never existed" (dollars, walking silhouette, derelict corridor, red nuclear glow) |
| 34.0–40.4 | Sam alone | "Sitting on the most expensive technology on Earth with nothing" (datacentre drone shots, server aisle, globe, fire) |
| 40.4–46.8 | **The pivot** | "He does the one thing they swore they'd never do: lets Microsoft in with $10 billion." Number animates $10 → $10,000,000,000 |
| 46.8–52.4 | Rise, then the coup | Devday crowd → "becomes the fastest growing company in history. Then on a random Friday…" (clock, calendar flip JUN/SEP/DEC, searchlights) |
| 52.4–58.0 | **Kill switch** | "…his own board actually presses the kill switch" (terminal code), "they just made the biggest mistake of their lives" |
| 58.0–66.4 | Reversal | "Within four days, Sam's back, every person who voted against him is gone" (spiral clock, walking away on a beach, OpenAI blueprint wordmark, chip, green night-vision glitch) → "one person controls it" |
| 66.0–74.0 | Verdict | "The two people who started this are now the two most hated men in tech. One for selling it out, the other for trying to burn it down." (neural-net and matrix graphics, burning dollars) → "They agreed on one thing." (type masked in blocks) |
| 74.0–82.8 | **Twist and widen** | "Turns out, they were both right about each other." → "And Sam's not the only one who got fired from his own company and came back bigger" (Steve Jobs, Jack Dorsey, iPhone launch) |
| 82.8–85.0 | **CTA** | Curved-letterbox card, PDF icon: "Comment 'story' and we'll send it your way." |

Storytelling logic: strong claim first ("not the founder"), a cultural anchor (Succession) in the first 7 s, then a strict chronological case file with a single idea per line. The widening at 77 s ("not the only one… Jobs") turns a gossip story into a pattern, which is what makes the PDF offer feel valuable.

## 4. The core trick: literal visual metaphor

Nearly every phrase gets one asset that illustrates it directly:

| Phrase | Asset |
|---|---|
| "bankrolled" | macro of dollar bills, RGB split |
| "the one company on Earth" | OpenAI knot on grey → rotating globe |
| "that no single person" | black-and-white crowd, one blurred figure |
| "was ever supposed to control" | chessboard with tracking boxes drawn on a pawn |
| "OpenAI" | cloud-sea sunrise with a wordmark |
| "a non-profit with a kill switch" | 3D keycap "End", then explosion plate |
| "the safest structure" | glowing maze around a tower |
| "walked away like it never existed" | silhouette on a road, derelict corridor, red particle glow |
| "now Sam's sitting on the most expensive technology" | data-centre drone shots, server aisle, globe network |
| "with nothing" | burning room |
| "lets Microsoft in with $10 billion" | OpenAI + Windows logos on a stage, number count-up |
| "random Friday" | pocket-watch → date flip (JUN 05, SEP 12, DEC 22) → searchlights |
| "kill switch" | terminal code scrolling |
| "within four days" | spiral roman clock |
| "every person who voted against him is gone" | man walking along a wave-washed beach |
| "so no one could ever control AI" | microchip → green night-vision code |
| "to burn it down" | burning banknotes |
| "they agreed on one thing" | black frame with white blocks that fill with text |

Why it works: the eye gets a decoded "caption" in picture form for each phrase, so sound-off viewing works and the brain never has nothing new to process.

## 5. Frame log at 5 fps (grouped)

Frame n = (n-1)/5 s. "cap" = word-by-word caption (words accumulate then reset).

| Frames | Time | Visual | Cap / text | Technique |
|---|---|---|---|---|
| 1–4 | 0.0–0.6 | Green card, OpenAI knot, Sam cut-out **pixel-resolves** from big mosaic blocks to sharp; white rectangles slide across | "Sam" / "Sam Altman" | Mosaic-to-sharp transition; bold grotesk title stacked in 2 lines top-left |
| 5–8 | 0.8–1.4 | Card shrinks to a framed rectangle on a pale vignette | "Sam Altman is not the" (the "not" in pink) | Title letters slide per word |
| 9–11 | 1.6–2.0 | Cut: Sam interview, warm lamps; orange dot-matrix particles disperse | "of" → "OpenAI" drawn as an orange dotted outline then filled white | Dotted-outline text draw |
| 12–14 | 2.2–2.6 | Same; "OpenAI" fills, Sam blurs and slides out left | "OpenAI" | Moving blur on exit |
| 15–19 | 2.8–3.6 | Elon at a presidential podium, blue stripes, OpenAI knot ring around his head | "this / this man / this man is" under a large "OpenAI" | Whip-pan feel, small caption under a large title |
| 20–25 | 3.8–4.8 | Sam and Elon two-shot in rounded card with blurred, stretched edges, shrinks on pale grey | "and / and what / and what happened / between" | Card scale-down with soft edges |
| 26–31 | 5.0–6.0 | The card **splits into two tilted halves that fly apart**, motion-blurred zoom; black pinwheel blades with a checkerboard centre expand | "between them / is the closest thing" | Split-and-spin; pinwheel wipe (5.8 s) |
| 32–36 | 6.2–6.8 | Pinwheel opens a letterboxed dinner scene in **negative colours** | "we have to / real" | Inverted-colour reveal |
| 37–41 | 7.0–7.8 | Succession dinner, dark and warm, true colours | "real life / real life Succession" | |
| 42–52 | 8.0–10.4 | Logan Roy close-up, dim, shallow | Big white condensed caps stacked on the right, word by word: "YOU'RE / NOT / A KILLER." then "YOU / HAVE / TO BE" | Condensed bold caps, slight blur-in |
| 53 | 10.6 | **Red inverted flash** of the same shot | | One-frame colour inversion |
| 54–57 | 10.8–11.2 | Black frame, giant dark-red grunge "A KILLER" with the clip as a small window in the letters | | Text-as-frame, splatter texture |
| 58–60 | 11.4–11.8 | Elon on a stage (brown/orange set) then tight on Elon | "Elon's" → "Elon's the" | Caption style changes to white bold small, centred |
| 61–66 | 12.0–13.2 | Dollar bills macro, RGB split, whip pan across "WE TRUST" | "who bankrolled / the" | |
| 66–70 | 13.0–13.6 | Dark grey; the OpenAI knot **scales up** with glitch strips | "the one / the one company" | Glitch strips + scale |
| 70–76 | 13.8–15.0 | Rotating globe on grey, then crowd (B&W, pixelating in) | "on earth / that / that no / that no single" | Pixelate transition |
| 76–82 | 15.2–16.4 | Blurred crowd, single walking silhouette, extreme eye close-up | "that no single person / was / was ever supposed" | Speed-ramped slow focus |
| 83–86 | 16.6–17.2 | Chessboard with drawn tracking boxes/arcs; pawn highlighted | "to control" | **HUD overlay** (rectangles, dotted arcs, x/y readouts) |
| 87–91 | 17.2–17.8 | Cloud sea sunrise; "OpenAI" wordmark; clip becomes a shrinking card | "a / a nonprofit" | Card shrink to grey |
| 92–99 | 18.0–19.0 | 3D "End" keycap on grey; then **explosion plate** (orange-white) with embers | "a nonprofit / with / with a kill / with a kill switch" | Plate swap on the word "kill" |
| 100–109 | 19.2–20.6 | Sam at a Senate hearing (pixelated in), then Sam on blue curtains | "to fire / to fire even / the CEO" | Pixelate into hearing, whoosh at 19.2 |
| 110–120 | 20.8–22.0 | Maze with a glowing tower, letterboxed; caption grows "The safest structure" | "The safest structure" in large | Letterbox bars close in |
| 121–127 | 22.0–23.2 | **Pixel block** frame, then white curved card (fisheye-bent letterbox) | "anyone / anyone ever / anyone ever built." small dark text | Curved-bar "bulge" warp, light card |
| 128–133 | 23.4–24.4 | Sam and Elon two-shot in a data-centre lobby | "he picked / he picked Sam / to run it" | |
| 134–140 | 24.6–25.6 | Sam in a dark room (mic), then **lightning-edged OpenAI knot** on black | "but / but rather / but rather than protect" | Neon edge-light on the logo |
| 141–152 | 25.8–27.0 | Knot wobbles, pixelates; Elon steps off a Cybertruck | "what he'd built / Elon / Elon basically tried" | Pixelation as cut |
| 153–158 | 27.4–28.4 | Elon on a podcast set (red mic) | "to take / to take the" | |
| 159–165 | 28.2–29.2 | NYT DealBook stage, then Twitter HQ lobby (sink), shrinks to a framed card on grey | "to take the whole thing / for / for himself" | Card shrink |
| 166–171 | 29.6–30.4 | Sam interview, then Sam close with Bloomberg logos, **vignette + soft blur** | "when / when Sam said no" | |
| 172–181 | 30.8–31.8 | Sepia banknotes with a push, then silhouette walking in light | "he pulled / his money / and / and walked" | Sepia grade for the money |
| 182–189 | 32.0–33.0 | Walker, derelict dark corridor, then glowing red globe with embers | "away / like it never / existed" | Red/orange sci-fi plate |
| 190–197 | 33.8–35.0 | Black, then a low-res webcam shot of young Sam, then drone shot of a data-centre site | "now / now Sam's sitting" | Fully different footage grade = archival feel |
| 198–205 | 35.4–36.6 | Top-down data-centre, aisle in yellow | "on the most expensive technology" | Tilt-shift / cyan-yellow grade |
| 206–214 | 37.0–38.0 | Earth with network lines, pixel block, fire in a room | "on earth / with / with nothing" | |
| 215–218 | 38.6–39.0 | Black frame, "so" | "so" | Beat of silence for the pivot |
| 219–227 | 39.0–40.4 | **Red beam with HUD tracking boxes and x/y numbers** | "instead / so instead of / letting it die" | Tracking overlay |
| 228–237 | 40.4–42.8 | Sam on a dark stage, pixel-grid shapes; a hand signing a paper (HUD arrows) | "he does the one thing / they swore" | |
| 238–245 | 43.0–44.6 | Satya Nadella on a gradient stage, then OpenAI + Windows logos | "lets Microsoft / in" | |
| 246–250 | 44.6–45.0 | Same stage | big "$10" appears | Count-up headline |
| 251–260 | 45.2–46.0 | OpenAI logo scales, **"$10,000,000,000" in huge bold**, handshake in background | "with" small above | Number grows from $10 → billions as the digits are typed |
| 261–270 | 46.2–47.6 | Pale-purple Devday screen, then cheering crowd | "and the nonprofit / becomes" | |
| 271–283 | 47.8–49.4 | Sam walking the stage, then orange blurred flame/horse plate | "the fastest / growing company in history" | |
| 284–289 | 49.6–50.2 | Black frame, pocket watch (sepia) | "then / then on" | |
| 290–296 | 50.4–51.0 | Pixel block, then **flip-calendar numbers** JUN 05 → SEP 12 → DEC 22 (grainy) | "on a random Friday" | Calendar-flip roll |
| 297–305 | 51.2–52.2 | Ring of searchlights on orange | "his own board" | |
| 306–316 | 52.4–54.0 | Man talking, grey frame, then **terminal code** with a glitch | "actually presses / the kill switch" | |
| 317–337 | 54.2–56.0 | Quick cut-aways of three speakers (park, TED woman, young man) | "but they just made / the biggest mistake / of their lives" | Cutting between "testimony" faces |
| 338–350 | 56.2–58.0 | Woman at a panel, then **spiral roman clock** | "because within four days" | Clock spiral with slow rotation |
| 351–358 | 58.2–59.0 | Sam on stage (pale-colour flash in) | "Sam's / Sam's back" | White colour flash |
| 359–369 | 59.2–60.6 | Empty boardroom, man walking on beach | "every person / who voted against him" | |
| 370–379 | 60.8–61.4 | Beach figure; then OpenAI **blueprint wordmark** with dimension lines | "is gone / and / and the company" | Blueprint wireframe wordmark → solid |
| 380–386 | 61.8–62.2 | Wordmark solid, then pixel blocks | "and the company built" | |
| 387–393 | 62.4–63.0 | Microchip glowing orange | "so no / could" | |
| 394–404 | 63.2–64.4 | Green night-vision code and glitching head silhouette; flash to pale lilac | "could ever control AI" | Green glitch plate then white flash |
| 405–415 | 64.6–66.0 | Sam in the Senate hearing | "one / one person / controls it" | Slow push |
| 416–425 | 66.0–67.4 | Elon and Sam on a panel, then Elon in a meeting | "the two people / who started this" | |
| 426–435 | 67.6–68.4 | Sam on a blue curtain, Elon on podcast, Sam talking | "are now / are now the / most hated" | |
| 436–450 | 69.0–69.8 | Neural-net and matrix equations on dark | "most hated men / in tech" | Maths graphics as "technology" shorthand |
| 451–459 | 69.8–70.6 | Sam on stage, speaker slides | "one / one for selling it out" | |
| 460–469 | 70.8–71.8 | Elon at NYT DealBook | "the other for trying to" | |
| 470–475 | 72.0–72.6 | Pixel block → burning banknotes in a hand, white-hot bloom | "to burn it down" | Pixelate into plate |
| 476–490 | 72.8–74.0 | Black frame; text fills in with white blocks | "They / They agreed on one thing" | **Block-fill text reveal** |
| 491–498 | 74.2–74.6 | Curved white card "Turns out", fades grey | "Turns out" in dark bold | Curved-bar bulge |
| 499–510 | 74.8–76.0 | Sam on Y Combinator stage, Elon at the Breakthrough Prize with open arms | "they were / they were both right" | |
| 511–525 | 76.0–77.4 | Elon, negative flash, vintage Jobs clip, Macworld cover | "about each other / and Sam's not / the only" | Vintage clip grade |
| 526–539 | 77.6–79.0 | Jobs at Stanford, Dorsey, Apple keynote | "who got fired / from his own company" | |
| 540–551 | 79.4–80.4 | iPhone keynote slide (iPod, Phone, Internet) | "and came back bigger" | Whip-zoom in |
| 552–566 | 80.6–82.0 | Typewriter hands, dark blue light; TED stage | "we've put together / the stories / of the ones" | |
| 567–572 | 82.2–82.6 | Jobs close-up | "who did" | |
| 573–585 | 82.8–84.8 | **Curved-letterbox card**, PDF icon (macOS style) | "Comment" typed on, "Comment 'story'" then small "and we'll send it your way." | Typewriter effect; icon sells the "PDF" |
| 586–596 | 84.8–85.0 | Hold, end | | |

## 6. Typography and captions

| Use | Look |
|---|---|
| Body captions | White, medium-bold neo-grotesque (Inter / Helvetica Neue / SF Pro-like), tight negative tracking, ~3% of frame height (≈ 30 px at 1078), **centred both ways (≈ 50% height) over the subject**; words accumulate on the line then reset after ~3 to 6 words (so a phrase builds as spoken) |
| Pull quotes | Bold condensed caps (Bebas Neue / Anton / Druk-like), stacked 2–3 lines, white, on the right third; **red grunge "A KILLER"** huge with video windows in the gaps |
| Numbers | Large bold sans with real tracking; the $10 → $10,000,000,000 count-up fills the lower third and pushes the logos up |
| Section titles | "The safest structure" large in light weight with a glow; "Turns out" on a white curved card in bold black |
| CTA | Bold sans with a small macOS PDF icon above, smaller second line typed on |

Two systems are used together: **small centred captions for narration**, and **large type in the visual language of the clip** (action-movie condensed caps for the movie line, blueprint wordmark for the logo, calendar flip for dates).

## 7. Transition vocabulary (the real value of this reel)

| Transition | Seen at | How to build it |
|---|---|---|
| **Pixel-mosaic resolve** | 0.0, 19.2, 22.0, 26.4, 37.8, 50.4, 62.2, 72.0 | Pixelate effect from 40 px blocks to 1 px over 0.2–0.4 s, applied to the incoming clip |
| **Card shrink on pale grey** | 1.2, 4.0, 17.4, 29.0 | Clip scales to ~35–50%, rounded and soft-edged, on #bdbdbd grey; caption continues |
| **Split-and-spin** | 4.8–5.6 | Duplicate the card, mask left and right halves, rotate ±8°, translate apart with motion blur |
| **Pinwheel radial wipe** | 5.8–6.6 | Black blades from a centre point with a checkerboard hub; incoming footage in negative |
| **Inverted-colour flash** | 6.4, 10.6 | Invert + hue shift on the first or last 2–4 frames |
| **Curved letterbox ("bulge")** | 21.0–23.2, 74.2–74.6, 82.8–85 | Barrel distortion on the whole frame with black bars top and bottom; used on the "label" cards |
| **White flash** | 58.2, 64.4 | 1–3 frames of white at 60–80% opacity |
| **Whip pan / push** | 12.4, 27.6 | Directional blur + 8–15% scale |
| **Glitch strips + RGB split** | 13.0, 25.6, 54.0 | Horizontal slices displaced, R/B offsets of 3–6 px |
| **HUD tracking overlay** | 16.8, 39.0–42.0 | Rectangles, dotted arc paths, tiny x/y numbers, drawn over a plate in a sheen of white at 60% |
| **Block-fill text reveal** | 72.8–74.0 | Solid white blocks the width of each word, replaced by the word as it is spoken |
| **Typewriter** | 82.8–85.0 | Per-character reveal, caret not visible |

## 8. Colour and grade

- Each plate has a **distinct grade**, deliberately: green (ChatGPT) for the hook, warm interview tungsten for Sam, orange/red for "danger" (kill switch, fire, burning money), sepia for money, teal/yellow for the data-centre, green night-vision for "AI control", pastel lilac for Devday. The colour changes tell the emotional stage even with sound off.
- Subjects are lifted with vignette; vintage clips get grain.
- Neutral grey (#bdbdbd to #d8d8d8) is the "reset" ground between busy plates.

## 9. Sound

- **Voice** ≈ -15 LUFS, constant, very little breath variation, ~202 wpm. Whether TTS or a real recording, it behaves like one: no pauses longer than ~0.3 s except at 38.6 s ("so") and 72.8 s ("They agreed…") where the voice is held for effect.
- **Music** ≈ -22 LUFS, tool estimate 146 BPM, F major. A tense cinematic bed, with a lift at 56–60 s and a strong tail at the CTA (the music energy rises to ≈ -18 dBFS in the last 5 s). Cuts do not appear to be locked to the beat; they follow the voice.
- **SFX (25 hits, tool-detected):** clicks 6.8, 11.3, 68.8, 84.2; whooshes 7.9, 36.4, 41.1, 46.0, 49.7; pops 13.4, 19.2, 29.4, 37.4, 48.8, 56.2, 58.2, 61.3; dings 18.1, 23.2, 25.4; "other" 10.9 (impact on "A KILLER"), 22.1, 28.8. They accompany cuts and text pops; the loudest are the "A KILLER" impact and the Microsoft/$10bn moment.
- Final mix: -14.3 LUFS with peaks just under 0 dBFS.

## 10. Why it keeps people watching

1. **Claim + cultural anchor in the first 7 s** ("not the founder" + "real life Succession").
2. **One idea per line, one asset per idea**: the viewer's attention is rewarded every ~1.4 s.
3. **Controlled variety:** about 12 transition types and 10 colour grades, none repeated back to back.
4. **Real footage mixed with graphics**: archival and conference clips are the "evidence", the graphics are the "emotion".
5. **Silence beats before the big beats** ("so" at 38.6 s, "They agreed…" at 72.8 s).
6. **A twist at 74 s** ("they were both right about each other") followed by widening to Jobs/Dorsey, which sells the CTA.
7. **Specific CTA with a physical object (a PDF icon)**, typed on over 2 s, readable at any size.

## 11. How to rebuild (OpenFilm / HyperFrames / Remotion)

Components to build once:

- `WordCaption(words[], reset=5)`: centred at 50% height, white, Inter 600, −0.03em tracking, words appear on `word.start` times from the Whisper JSON, hard cut at reset.
- `Pixelate(clip, from=40, to=1, dur=0.3)`: canvas or CSS filter pass.
- `CardShrink(clip, scale=0.45, bg='#bdbdbd', radius=16, blurEdge=12)`.
- `SplitSpin(card)`: two masked halves with rotation ±8°, translate ±40%, motion blur 6 samples.
- `Pinwheel(blades=8)`: SVG with an animated rotation and a checkerboard centre, composited as a luma matte.
- `CurvedLetterbox(amount=0.15)`: barrel distortion shader + black bars.
- `HudOverlay(items[])`: SVG rectangles, dashed arcs, tiny monospace x/y readouts that tick.
- `CountUp(from, to, dur)`: large bold, the digits typed with commas.
- `BlockReveal(text)`: white block rectangles per word replaced by the word.
- `GradePreset(name)`: a LUT per mood (money sepia, danger red-orange, tech teal-yellow, AI green).

Timing recipe: place a new asset on every phrase boundary (≈ every 0.6–1.5 s), fire a whoosh on card/pinwheel/letterbox moves and a pop on every pull-quote, keep the music about 7 LU under the voice, and include two deliberate silences before the pivot lines.

## 12. What to take for real-estate edits

- A **"case file" story** with dates and numbers on screen (RERA dates, possession delays, price per sq ft) using the calendar-flip and count-up components.
- **HUD overlays** on a map or site photo: pin, x/y tags, dotted path to the landmark.
- **Literal metaphor per phrase**: drone shot for "landscape", crowd for "ownership", tower for "highest quality".
- **Letterbox label cards** for chapter titles.
- **A "comment WORD" CTA** with a PDF icon (checklist or builder scorecard).

## 13. Limits and uncertainties

- This is **16:9**. To reuse in 9:16, re-lay out: captions at ≈ 55–60% height, plates cropped to subject, curved letterbox replaced by top/bottom bars.
- The footage is licensed or third-party (movies, interviews, keynotes); the style is the reference, the footage is not reusable.
- BPM and key are estimated; the beat grid is not confirmed to drive cuts.
- Fonts are visual guesses.
- Voice origin (TTS vs recording) is unverified.
