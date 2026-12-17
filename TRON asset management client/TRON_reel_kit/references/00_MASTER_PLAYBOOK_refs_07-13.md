# Master playbook: what refs 07–13 teach (hooks, per-second engagement, assets, sound, tools)

Seven new reels analysed at 3 fps. Per-reel docs: 07 Dgcvyegoy5j, 08 DgVRRirMM7q, 09 DgfSBXoxK1X, 10 DgKaZmro7dQ, 11 Dd6pckczINj, 12 DfKRSs_phFy, 13 Deb92wnISDm. Sheets, transcripts, cut lists and loudness are in `raw/<id>/`.

## 0. Honest coverage and limits
- Frame-read at 3 fps: **07, 08, 10, 11, 13 in full**. **09** (9 of 17 sheets) and **12** (8 of 11 sheets) were partly reconstructed from transcript + cuts; the unread spans are marked "(not frame-read)" in each doc.
- I cannot hear audio. **All SFX and music statements are inferred** from picture events, loudness (ffmpeg ebur128) and onset timing. Tempo detection was unreliable on every reel. Confirm by ear (earshot `describe`/`timeline` on the audio) before copying a sound.
- Creators/brands were read off the screen only where visible (09 "Irreplaceable", 10 "EarnEdits", 13 "invideo ad"). 07, 08, 11, 12 creators are unknown.
- Fonts are described by look, not identified.

## 1. The seven reels at a glance

| # | Reel | Format | Length | Engine | Hook (0–3 s) | Closer |
|---|---|---|---|---|---|---|
| 07 | AE layer-breaker plugin | 9:16 talking head + split-screen | 54 s | Screen demo + red/cream type cards | Face + one giant red word, then 4-s proof clip | Keyword CTA twice |
| 08 | Internet essay | 9:16 no face | 111 s | Literal B-roll montage + moving captions | Rotating IE logo + a doubtful claim | Cut off mid-sentence |
| 09 | Irreplaceable trailer | 16:9 podcast | 96 s | Sound-bite cut + indigo chip + serif | Host waves, "Hi guys, I'm Varun" + photo shuffle | Ink/fingerprint brand sting, black |
| 10 | GTA 6 hotel-TV hack | 9:16 AI story | 46 s | AI stills + object transitions + mono captions | Blurred facade → zoom through window | CRT TV + URL pill |
| 11 | Eisenstein pace | 16:9 explainer | 43 s | Cut-out collage, 3 colours, metaphor per sentence | White + red cut-out cameraman | "Comment PACE" |
| 12 | Sugarcane plastic | 9:16 talking head | 71 s | Locked A-roll + torn windows + neon keyword | Cut-out host on white, oversized crop-text | Question bubble |
| 13 | Claude + invideo | 4:3 ad | 49 s | Kinetic-type showreel = demo | "OKK/AY" giant type, 14 scenes in 7 s | Montage reveal, person vanishes |

## 2. Hook anatomy (first 3 s): what each one does

1. **A pattern-break image that cannot be ignored** (giant type 13, cut-out host on white 12, blur-to-window zoom 10, spinning IE logo 08, red word bloom 07).
2. **The claim or promise in ≤ 12 words**, spoken on frame 1 (all seven start speaking at 0.0 s, no breath, no logo, no intro).
3. **Proof or payoff image by 1–4 s** (07: layers exploding; 10: Rockstar progress bar; 13: editor timeline; 12: plastic bottles vs sugarcane).
4. **A second visual family appears before 7 s**, so the viewer learns "this video changes".
Rule for TRON: no title card, no logo sting up front; spoken claim at 0.0 s; one big word or one proof visual in the first 1.5 s.

## 3. "How they make each second engaging": the mechanisms

| Mechanism | Where | How to apply |
|---|---|---|
| **New visual event every 1.5–3 s over a locked take** | 12, 07 | Keep one A-roll; schedule an insert (window / card / keyword) every 1.5–3 s; leave a 3-s pure-face beat for emotion (12 at 33–36 s) |
| **Words become the animation** | 13, 11, 09 | Caption scenes keyed to Whisper word times; casting type per phrase |
| **Literal word→image mapping** | 08, 10, 12 | Spoken noun = shown noun; spoken verb = shown action (Fire Stick inserted when he says "plugged") |
| **Callback devices** | 10 (progress bar, circle), 13 (hook text returns at 27 s), 11 (film strip/CRT) | Introduce a device in the hook; repeat it once mid-way |
| **Form echoes message** | 11 (accelerates), 13 (shows its own tool), 08 (cut-off) | Design the edit's structure from the topic |
| **Contrast beats** | 08 (calm forest vs barrage), 09 (white confession layout), 12 (3-s face-only beat) | One deliberate calm after each burst |
| **Reveal montage** | 13 (v1–v18 grid), 10 (TV pull-out) | Last 5 s reframes everything |
| **Annotation on real proof** | 10 (highlight + red ellipse), 12 (highlighted article), 07 (layer-count counter) | Never show a source without marking the line that matters |
| **Reaction cuts** | 09 (every 6–8 s) | Cut to the listener 0.5–1 s |
| **Hard ends** | all | No outro fade; last frame is the CTA, a vanish, or a cut-off |

## 4. Assets and B-roll: where they came from (and what to use for TRON)

| Asset type | Seen in | Source guess (labelled) | TRON source |
|---|---|---|---|
| Real UI / screen recordings | 07, 13 | Own screen capture (AE, Claude, editor) | Screen-record portfolio tools; `webreel` / Playwright |
| Search / news screenshots | 08, 10, 12 | Real Google, news sites **(inferred: screenshots)** | Take own screenshots of RBI/SEBI/news pages; keep source visible |
| AI-generated stills & clips | 10, 08 (influencer) | Image-to-video **(inferred)** | Use only with client approval; label if realistic people |
| Archival/stock B&W, nature drone | 08 | Stock/archive **(inferred)** | Pexels/Pixabay/Wikimedia public domain, Internet Archive |
| Cut-out portraits + 3D clip-art | 11, 12 | Cut-outs + stock PNG icons **(inferred)** | `rembg` (installed) + own icon set |
| Pixel-art / 90s UI | 08 | Own made or found; photographed CRT screens | Not needed for TRON |
| Branded stings (fingerprint, skyline) | 09 | Custom motion design | Build in Remotion with TRON logo |

Always keep a source list per reel; do not reuse third-party footage (news clips, films) in client work without a licence.

## 5. Sound (inferred) and the TRON-compatible palette
- Every reel has a continuous bed under voice at about 15–18 LU below it; loudness −14.1 to −14.5 LUFS everywhere (matches the kit's −14 LUFS target).
- Cue pattern worth copying: **a hit on each visual event, no hit on plain captions**: type-card change, window/card entry, strike line, brand sting, reveal.
- Client rule (memory): mature, low cinematic hits, no chimes, no bubbly pops. So translate: pops → soft mechanical clicks, whooshes → short low swishes, chimes → none, brand sting → low braam.
- Verify with `earshot` before reuse: `timeline` (what happens when) → `describe` (what it is) → `realness`.

## 6. Tool stack used for this analysis (cheap-first)
`yt-dlp` (download, no cookies needed) → `ffprobe/ffmpeg` (3 fps timestamped contact sheets, ebur128, scene detect) → local `mlx-whisper` via `uv run --with mlx-whisper ~/.agents/scripts/transcribe_hinglish.py` (word timestamps, $0) → `librosa` (tempo/onsets; weak) → `earshot timeline` on one reel (heavy output, tags unreliable, so not used further). I did not use the paid VLM or MCP video analysers to keep credits at zero.
Remake stack: Remotion (kit `remotion/V2.tsx`), `rembg`, ffmpeg scripts in `scripts/`, Whisper word JSON for captions.

## 7. Reusable component list (add to Remotion kit V3)
1. `KeywordCaption` (tiny chunk + one hero word, blur-in, position override).
2. `TypeCard` (two palettes + word-cycle).
3. `SplitScreen` (top screen-zoom, bottom rounded presenter inset).
4. `TornWindow`, `ObjectCard` (rounded-square with label chip), `SelectionBox`.
5. `Chip + SerifEmphasis` (indigo-chip style, TRON accent).
6. `DefinitionCard` (italic serif title + dictionary line + clip-art).
7. `Annotation` (highlighter + hand-drawn ellipse), `ProgressBar`, `IrisWipe`, `ShapeWipe`, `PageCurl`.
8. `ScreenFX` (moiré/dot-grid + tilt) and `MonoCaption`.
9. `KineticScene` registry (12 presets, no repeats) + `RevealGrid`.
10. `BrandSting` (ink-stroke → mark → focus-pull → brush highlight).

## 8. Suggested next step
Pick which of the three formats to prototype first for TRON, using an existing Rohil clip: (a) **12-style** locked A-roll + inserts, (b) **11-style** concept explainer in 3 colours, (c) **10-style** AI-story news reel. I recommend (a) for speed and brand fit.
