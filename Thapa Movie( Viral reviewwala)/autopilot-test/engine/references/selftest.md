# Self-test after changing lf.py or the gfx engine

1. Make a scratch project: `cp -R "<client>/Long form/_TEMPLATE" /tmp/lf_selftest` (or under the client's projects/_selftest; delete after).
2. Link any talking-head mp4 as `01_raw/cam.mp4` and any trailer as `03_assets/trailers/tr.mp4`. Put a PNG in `03_assets/gfx_public/logo.png`, a music WAV in `04_audio/music/bed.wav`, and two SFX (`earshot make "fast cinematic whoosh transition" -o ...`).
3. timeline.json with: 2 contiguous A-roll items (zoom 1.0 then 1.12), a `gap` with a RankCard over it, an A-roll item with `push`, 1 B-roll, a Label, a Fact and a Subscribe, a music bed and 2 SFX.
4. `lf build . && lf qa .`, then look at `06_renders/qa/cuts_sheet_*.jpg` and the `gfx_*.jpg` stills. Expected: PASS, picture frame count = timeline, overlays transparent (alpha_cover about 0.02), RankCard alpha 1.0, voice latency compensated (~25 ms), -14 LUFS.
5. `earshot critique 06_renders/audio/mix.wav`: no critical/major issue.
Verified 2026-12-03: 17 s 4K test built in 34 s on M6/16 GB.
