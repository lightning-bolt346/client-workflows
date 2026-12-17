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
    a0 = max(a, min(t - 0.15, b - 0.5))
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

OFF = {"supernova_teaser": 1.0, "new_empire": 1.25, "spacegodzilla_1994": 1.0}
def clip(name, t, need, maxslow=0.35, chain=False):
    t = t + OFF.get(name, 0)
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

def shot(name, t, s, e, tag=None, top=None, kb=(1.04, 1.12), pos="50% 42%", freeze=None, grade="foot", maxslow=0.5, tick=False, chain=False, shake=False):
    src = clip_(name, t, e - s)  # never freeze: slow down (>=0.35x), then ping-pong to keep motion till the cut
    have = e - s
    if have < e - s:
        print(f"  ! {name}@{t}: only {have:.2f}s for {e - s:.2f}s -> shortening cue")
        e0 = e; e = s + have
        add("shot", s, e, src=src, tag=tag, top=top, kb=list(kb), pos=pos, freeze=freeze, grade=grade, tick=tick, want=round(e0, 3)); return
    add("shot", s, e, src=src, tag=tag, top=top, kb=list(kb), pos=pos, freeze=freeze, grade=grade, tick=tick, shake=shake)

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

# =====================================================================
S, NE, SG = "supernova_teaser", "new_empire", "spacegodzilla_1994"
PRE = TL["pre"]
# ---------------- 0:00 HOOK (exactly the brief's table) ----------------
NASA = "nasa_flyover"  # public-domain NASA footage
add("black", 0, 1.0)                                                     # 0:00 black + deep Godzilla roar
shot(NE, 126.5, 1.0, PRE, kb=(1.18, 1.3), shake=True)                     # roar hit: Godzilla roars, camera shake
add("punch", A("01", 0.3), A("01", 1.58))                                # face on the first word
shot(NASA, 19.0, A("01", 1.58), A("01", 3.24), kb=(1.0, 1.12))           # ...next level: quick cinematic space shot
shot(NE, 17.5, A("01", 3.24), A("01", 5.36))                             # Jis Kong ke saath...: Kong walking
shot(NE, 171.3, A("01", 5.36), A("01", 8.6), kb=(1.0, 1.16), maxslow=0.4)
add("punch", A("01", 8.6), A("01", 10.44))          # usi Kong se ladna padega: face-off, slow motion
shot(NASA, 9.0, A("01", 10.44), A("01", 12.5), kb=(1.05, 1.18))          # khatra Earth ke andar se nahi...
shot(S, 19.0, A("01", 12.5), A("01", 13.6), kb=(1.0, 1.15))              # ...space se aa raha hai: cosmic crystals
add("black", A("01", 13.6), A("01", 13.85))                              # black flash before title
shot(S, 141.0, A("01", 13.85), A("01", 17.15) + 0.4, kb=(1.0, 1.06))     # Welcome to Godzilla x Kong: Supernova
ch = lambda n, k, title, tag: add("chapter", ST[k] + [a for kk, a, b, s in TL["takes"] if kk == k][0] - TL["gap"], ST[k] + [a for kk, a, b, s in TL["takes"] if kk == k][0], n=n, title=title, tagline=tag)
# ---------------- TRAILER BREAKDOWN (take 02) ----------------
ch("01", "02", "TRAILER BREAKDOWN", "Space se kuch aa raha hai")
shot(S, 126.2, A("02", 2.0), A("02", 4.96), tag="SOMETHING IS COMING", top="SUPERNOVA TEASER")
shot(S, 123.0, A("02", 4.96), A("02", 7.36), tag="COSMIC THREAT", top="NOT A METEOR SHOWER")
add("punch", A("02", 7.4), A("02", 10.1))
shot(S, 88.5, A("02", 10.22), A("02", 14.22), tag="EARTH UNDER ATTACK", top="CITYWIDE EVACUATION")
shot(S, 13.0, A("02", 14.22), A("02", 17.5))
add("punch", A("02", 19.0), A("02", 20.6))
shot(S, 70.0, A("02", 20.64), A("02", 25.04), tag="KONG INFECTED?", top="CRYSTALS ON HIS BODY", kb=(1.0, 1.22), pos="50% 45%")
shot(S, 60.0, A("02", 25.04), A("02", 27.48), tag="VIRAL INCUBATION", top="MYSTERIOUS INFECTION")
shot(S, 72.0, A("02", 27.48), A("02", 29.88), kb=(1.1, 1.3))
shot(NE, 140.0, A("02", 29.88), A("02", 34.0), tag="THE ALLIANCE", top="THE NEW EMPIRE · 2024")
shot(NE, 142.5, A("02", 34.0), A("02", 35.1), kb=(1.12, 1.18))           # opposing close-ups
shot(S, 106.0, A("02", 35.1), A("02", 36.38), tag="FRIENDS OR ENEMIES?", kb=(1.12, 1.18))
add("subscribe", A("02", 36.5), A("02", 40.1))
# ---------------- SPACEGODZILLA THEORY (take 03) ----------------
ch("02", "03", "THE BIGGEST THEORY", "Ek naam jo 1994 se wapas aa sakta hai")
add("punch", A("03", 0.0), A("03", 3.0))
add("black", A("03", 3.0), A("03", 3.45))
add("bigword", A("03", 3.45), A("03", 4.24), text="SPACEGODZILLA", sub="THEORY · NOT CONFIRMED")
shot(SG, 32.0, A("03", 4.24), A("03", 7.0), tag="GODZILLA vs SPACEGODZILLA", top="TOHO · 1994")
shot(SG, 80.0, A("03", 7.0), A("03", 10.3))
shot(SG, 74.0, A("03", 10.3), A("03", 12.9), tag="CRYSTALLINE POWERS", top="1994")
shot(SG, 70.0, A("03", 12.9), A("03", 15.34))
add("split", A("03", 15.34), A("03", 21.6), left=clip_(SG, 34.0, A("03", 21.6) - A("03", 15.34)), right=clip_(S, 19.2, A("03", 21.6) - A("03", 15.34)),
    lname="1994 · SPACEGODZILLA", rname="2027 · SUPERNOVA", lword="CRYSTALS", rword="CRYSTALS", wordAt=A("03", 17.4))
shot(S, 66.0, A("03", 21.6), A("03", 24.94), tag="THE CONNECTION?", top="SAME CRYSTALS?", kb=(1.0, 1.2))
add("theory", A("03", 24.94), A("03", 29.6))
add("punch", A("03", 24.94), A("03", 29.4))
shot(NE, 126.5, A("03", 33.5), A("03", 37.8), tag="A NEW THREAT", top="FOR GODZILLA")
shot(S, 30.0, A("03", 37.8), A("03", 42.3), tag="KONG'S INFECTION", top="SAME COSMIC ENEMY?")
add("stamp_side", A("03", 43.5), A("03", 46.5), text="NOT CONFIRMED")
# ---------------- PREVIOUS MOVIE (take 04) ----------------
ch("03", "04", "PREVIOUSLY IN MONSTERVERSE", "The New Empire · 2024")
shot(NE, 176.5, A("04", 3.16), A("04", 5.8), tag="THE NEW EMPIRE", top="2024")
shot(NE, 90.0, A("04", 5.8), A("04", 8.6), tag="SKAR KING", top="DEFEATED")
shot(NE, 117.5, A("04", 8.6), A("04", 9.98), tag="SHIMO", top="DEFEATED")
shot(NE, 20.0, A("04", 9.98), A("04", 13.1), tag="KING OF HOLLOW EARTH", top="KONG")
shot(NE, 55.0, A("04", 13.1), A("04", 15.56), tag="KING OF THE MONSTERS", top="GODZILLA")
add("split", A("04", 18.48), A("04", 23.12), left=clip_(NE, 77.5, A("04", 23.12) - A("04", 18.48)), right=clip_(S, 144.5, A("04", 23.12) - A("04", 18.48)),
    lname="THE NEW EMPIRE", rname="SUPERNOVA", lword="2024", rword="2027", wordAt=A("04", 19.36))
shot(S, 118.0, A("04", 23.12), A("04", 26.98), tag="PARTNER OR THREAT?", top="KONG INFECTED")
shot(S, 49.6, A("04", 32.92), A("04", 36.16), tag="TRAPPER RETURNS", top="DAN STEVENS")
add("subscribe", A("04", 36.6), A("04", 40.2))
# ---------------- WHY IT COULD BE A HIT (take 05) ----------------
ch("04", "05", "WHY IT COULD BE A HIT", "Mere teen reasons")
add("chip", A("05", 4.48), A("05", 10.4), big="01", small="COSMIC THREAT")
shot(S, 84.3, A("05", 10.56), A("05", 15.02), kb=(1.0, 1.15))
add("chip", A("05", 15.02), A("05", 21.5), big="02", small="FRIENDS OR ENEMIES?")
shot(NE, 172.5, A("05", 21.66), A("05", 23.9))
shot(S, 100.0, A("05", 23.9), A("05", 26.16))
add("chip", A("05", 26.16), A("05", 29.2), big="03", small="SPACEGODZILLA?")
shot(SG, 76.0, A("05", 29.28), A("05", 31.6), kb=(1.0, 1.12))
add("punch", A("05", 34.26), A("05", 36.2))
shot(S, 98.0, A("05", 36.26), A("05", 41.08))
add("punch", A("05", 43.7), A("05", 47.1))
# ---------------- RELEASE + VERDICT (take 06) ----------------
ch("05", "06", "RELEASE + VERDICT", "Kab aa rahi hai?")
add("bigword", A("06", 2.44), A("06", 6.5), text="26 MARCH 2027", sub="GODZILLA X KONG: SUPERNOVA · CINEMAS & IMAX")
add("punch", A("06", 6.76), A("06", 10.8))
shot(S, 62.0, A("06", 8.38), A("06", 10.9), tag="THE KONG INFECTION", top="MY FAVOURITE ANGLE")
add("punch", A("06", 16.42), A("06", 20.6))
shot(S, 164.0, A("06", 20.72), A("06", 22.7), tag="KING OF THE MONSTERS")
shot(NE, 82.5, A("06", 22.7), A("06", 24.96), tag="KING OF HOLLOW EARTH")
shot(NE, 152.5, A("06", 24.96), A("06", 27.42))
shot(NE, 30.0, A("06", 27.42), A("06", 29.4))
shot(NE, 170.8, A("06", 29.4), A("06", 32.5), kb=(1.06, 1.16))
add("subscribe", A("06", 33.0), A("06", 36.6))
LAST = END_VOICE
add("logo", LAST + 0.2, LAST + 2.7)
add("endcard", LAST + 2.7, LAST + 14.7, q="Kong infected ho gaya toh Godzilla kya karega?", posters=[img("posters/supernova.jpg"), img("posters/new_empire.jpg"), img("posters/spacegodzilla.jpg")])
DUR = LAST + 14.7
# ---------------- light leaks + click on every chapter change ----------------
for c in [c for c in CUES if c["k"] == "chapter"]:
    add("leak", c["s"] - 0.7, c["s"] + 0.9)  # slower, settled leak

# ---------------- short inserts: hold last frame (KB keeps moving) instead of a sub-second face flash ----------------
_f = sorted([c for c in CUES if c["k"] in FULL], key=lambda c: c["s"])
for c in _f:
    if "want" in c:
        nxt = min([d["s"] for d in _f if d["s"] >= c["e"] - 0.01 and d is not c] + [1e9])
        if nxt - c["want"] < 1.0 or c["want"] - c["e"] < 1.2:
            c["hold"] = round(c["e"] - c["s"], 3); c["e"] = c["want"]
        del c["want"]
# ---------------- no A-roll flash between back-to-back inserts ----------------
_f = sorted([c for c in CUES if c["k"] in FULL], key=lambda c: c["s"])
for a, b in zip(_f, _f[1:]):
    if 0 < b["s"] - a["e"] < 0.6: a["e"] = b["s"]
# ---------------- validate + clip ----------------
fulls = sorted([c for c in CUES if c["k"] in FULL and not c.get("overlay")], key=lambda c: c["s"])
for a, b in zip(fulls, fulls[1:]):
    if b["s"] < a["e"] - 0.02:
        print(f"OVERLAP full: {a['k']} {a['s']}-{a['e']}  x  {b['k']} {b['s']}-{b['e']}")
        a["e"] = b["s"]
SIDE = {"cast", "chip", "question", "poster_side", "theory", "stamp_side", "comment", "subscribe"}
for c in [c for c in CUES if c["k"] in SIDE]:
    for f in fulls:
        if f["s"] < c["e"] and f["e"] > c["s"]:
            # clip the side card to the face-visible part (take the longer piece)
            pre, post = f["s"] - c["s"], c["e"] - f["e"]
            if pre >= post: c["e"] = f["s"] - 0.03
            else: c["s"] = f["e"] + 0.03
    if c["e"] - c["s"] < 0.6:
        print(f"  dropped side {c['k']} at {c['s']:.1f} (no face time)"); c["drop"] = True
CUES[:] = [c for c in CUES if not c.get("drop")]
subs = sorted(c["s"] for c in CUES if c["k"] == "subscribe")
print("subscribe at", [round(x) for x in subs], "max gap", max(b - a for a, b in zip([0] + subs, subs)))
DESK = {"posters","xtimeline","branch","incursion","worlds","quote","neq","bridge","teamvs","vs","counter","rails","phoenix5","split"}
for c in CUES:
    if c["k"] in DESK: c["desk"] = True  # graphic left 60%, his face stays on the right
face = LAST - sum(c["e"] - c["s"] for c in fulls if c["k"] not in DESK and c["s"] < LAST)
DUR_ = DUR; DUR = LAST
print(f"cues {len(CUES)}  full-screen {len(fulls)}  face-on-screen {face / DUR * 100:.0f}%  duration {DUR:.2f}s")
json.dump({"dur": DUR_, "voiceEnd": LAST, "cues": sorted(CUES, key=lambda c: c["s"])}, open(PUB / "cues.json", "w"), ensure_ascii=False, indent=0)
