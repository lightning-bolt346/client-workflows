# Viral Reviewwala: long-form edit playbook
Built 2026-12-03 from: the reference (FlickVerse), the past editor's cut, the client's brief, and the channel's brand. Evidence: `reference/REFERENCE_NOTES.md`. Brand kit: `../channel assets and info/brand/`.

Channel: Hinglish movie reviews, trailer reactions, theories, OTT picks (Bollywood, South, Hollywood). Face-cam on a poster wall, 3 to 11 min, 16:9.

## 1. Folders
```
Long form/
  raw videos/        INBOX: client drops face-cam here
  projects/<YYYY-MM-DD_slug>/   one folder per video, copied from _TEMPLATE
     01_raw  02_research  03_assets/{trailers,posters,stills,cast,articles,graphics}
     04_audio/{music,sfx,vo}  05_edit/{remotion,edl}  06_renders/{proxy,frames,qa}  07_export
  export/            final masters + SRT + thumbnail for the client
  reference/         ref_youtuber, past_editor, REFERENCE_NOTES.md
```
Every asset gets a line in `02_research/sources.md`: file, URL, owner, licence.

## 2. The look in one paragraph
A friend recommending films, fast but never frantic. His face is the anchor. It alternates two framings and is decorated with posters, names and numbers instead of being replaced by them. Trailer shots appear only when they show what he is saying, are cut clean (no fade frames, no watermark, no bars), and are silent under his voice. Graphics are bold, on brand (red/yellow/black, condensed caps), and few. Hard cuts carry the edit; a transition only marks a new chapter.

## 3. Rules (numbers are the spec)
| Area | Rule |
|---|---|
| Hook (0 to 15 s) | Start on his face, mid-energy, no logo. Use 2 to 4 teaser beats with flash B-roll of 0.6 to 1.2 s each, then the title over face-cam (max 1.5 s full-screen) |
| Face-cam framing | Two framings: A = 100% (head room kept), B = 112%, centred on the eyes. Switch on every sentence change or removed pause. Use C = 125% only for punchlines and strong opinions (1 to 2 per entry) |
| Visual change | Something changes every 3 to 5 s: framing, label, poster, B-roll. Allow up to 7 s on an emotional beat or a key question (no B-roll over the key sentence) |
| Pause removal | Cut breaths and dead air over 250 ms; keep a 2 to 4 frame handle after the last syllable. Never cut mid-word |
| B-roll | 1.5 to 4 s per shot, matched to the exact words (see section 5). Trailer audio off. Crop past watermarks and letterbox bars. Trim inside fades |
| Name/film cards | Reference style: cut-out poster or photo on the left or right third beside his face (never covering it). Name label in Anton caps, yellow #F7D34C with a dark outline, bottom-centre, 6 to 8 frame slide-up with an underline swipe. Hold at least 2.5 s |
| Numbers / facts | Small lower-centre label (₹, ratings, dates) in Oswald on a dark plate |
| Rank format (list videos) | Rank card 0.8 to 1.0 s: red numeral + title + genre chips. Same template every time. Countdown strip once, after the hook |
| Captions | Default: keyword captions on face-cam sections only, max 6 words, the key word in yellow, consistently throughout. Full subtitles go in an uploaded SRT, never burned in |
| Transitions | Hard cuts by default. Rank or chapter change: 4 to 6 frame dip to black, or a whip. Banned: white flashes, glitch, spin and light-leak presets |
| Motion | Ken Burns on stills, 100→108% over the shot, ease-in-out. Text moves 6 to 10 frames. No bounce on serious films |
| Colour | Natural skin. Face-cam: gentle contrast curve, warm whites (his room is warm). Trailers: leave as delivered; only match exposure |
| Tone by genre | Crime/serious: slower cuts, low drone or silence. Comedy: playful pluck, quicker punch-ins. Mass/action: bolder hits, but voice still on top |
| CTA | First subscribe ask after the first value beat (about 1:30 to 2:00), as a small top-right pop-up with a soft click. Never over his face |
| End | Last line on his face, then a 15 to 20 s end screen: dark brand background with safe zones for 2 video elements + a subscribe element; fade to black (never to white) |

## 4. Sound
- **Voice first.** Cleanup chain: high-pass 80 Hz, gentle de-noise only if the noise floor is above -50 dB, de-ess, light compression (3:1), loudness to target.
- **Targets (master):** -14 LUFS integrated, true peak ≤ -1.0 dBTP, LRA 5 to 8 LU (no squashing like the old cut's LRA of 2).
- **Music:** -22 to -26 dB under the voice, sidechain-ducked. One bed per entry/mood; change beds on rank cards. Let it drop out entirely for 1 to 2 s before big reveals (silence is a tool).
- **SFX:** whoosh on rank cards, a soft low hit on reveals, a click on pop-ups, ticks/drone for mysteries. Max 1 accent per 10 s. Every SFX is chosen and checked with `earshot` before it ships.
- **Sources (in order):** 1) YouTube Audio Library (no claims on YouTube; download in YouTube Studio), 2) earshot's built-in bank and synthesis (generated, no licence issues), 3) Freesound CC0 and Mixkit for SFX, 4) Pixabay music only after checking the track page for a Content ID note (some uploaders register tracks). Paid libraries (Epidemic, Artlist) only if the client subscribes and whitelists his channel. Never use film songs or background score as a bed.

## 5. Matching visuals to words (the core skill)
1. Transcribe: `vtrans` (whisper-large-v3-turbo, word timestamps, romanized Hinglish).
2. Split the transcript into beats (one claim or idea each). For every beat, write in `05_edit/edl/beats.csv`: time, words, intent (inform / tease / joke / opinion / question), the visual and its source.
3. Index trailers: `scenedetect` gives a shot list, 1 still per shot, and a contact sheet; tag each shot (who, action, mood, spoiler risk).
4. Pick by meaning, not by "looks cool":
   - Names an actor → that actor's best close-up.
   - Describes a plot point → that moment, or a neutral shot of the setting if it would spoil.
   - States a fact or number → his face plus a fact label.
   - Opinion or question → his face, punch-in, no B-roll.
   - Joke → his face (reaction), with a quick B-roll only if it *is* the punchline.
5. Cut B-roll on his words: the shot starts 2 to 4 frames before the key word and ends at a phrase boundary.
6. Spoiler check: no reveals, deaths or twists from late in a trailer unless the video is a spoiler review.

## 6. Copyright: reduce risk, no guarantees
- His commentary leads; trailer clips are short, illustrative and muted (audio is the main Content ID trigger).
- Official trailers, posters and press stills only. No pirated, leaked or cam footage, and no OTT screen recordings.
- Transform every clip: crop/reframe, labels, his voice over it, his face beside posters.
- Claims ≠ strikes. Log which film's footage gets claimed. Labels like T-Series, YRF and Disney claim fast. Fair use and fair dealing (India s.52(1)(a)) are defences, not permissions; the client makes the final risk call.

## 7. Delivery (YouTube)
| Item | Spec |
|---|---|
| Master | 3840x2160, same fps as the camera (expected 29.97 or 25; no conversion), H.264 High, CRF 16 or 45 to 60 Mbps, AAC 320k 48 kHz. Even with a 1080p camera we upload 2160p, upscaled with Lanczos: YouTube then streams it at its higher-bitrate 4K encode (VP9/AV1), which looks better even on 1080p screens. Also keep a 1080p master |
| Subtitles | `export/<slug>.hi-Latn.srt` (Hinglish as spoken) + `<slug>.en.srt` (English translation), uploaded separately |
| Chapters | Timestamps list for the description (from the beat sheet) |
| Thumbnail | 1280x720 in the channel's existing thumbnail style (his face + bold condensed caps + film art); not part of the edit unless asked |

## 8. Pipeline (per video)
1. `cp -R _TEMPLATE projects/<date_slug>`; move the raw into `01_raw`.
2. Ingest: `ffprobe` (fps, VFR check, colour), make proxies, `vtrans` for the transcript.
3. Paper edit: remove fluff and retakes in the transcript, then the beat sheet (section 5). Share the beat sheet with the client for approval when the script is long.
4. Gather assets: trailers (yt-dlp from official channels), posters/stills/cast (official), headlines (screenshot with the source visible). Log everything.
5. Build: cut the A-roll (frame-accurate, ffmpeg/EDL), lay B-roll, then graphics (Remotion components from the brand kit), then sound.
6. QA (section 9), then export, SRTs and chapters.

## 9. QA gate (must pass before delivery)
- [ ] `blackdetect` + white-flash scan: 0 unintended black or white frames
- [ ] `freezedetect`: no unintended freezes; the scene list shows no 1 to 2 frame orphan shots
- [ ] Every cut frame-stepped: no flash frames, no repeated frames, no audio clicks (1 to 2 frame audio crossfades)
- [ ] A/V sync checked at start, middle and end
- [ ] Loudness: -14 LUFS ±0.5, TP ≤ -1 dBTP, LRA 5 to 8; earshot critique on 3 sections (voice dominant?)
- [ ] All names, titles and numbers spelled and verified against sources
- [ ] No watermark or letterbox bars visible, no spoilers, end-screen zones clear for 20 s
- [ ] Stills exported at every graphic, plus one full watch at 1x on phone-size and desktop
