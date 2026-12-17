# TRON reel kit takeaways for "Avengers: Doomsday, how X-Men enter the MCU" (16:9, ~10 min, Hinglish face-cam)
Source: `TRON asset management client/TRON_reel_kit/` (refs 01-13, 00_MASTER_PLAYBOOK, rohil_v1_VIDEO.md, notes/, README, remotion/src/V2.tsx, scripts/*.py, a few contact sheets).
Honesty: all reference SFX/music are INFERRED (nobody heard them); fonts are visual guesses; refs are mostly 9:16 (only 02, 09, 11 are 16:9). V2.tsx numbers are REAL code (9:16, 1080x1920, 30 fps). Everything marked "->16:9" is my translation, not measured. fps below = 30; 1 frame = 33 ms.

## 0. The system in one paragraph
A locked A-roll stays quiet (no/tiny captions, slow punch-ins) so every graphic reads as an EVENT. Each graphic is one "container" with one fixed look, held >=3.5 s, evolving inside itself (no ping-pong). Transitions are blur-dissolves into/out of A-roll and a 5-frame whip between graphics, never glitch presets. Sound = sparse, low, mechanical: one cue only where the picture has a visible reason, silence beat before each pivot. Everything is graded to one palette and one vignette. Voice drives cuts, not music (Zeel: 27% of cuts on beat vs 26% chance).

## 1. Hook construction (first 5 s)
Common to all 7 refs (00 playbook s2): spoken claim on frame 1 (no breath, no logo, no title card), giant pattern-break image, proof image by 1-4 s, a SECOND visual family before 7 s.
Concrete beat sheet from the Rohil v1/V2 build (30 fps) - proposed 16:9 Doomsday version in brackets:
| t | Beat | Sound |
|---|---|---|
| f0 (0.00) | Frame 0 already designed (never black, never a logo). Rohil: aerial plate + mono label top-left. [Doom: desaturated key-art plate, label `AVENGERS: DOOMSDAY  ·  DEC 2026`] Voice starts here | `boom_deep` -9 dB on f1 (sub, not a hit) |
| 0.03-1.15 | Hero number counts 0->250 LINEAR over 1.15 s, 300 px, tracking -14, tabular-nums [Doom: "X-MEN" word or a year/number] ; ticks every 110 ms accelerating (gap x0.86 per tick, floor 45 ms), gain -12 dB rising +4 dB/s | `count_ticks` |
| 1.18 | Number LANDS (f35) | `low_hit` -10 dB aligned on peak |
| 1.7-3.6 | Qualifier words blur-in 0.2 s each (UNDER CONSTRUCTION in 34 px tracking 9; "high-rise projects" in 86 px italic serif goldHi) on word timestamps | none (voice carries) |
| 4.42-4.62 | Hero number slides up 120 px (ease-in bezier .7,0,.84,0), cut to A-roll split | `swish_fast` -10 on peak, 2nd tick burst -16 dB |
| 4.5-5.2 | Second number 0->70 in 0.7 s + serif word "developers" | ticks 65 ms apart |
Other proven openers: (07) face + ONE giant red word blooming at 0.0-0.7 s, proof clip at 1.0-5.2 s; (10) out-of-focus facade, red keyword at 0.7 s, zoom-through a lit window at 1.0 s; (13) 14 type scenes in 7 s (0.5 s avg), face enters at 5.3 s; (12) cut-out host on white with cropped 200 px headline; (02) claim + cultural anchor ("real life Succession") in 7 s.
Rules: claim <=12 words; hook shows claim + proof + person (or a mystery object) in one frame (01); never explain before the wow (07). Rohil also hand-corrected Whisper names: do the same for every X-Men / actor name.

## 2. Text animation recipes (numbers from V2.tsx unless marked)
Easings (cubic-bezier): `eOut` .16,1,.3,1 (expo-out, ALL entries); `eIn` .7,0,.84,0 (exits/whips only); `pop` .34,1.56,.64,1 (icons, ticks, 0.35 s, ~10% overshoot). Linear only for counters, Ken Burns, strobes.
| Recipe | In | Out | Notes |
|---|---|---|---|
| BlurWord (caption/word) | start = word.start-0.06 s; 0.20 s (6 f): opacity .15->1, blur 10->0 px, translateY 10->0 | hard cut at group end (0.1 s fade) | Metro behaviour; key word swaps to italic serif goldHi 92 px (V2) |
| Sign/No. card | zoom 1.25->1 in 0.35 s + blur 14->0 in 0.25 s; highlight block scaleX 0->1 (origin left) 0.21 s starting +0.05; text opacity +0.14..+0.30 | flash cut / whip | block wipes FIRST, word lands on it (Asma ref 06) |
| Hero number | linear count-up, 1.15 s, then hold | slide up 120 px 0.2 s eIn | tabular-nums, -14 tracking at 300 px |
| Chip/pill | 0.34 s: translateY 40->0, scale .92->1, opacity 0->1 | 0.2 s | radius 60 px, 1.5 px border gold @.75; docks top-left y=92 px |
| Photo Ken Burns | linear scale 1.03->1.13 over clip, +-3% y drift | blur-dissolve 0.2 s | never static > 1.5 s (ref 10) |
| Punch-in on stress word | 0 -> +4.5% in 0.2 s (start word-0.04) | hold 1.6 s, ease-out 0.6 s (inOut quad) | V2 also alternates base 1.00 / 1.085 per cut to hide jump cuts; Zeel 115-130% hard cuts |
| Keyword giant (07) | blur-in + scale 80->100% + rot -3->0 over 0.2-0.3 s (8 f) | hard cut at next word | 180-260 px condensed italic; max ~25% of words ever |
| Block-fill reveal (02) | white block per word replaced by word as spoken | - | for "silence" lines |
| Typewriter/mono (10) | 1 word per 3-5 f, JetBrains/Space Mono 30 px, rgba(0,0,0,.35) box r6 | - | finance-terminal feel |
| Annotation (10) | highlighter multiply then hand-drawn ellipse stroke-dashoffset 0.4-0.7 s | - | always on REAL proof (source screenshot) |
| WordReveal (11) | opacity+translateY 6->0, colour #f0a0ac->#d40000 over 5 f, 4 f stagger | - | last-added word lighter ~4 f |
Type pairing (all refs): condensed/heavy sans = the claim; italic serif = glue/emotion words, ratio ~3:1; ONE accent colour per graphic. Micro-labels: 30 px, 600 weight, tracking 8-9 px caps. Doomsday mapping: Anton/Bebas = claim, Montserrat = labels/subs, add ONE italic serif (Instrument Serif / Playfair) for emotional words only if CLIENT.md allows.
Captions: A-roll captions tiny + quiet (Asma 2.6% height, 2-3 words, hard swap, no animation) so inserts pop. Hide captions whenever a card carries its own words (V2). NOTE: Viral Reviewwala round 2 said "no subtitles" in house style; confirm with CLIENT.md before adding any caption track.

## 3. Graphic/card system
- Layer order (V2): A-roll -> vignette (radial rgba(0,0,0,.38) from 55%) -> bottom gradient (0->.42 from 58%) -> insert photo/card -> HUD/annotation -> chip -> persistent logo (70% opacity) -> captions.
- Palette (Rohil): paper #EFE9DD/#F3EDE2, ink #121513, deep green #0B1F17, gold #C9A45C, goldHi #E4C887, mute #8E8A80. One colour = one JOB (orange only "verified"). Doomsday proposal (matches client's dark/desat + muted yellow): ground #0B0D0F, text #EDE8DC, muted yellow #C9A45C / hi #E4C887, mute #8E8A80, ONE red #B3000F reserved for Doom/threat only.
- Pill/chip: padding 14x26 (progress) or 22x34 (list), r 40-60, bg rgba(11,31,23,.72-.92), border 1.5 px gold @.6-.75, shadow 0 12px 40px rgba(0,0,0,.45).
- Recurring symbol: Rohil clipboard (4 empty rows, ticks pop in, docks as `SIGNS 0/4` chip). Doomsday equivalent: a timeline/universe-map chip `BRANCH 2/5` docked top-left at y~54 px (title-safe), reused every branch.
- Mono HUD (02, V2 boundary): rect + dashed arc + tiny x/y readouts on a plate; icon labels 32 px; dashed boundary expands past frame edge for "beyond/outside".
- Dossier card (10): mugshot + name + group + age slides in, red tracking brackets lock first, giant red glitch title.
- Definition card (08): italic serif title + dictionary line + clip-art on pale grey (use for "Incursion", "Multiverse", "Variant").
- Insert families off the face (12): torn-edge window top (B-roll 1.5-3 s), rounded-square object card 160 px + label chip, full-screen "chapter" card <=1-3 s used ~5x total, selection-box lower-third (1.5 px outline, 6 px corner squares).
- Source credit line bottom-left 28 px ("source, year") on borrowed footage (01).
- 16:9 safe areas (my translation of 1080-wide numbers): title-safe 96 px x / 54 px y; keep graphics on the side opposite the face (ref 09 negative-space rule, flips sides when the shot flips); lower-third at ~80% height (864 px); hero numerals 360-420 px; micro-labels 26-30 px; serif italic keyword 120-200 px.

## 4. B-roll / collage / cut-out / layering (and what translates to 16:9)
| Technique | Source | 16:9 long-form? |
|---|---|---|
| Literal word->image per phrase (picture every 0.6-1.5 s) | 02, 08, 10 | YES, core. Use for timeline/recap runs, not whole video |
| Red/3-colour cut-out collage, alt L/R layout, 1.7-5.6 s scenes, white reset after claims | 11 (16:9 native) | YES for incursion explainer + "how X-Men could enter" metaphors |
| Locked A-roll + inserts every 1.5-3 s, 3 s pure-face beat for emotion | 12 | YES, face-cam backbone; insert zero at personal-opinion beats |
| Cinematic news: AI stills + object transitions (window zoom, hoodie wipe, iris, page curl, TV pull-out) | 10 | YES for mystery/leak segments; needs consistent grade + client OK on AI |
| Layer-breaker (07): one image -> orange outlines + LAYERS counter 06->12->28, 3D explode | 07 | MAYBE: reuse for "reveal the poster/comic panel layers" gag |
| Cutout host with offset shadow on cream (09) for confession tone | 09 | YES for a tonal shift (light bg = vulnerable/real) |
| Split-screen proof+face (01) | 01 | LOW in 16:9 (side-by-side: proof 62% / face 38%) |
| Pixel-mosaic fill of 16:9 clip into 9:16 | 04 | NO (16:9 already) |
| Reaction cuts to listener every 6-8 s | 09 | N/A solo; use B-roll reaction of actors instead |
| Text-behind-subject (needs rembg u2net_human_seg matte, only 3-4 s) | rohil beat 15 | YES for Doom title behind host (see 8) |
| Reuse one clip 2-3x on purpose (callback) | 01 | YES |
| Texture glue (moire 3 px dots @8%, 0.5 px blur, 4-8 deg tilt) for screen-of-screen clips | 08 | YES for leaked-doc screenshots |
Photo treatment: grayscale-pop (sat .95 -> .08 over 0.4 s) to retire a "marketing" image; saturation .95 base, contrast 1.04.

## 5. Transition vocabulary + SFX map (levels are pre-master dB on peak-normalised samples in mix2.py)
| Event | Transition (timing) | SFX (gain, alignment) | Use when |
|---|---|---|---|
| A-roll <-> insert | blur dissolve 0.2 s (16 px) both sides; A-roll re-enters defocused 0.2 s | none or quiet `switch_metal` -9 | DEFAULT; most frequent |
| insert -> insert (chain) | whip 0.16 s: out blur 20 + scale 1->1.18 (eIn); in blur 22->0, scale 1.22->1 | `swish_fast` -9 on peak, pan alternating +-0.25 | photo stack inside one idea |
| New section / numbered sign | white flash + paper card, zoom 1.25->1 | `riser_sharp` -7 aligned END to contact, `stinger` -5 peak, `swish_bright` -9 | chapter/branch start (max 4-5 per film) |
| Diagram expands ("beyond") | whoosh in 0.66 s before ring; ring+icons pop | `whoosh_air` -9, `low_hit` -9 on ring, 4x `click` -12 pan +-0.3, 0.12 s apart | map/timeline expansion |
| Tick/stamp on checklist | pop .34,1.56,.64,1 | `strike` -10 or `switch_metal` -9 | each ✓/stamp |
| Loudest pivot (brochure stamp) | silence 0.8 s before (music cut) | `low_boom` -6 peak | the ONE reveal |
| Final line | riser 0.4-1.0 s, music OUT | `riser_cymbal` -6 end, `braam` -6 peak (in the music's key, A) + `boom_deep` -9 | Doom reveal line |
| Page/doc | page curl or paper slide | `page` -8 | documents, rights-deal PDF |
| Count-up | linear | `count_ticks` -12 +4 dB/s, accelerating | numbers |
Other vocab worth keeping (02): pixel-mosaic resolve 40->1 px over 0.2-0.4 s (archival/leak reveal), card-shrink to grey #bdbdbd (r16, edge blur 12), split-and-spin (+-8 deg, +-40% x, 6-sample motion blur), pinwheel (8 blades), curved letterbox (barrel 0.15) for chapter label cards, inverted-colour flash 2-4 f (red inverted for violence), white flash 1-3 f @60-80%, glitch strips + RGB split +-3-6 px ONLY at tool->tool jumps (13), HUD tracking overlay. 05 sticky-note page peel. 10 iris (clip-path circle 0->150%), shape wipe silhouette.
Cadence: ~1 cue / 1.5 s in the 72 s reel; ref 04 only 1 / 7 s. Every cue needs a visible reason; none on plain captions.

## 6. Colour grade
- Rohil A-roll ffmpeg: `eq=contrast=1.06:saturation=1.08:gamma=0.98, colorbalance rs=.02 bs=-.03 rh=.03 bh=-.04, vignette=PI/5`, lifted blacks slightly, skin +3-4 tint, no LUT. Then the CSS vignette stack in 3.
- Per-mood plates (02): money = sepia, danger = orange-red, tech = teal-yellow, AI/control = green night-vision, pastel lilac = event; neutral grey #bdbdbd-#d8d8d8 = reset between busy plates; vintage = grain.
- One grade for mixed sources (10): teal shadows ~#0e2a33, amber practicals ~#e08a3a, crushed blacks, grain + vignette + slight blur to unify AI/real/screens; red #d0222a for names/threat only.
- Doomsday translation: desat dark base + muted yellow; each universe/branch gets ONE shift (e.g. Fox X-Men = teal, Doom/incursion = red-black, MCU = warm gold), never more than one shift per 6 s.

## 7. Mix / loudness rules (mix2.py, real)
- Master -14.0 LUFS, limiter limit 0.84 (~-1.5 dBFS), TP <= -1 dBTP. YouTube long-form: -14 fine; refs measure -14.1..-14.5 integrated.
- Voice: HP 75 Hz; -1.5 dB @220 Hz (q1.2); +1.5 dB @3.2 kHz; de-ess i=.35; comp 3:1 thr -20 att 8 rel 120 makeup 3; loudnorm I=-15 TP=-2 LRA=5 BEFORE the master. 12 ms fades on every cut edge.
- Music bed: -17 dB base (~16 LU under voice); -12 in breaths between ideas (30-50 frame windows); extra -3 dB duck while voice env>.03 (80 ms detect, 150 ms smooth); END card -6. Refs: bed 7 LU (02) to 17 LU (04/01) under voice; Doomsday should sit ~14-16 LU, music cut dead at the pivot and returns on a bar.
- Silence beats: before the pivot line (Rohil 7.2 s question, 64.0 s brochure; Metro "so" at 38.6 s). Max one every ~20 s.
- Stems: deliver voice / music / sfx stems at the same gain as master.

## 8. TOP 15 techniques to steal (ranked) -> Doomsday moment
1. Silence beat (music cut 0.6-0.8 s) + riser + `braam`/`boom_deep` on the line -> DOOM REVEAL / "Doom enters".
2. Hero count-up number (linear, ticks accelerating, `low_hit` on landing) -> RIGHTS DEAL ($2.6M) / box-office / years.
3. Highlight-bar wipe + red hand-drawn ellipse on a REAL document screenshot -> rights deal paper, leak article, contract line.
4. Recurring chip that fills as you go (`BRANCH 2/5`) docked at top-left -> TIMELINE BRANCH chapters, open-loop.
5. Metro calendar flip + HUD tracking boxes with x/y labels + dashed line expanding past frame -> timeline/branch graphic, "beyond" a universe boundary.
6. Teach-one-concept slide system (3 colours, alt L/R, 1.7-5.6 s, white reset, accelerate as topic builds) -> INCURSION EXPLAINER (scenes accelerate as the universes collide; hold 6 s on the calm one).
7. Dossier card: tracking brackets lock -> card slides -> giant red glitch title -> CHARACTER REVEAL (each X-Man once, same card kit).
8. Locked face-cam + inserts every 1.5-3 s, 3 s pure-face beat -> backbone of all talk segments; face-only on the emotional "what I think" beats.
9. Text-behind-subject: serif italic title with gold glow (0 0 50px rgba(228,200,135,.55)) behind host while A-roll dims (blur 6, brightness .55 over 1.2 s) -> DOOM title / "stand out" style line.
10. Object transitions (window zoom, iris clip-path 0->150%, page curl, TV pull-out) -> LEAK / mystery cold-open segments.
11. Block wipe THEN word lands (highlight-block title) -> section titles ("The Multiverse", "Variants").
12. Per-mood grade shifts (sepia money, red danger, teal tech) -> universe/branch colour language.
13. Pixel-mosaic resolve / inverted-colour flash 2-4 f -> X-MEN appear (reveal) and violence/threat beats.
14. Definition card (italic serif + dictionary line + clip-art on grey) -> term explainers (Incursion, Variant, Multiverse Saga).
15. Reveal grid / callback of hook device mid-way (hook text returns at 27 s in ref 13; progress bar returns in ref 10) -> end recap of all branches in one 2x3 grid, tiles scale in with 2 f stagger, then hard cut/ no outro.
Comic panels (Zeel, not top-15 but needed): diagonal panels at ~18 deg, 6 px black separator lines, white diagonal wipe per panel, keyword scales 2.4x per panel ("never" biggest). Zeel's pattern of one graphic language + colour per idea is the style bible.

## 9. Rejected / pitfalls
- Client (TRON) rejected: chimes/shimmer, bubbly UI pops ("kiddy, not manly"), overused effects. Use low booms, braams in the music key, metal clicks, risers into hits, SPARSE. Graphics must stay off the speaker's face. Approved v3 used the client's own end card, not a self-made one. (Apply the "sparse + mature" instinct, but check Viral Reviewwala CLIENT.md/STYLE.md: it already requires light-leak + click on cuts, centre subscribe bar <=2 min on face only.)
- Deliberately NOT taken (rohil plan): meme/film clips (licensing, tone), cartoon mascots, purple-gradient/glass AI look, emoji, cash rain, word-by-word yellow karaoke.
- Ping-pong cuts: each card holds >=3.5 s and evolves inside itself.
- Never invent reviews/data: label "ILLUSTRATIVE" (AI stills, mock quotes).
- Whisper garbles proper nouns and translates Hindi lines; hand-correct before render. Hinglish lines: keep Hindi as spoken.
- Titles must not cover eyes (face-box check every 0.5 s); captions out of the bottom 24% on 9:16 (not an issue in 16:9 but keep 54 px title-safe).
- Third-party film clips/memes: style reusable, clips need licence; keep a source list per video.
- Beat-sync is NOT the goal: cut on the voice, ±1 frame on word starts.
- Honest limits: SFX/music in refs unverified by ear; use earshot (timeline -> describe -> realness) before copying a sound; text-behind-subject needs a person matte (rembg u2net_human_seg) and only for 3-4 s.

## 10. PRECEDENCE: Viral Reviewwala STYLE.md overrides this file where they conflict
- Music: STYLE.md = every bed 23-24 dB under voice (`lf levels`, first 10 s included). Ignore the TRON -17 dB / 14-16 LU bed; use TRON only for the cut-to-silence-at-pivot idea.
- Subtitles OFF by default (client, Dec 2026): section 2 caption recipes apply only to graphics/title cards, not a caption track, unless the brief asks.
- Zooms: STYLE.md eases framing changes over 1.0 s, never jumps; TRON 0.2 s punch-ins (4.5%) are the "key-word snap" exception only, use sparingly.
- Section changes already = light leak + click (-10 dB); TRON flash/whip/riser stack is for graphic-to-graphic moves and the 2-3 biggest reveals, not every chapter.
- SFX: STYLE.md premium set, whole SFX bus -5 dB; TRON "sparse, mature" rule agrees. Final -14 LUFS / TP <= -1 dBTP agrees.
