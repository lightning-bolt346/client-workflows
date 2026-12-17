# Reference 07: "AE plugin that breaks a flat design into layers" (Dgcvyegoy5j)

Source: https://www.instagram.com/reel/Dgcvyegoy5j/ · creator unknown (video-editing-tools series, "part 3") · comment-keyword funnel ("plugin")
Local study files (scratch, may be cleared): 161 frames at 3 fps (`f_0001` = 0.0 s, n → (n-1)/3 s), 9 timestamped contact sheets, Whisper transcript, ffmpeg loudness and scene cuts.
How this was studied: every 3 fps frame read through the timestamped sheets, ffprobe, ffmpeg scene detection (>0.25), ebur128, a local Whisper transcript. Plain statements are things seen or measured. **(inferred)** marks guesses. I cannot hear audio, so SFX and music are inferred from picture events, loudness numbers and onset timing, never from listening. Confirm by ear before copying.

---

## 1. Spec

| | |
|---|---|
| Format | 1080×1920, 9:16, 30 fps, 53.77 s |
| Cuts | ≈ 12 major cuts (ffmpeg), plus many cuts inside the split-screen zone where the screen recording changes |
| Words | ≈ 150 spoken, ≈ 175 wpm, almost no dead air |
| Loudness | −14.5 LUFS integrated, LRA 2.3 LU (very even: heavy compression/limiting), measured true peak +2.0 dBTP (lossy decode, so it clips a bit on playback) |
| Voice | The creator, on camera, in a dark room, small black mic-prop in the hand. Real voice, not TTS |
| Music | A continuous low bed under the voice **(inferred)**. Tempo detection was unreliable (125 / 147 BPM guesses), so treat it as an un-sync'd bed |
| Topic | A free After Effects plugin that "breaks everything" in a flat design into separate animatable layers. Comment-to-get-link funnel |

## 2. One-line verdict

A **screen-recording tutorial dressed as a reel**: a 1-second talking hook, a 4-second "wow" proof clip, then one long **split-screen** (app on top, face on a rounded inset below) kept alive by a **tiny word-by-word caption** plus **one giant red keyword per sentence**, with **cream and red type cards** as chapter breaks. The palette is only: near-black, cream (#f2eee8-ish), signal red (#b3000f-ish).

## 3. Structure (what happens each second)

| Time | What is on screen | Words | Why it works |
|---|---|---|---|
| 0.0–1.0 | A-roll, dark room, face centred, lamp glow. Tiny white caption "imagine", then **giant red "taking"** blooms in (blurred, scales up, ~0.3 s) | "Imagine taking a flat design…" | Face + one huge word in the first 0.7 s. Red word is the only colour on a black frame |
| 1.0–5.2 | Cut to a **website hero (cream page, "Win the Advertising War")** floating centred on white, with a **"LAYERS 06 → 12 → 28"** counter under it. Orange outline boxes draw around each element as the counter rises. Then dissolves into the **After Effects UI** (dark, timeline filling with bars) | "…turning every single layer into its own animated layers." | This is the hook's proof: the viewer sees the promise (one image → dozens of layers) in 4 s before any explanation |
| 5.3–6.9 | Back to A-roll, slightly defocused as it re-enters. Caption "This", **red "plugin"** | "This plugin does exactly that." | Name the thing right after the wow |
| 7.0–10.5 | **Cream type card.** Tiny black word (“This”, “This is”) then giant red italic **"part 3"**, then **"find"**, **"best"** with a black pill **dock strip of app icons** sliding across the middle | "This is part 3 of my series where I find the best tools…" | Series branding in kinetic type. Words swap on the beat of speech, never static |
| 10.5–11.0 | **Full red card** white italic **"editing"** (video / editing) | "…video editing." | One-frame colour slam = chapter break |
| 11.0–14.3 | **Split-screen starts.** Top ≈ 45%: Pinterest grid (screen rec). Bottom: A-roll inside a dark rounded rectangle. Tiny caption sits above the face: "to / Pinterest, / find / design / you" | "First, head over to Pinterest…" | Speaker stays visible (trust) while the screen carries the information |
| 14.3–18.0 | Top: After Effects empty project → import dialog → plugin panel appears. Caption words follow the voice ("download / it / and / import / it / After Effects / drag / it / into / this / plugin") | "…download it and then import it into After Effects. Now drag it into this plugin." | Each spoken verb is matched to a cursor action on screen |
| 18.0–20.0 | **Full-screen A-roll, punch-in** (face scaled ≈ 115%). Giant red "plugin", small "comment the word… and I'll send it over to you" | "Comment the word plugin and I'll send it over to you." | The CTA is placed at 18 s, mid-video, as a separate beat with full face and red keyword |
| 20.0–34.7 | Split-screen again: plugin panel zoomed, "Design Breakdown" panel, screenshot loads, orange **"Break Everything"** button clicked at ≈ 23 s, timeline fills with coloured layer bars at 24 s, canvas shows the page, then layers flying apart in 3D at 27 s. Then File dialog (drag another design), import, new design "Let's connect" | "Now look how it automatically breaks everything apart… ready for you to animate…" | The money shot (layers exploding) lands ≈ 27 s, the exact word "layer" |
| 34.7–43.8 | Pop-in animation preset applied: canvas blanks to white at 38.3, then the images pop in one by one at 39.0–39.7. Timeline bars full | "There's also a pop-in animation that automatically animates everything…" | Second "wow" so the middle does not sag |
| 43.8–46.0 | A-roll full frame again, slow push. Caption "It's such a", red **"helpful"**, small "too which you can use" | "It's such a helpful tool…" | Emotional gloss, a breather |
| 46.0–48.0 | **Red card with giant translucent "ANIMATE"** and a small white label box that swaps text: "UI design" → "graphics," | "…to animate UI design graphics…" | Type-as-B-roll for abstract words. Label chip changes with each word |
| 48.0–50.7 | A-roll, close, quick zoom-in with blur at entry. Caption "without having to", red **"recreate"**, "everything from scratch." | "…without having to recreate everything from scratch." | Payoff sentence. Closer crop = intensity |
| 50.7–52.0 | **Cream card**: tiny "so if you", giant red **"want"**, tiny "to try it out." | "So if you want to try it out…" | Re-uses the part-3 card style |
| 52.0–52.8 | **Red card** white **"plugin"** with tiny "comment the word" | "…comment the word plugin…" | CTA on the brand colour |
| 52.8–53.7 | A-roll, tiny caption "and I'll send you" then hard stop | "…and I'll send you the link." | Cuts off on the last syllable; no outro card, so the loop is clean |

## 4. The reusable systems

### 4.1 Caption system (the signature)
- **Two-tier captions**: (a) a **tiny** white italic sans line (≈ 18–22 px high on a 1080 canvas, Helvetica-Neue-Light-italic feel) that follows each spoken word, and (b) **one giant red condensed italic keyword per sentence** (≈ 180–260 px; "taking", "plugin", "helpful", "recreate", "want", "part 3", "best", "find"). The giant word is the sentence's noun/verb, never filler.
- Keyword entry: **blur-in + scale 80→100% + slight rotation (≈ −3°)** over ≈ 0.2–0.3 s; exit by hard cut with the next word. On A-roll the giant word is **in front of the chest, behind nothing**, never over the eyes (it sits at y ≈ 55–70%).
- On split-screen the caption drops to the tiny tier only, positioned just above the face inset. The big word is reserved for full-frame A-roll and type cards.

### 4.2 Type cards (cream and red)
- Cream ground (#f2eee8-ish) with black micro-text + red giant word; the **mirror** is a flat red ground (#b3000f-ish) with white text. Alternating cream/red makes the chapter breaks feel like a poster series.
- Words cycle every ≈ 0.25–0.4 s (matching speech), using blur + upward drift. The black dock-strip of app icons is a sliding "ticker" that anchors the words "best tools".

### 4.3 Split-screen layout (9:16)
- Top ≈ 45% is a **cropped screen recording** (full-bleed to the edges), bottom ≈ 55% is black with the A-roll in a **rounded-corner inset** (≈ 82% of the width, 12–16 px radius, thin dark border). The face is cropped to head + hands, lamp-lit.
- The screen recording is **zoomed in on the active panel** (not the whole desktop), so UI text is readable on a phone. Zoom moves are cut-based, not smooth.

### 4.4 Colour and light
- A-roll: low-key, warm (≈ 3200 K) practical lamp from camera-left, background falls off to black, a small violet/teal RGB glow at left (PC). Crushed blacks, slight vignette, grade lifted only on skin.
- Brand red is used for **one thing at a time**: keyword, card, or button. Orange (#e8502a-ish) only exists inside the plugin's own UI.

## 5. Sound (inferred, not heard)

| Cue | Time | What it probably is |
|---|---|---|
| Opening accent | 0.0–0.1 s | Voice starts on frame 1 (no breath), onset right on the first frame |
| Swell/whoosh | ≈ 2.7 s | Strong accent measured (+38 dB over the bed) exactly as the website floats in, a riser/whoosh into the proof clip **(inferred)** |
| Swell | ≈ 6.3 s | Accent on the "plugin" re-entry **(inferred)** |
| Swell | ≈ 19.2 s | Accent on the A-roll punch-in CTA **(inferred)** |
| Music | whole reel | Bed that stays ≈ 15–17 LU under the voice; sections shift character at 7.5 s, 34.7 s, 43.8 s, which coincide with the cream card, the pop-in demo and the "helpful" beat. The tagger guessed "funk / house / future bass" but tags are weak evidence |
| Mix | | −14.5 LUFS, LRA 2.3: compressed to feel loud. 95% of cuts have a sound onset within 100 ms (voice and music often land on the cut) |

For TRON: use the same structure with **low cinematic hits** (see the SFX palette in the kit), not pops. The picture events that deserve a hit: proof clip entry (1.0 s), card changes (7.0, 10.5, 46.0, 50.7, 52.0), the "Break Everything" click (23 s).

## 6. What to copy for a TRON reel

1. **Hook formula**: 1 s face + 1 giant keyword → 4 s visual proof of the end result → then the explanation. Never start with the explanation.
2. **Chapter breaks as colour cards**: cream card + red card (use TRON brand colours) with one oversized word. These reset attention every 8–12 s.
3. **Split-screen for any screen tutorial**: speaker inset below, zoomed screen above, tiny captions. Keeps trust + information.
4. **One keyword per sentence in the big tier**, rest tiny. Max ~25% of words ever get the big treatment.
5. **CTA twice**: mid-video (18 s, full-frame face, big keyword) and at the end (red card). Keyword funnel ("comment plugin").
6. Cut on the last syllable. No outro.

## 7. Rebuild notes (code-first)
- Remotion/HyperFrames: `Series` of `A-roll` (OffthreadVideo), `ScreenSplit` (top: video with `objectFit: cover` + scale/translate to the active panel; bottom: rounded inset), `TypeCard` (two palettes), `Keyword` (spring scale 0.8→1, blur 8→0 px, rotate −3°→0, 8-frame in).
- Layer-counter proof clip: render a static hero image, then draw orange 2 px outlines per element with a counter (“LAYERS 06/12/28”) increasing every ~6 frames.
- Font look: condensed italic display for the keyword (e.g. a Condensed Light Italic grotesque), light italic sans for tiny captions. Not Inter.
