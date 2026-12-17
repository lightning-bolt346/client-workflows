#!/usr/bin/env python3
"""Kabir Singh roast, raws 01 + 02, v3 (rebuild after the user's feedback on v1/v2).

  uv run --no-project -q --with numpy --with pillow --with scipy python tools/build_v3.py [pieces] [gfx] [matte] [audio] [final]

Rules baked in: no subtitles (keyword / graphic text only), never freeze the speaker (film freezes only), graphics that
cross his hands go BEHIND him (person matte), memes small beside the face or framed inset (never full-bleed), real
film footage (logo + tobacco warning cropped out), Epidemic SFX checked with earshot.
Beat sheet: 05_edit/BEATS_v3_raw01-02.md
"""
import hashlib, json, pathlib, re, shutil, subprocess, sys
import numpy as np

R = pathlib.Path(__file__).resolve().parents[1]
LIB = R.parent / "Long form" / "_library"
B = R / "build_v3"
for d in ("pieces", "stills", "audio", "matte"):
    (B / d).mkdir(parents=True, exist_ok=True)
GFX = R / "05_gfx"
CLIPS = GFX / "public" / "clips"
CLIPS.mkdir(parents=True, exist_ok=True)
MEME = R / "03_memes/drive_pack/Memes Video Clip"
FPS = 30000 / 1001
W, H = 1920, 1080
SR = 48000
VOICE_CHAIN = ("highpass=f=80,afftdn=nr=8:nf=-42,equalizer=f=280:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=1.5,"
               "acompressor=threshold=-20dB:ratio=3:attack=10:release=120,deesser")

SL = {"main": (R / "03_film/film_13m30-22m00.mp4", 810.0), "pre": (R / "03_film/film_12m00-13m30.mp4", 720.0)}
for p in (R / "03_film/v3").glob("f_*.mp4"):
    off = float(p.stem[2:])
    SL[f"v{int(off)}"] = (p, off)


def sl_for(f):
    """pick the slice that contains film time f."""
    for name, (p, off) in SL.items():
        if name.startswith("v") and off <= f <= off + 100:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                       capture_output=True, text=True).stdout)
            if f <= off + dur - 0.05:
                return name
    if 810 <= f < 1320:
        return "main"
    if 720 <= f < 810:
        return "pre"
    raise ValueError(f"no slice holds film time {f}")


FILM_CROP_Y, FILM_CROP_W, FILM_CROP_H = 130, 1458, 820     # active picture 1920x820 -> 16:9; cx <= 270 keeps the NH logo out
NASA = R / "assets/stock_nasa/hst_zoom_out_720p.mp4"


# =====================================================================================================================
# EDL
# =====================================================================================================================
def face(t, z0=1.0, z1=1.0):                                   return dict(k="face", t=t, z0=z0, z1=z1)
def film(t, f, cx=200, z0=1.0, z1=1.04, zx=0.5, ay=0.2):       return dict(k="film", t=t, f=f, cx=cx, z0=z0, z1=z1, zx=zx, ay=ay)
def ffreeze(t, f, cx=200, z0=1.0, z1=1.08, zx=0.5, ay=0.2):    return dict(k="ffreeze", t=t, f=f, cx=cx, z0=z0, z1=z1, zx=zx, ay=ay)
def stock(t, path, ss, speed):                                 return dict(k="stock", t=t, path=str(path), ss=ss, speed=speed)
SMOKE = dict(z0=1.12, z1=1.16, ay=0.1)        # pushes the "smoking is injurious" line (bottom-right) out of frame


def fblock(id_, f0, f1, cx=200, z0=1.0, z1=1.05, zx=0.5, ay=0.2, tgt=-16.0):
    return dict(id=id_, kind="film", f0=f0, f1=f1, cx=cx, z0=z0, z1=z1, zx=zx, ay=ay, tgt=tgt)


def mblock(id_, file, ss, dur, tgt=-17.0):
    return dict(id=id_, kind="meme", file=str(MEME / file), ss=ss, dur=dur, tgt=tgt)


BLOCKS = [
    dict(id="A", kind="voice", raw="01", t0=0.0, t1=39.52, pieces=[
        face(0.00, 1.00, 1.07),                          # opening push
        face(5.62, 1.12, 1.16),                          # "Kabir ke dohe": slow zoom (doc)
        face(10.08, 1.00, 1.00),
        film(10.90, 2366.0, cx=230),                     # life mantra montage: fight (Holi crowd shove)
        film(11.20, 7099.6, cx=150),                     #   drinking (bottle at the fridge)
        film(11.50, 226.8, cx=120, **SMOKE),             #   smoke out of his mouth (sunglasses)
        film(11.80, 2898.6, cx=200),                     #   sex (kiss)
        film(12.10, 1274.0, cx=200),                     # "ye woh aadmi hai": Kabir
        film(13.66, 1734.3, cx=200),                     #   Preeti
        film(14.40, 6252.2, cx=200),                     #   Jia Sharma
        face(15.10, 1.00, 1.04),
        film(17.64, 258.0, cx=200),                      # jahan mann kare: kitchen
        film(18.10, 6672.0, cx=200),                     #   car in the field
        film(18.45, 6665.6, cx=200),                     #   ...his man guarding it with an umbrella
        film(18.85, 4062.0, cx=230),                     #   bed during his brother's wedding
        film(19.25, 3641.0, cx=230),                     #   terrace of her father's house
        face(19.64, 1.00, 1.03),
        face(22.10, 1.16, 1.16),                         # punch on "alag hai"
        film(24.76, 953.0, cx=200),                      # sabko pel raha hai: flying kick
        film(25.75, 903.4, cx=150),                      #   slap
        film(26.95, 958.1, cx=230),                      #   over the trophy table
        film(27.60, 4276.2, cx=230),                     #   ladki: grabs Preeti's face
        face(28.80, 1.00, 1.03),
        film(29.90, 938.6, cx=200, z0=1.0, z1=1.06),     # WWE: chair flies through frame
        face(30.60, 1.16, 1.16),                         # "training centre?"
        face(31.40, 1.00, 1.06),                         # khana nahi khana (no plate shot exists; his face sets up the next cuts)
        film(32.78, 5647.0, cx=270, **SMOKE),            # cigarette: real exhale, bottle hung upside down
        film(34.00, 5667.0, cx=270, **SMOKE),            # daaru: glass
        film(34.55, 5673.2, cx=230, **SMOKE),            #   whisky on the IV stand
        face(35.08, 1.00, 1.04),                         # liver letter (side, behind him)
        face(38.26, 1.00, 1.12),                         # "Kabir ka gussa dekho"
    ]),
    fblock("S2", 4982.55, 4985.85, cx=230, z0=1.0, z1=1.06, tgt=-15.0),        # "I don't accept this marriage! Preeti get up right now!"
    fblock("SJ", 6702.55, 6704.62, cx=230, tgt=-15.0, **SMOKE),               # "I'm done with you! I don't want you!" (at Jia, 1:51:42)
    fblock("S3", 2367.6, 2369.5, cx=230, z0=1.04, z1=1.10, tgt=-15.0),         # "Haath laga ke dikhana!"
    mblock("M1", "50 Ruppee Kaat Overacting Ke.mp4", 0.0, 3.70),                # "...50 rupay kaat overacting ke"
    fblock("OY", 967.38, 970.85, cx=40, z0=1.0, z1=1.10, tgt=-15.0),            # "Oye!" point-and-glare at camera -> "Okay okay!"
    dict(id="B", kind="voice", raw="01", t0=39.52, t1=52.75, pieces=[
        face(39.52, 1.00, 1.06),                         # "Okay okay! gussa mat ho bhai" (answers the Oye point)
        face(40.95, 1.00, 1.04),                         # "gussa mat ho bhai"
        face(42.34, 1.08, 1.10),                         # awkward beat: live, music out, crickets
        face(44.78, 1.10, 1.10),
        face(46.50, 1.10, 1.25),                         # dramatic push into the beep (doc)
        face(48.00, 1.00, 1.03),
        face(50.05, 1.12, 1.12), face(51.10, 1.00, 1.05),
    ]),
    mblock("M2", "Abhi Maza Aayega Na Bhidu.mp4", 0.0, 3.70),
    dict(id="C", kind="voice", raw="02", t0=0.0, t1=28.45, pieces=[
        face(0.00, 1.00, 1.05),
        ffreeze(1.25, 1111.5, cx=150, z0=1.0, z1=1.06),  # best student: freeze, medal drops on his chest
        face(3.36, 1.00, 1.04),                          # ranking card (left)
        stock(5.50, NASA, 12.0, 3.0),                    # World, Universe: Earth shrinks to a dot
        face(6.95, 1.06, 1.08),                          # specialisation stamp
        film(9.38, 795.0, cx=200),                       # best athlete: standing in goal
        film(11.20, 707.8, cx=200, z0=1.0, z1=1.25, zx=0.45, ay=0.3),   # takes the cigarette to his mouth by the trophy
        ffreeze(12.72, 709.85, cx=200, z0=1.0, z1=1.30, zx=0.55, ay=0.4),  # freeze + zoom on the cigarette (doc)
        face(13.64, 1.00, 1.10),
        face(14.76, 1.00, 1.03),
        film(16.80, 975.6, cx=200),                      # party on the ground
        film(18.72, 986.4, cx=231),                      #   Kabir and Kamal with bottles
        face(20.32, 1.00, 1.04),
        film(21.30, 688.0, cx=231),                      # common sense: whisky poured on the wound
        face(23.15, 1.12, 1.12),
        face(25.30, 1.00, 1.04),                         # "This guy is..." (he points)
        film(26.30, 1192.55, cx=200, z0=1.0, z1=1.12),   # "...Kabir ka tatta": Kabir walks out of the dean's hall past Shiva (19:52)
    ]),
    fblock("SH", 1194.70, 1199.25, cx=200, z0=1.04, z1=1.14, tgt=-15.0),      # Shiva: "I have some bloody respect to the champion!" + hall stands
    dict(id="C2", kind="voice", raw="02", t0=28.45, t1=31.10, pieces=[
        face(28.45, 1.10, 1.10),                         # "I mean, Kabir iska hero hai"
    ]),
    fblock("S4", 1085.95, 1088.55, cx=200, z0=1.02, z1=1.06, tgt=-15.0),      # "Ye Shiva, tu ja yahan se. Aap continue kijiye sir."
    fblock("S5", 867.3, 872.6, cx=200, z0=1.0, z1=1.06, tgt=-15.0),           # headlock: "Ae Kamal, mere liye gates band kar de yaar, please"
    dict(id="D", kind="voice", raw="02", t0=31.45, t1=40.62, pieces=[
        film(31.45, 862.3, cx=200),                      # referee soch raha hai
        face(32.75, 1.00, 1.04),                         # "mujhe kyun toda?" (+ meme)
        film(33.72, 856.7, cx=200),                      # seeti bajayi thi: referee raising the card
        face(35.10, 1.00, 1.04),
        film(36.10, 877.5, cx=200),                      # referee shouts...
        film(36.72, 879.0, cx=200),                      # ...gets smacked (referee only)
        film(37.94, 881.0, cx=200),                      # kam se kam: Kamal shuts the gate
        face(38.55, 1.00, 1.03),
        film(39.10, 1174.55, cx=260),                    # the dean
    ]),
    fblock("D1", 1090.50, 1092.38, cx=231, z0=1.0, z1=1.05, tgt=-15.0),       # "I'm very disappointed with you, Kabir."
    fblock("D2a", 1104.45, 1105.40, cx=260, z0=1.0, z1=1.04, tgt=-15.0),      # "Plus,"
    fblock("D2b", 1106.00, 1107.45, cx=260, z0=1.07, z1=1.12, tgt=-15.0),     # "...one month suspension."
    dict(id="E", kind="voice", raw="02", t0=40.62, t1=44.60, pieces=[
        film(40.62, 1124.4, cx=270, z0=1.0, z1=1.03),
        ffreeze(41.88, 1125.6, cx=270, z0=1.03, z1=1.10),  # frozen on "lifetime ban" + stamp
    ]),
    fblock("BT", 1182.20, 1183.70, cx=200, z0=1.0, z1=1.05, tgt=-15.0),       # "You won't understand, sir."
]


# =====================================================================================================================
# layout
# =====================================================================================================================
def fr(sec):
    return int(round(sec * FPS))


def blen(b):
    return {"voice": lambda: b["t1"] - b["t0"], "film": lambda: b["f1"] - b["f0"], "meme": lambda: b["dur"]}[b["kind"]]()


def layout():
    f = 0
    for b in BLOCKS:
        b["f_start"], b["f_len"] = f, fr(blen(b))
        f += b["f_len"]
    return f


TOTAL_FRAMES = layout()
TOTAL_S = TOTAL_FRAMES / FPS


def O(raw, t):
    for b in BLOCKS:
        if b["kind"] == "voice" and b["raw"] == raw and b["t0"] - 1e-6 <= t <= b["t1"] + 1e-6:
            return (b["f_start"] + fr(t - b["t0"])) / FPS
    raise ValueError((raw, t))


def BS(id_):
    b = next(x for x in BLOCKS if x["id"] == id_)
    return b["f_start"] / FPS, (b["f_start"] + b["f_len"]) / FPS


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def ff(*args):
    return run(["ffmpeg", "-v", "error", "-y", *map(str, args)])


# =====================================================================================================================
# picture
# =====================================================================================================================
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-r", f"{FPS}", "-g", "30", "-bf", "0", "-an"]


def zoom_filter(z0, z1, n, ay=0.2, zx=0.5):
    if abs(z1 - z0) < 1e-6 and abs(z0 - 1) < 1e-6:
        return None
    if abs(z1 - z0) < 1e-6:
        return f"crop=w=iw/{z0}:h=ih/{z0}:x=(iw-ow)*{zx}:y=(ih-oh)*{ay},scale={W}:{H}:flags=lanczos"
    n1 = max(1, n - 1)
    return (f"zoompan=z='{z0}+({z1}-{z0})*(1-cos(PI*min(on/{n1},1)))/2':x='(iw-iw/zoom)*{zx}':y='(ih-ih/zoom)*{ay}'"
            f":d=1:s={W}x{H}:fps={FPS}")


def film_vf(cx):
    assert cx <= 270, "crop would show the NH logo"
    return f"crop={FILM_CROP_W}:{FILM_CROP_H}:{cx}:{FILM_CROP_Y},scale={W}:{H}:flags=lanczos"


def render_piece(p, raw, n, out):
    k = p["k"]
    zf = zoom_filter(p.get("z0", 1.0), p.get("z1", 1.0), n, p.get("ay", 0.2), p.get("zx", 0.5))
    if k == "face":
        vf = f"scale={W}:{H}:flags=lanczos" + ("," + zf if zf else "")
        ff("-ss", f"{p['t']:.4f}", "-i", R / f"01_raw/{raw}.mp4", "-vf", vf + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "film":
        path, off = SL[p.get("sl") or sl_for(p["f"])]
        vf = film_vf(p["cx"]) + f",fps={FPS}" + ("," + zf if zf else "")
        ff("-ss", f"{p['f'] - off:.4f}", "-i", path, "-vf", vf + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "ffreeze":
        path, off = SL[p.get("sl") or sl_for(p["f"])]
        png = B / "stills" / f"ff_{p['f']:.2f}_{p['cx']}.png"
        if not png.exists():
            ff("-ss", f"{p['f'] - off:.4f}", "-i", path, "-frames:v", 1, "-vf", film_vf(p["cx"]), png)
        ff("-loop", 1, "-framerate", f"{FPS}", "-i", png, "-vf", (zf or "null") + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "stock":
        vf = f"setpts=PTS/{p['speed']},fps={FPS},scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.05"
        ff("-ss", f"{p['ss']:.3f}", "-i", p["path"], "-vf", vf + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "meme":
        # framed inset on a blurred, darkened copy of itself (reference technique: never full-bleed)
        fc = (f"[0:v]fps={FPS},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,"
              f"eq=brightness=-0.22:saturation=0.7[bg];[b]scale=-2:740,pad=iw+8:ih+8:4:4:color=0xD9B45A[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-10,format=yuv420p[v]")
        ff("-ss", f"{p['ss']:.3f}", "-i", p["file"], "-filter_complex", fc, "-map", "[v]", "-frames:v", n, *ENC, out)
    else:
        raise ValueError(k)


def build_pieces():
    plist = []
    for b in BLOCKS:
        if b["kind"] == "film":
            p = dict(k="film", f=b["f0"], cx=b["cx"], z0=b["z0"], z1=b["z1"], zx=b["zx"], ay=b["ay"], sl=b.get("sl"))
            plist.append((p, None, b["f_len"], b["id"]))
        elif b["kind"] == "meme":
            plist.append((dict(k="meme", file=b["file"], ss=b["ss"]), None, b["f_len"], b["id"]))
        else:
            ps = b["pieces"]
            for i, p in enumerate(ps):
                s = fr(p["t"] - b["t0"])
                e = fr(ps[i + 1]["t"] - b["t0"]) if i + 1 < len(ps) else b["f_len"]
                plist.append((p, b["raw"], e - s, f"{b['id']}_{i:02d}"))
    outs = []
    for p, raw, n, pid in plist:
        sig = hashlib.md5(json.dumps([p, raw, n, 1], sort_keys=True, default=str).encode()).hexdigest()[:8]
        out = B / "pieces" / f"{pid}_{sig}.mp4"
        if not out.exists():
            for old in (B / "pieces").glob(f"{pid}_*.mp4"):
                old.unlink()
            render_piece(p, raw, n, out)
        outs.append(out)
    (B / "pieces.txt").write_text("".join(f"file '{o}'\n" for o in outs))
    ff("-f", "concat", "-safe", 0, "-i", B / "pieces.txt", "-c", "copy", B / "base.mp4")
    print(f"pieces: {len(outs)}  total {TOTAL_FRAMES} frames = {TOTAL_S:.2f}s")


# =====================================================================================================================
# overlay graphics (Remotion, 05_gfx) -> ProRes 4444 alpha
# =====================================================================================================================
def clip(name, src, ss, dur, cx=None, w=960):
    """pre-cut a muted side-card clip into 05_gfx/public/clips (film: logo-free crop)."""
    out = CLIPS / f"{name}.mp4"
    if not out.exists():
        vf = (film_vf(cx) + "," if cx is not None else "") + f"scale={w}:-2,fps=30"
        ff("-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out)
    return f"clips/{name}.mp4"


def cues():
    c = []
    o1 = lambda t: O("01", t)
    o2 = lambda t: O("02", t)
    c.append(dict(k="dohe", s=o1(7.70), e=o1(10.05)))
    for a, b, txt in ((12.10, 13.64, "Kabir"), (13.66, 14.38, "Preeti"), (14.40, 15.08, "Jia")):
        c.append(dict(k="name", s=o1(a), e=o1(b), text=txt, size=88))
    for a, b, txt in ((17.64, 18.08, "Kitchen"), (18.10, 18.83, "Khet mein car"), (18.85, 19.23, "Bhai ki shaadi"),
                      (19.25, 19.62, "Uske papa ka ghar")):
        c.append(dict(k="name", s=o1(a), e=o1(b), text=txt, top="Location", size=72))
    c.append(dict(k="phone", s=o1(19.75), e=o1(24.30), side="R", behind=True))
    c.append(dict(k="letter", s=o1(35.10), e=o1(38.22), side="L", stamp=2.75, cps=95, behind=True))
    c.append(dict(k="beep", s=o1(47.47), e=o1(47.92), x=1030, y=606, y1=632))
    c.append(dict(k="side", s=o1(48.40), e=o1(50.95), side="L", w=520, y=170, meme=True, behind=True,
                  src=clip("m_sakht", MEME / "Aise_Mai_Bada_Sakht_Launda_Hu_Meme_Video_Download.mp4", 1.0, 3.0)))
    c.append(dict(k="medal", s=o2(1.30), e=o2(3.34), cx=MEDAL[0], cy=MEDAL[1], r=80))
    c.append(dict(k="rank", s=o2(3.30), e=o2(9.30), side="L", rows=[
        dict(k="College", v="#1", at=0.06), dict(k="India", v="#1", at=1.40), dict(k="World", v="#1", at=2.24),
        dict(k="Universe", v="#1", at=2.65)], spec=dict(at=3.95, text="Violence & anger management")))
    sh = BS("SH")[0]
    c.append(dict(k="name", s=sh + 0.30, e=sh + 2.20, text="Shiva", top="Kabir ka tatta", size=88))
    c.append(dict(k="side", s=o2(32.75), e=o2(33.70), side="R", w=500, y=150, meme=True, behind=True,
                  src=clip("m_rajpal", MEME / "Mujhe maro mai koi mandhir ka ghanta rajpal yadav(720P_HD).mp4", 2.4, 1.2)))
    c.append(dict(k="stamp", s=o2(42.36), e=o2(44.55), text="Lifetime ban", sub="No appeal", x=1380, y=760, size=120))
    return c


MEDAL = (1112, 660)    # chest of Kabir in the 18:31.5 freeze (ribbon starts at the collar, y~368)


def build_gfx():
    cs = cues()
    (GFX / "public" / "cues.json").write_text(json.dumps({"dur": TOTAL_S, "cues": cs}, indent=1))
    out = B / "overlay.mov"
    run(["pnpm", "--dir", str(GFX), "exec", "remotion", "render", "src/Root.tsx", "Overlay", str(out), "--codec=prores",
         "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png", "--log=error"], cwd=GFX)
    (B / "behind.json").write_text(json.dumps([[x["s"], x["e"]] for x in cs if x.get("behind")]))
    print("overlay:", out)


# =====================================================================================================================
# speaker matte for graphics that go behind him
# =====================================================================================================================
def build_matte():
    spans = json.loads((B / "behind.json").read_text())
    for i, (s, e) in enumerate(spans):
        d = B / "matte" / f"span{i:02d}"
        key = f"{s:.4f}-{e:.4f}"
        if (d / "done").exists() and (d / "done").read_text() == key:
            continue
        shutil.rmtree(d, ignore_errors=True)
        (d / "in").mkdir(parents=True)
        (d / "raw").mkdir()
        (d / "m").mkdir()
        ff("-ss", f"{s:.4f}", "-t", f"{e - s:.4f}", "-i", B / "base.mp4", "-vf", "scale=960:540", d / "in/%04d.png")
        run(["rembg", "p", "-m", "u2net_human_seg", "-om", str(d / "in"), str(d / "raw")])
        run(["uv", "run", "--no-project", "-q", "--with", "numpy", "--with", "pillow", "--with", "scipy", "python", "-I",
             str(R / "tools/clean_matte_dir.py"), str(d / "raw"), str(d / "m")])
        (d / "done").write_text(key)
        print(f"matte span {i}: {s:.2f}-{e:.2f}")


# =====================================================================================================================
# audio
# =====================================================================================================================
def load(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.4f}"]
    if t is not None:
        cmd += ["-t", f"{t:.4f}"]
    cmd += ["-i", str(path), "-vn"]
    if af:
        cmd += ["-af", af]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype="<f4").reshape(-1, 2).copy()


def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", p.stderr.decode())
    return float(m[-1]) if m else -70.0


def db(x):
    return 10 ** (x / 20)


def place(mix, arr, t_s, gain=1.0):
    a = int(round(t_s * SR))
    n = min(len(arr), len(mix) - a)
    if n > 0 and a >= 0:
        mix[a:a + n] += arr[:n] * gain


def curve(points, n):
    return 10 ** (np.interp(np.arange(n), np.array([p[0] for p in points]) * SR, np.array([p[1] for p in points])) / 20)


def declick(x, label):
    Bk = 240
    n = len(x) // Bk
    P = np.abs(x[:n * Bk]).reshape(n, Bk).max(1)
    y = x.copy()
    for i in range(n):
        nb = np.concatenate([P[max(0, i - 12):max(0, i - 1)], P[i + 2:min(n, i + 13)]])
        if len(nb) and P[i] > 0.08 and P[i] > 10.0 * np.median(nb):
            s, e = max(i * Bk - 72, 1), min((i + 1) * Bk + 216, len(y) - 2)
            y[s:e] = np.linspace(y[s - 1], y[e], e - s)
            print(f"  declick {label}: {s / SR:.4f}s")
    return y


def chain(x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", VOICE_CHAIN, "-ac", "2",
                        "-ar", str(SR), "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype="<f4").reshape(-1, 2).copy()


S_LIB, S_A, S_V3 = LIB / "sfx", R / "assets/sfx", R / "assets/sfx_v3"
# (file, raw, raw-time, peak dBFS, start-in-file, max length, label)
SFX = [
    (S_LIB / "es_whoosh_soft.wav", "01", 7.66, -19, 0, 0.9, "dohe card in"),
    (S_LIB / "es_whoosh_mid.wav", "01", 10.86, -17, 0, 0.7, "mantra montage in"),
    (S_LIB / "es_lowhit.wav", "01", 11.20, -19, 0, 0.35, "cut hit"), (S_LIB / "es_lowhit.wav", "01", 11.50, -19, 0, 0.35, "cut hit"),
    (S_LIB / "es_lowhit.wav", "01", 11.80, -19, 0, 0.35, "cut hit"),
    (S_LIB / "es_whoosh_soft.wav", "01", 12.08, -16, 0, 0.9, "girls montage"),
    (S_LIB / "es_whoosh_soft.wav", "01", 17.60, -16, 0, 0.9, "places montage"),
    (S_V3 / "es_phone_vibrate.wav", "01", 19.95, -17, 0.0, 1.0, "phone buzz"),
    (S_V3 / "es_phone_ring.wav", "01", 21.30, -13, 0.94, 0.85, "phone ring in the pause"),
    (S_LIB / "es_whoosh_mid.wav", "01", 24.72, -16, 0, 0.7, "fight montage"),
    (S_LIB / "es_lowhit.wav", "01", 25.75, -15, 0, 0.4, "slap"), (S_LIB / "es_lowhit.wav", "01", 26.95, -15, 0, 0.4, "table"),
    (S_V3 / "es_boxing_bell.wav", "01", 29.92, -10, 0.0, 2.2, "WWE bell"),
    (S_LIB / "es_whoosh_mid.wav", "01", 35.06, -17, 0, 0.8, "letter in"),
    (S_LIB / "es_typing.wav", "01", 35.55, -23, 0, 1.4, "letter typing"),
    (S_LIB / "es_stamp.wav", "01", 37.85, -6, 0, 0.4, "RESIGNED stamp"), (S_LIB / "es_lowhit.wav", "01", 37.85, -15, 0, 1.0, "stamp weight"),
    (S_LIB / "es_riser.wav", "01", 38.30, -18, 0, 1.2, "riser into the shouts"),
    (S_V3 / "es_crickets.wav", "01", 43.25, -22, 56.0, 1.5, "awkward crickets"),
    (S_LIB / "es_riser.wav", "01", 46.46, -16, 0, 1.0, "riser into beep"),
    (S_A / "synth_censor_beep_1k.wav", "01", 47.47, -12, 0, 0.41, "censor beep"),
    (S_LIB / "es_pop.wav", "01", 48.40, -17, 0, 0.5, "meme in"),
    (S_LIB / "shutter.wav", "02", 1.25, -11, 0, 0.4, "freeze"),
    (S_LIB / "es_whoosh_air.wav", "02", 1.30, -15, 0, 0.6, "medal drop"), (S_LIB / "es_chime.wav", "02", 1.85, -15, 0, 1.6, "medal ding"),
    (S_LIB / "es_click.wav", "02", 3.36, -10, 0, 0.2, "rank row"), (S_LIB / "es_click.wav", "02", 4.70, -10, 0, 0.2, "rank row"),
    (S_LIB / "es_riser.wav", "02", 4.60, -18, 0, 0.95, "riser into universe"),
    (S_LIB / "es_whoosh_air.wav", "02", 5.48, -11, 0, 0.6, "universe whoosh"), (S_LIB / "es_lowhit.wav", "02", 5.95, -13, 0, 1.2, "universe hit"),
    (S_LIB / "es_stamp.wav", "02", 7.25, -10, 0, 0.4, "specialisation slam"),
    (S_LIB / "shutter.wav", "02", 12.72, -10, 0, 0.4, "cigarette freeze"),
    (S_LIB / "es_whoosh_soft.wav", "02", 26.22, -16, 0, 0.9, "into Shiva's entrance"),
    (S_LIB / "es_record_scratch.wav", "02", 27.88, -8, 0, 0.55, "record scratch on tatta"),
    (S_LIB / "es_pop.wav", "02", 32.75, -17, 0, 0.5, "meme in"),
    (S_A / "es_whistle_ref01.wav", "02", 34.30, -12, 0, 0.54, "referee whistle"),
    (S_LIB / "es_lowhit.wav", "02", 36.74, -12, 0, 0.6, "smack"),
    (S_V3 / "es_gate_slam.wav", "02", 37.94, -11, 0.38, 1.6, "gate slam"),
    (S_LIB / "es_stamp.wav", "02", 42.36, -4, 0, 0.4, "LIFETIME BAN stamp"), (S_LIB / "es_boom.wav", "02", 42.36, -9, 0, 2.2, "ban boom"),
]


def build_audio():
    N = int(TOTAL_S * SR) + SR
    vfull = {r: chain(declick(load(R / f"assets/voice/raw{r}.wav")[:, 0], r)) for r in ("01", "02")}
    a, b, fd = int(47.47 * SR), int(47.88 * SR), int(0.008 * SR)      # censor the profanity under the beep
    v = vfull["01"]
    v[a:b] = 0
    v[a - fd:a] *= np.linspace(1, 0, fd)[:, None]
    v[b:b + fd] *= np.linspace(0, 1, fd)[:, None]
    voice = np.zeros((N, 2), np.float32)
    film_a = np.zeros((N, 2), np.float32)
    spans = []
    for blk in BLOCKS:
        t0 = blk["f_start"] / FPS
        if blk["kind"] == "voice":
            place(voice, vfull[blk["raw"]][int(blk["t0"] * SR):int(blk["t1"] * SR)], t0)
            continue
        if blk["kind"] == "film":
            path, off = SL[blk.get("sl") or sl_for(blk["f0"])]
            seg = load(path, ss=blk["f0"] - off, t=blk["f1"] - blk["f0"])
        else:
            seg = load(blk["file"], ss=blk["ss"], t=blk["dur"])
        seg = seg * min(db(10), db(blk["tgt"] - lufs(seg)))
        fdn = int(0.03 * SR)
        seg[:fdn] *= np.linspace(0, 1, fdn)[:, None]
        seg[-fdn:] *= np.linspace(1, 0, fdn)[:, None]
        place(film_a, seg, t0)
        spans.append((t0, t0 + blk["f_len"] / FPS))
    voice *= db(-16 - lufs(voice[: int(TOTAL_S * SR)]))
    sfx = np.zeros((N, 2), np.float32)
    for path, raw, t, peak, ss, mx, label in SFX:
        x = load(path, ss=ss if ss else None, t=mx)
        x = x / (np.abs(x).max() + 1e-9) * db(peak)
        fo = min(len(x) // 3, int(0.04 * SR))
        x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        place(sfx, x, O(raw, t))
    bed = load(LIB / "music/comic_whogoesthere.wav", ss=6.0, t=TOTAL_S + 1.0, af="highpass=f=110,lowpass=f=9500")
    bed = np.vstack([bed, np.zeros((max(0, N - len(bed)), 2), np.float32)])[:N]
    bed *= db(-34 - lufs(bed[: int(TOTAL_S * SR)]))
    pts = [(0.0, -45), (0.8, 0.0)]
    merged = []
    for s0, s1 in spans:
        if merged and s0 - merged[-1][1] < 0.3:
            merged[-1] = (merged[-1][0], s1)
        else:
            merged.append((s0, s1))
    for s0, s1 in merged:
        pts += [(s0 - 0.12, 0.0), (s0 - 0.02, -50), (s1 - 0.02, -50), (s1 + 0.55, 0.0)]
    for r, a_, b_ in (("01", 43.00, 44.70), ("01", 46.50, 47.95), ("02", 27.80, 29.10)):      # awkward beat, pre-beep, scratch
        pts += [(O(r, a_), 0.0), (O(r, a_ + 0.25), -50), (O(r, b_ - 0.1), -50), (O(r, b_) + 0.5, 0.0)]
    pts += [(O("02", 16.55), 0.0), (O("02", 16.80), -7), (O("02", 20.10), -7), (O("02", 20.50), 0.0)]          # party swell
    pts += [(TOTAL_S - 0.6, 0.0), (TOTAL_S - 0.1, -50)]
    pts.sort(key=lambda p: p[0])
    clean = []
    for p in pts:
        if not clean or p[0] > clean[-1][0]:
            clean.append(p)
    bed *= curve(clean, N)[:, None]
    party = load(LIB / "music/goodtimes.wav", ss=18.0, t=4.0, af="highpass=f=110,lowpass=f=9500")
    party *= db(-31 - lufs(party))
    pa, pb = O("02", 16.70), O("02", 20.35)
    party = party[: int((pb - pa) * SR)]
    fi = int(0.25 * SR)
    party[:fi] *= np.linspace(0, 1, fi)[:, None]
    party[-fi:] *= np.linspace(1, 0, fi)[:, None]
    place(bed, party, pa)
    cut = int(TOTAL_S * SR)
    mix = (voice + film_a + sfx + bed)[:cut]
    ef = int(0.45 * SR)
    mix[cut - ef:] *= np.linspace(1, 0, ef)[:, None]
    mix *= db(-14 - lufs(mix))
    pcm = B / "audio" / "mix_pre.f32"
    pcm.write_bytes(mix.astype("<f4").tobytes())
    ff("-f", "f32le", "-ar", SR, "-ac", 2, "-i", pcm, "-af", "alimiter=limit=0.668:attack=3:release=60:level=disabled", "-c:a", "pcm_s24le",
       B / "audio" / "mix.wav")
    for k, a_ in dict(voice=voice, film=film_a, sfx=sfx, music=bed).items():
        print(f"  {k:6s} {lufs(a_[:cut]):6.1f} LUFS")


# =====================================================================================================================
# final: base -> overlay -> speaker matte back on top (behind spans) -> fade out
# =====================================================================================================================
def final(out_name="kabir_roast_cut_raw01-02_v3.mp4"):
    spans = json.loads((B / "behind.json").read_text())
    # 1) each behind span -> its own short alpha clip (speaker cut out), so the main graph never splits/trims the base
    for i, (s, e) in enumerate(spans):
        d = B / "matte" / f"span{i:02d}"
        n = len(list((d / "m").glob("*.png")))
        ff("-ss", f"{s:.5f}", "-i", B / "base.mp4", "-framerate", f"{FPS}", "-i", d / "m/%04d.png",
           "-filter_complex", f"[1:v]scale={W}:{H},format=gray[m];[0:v]format=yuva444p10le[b];[b][m]alphamerge[v]",
           "-map", "[v]", "-frames:v", str(n), "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
           d / "fg.mov")
    inputs = ["-i", "base.mp4", "-i", "overlay.mov"]
    for i, (s, _) in enumerate(spans):
        inputs += ["-itsoffset", f"{s:.5f}", "-i", f"matte/span{i:02d}/fg.mov"]
    inputs += ["-i", "audio/mix.wav"]
    K = len(spans)
    fc = ["[1:v]format=yuva444p10le[ov]", "[0:v][ov]overlay=0:0:eof_action=pass:format=auto[c0]"]
    for i in range(K):
        fc.append(f"[c{i}][{i + 2}:v]overlay=0:0:eof_action=pass:format=auto[c{i + 1}]")
    fc.append(f"[c{K}]fade=t=out:st={TOTAL_S - 0.45:.3f}:d=0.45,format=yuv420p[vout]")
    outdir = R / "04_edits"
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{K + 2}:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", f"{FPS}", "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-t", f"{TOTAL_S:.4f}", str(outdir / out_name)]
    run(cmd, cwd=B)
    print("final:", outdir / out_name, f"{TOTAL_S:.2f}s")


if __name__ == "__main__":
    st = set(sys.argv[1:]) or {"pieces", "gfx", "matte", "audio", "final"}
    print(f"timeline {TOTAL_S:.2f}s")
    if "pieces" in st:
        build_pieces()
    if "gfx" in st:
        build_gfx()
    if "matte" in st:
        build_matte()
    if "audio" in st:
        build_audio()
    if "final" in st:
        final()
