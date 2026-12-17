#!/usr/bin/env python3
"""English-translation transcript with segment times of a short film-audio chunk (local mlx-whisper, task=translate).
  ~/.local/share/uv/tools/mlx-whisper/bin/python tools/film_ftx_en.py OFFSET_FILM_S CHUNK.wav [CHUNK2.wav OFFSET2 ...]"""
import sys, mlx_whisper
args = sys.argv[1:]
for i in range(0, len(args), 2):
    off, wav = float(args[i]), args[i + 1]
    r = mlx_whisper.transcribe(wav, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="hi", task="translate",
                               word_timestamps=True, condition_on_previous_text=False, temperature=(0.0, 0.2, 0.4),
                               compression_ratio_threshold=2.2)
    for s in r["segments"]:
        ws = [w for w in s.get("words", []) if w["word"].strip()]
        if not ws:
            continue
        a, b = off + ws[0]["start"], off + ws[-1]["end"]
        print(f"{int(a//60)}:{a%60:05.2f} - {int(b//60)}:{b%60:05.2f}  " + "".join(w["word"] for w in ws).strip())
