# VIDEO.md — Rohil · "4 signs the brochure won't show you"
Client: TRON Asset Management · Speaker: Rohil · Source: your OpenFilm cut (`first-cut/film.html`, 75.9 s)
Status: **PLAN v1, built from scratch.** The Antigravity attempt is ignored entirely.
Deliver: 1080×1920, 30 fps, H.264, -14 LUFS / TP ≤ -1 dBTP, plus voice/music/SFX stems.

---

## 0. What I stole, and from whom (the 6 references, distilled)

| Ref | Best idea | How it is used here |
|---|---|---|
| 01 Varun Mayya | Split-screen hook: claim + proof + face in one frame; a **highlight bar wipes behind the exact words being said**; numbers get their own moment, everything else stays small | Hook frame 1, and the brochure reveal (the highlight wipe crosses out the brochure lines) |
| 02 Metro Media House | **One literal visual per phrase**; HUD tracking boxes with mono x/y labels; count-up numbers; **silence beats before the pivot** | Site photos get **inspection HUD boxes**; "250+" and "70+" count up; a held beat before "not in the brochures" |
| 03 Zeel Jain | Single-camera talking head made to feel multi-cam with **hard punch-ins on word boundaries**; one graphic language per idea, each with its own colour | Rohil's selfie A-roll alternates wide / tight on stress words; each sign has one fixed visual device |
| 04 Asma (career) | **Quiet A-roll + loud inserts**: tiny captions on A-roll so graphics feel like events; blur-dissolve back to the face; one typeface family in three weights | Caption rule and A-roll returns |
| 05 Asma (F1) | **One card kit** reused for every concept; a list that builds and docks; peeling notes for steps | The **Inspection Checklist** card that fills sign by sign and docks as a progress chip |
| 06 Asma (Muse) | Give the abstract idea a **recurring symbol**; **highlight-block titles** (block wipes first, then the word lands); end on the insight, not a sales card | Recurring symbol = the clipboard checklist; numbered titles use highlight blocks; ends on "mindset… stand out", then a 2.5 s quiet brand card |

What I am deliberately **not** taking: meme/film clips (wrong for a discreet finance brand, and licensing), cartoon mascots, the purple-gradient/glass "AI" look, emoji, cash rain, word-by-word yellow karaoke.

---

## 1. Creative direction

**Concept: "The Site Inspection."** Rohil isn't selling. He's an inspector handing you his checklist. Everything on screen looks like it came out of a surveyor's field file: paper, graphite ink, a clipboard, site photos with inspection marks, and one hi-vis orange used only to mean **"verified"**.

Why this works for this script:
- The script is literally a checklist ("Number 1… 2… 3… 4") of things **you only see on a site visit**. The theme is the content, not decoration.
- It's premium through restraint: an editorial paper look, serif numerals, mono labels, and lots of white space. That reads like an investment firm, not a property ad.
- It gives a built-in **open loop**: four empty boxes appear at 16 s; the viewer stays to see all four ticked.

### Palette (5 colours, each with one job)
| Name | Hex | Job |
|---|---|---|
| Survey Paper | `#EEEAE2` | card ground (with a 24 px blueprint grid at 6% and fine grain) |
| Graphite | `#16181A` | all type and line work |
| Hi-Vis Orange | `#E8571F` | **only** ticks, stamps, highlight bars, the active sign number |
| Moss | `#3D5A40` | nature items (green belt, landscaping) |
| Concrete | `#9A9890` | secondary lines, inactive checklist rows |
A-roll grade: keep Rohil's cool grey-teal room, warm skin by +3 to +4 on the tint axis, lift blacks slightly, soft vignette. **No look LUT.**

### Type
- **Instrument Serif** (regular + italic): the hero words and numerals ("No. 1", "250+", "stand out").
- **Inter Tight** 500/800: captions, labels.
- **JetBrains Mono** 500: inspection labels (`SIGN 01 · GREEN BELT`, `STATUS: MAINTAINED`, `ILLUSTRATIVE`), footers.

### Captions (Asma rule + Zeel emphasis)
- On A-roll only: 2–4 word chunks, Inter Tight 600, 46 px white with a soft shadow, **one keyword per chunk** in Inter Tight 800 at 64 px (orange only for the four sign names and numbers).
- Position: **y 1250–1420**, below his chin (his face spans y ≈ 360–1120 at 1080×1920) and above the bottom 24% Reels UI.
- **Hidden** whenever a full-screen card carries its own words. Hand-corrected text (Whisper garbled "Gurgaon", "stood the test of time", and translated the Hindi line).

---

## 2. Timeline (film time on your cut; all times in seconds)

Word timings come from `build/transcript/cut.words.json`. *A* = A-roll, *C* = full-screen card, *O* = overlay on the A-roll.

| # | Time | Voice | Picture | Motion / text | Sound |
|---|---|---|---|---|---|
| 1 | 0.0–2.0 | (the late-starting audio: "…are currently 250+") | **C · HOOK PLATE.** Full-bleed aerial of Gurgaon under construction (photo **A1**), desaturated, slow 1.00→1.06 push. **Frame 0 already designed**: mono label `GURUGRAM · Q4 2026` top-left. Orange HUD boxes snap onto cranes, one per 0.15 s. Huge serif **250+** counts up on "250 plus" (lands at 2.38). | Covers the opening sync problem: his face only appears once the voice is steady. | Low whoosh in, data-tick per box, soft thud on the number landing |
| 2 | 2.0–7.2 | "…under-construction high-rise projects in Gurgaon from 70+ developers." | **O · split.** Rohil enters in the lower 55% (blur 14→0), the aerial stays as the top band (Varun split). Under "70 plus" a row of 70 tiny graphite squares fills left→right, counter **70+** lands at 6.40. | Caption off (the plate carries the words). | Ticks accelerate with the squares; tiny riser into 7.2 |
| 3 | 7.2–10.2 | "But how do you know which builders are better?" | **A**, full frame. **Silence beat** 7.2–7.78 (music dips), then a hard **punch-in 1.00→1.22 on "which builders"** (9.14). | Caption: "how do you know / **WHICH BUILDERS** / are better?" | Music drop on 7.2, re-enter on "better?" |
| 4 | 10.2–14.6 | "Financials, past construction track record, these are all necessary…" | **O · paper note** slides up from the bottom (top third stays clear for the face): two rows **Financials** and **Track record**, each gets a plain graphite ✓ as named (11.36, 12.76). Mono footer "THE OBVIOUS CHECKS". | Light, small: these are the things everyone checks. | Pen tick ×2 |
| 5 | 14.6–19.9 | "…but there are some subtle signs that define the top developers." | **C · THE CLIPBOARD** (recurring symbol). Clipboard on paper ground; title **"The subtle signs"** (serif) with a highlight-block wipe on "subtle". Four empty rows `01 —— 02 —— 03 —— 04 ——`, each draws in on "define the top developers". Then the clipboard shrinks and **docks top-left as a chip** `SIGNS 0/4` (y ≈ 150, clear of the logo and face). | **Open loop planted.** | Paper slide, 4 soft clicks, a clip-snap on dock |
| 6 | 20.0–25.8 | "Number 1. The builder is maintaining the green belt, approach roads and revenue roads around the project." | 20.0–21.4 **A** with punch-in on "Number 1"; chip pulses. 21.4–25.8 **C · SITE PHOTO 01**: photo **A2** (green belt along a boundary wall) as a tilted evidence print; on "approach roads" the print slides left and **A3** (clean approach road) slides in on top (a two-photo stack). HUD boxes in moss on the hedge, then orange on the road kerb; mono labels `GREEN BELT · MAINTAINED`, `APPROACH RD · CLEAN`. Title block top: **No. 1** serif + "Beyond the gate". | Literal per phrase (Metro). | Camera shutter on each photo, data ticks on HUD boxes |
| 7 | 25.8–34.2 | "It's a very subtle sign… perfect experience… and that too beyond his project boundaries." | **A** (let him breathe after a card). On "beyond his project boundaries" (32.6) **O · map line**: a thin orange dashed line draws a boundary around his frame, then expands outward past the frame edge (the idea of "beyond the boundary"). Chip ticks **1/4** with an orange stamp at 33.6. | Rohil's sentence is muddled; captions show keywords only: "a subtle sign" / "a **PERFECT** experience" / "**BEYOND** the boundary". | Stamp on the tick |
| 8 | 35.3–41.2 | "Number 2. The old projects have stood the test of time. Usmein basement aisa area hai jo alag kahani batata hai." | 35.3–37.9 **C · SITE PHOTO 02**: photo **A4** (a 10–15-year-old tower, clean façade) with a mono label `HANDED OVER · 2012` (illustrative) and a serif title **No. 2 · "Stood the test of time"**. 38.5–41.2 the camera **pans down the photo into A5** (clean, bright basement), a vertical "descend" move (2-stage framing, Asma F1). | Footer: `ILLUSTRATIVE IMAGE`. | Low whoosh on the descent, room tone |
| 9 | 42.2–47.7 | "Uski maintenance, ventilation aur seepage agar sahi order mein hai, that's a huge plus." | Stay on **A5**, now an **inspection overlay**: three HUD tags light one by one on the spoken word: `MAINTENANCE ✓` (42.6) on the floor markings, `VENTILATION ✓` (43.6) on an exhaust duct, `SEEPAGE · NIL ✓` (44.5) on the wall. On "huge plus" cut back to **A** with a punch-in; chip ticks **2/4**. | Captions on A-roll return: "that's a / **HUGE PLUS**". | 3 UI ticks, stamp |
| 10 | 46.3–51.3 | "Number 3. The landscaping and common areas are still maintained well." | **C · SITE PHOTO 03**: **A6** (mature landscaped courtyard), slow lateral parallax. Serif **No. 3** + "Still maintained". Moss HUD on the trees, label `COMMON AREAS · 12 YRS ON` (illustrative). Chip ticks **3/4** at 51.2. | Short and calm: the visual rest point. | Soft birds/ambience under, one shutter |
| 11 | 51.5–60.7 | "Number 4. The invisible infrastructure, such as sewage disposal, waste management and water systems, all are in working condition and maintained well." | 51.5–53.4 **A** punch-in on "Number 4". 53.4–60.7 **C · X-RAY**: photo **A6** reused but turned into a **blueprint / x-ray of the ground below it** (graphite on paper): three underground lines draw in orange on each noun: `STP` (55.2), `WASTE` (56.2), `WATER` (57.2), each ending at a small inset photo (**A7** STP, **A8** segregated bins, **A9** pump room) that pops in. On "working condition" the three lines pulse once. Title **No. 4 · "The invisible part"**. | The best moment of the piece: what's **under** the photo. | Pen draw ×3, shutter ×3, low hum for x-ray |
| 12 | 61.4–64.0 | "And residents themselves praise this thing." | **A**, wide. **O · resident-review toast** (Muse UI chip style): a small card slides in beside his shoulder: ★★★★★ "Water never fails. STP actually works." — **Resident review · illustrative**. Chip ticks **4/4** and turns orange. | Never invent a real review: the label says illustrative. | Notification ding, stamp |
| 13 | 64.0–66.3 | "These things are not available in sales brochures." | **C · THE BROCHURE** (the pivot). 64.0–64.8 **silence beat** (music cut). A glossy brochure (**A10**) lands on paper with "LUXURY LIVING · WORLD-CLASS AMENITIES"; Varun's **highlight bar** sweeps across it, then a **red-orange stamp "NOT IN THE BROCHURE"** hits at 66.28. The clipboard (4/4 ticked) slides in on top of the brochure. | **Loop closed.** | Music cut, paper drop, stamp (the loudest SFX) |
| 14 | 67.4–70.3 | "But they tell you a lot about the developer's standards and mindset." | **A** with a slow push 1.00→1.08. Caption: "the developer's / **STANDARDS** / and **MINDSET**". | Breathing room. | Music returns (full) |
| 15 | 70.6–74.4 | "And this is the mindset that makes the developer stand out." | **A**, punch-in on "mindset" (71.8); on "stand out" (73.86) a giant **serif italic "stand out."** writes in behind/beside him (text-behind-subject needs a matte). | Hero word of the reel. | Soft swell |
| 16 | 74.4–77.0 | (end) | **C · BRAND CARD**: Graphite ground, Tron logo (cream version), serif line "Read the site, not the brochure.", mono `TRON ASSET MANAGEMENT · GURUGRAM`, phone pill **+91 70110 56517**, CTA pill `Comment "CHECKLIST" for the full list`. | 2.5 s, quiet. | Music tail |

Persistent: Tron circle logo top-right at 70% opacity (not on the brand card). Progress chip top-left from 19.9 to 64.0.

### Rhythm check
- Visual change every 1.5–4 s; no A-roll run longer than 6 s without a punch-in or overlay.
- **No ping-pong**: each card holds ≥ 3.5 s and evolves inside itself (two-photo stack, descend, x-ray).
- Two deliberate silences: 7.2 (question) and 64.0 (brochure).

---

## 3. Sound
- **Music** (Epidemic Sound, shortlist, I can't listen, so you choose): **"Electronic Twitch" – Gridded** (105 BPM, curious/sneaking, full stems), **"Soft Sphere" – Dovetail** (97 BPM, serious/hopeful), **"Open Seas" – Martin Landh** (90 BPM, pulses, thoughtful). The plan assumes a curious pulse with stems: instruments-only under the hook, drums enter on "Number 1", cut dead at 64.0, full return at 67.4, tail on the card. Bed ≈ 14 LU under the voice.
- **SFX** (Epidemic): paper slide, pen tick, rubber stamp, camera shutter, soft data tick, low whoosh, notification ding, soft riser. About one cue every 1.5 s; every cue has a visible reason; peaks aligned to the contact frame.
- **Voice**: HP 80 Hz, gentle de-noise, 3:1 compression, ≈ -15 LUFS before the master; master to -14 LUFS, TP ≤ -1 dBTP.

## 4. Build
- Engine: **Remotion 4** (TypeScript), the same proven layer architecture as Tron reels 5 and 6. Cards are React components driven by absolute times from the transcript; chunked renders; stills review at every beat before the full render.
- Text-behind-subject (beat 15) needs a person matte: `rembg` `u2net_human_seg` for 70.6–74.4 only.
- QA: face-box check every 0.5 s (nothing over the eyes), caption safe zones, contact sheets, loudness.

## 5. Assets needed (the only blocker)
See the request list in the chat message. Ten photoreal 9:16 stills (A1–A10). If you can supply real Tron/site footage for any of them, that beats AI every time.

## 6. Open questions
1. Music pick (or "you choose").
2. CTA keyword: `CHECKLIST`, or a different one? Is the phone number still +91 70110 56517?
3. OK to label stills and the resident toast as "illustrative"? (Recommended for honesty.)
