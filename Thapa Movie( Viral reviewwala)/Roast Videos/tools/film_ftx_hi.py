#!/usr/bin/env python3
"""Hindi transcript with word times of a short film-audio chunk (local mlx-whisper).
  ~/.local/share/uv/tools/mlx-whisper/bin/python tools/film_ftx_hi.py OFFSET_FILM_S CHUNK.wav"""
import sys, mlx_whisper
off, wav = float(sys.argv[1]), sys.argv[2]
r = mlx_whisper.transcribe(wav, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="hi", word_timestamps=True,
                           condition_on_previous_text=False, temperature=(0.0, 0.2, 0.4), compression_ratio_threshold=2.2)
for s in r["segments"]:
    ws = [w for w in s.get("words", []) if w["word"].strip()]
    if not ws:
        continue
    t = off + ws[0]["start"]
    print(f"{int(t//60)}:{t%60:05.2f}-{off+ws[-1]['end']:.2f}  " + " ".join(f"{w['word'].strip()}" for w in ws))
