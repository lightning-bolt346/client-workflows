# Roast Edit Playbook: how to cut a funny "Revisit"-style video

Built from four Only Desi "The Revisit" videos (notes 01-04 in this folder). This is the master doc: process, devices with specs, joke mechanics, sound rules, meme/SFX library, QA. It is for the Kabir Singh roast and for any roast after it.

**How sure is each statement?** Tags used below:
- **[measured]** counted or timed from the four references.
- **[seen]** observed in the contact sheets (2 fps) but not measured.
- **[rec]** my recommendation, standard editing practice, not proven by the references.
- **[unverified]** from my memory of meme/SFX culture. My knowledge runs to about June 2026; I cannot know what trended July-December 2026. Check before use (see section 9).

Coverage: picture seen at 2 fps was about 94% (Kabir Singh, all except the sponsor read), 99% (Andaaz), and 100% (Main Hoon Na, Dhadkan). Sound was analysed by transcript, silence and loudness measurements. I did not listen to every SFX, so SFX names are inferred unless stated.

---

## 1. What this video is (and is not)

| A review | A roast / "Revisit" |
|---|---|
| Explains the film and gives a verdict | Retells the film so its flaws become the jokes |
| Picture supports the voice | Picture argues with the voice (irony), or replaces it (the clip is the joke) |
| Pacing set by the explanation | 18-28 cuts per minute, a graphic device roughly every 30-60 s on average [measured, from logged devices], with long plain stretches in between |
| The narrator states the opinion | The audience should discover the joke half a second before the narrator names it [rec] |

The one-sentence rule from all four: **say something plain, show something that makes it ridiculous, then get out of the way.**

---

## 2. Reference numbers [measured]

| | Kabir Singh | Andaaz | Main Hoon Na | Dhadkan |
|---|---|---|---|---|
| Length | 12:43 | 8:26 | 7:25 | 8:42 |
| Cuts | 361 | 217 | 133 | 168 |
| Cuts per minute | 28.4 | 25.7 | 18.0 | 19.3 |
| Median shot | 1.62 s | 1.8 s | 1.76 s | 2.3 s |
| Face-cam | Intro only (0:04.5-2:48, sponsor read inside) | None | None logged | None logged |

Reading these: roasts run at 18-28 cuts a minute. The faster ones (Kabir Singh, Andaaz) use more graphics. The slower ones (Dhadkan) lean on longer clips with built-in rhythm. Our target: **22-26 cuts a minute** in the montage, with deliberate slow patches for the "clip is the joke" moments [rec].

Cuts and audio: 51% of cuts in Kabir Singh land within one frame of an audio onset, median offset 36 ms [measured]. In practice: cut on a voice onset or a bed accent, not on a visual grid.

---

## 3. The editor's process (step by step)

1. **Lock the voiceover.** The raws already contain the script, and a first-pass transcript of all 11 is in `02_transcripts/` (`NN.words.json` word timestamps, `NN.srt`, `NN.txt`). It is a machine draft: Hindi comes out in Devanagari with English words in Latin letters, and some Hinglish words are misheard, so check it against the client's written script if there is one. Re-run with `tools/raw_transcribe.py`, not `~/.agents/scripts/transcribe_hinglish.py` (that script forces English and garbled these raws: gibberish, loops, empty output). Do not start picture work until the script is final [rec].
2. **Tag each sentence** as one of: Setup (plain fact), Turn (the "but"), Punch (the laugh), Tag (a quick second laugh after the punch). Only Punch and Tag get devices.
3. **Pick a job for each Punch** from the matrix in section 5. One job per punch; two devices on one punch usually kills it [rec].
4. **Find the clip.** Search the film for the noun in the line. For a full film this needs an index (transcript + scene cuts + thumbnails). Proposal in section 10.
5. **Build the joke sheet** (template in section 11) before touching the timeline.
6. **Rough cut:** voiceover + bed only. Check the rhythm with no picture.
7. **Picture pass:** film clips, 0-0.5 s after each key word [measured, Kabir Singh].
8. **Graphics pass:** one device per Punch. Count them (target in section 4).
9. **Sound pass:** silence first, then SFX. Section 7.
10. **QA** (section 12), then export.

---

## 4. Device catalogue with specs

Durations are what I measured or read off the sheets. Colours are what I saw. Position is where it sat in frame.

| Device | Spec | Seen in | Tag |
|---|---|---|---|
| Disclaimer cards | 2 cards, about 2 s each, white on black (or one red card) | Kabir Singh, Andaaz | [measured] |
| Tone gate ("NOT FOR KIDS") | 2-4.5 s. Red words stacking one by one over a blurred face-cam, or yellow on red | Kabir Singh 2:46, Andaaz 0:06 | [measured] |
| Chapter lower-third | Red glitch text, about 4.5 s, fades through the shot | Kabir Singh 0:04.5 | [seen] |
| Cut-out head sticker | Head cut-out with no frame, bottom-left, holds about 5 s | Kabir Singh 0:09.5 | [seen] |
| Word sticker | Logo or icon for about 1 s, exactly on the word | Kabir Singh 3:05 (Cocomelon) | [seen] |
| Brand-logo stickers on heads | 3-5 s | Andaaz 3:31 | [seen] |
| Punch-in | Digital zoom about 2x for one shot, then back, on the punchline word | Kabir Singh 0:15.5, 0:42.5 | [seen] |
| Title slam | 3 s, red on black in the film's own title style, with a clipped sub-bass boom | Kabir Singh 3:07 | [seen] + boom [measured] |
| Catchphrase card | White card, one red word, 1-1.5 s | Kabir Singh 3:16.5 | [seen] |
| Mock credit | 2 s, in the film's credit style | Kabir Singh 3:25.5, Main Hoon Na 6:56.5 | [seen] |
| Burned subtitle | White bold bottom (Kabir Singh), or yellow all-caps with ENG/HIND prefixes (Dhadkan) | Kabir Singh 6:13, Dhadkan 7:48 | [seen] |
| Arrow | Red or yellow, 1-2.5 s | Main Hoon Na 0:47.5, Andaaz 1:19 | [seen] |
| Ellipse | Red ellipse around a detail, held up to about 14 s so people can read | Main Hoon Na 6:42 | [seen] |
| Counter | 1-7 top-right, ticks with each bullet, about 5 s total | Main Hoon Na 0:37.5 | [seen] |
| Title chips | Orange chips with song or character names, 2-3 s | Andaaz 2:22 | [seen] |
| Floating labels | Text labels floating over heads, about 4 s | Andaaz 2:31 | [seen] |
| Picture-in-picture | About 1 s inset | Andaaz 3:42.5 | [seen] |
| Fake UI | iMessage-style bubbles that rewrite a line, about 16 s | Andaaz 7:47 | [seen] |
| Time card | About 1.5 s, cartoon-narrator style | Main Hoon Na 5:49.5 | [seen] |
| Fake end card | Plain white small caps, 2.5 s | Main Hoon Na 6:34 | [seen] |
| Supercut | About 19 s of one repeated film moment | Main Hoon Na 1:03 | [seen] |
| Mosaic / collage | 1.5-3.5 s, black gaps | Dhadkan 2:33.5, Andaaz 1:15 | [seen] |
| CRT-TV frame | About 3 s | Dhadkan 0:11 | [seen] |
| Meme template from film cut-outs | About 5 s, two captions on black | Kabir Singh 8:46 | [seen] |
| Parody title / logo | 2.5-3.5 s | Kabir Singh 12:27.5, Andaaz 8:07.5 | [seen] |
| Black beat | 0.3-2 s | Kabir Singh, Andaaz | [measured] gaps 0.3 / 0.85 s, [seen] 1-2 s |
| Reaction sticker | Character or animal sticker slides in from a frame edge, holds 1-1.4 s, 3 times in 12 s over film dialogue | Dhadkan 0:35, 0:40.5, 0:46.8 | [seen] |
| Evidence screenshot | White-page article or web capture, 1.5-2.5 s each, 3-4 in a row | Main Hoon Na 1:53.5 | [seen] |
| Fake meter | Bar graphic along the bottom of the film clip with a moving tick, about 4.5 s | Main Hoon Na 3:41 (a fairness-shade bar) | [seen] |
| Red X stamp | Big red X over a face, 1 s | Main Hoon Na 4:48 | [seen] |
| Zoom-to-read | Digital zoom into a screen or document inside the film | Main Hoon Na 2:11 | [seen] |
| Vertical-clip cutaway | Portrait phone video, pillarboxed, 1.5-4.5 s, face blurred for privacy where needed | Main Hoon Na 2:20.5, Dhadkan 4:51.5 | [seen] |
| Split-screen with labels | Two stills side by side with small white captions, 1.5 s | Dhadkan 4:59.5 ("filter off / on") | [seen] |
| Cross-film cutaway | 1-4.5 s clip from a different film or show, often full-frame (no letterbox) | Kabir Singh 11:40, 0:45.5, Dhadkan 1:07.5, Main Hoon Na 4:40.5 | [seen] |
| Long black hold | 5 s of full black with the watermark layer still on | Kabir Singh 6:46.5 | [seen] |
| "Length is the joke" hold | 13-15 s of an empty or slow shot played uncut, narrator silent | Dhadkan 5:44.5 and 6:53.5, Kabir Singh 4:01 | [seen] |
| Off-air colour bars | SMPTE test pattern, about 1 s, as the last gag | Main Hoon Na 7:23 | [seen] |
| Logo sting / end screen | 12-15 s. Main Hoon Na: blurred poster face as a background, like icon at about 7:08, handle card from about 7:15. Dhadkan: teal screen with a handle card | All four | [seen] |

**Density:** in the stretches I logged, there are roughly 1-2 devices per minute, with 2-4 arrows/ellipses a minute in the annotation-heavy videos [seen, logged ranges only]. Treat that as a ceiling, not a target: every one of these is an exception to the rule "plain footage plus voice".

**Plain stretches are part of the design.** All four have long runs with no graphics at all: Dhadkan 2:48-4:12, 5:08-5:36 and 6:32-7:28; Andaaz 5:08-6:32; Kabir Singh 6:15-7:45, 9:15-10:00, 10:30-11:00 and 11:15-12:00 [seen]. That is film footage cut on the narration (0.5-3.5 s shots) and nothing else. The devices work because the stretches around them are plain. Do not decorate every sentence.

**Style rules from the references:** flat colours (red, yellow, orange, white), heavy sans-serif, no drop shadows, no gradients, nothing animated for longer than it takes to read. Annotations are drawn to be obvious, not pretty [seen].

---

## 5. Joke mechanics: job, device, sound

| Job (what the joke needs) | Device | Sound | Timing | Evidence |
|---|---|---|---|---|
| **Irony** (voice says good, picture shows bad) | Clip arrives after the noun | Usually none. Optional small pop | Clip starts 0-0.5 s after the word | Kabir Singh [measured] |
| **The clip is the joke** | Hold 3-13 s, voice silent | Film audio up, bed down or out | Pre-roll 0.2-0.4 s of silence, clip on its first syllable, out on the punch word, 0.3-0.5 s beat before voice resumes [rec] | Kabir Singh fight 13 s, Dhadkan 9 s [seen] |
| **Beat before the punchline** | Black frame or held frame | Tape-stop on the bed, or error stinger then silence | Gap 0.3-0.85 s, right BEFORE the line [measured] | Kabir Singh 3:48.65, 4:20.9, 5:05.55 |
| **Word gag** | Sticker for 1 s on the word | Pop or boing [rec] | On the word | Kabir Singh 3:05 |
| **Title slam** | 3 s card | Clipped sub-bass hit | On the card's first frame | Kabir Singh 3:07 [measured] |
| **Rule of three** | Same sentence shape x3, one clip each (3-4 s), then the target | None needed | See Dhadkan note 04 | Dhadkan 4:20 [measured gaps] |
| **Repetition** | Uncut clip or a supercut | Film audio | Never trim the repeats | Main Hoon Na 1:03, Dhadkan 6:23 |
| **Annotation** | Arrow, ellipse, counter | Optional tick or ding [rec] | Arrow lands on the key word | Main Hoon Na, Andaaz |
| **Fake ending, then interrupt** | End card, then rewind | Rewind noise (section 6) | Card 2.5 s, then interruption | Main Hoon Na 6:34-6:56 |
| **Callback** | Replay an earlier clip | Same sound as the first time | Plant early, pay off 4-6 min later | Andaaz 1:42 / 8:11 |
| **Running gag** | Same phrase, black beat each time | Silence | 3 times in 8 min | Andaaz [seen] |
| **Fake UI** | Chat bubbles | Message pings [rec] | Each bubble 1-2 s | Andaaz 7:47 |
| **Self-censor** | Black beat 2 s | Silence or bleep [rec] | On the risky word | Kabir Singh 11:05 |
| **Parody title/credit** | Card in the film's own style | Stinger | Close of a section | Kabir Singh, Andaaz |
| **The length is the joke** | A slow or empty shot (a distant runner, a long monologue) played uncut, 13-15 s | Film audio, bed out | Narrator says one setup line, then nothing | Dhadkan 5:44.5, 6:53.5 |
| **Evidence insert** | White-page screenshot, 1.5-2.5 s | Optional click or pop [rec] | As the claim is spoken, one screenshot per claim | Main Hoon Na 1:53.5 |
| **Fake meter** | Bar along the bottom with a moving tick | Optional tick or beep [rec] | Runs while the narrator makes the point, about 4.5 s | Main Hoon Na 3:41 |
| **Reaction sticker over film dialogue** | Sticker slides in from a frame edge, 1-1.4 s, repeated 2-3 times | Film dialogue keeps playing | On the cringe line | Dhadkan 0:35-0:48 |
| **Real-life match-cut** | Vertical phone clip against the film's scene, 1.5 s | None | On the matching gesture | Dhadkan 4:51.5 |
| **Contrast cutaway** | 4.5 s clip from another film | Its own audio or none | At the "before this film" line | Kabir Singh 11:40 |
| **Go dark on the sensitive scene** | 5 s black, watermark layer still on | Unverified (silence or film audio) | After the narrator names what the scene is | Kabir Singh 6:46.5 |
| **Three-step ending** | Fake end, interruption (rewind), colour bars | Tape rewind, then silence | Over about 50 s | Main Hoon Na 6:34-7:24 |

---

## 6. Rewind and fast-rewind

What the references show: one clean rewind gag (Main Hoon Na 6:40, described in note 03). I did not find more in the sheets. Coverage is near-complete, but a rewind shorter than about 1 s would show as only one or two frames at 2 fps and could have been missed, so treat this as a floor, not a count.

Build recipe [rec]:
1. Trigger the rewind on a voice cue ("wait, go back"). Voice stops, then the rewind starts.
2. Take the last 1-3 s of the clip, reverse it, play it at 4-8x. In ffmpeg: `reverse,setpts=PTS/6` for video and `areverse,atempo=2,atempo=2,atempo=1.5` for audio (the `reverse` filter holds every frame in memory, so keep the snippet to a few seconds). Pre-render the snippet and place it as a normal clip.
3. Overlay a small "REW" mark and a light scanline or noise layer for 0.4-0.8 s.
4. Add a tape-rewind sound for the same length.
5. Land at normal speed on the moment, then put the annotation on it (ellipse, arrow) and give the audience time to read it.

Fast-forward to skip a boring stretch works the same way at 8-16x, kept to about 1 s [rec]. Use it so the video does not get longer for the sake of one callback.

---

## 7. Sound: rules

**Voice and film dialogue** [mostly rec, partly measured]
- In normal montage, film audio is muted and the voice carries it. Film audio only comes up when the clip is the joke.
- In the transcripts, film-clip stretches show as gaps in the narrator's speech: 3-4 s (Dhadkan callbacks), about 9 s (Dhadkan repeated name), 11 s (Kabir Singh cross-reference), 13 s (Kabir Singh fight) [measured].
- Never talk over a film line you want heard. If the line is hard to catch (mumbling, noise, thick accent) burn in a subtitle (Kabir Singh 6:13) [seen].

**Music bed** [measured unless noted]
- One continuous beatless funk or "corporate" loop with vocal chops under nearly all of Kabir Singh.
- Bed level: about -16 LUFS short-term in the places where the voice stops; whole video about -14 LUFS integrated. The bed is audible, not hidden.
- Change the bed at chapter changes. The clearest case is a trap beat for about 9 s (3:22-3:31).
- Duck the bed 6-10 dB under any hit SFX for about 0.5 s [rec].

**SFX placement** [rec]
- Silence first. Lay the voice and the bed, listen, and then ask for each SFX: what does this add that a gap would not?
- Land each SFX within one frame of its visual (the 36 ms median in the references is the bar to hit).
- A graphic pops on the same frame as its sound, not after it.
- Keep the loudest hit well below clipping (peaks no higher than -6 dBFS) so the whole mix stays at the voice's level [rec].
- Do not reuse the same SFX for more than three beats a video. The ear notices the third time.

**What I measured about stingers**
- Kabir Singh 5:05.55: a glitch/error-buzz stinger just before a 0.85 s silence. My notes record it as a sharp spike (+49 dB against the quiet gap that follows). I did not re-measure it for this doc.
- Kabir Singh 3:07: a short, clipped sub-bass boom with the title slam.

---

## 8. Meme and SFX library (2016 onwards), by the job they do

Use this as a menu. It is **[unverified]** against live trends and it mixes global and Indian items. Licence note after the tables.

### SFX that do a job
| Job | Candidates |
|---|---|
| Punchline hit / reveal | Vine boom (about 2015 onwards), cinematic impact, bass drop, soap-opera "dun dun DUNNN" stinger |
| Disbelief / judgement | "Bruh" (about 2017), record scratch with freeze-frame, sad trombone, a short "huh?" |
| Cringe / fail | Windows-style error ding, Roblox-style "oof" (about 2017-2022), a short glitch |
| Awkward silence | Crickets, rimshot (ba-dum-tss), sitcom "awww" or audience groan |
| Fake sad | Sad violin, sad piano sting |
| Hype / mock hype | Airhorn (about 2015-2017 era), crowd cheer |
| Transition | Whoosh, swoosh, camera shutter (for a "caught you" freeze), page flip, typewriter |
| Digital / UI | Message ping, notification pop, camera click, bubble pop, cash register |
| Stop-down | Tape-stop on the music bed (the measured gaps in section 5) |
| Rewind | Tape-rewind whirr |

### Visual meme formats that work on film footage
- Freeze-frame with a red circle or arrow and a caption.
- "Me during X / me doing X in the bathroom" template (Kabir Singh 8:46 [seen]).
- Floating labels (science-diagram labels over heads, Andaaz 2:31 [seen]).
- "N years later" or cartoon time card (Main Hoon Na 5:49.5 [seen]).
- A 2-3 s hashtag card in the film's catchphrase (Kabir Singh 12:13 [seen]).
- A trending challenge tag borrowed for one shot (Main Hoon Na 1:44 [seen]). The format's date is part of the joke, so use one that is live now.
- Fake chat UI, fake app notification, fake subtitle, fake end card.

### Indian audio and reference memes (evergreen first)
These are well known in Hinglish-speaking audiences [unverified for 2026]:
- **Evergreen film dialogue:** Hera Pheri lines, Sholay's "kitne aadmi the", Mogambo, Om Shanti Om's "picture abhi baaki hai". Safe for almost any age band.
- **Early-2020s internet:** "Rasode mein kaun tha" (2020), "Pawri ho rahi hai" (2021), the Binod meme (about 2020).
- **Film-adjacent for this job:** Pushpa's catchphrase era (late 2021), Animal's entry-song dance (December 2023). Animal is by the same director as Kabir Singh, which makes it the natural modern bridge, and the Only Desi reference already uses an "SRV Universe" joke.
- **Global Gen-Z vocabulary that Indian audiences share:** sigma and phonk edits (about 2022-2023), "NPC" bits (about 2023), "aura points" (about 2024), "chill guy" and "Moo Deng" (late 2024), Italian brainrot characters (2025). I am less sure how much of the 2025 items has already aged out by December 2026.
- **Warning on Gen-Alpha slang** (skibidi, rizz, gyatt): it dates a video fast and can read as trying too hard. Use sparingly, and only if the line is already a joke on the slang itself [rec]. Worth asking the client who the audience actually is (age band) before leaning on any of this section.

### Licence note (matters on a monetised channel)
- Ripped meme audio (YouTube, Instagram) is the usual cause of claims on a monetised channel. Prefer a licensed library. An Epidemic Sound connector is available in this setup for searching licensed SFX (I have not tried it; downloads would need your OK, and it may depend on the channel's own subscription). `earshot make` and `sfx_render` generate sounds locally with no licence issue, but they are not "the meme".
- Whatever gets used, run it through earshot `describe` before placing it (per the standing rule: check every SFX).

---

## 9. Freshness check for the 2026 items

Everything tagged [unverified] above should be spot-checked before it goes into a cut. Options: the `last30days` skill (what is trending now), vidIQ's trending tools (installed here, not used yet), or simply asking the client's editor which 5-6 formats their audience was using this month. I have not done this check.

---

## 10. Proposed tooling (not built yet)

Per the standing rule that the user's methods go into the platform, this should live in the autopilot rather than be redone by hand each time:

1. **Film index:** transcribe the film (the same Python-API settings as `tools/ref_transcribe.py`, because the CLI loops on film audio), scene-detect, thumbnail at 1 fps, then a `find "word"` command that returns timestamps and a contact sheet.
2. **Joke sheet generator:** transcript in, tagged sentences out (Setup/Turn/Punch/Tag), with a column for the device and a column for the clip.
3. **Annotation kit:** the arrow, ellipse, counter, chip and label graphics as reusable components.
4. **Rewind snippet tool:** takes a time range and returns the reversed, sped-up clip.

Say the word and I'll scope any of these.

---

## 11. Joke sheet template

| Time (VO) | Line (gist) | Tag | Job | Clip / graphic | SFX | Notes |
|---|---|---|---|---|---|---|
| | | Setup / Turn / Punch / Tag | See section 5 | Film timecode or graphic name | Name, offset in frames | |

---

## 12. QA checklist before export

- [ ] Every Punch has exactly one job and one device.
- [ ] Every SFX was checked with earshot `describe` and sits within one frame of its visual.
- [ ] No unintended flashes (A-roll or black frames) at cuts. Black beats are intentional and listed.
- [ ] Every "clip is the joke" moment has no voice over it, the bed is down, and the clip runs to the punch.
- [ ] Count: graphics per minute within the ceiling in section 4; no single SFX used more than three times.
- [ ] Sensitive footage handled: use a black beat or blur rather than the film's most graphic frames. The Kabir Singh reference does this itself (11:05 and the 5 s black at 6:46.5). Strong assault or nudity frames risk age-restriction or demonetisation [rec].
- [ ] Mix: voice about -14 LUFS integrated, bed under it, nothing clipping.
- [ ] No Only Desi brand marks: their watermark, circle logo, "Revisit" name and sign-off line are theirs. We need our own.

---

## 13. Do not copy

Copy the grammar (cards, arrows, beats, callbacks), not the content. Their jokes, their watermark and logo, their series name and their sign-off are Only Desi's. We make our own versions of each.

---

## 14. Questions for the user

1. **Answered by the client's editing doc (`docs/KABIR SINGH editing doc.docx`):** the video is about 50% face camera and 50% film B-roll, Hinglish, a stand-up-comedian roast, about 12 min. The doc also asks for reaction shots to be recorded separately (deadpan, shocked, one eyebrow, looking away, fake-serious, holding back laughter). I still have not looked at the raw pictures, only their audio, so I have not confirmed that the 11 raws show the face.
2. **Answered:** Hinglish-led (the doc says "Hinglish"; the script is Hinglish).
3. **Answered:** about 12 min. The 11 raws are 7.9 min (471.7 s) of narration, so about 4 min is film clips and gags with no narration.
4. SFX source: licensed library only, or is ripped meme audio acceptable to the client?
5. Does the client have a colour and font set for the arrows, chips and cards, or should I propose one in a `VIDEO.md` for this video?
6. A sponsor slot in the intro, as in the Kabir Singh reference?
7. Do you want a short listening pass with earshot on the key moments (the stingers, the 5 s black at Kabir Singh 6:46.5, the title-slam boom)? Picture coverage is done, but I have not heard the SFX, only measured them.
