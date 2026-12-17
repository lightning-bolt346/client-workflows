"""Labelled frame strips from a film slice, for picking shots.

usage: uv run --no-project -q --with pillow python strip.py SLICE.mp4 SLICE_OFFSET_S OUT.png FPS DUR START_S [START_S ...]

SLICE_OFFSET_S = film time (seconds) at which the slice starts (13:30 -> 810).
START_S        = film time (seconds) of each row. One row per START_S, FPS frames per second for DUR seconds.
Labels show film time as m:ss.s so shot times can be copied straight into the cut script.
"""
import subprocess, sys, tempfile, pathlib
from PIL import Image, ImageDraw, ImageFont

slice_f, off, out, fps, dur = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
starts = [float(s) for s in sys.argv[6:]]
TW, TH = 240, 135
font = ImageFont.truetype(str(pathlib.Path.home() / "Library/Fonts/Oswald-Variable.ttf"), 15)
ncol = int(round(fps * dur))
sheet = Image.new("RGB", (TW * ncol, TH * len(starts)), "black")
for r, st in enumerate(starts):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{st - off:.3f}", "-t", f"{dur:.3f}", "-i", slice_f,
                        "-an", "-vf", f"fps={fps},scale={TW}:{TH}", f"{td}/f_%03d.png"], check=True)
        files = sorted(pathlib.Path(td).glob("f_*.png"))[:ncol]
        for c, fp in enumerate(files):
            im = Image.open(fp).convert("RGB")
            d = ImageDraw.Draw(im)
            t = st + c / fps
            d.rectangle([0, 0, 62, 19], fill=(0, 0, 0))
            d.text((3, 1), f"{int(t // 60)}:{t % 60:04.1f}", fill=(255, 235, 0), font=font)
            sheet.paste(im, (c * TW, r * TH))
sheet.save(out)
print("saved", out, sheet.size)
