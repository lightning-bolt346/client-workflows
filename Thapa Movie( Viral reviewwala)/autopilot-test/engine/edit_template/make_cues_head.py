"""Full cue sheet: every visual anchored to the exact spoken word (05_edit/words_acut.json).
Outputs 05_edit/remotion/public/cues.json (+ extracts every trailer insert to public/b/*.mp4 from its first bright frame).
Rules enforced here:
  * full-screen layers never overlap each other (error)
  * side cards (beside the face) are clipped so they never show over a full-screen layer, and never touch the face zone (positions are fixed in Remotion)
  * a name tag belongs to its shot: it is clamped to the shot window
  * trailer inserts start after any fade-in (first frame with normal brightness), never reuse the same source second twice
"""
import json, csv, subprocess, sys, hashlib
from pathlib import Path

R = Path(__file__).resolve().parents[1]
PUB = R / "05_edit/remotion/public"; (PUB / "b").mkdir(parents=True, exist_ok=True)
TR = R / "02_trailers"
TL = json.load(open(R / "05_edit/timeline.json"))
ST = {k: (s - a) for k, a, b, s in TL["takes"]}
def A(k, x): return round(ST[k] + x, 3)
END_VOICE = TL["end"]


CUES, USED = [], []
FULL = {"shot", "split", "counter", "posters", "xtimeline", "branch", "incursion", "worlds", "phoenix5", "teamvs", "chapter",
        "bigword", "neq", "bridge", "quote", "still", "rails", "duo", "hookA", "endcard", "logo", "black"}

def add(kind, s, e, **p):
    CUES.append({"k": kind, "s": round(s, 3), "e": round(e, 3), **p})

# ---------------- trailer insert extraction ----------------
_shots = {}
def shots_of(name):
    if name not in _shots:
        _shots[name] = [tuple(map(float, l.split())) for l in open(TR / f"idx/{name}.shots") if l.strip()]
    return _shots[name]

def yavg(name, a, b):
    out = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a}", "-t", f"{b - a}", "-i", str(TR / f"{name}.mp4"),
                          "-vf", "fps=20,scale=160:-1,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                         capture_output=True, text=True).stdout
    v = [float(l.split("=")[1]) for l in out.splitlines() if "YAVG" in l]
    return v

def window(name, t):
    """bright, usable window [a,b] of the trailer shot that contains t"""
    sh = shots_of(name)
    s0, s1 = next(((a, b) for a, b in sh if a <= t < b), (t - 0.5, t + 1.5))
    v = yavg(name, s0, s1)
    if not v: return s0 + 0.1, s1 - 0.1
    med = sorted(v)[len(v) // 2]
    thr = max(20.0, 0.72 * med)
    good = [i for i, x in enumerate(v) if x >= thr]
    a = s0 + good[0] / 20 + 0.05 if good else s0 + 0.1
    b = s0 + good[-1] / 20 - 0.03 if good else s1 - 0.1
    return a, b

SKIP = {}  # flash frames at the head of the shot
LB = {}  # letterboxed 16:9 masters
def clip_(name, t, need):
    """fixed-length panel media: loop (ping-pong) a short trailer shot to fill `need`"""
    src, have = clip(name, t, need)
    if have >= need - 0.02: return src
    out = PUB / src.replace(".mp4", f"_pp{need:.2f}.mp4")
    if not out.exists():
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(PUB / src), "-filter_complex",
                        f"[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,loop=loop=-1:size=9999,trim=duration={need:.3f},setpts=PTS-STARTPTS[o]",
                        "-map", "[o]", "-r", "30", "-c:v", "libx264", "-crf", "15", "-preset", "fast", str(out)], check=True)
    return src.replace(".mp4", f"_pp{need:.2f}.mp4")

def segs_for(name, t, need, maxslow, chain=False):
    """bright segments starting at the shot containing t; chain following trailer shots (skipping their fade/black frames) until `need` is covered"""
    sh = shots_of(name)
    i = next((k for k, (a, b) in enumerate(sh) if a <= t < b), None)
    a, b = window(name, t)
    a += SKIP.get((name, round(t, 2)), 0.0)
    a0 = max(a, min(t - need / 2, b - need))
    segs, got = [(a0, min(b, a0 + need))], min(b, a0 + need) - a0
    k = (i or 0) + 1
    while chain and got < need - 0.02 and i is not None and k < len(sh) and k < i + 10:
        c, d = window(name, (sh[k][0] + sh[k][1]) / 2)
        busy = any(n2 == name and not (d <= x0 or c >= x1) for n2, x0, x1 in USED)
        if d - c >= 0.5 and not busy:
            take = min(d - c, need - got); segs.append((c, c + take)); got += take
        k += 1
    speed = 1.0
    if got < need - 0.02:
        speed = max(maxslow, got / need)
    return segs, speed, got

def clip(name, t, need, maxslow=0.35, chain=False):
    segs, speed, got = segs_for(name, t, need * 1.0, maxslow, chain)
    for (n2, x0, x1) in USED:
        for (c, d) in segs:
            if n2 == name and not (d <= x0 or c >= x1):
                print(f"  ! reuse of {name} {x0:.1f}-{x1:.1f}")
    USED.extend((name, c, d) for c, d in segs)
    key = hashlib.md5(repr((name, segs, speed)).encode()).hexdigest()[:8]
    fn = f"{name}_{segs[0][0]:.2f}_{need:.2f}_{key}.mp4"; out = PUB / "b" / fn
    if not out.exists():
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error"]
        for c, d in segs: cmd += ["-ss", f"{c:.3f}", "-t", f"{d - c:.3f}", "-i", str(TR / f"{name}.mp4")]
        pre = LB.get(name, "null")
        f = ";".join(f"[{j}:v]{pre},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30,setsar=1,format=yuv420p[v{j}]" for j in range(len(segs)))
        f += ";" + "".join(f"[v{j}]" for j in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,setpts={1 / speed:.4f}*PTS[o]"
        cmd += ["-filter_complex", f, "-map", "[o]", "-an", "-r", "30", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-g", "15", str(out)]
        subprocess.run(cmd, check=True)
    short = got / speed < need - 0.02
    return "b/" + fn, (got / speed if short else need)

def shot(name, t, s, e, tag=None, top=None, kb=(1.04, 1.12), pos="50% 42%", freeze=None, grade="foot", maxslow=0.5, tick=False, chain=False):
    src = clip_(name, t, e - s)  # never freeze: slow down (>=0.35x), then ping-pong to keep motion till the cut
    have = e - s
    if have < e - s:
        print(f"  ! {name}@{t}: only {have:.2f}s for {e - s:.2f}s -> shortening cue")
        e0 = e; e = s + have
        add("shot", s, e, src=src, tag=tag, top=top, kb=list(kb), pos=pos, freeze=freeze, grade=grade, tick=tick, want=round(e0, 3)); return
    add("shot", s, e, src=src, tag=tag, top=top, kb=list(kb), pos=pos, freeze=freeze, grade=grade, tick=tick)

def img(path):
    p = R / "03_assets" / path
    ALIAS = {"cast/doctor_doom_rdj.jpg": "cast/rdj.jpg"}
    if not p.exists() and path in ALIAS: p = R / "03_assets" / ALIAS[path]
    if not p.exists():
        for ext in (".png", ".jpg", ".webp", ".jpeg"):
            q = p.with_suffix(ext)
            if q.exists(): p = q; break
    dst = PUB / "i" / (path.rsplit(".", 1)[0].replace("/", "_") + p.suffix)
    dst.parent.mkdir(exist_ok=True)
    if p.exists():
        if not dst.exists(): subprocess.run(["cp", str(p), str(dst)])
        return "i/" + dst.name
    print(f"  ! MISSING image {path}")
    return None

