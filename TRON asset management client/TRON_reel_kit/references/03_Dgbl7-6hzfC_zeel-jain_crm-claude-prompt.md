# Reference 03: Zeel Jain (KnowAI), "Your CRM is free revenue" (Dgbl7-6hzfC)

Source: https://www.instagram.com/reel/Dgbl7-6hzfC/ · @zeeeljain · posted 2026-12-02 · 214 likes, 73 comments (comment-to-DM funnel)
Local files: `references/Dgbl7-6hzfC/` (`video.mp4`, `frames_5fps/` 315 frames, `sheets/` 16 contact sheets, `transcript/`, `rea/` tool breakdown)
How this was studied: every frame at 5 fps (f_0001 = 0.0 s, frame n = (n-1)/5 s) read from timestamped contact sheets, plus ffprobe, PySceneDetect, ebur128, stem separation and a local Whisper transcript. Facts I saw are plain. Inferences are marked **(inferred)**.

---

## 1. Spec

| | |
|---|---|
| Format | 1080×1920, 9:16, 50 fps source (IG re-encode) |
| Length | 63.0 s |
| Cuts | 27 detected (content detector). Average shot ≈ 2.3 s, but the talking head is cut with punch-ins that do not register as cuts |
| Words | 223 words → ≈ 213 wpm |
| Loudness | -14.4 LUFS integrated, LRA 4.7 LU, peak 0.0 dBFS |
| Voice | Zeel's own voice: she is visibly speaking on camera in sync (the tool's "TTS" flag is wrong for this reel) |
| Music | Present, about -24.6 LUFS (≈ 10 LU under the voice). Tool: 150 BPM, F major. **Only 27% of cuts land on the beat (chance is 26%)**, so the edit follows the voice, not the music |
| SFX | 24 hits, 16 distinct sounds (whooshes, pops, dings, clicks) |
| Funnel | Comment "CLAUDE" → prompt sent by DM |

## 2. One-line verdict

A **talking-head reel that never lets the talking head sit still**: the same single-camera, single-room clip is chopped with punch-ins, then every concept is turned into a different graphic language (design-tool photo frames, a grid of squares, retro desktop icons, a comic panel, a cube-network diagram, a stack of chat screens, a calendar). The graphics are simple and flat, but they change every 3 to 6 seconds, which is what makes a 63-second talk feel produced.

## 3. Structure

| Time | Beat | What the viewer sees |
|---|---|---|
| 0.0–3.8 | **Hook** | "You're literally sitting on free revenue and you're ignoring it." Word-by-word caption, big bold on "sitting" and "revenue", **"ignoring" turns red with a glow**, falling dollar-bill icons on a dark vignette; she appears from a ghost double-exposure (0.0 s) |
| 3.8–5.4 | Promise | "Let me explain." Punch-in, negative-flash at 3.4 s, then the lower-third "KnowAI / Zeel Jain / Founder" with a white rim-glow pulse around her |
| 5.6–7.8 | Credibility | White card with a design-tool selection frame (black corner handles), her photos flip every 0.2 s: "with a decade [of] experience", then a full-bleed red-blazer portrait: "running a business" |
| 8.0–10.0 | Problem set-up | Talking head, orange gradient wipe, "and I keep seeing founders…" |
| 10.0–13.2 | **Problem visualised** | White page, rows of black squares fill a grid while "with … hundreds of leads going to waste" is typed as a blue text-selection bar → black screen with retro icons and a giant "CRM" |
| 13.4–16.2 | Promise of a fix | "Watch closely because I'll also give you a simple fix for this." |
| 16.4–22.2 | **Scenario** | Purple flat illustration in diagonal comic panels: customer asks "Can you share a quotation?", agent call, proposal on a laptop; keyword grows each time: "customers", "call", "proposal", "never" |
| 22.4–32.0 | The turn | "But here's the thing, these were **not cold leads**" (red highlight box), "they trusted you enough…", "nobody went back to find out why they didn't buy or they ghosted." |
| 32.6–35.2 | **Solution** | Circular blue pixel reveal → purple hexagon core surrounded by dark cubes ("People"): "now you can build a system with Claude…" |
| 34.4–36.4 | Proof object | "Prompt:" with a block of tiny text above her head |
| 36.6–40.9 | System behaviour | Stack of dark chat screens (WhatsApp-style with "Proposal.pdf") fanning on white: "every one of those old conversations", then a vertical word stack: "why each person said no," |
| 41.0–44.4 | Output | "…and tells your team who's worth following up with and what to say." |
| 44.4–48.9 | **Use case** | Two raised hands holding a yellow laptop "THE NEW LAUNCH IS ON THE WAY", then a calendar page with "Black Friday Sale!" megaphone: "next time you launch something new or run an offer…" |
| 49.0–52.6 | Payoff | "You're starting with a list of people who already almost said yes." |
| 52.6–62.8 | **CTA** | "So if you want to find where your business is losing opportunities and connect the pieces that win them back, follow along… Also, comment Claude so you can get the prompt." A white comment-box pill with a send arrow types "Claude" above her head |

Storytelling logic: provocative claim → credentials → quantified pain → fix teaser → a relatable scenario (quote → call → proposal → silence) → the reframe ("not cold leads") → the tool (Claude) → what it outputs → an immediate use case (next launch) → the payoff line → CTA. The pain and the payoff share the same noun (leads / "almost said yes"), which gives the story a clean arc.

## 4. Frame log at 5 fps (grouped)

| Frames | Time | On screen | Caption / text | Technique |
|---|---|---|---|---|
| 1 | 0.0 | Ghost double-exposure of Zeel (semi-transparent) over the shelf background | "You're" | Fade/ghost-in |
| 2–6 | 0.2–1.0 | Wide medium, hands open, green shelves, blue shirt | "You're literally" → "sitting" in larger bold → "on" | Keyword scales up to ~2× and drops one line below |
| 7–10 | 1.0–1.6 | Same | "on free / **revenue**" (bold, large) | Ding at 1.6 s |
| 11–17 | 1.8–3.2 | **Dark vignette** over the room; falling 3D dollar-bill icon, glowing green line | "and / and you / and you are / and you are **ignoring**" | "ignoring" in red with glow, followed by "it" |
| 18 | 3.4 | **Negative (inverted) flash** of her pointing | "Let" | One-frame invert transition into the punch-in |
| 19–22 | 3.6–4.0 | Punch-in (≈125%) | "Let … me / **explain**" | Whoosh at 2.9 s (previous cut) |
| 23–28 | 4.2–5.4 | Back to wide, **KnowAI / Zeel Jain / Founder** lower-third; at 4.4 s a **white rim-glow outline** appears around her silhouette; the lockup slides down from the upper to the middle | | Lower-third is drawn behind her (matte) |
| 29–32 | 5.6–6.2 | **White card**: photo frame with four black square corner handles, photo swaps each 0.2 s (5 portraits) | "with" top, "a decade" | Design-tool UI as a graphic |
| 33–38 | 6.2–6.8 | Same, bold "experience" below | "with a decade / experience" | |
| 39–44 | 7.0–7.8 | Full-bleed red-blazer portrait on a glass façade | "run → running → running a **business**" | Light weight + heavy weight mixed in the same phrase, crossfade between weights |
| 45–50 | 8.0–8.8 | Talking head; an **orange/yellow gradient bar** sweeps the left side | "and / I / keep" | Gradient bar wipe |
| 51–60 | 9.0–9.8 | Talking head | "seeing / founders" | |
| 61–72 | 10.0–12.0 | **White page, black squares appear** in rows of 6, one row each 0.2 s, until the grid is 6×9 | "with … hundreds / of … leads" at the top and bottom of the grid; blue selection bar "going / to / waste" in the middle | Data-viz made from the simplest shape |
| 73–76 | 12.2–12.8 | Black screen with magnifier, mouse cursor, scroll and folder in retro 3D; the giant "**CRM**" | blue selection bar "in / in their" | Windows-like text selection as caption style |
| 77–79 | 13.0–13.2 | Same | | |
| 80–105 | 13.4–16.2 | Talking head (slight punch-in at 14.0) | "watch / closely / because / I / will / also / give / a / simple / fix / for / this." | 1 word per 0.2–0.4 s |
| 106–110 | 16.4–16.8 | Purple illustrated scene: customer with a phone ("Can you share a quotation?") with a **diagonal white wipe** | "So your **customers**" (large) | Diagonal panel reveal; whoosh |
| 111–118 | 17.0–17.8 | Same | "customers", then "a quote" small | |
| 119–128 | 18.0–19.4 | The diagonal reveals panel 2: agent with a headset | "they got on **a call** with your team" | Second panel enters below with a black diagonal line |
| 129–137 | 19.6–21.0 | Panels 1+2 | "Some of them even got a **proposal**" | |
| 138–150 | 21.2–22.2 | Panel 3: customer with laptop showing "Proposal" email; panel splits into three diagonals | "but they **never** converted" | "never" is the biggest word on screen |
| 151–163 | 22.4–23.4 | Talking head | "But / here's / the / thing" | |
| 164–177 | 23.6–25.0 | Punch-in with a red box highlight on the keyword | "these were not / **cold leads**" (white on red slab) | Keyword in a red label plate |
| 178–205 | 25.2–28.0 | Talking head | "were interested / They trusted you enough to have the conversation" | |
| 206–240 | 28.0–31.8 | Talking head | "and still nobody went back to find out why they didn't buy or ghosted." | Punch-ins at 29.4 and 30.0 |
| 241–248 | 32.0–32.4 | Talking head | "But now you" | |
| 249 | 32.6 | **Blue pixel-circle iris** opens onto black | "can" | Pixel mosaic circle reveal |
| 250–268 | 32.8–34.2 | Dark: **purple hexagon core + six translucent cubes labelled "People"**, rotating gently | "build / a / system / with / Claude" | Isometric network diagram |
| 269–276 | 34.4–35.4 | She raises a hand; text block "Prompt:" with a small paragraph above her head | | The paragraph itself is unreadable by design: the object matters, not the content |
| 277–284 | 35.6–36.4 | Talking head | "that goes through" | |
| 285–303 | 36.6–39.8 | **Stack of dark chat screens** (WhatsApp-like, attachments "Proposal.pdf") rotated and fanned on white | "Every / one / of / those / old / conversations. / Works" | Chat cards added one per word, flip out at 39.4 |
| 304–319 | 39.6–40.8 | White page, black bold word stack | "why / each / person / said / no," | Vertical word stack |
| 320–345 | 41.0–44.2 | Talking head | "and tells your team who's worth following up with and what to say" | |
| 346–352 | 44.4–44.8 | Two hands raising a **yellow laptop** that says "THE NEW LAUNCH" (cutout on white) | "next" above | Whoosh at 44.6 s |
| 353–372 | 45.0–46.6 | Same; second line "IS ON THE WAY" appears | "time / learn / something new / or" | |
| 373–390 | 46.6–48.8 | Calendar page tilted in perspective; megaphone and "**Black Friday Sale!**" in marker | "an / offer, / you're / not / starting / from / scratch." | Calendar scrolls in; marker font |
| 391–420 | 49.0–52.4 | Talking head | "You are starting with a list of people who already almost said yes." | Smile on "yes." |
| 421–475 | 52.6–62.8 | Talking head, slight zooms | "So if you want to find where your business is losing opportunities and connect the pieces that win them back, follow along so we can see what's possible with AI." | Single-word captions, punch-ins at 56.0, 57.8 |
| 476–490 | 61.2–61.8 | A white **comment-field pill with a black send arrow**; "comment" above, then `"CLAUDE"` types in | "Also, comment" | UI element CTA, pop at 61.3 s |
| 491–510 | 62.0–62.8 | Pill remains; "you get the prompt." | | Ends on the last word |

## 5. Visual system

### A. The base layer
- Single locked-off 9:16 shot, **no cuts in the footage itself**; the edit applies **digital punch-ins (~115 to 130%)** and re-frames between wide and medium at word boundaries, which reads as multi-camera.
- Subject placed low, with the upper 40% left free for captions and graphics.
- Strong background: saturated green shelf wall, blue shirt, a bright desk; the blue-on-green is the "brand" look.

### B. The graphic languages (each used once)

| Concept | Language | Colour |
|---|---|---|
| Free revenue | Falling 3D dollar icons + glow | Green on black vignette |
| Experience | Design-tool selection frame + rapid photo swaps | White, black corner handles |
| Hundreds of leads | Grid of black squares | Black on white |
| CRM | Retro desktop icons + selection bar | Black, white, blue |
| Customer journey | Flat comic panels, diagonal cuts | Lavender, indigo, orange skin tones |
| System with Claude | Isometric cube network, purple core | Dark mode, violet |
| Old conversations | Fanned chat screenshots | Dark UI on white |
| Launch / offer | Hands holding a yellow laptop, calendar with hand-drawn marker | Yellow, red, lime, white |
| CTA | A comment-box pill | White, black |

The illustrations look consistent and generic; **(inferred)** they are AI-generated or stock assets in one style pack.

### C. Colour
Saturated primary colours for the talking head (green, blue), high-key white for explainers, dark mode for "tech". Each language owns one palette, so the viewer instantly knows what kind of statement it is.

## 6. Captions and typography

- **Word-by-word** (karaoke-style): one word at a time, replaced by the next, sometimes two-word pairs. Frame-accurate to the voice (my frame reads show the word changing every 0.2–0.4 s).
- Normal words: white, medium-weight grotesk (Helvetica / Inter-like), ≈ 28 to 34 px at 1080 wide, soft shadow only.
- **Position:** not fixed. It floats above her head or beside her shoulder (≈ 15–40% height), moving left/right to avoid the face, but always high in the frame, above the Reels bottom UI.
- **Keywords** (revenue, sitting, explain, customers, call, proposal, never, business, "cold leads") are scaled to ≈ 2–3× and set in a **heavy condensed grotesk** (Anton/Bebas-like) sometimes with a colour plate (red slab behind "cold leads", red glow for "ignoring").
- Titles/labels:
  - "THE NEW LAUNCH IS ON THE WAY": condensed red caps on yellow.
  - "Black Friday Sale!": hand-drawn marker lettering.
  - Selection bar captions in "CRM": blue highlight bar with white text, like selected text in a doc.
  - "Prompt:" in bold sans, tiny body paragraph in small serif.
- Lower-third: logo glyph + "KnowAI" + "Zeel Jain" + "Founder" in white on the green wall, 1.2 s, slid in.

## 7. Motion and transitions

| Move | Where | Notes |
|---|---|---|
| Ghost-in (double exposure) | 0.0 | 1 to 2 frames at 40–50% opacity, a "TV on" feeling |
| Negative flash | 3.4 | Invert for 1 frame, then punch-in |
| Punch-in | 3.6, 14.0, 24.0, 29.4, 56.0, 57.8 | 1.15 to 1.30× scale, hard cut, no ease |
| White-card cut | 5.6, 10.0, 36.6, 39.6, 44.4 | The graphic enters on a plain white frame (no wipe), so the contrast reads as "new idea" |
| Gradient bar wipe | 8.0 | Orange-yellow vertical bar slides across the left third |
| Diagonal panel wipes | 16.4–22.2 | White diagonals reveal each panel; black 6 px diagonal lines separate them |
| Pixel-circle iris | 32.6 | Blue pixelated ring expands from the centre |
| Fan/stack | 36.6–39.8 | Each chat card appended with a 6–10° rotation offset |
| Calendar scroll | 46.6 | Page scales and rotates in perspective |
| UI pop | 61.2 | Comment pill scales from 0.8 to 1.0 with a click |

## 8. Sound

- **Voice** ≈ -14.8 LUFS, natural pacing but very fast (≈ 213 wpm), very few gaps (the edit tightens them).
- **Music** ≈ -24.6 LUFS (tool: 150 BPM F major), 1.0–62.4 s, with section changes at 5.5, 16.0, 53.5 and 57.5 s; it sits clearly under the voice.
- **Beat sync:** cuts land on the beat 27% of the time (chance 26%), so **do not copy a beat grid**; copy "cut on the voice".
- **SFX (24):** whoosh 0.1, 2.9, 8.0, 12.2, 35.3, 36.7, 44.6, 52.6; ding 1.6, 38.1, 46.1; pop 13.3, 15.5, 18.9, 50.1, 51.0, 54.2, 56.5, 57.4; click 19.8, 31.0, 43.8; "other" 10.1 (cut to the squares) and 61.3 (CTA). Keyword pops are on the stress words ("revenue", "already", "pieces", "back", "business", "or").
- Mix: -14.4 LUFS integrated, peaks at 0 dBFS.

## 9. Why it works

1. **A hook that is a claim with a stake** ("free revenue, you're ignoring it") and an immediate visual (money falling) in under 2 s.
2. **Talking head stays the anchor**, so it feels personal, while the punch-ins give the rhythm of a multi-cam shoot.
3. **Each idea has its own visual language and colour**, so the structure of the argument is visible.
4. **Pain quantified visually** (the grid of squares) and personalised ("your CRM").
5. **A specific, relatable micro-scenario** (quote → call → proposal → silence) drawn as a comic strip in 6 seconds.
6. **The reframe ("not cold leads")** is given the single strongest text treatment in the middle (red slab).
7. **Concrete next action:** the prompt block, the chat stack, then a calendar with an upcoming sale, so the viewer sees where it plugs into their year.
8. **UI-based CTA** (comment pill with the exact keyword) matches the platform behaviour.

## 10. Rebuild recipe

Components:
- `PunchIn(clip, times[], scale=1.2)`: hard-cut scale changes at word boundaries.
- `WordCaption(words, y=0.22…0.40, avoidFace=true)`: one word at a time, keyword rules (scale 2.4×, condensed bold, optional plate colour or red glow).
- `Ghost(in=0.1s)` and `NegativeFlash(1 frame)`.
- `LowerThird(logo, name, title, side)` with a person-matte so it sits behind her.
- `SquareGrid(cols=6, rows=9, step=0.2s)`.
- `SelectionBarCaption(text, color='#1a66ff')`.
- `ComicPanels(images[], diagonal=18°)`.
- `CubeNetwork(coreColor='#6b2ff5')`.
- `ChatStack(images[], rotation=6°)`.
- `CommentPill(keyword)`.

Timing rules: a new graphic about every 3–6 s; white card cuts for "new idea"; pops on stress words, whooshes on graphic entries; music about 10 LU under the voice.

## 11. What to take for real-estate edits

- The **single-camera talking head with punch-ins** is cheap to shoot and efficient: one location, one outfit.
- Translate figures into **simple shapes**: a grid of squares for "250+ projects", a stack of cards for "70+ developers".
- Use the **scenario comic** for a buyer story (enquiry → site visit → shortlisting → silence).
- A **"comment KEYWORD" pill** at the end with the exact keyword.
- Keep the colour language: one palette per type of statement.

## 12. Uncertainties

- Fonts and exact sizes are visual estimates.
- The illustration source (AI vs stock) is inferred.
- Music identity unknown; BPM and key come from the tool and the beat-sync result is only 1 point above chance.
