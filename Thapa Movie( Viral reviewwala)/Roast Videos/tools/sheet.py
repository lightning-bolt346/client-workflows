#!/usr/bin/env python3
"""Labelled contact sheets of a rendered video.
uv run --no-project -q --with pillow python tools/sheet.py VIDEO OUT_PREFIX STEP_S [START_S END_S] [COLS ROWS] [THUMB_W]
Writes OUT_PREFIX_1.png, _2.png ... (one image per COLS*ROWS frames)."""
import pathlib, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

video, prefix, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
t1 = float(sys.argv[5]) if len(sys.argv) > 5 else None
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 5
rows = int(sys.argv[7]) if len(sys.argv) > 7 else 5
tw = int(sys.argv[8]) if len(sys.argv) > 8 else 384
th = tw * 9 // 16
if t1 is None:
    t1 = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).decode())
font = ImageFont.truetype(str(pathlib.Path.home() / "Library/Fonts/Oswald-Variable.ttf"), 22)
times = []
t = t0
while t < t1:
    times.append(t)
    t += step
tmp = pathlib.Path(tempfile.mkdtemp())
per = cols * rows
for si in range(0, len(times), per):
    chunk = times[si:si + per]
    sheet = Image.new("RGB", (cols * tw, ((len(chunk) + cols - 1) // cols) * th), (20, 20, 20))
    for i, tt in enumerate(chunk):
        png = tmp / f"f{si + i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={tw}:{th}", str(png)], check=True)
        im = Image.open(png).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([tw - 92, 0, tw, 28], fill=(0, 0, 0))
        d.text((tw - 88, 2), f"{tt:6.2f}s", font=font, fill=(255, 220, 0))
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    out = f"{prefix}_{si // per + 1}.png"
    sheet.save(out)
    print(out)
