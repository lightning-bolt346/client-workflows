# Reference 01: Varun Mayya, "Hyderabad's cancer vaccine" (DfMh1rxBbG8)

Source: https://www.instagram.com/reel/DfMh1rxBbG8/ · @thevarunmayya · posted 2026-11-01 · 10.3k likes
Local files: `references/DfMh1rxBbG8/` (`video.mp4`, `frames_5fps/` 290 frames, `sheets/` 15 contact sheets, `transcript/`, `rea/` tool breakdown, `crops/` type crops)
How this was studied: every frame at 5 fps (f_0001 = 0.0 s, so frame n = (n-1)/5 s) read from timestamped contact sheets, plus ffprobe, PySceneDetect, ebur128, stem separation and a local Whisper transcript. Facts I saw are written plainly. Anything inferred is marked **(inferred)**.

---

## 1. Spec

| | |
|---|---|
| Format | 1080×1920, 9:16, H.264/VP9 on IG, 29.97 fps |
| Length | 58.1 s |
| Cuts | 31 hard cuts by the content detector, 39 shots by the tool's finer split. Average shot ≈ 1.5 s |
| Words | ≈ 185 words → ≈ 190 wpm, very fast delivery |
| Loudness | -14.1 LUFS integrated, true peak -0.5 dBFS, LRA 4.7 LU (loud, compressed, ready for IG) |
| Voice | Varun's own voice-over. The host is on camera speaking in sync at 4.4–5.7 s, 42.2–43.7 s and 55.4–58.1 s. The tool's "TTS" flag is a weak heuristic and I discount it |
| Music | Almost none. The separated music stem is -35.8 LUFS against -14.2 for the voice. Treat it as a bed barely there or separation leakage |
| Topic | PopVax's RNA Foundry (Hyderabad) makes personalised cancer vaccines in 8 to 10 weeks. It ends with the catch (experimental, $300k) and an optimistic close |

## 2. One-line verdict

An explainer built like a magazine: **every second changes the picture, none of it is the host's face for long**. The host's voice runs continuously while a stack of different visual "containers" (tweet card, split screens, inset cards, website screenshots, 2D animation, stock b-roll) carry each sentence. The hook is a 1.4 s split-screen that already states the whole claim.

## 3. Structure (story beats)

| Time | Beat | What the viewer gets |
|---|---|---|
| 0.0–1.4 | **Hook** | Split screen: top = founder's tweet card + animated title "HYDERABAD'S CANCER VACCINE"; bottom = Varun mid-gesture. Claim, proof and face in one frame |
| 1.4–4.4 | Visual proof | Real lab footage → macro pipette → inset card "PERSONALISED CANCER VACCINES" with a vial |
| 4.4–5.7 | **Face moment** | Varun close-up, hands in namaste: "all they need is 2 months!" (the only emotional face beat early) |
| 5.8–7.0 | Credibility | 3-panel stack of company footage with credit "PopVax's RNA Foundry, Hyderabad, 2026" |
| 7.0–12.1 | How it starts | Dimmed biopsy footage + serif title "Genetic data / from your tumour", then protein-model monitor inset, then vial macro |
| 12.1–22.1 | How it works | 2D animated explainer (mRNA, lipid nanoparticle) shown in an inset that zooms to full-bleed |
| 22.2–25.0 | **Speed claim** | Grey card, strobing 6-image montage, then "8 to 10 Weeks" over macro lab footage |
| 25.2–28.4 | Flexibility | Vial + syringe b-roll, lab wide: "if you already have a vaccine sequence… they can work with that" |
| 28.4–38.1 | **The catch (pivot)** | Cut to founder talking head, handheld rack, COVID vial macro, RNA Foundry site with highlight wipe: "only vaccine in human trials is an experimental COVID vaccine… 100+ cancer vaccines" |
| 38.2–43.8 | Regulation | Cleanroom hood, injection b-roll, host close-up: "needs regulatory approval… clinical trial or compassionate use" |
| 43.8–46.4 | **Price** | Website screenshot, highlight wipe on "$300,000 (USD)" |
| 46.4–47.8 | Turn to hope | Robotic-hand b-roll: "Still, it's nothing but encouraging." |
| 47.8–51.7 | **Emotional peak** | 4-panel stack of hospital/cancer stock: "Cancer remains an enormous challenge for us" |
| 51.8–55.2 | Mission | Founder talking head + pipette macro: "seeing startups and scientists design and manufacture personalised vaccines" |
| 55.4–58.1 | **Close** | Varun to camera: "especially here in India, is exactly the progress we need." Hard stop, no CTA, no logo |

Storytelling logic: claim → how it works → the speed claim → the honest catch → price → emotional stakes → national-pride close. The catch arrives at 28 s, and the "$300,000" at 44 s lands as a reality check right before the emotional peak. The honest caveats are what make it credible.

## 4. Frame log at 5 fps

(frame = f_NNNN, time in s; "cap" = subtitle chunk in the black box)

| Frames | Time | On screen | Cap / text | Notes |
|---|---|---|---|---|
| 1–7 | 0.0–1.2 | Vertical split: TOP X post card (Soham Sankaran, "Launching RNAFoundry.com – we manufacture personalized cancer vaccines.") with the animated cell illustration under it, BOTTOM Varun gesturing, blue-teal interior | Title builds in the top half: serif small caps "HYDERABAD'S", then "CANCER", then huge heavy sans "VACCINE" (frames 2–4 = 0.2–0.6 s). VACCINE starts grey and snaps to white | Illustration inside the tweet drifts (slow push). Host does not cut |
| 8–11 | 1.4–2.0 | Full-frame lab wide: two women pipetting, purple nitrile gloves | none | Hard cut. Handheld, slight push |
| 12–14 | 2.2–2.6 | Macro: pipette over yellow tube rack, purple glove | none | Cut on action; shallow focus |
| 15 | 2.8 | Nearly black frame with a thin white-outlined rectangle and a glove at its bottom edge | none | The inset card drawing in (transition frame) |
| 16–21 | 3.0–4.2 | Black card, thin white rectangle containing a gloved hand holding a vial; vial label goes from blurred to readable | "PERSONALISED CANCER" serif small caps above "VACCINES" bold sans, slide-in | Whole card is a still-style layout with the clip inside the box. Ding SFX on the pop (3.0 s) |
| 22–27 | 4.4–5.6 | Varun medium close-up, namaste, lighter blurred background | cap "all they need" → "is 2 months!" | First time the host fills the frame. Caption box sits at about 73% height |
| 28 | 5.8 | Black top, two stacked clips begin | "PopVax's RNA" | 3-panel stack builds from top (cleanroom, two people at a laptop, cleanroom wide) |
| 29–34 | 6.0–6.8 | 3-panel stack, all moving | cap "PopVax's RNA" → "Foundry"; credit "PopVax's RNA Foundry, Hyderabad, 2026" bottom-left of panel 3 | Credits the b-roll source on screen |
| 35–40 | 7.0–7.8 | Full-bleed dimmed (≈45% black overlay) footage: gloved hand with blood tube on an arm | none | Overlay makes the text readable |
| 41–46 | 8.0–9.0 | Same, text builds | serif title "Genetic" → "Genetic data", then italic "from your tumour" fades up under it | Title: tight-tracked high-contrast serif, white. Subtitle italic, very wide letter-spacing |
| 47–56 | 9.2–10.8 | Black frame; centered rounded-corner monitor inset with a protein ribbon model (green, blue, magenta). Faint blurred copy of the model glows behind | cap "and uses its" → "AI pipeline" → "to design" | Inset card + blurred duplicate behind = fill the 9:16 without cropping a 4:3 source |
| 57 | 11.0 | Same, inset slightly higher | "to design" | |
| 58–61 | 11.2–11.8 | Full-bleed vial macro, rack focus from blur to sharp; label readable | "a possible" → "vaccine." | Ding on "vaccine." (≈11.1 s) |
| 62 | 12.0 | Vial, sharp | "Once done, it" | |
| 63–68 | 12.2–13.4 | 2D animation inset (orange/red bg, teal vessel), dark surround | "Once done, it" → "makes the mRNA," | Small rounded card floating on near-black |
| 69–76 | 13.0–14.6 | Same, camera pushes down into a cell, yellow "mRNA" callout chip | "which carries" → "the vaccine's" | Label chip appears at ≈13.0 s |
| 77–80 | 14.8–15.6 | Pull-out through the vessel | "instructions," → "packs that" | |
| 81 | 15.8 | **Inset expands to full-bleed**, lipid nanoparticles | "packs that" | Scale-up-to-fill transition. Caption box now sits over the animation |
| 82–99 | 16.0–19.6 | Full-bleed animation: green-armoured blue nanoparticles in a teal cell; a pointer line tracks one particle | "into tiny / fat particles / that help it / enter cells, / fills it into / vials, and runs" | Motion blur on pans; ding at 16.8 s |
| 100–109 | 19.8–21.4 | Cell membrane budding, zoom-out to red tissue, then teal | "quality checks / before shipping / it out." | Speed-ramped zoom-outs |
| 110–116 | 21.6–22.0 | Red/teal boundary with antibody-like spikes, particles drift | "What's crazy" | |
| 117 | 22.2 | **Hard cut to a light-grey (#ececec) card** with one framed image (blue 4 px outline) | "is that" | Whoosh at 22.5 s |
| 118–123 | 22.4–23.4 | Grey card; serif title builds "This" → "This Entire" → "This Entire Process"; the framed image swaps every 0.2 s: cleanroom, lab team, yellow rack, vial, laptop pair, tube rack | title | Strobe montage at 5 images/s. Image box is outlined in electric blue |
| 124–125 | 23.6–23.8 | The last image (tube rack) **expands to full-bleed**; gloved hand picks a tube, shallow depth of field, teal-yellow background | none | Zoom-to-fill again |
| 126–131 | 24.0–25.0 | Macro rack footage | serif "8" → "8 to" → "8 to 10" → "8 to 10 Weeks" word by word at top, white | Whoosh at 24.2 s. This is the numeric payoff, so it is the only large-text line in the middle section |
| 132–137 | 25.2–26.2 | White-glove hand holding a Pfizer-style vial, syringe needle moving in | "Plus, if you / already have / a vaccine / sequence" | Cooler, cleaner look; very slow push |
| 138–139 | 27.0–27.2 | Same | "designed," | |
| 140–146 | 27.4–28.2 | Lab wide (same clip as 1.4 s) | "they can work / with that too." | Reused clip, intentionally |
| 147–152 | 28.4–29.8 | **Founder talking head** (bearded, blue shirt, sea and clouds behind), handheld selfie look | "But here's / the catch. / So far, the" | Different speaker, UGC feel: signals "real person, caveat" |
| 153–161 | 30.0–31.8 | Handheld lab macro: hands moving a blue freezer box | "only vaccine / they've taken / into human / trials is an" | Motion-blurred, raw, jittery; reads as authentic |
| 162–169 | 32.2–34.0 | Static macro of a COVID-19 vaccine vial (handwritten "9:24"), slow push | "experimental / COVID vaccine." | Clean, calm, still after jitter |
| 170–190 | 34.2–38.0 | **RNA Foundry site screenshot** (light cream background, big serif "RNA Foundry", paragraph copy) | "And even / though they say / they can make / more than 100 / personalized / cancer vaccines / over the next / year, these" | A black highlight bar wipes left to right over the sentence "capacity to make 100+ personalized cancer vaccines over the next 12 months." in time with the voice. Pop at 34.9 s |
| 191–195 | 38.2–39.8 | Cleanroom bio-hood b-roll, person in blue gown | "are still / experimental. / So giving" | |
| 196–201 | 40.0–42.0 | Gloved injection into an upper arm (cool teal-grey grade) | "patient needs / regulatory / approval, like / a clinical" | Calm, slow shot under dense legal wording |
| 202–209 | 42.2–43.6 | Varun close-up, namaste gesture | "trial or / compassionate / use." | Face returns for "compassionate use" |
| 210–222 | 43.8–46.2 | RNA Foundry site, second paragraph, fade-in plus slow upward drift | "Plus, each / project / costs about / three hundred / thousand / dollars" | Highlight bar wipes across "projects to cost around $300,000 (USD)". The price is the thing highlighted |
| 223–229 | 46.4–47.6 | Robotic hand / exoskeleton b-roll, black gloves, then an articulated hand holding a pink bottle | "Still, it's / nothing but / encouraging." | Tonal turn to hope with a futuristic image |
| 230 | 47.8 | White/black block frame (1 frame) | "Cancer remains" | White flash hit into the stack |
| 231–249 | 48.0–51.7 | **4-row stack** of cancer stock: sick child in bed, woman comforting a bald man, older man in bed, bald patient with a mask | "Cancer remains / an enormous / challenge for / us and while / there might still / be a long / way to go," | Each row has its own slow motion. Caption stays in the same screen position, over the third row |
| 251–256 | 51.8–53.0 | Founder talking head #2 (bamboo behind), close | "seeing startups / and scientists" | |
| 257–265 | 53.2–53.8 | Same | "design and / manufacture" | |
| 266–276 | 54.0–55.2 | Yellow rack + pipette macro (reuse of 2.2 s clip) | "manufacture / personalised / vaccines," | Callback to the opening macro |
| 277–290 | 55.4–58.1 | Varun close-up, namaste then open hands, smiling | "especially / here in India, / is exactly / the progress / we need." | Ding at 57.0 s. Ends on the last word, no outro frame |

## 5. Visual system

### Containers (the main trick)

The video never shows the host's face for more than ~1.5 s except in the three namaste beats. Instead, each idea gets a **container** that is changed every 1 to 4 s:

1. **Split-screen stacks:** 2-up (0–1.4 s), 3-up (5.8–7.0 s), 4-up (48–51.7 s). Panels are horizontal bands of equal height. Each band is a separate clip with its own motion.
2. **Inset card on black:** a clip inside a rounded rectangle (or a thin white outline) with a blurred copy behind it. Used for 3.0–4.2 s, 9.2–11 s and 12.2–15.6 s. It makes 4:3 or 16:9 footage sit properly in 9:16.
3. **Inset → full-bleed zoom:** 15.6→15.8 s and 23.4→23.8 s. The card scales up until it fills the frame, which acts as a built-in transition.
4. **Light-grey card with a blue-outlined image strobe:** 22.2–23.4 s. Used once, so it reads as a "moment".
5. **Website screenshot with highlight wipes:** 34.2–38 s and 43.8–46.2 s. A black bar sweeps behind the exact words being said.
6. **Dimmed full-bleed with a serif title:** 7–9 s. About 45% black overlay behind the text.

### Layers per frame (typical)
`[b-roll or card] + [caption box @ ≈73% height] + [occasional serif title, top third] + [source credit, bottom-left]`

### Colour
- Host: cool teal/blue blurred interior, warm skin, white hoodie with a red cloud logo (strong pop against teal).
- Animation: orange-red (#f0522d-ish) vs teal (#0f8f7d-ish), a complementary pair; high saturation, flat vector.
- Lab footage: cool, clinical white and blue with purple nitrile gloves as the recurring accent.
- Medical stock (injection, hospital): desaturated blue-teal grade, intentionally cooler and darker for the emotional section.
- Text cards: off-white cream (#fffef6-ish) site screenshot, light-grey (#ececec) card, black card. Neutral grounds make the media pop.

## 6. Typography (observed)

| Use | Look | Notes |
|---|---|---|
| Hero titles ("Genetic data", "This Entire Process", "8 to 10 Weeks", "HYDERABAD'S CANCER") | High-contrast serif, tight negative tracking, white or black | Closest free fonts I would test: **Instrument Serif**, Playfair Display or Bodoni Moda (not confirmed) |
| Hero emphasis ("VACCINE", "VACCINES") | Very heavy sans, all caps, big | Candidates: Archivo Black, Inter Black, Neue Haas Display Black. Starts grey, snaps to white |
| Sub-title italic ("from your tumour") | Italic serif, very wide letter-spacing, smaller | Candidate: Instrument Serif Italic / Cormorant Italic |
| Captions | Squarish rounded grotesque, white, ~58–66 px at 1080 wide, in a **solid black rounded-rectangle box** with ~8–12 px padding | Candidates: Space Grotesk Medium, Chakra Petch, Sometype Mono (not confirmed) |
| Source credit | Tiny sans, left-aligned, ~28 px | "PopVax's RNA Foundry, Hyderabad, 2026" |

Mix rule: **serif for the idea, bold sans for the single word that carries it, small grotesque for narration.**

## 7. Captions

- Chunks of 1–3 words, about 0.25–0.8 s each (≈ 2.5 chunks per second at peak).
- Position: horizontally centred, vertically at ≈73% of the frame height; this does not move when the background changes, so the eye never has to travel. It sits above the bottom UI zone (about the lower 24% is covered by Reels UI) and below the face.
- Style: white text on a black rounded box (not outline). Appears and disappears with a hard cut, no animation.
- Word timing follows the voice exactly; the chunk changes on the stress of the phrase, not at arbitrary frame counts.

## 8. Motion and transitions

- **Cuts:** 95%+ hard cuts, usually on action, on a gesture, or on a clause break in the voice.
- **Cut rhythm:** typically 1.0–2.5 s, with a burst of 5 fps images (strobe) at 22.4–23.4 s, and a longer 4–5 s hold for the animation and the website screenshots.
- **Push-ins:** nearly every static b-roll has a slow 3–6% scale push.
- **Zoom-to-fill:** the inset grows to full-bleed (two times).
- **Flash/blackout:** one black frame at 2.8 s, one white block frame at 47.8 s.
- **Highlight wipe:** a black bar sweeps behind text in sync with speech (two times). This is the signature "reading along" effect.
- **Fade-in:** the second website screenshot fades up from grey and drifts upward at 44.0–44.8 s.
- **Rack focus:** the vial at 11.2 s sharpens from blur.
- **Text builds:** titles appear word by word, 0.2 s apart, so they feel typed on.

## 9. B-roll sourcing (the real production work)

| Source | Where | Notes |
|---|---|---|
| Founder's X post | 0.0–1.4 | Screenshot of the announcement, with its own animated illustration |
| Company footage (PopVax) | lab wides, macros, vial | Credited on screen. Reused 3 times (1.4, 2.2, 27.4, 54.0) |
| Stock medical footage | injections, hospital stack, robotic hands | Typical stock-site look (clean, graded, vertical crops) |
| Founder talking-head clips | 28.4 and 51.8 | UGC footage from an interview or his own phone |
| Website screenshots | 34.2 and 43.8 | Real quotes, captured to illustrate the claim |
| 2D vector animation | 12.2–22.0 | From the company's explainer (looks hand-animated, not template) |

Re-using the same clip two or three times (the yellow-rack macro, the lab wide) makes the limited footage feel intentional.

## 10. Sound

- **Voice:** continuous, compressed, ≈ -14 LUFS. No breaths cut, no gaps: the edit is built to the voice-over, and all cuts land inside the voice rhythm.
- **Music:** effectively absent (≈ -36 LUFS stem, about 22 LU below the voice). Do not copy "a music bed" from this one; copy "none".
- **SFX (tool-detected, low confidence, but they line up with the visuals I saw):**
  - ding/tick: 1.4, 2.1, 2.9, 10.0, 11.1, 23.6, 32.1, 34.1, 36.4, 39.6, 41.9 s (title pops, label pops)
  - ding: 14.0, 16.8, 20.7, 57.0 s
  - whoosh: 22.5 s (grey card), 24.2 s ("8 to 10 Weeks")
  - pop: 34.9 s (website), 49.0 s (4-up stack)
- Loudness strategy: the whole mix is brought up to -14 LUFS with peaks at -0.5 dBFS (very close to the ceiling).

## 11. Why it holds attention (analysis)

1. **A new visual every 1–2 s** and a new container type every 5–10 s, so the brain never habituates.
2. **The hook shows the claim, the proof (X post) and the person at once**, so it works with sound off.
3. **The voice never stops and never slows.** About 190 wpm, so the viewer has to keep up.
4. **Specific numbers get a visual moment:** "2 months" (face), "8 to 10 weeks" (big serif), "100+" and "$300,000" (highlight wipe). Everything else is small.
5. **Honest caveats at the mid-point** (experimental, regulatory approval, price) build trust before the emotional ask.
6. **The cancer-stock stack lands right after "Still, it's nothing but encouraging"**, which is the emotional peak, then the close names the audience ("here in India").
7. **Pattern interrupts:** the grey strobe card, the 4-up stack and the founder's handheld selfie each break the rhythm once.
8. **Sub-24% bottom zone is respected:** captions stay at ≈73% height.

## 12. How to rebuild this style (OpenFilm / HyperFrames / Remotion)

Build a small library of reusable **container components**:

- `SplitStack(n, clips[])`: n equal horizontal bands, each with its own push (scale 1→1.05 over the clip).
- `InsetCard(clip, bg)`: rounded rect 78–86% frame width, centred, with a blurred, scaled copy of the same clip as the backdrop. `expand(t0,t1)` scales to full bleed (ease-in-out, 0.2 s).
- `GreyStrobeCard(images[], step=0.2s)`: #ececec background, 4 px blue outline box, serif title builds word by word, final image expands to full bleed.
- `ScreenshotHighlight(src, ranges[])`: cream screenshot with a black bar animated by `scaleX` from 0 to 1 over the spoken span, text turned white inside the bar.
- `Title({serif, boldWord, italic})`: serif phrase, then a heavy sans word, then an italic sub-line with +0.2em tracking.
- `Caption(chunks[], y=0.73)`: black rounded-box, white text, chunk times taken from word-level timestamps (`transcript/audio16k.words.json`).

Timing recipe: place cuts on word starts or clause breaks (±1 frame), keep titles for 1.0–1.4 s, use a 0.2 s step for strobes, and add a ding on each text pop and a whoosh into each new container type.

## 13. What to take for the TRON / real-estate edits

- Use the **split-screen hook**: one half proof (a tweet, a RERA record, a news card), one half the presenter.
- Use **highlight wipes** on a real document (RERA page, builder brochure line, an official notice) while the claim is spoken.
- Show the **number on its own moment** (a serif title or a highlight), not in a list.
- Put a **credit line** on the b-roll source; it makes borrowed footage feel like a source, not stock.
- Keep captions at ≈73% height in a black box so they survive any background.

## 14. Uncertainties

- Exact fonts are visual guesses; verify by rendering the candidates side by side.
- Voice is probably the host's real recording; I could not verify by listening.
- SFX timings come from signal detection and match the visual pops, but their exact sound design is unconfirmed.
- Music may exist at a very low level that separation cannot isolate.
