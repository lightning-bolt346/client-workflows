# Reference analysis (2026-12-03)

Method: every frame at 4 fps on contact sheets, full-res stills at key moments, scene-cut detection on every frame, black/white/freeze-frame detectors, EBU R128 loudness, earshot listening on 20 s mixes.

## A. Reference YouTuber: FlickVerse, "Flick the News 108" (12:42, 1.56M views)
File: `ref_youtuber/ref.mp4` (1920x960 2:1, 59.94 fps, -18.7 LUFS integrated, LRA 7.4)

| What | Measured |
|---|---|
| Shots | 182 in 12:42; median 2.35 s; 13 to 17 cuts/min after the intro |
| Intro | 0 s: 3 teaser headlines in 8 s, "let's talk one by one", then straight into story 1. No logo intro, no title card |
| Face-cam | Anchor ~65% of runtime. Jump cuts alternate 2 to 3 framings (wide / ~115% / ~130% tight) on sentence changes, so cuts feel like camera changes and hide removed pauses |
| Trailer B-roll | Full-screen, long holds (5 to 30 s) on the most spectacular shot; trailer audio removed, voice continues |
| Name/film cards | Picture-in-picture: 1 to 2 cut-out posters/photos flanking his face (left/right thirds), bold yellow comic-style caps label bottom-centre with dark outline, quick underline swipe. Stays 3 to 10 s while he talks |
| Numbers | Small white "₹1,517 Crores" label lower-centre on face-cam when he says a figure |
| Subtitles | None burned in |
| Transitions | Hard cuts only. No flashes, no whooshes on every cut |
| Music | Soft "confident/cool" bed under the voice at about 20 dB below it (earshot: speech 0.80, music 0.70, -20.9 LUFS on the clip) |
| End | Ends on face; no designed end screen |

Takeaway: simple, fast, voice-led. The edit is invisible; information arrives as labels and posters next to his face.

## B. Past editor: "8 Underrated Netflix Movies" FINAL (8:48)
File: `past_editor/8_Underrated_Netflix_Movies_FINAL.mp4` (1920x1080, 29.97 fps)

### Keep (what worked)
- Repeatable rank card: big red numeral + title + genre chips (on brand)
- 08→01 countdown strip on face-cam
- Cast lower-thirds on B-roll
- B-roll is relevant to the story (sand mining, police, courtroom)
- Keyword captions with a yellow highlighted word, sentence-level, on face sections

### Fix (measured problems)
| # | Problem | Evidence | Rule for us |
|---|---|---|---|
| 1 | Cut into the trailers' own fade-to-black, so frames blink dark mid-sequence | black frames at 20.96, 25.0, 211.0, 432.06, 432.49, 438.5 s (1 to 3 frames each) | Trim every trailer shot inside its first/last clean frame; run `blackdetect` on every render |
| 2 | 14 one-frame white flashes as transitions | 4.4, 15.7, 63.9, 120.7, 174.5, 249.4, 258.9, 293.6, 313.1, 335.6, 368.2, 419.6, 461.0, 518.5 s | No white flashes. Hard cut, a 4 to 6 frame dip to black, or a whip on rank changes only |
| 3 | "NETFLIX" watermark visible on every trailer clip, plus letterbox bars | stills at 28 s, 205 s | Crop or scale past the bug and bars (most trailers allow a 105 to 110% reframe) |
| 4 | Title card held ~8 s right after the hook (dead air) | 0:09 to 0:17 | Title card no longer than 1.5 s, or put the title over the face-cam |
| 5 | Face-cam is one static framing; face sections of 15 to 20 s with no change | sheet 6, 2:00 to 2:20 | Alternate 2 framings every sentence (100% / 112%), and add a label or poster every 4 to 6 s |
| 6 | Captions appear only in some sections | sheets 6, 16 | Either keyword captions throughout the face sections or none; decided per video and kept consistent |
| 7 | Mix too hot and squashed: -14.3 LUFS, LRA 2.0, music under the entire video (no moment drops below -40 dB) | ebur128, silencedetect | Voice -14 LUFS integrated with LRA 5 to 8; music -22 to -26 dB under voice; real silence before #1 reveal |
| 8 | Video ends fading to white; static 22 s end card | 8:26 to 8:48 | End on face, then a 20 s end screen (dark, branded, YT element safe zones) that fades to black |
| 9 | Subscribe pop-up at 0:34, before any value is delivered | still 34 s | First subscribe ask after the first entry delivers value (about 1:30 to 2:00) |
| 10 | Script order differs from the brief (#8 became Reporting Live) | sheets 1 to 2 | The recorded script is the source of truth; build the order from the transcript, not the brief |

## C. Client brief (`channel assets and info/instructions.txt`)
Written for video B. It is the client's taste for this format: friend-style recommendations, face as anchor, a visual change every 3 to 5 s, punch-ins of 105 to 112%, key-word captions only, mostly hard cuts, restrained SFX, natural skin, no spoilers, end-screen space. It agrees with the reference on almost everything, so we follow both.

## D. Client brand
See `channel assets and info/brand/brand.json`. Red #EA0F14, yellow #F7D34C, cream, black; condensed bold caps (Anton/Oswald style), yellow name labels. His set: poster-wall background, black band tee, DJI lav mic visible.
