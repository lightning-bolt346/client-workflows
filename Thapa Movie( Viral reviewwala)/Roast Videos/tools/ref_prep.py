#!/usr/bin/env python3
"""Reference-video prep for roast/comedy edit analysis.

  uv run --no-project -q --with pillow python ref_prep.py <video.mp4> <out_dir> [--fps 2] [--cols 5] [--rows 6] [--tw 320]

Produces in <out_dir>:
  cuts.json            scene-cut timestamps (ffmpeg scene score) + shot-length stats
  sheets/sNNN_<a>-<b>.jpg   contact sheets at --fps (default 2 fps), a timestamp on every tile,
                            red bar on tiles where a hard cut happened in the previous 0.5 s
Frames live in a temp dir that is deleted at the end (only sheets are kept).
"""
import argparse, json, os, re, shutil, subprocess, tempfile, statistics
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--fps", type=float, default=2.0)
ap.add_argument("--cols", type=int, default=5); ap.add_argument("--rows", type=int, default=6)
ap.add_argument("--tw", type=int, default=320)
ap.add_argument("--thr", type=float, default=0.28, help="scene-cut threshold")
a = ap.parse_args()
os.makedirs(os.path.join(a.out, "sheets"), exist_ok=True)

dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video]).decode())

# 1) cuts
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", a.video, "-an", "-vf", f"select='gt(scene,{a.thr})',showinfo", "-f", "null", "-"],
                   capture_output=True, text=True)
cuts = [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
bounds = [0.0] + cuts + [dur]
lens = [b - x for x, b in zip(bounds, bounds[1:]) if b - x > 0.05]
stats = dict(duration=round(dur, 2), cuts=len(cuts), cuts_per_min=round(len(cuts) / dur * 60, 1),
             median_shot_s=round(statistics.median(lens), 2) if lens else None,
             mean_shot_s=round(statistics.mean(lens), 2) if lens else None,
             shots_under_1s=sum(1 for x in lens if x < 1.0), shots_over_5s=sum(1 for x in lens if x > 5.0))
json.dump(dict(stats=stats, cuts=cuts), open(os.path.join(a.out, "cuts.json"), "w"), indent=1)
print(json.dumps(stats))

# 2) frames at fps
tmp = tempfile.mkdtemp(prefix="refframes_")
th = int(round(a.tw * 9 / 16 / 2) * 2)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", a.video, "-an", "-vf", f"fps={a.fps},scale={a.tw}:{th}:flags=area", "-q:v", "4",
                os.path.join(tmp, "f%05d.jpg")], check=True)
frames = sorted(os.listdir(tmp))
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
per = a.cols * a.rows
cutset = sorted(cuts)

def has_cut(t):
    return any(t - 1.0 / a.fps < c <= t + 1e-6 for c in cutset)

def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"

for si in range(0, len(frames), per):
    chunk = frames[si:si + per]
    sheet = Image.new("RGB", (a.cols * a.tw, a.rows * th), (0, 0, 0))
    d = ImageDraw.Draw(sheet)
    for i, fn in enumerate(chunk):
        t = (si + i) / a.fps
        im = Image.open(os.path.join(tmp, fn))
        x, y = (i % a.cols) * a.tw, (i // a.cols) * th
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + 62, y + 18], fill=(0, 0, 0))
        d.text((x + 3, y + 1), mmss(t), fill=(255, 255, 0), font=font)
        if has_cut(t):
            d.rectangle([x, y, x + a.tw - 1, y + 3], fill=(255, 0, 0))
        d.rectangle([x, y, x + a.tw - 1, y + th - 1], outline=(30, 30, 30))
    t0, t1 = si / a.fps, (si + len(chunk)) / a.fps
    sheet.save(os.path.join(a.out, "sheets", f"s{si // per:03d}_{int(t0):04d}-{int(t1):04d}.jpg"), quality=78)
shutil.rmtree(tmp)
print("sheets:", len(os.listdir(os.path.join(a.out, "sheets"))))
