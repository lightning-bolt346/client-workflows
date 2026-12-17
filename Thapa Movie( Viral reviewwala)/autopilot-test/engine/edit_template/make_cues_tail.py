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
