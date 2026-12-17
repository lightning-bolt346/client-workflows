# Editing craft for commentary long-form (YouTube)

## 1. Pace and rhythm
- The face is the anchor; the edit is invisible. Something changes every 3 to 5 s (framing, label, poster, B-roll), but let emotional beats and key questions breathe (5 to 7 s, no B-roll over the key sentence).
- Jump cuts: alternate two framings (100% / 110 to 115%, re-centred on the eyes) on sentence changes or removed pauses, so a cut reads as a camera change. Use a third framing (125%+) only for punchlines and strong opinions, 1 to 2 per section.
- Pause removal: remove breaths and dead air, but keep the rhythm of speech. Never cut mid-word. Pad ≥ 80 ms before an onset and ≥ 120 ms after a tail. Leave 2 to 4 frames of air before a punchline.
- Hook: start on the strongest line, mid-sentence energy, with no logo intro. Teaser B-roll at 0.6 to 1.2 s per shot. A title card longer than 1.5 s at the start is dead air.

## 2. Matching visuals to words (the core skill)
For every beat ask: what is he claiming, and what picture proves or feels like it?
- Names an actor → that actor's best close-up (from the trailer index, `usable` shots).
- Describes a premise or plot point → that moment, or a neutral establishing shot if the moment would spoil.
- States a number or fact → his face plus a Fact label (credibility comes from him).
- Opinion, question or joke → his face, a punch-in, no B-roll. Only a reaction shot if it *is* the punchline.
- Compares two things → Split, or two posters flanking him.
- B-roll starts 2 to 4 frames before the key word and ends on a phrase boundary; start and end on movement, not static frames.
- Never: random "cool" shots, the same shot twice, shots with burned-in text or watermarks, fade frames (use `clean_in`/`clean_out`), letterbox bars (crop/zoom), late-trailer reveals.

## 3. Graphics
- Few, bold, readable at phone size. Hold text ≥ 2.5 s (≥ 0.3 s per word).
- One graphic system per video (DIRECTION.md). Consistent positions: names bottom-centre, facts lower third, posters left/right thirds, subscribe top-right.
- Motion feel by tone: snap (mass, comedy), smooth (default), elegant (serious, classic). Text animates in 6 to 10 frames, out 6 to 8. No bounce on serious topics. No glitch, spin or light-leak presets unless the brief asks.
- Full-screen cards are opaque from frame 0 (hard cut in). Overlays are transparent (alpha guard checks this).

## 4. Transitions
Hard cuts by default. A section or rank change gets a 4 to 6 frame dip to black, a whip, or a designed card with a soft whoosh and low hit. Never white flashes. Never a transition on every cut.

## 5. Sound
- Voice first: clean chain, loudness -14 LUFS integrated, TP ≤ -1 dBTP, LRA 3 to 8.
- Music: pick the track that leaves room for the voice (calm 300 to 3000 Hz band; earshot `describe`/`compare` to judge). Change beds with the section mood. Duck under speech; let it swell only where he pauses. Drop music to silence for 1 to 2 s before a big reveal.
- SFX: whoosh on card entries, a low hit on reveals, a click on pop-ups, ticks or drone for mystery. At most 1 accent per ~10 s on face sections. Never on top of the first word of a sentence. Choose every SFX with earshot (`rank` candidates against the description) and check the final mix with `earshot critique --video`.
- No film songs or score as a bed. Trailer audio off unless a line is quoted on purpose (`audio_db`), and then keep it short.

## 6. Colour
Natural skin. Face-cam: gentle contrast and a warm or neutral white balance; one look for the whole video. Trailers: as delivered, only exposure-matched; never re-grade studio footage heavily.

## 7. Copyright posture (YouTube)
Commentary leads; clips are short, muted, relevant, transformed (reframed, labelled, his voice over them). Official trailers, posters and press stills only. Claims ≠ strikes; log what gets claimed. Fair use and fair dealing are defences, not permissions. Epidemic music: make sure the subscription covers the client's channel (add the channel in the Epidemic account), or use YouTube Audio Library.

## 8. Captions and subtitles
Follow the brief. Default: keyword captions only on face sections (≤ 6 words, the key word highlighted), used consistently, plus full SRTs uploaded separately (Hinglish as spoken + English).
