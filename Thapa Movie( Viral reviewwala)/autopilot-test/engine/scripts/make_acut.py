"""A-cut: keep ranges per clip (word-snapped), split only on REAL silence (< -38 dBFS), pads 80/120 ms.
Writes 05_edit/aroll.json + 05_edit/acut.txt. Rerun after any change to KEEP."""
import json, wave, math
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1]
RES = R / "02_research"
# clip: list of (start_word_time, end_word_time) to keep. Duplicated setup removed (brief: "remove duplicate opening").
KEEP = {
    "01": [(0.0, 67.44)],
    "02": [(0.0, 24.28),      # Doomsday tease -> "puzzle solve karenge"   (drops 24.28-36.64: repeat of hook)
           (36.64, 46.80),    # three questions (Wolverine MCU? Professor X? Doom?)
           (55.28, 99.0)],    # "aur beech mein ek comic book story" (drops repeat of journey list)
    "03": [(18.74, 999)],     # drops 0-18.74 (second retake of the Doomsday tease)
    "04": [(0, 999)], "05": [(0, 999)], "06": [(0, 999)], "07": [(0, 999)], "08": [(0, 999)],
}
PRE, POST, MINP, THR = 0.08, 0.12, 0.45, -38.0

def rms_db(sig, sr, a, b):
    x = sig[int(a * sr):int(b * sr)]
    if len(x) == 0: return -99
    return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x.astype(np.float64) ** 2)))))

out, txt, t = [], [], 0.0
for k, ranges in KEEP.items():
    words = sorted(json.load(open(RES / f"{k}.words.json")), key=lambda w: w["s"])
    with wave.open(str(RES / f"{k}.wav")) as w:
        sr = w.getframerate(); sig = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    dur = len(sig) / sr
    for r0, r1 in ranges:
        ws = [w for w in words if w["s"] >= r0 - 0.02 and w["e"] <= r1 + 0.02]
        if not ws: continue
        prev = [w for w in words if w["e"] <= r0 + 0.02 and w not in ws]
        nxt = [w for w in words if w["s"] >= r1 - 0.02 and w not in ws]
        groups, g = [], [ws[0]]
        for a, b in zip(ws, ws[1:]):
            gap = b["s"] - a["e"]
            # cut only where the whole gap (minus pads) is silent
            if gap > MINP and rms_db(sig, sr, a["e"] + POST, b["s"] - PRE) < THR:
                groups.append(g); g = [b]
            else:
                g.append(b)
        groups.append(g)
        for g in groups:
            s = max(0.0, g[0]["s"] - PRE); e = min(dur, g[-1]["e"] + POST)
            if g is groups[0] and prev: s = max(s, prev[-1]["e"] + 0.03)
            if g is groups[-1] and nxt: e = min(e, nxt[0]["s"] - 0.03)
            out.append({"src": f"c{k}", "in": round(s, 3), "out": round(e, 3), "zoom": 1.0})
            txt.append(f"{t:7.2f}  c{k} {s:7.2f}-{e:7.2f}  " + " ".join(w["w"] for w in g))
            t += e - s
    txt.append(f"        ---- end of clip {k}")
# energy pass: trim silent runs inside every piece (whisper stretches words over pauses)
def silent_runs(sig, sr, a, b, thr=-40.0, minlen=0.40, hop=0.02):
    runs, st, t = [], None, a
    while t < b:
        q = rms_db(sig, sr, t, t + hop)
        if q < thr:
            st = t if st is None else st
        else:
            if st is not None and t - st >= minlen: runs.append((st, t))
            st = None
        t += hop
    if st is not None and b - st >= minlen: runs.append((st, b))
    return runs
SIG = {}
for k in KEEP:
    with wave.open(str(RES / f"{k}.wav")) as w:
        SIG[k] = (np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0, w.getframerate())
fine = []
for it in out:
    sig, sr = SIG[it["src"][1:]]
    cur = it["in"]
    for r0, r1 in silent_runs(sig, sr, it["in"] + 0.05, it["out"] - 0.05):
        c0, c1 = r0 + 0.12, r1 - 0.08
        if c1 - c0 > 0.15:
            fine.append({**it, "in": round(cur, 3), "out": round(c0, 3)}); cur = c1
    fine.append({**it, "in": round(cur, 3), "out": it["out"]})
removed = sum(x["out"] - x["in"] for x in out) - sum(x["out"] - x["in"] for x in fine)
print("energy pass removed", round(removed, 2), "s of dead air;", len(fine), "pieces")
def peak_db(k, a, b):
    sig, sr = SIG[k]
    return max(rms_db(sig, sr, t, t + 0.03) for t in np.arange(a, max(a + 0.03, b - 0.03), 0.03))
out = [x for x in fine if not (x["out"] - x["in"] < 0.35 and peak_db(x["src"][1:], x["in"], x["out"]) < -36)]
print("dropped silent blips:", len(fine) - len(out))
json.dump(out, open(R / "05_edit/aroll.json", "w"), indent=1, ensure_ascii=False)
(R / "05_edit/acut.txt").write_text("\n".join(txt) + f"\n\nTOTAL {t:.2f}s ({len(out)} pieces)\n")
print("final", round(sum(x["out"]-x["in"] for x in out),2), "s")
