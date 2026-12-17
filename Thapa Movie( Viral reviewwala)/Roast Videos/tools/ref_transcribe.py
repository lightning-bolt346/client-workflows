#!/usr/bin/env python3
"""Robust transcript for roast references (English/Hinglish voiceover + Hindi film audio + music).
Run with the mlx-whisper tool python:
  ~/.local/share/uv/tools/mlx-whisper/bin/python ref_transcribe.py <out_dir> <video1> [video2 ...]
Fixes the repetition loops of the CLI defaults: temperature fallback, compression-ratio check, no carry-over between windows,
hallucination guard on silence, language auto-detected per file. Writes <stem>.segments.tsv (start end text) and <stem>.words.json.
"""
import json, sys, pathlib, mlx_whisper

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for v in sys.argv[2:]:
    p = pathlib.Path(v)
    r = mlx_whisper.transcribe(
        str(p), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=True,
        temperature=(0.0, 0.2, 0.4, 0.6), compression_ratio_threshold=2.0, logprob_threshold=-1.0, no_speech_threshold=0.5,
        condition_on_previous_text=False, hallucination_silence_threshold=2.0,
        initial_prompt="Indian English and Hinglish movie roast, Roman script. Words: bhai, yaar, matlab, Kabir Singh, Preeti, Shahid Kapoor, Sandeep Reddy Vanga.",
        verbose=None)
    (out / f"{p.stem}.words.json").write_text(json.dumps(r, ensure_ascii=False))
    with open(out / f"{p.stem}.segments.tsv", "w") as fh:
        for s in r["segments"]:
            fh.write(f'{s["start"]:.2f}\t{s["end"]:.2f}\t{s["text"].strip()}\n')
    print("done", p.stem, r.get("language"), len(r["segments"]), flush=True)
