# 50/50 meme inserts (client round 1): meme panel LEFT, his live face RIGHT, lip-sync kept (face comes from the raw clip at the
# same source time, with the same zoom/push the A-roll has there). Motion: panel slides in from the left (ease-out cubic,
# 0.45 s) while the face glides right; slow 1.0 -> 1.05 push on the meme; soft shadow + thin light edge; eased slide out.
# Chained memes (back-to-back) skip the slide between them. Reads MEME_PLAN.json + timeline.json written by make_timeline.py.
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

P = Path(__file__).resolve().parents[1]
tl = json.loads((P / "05_edit/timeline.json").read_text())
plan = json.loads((P / "05_edit/MEME_PLAN.json").read_text())
W, H, FPS = 1920, 1080, 30000 / 1001
OUT = P / "03_assets/graphics"


def ss(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def out_cubic(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def in_cubic(x): x = min(max(x, 0.0), 1.0); return x ** 3


def piece_at(src, t):
    for a in tl["aroll"]:
        if a.get("src") == src and a["in"] - 1e-6 <= t < a["out"]:
            return a
    sys.exit(f"no piece {src} {t}")


from PIL import ImageFilter, ImageEnhance
BG = {}


def cover(img, w, h, s=1.0):
    """whole meme visible (captions never cropped): fit to height, gentle 0.95 -> 1.0 push, blurred dimmed copy fills the sides"""
    key = id(img)
    if key not in BG:
        iw, ih = img.size; k = max(w / iw, h / ih)
        b = img.convert("RGB").resize((round(iw * k), round(ih * k)), Image.LANCZOS)
        b = b.crop(((b.width - w) // 2, (b.height - h) // 2, (b.width - w) // 2 + w, (b.height - h) // 2 + h)).filter(ImageFilter.GaussianBlur(28))
        BG[key] = ImageEnhance.Brightness(b).enhance(0.45)
    bg = BG[key].copy()
    iw, ih = img.size; k = min(w / iw, h / ih) * (0.95 + (s - 1.0))
    r = img.convert("RGB").resize((round(iw * k), round(ih * k)), Image.LANCZOS)
    bg.paste(r, ((w - r.width) // 2, (h - r.height) // 2))
    return np.asarray(bg, np.float32)


for m in plan:
    name, src, t0, dur = m["name"], m["src"], m["t"], m["dur"]
    pc = piece_at(src, t0)
    n = round(dur * FPS)
    raw = P / tl["sources"][src]
    fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(raw), "-frames:v", str(n), "-vf",
                         f"fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    faces = np.frombuffer(fr, np.uint8).reshape(-1, H, W, 3)
    meme = Image.open(P / f"03_assets/memes/{name}.png")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", str(OUT / f"m_{name}.mp4")], stdin=subprocess.PIPE)
    z0, z1, ramp = (pc["push"] if pc.get("push") else [pc.get("zoom", 1.0)] * 2 + [1.0])
    cy = pc.get("cy", 0.26)
    shadow = np.linspace(0.55, 0, 48, dtype=np.float32)[None, :, None]
    for f in range(len(faces)):
        t = f / FPS
        p = (1.0 if m.get("chain_in") else out_cubic(t / 0.45)) * (1.0 if m.get("chain_out") else 1 - in_cubic((t - (dur - 0.4)) / 0.4))
        # face with the A-roll's own zoom at this moment
        loc = t0 - pc["in"] + t
        z = z0 + (z1 - z0) * ss(loc / max(ramp, 1e-3))
        img = Image.fromarray(faces[f])
        if z > 1.0005:
            cw, ch = W / z, H / z; x = (W - cw) * 0.5; y = (H - ch) * cy
            img = img.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch))
        face = np.asarray(img, np.float32)
        dx = int(round(480 * p))
        frame = np.zeros_like(face)
        frame[:, dx:] = face[:, :W - dx] if dx else face
        px = int(round(-960 + 960 * p))  # panel left edge
        if px > -960:
            panel = cover(meme, 960, H, 1.0 + 0.05 * ss(t / dur))
            x0, x1 = max(px, 0), px + 960
            frame[:, x0:x1] = panel[:, x0 - px:]
            e = min(x1 + 48, W)
            frame[:, x1:e] *= 1 - shadow[:, :e - x1]
            frame[:, max(x1 - 3, 0):x1] = frame[:, max(x1 - 3, 0):x1] * 0.2 + 255 * 0.8
        enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print("wrote", name, n, "frames, zoom", z0, "->", z1)
