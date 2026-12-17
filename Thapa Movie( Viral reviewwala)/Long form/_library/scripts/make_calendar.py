# Full-screen "release year" calendar (brief: "calendar animation showing 2028", "show 2027, then 2028, big ? over 2028").
# Look: warm near-black set, a tear-off desk calendar page (paper, gold binding rings), years flip over with a page-turn
# (squash + motion blur + shadow), a big gold "?" drops in with overshoot, optional red rubber stamp. Slow 3% push, film grain.
import json, subprocess, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P = Path(__file__).resolve().parents[1]
F = P / "03_assets/gfx_public/fonts"
W, H, FPS = 1920, 1080, 30000 / 1001
GOLD, PAPER, INK, BG, RED = (242, 185, 31), (246, 241, 231), (24, 22, 18), (18, 17, 16), (214, 48, 39)


def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x, s=1.9): x = min(max(x, 0), 1); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def font(n, s): return ImageFont.truetype(str(F / n), s)


ANTON, OSW = "Anton-Regular.ttf", "Oswald-Medium.ttf"
GRAIN = [np.random.default_rng(i).normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32) for i in range(6)]


def page(year, kicker):
    pw, ph = 620, 720
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, pw, ph), 28, fill=PAPER + (255,))
    d.rounded_rectangle((0, 0, pw, 170), 28, fill=GOLD + (255,)); d.rectangle((0, 120, pw, 170), fill=GOLD + (255,))
    f = font(OSW, 54); tw = d.textlength(kicker, font=f); d.text(((pw - tw) / 2, 52), kicker, font=f, fill=INK)
    f = font(ANTON, 300); bb = d.textbbox((0, 0), year, font=f); d.text(((pw - (bb[2] - bb[0])) / 2 - bb[0], 230 - bb[1] + 40), year, font=f, fill=INK)
    for x in (150, pw - 150):  # binding rings
        d.ellipse((x - 22, -22, x + 22, 22), fill=(60, 56, 48, 255)); d.ellipse((x - 12, -12, x + 12, 12), fill=BG + (255,))
    return im


def render(name, dur, years, flip_at, q_at=None, stamp=None, kicker="PANCHAYAT SEASON 6"):
    n = round(dur * FPS)
    pages = [page(y, kicker) for y in years]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", str(P / f"03_assets/graphics/{name}.mp4")], stdin=subprocess.PIPE)
    vign = np.clip(1.15 - np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H) * 0.6)) * 0.55, 0.35, 1)[..., None]
    for f in range(n):
        t = f / FPS
        bg = Image.new("RGB", (W, H), BG); glow = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(glow).ellipse((560, 140, 1360, 940), fill=(70, 52, 18))
        bg = Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)
        k = sum(1 for a in flip_at if t >= a)  # current page index
        cur = pages[min(k, len(pages) - 1)]
        intro = ease_out(t / 0.45)
        ox, oy = (W - cur.width) // 2, int((H - cur.height) // 2 + 30 + (1 - intro) * 120)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((ox + 18, oy + 34, ox + cur.width + 18, oy + cur.height + 34), 28, fill=(0, 0, 0, 150))
        bg.paste(sh.filter(ImageFilter.GaussianBlur(26)), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)))
        bg.paste(cur, (ox, oy), cur)
        # page turn: the previous page lifts away (squash to the top edge + blur) for 0.32 s after each flip
        for i, a in enumerate(flip_at):
            p = (t - a) / 0.32
            if 0 <= p < 1 and i < len(pages):
                old = pages[i]; hgt = max(2, int(old.height * (1 - ease_out(p))))
                o2 = old.resize((old.width, hgt)).filter(ImageFilter.GaussianBlur(6 * p))
                a2 = o2.split()[3].point(lambda v, q=p: int(v * (1 - q * 0.6))); o2.putalpha(a2)
                bg.paste(o2, (ox, oy), o2)
        if q_at is not None and t >= q_at:  # big gold question mark lands on the page corner
            s = back((t - q_at) / 0.42); fq = font(ANTON, max(8, int(420 * s)))
            q = Image.new("RGBA", (500, 600), (0, 0, 0, 0)); dq = ImageDraw.Draw(q)
            dq.text((250, 300), "?", font=fq, fill=GOLD, anchor="mm", stroke_width=10, stroke_fill=INK)
            q = q.rotate(-8 + 8 * min(1, (t - q_at) / 0.42), resample=Image.BICUBIC)
            bg.paste(q, (ox + cur.width - 120, oy - 190), q)
        if stamp and t >= stamp[1]:  # red rubber stamp slams in (1.6 -> 1.0, 5 frames) with a tiny shake
            p = min(1, (t - stamp[1]) / 0.17); s = 1.6 - 0.6 * ease_out(p)
            st = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
            fs = font(ANTON, 120); ds.rounded_rectangle((20, 20, 880, 240), 22, outline=RED + (255,), width=14)
            ds.text((450, 130), stamp[0], font=fs, fill=RED + (255,), anchor="mm")
            st = st.resize((int(900 * s), int(260 * s))).rotate(-9, expand=True, resample=Image.BICUBIC)
            a = st.split()[3].point(lambda v: int(v * 0.92)); st.putalpha(a)
            jit = int(6 * (1 - p)) * (1 if f % 2 else -1)
            bg.paste(st, ((W - st.width) // 2 + jit, (H - st.height) // 2 + 120), st)
        z = 1 + 0.03 * t / dur  # slow push
        if z > 1.001:
            cw, ch = W / z, H / z; bg = bg.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        a = np.asarray(bg, np.float32) * vign
        g = np.repeat(np.repeat(GRAIN[f % 6], 2, 0), 2, 1)
        enc.stdin.write(np.clip(a + g, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); print("wrote", name, n)


if __name__ == "__main__":
    cfg = json.loads((P / "05_edit/CALENDAR_PLAN.json").read_text())
    for c in cfg:
        render(c["name"], c["dur"], c["years"], c["flip_at"], c.get("q_at"), tuple(c["stamp"]) if c.get("stamp") else None)
