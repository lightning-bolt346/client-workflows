#!/usr/bin/env python3
"""Transcribe the client's raw Hinglish voiceover clips locally (mlx-whisper, Apple Silicon, nothing leaves the Mac).
Run with the mlx-whisper tool python:
  ~/.local/share/uv/tools/mlx-whisper/bin/python raw_transcribe.py <out_dir> <video1> [video2 ...]

Why not ~/.agents/scripts/transcribe_hinglish.py: its "hinglish" mode forces language=en, which garbled the Hindi-heavy raws
(gibberish, repetition loops, empty output). Here the language is auto-detected (these raws come out as Hindi in Devanagari with the
English words kept in Latin), with temperature fallback, a compression-ratio check, no carry-over between windows and a hallucination
guard on silence. Skips a clip whose <stem>.words.json already exists, so a re-run only does what is missing.

Writes per clip: <stem>.words.json (full result, word-level timestamps), <stem>.srt (cues of at most 10 words / 4 s, built from the word
timestamps), <stem>.txt (the same cues, one per line, no timestamps).
"""
import json
import pathlib
import re
import sys

import mlx_whisper

# "written in Roman script" matters: tested on files 04/05/07, it keeps the English words in Latin letters (Hindi stays Devanagari);
# without it English words came out as Devanagari transliterations and one run lost the tail of file 04.
PROMPT = ("Hinglish voiceover for a Bollywood movie roast, written in Roman script. Words: yaar, bhai, matlab, Kabir Singh, "
          "Preeti, Shahid Kapoor, Sandeep Reddy Vanga, Shiva, dadi.")
MAX_WORDS, MAX_SECS = 10, 4.0


def ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean(text: str) -> str:
    """Make .srt/.txt readable (the raw result in .words.json is never altered).
    - A Devanagari character can be cut in half at a token boundary and decode to U+FFFD; show it as an ellipsis.
    - Humming or music can come out as one character repeated over and over; collapse 8+ repeats into a marker."""
    text = text.replace("�", "…")
    text = re.sub(r"(.)\1{7,}", r"\1[long sound]", text)
    return text.strip()


def cues(result: dict) -> list[tuple[float, float, str]]:
    """Group word timestamps into short cues; fall back to whole segments when a segment has no words."""
    out: list[tuple[float, float, str]] = []
    for seg in result.get("segments", []):
        words = [w for w in seg.get("words", []) if w.get("word", "").strip()]
        if not words:
            if seg.get("text", "").strip():
                out.append((seg["start"], seg["end"], clean(seg["text"])))
            continue
        cur: list[dict] = []
        for w in words:
            if cur and (len(cur) >= MAX_WORDS or w["end"] - cur[0]["start"] > MAX_SECS):
                out.append((cur[0]["start"], cur[-1]["end"], clean("".join(x["word"] for x in cur))))
                cur = []
            cur.append(w)
        if cur:
            out.append((cur[0]["start"], cur[-1]["end"], clean("".join(x["word"] for x in cur))))
    return out


def main() -> None:
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for v in sys.argv[2:]:
        p = pathlib.Path(v)
        marker = out / f"{p.stem}.words.json"
        if marker.exists() and marker.stat().st_size:
            print("skip", p.stem, "(already done)", flush=True)
            continue
        r = mlx_whisper.transcribe(
            str(p), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", word_timestamps=True,
            temperature=(0.0, 0.2, 0.4, 0.6), compression_ratio_threshold=2.0, logprob_threshold=-1.0,
            no_speech_threshold=0.5, condition_on_previous_text=False, hallucination_silence_threshold=2.0,
            initial_prompt=PROMPT, verbose=None)
        cs = cues(r)
        (out / f"{p.stem}.srt").write_text(
            "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(cs, 1)), encoding="utf-8")
        (out / f"{p.stem}.txt").write_text("\n".join(t for _, _, t in cs) + "\n", encoding="utf-8")
        (out / f"{p.stem}.words.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")  # written last = completion marker
        print("done", p.stem, r.get("language"), len(r["segments"]), "segments,", len(cs), "cues", flush=True)


if __name__ == "__main__":
    main()
