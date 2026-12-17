#!/usr/bin/env python3
"""Local transcript (mlx-whisper, nothing leaves the Mac) of short film-audio chunks, to find quotable dialogue.
  ~/.local/share/uv/tools/mlx-whisper/bin/python tools/film_ftx.py OUT.json OFFSET_FILM_S CHUNK.wav
Prints segments as film-time (OFFSET + chunk time)."""
import json, sys
import mlx_whisper
out, off, wav = sys.argv[1], float(sys.argv[2]), sys.argv[3]
r = mlx_whisper.transcribe(wav, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=False,
                           condition_on_previous_text=False, temperature=(0.0, 0.2, 0.4), compression_ratio_threshold=2.2,
                           initial_prompt="Hindi film dialogue, Kabir Singh, college, dean, Preeti, Shiva.")
json.dump(r, open(out, "w"), ensure_ascii=False)
for s in r["segments"]:
    t = off + s["start"]
    print(f"{int(t//60)}:{t%60:05.2f}  ({s['end']-s['start']:.1f}s) {s['text'].strip()}")
