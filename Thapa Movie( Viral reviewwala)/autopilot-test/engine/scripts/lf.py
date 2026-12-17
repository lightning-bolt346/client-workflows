#!/usr/bin/env python3
"""lf: long-form commentary edit pipeline (talking head + trailers + graphics).

  lf new     <longform_dir> <slug> [--doc URL] [--raw URL|PATH ...]   project from _TEMPLATE, fetch brief + raw
  lf ingest  <project>                                               probe, CFR fix, transcribe (hi + en), pauses
  lf trailer <project> <url|file> [--name N]                         download + shot index + contact sheets
  lf gfx     <project> [--preview]                                   render timeline graphics (Remotion, alpha)
  lf build   <project> [--preview] [--only picture|audio|final]      timeline.json -> master + stems
  lf qa      <project> [--file F] [--transcribe]                     QA gate report + cut strips + gfx stills
  lf map     <project> --src S --t SECONDS                           source time -> timeline time
  lf stills  <project> --at 1.0,2.5 [--file F]                       frames for review

Engine (Remotion graphics): $LF_ENGINE or ~/Work/04_VideoLab/longform-engine
Run with: uv run --no-project -q --with numpy python lf.py ...   (alias: lf)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ENGINE = Path(os.environ.get("LF_ENGINE", Path.home() / "Work/04_VideoLab/longform-engine"))
CANVAS = (1920, 1080)  # working / design canvas
DIMMERS = {"TextHit", "ChapterCard", "LightLeak", "LeakClip"}  # intentional dim-over-shot overlays (semi-transparent by design)
FULLSCREEN = {"RankCard", "Split", "EndScreen", "EndCard", "StillPush", "PosterTitle", "SplitPosters", "CountdownCard", "ThreeWay", "OttOpener", "StatCard", "VsSplit"}
WORKERS = int(os.environ.get("LF_WORKERS", "3"))
FONT = str(next((p for p in [Path.home() / "Library/Fonts/Inter-Variable.ttf", Path("/System/Library/Fonts/Supplemental/Arial.ttf")] if p.exists()), "")).replace(":", "\\:")


# ---------------------------------------------------------------- utils
def log(*a):
    print("[lf]", *a, flush=True)


def run(cmd, check=True, capture=False, quiet=False):
    if not quiet:
        log("$", " ".join(str(c) for c in cmd)[:400])
    r = subprocess.run([str(c) for c in cmd], text=True, capture_output=capture or quiet)
    if check and r.returncode != 0:
        sys.stderr.write((r.stderr or "")[-4000:])
        raise SystemExit(f"command failed ({r.returncode}): {cmd[0]}")
    return r


def ff(*args, quiet=True):
    return run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *args], quiet=quiet)


def probe(path: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)], quiet=True)
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    out = {"duration": float(j["format"].get("duration", 0)), "has_audio": a is not None}
    if v:
        rf, af = Fraction(v.get("r_frame_rate", "0/1")), Fraction(v.get("avg_frame_rate", "0/1") or "0/1")
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        out.update(
            w=int(v["width"]), h=int(v["height"]), fps=str(rf), fps_f=float(rf) if rf else 0,
            vfr=bool(af and rf and abs(float(af) - float(rf)) > 0.01), rotation=rot,
            codec=v["codec_name"], pix_fmt=v.get("pix_fmt"), color=v.get("color_transfer"),
        )
    return out


def tscale(F: Fraction) -> str:
    n = F.numerator
    return str(n if n >= 1000 else n * (1000 // n + 1))


def fps_of(tl) -> Fraction:
    return Fraction(str(tl.get("fps", "30000/1001")))


def jload(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def jsave(p: Path, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def h(obj) -> str:
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:12]


def project_paths(proj: Path) -> dict:
    return {
        "raw": proj / "01_raw", "research": proj / "02_research", "assets": proj / "03_assets",
        "gfx_public": proj / "03_assets/gfx_public", "trailers": proj / "03_assets/trailers",
        "audio": proj / "04_audio", "edit": proj / "05_edit", "timeline": proj / "05_edit/timeline.json",
        "renders": proj / "06_renders", "export": proj / "07_export",
    }


# ---------------------------------------------------------------- new
def gdrive_id(url: str):
    m = re.search(r"/d/([A-Za-z0-9_-]{20,})", url) or re.search(r"[?&]id=([A-Za-z0-9_-]{20,})", url)
    return m.group(1) if m else None


def fetch_doc(url: str, out_dir: Path):
    did = gdrive_id(url)
    out_dir.mkdir(parents=True, exist_ok=True)
    if did and "docs.google.com/document" in url:
        for fmt in ("txt", "docx"):
            run(["curl", "-sSL", "-o", out_dir / f"brief.{fmt}", f"https://docs.google.com/document/d/{did}/export?format={fmt}"])
        txt = (out_dir / "brief.txt").read_text(encoding="utf-8", errors="ignore")
        if "<html" in txt[:500].lower():
            log("WARNING: doc is not public; open it in the browser (Chrome extension) and save the text to 02_research/brief.txt")
        return
    if did:  # a Drive file (docx/pdf)
        run(["uvx", "gdown", "--fuzzy", url, "-O", str(out_dir) + "/"])
        return
    run(["curl", "-sSL", "-o", out_dir / "brief.html", url])


def fetch_raw(src: str, raw_dir: Path):
    raw_dir.mkdir(parents=True, exist_ok=True)
    p = Path(src).expanduser()
    if p.exists():
        log("copy", p)
        shutil.copy2(p, raw_dir / p.name)
        return
    if "drive.google.com" in src:
        args = ["uvx", "gdown", "--fuzzy", src, "-O", str(raw_dir) + "/"]
        if "/folders/" in src:
            args = ["uvx", "gdown", "--folder", src, "-O", str(raw_dir)]
        run(args)
        return
    # yt-dlp handles YouTube/Instagram/Vimeo/direct links; frame.io/wetransfer need the browser.
    r = run(["yt-dlp", "-q", "--no-warnings", "-o", str(raw_dir / "%(title).80s.%(ext)s"), src], check=False)
    if r.returncode != 0:
        log("could not download", src, "-> use the browser/Chrome extension, then drop the file in", raw_dir)


def cmd_new(a):
    lf_dir = Path(a.longform_dir).expanduser()
    tpl = lf_dir / "_TEMPLATE"
    proj = lf_dir / "projects" / f"{dt.date.today().isoformat()}_{a.slug}"
    if proj.exists():
        log("project exists:", proj)
    else:
        shutil.copytree(tpl, proj)
    P = project_paths(proj)
    if a.doc:
        fetch_doc(a.doc, P["research"])
    for r in a.raw or []:
        fetch_raw(r, P["raw"])
    jsave(proj / "project.json", {"slug": a.slug, "created": dt.datetime.now().isoformat(timespec="seconds"), "doc": a.doc, "raw": a.raw})
    print(proj)


# ---------------------------------------------------------------- ingest
def transcribe(media: Path, out_dir: Path, lang: str):
    name = f"{media.stem}.{lang}"
    if (out_dir / f"{name}.json").exists():
        return out_dir / f"{name}.json"
    tmp = out_dir / f"_tx_{lang}"
    tmp.mkdir(parents=True, exist_ok=True)
    run([
        "mlx_whisper", str(media), "--model", "mlx-community/whisper-large-v3-turbo", "--language", lang,
        "--word-timestamps", "True", "--condition-on-previous-text", "False", "--temperature", "0",
        "--output-format", "json", "--output-dir", str(tmp), "--verbose", "False",
    ])
    got = next(tmp.glob("*.json"))  # mlx_whisper names output after the input file
    got.replace(out_dir / f"{name}.json")
    shutil.rmtree(tmp, ignore_errors=True)
    return out_dir / f"{name}.json"


def gap_fill(wav: Path, jpath: Path, lang: str, min_gap=1.5):
    """Whisper sometimes drops whole phrases. Re-transcribe each >min_gap hole that has speech energy and merge."""
    j = jload(jpath); segs = j.get("segments", [])
    # A dropped phrase shows up either as a gap between words or as one word "stretched" over the missing speech.
    holes = []
    for sg in segs:
        keep = []
        for w in sg.get("words", []) or []:
            if w["end"] - w["start"] > 1.2:
                holes.append((w["start"], w["end"]))
            else:
                keep.append(w)
        sg["words"] = keep
    ws = sorted(words_from(j), key=lambda x: x["s"])
    holes += [(a["e"], b["s"]) for a, b in zip(ws, ws[1:]) if b["s"] - a["e"] > min_gap]
    merged = []
    for h in sorted(holes):  # overlapping/adjacent holes -> one window (otherwise words get added twice)
        if merged and h[0] <= merged[-1][1] + 0.3:
            merged[-1] = (merged[-1][0], max(merged[-1][1], h[1]))
        else:
            merged.append(h)
    holes = merged
    added = 0
    for g0, g1 in holes:
        st = run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{g0:.3f}", "-t", f"{g1-g0:.3f}", "-i", str(wav),
                  "-af", "volumedetect", "-f", "null", "-"], quiet=True, check=False).stderr or ""
        m = re.search(r"mean_volume:\s*(-?[\d.]+)", st)
        if not m or float(m.group(1)) < -45:
            continue  # real silence
        a0 = max(0.0, g0 - 1.0); dur = (g1 - a0) + 1.0
        tmpd = jpath.parent / "_gap"; tmpd.mkdir(exist_ok=True)
        clip = tmpd / "w.wav"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a0:.3f}", "-t", f"{dur:.3f}", "-i", str(wav), str(clip)])
        run(["mlx_whisper", str(clip), "--model", "mlx-community/whisper-large-v3-turbo", "--language", lang,
             "--word-timestamps", "True", "--condition-on-previous-text", "False", "--temperature", "0",
             "--output-format", "json", "--output-dir", str(tmpd), "--verbose", "False"])
        got = jload(tmpd / "w.json")
        for sg in got.get("segments", []):
            nw = [dict(x, start=x["start"] + a0, end=x["end"] + a0) for x in sg.get("words", []) or []]
            nw = [x for x in nw if x["start"] >= g0 - 0.05 and x["end"] <= g1 + 0.05]
            if nw:
                segs.append({"start": nw[0]["start"], "end": nw[-1]["end"], "text": "".join(x["word"] for x in nw), "words": nw})
                added += len(nw)
        shutil.rmtree(tmpd, ignore_errors=True)
    if holes:
        segs = sorted(segs, key=lambda x: x["start"]); last_end = -1.0
        for sg in segs:  # final guard: drop any word starting inside the previous kept word
            kept = []
            for w in sg.get("words", []) or []:
                if w["start"] < last_end - 0.05:
                    continue
                kept.append(w); last_end = w["end"]
            sg["words"] = kept
        j["segments"] = segs; jsave(jpath, j)
        log(f"gap-fill {jpath.name}: +{added} words in {len(holes)} hole(s)")


def words_from(j) -> list:
    ws = []
    for s in j.get("segments", []):
        for w in s.get("words", []) or []:
            ws.append({"w": w["word"].strip(), "s": round(w["start"], 3), "e": round(w["end"], 3), "p": round(w.get("probability", 1), 2)})
    return ws


def cmd_ingest(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    vids = sorted([p for p in P["raw"].iterdir() if p.suffix.lower() in (".mp4", ".mov", ".mkv", ".m4v", ".mxf") and not p.name.startswith(("_", "."))])
    if not vids:
        raise SystemExit("no raw video in 01_raw")
    sources = {}
    for v in vids:
        info = probe(v)
        log(v.name, info)
        use = v
        if info.get("vfr") or info.get("rotation"):
            fixed = P["raw"] / "_cfr" / (v.stem + ".mp4")
            if not fixed.exists():
                fixed.parent.mkdir(exist_ok=True)
                target = Fraction(info["fps"]).limit_denominator(1001)
                log("VFR/rotation -> CFR mezzanine", fixed.name, target)
                ff("-i", v, "-vf", f"fps={target}", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
                   "-c:a", "pcm_s24le", "-ar", "48000", fixed.with_suffix(".mov"))
                fixed = fixed.with_suffix(".mov")
            use = fixed
            info = probe(use)
        key = re.sub(r"[^a-z0-9]+", "_", v.stem.lower()).strip("_")[:24] or "cam"
        wav = P["research"] / f"{key}.wav"
        if not wav.exists():
            ff("-i", use, "-vn", "-ac", "1", "-ar", "16000", wav)
        # Two passes: Hindi for faithful timing/content, English for romanized-ish reading. Timings come from 'hi'.
        langs = a.langs.split(",")
        for lang in langs:
            transcribe(wav, P["research"], lang)
        gap_fill(wav, P["research"] / f"{key}.{langs[0]}.json", langs[0])
        base = jload(P["research"] / f"{key}.{langs[0]}.json")
        words = sorted(words_from(base), key=lambda w: w["s"])  # gap-filled segments can be out of order
        # pauses (cut candidates): gaps > 0.45 s between words
        pauses = [{"s": words[i]["e"], "e": words[i + 1]["s"], "dur": round(words[i + 1]["s"] - words[i]["e"], 3)}
                  for i in range(len(words) - 1) if words[i + 1]["s"] - words[i]["e"] > 0.45]
        jsave(P["research"] / f"{key}.words.json", words)
        jsave(P["research"] / f"{key}.pauses.json", pauses)
        # readable transcript with timestamps per segment from each language pass
        for lang in langs:
            j = jload(P["research"] / f"{key}.{lang}.json")
            lines = [f"[{s['start']:8.2f}-{s['end']:8.2f}] {s['text'].strip()}" for s in j.get("segments", [])]
            (P["research"] / f"{key}.{lang}.transcript.txt").write_text("\n".join(lines), encoding="utf-8")
        loud = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(use), "-vn", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], quiet=True, check=False).stderr
        m = re.search(r"I:\s+(-?[\d.]+) LUFS", loud or "")
        sources[key] = {"path": str(use.relative_to(proj)), "orig": str(v.relative_to(proj)), **info, "lufs": float(m.group(1)) if m else None,
                        "words": len(words), "pauses_over_450ms": len(pauses)}
    jsave(P["research"] / "sources.json", sources)
    log("ingest done:", list(sources))


# ---------------------------------------------------------------- trailer index
def cmd_trailer(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    P["trailers"].mkdir(parents=True, exist_ok=True)
    src = a.url
    name = a.name
    if Path(src).expanduser().exists():
        f = Path(src).expanduser()
        name = name or re.sub(r"[^a-z0-9]+", "_", f.stem.lower())[:40]
        dst = P["trailers"] / f"{name}{f.suffix}"
        if not dst.exists():
            shutil.copy2(f, dst)
    else:
        name = name or "trailer_" + h(src)[:6]
        dst = P["trailers"] / f"{name}.mp4"
        if not dst.exists():
            run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*[height<=2160][ext=mp4]+ba[ext=m4a]/bv*[height<=2160]+ba/b",
                 "--merge-output-format", "mp4", "--write-info-json", "-o", str(P["trailers"] / f"{name}.%(ext)s"), src])
    info = probe(dst)
    idx_dir = P["trailers"] / f"{name}_index"
    idx_dir.mkdir(exist_ok=True)
    # 1) shots
    csv = idx_dir / "shots.csv"
    if not csv.exists():
        run(["scenedetect", "-q", "-i", str(dst), "-o", str(idx_dir), "detect-adaptive", "list-scenes", "-f", "shots.csv"], quiet=True)
    rows = [l.split(",") for l in csv.read_text().splitlines()]
    hi = next(i for i, r in enumerate(rows) if r and r[0] == "Scene Number")
    H = rows[hi]
    shots = []
    for r in rows[hi + 1:]:
        if not r or not r[0]:
            continue
        s, e = float(r[H.index("Start Time (seconds)")]), float(r[H.index("End Time (seconds)")])
        shots.append({"i": int(r[0]), "s": round(s, 3), "e": round(e, 3), "dur": round(e - s, 3)})
    # 2) per-frame luma to find fades / black / white edges (clean in/out per shot)
    yv = idx_dir / "yavg.txt"
    if not yv.exists():
        ff("-i", dst, "-an", "-vf", f"scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file={yv}", "-f", "null", "-")
    ys, t = [], None
    for line in yv.read_text().splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"YAVG=([\d.]+)", line)
        if m and t is not None:
            ys.append((t, float(m.group(1))))
    for sh in shots:
        fr = [(t, y) for t, y in ys if sh["s"] <= t < sh["e"]]
        good = [t for t, y in fr if 18 < y < 232]
        sh["clean_in"] = round(good[0], 3) if good else sh["s"]
        sh["clean_out"] = round(good[-1], 3) if good else sh["e"]
        sh["usable"] = len(good) > max(3, 0.5 * len(fr))
        sh["luma"] = round(sum(y for _, y in fr) / max(1, len(fr)), 1)
    # 3) letterbox crop (most common cropdetect result)
    cd = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(dst), "-vf", "fps=1,cropdetect=24:2:0", "-f", "null", "-"], quiet=True, check=False).stderr
    crops = re.findall(r"crop=(\d+:\d+:\d+:\d+)", cd or "")
    crop = max(set(crops), key=crops.count) if crops else None
    # 4) stills + contact sheets with shot numbers
    st_dir = idx_dir / "stills"
    st_dir.mkdir(exist_ok=True)
    for sh in shots:
        out = st_dir / f"{sh['i']:03d}.jpg"
        if not out.exists():
            mid = (sh["clean_in"] + sh["clean_out"]) / 2
            ff("-ss", f"{mid:.3f}", "-i", dst, "-frames:v", "1", "-vf",
               f"scale=384:-2,drawtext=fontfile={FONT}:text='{sh['i']}  {sh['s']:.1f}s':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6", "-q:v", "4", out)
        sh["still"] = str(out.relative_to(proj))
    ff("-framerate", "1", "-pattern_type", "glob", "-i", str(st_dir / "*.jpg"), "-vf", "tile=6x6:padding=3", "-q:v", "4", str(idx_dir / "sheet_%02d.jpg"))
    jsave(idx_dir / "index.json", {"file": str(dst.relative_to(proj)), "probe": info, "crop": crop, "shots": shots})
    log(f"{name}: {len(shots)} shots, crop={crop}, sheets in {idx_dir}")


# ---------------------------------------------------------------- timeline resolve
def resolve(proj: Path, tl: dict):
    F = fps_of(tl)
    srcs = {k: (proj / v if not str(v).startswith("/") else Path(v)) for k, v in tl["sources"].items()}
    items, rec = [], 0  # rec in frames
    for i, it in enumerate(tl["aroll"]):
        if "gap" in it:
            n = round(Fraction(str(it["gap"])) * F)
            items.append({**it, "idx": i, "kind": "gap", "r0": rec, "r1": rec + n, "n": n})
        else:
            n = round((Fraction(str(it["out"])) - Fraction(str(it["in"]))) * F)
            items.append({**it, "idx": i, "kind": "aroll", "r0": rec, "r1": rec + n, "n": n})
        rec += n
    total = rec

    def to_rec(spec, default_src=None) -> int:
        """spec: number (timeline seconds) or {"src":..,"t":..} anchored to a source time."""
        if isinstance(spec, (int, float, str)):
            return round(Fraction(str(spec)) * F)
        s, t = spec.get("src", default_src), float(spec["t"])
        for it in items:
            if it["kind"] == "aroll" and it["src"] == s and float(it["in"]) - 1e-6 <= t < float(it["out"]) + 1e-6:
                return it["r0"] + round((Fraction(str(t)) - Fraction(str(it["in"]))) * F) + round(Fraction(str(spec.get("offset", 0))) * F)
        raise SystemExit(f"anchor {spec} is not inside any kept A-roll segment (was it cut?)")

    def place(lst):
        out = []
        for j, b in enumerate(lst or []):
            r0 = to_rec(b["at"]) if "at" in b else to_rec(b["anchor"])
            n = round(Fraction(str(b["dur"])) * F)
            out.append({**b, "idx": j, "r0": max(0, r0), "r1": min(total, r0 + n)})
        return out

    return {"F": F, "srcs": srcs, "items": items, "total": total, "broll": place(tl.get("broll")), "gfx": place(tl.get("gfx")),
            "music": place(tl.get("music")), "sfx": [{**s, "r0": to_rec(s["at"] if "at" in s else s["anchor"])} for s in tl.get("sfx", [])]}


def cmd_map(a):
    proj = Path(a.project).expanduser().resolve()
    tl = jload(project_paths(proj)["timeline"])
    R = resolve(proj, tl)
    for it in R["items"]:
        if it["kind"] == "aroll" and it["src"] == a.src and float(it["in"]) <= a.t < float(it["out"]):
            r = it["r0"] + round((Fraction(str(a.t)) - Fraction(str(it["in"]))) * R["F"])
            print(f"{float(r / R['F']):.3f}")
            return
    raise SystemExit("time not in any kept segment")


# ---------------------------------------------------------------- picture
def zoom_vf(z=1.0, cx=0.5, cy=0.5, push=None, local0=0.0, dur=1.0, w=CANVAS[0], hgt=CANVAS[1]):
    """Cover-scale to canvas, then static zoom or eased push (supersampled to avoid jitter)."""
    base = f"scale={w}:{hgt}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{hgt}"
    if not push and abs(z - 1.0) < 1e-4:
        return base
    if not push:
        cw, ch = round(w / z / 2) * 2, round(hgt / z / 2) * 2
        x = f"min(max(0,(iw-{cw})*{cx}),iw-{cw})"
        y = f"min(max(0,(ih-{ch})*{cy}),ih-{ch})"
        return f"{base},crop={cw}:{ch}:'{x}':'{y}',scale={w}:{hgt}:flags=lanczos"
    z0, z1 = push[0], push[1]
    ramp = push[2] if len(push) > 2 else dur  # optional ramp seconds: ease to z1, then hold
    p = f"clip((t+{local0:.4f})/{min(ramp, dur):.4f},0,1)"
    e = f"({p}*{p}*(3-2*{p}))"  # smoothstep
    Z = f"({z0}+({z1}-{z0})*{e})"
    W2, H2 = w * 2, hgt * 2
    return (f"{base},scale={W2}:{H2}:flags=lanczos,scale=w='trunc({W2}*{Z}/2)*2':h='trunc({H2}*{Z}/2)*2':eval=frame:flags=bicubic,"
            f"crop={W2}:{H2}:x='(iw-{W2})*{cx}':y='(ih-{H2})*{cy}',scale={w}:{hgt}:flags=lanczos")


def picture_pieces(R):
    bounds = {0, R["total"]}
    for it in R["items"]:
        bounds |= {it["r0"], it["r1"]}
    for b in R["broll"]:
        bounds |= {b["r0"], b["r1"]}
    bounds = sorted(x for x in bounds if 0 <= x <= R["total"])
    pieces = []
    for f0, f1 in zip(bounds, bounds[1:]):
        if f1 <= f0:
            continue
        top = [b for b in R["broll"] if b["r0"] <= f0 and b["r1"] >= f1]
        if top:
            b = top[-1]
            pieces.append({"type": "broll", "f0": f0, "f1": f1, "b": b})
            continue
        it = next(x for x in R["items"] if x["r0"] <= f0 < x["r1"])
        pieces.append({"type": it["kind"], "f0": f0, "f1": f1, "it": it})
    # merge adjacent identical continuous pieces is unnecessary: concat is frame exact
    return pieces


def piece_source(R, pc, back_frames=0):
    """(src, t0, vf) for a picture piece; back_frames>0 starts that many frames earlier (transition handles)."""
    F = R["F"]
    if pc["type"] == "aroll":
        it = pc["it"]
        local0 = float((pc["f0"] - it["r0"] - back_frames) / F)
        t0 = float(Fraction(str(it["in"])) + (pc["f0"] - it["r0"] - back_frames) / F)
        vf = zoom_vf(it.get("zoom", 1.0), it.get("cx", 0.5), it.get("cy", 0.42), it.get("push"), local0, float(it["n"] / F))
        grade = it.get("grade") or R.get("grade")
        src = R["srcs"][it["src"]]
    else:
        b = pc["b"]
        local0 = float((pc["f0"] - b["r0"] - back_frames) / F)
        t0 = float(b["in"]) + local0 * float(b.get("speed", 1.0))
        pre = f"crop={b['crop']}," if b.get("crop") else ""
        vf = pre + zoom_vf(b.get("zoom", 1.0), b.get("cx", 0.5), b.get("cy", 0.5), b.get("push"), local0, float((b["r1"] - b["r0"]) / F))
        if b.get("speed", 1.0) != 1.0:
            vf = f"setpts=PTS/{b['speed']}," + vf
        grade = b.get("grade")
        src = R["srcs"][b["src"]]
    if grade:
        vf += "," + grade
    return src, max(0.0, t0), vf


def encode_piece(R, pc, out: Path, crf: int):
    F = R["F"]
    n = pc["f1"] - pc["f0"]
    common = ["-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "60", "-bf", "2",
              "-r", str(F), "-video_track_timescale", tscale(F), "-frames:v", str(n), "-an", str(out)]
    if pc["type"] == "gap":
        ff("-f", "lavfi", "-i", f"color=c=black:s={CANVAS[0]}x{CANVAS[1]}:r={F}", *common)
        return
    src, t0, vf = piece_source(R, pc)
    tin, tout = pc.get("tr_in"), pc.get("tr_out")
    if tin and tin["type"] == "dip":
        hd = max(1, int(tin.get("frames", 8)) // 2)
        vf += f",fade=t=in:st=0:d={hd / float(F):.4f}"
    if tout and tout["type"] == "dip":
        hd = max(1, int(tout.get("frames", 8)) // 2)
        vf += f",fade=t=out:st={(n - hd) / float(F):.4f}:d={hd / float(F):.4f}"
    nxt = tout.get("next") if tout else None
    if tout and tout["type"] in ("dissolve", "blur") and nxt and nxt["type"] != "gap":
        d = min(int(tout.get("frames", 8)), n)
        s1, t1, vf1 = piece_source(R, nxt, back_frames=d)
        st = (n - d) / float(F)
        blur0 = blur1 = ""
        if tout["type"] == "blur":  # focus pull: outgoing softens, incoming arrives soft then sharpens under the fade
            blur0 = f",gblur=sigma=14:enable='gte(t,{st:.4f})'"
            blur1 = ",gblur=sigma=6"
        g = (f"[0:v]fps={F},{vf},setsar=1{blur0},format=yuv420p[a];"
             f"[1:v]fps={F},{vf1},setsar=1{blur1},format=yuva420p,fade=t=in:st=0:d={d / float(F):.4f}:alpha=1,"
             f"setpts=PTS-STARTPTS+{st:.6f}/TB[b];[a][b]overlay=eof_action=pass:format=auto,format=yuv420p[v]")
        ff("-ss", f"{t0:.6f}", "-i", src, "-ss", f"{t1:.6f}", "-i", s1, "-filter_complex", g, "-map", "[v]", *common)
        return
    ff("-ss", f"{t0:.6f}", "-i", src, "-vf", f"fps={F},{vf},setsar=1,format=yuv420p", *common)


def attach_transitions(pieces):
    """Item 'tr' = transition INTO that item ({type: dissolve|dip|blur, frames}); broll 'tr_out' = transition when it ends."""
    for k in range(len(pieces) - 1):
        a, b = pieces[k], pieces[k + 1]
        item_b = b.get("it") or b.get("b")
        tr = None
        if item_b is not None and item_b.get("r0") == b["f0"] and item_b.get("tr"):
            tr = item_b["tr"]
        elif a["type"] == "broll" and a["b"]["r1"] == a["f1"] and a["b"].get("tr_out"):
            tr = a["b"]["tr_out"]
        if tr:
            a["tr_out"] = {**tr, "next": b}
            if tr["type"] == "dip":
                b["tr_in"] = dict(tr)


def build_picture(proj, R, P, crf=14):
    pieces = picture_pieces(R)
    attach_transitions(pieces)
    pdir = P["renders"] / "pieces"
    pdir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for k, pc in enumerate(pieces):
        spec = {k2: v for k2, v in pc.items() if k2 not in ("it", "b", "tr_out", "tr_in")}
        spec["src"] = pc.get("it", pc.get("b", {}))
        spec["crf"] = crf
        spec["v"] = 4
        if pc.get("tr_out"):
            nx = pc["tr_out"]["next"]
            spec["tr_out"] = {"t": pc["tr_out"]["type"], "f": pc["tr_out"].get("frames"), "next": [nx["f0"], nx.get("it", nx.get("b", {}))]}
        if pc.get("tr_in"):
            spec["tr_in"] = pc["tr_in"]
        out = pdir / f"{k:04d}_{h(spec)}.mp4"
        pc["file"] = out
        if out.exists():  # a killed run can leave a short but readable piece: re-encode it
            got = run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                       "-of", "csv=p=0", str(out)], quiet=True).stdout.strip()
            if got != str(pc["f1"] - pc["f0"]):
                out.unlink()
        if not out.exists():
            jobs.append((pc, out))
    log(f"picture: {len(pieces)} pieces, {len(jobs)} to encode")
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(lambda j: encode_piece(R, j[0], j[1], crf), jobs))
    lst = P["renders"] / "pieces.txt"
    lst.write_text("".join(f"file '{pc['file']}'\n" for pc in pieces))
    pic = P["renders"] / "picture.mp4"
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic)
    nb = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                  "-of", "csv=p=0", str(pic)], quiet=True).stdout.strip())
    if nb != R["total"]:
        raise SystemExit(f"picture frame count {nb} != timeline {R['total']} (piece encode problem)")
    jsave(P["edit"] / "edl/pieces.json", [{k: (str(v) if isinstance(v, Path) else v) for k, v in pc.items() if k not in ("it", "b", "tr_out", "tr_in")} | {"tr": (pc.get("tr_out") or {}).get("type"), "src": (pc.get("it") or pc.get("b"))["src"] if pc["type"] != "gap" else None} for pc in pieces])
    log("picture ok:", pic, nb, "frames")
    return pic


# ---------------------------------------------------------------- audio
VOICE_CHAIN = "highpass=f=80,afftdn=nr=8:nf=-42,equalizer=f=280:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=1.5,acompressor=threshold=-20dB:ratio=3:attack=10:release=120,deesser"


def latency_samples(a: Path, b: Path, sr=48000) -> int:
    try:
        import numpy as np
    except ImportError:
        log("numpy missing: skipping latency compensation")
        return 0

    def load(p):
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-t", "30", "-i", str(p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
        return np.frombuffer(r.stdout, dtype=np.float32)

    x, y = load(a), load(b)
    n = min(len(x), len(y))
    if n < sr:
        return 0
    x, y = x[:n], y[:n]
    N = 1 << (2 * n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(y, N) * np.conj(np.fft.rfft(x, N)), N)
    lag = int(np.argmax(np.abs(np.concatenate([c[-4800:], c[:4800]])))) - 4800
    return lag


def build_audio(proj, R, P, tl):
    F, total = R["F"], R["total"]
    D = float(total / F)
    adir = P["renders"] / "audio"
    adir.mkdir(parents=True, exist_ok=True)
    # --- voice: frame-exact per segment, micro-fades only at real splices
    items = R["items"]
    src_keys = sorted({it["src"] for it in items if it["kind"] == "aroll"})
    inputs, fc, labels = [], [], []
    for k in src_keys:
        inputs += ["-i", R["srcs"][k]]
    for j, it in enumerate(items):
        d = float(it["n"] / F)
        if it["kind"] == "gap":
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.6f}[a{j}]")
        else:
            prev = items[j - 1] if j else None
            nxt = items[j + 1] if j + 1 < len(items) else None
            cont_in = prev and prev["kind"] == "aroll" and prev["src"] == it["src"] and abs(float(prev["out"]) - float(it["in"])) < 0.02
            cont_out = nxt and nxt["kind"] == "aroll" and nxt["src"] == it["src"] and abs(float(nxt["in"]) - float(it["out"])) < 0.02
            fi = "" if cont_in else ",afade=t=in:d=0.015"
            fo = "" if cont_out else f",afade=t=out:st={max(0, d - 0.03):.6f}:d=0.03"
            ix = src_keys.index(it["src"])
            fc.append(f"[{ix}:a]atrim=start={float(it['in']):.6f}:duration={d:.6f},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"aformat=channel_layouts=stereo{fi}{fo},apad=whole_dur={d:.6f},atrim=0:{d:.6f}[a{j}]")
        labels.append(f"[a{j}]")
    # broll sound (rare: a trailer line we want heard)
    fx = [b for b in R["broll"] if b.get("audio_db") is not None]
    for m, b in enumerate(fx):
        inputs += ["-i", R["srcs"][b["src"]]]
    voice_raw = adir / "voice_raw.wav"
    graph = ";".join(fc) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[vr]"
    ff(*inputs, "-filter_complex", graph, "-map", "[vr]", "-c:a", "pcm_s24le", voice_raw)
    vfile = tl.get("voice", {}).get("file")  # e.g. Adobe-enhanced voice, already aligned to this edit
    if vfile:
        vf = Path(vfile) if Path(vfile).is_absolute() else Path(proj) / vfile
        dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(voice_raw)],capture_output=True,text=True).stdout)
        ff("-i", vf, "-af", f"aresample=48000,apad,atrim=0:{dur}", "-ac", "1", "-c:a", "pcm_s24le", adir / "voice_file.wav")
        voice_raw = adir / "voice_file.wav"
    # --- voice processing + latency compensation
    chain = tl.get("voice", {}).get("chain", VOICE_CHAIN)
    voice_p = adir / "voice_proc_raw.wav"
    ff("-i", voice_raw, "-af", chain, "-c:a", "pcm_s24le", voice_p)
    lag = latency_samples(voice_raw, voice_p)
    voice = adir / "voice.wav"
    vg = tl.get("voice", {}).get("gain_db", 0)
    if lag > 0:
        log(f"voice chain latency {lag} samples ({lag / 48:.1f} ms) -> compensating")
        ff("-i", voice_p, "-af", f"atrim=start_sample={lag},asetpts=PTS-STARTPTS,apad=whole_dur={D:.6f},atrim=0:{D:.6f},volume={vg}dB", "-c:a", "pcm_s24le", voice)
    else:
        ff("-i", voice_p, "-af", f"apad=whole_dur={D:.6f},atrim=0:{D:.6f},volume={vg}dB", "-c:a", "pcm_s24le", voice)
    # --- broll fx bus
    def bus(items_, name, key_src):
        out = adir / f"{name}.wav"
        if not items_:
            ff("-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", f"{D:.6f}", "-c:a", "pcm_s24le", out)
            return out
        ins, parts = [], []
        for q, it in enumerate(items_):
            ins += ["-i", key_src(it)]
            at = float(it["r0"] / F)
            if name == "sfx":
                dur = float(it.get("dur", 30))
                tr = f"atrim=0:{dur:.3f},"
                fades = ""
            else:
                dur = float((it["r1"] - it["r0"]) / F)
                tr = f"atrim=start={float(it.get('in', 0)):.6f}:duration={dur:.6f},"
                fades = f",afade=t=in:d={it.get('fade_in', 0.25)},afade=t=out:st={max(0, dur - it.get('fade_out', 1.0)):.3f}:d={it.get('fade_out', 1.0)}"
            gain = it.get("gain_db", it.get("audio_db", 0))
            parts.append(f"[{q}:a]{tr}asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo{fades},volume={gain}dB,"
                         f"adelay=delays={int(round(at * 1000))}:all=1[b{q}]")
        g = ";".join(parts) + ";" + "".join(f"[b{q}]" for q in range(len(items_))) + \
            f"amix=inputs={len(items_)}:normalize=0:dropout_transition=0,apad=whole_dur={D:.6f},atrim=0:{D:.6f}[o]"
        ff(*ins, "-filter_complex", g, "-map", "[o]", "-c:a", "pcm_s24le", out)
        return out

    fxbus = bus(fx, "brollfx", lambda b: R["srcs"][b["src"]]) if fx else bus([], "brollfx", None)
    # SFX: normalise each file to -20 LUFS once (cache), then cue gain
    sfx_cache = adir / "sfx_norm"
    sfx_cache.mkdir(exist_ok=True)

    def sfx_src(s):
        p = proj / s["src"]
        o = sfx_cache / (h(str(p)) + ".wav")
        if not o.exists():
            ff("-i", p, "-af", "loudnorm=I=-20:TP=-3:LRA=11,aresample=48000", "-ac", "2", "-c:a", "pcm_s24le", o)
        return o

    sfx = bus(R["sfx"], "sfx", sfx_src)
    music_items = [m for m in R["music"]]
    duck = music_items  # all beds on the ducked bus: the non-ducked bus once ignored adelay (end bed played at 0:00). No voice => no ducking anyway.
    noduck = []
    mus_d = bus(duck, "music_duck_in", lambda m: proj / m["src"])
    mus_n = bus(noduck, "music_free", lambda m: proj / m["src"])
    music = adir / "music.wav"
    dk = tl.get("duck", {"threshold": 0.03, "ratio": 4, "attack": 40, "release": 450})
    ff("-i", mus_d, "-i", voice, "-i", mus_n, "-filter_complex",
       f"[0:a][1:a]sidechaincompress=threshold={dk['threshold']}:ratio={dk['ratio']}:attack={dk['attack']}:release={dk['release']}:makeup=1[d];"
       f"[d][2:a]amix=inputs=2:normalize=0[o]", "-map", "[o]", "-c:a", "pcm_s24le", music)
    # --- mix -> -14 LUFS, TP <= -1
    pre = adir / "mix_pre.wav"
    ff("-i", voice, "-i", music, "-i", sfx, "-i", fxbus, "-filter_complex", "amix=inputs=4:normalize=0", "-c:a", "pcm_s24le", pre)
    st = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(pre), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], quiet=True, check=False).stderr
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", st).group(1))
    target = tl.get("loudness", -14.0)
    G = target - I
    log(f"pre-mix {I} LUFS -> gain {G:+.2f} dB")
    mix = adir / "mix.wav"
    ff("-i", pre, "-af", f"volume={G:.3f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled:latency=1", "-c:a", "pcm_s24le", mix)
    stems = P["export"] / "stems"
    stems.mkdir(parents=True, exist_ok=True)
    for name, p in (("voice", voice), ("music", music), ("sfx", sfx)):
        ff("-i", p, "-af", f"volume={G:.3f}dB", "-c:a", "pcm_s24le", stems / f"{name}.wav")
    return mix


# ---------------------------------------------------------------- gfx (Remotion)
def gfx_bundle(P):
    bdir = P["renders"] / "gfx" / "_bundle"
    stamp = bdir / ".stamp"
    fonts = P["gfx_public"] / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    for f in (ENGINE / "gfx/public/fonts").glob("*.ttf"):  # engine defaults (theme fallbacks) must always exist
        if not (fonts / f.name).exists():
            shutil.copy2(f, fonts / f.name)
    files = sorted([p for p in (ENGINE / "gfx/src").rglob("*") if p.is_file()] + [p for p in P["gfx_public"].rglob("*") if p.is_file()])
    key = h([(str(p), p.stat().st_mtime, p.stat().st_size) for p in files])
    if stamp.exists() and stamp.read_text() == key:
        return bdir
    run(["pnpm", "--dir", str(ENGINE / "gfx"), "exec", "remotion", "bundle", "--public-dir", str(P["gfx_public"]), "--out-dir", str(bdir)], quiet=True)
    stamp.write_text(key)
    return bdir


def cmd_gfx(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    tl = jload(P["timeline"])
    R = resolve(proj, tl)
    F = R["F"]
    mw = tl.get("master", [3840, 2160])[0]
    scale = 1 if a.preview else mw / CANVAS[0]
    # engine-free path: when every cue already has a pre-rendered "clip" (e.g. a project's make_gfx.py), Remotion is not needed
    bdir = gfx_bundle(P) if any(not g.get("clip") for g in R["gfx"]) else None
    gdir = P["renders"] / "gfx"
    gdir.mkdir(parents=True, exist_ok=True)
    theme = tl.get("theme", {})
    jobs = []
    for g in R["gfx"]:
        secs = float((g["r1"] - g["r0"]) / F)
        props = {"component": g["component"], "props": g.get("props", {}), "theme": {**theme, **g.get("theme", {})}, "seconds": secs,
                 "fps": float(F), "background": "transparent"}
        if g.get("clip"):  # pre-rendered alpha overlay (e.g. a keyed stock light leak): used as is, no Remotion render
            g["file"] = str((proj / g["clip"]).resolve())
            continue
        key = h({**props, "scale": scale, "v": 3, "code": (bdir / ".stamp").read_text()})  # code change => re-render (LEARNINGS)
        out = gdir / f"{g['component']}_{key}.mov"
        g["file"] = str(out)
        if not out.exists():
            pf = gdir / f"{key}.props.json"
            jsave(pf, props)
            jobs.append([
                "pnpm", "--dir", str(ENGINE / "gfx"), "exec", "remotion", "render", str(bdir), "Gfx", str(out), f"--props={pf}",
                f"--scale={scale}", "--codec=prores", "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png",
                "--license-key=free-license", "--log=error"])
    (gdir / "manifest.txt").write_text("".join(g["file"] + "\n" for g in R["gfx"]))  # current graphics (lf prune keeps these)
    wm = tl.get("watermark")
    if wm and wm.get("file"):  # pre-rendered full-canvas PNG
        jsave(gdir / "watermark.json", {"file": wm["file"], "hide": wm.get("hide", [])})
    elif wm:
        wpf = gdir / "watermark.props.json"
        jsave(wpf, {"component": "Watermark", "props": wm.get("props", {}), "theme": theme, "seconds": 1, "fps": float(F), "background": "transparent"})
        wout = gdir / f"watermark_{h([wm, theme, scale])}.png"
        if not wout.exists():
            run(["pnpm", "--dir", str(ENGINE / "gfx"), "exec", "remotion", "still", str(bdir), "Gfx", str(wout), f"--props={wpf}", f"--scale={scale}",
                 "--image-format=png", "--frame=0", "--license-key=free-license", "--log=error"], quiet=True)
        jsave(gdir / "watermark.json", {"file": str(wout), "hide": wm.get("hide", [])})
    log(f"gfx: {len(R['gfx'])} items, {len(jobs)} to render")
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda c: run(c, quiet=True), jobs))
    # Guard: overlay graphics must be transparent (a leaked background would cover the speaker).
    bad = []
    for g in R["gfx"]:
        full = g["component"] in FULLSCREEN or g.get("props", {}).get("full") or g.get("fullscreen")
        mid = float((g["r1"] - g["r0"]) / F) / 2
        st = run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{mid:.3f}", "-i", g["file"], "-frames:v", "1", "-vf",
                  "alphaextract,format=gray,scale=96:54,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"], quiet=True, check=False)
        m = re.search(r"YAVG=([\d.]+)", st.stdout or "")
        cover = float(m.group(1)) / 255 if m else -1
        g["alpha_cover"] = round(cover, 3)
        if not full and cover > 0.45 and g["component"] not in DIMMERS:
            bad.append(f"{g['component']} #{g['idx']} covers {cover:.0%} of frame (overlay should be mostly transparent)")
        if full and 0 <= cover < 0.98:
            bad.append(f"{g['component']} #{g['idx']} is full-screen but only {cover:.0%} opaque (hole would show the layer below)")
    if bad:
        raise SystemExit("GFX ALPHA CHECK FAILED:\n  " + "\n  ".join(bad))
    jsave(gdir / "gfx_map.json", [{"idx": g["idx"], "r0": g["r0"], "r1": g["r1"], "file": g["file"], "component": g["component"], "alpha_cover": g.get("alpha_cover")} for g in R["gfx"]])


# ---------------------------------------------------------------- final
def subs_dir(proj, tl, P):
    d = Path.home() / ".cache/lf/subs" / h(str(proj))
    (d / "fonts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(proj / tl["ass"], d / "subs.ass")
    for f in (P["gfx_public"] / "fonts").glob("*.ttf"):
        if "Variable" not in f.name:  # libass picks a variable font over the static family and falls back to a generic sans
            shutil.copy2(f, d / "fonts" / f.name)
    return d


def cmd_build(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    tl = jload(P["timeline"])
    R = resolve(proj, tl)
    R["grade"] = tl.get("grade")
    F, total = R["F"], R["total"]
    log(f"timeline: {total} frames = {float(total / F):.2f}s @ {F}")
    only = a.only
    pic = P["renders"] / "picture.mp4"
    mix = P["renders"] / "audio/mix.wav"
    if only in (None, "picture"):
        pic = build_picture(proj, R, P, crf=18 if a.preview else 14)
    if only in (None, "audio"):
        mix = build_audio(proj, R, P, tl)
    if only == "gfx" or only is None:
        cmd_gfx(a)
    if only not in (None, "final"):
        return
    gmap = jload(P["renders"] / "gfx/gfx_map.json") if (P["renders"] / "gfx/gfx_map.json").exists() else []
    MW, MH = (CANVAS if a.preview else tl.get("master", [3840, 2160]))
    chunk = int(round(60 * F))
    cdir = P["renders"] / ("chunks_preview" if a.preview else "chunks")
    cdir.mkdir(exist_ok=True)
    crf = "20" if a.preview else str(tl.get("crf", 16))
    files = []
    for c0 in range(0, total, chunk):
        c1 = min(total, c0 + chunk)
        ov = [g for g in gmap if g["r0"] < c1 and g["r1"] > c0]
        extra = [str((proj / tl["ass"]).stat().st_mtime) if tl.get("ass") else "", tl.get("watermark")]
        out = cdir / f"c{c0:07d}_{h([c0, c1, ov, MW, crf, str(pic.stat().st_mtime), extra])}.mp4"
        files.append(out)
        if out.exists():
            continue
        ins = ["-ss", f"{float(c0 / F):.6f}", "-i", str(pic)]
        g_ = f"[0:v]scale={MW}:{MH}:flags=lanczos,setsar=1[b0]"
        last = "b0"
        for k, g in enumerate(ov, start=1):
            skip = max(0, c0 - g["r0"])
            ins += ["-ss", f"{float(skip / F):.6f}", "-i", g["file"]]
            delay = float(max(0, g["r0"] - c0) / F)
            sc = f",scale={MW}:{MH}" if a.preview else ""
            g_ += f";[{k}:v]setpts=PTS-STARTPTS+{delay:.6f}/TB{sc}[g{k}];[{last}][g{k}]overlay=eof_action=pass:repeatlast=0:format=auto[b{k}]"
            last = f"b{k}"
        wmj = P["renders"] / "gfx/watermark.json"
        if wmj.exists():
            w = jload(wmj)
            ins += ["-loop", "1", "-framerate", str(F), "-i", w["file"]]
            k = len(ov) + 1
            hide = "+".join(f"between(t+{float(c0 / F):.4f},{a0},{a1})" for a0, a1 in w.get("hide", [])) or "0"
            sc = f",scale={MW}:{MH}" if a.preview else ""
            g_ += f";[{k}:v]format=rgba{sc}[wm];[{last}][wm]overlay=0:0:shortest=0:eof_action=repeat:enable='not({hide})'[bw]"
            last = "bw"
        if tl.get("ass"):
            sub_dir = subs_dir(proj, tl, P)
            g_ += (f";[{last}]setpts=PTS+{float(c0 / F):.6f}/TB,subtitles=filename='{sub_dir}/subs.ass':fontsdir='{sub_dir}/fonts'"
                   f"{':original_size=1920x1080' if not a.preview else ''},setpts=PTS-STARTPTS[bs]")
            last = "bs"
        g_ += f";[{last}]format=yuv420p[v]"
        ff(*ins, "-filter_complex", g_, "-map", "[v]", "-frames:v", str(c1 - c0), "-r", str(F), "-c:v", "libx264", "-preset",
           "veryfast" if a.preview else "medium", "-crf", crf, "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", str(int(round(2 * F))),
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", tscale(F), "-an", out)
        log(f"chunk {c0}-{c1} done ({len(ov)} gfx)")
    lst = cdir / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    slug = jload(proj / "project.json")["slug"] if (proj / "project.json").exists() else proj.name
    P["export"].mkdir(exist_ok=True)
    tag = "preview_1080p" if a.preview else f"master_{MH}p"
    final = P["export"] / f"{slug}_{tag}.mp4"
    ff("-f", "concat", "-safe", "0", "-i", lst, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
       "-ar", "48000", "-shortest", "-movflags", "+faststart", final)
    if not a.preview and tl.get("also_1080", True):
        ff("-i", final, "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart",
           P["export"] / f"{slug}_master_1080p.mp4")
    log("DONE", final)


# ---------------------------------------------------------------- QA
def cmd_qa(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    f = Path(a.file) if a.file else sorted(P["export"].glob("*_master_2160p.mp4")) or sorted(P["export"].glob("*_preview_1080p.mp4"))
    f = f if isinstance(f, Path) else (f[-1] if f else None)
    if not f:
        raise SystemExit("nothing to QA in 07_export")
    tl = jload(P["timeline"])
    R = resolve(proj, tl)
    F = R["F"]
    rep, fails = [], []
    info = probe(f)
    exp = float(R["total"] / F)
    rep.append(f"file: {f.name}  {info.get('w')}x{info.get('h')} @ {info.get('fps')}  dur {info['duration']:.3f}s (timeline {exp:.3f}s)")
    if abs(info["duration"] - exp) > 2 / float(F):
        fails.append(f"duration mismatch {info['duration']:.3f} vs {exp:.3f}")
    # black / white / freeze on picture
    st = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-an", "-vf",
              "scale=320:-2,blackdetect=d=0.02:pix_th=0.06,freezedetect=n=0.001:d=2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
              "-f", "null", "-"], quiet=True, check=False)
    allowed_black = [(g["r0"] / F, g["r1"] / F) for g in R["gfx"] if g.get("allow_black")] + \
                    [(it["r0"] / F, it["r1"] / F) for it in R["items"] if it["kind"] == "gap"]
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", st.stderr):
        s, e = float(m.group(1)), float(m.group(2))
        if not any(a0 - 0.05 <= s and e <= a1 + 0.05 for a0, a1 in allowed_black):
            fails.append(f"BLACK {s:.3f}-{e:.3f}s")
    for m in re.finditer(r"freeze_start: ([\d.]+)", st.stderr):
        rep.append(f"note: freeze >2s at {float(m.group(1)):.2f}s (ok if a still/graphic)")
    t, white = None, []
    for line in (st.stdout or "").splitlines():
        mm = re.search(r"pts_time:([\d.]+)", line)
        if mm:
            t = float(mm.group(1))
        mm = re.search(r"YAVG=([\d.]+)", line)
        if mm and float(mm.group(1)) > 225:
            white.append(t)
    if white:
        fails.append(f"WHITE frames at {[round(x, 2) for x in white[:20]]}")
    # loudness
    L = run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], quiet=True, check=False).stderr
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", L).group(1))
    LRA = float(re.search(r"LRA:\s+([\d.]+) LU", L).group(1))
    TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", L)[-1])
    rep.append(f"loudness I={I} LUFS  LRA={LRA}  TP={TP} dBTP")
    tgt = tl.get("loudness", -14.0)
    if abs(I - tgt) > 1.0:
        fails.append(f"loudness {I} off target {tgt}")
    if TP > -0.9:
        fails.append(f"true peak {TP} > -1")
    # cut strips: each picture piece boundary, frames -2..+2
    qdir = P["renders"] / "qa"
    if qdir.exists():
        shutil.rmtree(qdir)
    qdir.mkdir(parents=True)
    pieces = picture_pieces(R)
    cuts = [pc["f0"] for pc in pieces[1:]]
    sheets = []
    for k, c in enumerate(cuts):
        out = qdir / f"cut_{k:03d}.jpg"
        t0 = max(0, (c - 2) / F)
        ff("-ss", f"{float(t0):.6f}", "-i", f, "-frames:v", "1", "-vf",
           f"scale=320:-2,drawtext=fontfile={FONT}:text='cut {k} @ {float(c / F):.2f}s':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=5x1:padding=2", out)
        sheets.append(out)
    for g in R["gfx"]:
        mid = (g["r0"] + g["r1"]) / 2 / F
        ff("-ss", f"{float(mid):.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=960:-2", qdir / f"gfx_{g['idx']:03d}_{g['component']}.jpg")
    # group cut strips 8 per sheet for quick review
    for i in range(0, len(sheets), 8):
        grp = sheets[i:i + 8]
        ins = sum([["-i", str(s)] for s in grp], [])
        ff(*ins, "-filter_complex", "".join(f"[{j}]" for j in range(len(grp))) + f"vstack=inputs={len(grp)}" if len(grp) > 1 else "null",
           qdir / f"cuts_sheet_{i // 8:02d}.jpg")
    if a.transcribe:
        wav = qdir / "final.wav"
        ff("-i", f, "-vn", "-ac", "1", "-ar", "16000", wav)
        transcribe(wav, qdir, "hi")
        rep.append("re-transcribed final audio -> 06_renders/qa/final.hi.json (diff against the paper edit)")
    rep.append(f"cuts checked: {len(cuts)} strips, gfx stills: {len(R['gfx'])}  -> {qdir}")
    rep += [f"FAIL: {x}" for x in fails] or ["PASS: no black/white glitches, loudness and duration in spec"]
    (qdir / "QA_REPORT.txt").write_text("\n".join(rep))
    print("\n".join(rep))
    if fails:
        sys.exit(2)


# ---------------------------------------------------------------- subtitles
def cmd_subs_chunks(a):
    """Split each clip's words into caption phrases (<=5 words, <=2.2 s, break on pauses) -> 02_research/chunks.tsv"""
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    rows = []
    for wf in sorted(P["research"].glob("*.words.json")):
        key = wf.name.split(".")[0]
        ws = jload(wf)
        cur = []
        def flush():
            if cur:
                rows.append(f"{key}:{len(rows):04d}\t{cur[0]['s']:.2f}\t{cur[-1]['e']:.2f}\t{' '.join(w['w'] for w in cur)}")
        for i, w in enumerate(ws):
            if cur and (len(cur) >= a.max_words or w["e"] - cur[0]["s"] > 2.2 or w["s"] - cur[-1]["e"] > 0.35):
                flush(); cur = []
            cur.append(w)
        flush()
    out = P["research"] / "chunks.tsv"
    out.write_text("\n".join(rows), encoding="utf-8")
    log(f"{len(rows)} chunks -> {out}  (write romanized text per id in 05_edit/captions.tsv: id<TAB>text, *key* = highlight)")


def ass_time(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def cmd_subs(a):
    """05_edit/captions.tsv (id<TAB>romanized text) + chunks.tsv -> timeline-mapped 05_edit/subs.ass + 07_export/<slug>.srt"""
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    tl = jload(P["timeline"])
    R = resolve(proj, tl)
    F = R["F"]
    chunks = {}
    for line in (P["research"] / "chunks.tsv").read_text(encoding="utf-8").splitlines():
        cid, s0, s1, _ = line.split("\t", 3)
        chunks[cid] = (cid.split(":")[0], float(s0), float(s1))
    caps = []
    for line in (P["edit"] / "captions.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#") or "\t" not in line:
            continue
        cid, text = line.split("\t", 1)
        if cid in chunks and text.strip() and text.strip() != "-":
            caps.append((*chunks[cid], text.strip()))
    # clip key -> timeline source alias
    alias = {}
    for k, v in tl["sources"].items():
        alias[Path(v).stem] = k
    full = [(g["r0"] / F, g["r1"] / F) for g in R["gfx"] if g["component"] in FULLSCREEN or g.get("props", {}).get("full") or g.get("no_caps")]
    full += [(b["r0"] / F, b["r1"] / F) for b in R["broll"] if b.get("no_caps")]
    ev = []
    for clip, s0, s1, text in caps:
        src = alias.get(clip, clip)
        for it in R["items"]:
            if it["kind"] != "aroll" or it["src"] != src:
                continue
            i0, i1 = float(it["in"]), float(it["out"])
            a0, a1 = max(s0, i0), min(s1, i1)
            if a1 - a0 < 0.25:
                continue
            t0 = float(it["r0"] / F) + (a0 - i0)
            t1 = float(it["r0"] / F) + (a1 - i0)
            if tl.get("subs_style", {}).get("hide_under_full", True) and any(f0 - 0.05 < (t0 + t1) / 2 < f1 + 0.05 for f0, f1 in full):
                continue
            ev.append([t0, t1, text])
    ev.sort()
    for i in range(len(ev) - 1):  # no overlaps, no flicker gaps < 0.15 s
        if ev[i + 1][0] - ev[i][1] < 0.15:
            ev[i][1] = ev[i + 1][0]
    st = tl.get("subs_style", {})
    font, size, key_size = st.get("font", "Oswald"), st.get("size", 60), st.get("key_size", 74)
    col = st.get("color", "&H00EAF1F4"); kcol = st.get("key_color", "&H004AB0E8"); mv = st.get("margin_v", 70)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{size},{col},{col},{st.get("outline_color", "&H00100E0E")},{st.get("back_color", "&H8C000000")},{st.get("bold", 0)},0,0,0,100,100,1,0,{st.get("border_style", 1)},{st.get("outline", 2.4)},{st.get("shadow", 2.2)},2,240,240,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines, srt = [], []
    for n, (t0, t1, text) in enumerate(ev, 1):
        assline = re.sub(r"\*([^*]+)\*", lambda m: "{\\fs%d\\c%s&}%s{\\r}" % (key_size, kcol.rstrip("&"), m.group(1)), text)
        lines.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{{\\fad(60,60)}}{assline}")
        clean = text.replace("*", "")
        fmt = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t * 1000)) % 1000:03d}"
        srt += [str(n), f"{fmt(t0)} --> {fmt(t1)}", clean, ""]
    (P["edit"] / "subs.ass").write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    slug = jload(proj / "project.json")["slug"] if (proj / "project.json").exists() else proj.name
    P["export"].mkdir(exist_ok=True)
    (P["export"] / f"{slug}.hi-Latn.srt").write_text("\n".join(srt), encoding="utf-8")
    log(f"subs: {len(ev)} events -> 05_edit/subs.ass + 07_export/{slug}.hi-Latn.srt")


def cmd_stills(a):
    proj = Path(a.project).expanduser().resolve()
    P = project_paths(proj)
    f = Path(a.file) if a.file else P["renders"] / "picture.mp4"
    out = P["renders"] / "frames"
    out.mkdir(parents=True, exist_ok=True)
    for t in a.at.split(","):
        ff("-ss", t, "-i", f, "-frames:v", "1", "-vf", "scale=960:-2", out / f"t{float(t):08.2f}.jpg")
    print(out)


# ---------------------------------------------------------------- paper edit (silence cut + framing alternation)
def cmd_paper(a):
    """Silence-cut A-roll in the given clip order. Cuts only pauses > --min-pause, keeps --pre/--post air around words
    (never cuts inside a word), alternates framing at every cut so jump cuts read as intentional.
    --drop 05:12.3-13.1 removes a source range (retakes/flubs). Writes 05_edit/aroll.json + 05_edit/paper.txt."""
    proj = Path(a.project).expanduser().resolve(); P = project_paths(proj)
    drops = {}
    for d in (a.drop or []):
        k, r = d.split(":"); t0, t1 = map(float, r.split("-")); drops.setdefault(k, []).append((t0, t1))
    zooms = [float(z) for z in a.zooms.split(",")]
    items, lines, zi, t_out = [], [], 0, 0.0
    for k in a.order.split(","):
        words = jload(P["research"] / f"{k}.words.json")
        words = [w for w in words if not any(w["s"] >= d0 - 0.02 and w["e"] <= d1 + 0.02 for d0, d1 in drops.get(k, []))]
        dur = float(probe(P["raw"] / f"{k}.mp4")["duration"])
        import numpy as _np
        pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(P["raw"] / f"{k}.mp4"), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
        env = _np.frombuffer(pcm, dtype=_np.int16).astype(_np.float32) / 32768
        env = env[: len(env) // 160 * 160].reshape(-1, 160)
        env = 20 * _np.log10(_np.sqrt((env ** 2).mean(1)) + 1e-9)  # dBFS per 20 ms

        def silent(t0, t1):  # a gap is cut only if it really is silence (whisper misses words)
            i0, i1 = int((t0 + 0.04) * 50), int((t1 - 0.04) * 50)
            return i1 <= i0 or float(_np.percentile(env[i0:i1], 90)) < -38
        runs, cur = [], [words[0]]
        for w0, w1 in zip(words, words[1:]):
            dropped_between = any(w0["e"] <= d0 and d1 <= w1["s"] + 0.02 for d0, d1 in drops.get(k, []))
            if (w1["s"] - w0["e"] > a.min_pause and silent(w0["e"], w1["s"])) or dropped_between:
                runs.append(cur); cur = []
            cur.append(w1)
        runs.append(cur)
        for ri, r in enumerate(runs):
            i0 = max(0.0, r[0]["s"] - a.pre); i1 = min(dur, r[-1]["e"] + (a.tail if ri == len(runs) - 1 else a.post))
            # reframe inside long takes: split at the widest word gap near every --reframe seconds (same take, seamless)
            cuts, last = [i0], i0
            if a.reframe > 0:
                gaps = [((w0["e"] + w1["s"]) / 2, w1["s"] - w0["e"], j + 1) for j, (w0, w1) in enumerate(zip(r, r[1:]))]
                while True:
                    cand = [g for g in gaps if last + a.reframe * 0.7 <= g[0] <= last + a.reframe * 1.4 and g[0] < i1 - 2.5]
                    if not cand:
                        break
                    best = max(cand, key=lambda g: (g[1] >= 0.08, g[1], -abs(g[0] - last - a.reframe)))
                    cuts.append(best[0]); last = best[0]
            cuts.append(i1)
            for c0, c1 in zip(cuts, cuts[1:]):
                z = zooms[zi % len(zooms)]; zi += 1
                it = {"src": f"c{k}", "in": round(c0, 3), "out": round(c1, 3), "zoom": z}
                if z != 1.0:
                    it.update({"cx": a.cx, "cy": a.cy})
                items.append(it)
                lines.append(f"{t_out:7.2f}  c{k} {c0:7.2f}-{c1:7.2f} z{z:<4} " + " ".join(w["w"] for w in r if c0 - 0.01 <= w["s"] < c1))
                t_out += c1 - c0
        lines.append(f"{'':7}  ---- end of clip {k}")
    jsave(P["edit"] / "aroll.json", items)
    (P["edit"] / "paper.txt").write_text("\n".join(lines), encoding="utf-8")
    log(f"paper: {len(items)} pieces, {t_out:.1f}s -> 05_edit/aroll.json, 05_edit/paper.txt")


def cmd_levels(a):
    """Music-vs-voice gap per section of the last build (06_renders/audio). Writes 05_edit/music_trim.json: per-clip dB correction so every
    section's bed sits the same distance under the voice (house target --gap dB). make_timeline reads it; then `lf build --only audio` + `--only final`."""
    import numpy as np
    proj = Path(a.project).expanduser().resolve(); P = project_paths(proj)
    tl = jload(P["edit"] / "timeline.json")

    def env(f):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(b, np.int16).astype(np.float32) / 32768
        n = len(x) // 800 * 800
        return 10 * np.log10((x[:n].reshape(-1, 800) ** 2).mean(1) + 1e-12)  # power dB per 0.1 s
    m, v = env(P["renders"] / "audio/music.wav"), env(P["renders"] / "audio/voice.wav")
    spans, o = {}, 0.0
    for it in tl["aroll"]:
        if "src" not in it:
            continue
        k = it["src"][1:]; d = it["out"] - it["in"]; s = spans.setdefault(k, [o, o]); s[1] = o + d; o += d
    trim_p = P["edit"] / "music_trim.json"
    trim = jload(trim_p) if trim_p.exists() and not a.reset else {}
    for k, (s0, s1) in spans.items():
        i0, i1 = int(s0 * 10), int(s1 * 10)
        talk = v[i0:i1] > -40  # only where he speaks
        if talk.sum() < 20:
            continue
        gap = 10 * np.log10(np.mean(10 ** (v[i0:i1][talk] / 10))) - 10 * np.log10(np.mean(10 ** (m[i0:i1][talk] / 10)))
        corr = round(float(np.clip(gap - a.gap, -8, 8)), 1)
        trim[k] = round(trim.get(k, 0) + corr, 1)
        print(f"c{k} {s0:6.1f}-{s1:6.1f}s  music {gap:4.1f} dB under voice  -> trim {trim[k]:+.1f}")
    first = v[:100] > -40
    if first.sum():
        g0 = 10 * np.log10(np.mean(10 ** (v[:100][first] / 10))) - 10 * np.log10(np.mean(10 ** (m[:100][first] / 10)))
        print(f"first 10 s: music {g0:.1f} dB under voice (house target {a.gap})")
    if a.dry:
        return
    jsave(trim_p, trim); log(f"levels -> {trim_p.name}; rerun make_timeline.py, then lf build --only audio && lf build --only final")


def cmd_clips(a):
    """Cut short review clips from the master + a playable page (05_edit/preview/index.html) to publish as an artifact.
    --at name:start:dur ... (seconds on the master)."""
    proj = Path(a.project).expanduser().resolve(); P = project_paths(proj)
    src = Path(a.file) if a.file else next(P["export"].glob("*_master_1080p.mp4"))
    out = P["edit"] / "preview"; (out / "clips").mkdir(parents=True, exist_ok=True)
    rows = []
    for spec in a.at:
        name, st, du = spec.rsplit(":", 2)
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", st, "-i", src, "-t", du, "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", "27",
             "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out / "clips" / f"{slug}.mp4"], quiet=True)
        rows.append((slug, name, float(st)))
    cards = "".join(f'<section><video controls preload="metadata" playsinline src="clips/{s}.mp4"></video><h2>{html.escape(n)}</h2>'
                    f'<small>at {int(t // 60)}:{int(t % 60):02d}</small></section>' for s, n, t in rows)
    (out / "index.html").write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{html.escape(a.title)}</title>
<style>:root{{color-scheme:light dark;--bg:light-dark(#f4f1ea,#0e0f12);--ink:light-dark(#141414,#f4f1ea)}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui}}
main{{max-width:1240px;margin:auto;padding:24px 16px}}h1{{font:700 34px/1.1 system-ui;margin:0 0 18px}}div{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr));gap:20px}}
video{{width:100%;aspect-ratio:16/9;background:#000;border-radius:8px}}h2{{font-size:18px;margin:8px 0 0}}small{{opacity:.7}}</style></head>
<body><main><h1>{html.escape(a.title)}</h1><div>{cards}</div></main></body></html>""", encoding="utf-8")
    log(f"clips: {len(rows)} -> {out} (publish index.html + clips/ with publish_files)")


def cmd_progress(a):
    """Live progress page for the user: http://127.0.0.1:8765 (open it in the built-in browser). Background-safe; re-run to restart."""
    proj = Path(a.project).expanduser().resolve()
    sh = Path(__file__).with_name("progress.sh")
    subprocess.Popen(["/bin/zsh", str(sh), str(proj)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    log("progress page: http://127.0.0.1:8765  (preview_start url=that in the built-in browser)")


def cmd_prune(a):
    """Free disk after an approved render, keeping everything needed to re-edit fast: deletes only big media (mp4/mov/wav) in
    06_renders that the CURRENT build does not use (old pieces/chunks/graphics, _old_gfx, chunks_preview, preview exports).
    Never touches 01_raw, 03_assets, 04_audio, 05_edit, docs, images, the current master. Dry run unless --yes."""
    proj = Path(a.project).expanduser().resolve(); P = project_paths(proj); R_ = P["renders"]
    keep = set()
    for lst in (R_ / "pieces.txt", R_ / "chunks/list.txt"):
        if lst.exists():
            keep |= {l.split("'")[1] for l in lst.read_text().splitlines() if "'" in l}
    man = R_ / "gfx/manifest.txt"
    if not man.exists():
        raise SystemExit("no gfx/manifest.txt: run `lf build <proj> --only gfx` once (renders nothing new) and retry")
    keep |= set(man.read_text().split())
    keep = {str(Path(k).resolve()) for k in keep}
    media = {".mp4", ".mov", ".wav", ".mp3", ".m4a", ".mkv"}
    drop = []
    for sub in ("pieces", "chunks", "gfx", "_old_gfx", "chunks_preview"):
        d = R_ / sub
        if d.exists():
            drop += [f for f in d.rglob("*") if f.is_file() and f.suffix.lower() in media and str(f.resolve()) not in keep and "watermark" not in f.name]
    drop += [f for f in P["export"].glob("*_preview_*.mp4")]
    total = sum(f.stat().st_size for f in drop)
    for f in sorted(drop)[:5]:
        print("  ", f.relative_to(proj))
    print(f"{len(drop)} files, {total / 1e9:.1f} GB {'moved to Trash' if a.yes else 'would be deleted (dry run; add --yes)'}")
    if a.yes:  # moved to the macOS Trash (recoverable until emptied), not unlinked
        bin_ = Path.home() / ".Trash" / f"lf_prune_{proj.name}_{dt.datetime.now():%Y%m%d_%H%M%S}"
        for f in drop:
            dst = bin_ / f.relative_to(proj); dst.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(f), dst)
        log(f"moved to {bin_} (empty the Trash to free the space)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("new"); p.add_argument("longform_dir"); p.add_argument("slug"); p.add_argument("--doc"); p.add_argument("--raw", nargs="*")
    p = sp.add_parser("ingest"); p.add_argument("project"); p.add_argument("--langs", default="hi,en")
    p = sp.add_parser("trailer"); p.add_argument("project"); p.add_argument("url"); p.add_argument("--name")
    p = sp.add_parser("gfx"); p.add_argument("project"); p.add_argument("--preview", action="store_true")
    p = sp.add_parser("build"); p.add_argument("project"); p.add_argument("--preview", action="store_true"); p.add_argument("--only", choices=["picture", "audio", "gfx", "final"])
    p = sp.add_parser("qa"); p.add_argument("project"); p.add_argument("--file"); p.add_argument("--transcribe", action="store_true")
    p = sp.add_parser("map"); p.add_argument("project"); p.add_argument("--src", required=True); p.add_argument("--t", type=float, required=True)
    p = sp.add_parser("subs-chunks"); p.add_argument("project"); p.add_argument("--max-words", type=int, default=5)
    p = sp.add_parser("subs"); p.add_argument("project")
    p = sp.add_parser("paper"); p.add_argument("project"); p.add_argument("--order", required=True); p.add_argument("--drop", nargs="*")
    p.add_argument("--min-pause", type=float, default=0.45); p.add_argument("--pre", type=float, default=0.08); p.add_argument("--post", type=float, default=0.12)
    p.add_argument("--tail", type=float, default=0.35); p.add_argument("--zooms", default="1.0,1.12"); p.add_argument("--cx", type=float, default=0.5); p.add_argument("--cy", type=float, default=0.26)
    p.add_argument("--reframe", type=float, default=7.0)
    p = sp.add_parser("stills"); p.add_argument("project"); p.add_argument("--at", required=True); p.add_argument("--file")
    p = sp.add_parser("levels"); p.add_argument("project"); p.add_argument("--gap", type=float, default=24.0); p.add_argument("--reset", action="store_true"); p.add_argument("--dry", action="store_true")
    p = sp.add_parser("clips"); p.add_argument("project"); p.add_argument("--at", nargs="+", required=True); p.add_argument("--file"); p.add_argument("--title", default="Fixes to review")
    p = sp.add_parser("progress"); p.add_argument("project")
    p = sp.add_parser("prune"); p.add_argument("project"); p.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    {"new": cmd_new, "ingest": cmd_ingest, "trailer": cmd_trailer, "gfx": cmd_gfx, "build": cmd_build, "qa": cmd_qa, "map": cmd_map, "stills": cmd_stills, "subs-chunks": cmd_subs_chunks, "subs": cmd_subs, "paper": cmd_paper, "levels": cmd_levels, "clips": cmd_clips, "progress": cmd_progress, "prune": cmd_prune}[a.cmd](a)


if __name__ == "__main__":
    main()
