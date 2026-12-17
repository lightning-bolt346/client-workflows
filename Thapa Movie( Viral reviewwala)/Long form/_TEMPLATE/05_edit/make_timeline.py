# =====================================================================================================
# TEMPLATE (copied from the approved Dec-2026 video). House style = ../../STYLE.md. Brief overrides it.
# KEEP as-is: helpers (words/at/src_at/safe_in/USED/B/G/S/PHOTO/ROW/CAST/POSTER/DATE/SUB), the music bed
#   loop (reads 05_edit/music_trim.json from `lf levels`), the editor's zoom pass, dedupe + overlap checks.
# REPLACE per video (search "PER VIDEO"):
#   TR crops + EXTRA reframes (from `lf trailer` index), SND (if new SFX), NAMES (film per clip for DateCard),
#   every section block between "HOOK" and "OUTRO" (word-anchored cues), MUSIC + TRANS maps, PUNCH words.
# Rerun after any change:  python3 05_edit/make_timeline.py   (must print "overlaps: 0" and no DUP lines)
# Token tip: grep the section you need; never read this whole file.
# =====================================================================================================
"""Builds 05_edit/timeline.json from aroll.json (lf paper) + word-anchored cues below.
Edit the CUES / BROLL / SECTIONS tables, rerun:  python3 05_edit/make_timeline.py
Every cue is pinned to a spoken word (clip, Devanagari/English text, nth match), so it follows the cut."""
import json, sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
R = P / "02_research"
aroll = json.loads((P / "05_edit/aroll.json").read_text())
W = {}


def words(k):
    if k not in W:
        W[k] = json.loads((R / f"{k}.words.json").read_text())
    return W[k]


def at(k, needle, nth=1, off=0.0):
    """Source time of the nth occurrence of `needle` (space-separated words, substring match per word)."""
    ws, parts = words(k), needle.split()
    hits = [i for i in range(len(ws) - len(parts) + 1) if all(p.lower() in ws[i + j]["w"].lower() for j, p in enumerate(parts))]
    if len(hits) < nth:
        sys.exit(f"cue not found: {k} '{needle}' #{nth}")
    return {"src": f"c{k}", "t": round(ws[hits[nth - 1]]["s"] + off, 3)}


def src_at(k, off):
    """source-time anchor that lands `off` seconds into clip k on the edited timeline"""
    for x in [x for x in aroll if x["src"] == f"c{k}"]:
        d = x["out"] - x["in"]
        if off < d:
            return {"src": f"c{k}", "t": round(x["in"] + off, 3)}
        off -= d
    sys.exit(f"src_at beyond clip {k}")


def clip_span(k):
    its = [x for x in aroll if x["src"] == f"c{k}"]
    return its[0]["in"], sum(x["out"] - x["in"] for x in its)


TR = {  # PER VIDEO: trailer source, crop (from 03_assets/trailers/*_index)
    "maatrubhumi": "3840:1608:0:276", "eetha": "3840:1604:0:278", "vrushakarma": "3840:1608:0:276", "doomsday": "3840:1608:0:0",
    "dune3": "3840:1744:0:208", "king_reveal": "3840:1608:0:276", "panchayat5": None, "drhassan": "3840:1920:0:120",
    "osaathire": "1920:874:0:104", "dalimb": None, "callmebae2": None, "emily6": None,
}
EXTRA = {"panchayat5": {"zoom": 1.16, "cx": 0.62, "cy": 0.62}, "callmebae2": {"zoom": 1.32, "cx": 0.78, "cy": 0.74},
         "drhassan": {"zoom": 1.25, "cx": 0.3, "cy": 0.35}, "dalimb": {"zoom": 1.25, "cx": 0.3, "cy": 0.35},
         "osaathire": {"zoom": 1.15, "cx": 0.35, "cy": 0.5}, "maatrubhumi": {"zoom": 1.1}}

broll, gfx, sfx, music = [], [], [], []


Y = {}


USED = {}


def safe_in(tr, tin, dur, thr=30.0):
    """Nearest in-point (within 8 s) whose whole window has no dark frames (fades / cut-to-black in trailers)."""
    if tr not in Y:
        ts, ys, cur = [], [], None
        for line in (P / f"03_assets/trailers/{tr}_index/yavg.txt").read_text().splitlines():
            if "pts_time:" in line:
                cur = float(line.split("pts_time:")[1])
            elif "YAVG=" in line and cur is not None:
                ts.append(cur); ys.append(float(line.split("=")[1]))
        Y[tr] = (ts, ys)
    ts, ys = Y[tr]
    def ok(t0):
        if any(t0 < q1 + 0.3 and q0 < t0 + dur + 0.3 for q0, q1 in USED.get(tr, [])):
            return False  # never show the same trailer moment twice
        return all(thr < y < 228 for t, y in zip(ts, ys) if t0 - 0.05 <= t <= t0 + dur + 0.05) and t0 + dur < ts[-1]
    for d in sorted({round(x * 0.1, 1) for x in range(0, 201)}, key=abs):
        for c in (tin + d, tin - d):
            if c >= 0 and ok(c):
                return round(c, 2)
    return tin


def B(k, needle, tr, tin, dur=2.4, nth=1, off=0.0, thr=30.0, **kw):
    tin = safe_in(tr, tin, dur, thr)
    USED.setdefault(tr, []).append((tin, tin + dur))
    it = {"anchor": at(k, needle, nth, off), "dur": dur, "src": f"tr_{tr}", "in": tin, "zoom": 1.04}
    if TR.get(tr):
        it["crop"] = TR[tr]
    it.update(EXTRA.get(tr, {})); it.update(kw)
    broll.append(it)


SND = {"whoosh_soft": "es_whoosh_mid", "whoosh_fast": "es_whoosh_air", "hit_low": "es_lowhit", "hit_metal": "es_dark_impact",
       "pop": "es_glasspop1", "click": "es_click1", "riser": "es_riser", "chime": "es_chime", "tick": "tick", "glitch": "glitch"}


def snd(name):
    return f"04_audio/sfx/{SND.get(name, name)}.wav"


def G(k, needle, comp, dur, props, nth=1, off=0.0, sound=None, sdb=-8):
    a = at(k, needle, nth, off)
    gfx.append({"anchor": a, "dur": dur, "component": comp, "props": props})
    if sound:
        sfx.append({"src": snd(sound), "anchor": a, "gain_db": sdb})


def S(k, needle, sound, db=-8, nth=1, off=0.0):
    sfx.append({"src": snd(sound), "anchor": at(k, needle, nth, off), "gain_db": db})


NAMES = {  # PER VIDEO
         "04": "Maatrubhumi", "03": "Eetha", "02": "Vrushakarma", "05": "Avengers: Doomsday", "06": "Dune: Part Three", "07": "King",
         "08": "Panchayat S5", "11": "O Saathi Re", "10": "Dalimb", "09": "Dr. Hassan", "13": "Chor Nikal Ke Bhaga 2", "12": "Call Me Bae S2"}


def DATE(k, needle, date, where=None, logo=None, nth=1, dur=3.4):
    G(k, needle, "DateCard", dur, {k2: v for k2, v in {"date": date, "where": where, "logo": logo, "title": NAMES.get(k)}.items() if v}, nth, sound="tick", sdb=-15)


def POSTER(k, needle, poster, title, kicker, nth=1, dur=2.6):
    G(k, needle, "PosterTitle", dur, {"poster": f"posters/{poster}.jpg", "title": title, "kicker": kicker}, nth, sound="hit_low", sdb=-11)


def CAST(k, needle, name, role=None, nth=1, dur=2.0, side="left"):
    G(k, needle, "CastCard", dur, {k2: v for k2, v in {"name": name, "role": role, "side": side, "y": 250}.items() if v}, nth, sound="pop", sdb=-15)


def PHOTO(k, needle, img, title, sub=None, side="right", dur=2.2, nth=1, poster=False, w=None, wide=False):
    pr = {"wide": wide,"src": img if "/" in img else (f"posters/{img}.jpg" if poster else f"cast/{img}.jpg"), "title": title, "side": side, "poster": poster}
    if w:
        pr["w"] = w
    if sub:
        pr["sub"] = sub
    G(k, needle, "PhotoCard", dur, pr, nth, sound="pop", sdb=-15)


def ROW(k, items, dur=None, poster=False, side="both", tail=1.6):
    """items: (needle, img, title, sub) — each item appears on its own spoken word."""
    a0 = at(k, items[0][0])["t"]
    its, last = [], a0
    for needle, img, title, sub in items:
        t = at(k, needle)["t"]; last = t
        it = {"src": (f"posters/{img}.jpg" if poster else f"cast/{img}.jpg"), "title": title, "at": round(t - a0, 2)}
        if sub:
            it["sub"] = sub
        its.append(it)
    G(k, items[0][0], "PhotoRow", dur or round(last - a0 + tail, 2), {"items": its, "poster": poster, "side": side}, sound="pop", sdb=-15)


def SUB(k, needle=None, off=0.0, nth=1, dur=3.0):
    return  # replaced by SUBSCRIBE_BAR pass (client: big bar, on face only, every ~2 min)
    a = at(k, needle, nth, off) if needle else {"src": f"c{k}", "t": round(words(k)[0]["s"] + off, 3)}
    seg = next((x for x in aroll if x.get("src") == a["src"] and x["in"] - 1e-6 <= a["t"] < x["out"]), None)
    if seg and a["t"] + 1.8 > seg["out"]:  # keep every click inside the same kept piece
        a = {"src": a["src"], "t": round(max(seg["in"], seg["out"] - 1.85), 3)}
    gfx.append({"anchor": a, "dur": dur, "component": "SubscribeClick", "props": {"logo": "brand_logo.png", "name": "Viral Review Wala"}})
    for o, nm, db in ((0.0, "whoosh_fast", -20), (0.93, "click", -14), (1.67, "click", -15), (1.72, "chime", -22)):
        sfx.append({"src": snd(nm), "anchor": {"src": a["src"], "t": round(a["t"] + o, 3)}, "gain_db": db})


TH = "THEATRES"
# ---------------------------------------------------------------- PER VIDEO CUES START: HOOK (01)
POSTER("01", "मातर भूमी", "maatrubhumi", "Maatrubhumi", "Salman Khan", dur=1.9)
B("01", "एवेंजर्स", "doomsday", 127.6, 1.8); S("01", "एवेंजर्स", "hit_metal", -9)
POSTER("01", "किंग", "king", "King", "Shah Rukh Khan", dur=1.9)
POSTER("01", "ड्यून", "dune3", "Dune: Part Three", "Denis Villeneuve", dur=2.0)
G("01", "लेकिन सिर्फ", "SplitPosters", 3.4, {"left": "THEATRES", "right": "OTT",
  "leftPosters": ["posters/doomsday.jpg", "posters/king.jpg", "posters/dune3.jpg"],
  "rightPosters": ["posters/panchayat_vert.jpg", "posters/osaathire.jpg", "posters/drhassan.jpg"]}, sound="whoosh_fast", sdb=-12)
B("01", "पंचायत", "panchayat5", 125.4, 1.6, thr=20)
B("01", "नवाज", "drhassan", 2.2, 2.4, cx=0.5)

# ---------------------------------------------------------------- MAATRUBHUMI (04)
POSTER("04", "सलमान खान", "maatrubhumi", "Maatrubhumi", "May War Rest in Peace", dur=3.0)
PHOTO("04", "चितरंगदा", "chitrangda_singh", "Chitrangda Singh", "Lead")
B("04", "वार ड्रामा", "maatrubhumi", 78.9, 2.4)
G("04", "गलवान", "TextHit", 2.8, {"text": "GALWAN VALLEY", "sub": "2020 · Ladakh", "size": 120, "position": "lower"}, sound="hit_low", sdb=-14)
PHOTO("04", "करनल", "santosh_babu", "Col. B. Santosh Babu", "Maha Vir Chakra", side="left", dur=3.0)
B("04", "सामना", "maatrubhumi", 87.4, 2.2)
G("04", "बैटल", "TextHit", 3.0, {"text": "BATTLE OF GALWAN → MAATRUBHUMI", "sub": "Title changed", "size": 84, "position": "lower"})
PHOTO("04", "सलमान खान", "salman_khan", "Salman Khan", "In a military role", nth=3, side="left", dur=2.4)
B("04", "मिलिटरी", "maatrubhumi", 89.5, 2.4)
B("04", "इमोशनल", "maatrubhumi", 62.7, 2.6)
DATE("04", "मातरो", "4 DEC", TH)

# ---------------------------------------------------------------- EETHA (03)
POSTER("03", "इटा", "eetha", "Eetha", "Shraddha Kapoor", dur=2.6)
B("03", "डिफर्ण", "eetha", 0.8, 2.4)
CAST("03", "वीठा", "Vithabai Narayangaonkar", "Lavani performer", dur=3.0)
B("03", "लावनी महराश्च्र", "eetha", 4.0, 2.4)
B("03", "ट्रेडिशनल", "eetha", 3.1, 1.8)
B("03", "पावफल", "eetha", 82.6, 2.4)
B("03", "तमाशा", "eetha", 87.2, 2.2)
PHOTO("03", "शुद्दा", "shraddha_kapoor", "Shraddha Kapoor", "As Vithabai", side="right", dur=2.6)
B("03", "क्रेक्टर", "eetha", 63.7, 2.4)
PHOTO("03", "लक्षमन", "laxman_utekar", "Laxman Utekar", "Director", side="left", dur=2.0)
PHOTO("03", "मीमी", "ref_mimi", "Mimi", "2021", side="right", dur=2.0, poster=True, w=260)
B("03", "इटा", "eetha", 102.6, 1.8, nth=2, thr=20)
DATE("03", "थीटर्स", "4 DEC", TH)

# ---------------------------------------------------------------- VRUSHAKARMA (02)  dark trailer: lower dark threshold
POSTER("02", "वुरुष्ट", "vrushakarma", "Vrushakarma", "Naga Chaitanya", dur=2.6)
DATE("02", "डिरेक्ट", "4 DEC", TH)
CAST("02", "कार्तिक", "Karthik Varma Dandu", "Director", side="right")
PHOTO("02", "वरूपक्षर", "ref_virupaksha", "Virupaksha", "2023", side="right", dur=2.2, poster=True, w=260)
B("02", "थ्रिलर", "vrushakarma", 87.0, 2.0, thr=16)
B("02", "नागा", "vrushakarma", 62.5, 1.6, nth=2, thr=16)
PHOTO("02", "मिनाख्षी", "meenakshi_chaudhary", "Meenakshi Chaudhary", "Lead", dur=2.0)
B("02", "ancient", "vrushakarma", 75.2, 1.6, thr=16); S("02", "ancient", "whoosh_soft", -16)
B("02", "mysterious", "vrushakarma", 82.6, 1.6, thr=16)
B("02", "prophecy", "vrushakarma", 83.6, 1.8, thr=16)
B("02", "treasure", "vrushakarma", 75.8, 2.0, thr=16)
# B("02", "super", "vrushakarma", 82.5, 1.6, off=0.35, thr=16)
B("02", "मिस्ट्री", "vrushakarma", 69.1, 2.2, thr=16)
B("02", "त्रिलर", "vrushakarma", 62.5, 1.8, thr=30)

# ---------------------------------------------------------------- AVENGERS: DOOMSDAY (05)
POSTER("05", "एवेंजर्स", "doomsday", "Avengers: Doomsday", "Marvel Studios", dur=2.6)
PHOTO("05", "रॉबर्ट", "rdj", "Robert Downey Jr.", "Doctor Doom", dur=2.4)
B("05", "Doctor Doom", "doomsday", 138.2, 2.15, off=-0.3, thr=8)  # Doom himself, reserved first
B("05", "Iron", "doomsday", 136.8, 1.0)
G("05", "Doctor Doom", "TextHit", 2.4, {"text": "DOCTOR DOOM", "size": 170}, sound="hit_metal", sdb=-1)
S("05", "Doctor Doom", "riser", -11, off=-0.9)
B("05", "dangerous", "doomsday", 140.4, 2.4)
PHOTO("05", "Russo", "russo_brothers", "Russo Brothers", "Directors", side="left", dur=2.2, wide=True)
ROW("05", [("Infinity", "ref_infinitywar", "Infinity War", "2018"), ("Endgame", "ref_endgame", "Endgame", "2019")], poster=True, side="right")
B("05", "एक्समेन", "doomsday", 119.7, 2.4)
ROW("05", [("क्रिस", "chris_hemsworth", "Chris Hemsworth", None), ("एंथनी", "anthony_mackie", "Anthony Mackie", None),
           ("सेबेस्टिन", "sebastian_stan", "Sebastian Stan", None)])
PHOTO("05", "थैनोस", "ref_infinitywar", "Thanos", "Infinity War", side="left", dur=2.2, poster=True, w=260)
B("05", "Intelligence", "doomsday", 136.8, 2.2)
B("05", "Fantastic", "doomsday", 119.7, 2.0)
B("05", "Multiple", "doomsday", 155.5, 2.8)
DATE("05", "17", "17 DEC", TH)

# ---------------------------------------------------------------- DUNE: PART THREE (06)
POSTER("06", "Dune", "dune3", "Dune: Part Three", "Denis Villeneuve", dur=2.6)
PHOTO("06", "Dennis", "denis_villeneuve", "Denis Villeneuve", "Director", side="left", dur=2.0)
B("06", "Cinematography", "dune3", 0.0, 2.6)
PHOTO("06", "Timothy", "timothee_chalamet", "Timothée Chalamet", "Paul Atreides", dur=2.4)
ROW("06", [("Zendaya", "zendaya", "Zendaya", None), ("Florence", "florence_pugh", "Florence Pugh", None), ("Momoa", "jason_momoa", "Jason Momoa", None),
           ("Anya", "anya_taylor_joy", "Anya Taylor-Joy", None), ("Pattison", "robert_pattinson", "Robert Pattinson", None)])
PHOTO("06", "Frank", "frank_herbert", "Frank Herbert", "Author", side="left", dur=2.0)
G("06", "मसाया", "TextHit", 3.0, {"text": "DUNE MESSIAH", "sub": "Frank Herbert · 1969", "size": 150}, sound="hit_low", sdb=-14)
B("06", "emperor", "dune3", 33.6, 2.6)
B("06", "consequences", "dune3", 37.2, 2.4, nth=2)
B("06", "layered", "dune3", 52.8, 2.4)
B("06", "politics", "dune3", 59.5, 2.6)
DATE("06", "18", "18 DEC", TH)
B("06", "spectacular", "dune3", 28.0, 3.0)

# ---------------------------------------------------------------- KING (07)
POSTER("07", "King", "king", "King", "Shah Rukh Khan", dur=2.6)
ROW("07", [("सिधारत", "siddharth_anand", "Siddharth Anand", "Director")], side="left", dur=2.4)
ROW("07", [("सुहाना", "suhana_khan", "Suhana Khan", None), ("दिपिका", "deepika_padukone", "Deepika Padukone", None),
           ("अभीशेक", "abhishek_bachchan", "Abhishek Bachchan", None)])
PHOTO("07", "पठान", "ref_pathaan", "Pathaan", "2023", side="right", dur=2.2, poster=True, w=260)
B("07", "क्रिमिनल", "king_reveal", 49.9, 2.4)
B("07", "केमिस्ट्री", "king_reveal", 53.2, 2.2)
# B("07", "रूतलेज", "king_reveal", 63.3, 1.7)
B("07", "King", "king_reveal", 65.3, 1.6, nth=2, thr=8.0)
DATE("07", "24", "24 DEC", TH)
G("07", "Christmas", "Badge", 2.6, {"kicker": "Christmas weekend", "glyph": "✦", "big": "SRK in cinemas", "sub": "A cinematic event", "side": "left", "y": 230},
  nth=2, sound="chime", sdb=-16)
# mid-video subscribe (no on-camera line recorded: small pop between sections, brief §4)
SUB("07", "cinematic", off=0.6)
SUB("10", None, off=4.5)
SUB("11", None, off=7.0)

# ---------------------------------------------------------------- OTT opener + PANCHAYAT S5 (08)
G("08", "OTT", "OttOpener", 3.6, {"title": "OTT", "kicker": "Streaming this December",
  "posters": ["posters/panchayat_vert.jpg", "posters/osaathire.jpg", "posters/dalimb.jpg", "posters/drhassan.jpg", "posters/cnkb2.jpg", "posters/callmebae2_vert.jpg"],
  "logos": ["logos/primevideo.svg", "logos/netflix.svg", "logos/zee5.svg", "logos/jiohotstar.png"]}, sound="whoosh_soft", sdb=-12)
B("08", "पंचायद", "panchayat5", 125.4, 2.0, thr=20)
G("08", "पंचायद", "Badge", 2.4, {"kicker": "Season", "big": "5", "sub": "Panchayat", "side": "right", "y": 220}, off=0.35, sound="hit_low", sdb=-15)
ROW("08", [("जेतेंदर", "jitendra_kumar", "Jitendra Kumar", "Sachiv ji"), ("नीना", "neena_gupta", "Neena Gupta", "Manju Devi"),
           ("रगवी", "raghubir_yadav", "Raghubir Yadav", "Pradhan ji")])
B("08", "फुलेरा", "panchayat5", 76.1, 2.2)
B("08", "सिंपल", "panchayat5", 77.1, 1.4)
B("08", "पॉलिटेक्स", "panchayat5", 52.1, 2.0)
B("08", "करांती", "panchayat5", 54.2, 2.0)
B("08", "अभिशेक्ति", "panchayat5", 138.2, 2.0)
B("08", "MBA", "panchayat5", 81.9, 1.8)
B("08", "रिंकी", "panchayat5", 84.0, 1.4)
B("08", "आगे", "panchayat5", 101.7, 1.6)
B("08", "सचीव", "panchayat5", 116.4, 2.0)
B("08", "पंचायत सीजन", "panchayat5", 142.2, 1.6, thr=20)
DATE("08", "थर्ड", "3 DEC", logo="logos/primevideo.svg")

# ---------------------------------------------------------------- O SAATHI RE (11)
POSTER("11", "सातीरे", "osaathire", "O Saathi Re", "A Netflix series", dur=2.6)
B("11", "अधीतीराव", "osaathire", 8.6, 1.3); CAST("11", "अधीतीराव", "Aditi Rao Hydari", dur=1.3)
B("11", "अविनाश", "osaathire", 32.7, 1.3); CAST("11", "अविनाश", "Avinash Tiwary", dur=1.3)
B("11", "अरजुन", "osaathire", 80.6, 1.5); CAST("11", "अरजुन", "Arjun Rampal", dur=1.5)
PHOTO("11", "इम्तियाज", "imtiaz_ali", "Imtiaz Ali", "Creator & writer", side="left", dur=1.6, nth=2)
B("11", "create", "osaathire", 19.9, 2.2)
CAST("11", "आरीफ", "Arif Ali", "Director", side="right", dur=1.8)
B("11", "romantic", "osaathire", 38.8, 2.4, nth=2, tr_out={"type": "dissolve", "frames": 10})
B("11", "हाट", "osaathire", 68.3, 2.4, tr_out={"type": "dissolve", "frames": 10})
B("11", "इमोशन", "osaathire", 61.3, 1.6, tr_out={"type": "dissolve", "frames": 10})
B("11", "कबल", "osaathire", 71.9, 2.4)
B("11", "ट्राइंगल", "osaathire", 81.7, 1.4)
B("11", "डिवार्ज", "osaathire", 15.5, 2.2)
ROW("11", [("मैट", "ref_jabwemet", "Jab We Met", None), ("रॉक", "ref_rockstar", "Rockstar", None), ("तमाशा", "ref_tamasha", "Tamasha", None)], poster=True)
DATE("11", "चार", "4 DEC", logo="logos/netflix.svg")

# ---------------------------------------------------------------- DALIMB (10)
POSTER("10", "दालिम", "dalimb", "Dalimb", "Psychological thriller", dur=2.6)
B("10", "जितेंदर", "dalimb", 19.9, 1.5); CAST("10", "जितेंदर", "Jitendra Kumar", dur=1.5)
PHOTO("10", "प्रिया", "priya_bapat", "Priya Bapat", "Lead", dur=2.0)
B("10", "फादर", "dalimb", 16.9, 1.8)
B("10", "मिसिंग", "dalimb", 30.9, 1.8)
B("10", "इन्वेस्टिगेशन", "dalimb", 35.0, 1.8)
B("10", "पेशेंट", "dalimb", 34.4, 1.6)
B("10", "डिस्टर्मिंग", "dalimb", 23.0, 2.0); S("10", "डिस्टर्मिंग", "glitch", -18)
B("10", "मेंबरी", "dalimb", 12.3, 2.4, tr_out={"type": "blur", "frames": 10})
PHOTO("10", "पंचायत", "panchayat_vert", "Panchayat", "Jitendra as Sachiv ji", side="right", dur=2.2, poster=True, w=260)
DATE("10", "4", "4 DEC", logo="logos/zee5.svg")

# ---------------------------------------------------------------- DR. HASSAN (09)
POSTER("09", "हसन", "drhassan", "Dr. Hassan", "Nawazuddin Siddiqui", dur=2.6)
B("09", "मेडिकल", "drhassan", 6.6, 2.0, cx=0.5)
B("09", "ब्रिलियंट", "drhassan", 2.2, 2.0, cx=0.5)
B("09", "दीया", "drhassan", 19.4, 1.6); CAST("09", "दीया", "Dia Mirza", dur=1.6)
PHOTO("09", "रोहन", "rohan_sippy", "Rohan Sippy", "Director", side="left", dur=2.0, w=260)
PHOTO("09", "हाउस", "ref_housemd", "House M.D.", "2004–2012", side="left", dur=3.2, poster=True, w=260)
G("09", "अड़ाप्टेशन", "TextHit", 2.6, {"text": "OFFICIAL HINDI ADAPTATION", "sub": "of House M.D.", "size": 84, "position": "lower"}, sound="hit_low", sdb=-15)
B("09", "इंटेजिएन", "drhassan", 43.4, 1.8, cx=0.5)
B("09", "अनकंवेंशनल", "drhassan", 46.2, 2.0)
B("09", "एक्टिंग", "drhassan", 25.5, 2.0, cx=0.5)
B("09", "डिफिकल्ट", "drhassan", 27.4, 2.0, cx=0.5)
DATE("09", "11", "11 DEC", logo="logos/jiohotstar.png")

# ---------------------------------------------------------------- CHOR NIKAL KE BHAGA 2 (13)  no official trailer
POSTER("13", "चोर", "cnkb2", "Chor Nikal Ke Bhaga 2", "A Netflix film", dur=3.0)
ROW("13", [("यामी", "yami_gautam", "Yami Gautam", None), ("सनी", "sunny_kaushal", "Sunny Kaushal", None)])
PHOTO("13", "पहली", "ref_cnkb1", "Chor Nikal Ke Bhaga", "2023", side="left", dur=2.4, poster=True, w=260)
G("13", "हाइस्ट", "TextHit", 2.4, {"text": "HEIST + HIJACK", "sub": "Part one", "size": 120, "position": "lower"}, sound="tick", sdb=-14)
G("13", "क्रूज", "TextHit", 3.2, {"text": "A LUXURY CRUISE · A ROYAL CROWN", "sub": "Part two", "size": 72, "position": "lower"}, sound="whoosh_soft", sdb=-16)
PHOTO("13", "नेहा", "yami_gautam", "Neha Grover", "Yami Gautam", side="right", dur=2.4)
G("13", "एनिमीज", "TextHit", 2.6, {"text": "ENEMIES · BLACKMAIL · SHIFTING LOYALTIES", "size": 64, "position": "lower"}, sound="tick", sdb=-15)
DATE("13", "17", "17 DEC", logo="logos/netflix.svg")

# ---------------------------------------------------------------- CALL ME BAE S2 (12)
POSTER("12", "अनन्या", "callmebae2_vert", "Call Me Bae", "Season 2", dur=2.6)
B("12", "करेक्टर", "callmebae2", 3.6, 2.0)
B("12", "ग्लैमर", "callmebae2", 34.4, 1.2)
B("12", "स्ट्रगल्स", "callmebae2", 35.9, 1.05)
B("12", "कॉम्प्लिकेशन", "callmebae2", 39.6, 1.6)
B("12", "शूती", "callmebae2", 19.9, 0.85); CAST("12", "शूती", "Shruti Haasan", dur=0.85)
B("12", "वीरधास", "callmebae2", 37.3, 1.8); CAST("12", "वीरधास", "Vir Das", dur=1.8)
B("12", "शोर", "callmebae2", 7.5, 2.0)
B("12", "ट्विस्ट", "callmebae2", 40.8, 1.8)
B("12", "रोमांस", "callmebae2", 28.3, 1.8)
DATE("12", "17", "17 DEC", logo="logos/primevideo.svg")

# ---------------------------------------------------------------- TOP 5 (14)  his order is 1 -> 5; cards follow what he says
for n, needle, title, poster, reason in [
    ("1", "Number 1", "Avengers: Doomsday", "doomsday", "RDJ as Doctor Doom"),
    ("2", "Number 2", "Dune: Part Three", "dune3", "Made for the big screen"),
    ("3", "थ्री", "King", "king", "SRK × Siddharth Anand, again"),
    ("4", "फोर", "Panchayat Season 5", "panchayat_vert", "India's most entertaining OTT show"),
    ("5", "नमबर फाइव", "Chor Nikal Ke Bhaga 2", "cnkb2", "Suspense, twists, a heist at sea")]:
    G("14", needle, "CountdownCard", 4.6, {"number": n, "title": title, "poster": f"posters/{poster}.jpg", "reason": reason, "tag": "My pick"}, sound="tick", sdb=-13)

# ---------------------------------------------------------------- OUTRO (15)  PER VIDEO CUES END after this block
G("15", "Avengers", "ThreeWay", 4.6, {"items": [{"poster": "posters/doomsday.jpg", "title": "Avengers: Doomsday"},
  {"poster": "posters/dune3.jpg", "title": "Dune: Part Three"}, {"poster": "posters/king.jpg", "title": "King"}],
  "question": "Which one are you waiting for?"}, sound="whoosh_soft", sdb=-14)
SUB("15", "subscribe")

# ---------------------------------------------------------------- transitions + music beds (loudness-matched)
import subprocess, re as _re
LUFS = {}


def lufs(name):
    if name not in LUFS:
        o = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(P / f"04_audio/music/{name}.wav"), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        LUFS[name] = float(_re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
    return LUFS[name]


TRIM = json.load(open(P / "05_edit/music_trim.json")) if (P / "05_edit/music_trim.json").exists() else {}
BED = -33.0  # every bed lands here (before ducking); hook a little lower
ORDER = [a["src"][1:] for i, a in enumerate(aroll) if i == 0 or aroll[i - 1]["src"] != a["src"]]
MUSIC = {  # PER VIDEO
         "01": ("bangbang", -3.0), "04": ("proud", 0), "03": ("rambhajan", 0), "02": ("hearses", 0), "05": ("deadlock", 0), "06": ("midnight", 0),
         "07": ("skatepark", 0), "08": ("goodtimes", 0), "11": ("littlefriend", 0), "10": ("codeviolence", 0), "09": ("codeviolence", 0),
         "13": ("villain", 0), "12": ("intuition", 0), "14": ("dontlet", 0), "15": ("bangbang", -1.0)}
TRANS = {"06": {"type": "blur", "frames": 14}, "05": {"type": "dip", "frames": 10}, "08": {"type": "dip", "frames": 10}, "14": {"type": "dip", "frames": 10}}
for i, k in enumerate(ORDER):
    first = next(a for a in aroll if a["src"] == f"c{k}")
    if i > 0:
        first["tr"] = TRANS.get(k, {"type": "dip", "frames": 8})  # dissolve face->face ghosts (LEARNINGS)
        sfx.append({"src": snd("whoosh_soft"), "anchor": {"src": f"c{k}", "t": round(max(first["in"], words(k)[0]["s"] - 0.35), 3)}, "gain_db": -15})
    t0, d = clip_span(k)
    name, extra = MUSIC[k]
    g = round(BED + extra - lufs(name) + TRIM.get(k, 0), 1)  # TRIM = measured correction so every section sits at the same level
    if k == "01":  # hook: track intro measured 4-5 dB hotter than the rest of the bed -> first 12 s lower, then crossfade
        music.append({"src": f"04_audio/music/{name}.wav", "anchor": {"src": f"c{k}", "t": t0}, "in": 0, "dur": 12.6,
                      "gain_db": round(g - 2, 1), "fade_in": 1.4, "fade_out": 0.6, "duck": True})
        music.append({"src": f"04_audio/music/{name}.wav", "anchor": src_at(k, 12.0), "in": 12.0,
                      "dur": round(d - 12.0 + 1.6, 2), "gain_db": g, "fade_in": 0.6, "fade_out": 1.8, "duck": True})
        continue
    music.append({"src": f"04_audio/music/{name}.wav", "anchor": {"src": f"c{k}", "t": t0}, "in": 0, "dur": round(d + 1.6, 2),
                  "gain_db": g, "fade_in": 1.4, "fade_out": 1.8, "duck": True})

# ---------------------------------------------------------------- END SCREEN (12 s after the last word)
T_END = sum(a["out"] - a["in"] for a in aroll)
aroll.append({"gap": 12.0})
gfx.append({"at": round(T_END + 0.02, 3), "dur": 11.95, "component": "EndCard",  # client's first-long-video end card, never empty
            "props": {"logo": "brand_logo.png", "name": "Viral Reviewwala", "handle": "@Viralreviewwala",
                      "question": "Aap kis ka wait kar rahe ho?",  # PER VIDEO: his outro question + 3 hero posters
                      "posters": ["posters/doomsday.jpg", "posters/dune3.jpg", "posters/king.jpg"], "titles": ["Doomsday", "Dune 3", "King"]}})
music.append({"src": "04_audio/music/bangbang.wav", "at": round(T_END - 0.5, 3), "in": 30.0, "dur": 12.4, "gain_db": round(BED - lufs("bangbang"), 1),
              "fade_in": 1.4, "fade_out": 2.5, "duck": True})

# ---------------------------------------------------------------- overlap check (screen regions)
A = [a for a in aroll if "src" in a]


def tl_time(anchor):
    o = 0.0
    for a in A:
        if a["src"] == anchor["src"] and a["in"] - 1e-6 <= anchor["t"] < a["out"] + 1e-6:
            return o + anchor["t"] - a["in"]
        o += a["out"] - a["in"]
    sys.exit(f"anchor not kept: {anchor}")


FULL = {"PosterTitle", "SplitPosters", "CountdownCard", "ThreeWay", "EndScreen", "EndCard", "OttOpener", "StillPush"}


def regions(g):
    c, p = g["component"], g["props"]
    if c in FULL:
        return {"FULL"}
    if c == "PhotoCard":
        return {"L" if p.get("side") == "left" else "R"}
    if c == "PhotoRow":
        return {"L", "R"} if p.get("side", "both") == "both" else {"L" if p["side"] == "left" else "R"}
    if c == "CastCard":
        return {"L" if p.get("side", "left") == "left" else "R"}
    if c == "DateCard":
        return {"DATE"}
    if c == "Badge":
        return {"L" if p.get("side") == "left" else "R"}
    if c == "TextHit":
        return {"TEXT"}
    if c == "Subscribe":
        return {"TR"}
    return {c}


def clash_of(ra, rb, na, nb):
    u = ra | rb
    if ra & rb:
        return True
    if "FULL" in u and "TR" not in u:
        return True
    if "BROLL" in u and ({"FULL", "L", "R"} & u):
        if any(n.startswith(("CastCard", "Badge")) for n in (na, nb)):
            return False  # name label / badge over trailer footage is intended
        return True
    return False


def all_spans():
    out = []
    for b in broll:
        s0 = tl_time(b["anchor"]); out.append([s0, b, {"BROLL"}, f"broll {b['src']}@{b['in']}"])
    for g in gfx:
        s0 = tl_time(g["anchor"]) if "anchor" in g else g["at"]
        out.append([s0, g, regions(g), f"{g['component']} {g['props'].get('title') or g['props'].get('text') or g['props'].get('name') or g['props'].get('big') or ''}"])
    out.sort(key=lambda x: x[0])
    return out


# resolve: trim the earlier item to end where the later one starts (keep >= 0.7 s)
for _ in range(3):
    sp = all_spans()
    for i, (a0, ia, ra, na) in enumerate(sp):
        for b0, ib, rb, nb in sp[i + 1:]:
            if b0 >= a0 + ia["dur"] - 0.05:
                break
            if clash_of(ra, rb, na, nb) and b0 - a0 - 0.04 >= 0.7:
                ia["dur"] = round(b0 - a0 - 0.04, 2)
bad = 0
sp = all_spans()
for i, (a0, ia, ra, na) in enumerate(sp):
    for b0, ib, rb, nb in sp[i + 1:]:
        if b0 >= a0 + ia["dur"] - 0.05:
            break
        if clash_of(ra, rb, na, nb):
            bad += 1
            print(f"OVERLAP {a0:7.2f}+{ia['dur']:.2f} {na}  x  {b0:7.2f}+{ib['dur']:.2f} {nb}")

tl = json.loads((P / "05_edit/timeline.json").read_text())
srcs = {f"c{k}": f"01_raw/{k}.mp4" for k in ORDER}
srcs.update({f"tr_{t}": f"03_assets/trailers/{t}.mp4" for t in TR})
for x in sfx:
    x["gain_db"] = round(x["gain_db"] - 5, 1)  # whole SFX bus sits lower (client note)
seen = {}
for b in broll:
    s0, e0 = b["in"], b["in"] + b["dur"]
    for (q0, q1, qa) in seen.get(b["src"], []):
        if s0 < q1 and q0 < e0:
            print(f"DUP {b['src']} {s0:.1f}-{e0:.1f} overlaps {q0:.1f}-{q1:.1f} (first at {qa})")
    seen.setdefault(b["src"], []).append((s0, e0, b["anchor"]))
tl["duck"] = {"threshold": 0.025, "ratio": 6, "attack": 30, "release": 500}
# ---- client notes (Jan): light leak + mouse click on every jump cut; big subscribe bar every ~2 min, only on his face
def busy_windows(side_ok=False):
    """timeline intervals where something covers the frame (B-roll, graphics). side_ok: side photo cards don't block the bottom bar"""
    w = [(tl_time(b["anchor"]), tl_time(b["anchor"]) + b["dur"]) for b in broll]
    for g in gfx:
        if side_ok and g["component"] in ("PhotoCard", "PhotoRow", "Badge"):
            continue
        t0 = g["at"] if "at" in g else tl_time(g["anchor"])
        w.append((t0, t0 + g["dur"]))
    return w


BUSY = busy_windows()
BUSY_BAR = busy_windows(side_ok=True)
LEAKS = 0
o = 0.0
for i, (a0, a1) in enumerate(zip(A, A[1:])):
    o += a0["out"] - a0["in"]
    jump = a0["src"] == a1["src"] and a1["in"] - a0["out"] > 0.05 and not any(s0 - 0.3 < o < s1 + 0.3 for s0, s1 in BUSY)
    section = a0["src"] != a1["src"]  # film -> film: light leak replaces the dip to black
    if jump or section:
        if section:
            a1.pop("tr", None)
        d = 0.8 if section else 0.5
        gfx.append({"at": round(max(0, o - d / 2), 3), "dur": d, "component": "LightLeak", "props": {"strength": 0.75 if section else 0.5, "dir": 1 if LEAKS % 2 == 0 else -1}})
        sfx.append({"src": snd("click"), "at": round(o - 0.02, 3), "gain_db": -10})
        LEAKS += 1
TOTAL = sum(x["out"] - x["in"] for x in A)
SPANS, o = [], 0.0
for k in ORDER:
    d = sum(x["out"] - x["in"] for x in A if x["src"] == f"c{k}"); SPANS.append((o, o + d)); o += d
BARS = []
for target in [65 + 110 * i for i in range(int(TOTAL // 110) + 1)]:  # one bar ~every 110 s, from 1:05 (client: >=1 per 2 min)
    if target > TOTAL - 8:
        break
    for d in sorted({round(x * 0.5, 1) for x in range(0, 101)}, key=abs):
        for t in (target + d, target - d):
            ok = (any(s0 + 1.0 < t and t + 3.6 < s1 - 0.5 for s0, s1 in SPANS) and t + 3.6 < TOTAL - 1
                  and not any(t - 0.6 < s1 and s0 < t + 3.8 for s0, s1 in BUSY_BAR + [(b, b + 3.6) for b in BARS]))
            if ok:
                BARS.append(t); break
        else:
            continue
        break
for t in BARS:
    gfx.append({"at": round(t, 3), "dur": 3.6, "component": "SubscribeBar", "props": {"logo": "brand_logo.png", "name": "Viral Reviewwala", "handle": "@Viralreviewwala"}})
    for off, nm, db in ((0.0, "whoosh_fast", -18), (1.0, "click", -8), (1.67, "click", -9), (2.27, "click", -9), (2.3, "chime", -18)):
        sfx.append({"src": snd(nm), "at": round(t + off, 3), "gain_db": db})
print(f"light leaks: {LEAKS} jump cuts; subscribe bars at: {', '.join(f'{int(t // 60)}:{int(t % 60):02d}' for t in BARS)}")

# ---- editor's zoom pass: punch-ins on hook lines + under text cards, push-in at every film's start, 1 s eased ramps
RAMP = 1.0
PUNCH = [  # PER VIDEO hook words
         at("01", "धमाकेदार"), at("01", "लेकिन सिर्फ"), at("01", "exciting"), at("14", "genuinely"), at("15", "comment")]
PUNCH += [g["anchor"] for g in gfx if g["component"] == "TextHit"]


def split_punch(a, z=1.22, hold=2.6):
    for i, x in enumerate(aroll):
        if x.get("src") == a["src"] and x["in"] + 0.6 < a["t"] < x["out"] - 0.9:
            t0 = round(a["t"] - 0.08, 3); t1 = round(min(x["out"], t0 + hold), 3)
            head = {**x, "out": t0}
            mid = {k: v for k, v in x.items() if k != "tr"}; mid.update({"in": t0, "out": t1, "zoom": z, "cx": 0.5, "cy": 0.3})
            parts = [head, mid]
            if x["out"] - t1 > 0.9:
                tail = {k: v for k, v in x.items() if k != "tr"}; tail["in"] = t1
                parts.append(tail)
            else:
                mid["out"] = x["out"]
            aroll[i:i + 1] = parts
            return True
    return False


print("punch-ins:", sum(split_punch(a) for a in PUNCH), "of", len(PUNCH))
prev = None
firsts = {id(next(x for x in aroll if x.get("src") == f"c{k}")) for k in ORDER}
for x in aroll:
    if "src" not in x:
        continue
    z = x.get("zoom", 1.0)
    x.setdefault("cx", 0.5); x.setdefault("cy", 0.26)
    if id(x) in firsts:  # new film (after the dip) or the very first frame: ease in
        x["push"] = [1.0, max(z, 1.07), round(min(RAMP, x["out"] - x["in"]), 3)]; x["zoom"] = max(z, 1.07); z = x["zoom"]
    elif prev is not None and abs(prev - z) > 1e-3:
        x["push"] = [prev, z, round(min(RAMP, x["out"] - x["in"]), 3)]
    prev = z
tl.update({"sources": srcs, "aroll": aroll, "broll": broll, "gfx": gfx, "music": music, "sfx": sfx, "also_1080": False, "ass": None,  # client: no subtitles
           "voice": {"file": "04_audio/voice/voice_adobe.wav",  # PER VIDEO: make it with the Adobe step (PLAYBOOK step 7); client: Adobe Podcast Enhance v2 (speech 50%)
                     "chain": "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,deesser=i=0.3"},
          
           "subs_style": {"font": "Oswald", "size": 74, "key_size": 88, "margin_v": 46, "outline": 4.6, "shadow": 3.0, "back_color": "&H60000000",
                          "hide_under_full": False}})
(P / "05_edit/timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
print(f"timeline: {len(aroll)} aroll, {len(broll)} broll, {len(gfx)} gfx, {len(sfx)} sfx, {len(music)} music; overlaps: {bad}")

