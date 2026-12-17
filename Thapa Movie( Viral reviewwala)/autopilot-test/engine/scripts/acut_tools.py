"""A-cut tools for Thapa Autopilot.
  check  <job>   word coverage report -> 05_edit/acut_report.md (dropped phrases + brief lines not found)
  render <job>   720p preview of aroll.json -> 06_renders/acut_preview.mp4
  voice  <job>   edited voice 48k mono -> 04_audio/voice/voice_edit.wav + two MP3 halves (<10 MB) split at a silence
Run: uv run --no-project -q --with numpy --with indic-transliteration python acut_tools.py <cmd> <job>
"""
import json, re, subprocess, sys, difflib, wave, math
from pathlib import Path


def sh(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k)


def load_aroll(J):
    return json.load(open(J / "05_edit/aroll.json"))


def src_path(J, src):
    key = src[1:] if src.startswith("c") else src
    for ext in (".mp4", ".mov", ".mkv", ".m4v"):
        p = J / "01_raw" / f"{key}{ext}"
        if p.exists():
            return p
    raise SystemExit(f"raw for {src} not found in 01_raw")


def norm_tokens(s):
    try:
        from indic_transliteration import sanscript
        from indic_transliteration.sanscript import transliterate
        if re.search(r"[ऀ-ॿ]", s):
            s = transliterate(s, sanscript.DEVANAGARI, sanscript.ITRANS)
    except Exception:
        pass
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    # crude Hinglish spelling folding so "hai"/"he", "nahi"/"nahin" etc. compare
    s = re.sub(r"(aa|a)+", "a", s); s = re.sub(r"(ee|ii|i)+", "i", s); s = re.sub(r"(oo|uu|u)+", "u", s)
    s = re.sub(r"[hn]\b", "", s)
    return [t for t in s.split() if t]


def check(J):
    ar = load_aroll(J)
    kept = {}
    for p in ar:
        kept.setdefault(p["src"][1:], []).append((p["in"], p["out"]))
    lines, total_w, kept_w, dropped = [], 0, 0, []
    kept_text = []
    for k in sorted({p["src"][1:] for p in ar} | {f.name.split(".")[0] for f in (J / "02_research").glob("*.words.json")}):
        wf = J / "02_research" / f"{k}.words.json"
        if not wf.exists():
            continue
        words = json.load(open(wf))
        run = []
        for w in words:
            mid = (w["s"] + w["e"]) / 2
            inside = any(a - 0.02 <= mid <= b + 0.02 for a, b in kept.get(k, []))
            total_w += 1
            if inside:
                kept_w += 1; kept_text.append(w["w"])
                if run:
                    dropped.append((k, run)); run = []
            else:
                run.append(w)
        if run:
            dropped.append((k, run))
    lines.append(f"# A-cut word report\n\nKept {kept_w} of {total_w} transcript words ({100*kept_w/max(1,total_w):.1f}%).\n")
    lines.append("## Dropped phrases (check each is a retake / false start / dead air, not a real line)\n")
    for k, run in dropped:
        if len(run) < 2:
            continue
        lines.append(f"- clip {k} {run[0]['s']:.2f}-{run[-1]['e']:.2f}s: {' '.join(w['w'] for w in run)[:240]}")
    # brief script lines that seem missing from the kept words
    bt = J / "00_brief" / "brief.txt"
    if bt.exists():
        ktoks = norm_tokens(" ".join(kept_text))
        kstr = " ".join(ktoks)
        cand = []
        for raw in bt.read_text(errors="ignore").splitlines():
            for q in re.findall(r"[“\"]([^”\"]{12,})[”\"]", raw) or ([raw] if len(raw.split()) >= 5 and not re.search(r"\d+:\d+", raw[:6]) else []):
                toks = norm_tokens(q)
                if len(toks) < 4:
                    continue
                n = len(toks); best = 0.0
                for i in range(0, max(1, len(ktoks) - n + 1), 2):
                    r = difflib.SequenceMatcher(None, toks, ktoks[i:i + n + 3]).ratio()
                    if r > best:
                        best = r
                        if best > 0.8:
                            break
                cand.append((best, q.strip()))
        miss = [c for c in cand if c[0] < 0.45]
        lines.append(f"\n## Brief lines checked: {len(cand)}; possibly missing from the A-cut: {len(miss)}\n")
        lines.append("(fuzzy match on romanised words; a low score can also mean he said it differently. Listen before acting.)\n")
        for sc, q in miss[:60]:
            lines.append(f"- [{sc:.2f}] {q[:200]}")
    dur = sum(p["out"] - p["in"] for p in ar)
    lines.append(f"\nA-cut length: {dur/60:.0f}:{dur%60:04.1f} ({len(ar)} pieces)")
    (J / "05_edit/acut_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:4])); print("report: 05_edit/acut_report.md")


def render(J):
    ar = load_aroll(J)
    tmp = J / "06_renders/_acut_parts"; tmp.mkdir(parents=True, exist_ok=True)
    lst = []
    for i, p in enumerate(ar):
        o = tmp / f"{i:04d}.ts"
        if not o.exists():
            sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{p['in']:.3f}", "-to", f"{p['out']:.3f}", "-i", src_path(J, p["src"]),
               "-vf", "scale=-2:720,fps=30", "-c:v", "h264_videotoolbox", "-b:v", "3M", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", o)
        lst.append(f"file '{o.name}'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n")
    out = J / "06_renders/acut_preview.mp4"
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "list.txt", "-c", "copy", "-movflags", "+faststart", out)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print(out)


def voice(J):
    ar = load_aroll(J)
    V = J / "04_audio/voice"; V.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, p in enumerate(ar):
        o = V / f"_p{i:04d}.wav"
        sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{p['in']:.3f}", "-to", f"{p['out']:.3f}", "-i", src_path(J, p["src"]), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", o)
        parts.append(o)
    (V / "_list.txt").write_text("".join(f"file '{x.name}'\n" for x in parts))
    out = V / "voice_edit.wav"
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", V / "_list.txt", "-c", "copy", out)
    for x in parts:
        x.unlink()
    (V / "_list.txt").unlink()
    import numpy as np
    with wave.open(str(out)) as w:
        sr = w.getframerate(); sig = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    dur = len(sig) / sr; mid = dur / 2; hop = int(0.02 * sr)
    best, best_t = 1e9, mid
    for t in np.arange(max(0, mid - 20), min(dur, mid + 20), 0.02):
        a = int(t * sr); e = float(np.sqrt(np.mean(sig[a:a + hop] ** 2)) + 1e-9)
        if e < best:
            best, best_t = e, t
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-t", f"{best_t:.3f}", "-c:a", "libmp3lame", "-b:a", "160k", V / "voice_for_adobe_A.mp3")
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{best_t:.3f}", "-i", out, "-c:a", "libmp3lame", "-b:a", "160k", V / "voice_for_adobe_B.mp3")
    json.dump({"split_at": round(float(best_t), 3), "duration": round(dur, 3)}, open(V / "split.json", "w"))
    print(out, "split at", round(float(best_t), 2))


if __name__ == "__main__":
    cmd, job = sys.argv[1], Path(sys.argv[2]).resolve()
    {"check": check, "render": render, "voice": voice}[cmd](job)
