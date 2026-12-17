#!/usr/bin/env python3
"""Kabir Singh roast: first cut of raws 01 + 02 (intro + football section).

Everything is code-first and reproducible: edit the data blocks below, re-run.
  uv run --no-project -q --with numpy --with pillow python build_cut.py [pieces] [gfx] [audio] [final]   (default: all)

Sources
  voice + face-cam : 01_raw/01.mp4, 02.mp4   (client's own footage)
  film excerpts    : 03_film/*.mp4           (short slices of the YouTube upload the client named; each clip <= ~5 s)
  SFX / music      : Long form/_library (Epidemic Sound, licensed via the client's connector), assets/sfx (one Epidemic
                     whistle + two synthesised sounds), no ripped meme audio
  graphics         : drawn from scratch in gfx.py
"""
import hashlib, json, math, pathlib, re, subprocess, sys
import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gfx

R = pathlib.Path(__file__).resolve().parents[1]
LIB = R.parent / "Long form" / "_library"
B = R / "build"
for d in ("pieces", "gfx", "stills", "audio"):
    (B / d).mkdir(parents=True, exist_ok=True)
FPS = 30000 / 1001
W, H = 1920, 1080
SR = 48000
FONTDIR = str(pathlib.Path.home() / "Library/Fonts")
VOICE_CHAIN = ("highpass=f=80,afftdn=nr=8:nf=-42,equalizer=f=280:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=1.5,"
               "acompressor=threshold=-20dB:ratio=3:attack=10:release=120,deesser")

SL = {"main": (R / "03_film/film_13m30-22m00.mp4", 810.0),
      "pre": (R / "03_film/film_12m00-13m30.mp4", 720.0),
      "aish": (R / "03_film/film_1h38m30-1h39m30.mp4", 5910.0)}
FILM_CROP_Y, FILM_CROP_W, FILM_CROP_H = 130, 1458, 820      # active picture 1920x820 -> 16:9 centre crop (also drops the uploader's corner logo)


# =====================================================================================================================
# EDIT DECISION LIST (raw-time seconds for voice blocks, film seconds for film pieces)
# =====================================================================================================================
def face(t, z0=1.0, z1=1.0):                      return dict(k="face", t=t, z0=z0, z1=z1)
def film(t, sl, f, cx=231, z0=1.0, z1=1.0):       return dict(k="film", t=t, sl=sl, f=f, cx=cx, z0=z0, z1=z1)
def ffreeze(t, sl, f, cx=231, z0=1.0, z1=1.0, png=None): return dict(k="ffreeze", t=t, sl=sl, f=f, cx=cx, z0=z0, z1=z1, png=png)
def fface(t, ts, z0=1.0, z1=1.0):                 return dict(k="fface", t=t, ts=ts, z0=z0, z1=z1)
def stars(t):                                     return dict(k="stars", t=t)


BLOCKS = [
    dict(id="B1a", kind="voice", raw="01", t0=0.0, t1=11.82, pieces=[
        face(0.00, 1.00, 1.07),                      # hook on his face, slow push
        face(5.60, 1.12, 1.12),                      # alternate framing on the sentence change
        face(8.90, 1.12, 1.20), face(9.20, 1.20, 1.20),   # punch on "dohe"
        film(10.00, "main", 1115.0, cx=262, z1=1.06),    # "ek hi life mantra": Kabir close-up (script marker 18:35)
    ]),
    # STANDALONE DIALOGUE BEAT 1 (film audio, no commentary): the roaster sets up "his one life mantra", the film delivers it.
    dict(id="M1", kind="film", sl="main", f0=1156.22, f1=1157.90, cx=200, z1=1.03, tgt=-15.0),               # "I don't need that and neither does this college."
    dict(id="M2", kind="film", sl="main", f0=1158.85, f1=1160.22, cx=200, z0=1.12, z1=1.16, tgt=-15.0),      # "...And frankly, sir, I don't care." (punch-in)
    dict(id="B1b", kind="voice", raw="01", t0=12.10, t1=39.52, pieces=[
        film(12.10, "main", 1274.0),                     # montage: Kabir
        film(13.65, "main", 1271.5, cx=300),             #          Preeti (white kurta, walking, 21:11.5)
        film(14.40, "aish", 5921.65, cx=120),            #          Aishwarya (close-up starts at 1:38:41.6)
        face(15.10), face(17.60, 1.10, 1.10), face(19.60, 1.10, 1.15),
        face(21.30, 1.00, 1.00),                         # the 1-second comic pause before "alag hai": wide, deadpan
        face(22.10, 1.00, 1.16), face(22.40, 1.16, 1.16),
        film(24.50, "main", 934.6),                      # fight montage: "sabko pel raha hai"
        film(25.75, "main", 938.2),
        film(27.05, "main", 962.0, cx=200),              # "ladka ho ya ladki"
        film(28.00, "main", 942.2),
        face(28.80), face(29.90, 1.00, 1.16), face(30.20, 1.16, 1.16),   # bell on "WWE", punch-in
        film(31.40, "main", 1308.6),                     # "khana nahi khana": blurred plate in front of him
        film(32.78, "main", 1244.45, cx=120),            # "cigarette": hoodie scene, cigarette in mouth (20:44.5)
        film(33.98, "main", 981.6),                      # "daaru"
        face(35.05, 1.00, 1.08), face(36.85, 1.08, 1.08),   # liver / resignation letter on the side
        face(38.25, 1.00, 1.10),                         # "Aur Kabir ka gussa dekho..." (eyebrow)
    ]),
    dict(id="F1", kind="film", sl="main", f0=967.0, f1=970.5, cx=40),      # film audio: Kabir shouting "wapas rakh use!"
    dict(id="B2", kind="voice", raw="01", t0=39.52, t1=52.75, pieces=[
        ffreeze(39.52, "main", 970.4, cx=40, z1=1.10),   # "gussa mat ho bhai" over his angry face
        face(42.20),
        fface(43.30, 43.35, 1.0, 1.06),                  # freeze + silence: "galti se yaar" (awkward beat)
        face(44.70, 1.10, 1.10),
        face(46.50, 1.10, 1.25),                         # dramatic zoom into the beep
        face(48.00), face(50.05, 1.12, 1.12), face(51.10, 1.00, 1.06),
    ]),
    dict(id="F2", kind="film", sl="pre", f0=749.0, f1=753.8, cx=231),      # film audio: the match
    dict(id="B3", kind="voice", raw="02", t0=0.0, t1=31.45, pieces=[
        face(0.00, 1.00, 1.06), face(2.05, 1.10, 1.10),
        stars(5.95),                                     # "...and Universe"
        face(6.95),                                      # the 2.4 s pause: face reads the ranking card
        film(9.30, "main", 842.0, cx=250),               # "best athlete": Kabir in goal
        ffreeze(11.15, "pre", 731.2, z0=1.00, z1=1.08),  # "player on the pitch..."
        ffreeze(12.70, "pre", 731.2, z0=1.08, z1=1.18, png="cig"),   # "...cigarette" (drawn on)
        face(13.60, 1.00, 1.10),
        film(14.70, "pre", 755.0),                       # "game jeet chuka hai": crowd
        film(16.70, "main", 986.0),                      # "party ground pe": bottles on the pitch
        face(20.20, 1.00, 1.10), face(23.15, 1.12, 1.12), face(25.30),
        fface(27.90, 27.96, 1.0, 1.04),                  # freeze on "tatta" + record scratch
        face(29.55, 1.12, 1.12),
    ]),
    dict(id="F3", kind="film", sl="main", f0=864.6, f1=868.4, cx=231),     # film audio: referee clip (script marker 14:28)
    dict(id="B4a", kind="voice", raw="02", t0=31.45, t1=40.62, pieces=[
        film(31.45, "main", 863.0, z1=1.05),             # "Referee soch raha hai"
        film(33.30, "main", 869.0),                      # "maine toh bas seeti bajayi thi"
        film(35.05, "main", 896.6, cx=150, z1=1.05),     # "mehnat kar... marne ki ya bachne ki"
        face(38.50),
        film(39.10, "main", 1174.55, cx=300),             # the dean (silent B-roll under "dean bhi isko samjha raha hai"; shot is 1174.49-1176.20 so stay inside it)
    ]),
    # STANDALONE DIALOGUE BEAT 2 (film audio, no commentary): the dean's own words set up "suspension nahi, lifetime ban"
    dict(id="D1", kind="film", sl="main", f0=1090.50, f1=1092.38, cx=231, z1=1.05, tgt=-15.0),               # Kabir looks up; dean (off screen): "I'm very disappointed with you, Kabir."
    dict(id="D2a", kind="film", sl="main", f0=1104.45, f1=1105.40, cx=300, z1=1.04, tgt=-15.0),    # dean: "Plus,"
    dict(id="D2b", kind="film", sl="main", f0=1106.00, f1=1107.45, cx=300, z0=1.07, z1=1.12, tgt=-15.0),   # "...one month suspension." (jump cut over his 1 s pause)
    dict(id="B4b", kind="voice", raw="02", t0=40.62, t1=44.60, pieces=[
        film(40.62, "main", 1170.0, cx=270),             # Kabir; stamp lands on "lifetime ban"
        ffreeze(43.45, "main", 1172.9, cx=270, z1=1.04),
    ]),
    # STANDALONE DIALOGUE BEAT 3 (button): Kabir's deadpan answer to the dean, film audio, then fade out
    dict(id="BT", kind="film", sl="main", f0=1182.20, f1=1183.70, cx=200, z1=1.05, tgt=-15.0),               # "You won't understand, sir."
]

# overlay graphics: (name, generator call, raw, raw start time)
OVERLAYS = [
    ("tag", lambda: gfx.tag_chip(dur=2.4), "01", 0.80),
    ("chip_kabir", lambda: gfx.name_chip("KABIR", 1.35), "01", 12.30),
    ("chip_preeti", lambda: gfx.name_chip("PREETI", 0.75), "01", 13.65),
    ("chip_aish", lambda: gfx.name_chip("AISHWARYA", 0.70), "01", 14.40),
    ("letter", lambda: gfx.letter_card(dur=2.45, stamp_at=1.20), "01", 36.85),
    ("beep", lambda: gfx.beep_chip(0.45), "01", 47.47),
    ("medal", lambda: gfx.medal(2.4), "02", 2.30),
    ("rank", lambda: gfx.rank_card(5.4, row_times=(0.10, 0.90, 1.85), spec_time=3.15), "02", 3.85),
    ("ban", lambda: gfx.banned_stamp(2.2), "02", 42.36),
]

# captions: (raw, start, end, text).  *word* = yellow, {{word}} = red.  Text follows what is actually said on the audio.
CAPS = [
    ("01", 0.00, 1.45, "Bas yehi *apradh*"), ("01", 1.50, 2.95, "main har baar karta hoon"),
    ("01", 3.08, 3.98, "*Aadmi* hoon,"), ("01", 4.04, 4.95, "aadmi se *pyaar* karta hoon"),
    ("01", 5.62, 6.60, "Aaj hum jis *movie* ke"), ("01", 6.62, 7.80, "baare mein baat karne wale hain,"),
    ("01", 7.82, 8.90, "usmein hum *Kabir* ke"), ("01", 8.96, 9.95, "*dohe* seekhenge."),
    ("01", 10.08, 11.60, "Iska ek hi *life mantra* hai"),
    ("01", 12.34, 13.62, "Ye woh *aadmi* hai"), ("01", 13.66, 15.05, "jisse har *ladki* pyaar karti hai"),
    ("01", 15.14, 16.30, "aur ye khud bhi"), ("01", 16.34, 17.50, "kisi se bhi pyaar kar leta hai"),
    ("01", 17.64, 19.15, "Jab mann kare, jahan *mann* kare."),
    ("01", 19.64, 21.25, "Bhai ka *love language* thoda..."), ("01", 22.10, 24.30, "*alag* hai."),
    ("01", 24.76, 26.00, "Aur movie mein ye banda"), ("01", 26.00, 27.00, "sabko *pel* raha hai."),
    ("01", 27.10, 28.00, "Ladka ho ya ladki,"), ("01", 28.00, 28.75, "kisi ko nahi chhod raha."),
    ("01", 28.82, 29.90, "Bhai ka *college* hai ya"), ("01", 29.90, 31.40, "{{WWE}} ka training centre?"),
    ("01", 31.40, 32.78, "Aur isko khana nahi khana."), ("01", 32.78, 34.00, "Bas *cigarette* aur"),
    ("01", 34.00, 35.05, "*daaru* pe zinda rehna hai."),
    ("01", 35.08, 36.60, "Kabir ka *liver* roz subah"), ("01", 36.60, 38.20, "uthkar *resignation letter* likhta hoga."),
    ("01", 38.26, 39.50, "Aur Kabir ka {{gussa}} dekho..."),
    ("01", 39.56, 42.25, "Okay, okay! {{Gussa mat ho}} bhai."),
    ("01", 42.34, 43.40, "Mere muh se nikal gayi thi,"), ("01", 43.40, 44.70, "galti se yaar."),
    ("01", 44.78, 46.45, "Kabir ke paas do hi *kaam* hain:"), ("01", 46.58, 47.40, "ek *ladai* aur"),
    ("01", 47.42, 47.95, "{{*****}}"),
    ("01", 48.42, 49.95, "Samajh gaye na?"), ("01", 50.12, 50.90, "I'm a *smart boy!*"),
    ("01", 51.16, 52.50, "Chalo *shuru* karte hain."),
    ("02", 0.00, 1.25, "Anyway,"), ("02", 1.30, 2.95, "*Kabir* best student hai."),
    ("02", 3.36, 4.60, "*Topper* of college,"), ("02", 4.70, 5.50, "India,"), ("02", 5.54, 6.95, "*World*, *Universe*!"),
    ("02", 9.38, 10.90, "Best *athlete* bhi hai."), ("02", 11.20, 12.70, "Jab player pitch pe hi"),
    ("02", 12.72, 13.60, "*cigarette* pee raha hai"), ("02", 13.64, 14.55, "toh *stamina* toh hoga hi."),
    ("02", 14.76, 16.75, "Bhai apna *game* jeet chuka hai"), ("02", 16.80, 18.70, "aur *party* usne ground pe"),
    ("02", 18.72, 20.35, "chalu kar di, bas *chakne* ki kami thi"),
    ("02", 20.32, 21.25, "Apparently"), ("02", 21.30, 23.10, "*common sense* naam ki koi cheez nahi hai."),
    ("02", 23.22, 24.20, "Sorry, sorry, sorry,"), ("02", 24.18, 25.32, "batana bhool gaya."),
    ("02", 25.34, 26.55, "This guy is"), ("02", 26.60, 28.40, "{{Kabir ka tatta!}}"),
    ("02", 28.58, 29.55, "I mean,"), ("02", 30.16, 30.98, "Kabir iska *hero* hai."),
    ("02", 31.70, 32.72, "Referee soch raha hai,"), ("02", 32.78, 33.65, "mujhe *kyun* toda?"),
    ("02", 33.72, 35.05, "Maine toh bas *seeti* bajayi thi!"),
    ("02", 35.12, 36.70, "Abe bhai, thodi toh *mehnat* kar"), ("02", 36.72, 37.90, "*marne* ki ya *bachne* ki,"),
    ("02", 37.94, 38.55, "kam se kam."),
    ("02", 39.00, 39.74, "Aur *college* ke *dean* bhi"), ("02", 39.76, 40.46, "isko samjha raha hai."),
    ("02", 40.66, 41.75, "Bhai ko *suspension* nahi,"), ("02", 41.88, 43.50, "seedha {{lifetime ban}} milna chahiye."),
]

# captions for the film-audio beats: (block id, start offset into the block, end offset, text).  Words verified on the isolated clips
# with a local mlx-whisper pass (see tools/film_ftx.py).  Quote marks tell the viewer the line is the film's, not the roaster's.
FILM_CAPS = [
    ("M1", 0.10, 1.66, "\"I don't need that\\Nand neither does this college.\""),
    ("M2", 0.10, 1.36, "\"And frankly, sir, {{I don't care.}}\""),
    ("D1", 0.40, 1.86, "\"I'm very disappointed\\Nwith you, Kabir.\""),
    ("D2a", 0.22, 0.95, "\"Plus,\""),
    ("D2b", 0.22, 1.43, "\"One month {{suspension.}}\""),
    ("BT", 0.22, 1.48, "\"Aap nahi samjhenge, sir.\""),
]

# SFX cues: (file, raw, raw time, peak dBFS, start offset into file, max length, label)
S_LIB, S_ASSET = LIB / "sfx", R / "assets/sfx"
SFX = [
    (S_LIB / "es_whoosh_soft.wav", "01", 12.12, -15, 0.0, 0.9, "montage whoosh"),
    (S_LIB / "es_pop.wav", "01", 13.66, -14, 0.0, 0.6, "chip pop (Preeti)"),
    (S_LIB / "es_pop.wav", "01", 14.41, -14, 0.0, 0.6, "chip pop (Aishwarya)"),
    (S_ASSET / "synth_ring_bell_x3.wav", "01", 29.96, -11, 0.0, 1.5, "ring bell on WWE"),
    (S_LIB / "es_whoosh_mid.wav", "01", 36.80, -16, 0.0, 0.8, "letter slides in"),
    (S_LIB / "es_typing.wav", "01", 37.05, -22, 0.0, 0.95, "letter typing"),
    (S_LIB / "es_stamp.wav", "01", 38.05, -6, 0.0, 0.4, "RESIGNED stamp"),
    (S_LIB / "es_lowhit.wav", "01", 38.05, -15, 0.0, 1.2, "stamp weight"),
    (S_LIB / "es_riser.wav", "01", 46.46, -16, 0.0, 1.0, "riser into beep"),
    (S_ASSET / "synth_censor_beep_1k.wav", "01", 47.47, -12, 0.0, 0.41, "censor beep"),
    (S_LIB / "es_chime.wav", "02", 2.50, -16, 0.0, 1.6, "medal ding"),
    (S_LIB / "es_click.wav", "02", 3.95, -9, 0.0, 0.2, "rank row 1"),
    (S_LIB / "es_click.wav", "02", 4.75, -9, 0.0, 0.2, "rank row 2"),
    (S_LIB / "es_click.wav", "02", 5.70, -9, 0.0, 0.2, "rank row 3"),
    (S_LIB / "es_riser.wav", "02", 5.00, -17, 0.0, 0.95, "riser into universe"),
    (S_LIB / "es_whoosh_air.wav", "02", 5.95, -11, 0.0, 0.6, "universe whoosh"),
    (S_LIB / "es_lowhit.wav", "02", 5.97, -13, 0.0, 1.2, "universe hit"),
    (S_LIB / "es_stamp.wav", "02", 7.00, -10, 0.0, 0.4, "specialisation slam"),
    (S_LIB / "shutter.wav", "02", 12.70, -9, 0.0, 0.4, "freeze shutter"),
    (S_LIB / "es_record_scratch.wav", "02", 27.90, -8, 0.0, 0.93, "record scratch on tatta"),
    (S_ASSET / "es_whistle_ref01.wav", "02", 34.44, -12, 0.0, 0.54, "referee whistle"),
    (S_LIB / "es_stamp.wav", "02", 42.36, -4, 0.0, 0.4, "LIFETIME BAN stamp"),
    (S_LIB / "es_boom.wav", "02", 42.36, -8, 0.0, 2.2, "ban boom"),
]


# =====================================================================================================================
# timeline arithmetic
# =====================================================================================================================
def fr(sec):
    return int(round(sec * FPS))


def layout():
    f = 0
    for b in BLOCKS:
        dur = (b["t1"] - b["t0"]) if b["kind"] == "voice" else (b["f1"] - b["f0"])
        b["f_start"], b["f_len"] = f, fr(dur)
        f += b["f_len"]
    return f


TOTAL_FRAMES = layout()
TOTAL_S = TOTAL_FRAMES / FPS


def O(raw, t):
    """output time (s) of raw-time t in voice block(s) of that raw."""
    for b in BLOCKS:
        if b["kind"] == "voice" and b["raw"] == raw and b["t0"] - 1e-6 <= t <= b["t1"] + 1e-6:
            return (b["f_start"] + fr(t - b["t0"])) / FPS
    raise ValueError((raw, t))


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def ff(*args, quiet=True):
    return run(["ffmpeg", "-v", "error" if quiet else "info", "-y", *map(str, args)])


# =====================================================================================================================
# picture pieces
# =====================================================================================================================
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-r", f"{FPS}", "-g", "30", "-bf", "0", "-an"]


def zoom_filter(z0, z1, n, ay=0.2):
    if abs(z1 - z0) < 1e-6 and abs(z0 - 1) < 1e-6:
        return None
    if abs(z1 - z0) < 1e-6:
        return f"crop=w=iw/{z0}:h=ih/{z0}:x=(iw-ow)/2:y=(ih-oh)*{ay},scale={W}:{H}:flags=lanczos"
    n1 = max(1, n - 1)
    return (f"zoompan=z='{z0}+({z1}-{z0})*(1-cos(PI*min(on/{n1},1)))/2':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*{ay}':d=1:s={W}x{H}:fps={FPS}")


def still_from(src, ss, vf, name):
    out = B / "stills" / name
    if not out.exists():
        ff("-ss", f"{ss:.3f}", "-i", src, "-frames:v", 1, "-vf", vf, out)
    return out


def film_vf(cx):
    return f"crop={FILM_CROP_W}:{FILM_CROP_H}:{cx}:{FILM_CROP_Y},scale={W}:{H}:flags=lanczos"


def render_piece(p, raw, n, out):
    k = p["k"]
    z0, z1 = p.get("z0", 1.0), p.get("z1", 1.0)
    zf = zoom_filter(z0, z1, n)
    if k == "face":
        src = R / f"01_raw/{raw}.mp4"
        vf = zf or f"scale={W}:{H}:flags=lanczos"
        if zf and zf.startswith("crop"):
            pass
        ff("-ss", f"{p['t']:.4f}", "-i", src, "-vf", vf + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "film":
        path, off = SL[p["sl"]]
        vf = film_vf(p["cx"]) + f",fps={FPS}"
        if zf:
            vf += "," + zf
        ff("-ss", f"{p['f'] - off:.4f}", "-i", path, "-vf", vf + ",format=yuv420p", "-frames:v", n, *ENC, out)
    elif k == "ffreeze":
        path, off = SL[p["sl"]]
        png = still_from(path, p["f"] - off, film_vf(p["cx"]), f"{p['sl']}_{p['f']:.2f}_{p['cx']}.png")
        if p.get("png") == "cig":
            im = Image.open(png).convert("RGBA")
            gfx.draw_cigarette(im, (846, 250))
            png = B / "stills" / "goal_cig.png"
            im.convert("RGB").save(png)
        vf = (zf or "null") + ",format=yuv420p"
        ff("-loop", 1, "-framerate", f"{FPS}", "-i", png, "-vf", vf, "-frames:v", n, *ENC, out)
    elif k == "fface":
        src = R / f"01_raw/{raw}.mp4"
        png = still_from(src, p["ts"], f"scale=3840:2160", f"face_{raw}_{p['ts']:.2f}.png")
        vf = (zf or "null") + ",format=yuv420p"
        ff("-loop", 1, "-framerate", f"{FPS}", "-i", png, "-vf", vf if zf else f"scale={W}:{H}:flags=lanczos,format=yuv420p",
           "-frames:v", n, *ENC, out)
    elif k == "stars":
        frames, _ = gfx.stars_zoom(1.0)
        d = B / "gfx" / "stars"
        gfx.save_seq(frames, d)
        ff("-framerate", f"{FPS}", "-i", d / "%04d.png", "-vf", "format=yuv420p", "-frames:v", n, *ENC, out)
    else:
        raise ValueError(k)


def build_pieces():
    plist = []
    for b in BLOCKS:
        if b["kind"] == "film":
            path, off = SL[b["sl"]]
            p = dict(k="film", t=b["f0"], sl=b["sl"], f=b["f0"], cx=b["cx"], z0=b.get("z0", 1.0), z1=b.get("z1", 1.0))
            plist.append((p, None, b["f_len"], b["id"]))
            continue
        ps = b["pieces"]
        for i, p in enumerate(ps):
            s = fr(p["t"] - b["t0"])
            e = fr(ps[i + 1]["t"] - b["t0"]) if i + 1 < len(ps) else b["f_len"]
            plist.append((p, b["raw"], e - s, f"{b['id']}_{i:02d}"))
    outs = []
    for p, raw, n, pid in plist:
        sig = hashlib.md5(json.dumps([p, raw, n, 4], sort_keys=True, default=str).encode()).hexdigest()[:8]
        out = B / "pieces" / f"{pid}_{sig}.mp4"
        if not out.exists():
            for old in (B / "pieces").glob(f"{pid}_*.mp4"):
                old.unlink()
            render_piece(p, raw, n, out)
        outs.append(out)
    lst = B / "pieces.txt"
    lst.write_text("".join(f"file '{o}'\n" for o in outs))
    ff("-f", "concat", "-safe", 0, "-i", lst, "-c", "copy", B / "base.mp4")
    print(f"pieces: {len(outs)}  total {TOTAL_FRAMES} frames = {TOTAL_S:.2f}s")


# =====================================================================================================================
# captions (ASS)
# =====================================================================================================================
def ass_time(s):
    cs = int(round(s * 100))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"


def ass_text(t):
    t = t.upper()
    t = re.sub(r"\{\{(.+?)\}\}", lambda m: r"{\c&H140FEA&}" + m.group(1) + r"{\c&HFFFFFF&}", t)
    t = re.sub(r"\*(.+?)\*", lambda m: r"{\c&H4CD3F7&}" + m.group(1) + r"{\c&HFFFFFF&}", t)
    return t.replace("*", "")


def build_captions():
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
             "[V4+ Styles]",
             "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
             "Style: Cap,Anton,92,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,7,0,2,120,120,56,1",
             "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for raw, a, b, text in CAPS:
        oa, ob = O(raw, a), O(raw, b)
        lines.append(f"Dialogue: 0,{ass_time(oa)},{ass_time(ob)},Cap,,0,0,0,,{{\\fad(60,40)}}{ass_text(text)}")
    for bid, a, b, text in FILM_CAPS:
        blk = next(x for x in BLOCKS if x["id"] == bid)
        t0 = blk["f_start"] / FPS
        lines.append(f"Dialogue: 0,{ass_time(t0 + a)},{ass_time(t0 + b)},Cap,,0,0,0,,{{\\fad(60,40)}}{ass_text(text)}")
    (B / "captions.ass").write_text("\n".join(lines) + "\n", encoding="utf-8")


# =====================================================================================================================
# graphics sequences
# =====================================================================================================================
def build_gfx():
    meta = []
    for name, gen, raw, t in OVERLAYS:
        frames, pos = gen()
        n = gfx.save_seq(frames, B / "gfx" / name)
        meta.append(dict(name=name, n=n, x=pos[0], y=pos[1], start=O(raw, t)))
    (B / "gfx_meta.json").write_text(json.dumps(meta, indent=1))
    return meta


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
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).copy()


def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True)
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
    ts = np.array([p[0] for p in points]) * SR
    ds = np.array([p[1] for p in points])
    return 10 ** (np.interp(np.arange(n), ts, ds) / 20)


def declick(x, label):
    """Interpolate over isolated spikes (mouth clicks / mic bumps) that are far above the surrounding speech.
    x: mono float32. Original files are never modified."""
    B = 240                                          # 5 ms blocks; a click is >10x the median block peak of its +-60 ms neighbours
    n = len(x) // B
    P = np.abs(x[:n * B]).reshape(n, B).max(1)
    flagged = []
    for i in range(n):
        nb = np.concatenate([P[max(0, i - 12):max(0, i - 1)], P[i + 2:min(n, i + 13)]])
        if len(nb) and P[i] > 0.08 and P[i] > 10.0 * np.median(nb):
            flagged.append(i)
    y = x.copy()
    for i in flagged:
        s, e = max(i * B - 72, 1), min((i + 1) * B + 216, len(y) - 2)      # 1.5 ms before, 4.5 ms after the block
        y[s:e] = np.linspace(y[s - 1], y[e], e - s)
        print(f"  declick {label}: {s / SR:.4f}-{e / SR:.4f}s (peak {np.abs(x[s:e]).max():.2f})")
    return y


def chain(x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", VOICE_CHAIN, "-ac", "2",
                        "-ar", str(SR), "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype="<f4").reshape(-1, 2).copy()


def build_audio():
    N = int(TOTAL_S * SR) + SR
    # ---- voice (de-click, then chain once per raw, then sliced) ---------------------------------------------------
    voice_full = {}
    for r in ("01", "02"):
        mono = load(R / f"assets/voice/raw{r}.wav")[:, 0]
        voice_full[r] = chain(declick(mono, r))
    # censor: mute the profanity at 47.47-47.88 of raw 01 (8 ms fades)
    a, b = int(47.47 * SR), int(47.88 * SR)
    v = voice_full["01"]
    fd = int(0.008 * SR)
    v[a:b] = 0
    v[a - fd:a] *= np.linspace(1, 0, fd)[:, None]
    v[b:b + fd] *= np.linspace(0, 1, fd)[:, None]
    voice = np.zeros((N, 2), dtype=np.float32)
    film_a = np.zeros((N, 2), dtype=np.float32)
    film_spans = []
    for blk in BLOCKS:
        t0 = blk["f_start"] / FPS
        if blk["kind"] == "voice":
            seg = voice_full[blk["raw"]][int(blk["t0"] * SR):int(blk["t1"] * SR)]
            place(voice, seg, t0)
        else:
            path, off = SL[blk["sl"]]
            dur = blk["f1"] - blk["f0"]
            seg = load(path, ss=blk["f0"] - off, t=dur)
            g = min(db(10), db(blk.get("tgt", -17.0) - lufs(seg)))
            fdn = int(0.03 * SR)
            seg = seg * g
            seg[:fdn] *= np.linspace(0, 1, fdn)[:, None]
            seg[-fdn:] *= np.linspace(1, 0, fdn)[:, None]
            place(film_a, seg, t0)
            film_spans.append((t0, t0 + blk["f_len"] / FPS))
    vl = lufs(voice[: int(TOTAL_S * SR)])
    voice *= db(-16 - vl)
    # beep
    sfx_mix = np.zeros((N, 2), dtype=np.float32)
    for path, raw, t, peak, ss, mx, label in SFX:
        x = load(path, ss=ss if ss else None, t=mx)
        x = x / (np.abs(x).max() + 1e-9) * db(peak)
        fo = min(len(x) // 3, int(0.04 * SR))
        x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        place(sfx_mix, x, O(raw, t))
    # ---- music ----------------------------------------------------------------------------------------------------
    bed = load(LIB / "music/comic_whogoesthere.wav", ss=6.0, t=TOTAL_S + 1.0, af="highpass=f=110,lowpass=f=9500")
    bed = np.vstack([bed, np.zeros((max(0, N - len(bed)), 2), dtype=np.float32)])[:N]
    bed *= db(-34 - lufs(bed[: int(TOTAL_S * SR)]))
    pts = [(0.0, -45), (0.8, 0.0)]
    merged = []
    for s0, s1 in film_spans:                       # adjacent film clips (M1+M2, D1+D2) duck the bed as one span
        if merged and s0 - merged[-1][1] < 0.3:
            merged[-1] = (merged[-1][0], s1)
        else:
            merged.append((s0, s1))
    for s0, s1 in merged:
        pts += [(s0 - 0.12, 0.0), (s0 - 0.02, -50), (s1 - 0.02, -50), (s1 + 0.55, 0.0)]
    pts += [(O("01", 43.00), 0.0), (O("01", 43.25), -50), (O("01", 44.60), -50), (O("01", 45.20), 0.0)]      # awkward silence
    pts += [(O("01", 46.50), 0.0), (O("01", 46.75), -50), (O("01", 47.95), -50), (O("01", 48.50), 0.0)]      # silence before the beep
    pts += [(O("02", 27.80), 0.0), (O("02", 27.88), -50), (O("02", 29.10), -50), (O("02", 29.70), 0.0)]     # record scratch
    pts += [(O("02", 16.55), 0.0), (O("02", 16.80), -7), (O("02", 20.10), -7), (O("02", 20.50), 0.0)]       # party swell
    if BLOCKS[-1]["kind"] == "voice":               # a film clip at the very end already has the bed ducked
        pts += [(TOTAL_S - 1.2, 0.0), (TOTAL_S - 0.1, -50)]
    pts.sort(key=lambda p: p[0])
    clean = []
    for p in pts:
        if clean and p[0] <= clean[-1][0]:
            continue
        clean.append(p)
    bed *= curve(clean, N)[:, None]
    # party layer
    party = load(LIB / "music/goodtimes.wav", ss=18.0, t=4.0, af="highpass=f=110,lowpass=f=9500")
    party *= db(-31 - lufs(party))
    pa, pb = O("02", 16.62), O("02", 20.35)
    party = party[: int((pb - pa) * SR)]
    fi = int(0.25 * SR)
    party[:fi] *= np.linspace(0, 1, fi)[:, None]
    party[-fi:] *= np.linspace(1, 0, fi)[:, None]
    place(bed, party, pa)
    mix = voice + film_a + sfx_mix + bed
    end_fade = int(0.5 * SR)
    cut = int(TOTAL_S * SR)
    mix[cut - end_fade:cut] *= np.linspace(1, 0, end_fade)[:, None]
    mix[cut:] = 0
    mix = mix[:cut]
    # master: -14 LUFS integrated, limiter ceiling -3.5 dBFS so the AAC-decoded true peak stays <= -1 dBTP
    mix *= db(-14 - lufs(mix))
    pcm = B / "audio" / "mix_pre.f32"
    pcm.write_bytes(mix.astype("<f4").tobytes())
    ff("-f", "f32le", "-ar", SR, "-ac", 2, "-i", pcm, "-af", "alimiter=limit=0.668:attack=3:release=60:level=disabled", "-c:a", "pcm_s24le",
       B / "audio" / "mix.wav")
    parts = dict(voice=voice, film=film_a, sfx=sfx_mix, music=bed)
    for k, a_ in parts.items():
        print(f"  {k:6s} integrated {lufs(a_[:cut]):6.1f} LUFS")
    print("audio mix written", B / "audio/mix.wav")


# =====================================================================================================================
# final composite
# =====================================================================================================================
def final(out_name="kabir_roast_cut_raw01-02_v2.mp4"):
    meta = json.loads((B / "gfx_meta.json").read_text())
    inputs = ["-i", "base.mp4"]
    for m in meta:
        inputs += ["-framerate", f"{FPS}", "-i", f"gfx/{m['name']}/%04d.png"]
    inputs += ["-i", "audio/mix.wav"]
    chain, cur = [], "0:v"
    for i, m in enumerate(meta, start=1):
        chain.append(f"[{i}:v]format=rgba,setpts=PTS-STARTPTS+{m['start']:.4f}/TB[g{i}]")
        chain.append(f"[{cur}][g{i}]overlay={m['x']}:{m['y']}:eof_action=pass:format=auto[v{i}]")
        cur = f"v{i}"
    chain.append(f"[{cur}]ass=captions.ass:fontsdir={FONTDIR},fade=t=out:st={TOTAL_S - 0.45:.3f}:d=0.45,format=yuv420p[vout]")
    outdir = R / "04_edits"
    outdir.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", "[vout]", "-map", f"{len(meta) + 1}:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-r", f"{FPS}", "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-shortest", str(outdir / out_name)]
    subprocess.run(cmd, cwd=B, check=True)
    print("final:", outdir / out_name)


if __name__ == "__main__":
    st = set(sys.argv[1:]) or {"pieces", "gfx", "audio", "final"}
    if "pieces" in st:
        build_pieces()
    if "gfx" in st:
        build_gfx()
    if "audio" in st:
        build_audio()
    if "final" in st:
        build_captions()
        final()
