#!/usr/bin/env python3
"""QA table for the raw-video transcripts (stdlib only, read-only).
Run: python3 -I check_transcripts.py <transcripts_dir> <compress_report.jsonl>
Prints one line per <NN>.words.json: video length, where speech ends, segment and word counts, and flags
(EMPTY, REPEATED_LINE, GAP>5s, CHECK short speech, FAST words/s, MISSING .srt/.txt). It judges nothing: a human decides on flags.
"""
import collections
import json
import pathlib
import sys

d = pathlib.Path(sys.argv[1])
rep = pathlib.Path(sys.argv[2])
dur = {}
for line in rep.read_text().splitlines():
    if line.strip():
        r = json.loads(line)
        dur[r["key"]] = r["dur"]

print("file | video_s | speech_end_s | segs | words | flags")
for jf in sorted(d.glob("*.words.json")):
    k = jf.name.split(".")[0]
    r = json.loads(jf.read_text(encoding="utf-8"))
    segs = [s for s in r.get("segments", []) if s.get("text", "").strip()]
    words = sum(len(s["text"].split()) for s in segs)
    flags = []
    if not segs:
        flags.append("EMPTY")
    counts = collections.Counter(s["text"].strip().lower() for s in segs)
    worst = max(counts.values()) if counts else 0
    if worst >= 3 and any(n >= 3 and len(t) > 3 for t, n in counts.items()):
        flags.append(f"REPEATED_LINE x{worst}")
    gaps = [segs[i + 1]["start"] - segs[i]["end"] for i in range(len(segs) - 1)]
    if gaps and max(gaps) > 5:
        flags.append(f"GAP>5s ({max(gaps):.1f}s)")
    end = segs[-1]["end"] if segs else 0.0
    v = dur.get(k)
    if v and end < 0.6 * v:
        flags.append(f"CHECK speech ends {end:.1f}s of {v}s")
    if segs and words / max(end, 1.0) > 6:
        flags.append(f"FAST {words / max(end, 1.0):.1f} words/s")
    wt = [(w["start"], w["end"]) for s in segs for w in s.get("words", []) if w.get("word", "").strip()]
    if wt:
        wgaps = [wt[i + 1][0] - wt[i][1] for i in range(len(wt) - 1)]
        if wgaps and max(wgaps) > 4:
            flags.append(f"WORD_GAP>4s ({max(wgaps):.1f}s at {wt[wgaps.index(max(wgaps))][1]:.1f}s)")
        if v and v - wt[-1][1] > 6:
            flags.append(f"TAIL_SILENT last word {wt[-1][1]:.1f}s of {v}s")
    if any(__import__("re").search(r"(.)\1{7,}", w.get("word", "")) for s in segs for w in s.get("words", [])):
        flags.append("LONG_SOUND (one character repeated 8+ times: humming/music; collapsed in .srt/.txt)")
    broken = sum(w.get("word", "").count("�") for s in segs for w in s.get("words", []))
    if broken:
        flags.append(f"BROKEN_CHARS x{broken} (shown as ... in .srt/.txt)")
    for ext in ("srt", "txt"):
        if not (d / f"{k}.{ext}").exists():
            flags.append(f"MISSING .{ext}")
    print(f"{k} | {v} | {end:.1f} | {len(segs)} | {words} | {'; '.join(flags) or 'ok'}")
