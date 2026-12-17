"""Original flat graphics for the Kabir Singh roast cut (PNG sequences, RGBA).

Style follows reference_notes/00_ROAST_EDIT_PLAYBOOK.md section 4: flat colours (red, yellow, white),
heavy condensed sans (Anton), no gradients or drop shadows, nothing animated longer than it takes to read.
Everything here is drawn from scratch: no logos, no third-party artwork.

Each generator returns (frames, (x, y)): a list of RGBA PIL images and where to overlay them on the 1920x1080 frame.
"""
import math, pathlib, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30000 / 1001
W, H = 1920, 1080
FONTS = pathlib.Path.home() / "Library/Fonts"
RED, YEL, BLK, WHT, GRY, GOLD, GOLD2 = (234, 15, 20), (247, 211, 76), (16, 16, 16), (244, 241, 234), (26, 27, 30), (232, 176, 74), (255, 214, 120)


def anton(sz):
    return ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), sz)


def clamp(x):
    return max(0.0, min(1.0, x))


def out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def in_cubic(x):
    x = clamp(x)
    return x ** 3


def out_back(x, s=1.70158):
    x = clamp(x)
    c = s + 1
    return 1 + c * (x - 1) ** 3 + s * (x - 1) ** 2


def out_bounce(x):
    x = clamp(x)
    n1, d1 = 7.5625, 2.75
    if x < 1 / d1:
        return n1 * x * x
    if x < 2 / d1:
        x -= 1.5 / d1
        return n1 * x * x + 0.75
    if x < 2.5 / d1:
        x -= 2.25 / d1
        return n1 * x * x + 0.9375
    x -= 2.625 / d1
    return n1 * x * x + 0.984375


def nframes(dur):
    return max(1, int(round(dur * FPS)))


def text_w(font, s):
    l, t, r, b = font.getbbox(s)
    return r - l


def paste_clip(dst, src, x, y):
    """alpha_composite src onto dst at (x, y), clipping whatever falls outside dst (x, y may be negative)."""
    x, y = int(x), int(y)
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return dst
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))
    return dst


# ---------------------------------------------------------------- chips
def tag_chip(text="KABIR SINGH  ·  ROAST", dur=2.4):
    f = anton(36)
    cw = text_w(f, text) + 70
    ch = 64
    n = nframes(dur)
    frames = []
    for i in range(n):
        t = i / FPS
        a = out_cubic(t / 0.22)
        b = in_cubic((t - (dur - 0.22)) / 0.22)
        dx = int(-(cw + 10) * ((1 - a) + b))
        im = Image.new("RGBA", (cw + 20, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([dx, 0, dx + cw, ch], fill=YEL)
        d.rectangle([dx, 0, dx + 12, ch], fill=RED)
        d.text((dx + 34, ch // 2 + 1), text, font=f, fill=BLK, anchor="lm")
        frames.append(im)
    return frames, (0, 60)


def name_chip(text, dur):
    f = anton(44)
    cw = text_w(f, text) + 64
    ch = 74
    n = nframes(dur)
    frames = []
    for i in range(n):
        t = i / FPS
        s = out_back(t / 0.14) if t < dur - 0.1 else 1.0
        s = max(0.01, s)
        im = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w2, h2 = cw * s, ch * s
        cx, cy = 20 + cw / 2, 20 + ch / 2
        d.rectangle([cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2], fill=RED)
        if s > 0.6:
            d.text((cx, cy + 2), text, font=f, fill=WHT, anchor="mm")
        frames.append(im)
    return frames, (60, 60)


def beep_chip(dur=0.55):
    f = anton(88)
    n = nframes(dur)
    frames = []
    rnd = random.Random(3)
    for i in range(n):
        im = Image.new("RGBA", (420, 150), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        jx, jy = rnd.randint(-4, 4), rnd.randint(-3, 3)
        d.rounded_rectangle([20 + jx, 20 + jy, 400 + jx, 130 + jy], 16, fill=BLK)
        d.text((210 + jx, 76 + jy), "BEEP", font=f, fill=RED, anchor="mm")
        frames.append(im)
    return frames, (750, 700)


# ---------------------------------------------------------------- resignation letter
def letter_card(dur=2.4, stamp_at=1.05):
    cw, chh = 470, 610
    fh, fb = anton(40), anton(30)
    lines = [("RESIGNATION LETTER", fh, 0), ("To: Kabir Singh", fb, 0.35), ("Sir,", fb, 0.55), ("I quit.", fb, 0.7),
             ("I cannot take", fb, 0.85), ("one more morning.", fb, 0.95), ("- Your Liver", fb, 1.0)]
    n = nframes(dur)
    frames = []
    rnd = random.Random(11)
    for i in range(n):
        t = i / FPS
        paper = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        d = ImageDraw.Draw(paper)
        d.rectangle([0, 0, cw, chh], fill=WHT)
        d.rectangle([0, 0, cw, 14], fill=RED)
        y = 44
        for k, (txt, fnt, when) in enumerate(lines):
            tt = 0.28 + when * 0.5
            if t < tt:
                break
            frac = clamp((t - tt) / 0.25)
            shown = txt[: max(1, int(len(txt) * frac))]
            d.text((34, y), shown, font=fnt, fill=BLK if k else RED)
            y += 74 if k == 0 else 58
        for ky in range(y + 10, chh - 50, 46):
            d.line([34, ky, cw - 34, ky], fill=(200, 196, 188), width=2)
        if t >= stamp_at:
            u = (t - stamp_at) / FPS * FPS
            sc = 1.0 + 1.5 * (1 - out_cubic(u / 0.18))
            stamp = Image.new("RGBA", (400, 130), (0, 0, 0, 0))
            sd = ImageDraw.Draw(stamp)
            sd.rectangle([0, 0, 399, 129], outline=RED, width=10)
            sd.text((200, 66), "RESIGNED", font=anton(78), fill=RED, anchor="mm")
            stamp = stamp.rotate(11, expand=True, resample=Image.BICUBIC)
            stamp = stamp.resize((int(stamp.width * sc), int(stamp.height * sc)), Image.BICUBIC)
            paper.alpha_composite(stamp, (max(0, cw // 2 - stamp.width // 2 + 10), max(0, chh - 150 - (stamp.height - 150) // 2)))
        sh = 0
        if t >= stamp_at and t < stamp_at + 0.3:
            sh = rnd.randint(-5, 5)
        tilt = -4
        pr = paper.rotate(tilt, expand=True, resample=Image.BICUBIC)
        a = out_cubic(t / 0.26)
        b = in_cubic((t - (dur - 0.24)) / 0.24)
        dx = int(-(pr.width + 80) * ((1 - a) + b)) + sh
        im = Image.new("RGBA", (pr.width + 90, pr.height + 20), (0, 0, 0, 0))
        paste_clip(im, pr, 40 + dx, 10)
        frames.append(im)
    return frames, (20, 230)


# ---------------------------------------------------------------- medal
def medal(dur=2.4):
    n = nframes(dur)
    frames = []
    cw, chh = 440, 700
    fnum, flab = anton(190), anton(46)
    for i in range(n):
        t = i / FPS
        fall = out_bounce(t / 0.55)
        y0 = int(-620 * (1 - fall))
        sc_out = 1 - in_cubic((t - (dur - 0.22)) / 0.22)
        im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx, cy = cw // 2, 330 + y0
        d.polygon([(cx - 120, cy - 330), (cx - 20, cy - 330), (cx + 40, cy - 20), (cx - 60, cy - 20)], fill=RED)
        d.polygon([(cx + 20, cy - 330), (cx + 120, cy - 330), (cx + 60, cy - 20), (cx - 40, cy - 20)], fill=(30, 70, 160))
        d.ellipse([cx - 165, cy - 20, cx + 165, cy + 310], fill=GOLD)
        d.ellipse([cx - 140, cy + 5, cx + 140, cy + 285], fill=GOLD2)
        d.ellipse([cx - 112, cy + 33, cx + 112, cy + 257], outline=GOLD, width=8)
        d.text((cx, cy + 148), "1", font=fnum, fill=(150, 98, 20), anchor="mm")
        gl = (t - 0.75) / 0.3
        if 0 <= gl <= 1:
            gx = cx - 150 + 300 * gl
            d.polygon([(gx, cy + 20), (gx + 26, cy + 20), (gx - 30, cy + 290), (gx - 56, cy + 290)], fill=(255, 255, 255))
            mask = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(mask)
            md.ellipse([cx - 140, cy + 5, cx + 140, cy + 285], fill=255)
            glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            gd.polygon([(gx, cy + 20), (gx + 26, cy + 20), (gx - 30, cy + 290), (gx - 56, cy + 290)], fill=(255, 255, 255, 190))
            base = Image.new("RGBA", im.size, (0, 0, 0, 0))
            base.paste(glow, (0, 0), mask)
            im.alpha_composite(base)
        if t > 0.5:
            lw = text_w(flab, "BEST STUDENT") + 60
            ly = chh - 92
            d.rectangle([cx - lw // 2, ly, cx + lw // 2, ly + 68], fill=YEL)
            d.text((cx, ly + 36), "BEST STUDENT", font=flab, fill=BLK, anchor="mm")
        if sc_out < 1:
            s = max(0.02, sc_out)
            im = im.resize((max(1, int(cw * s)), max(1, int(chh * s))), Image.BICUBIC)
            full = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
            full.alpha_composite(im, ((cw - im.width) // 2, (chh - im.height) // 2))
            im = full
        frames.append(im)
    return frames, (80, 200)


# ---------------------------------------------------------------- ranking card
def rank_card(dur=5.4, row_times=(0.15, 0.95, 1.95), spec_time=3.2):
    cw, chh = 700, 640
    n = nframes(dur)
    fh, fr, fs, fs2 = anton(44), anton(52), anton(30), anton(46)
    rows = ["COLLEGE", "INDIA", "UNIVERSE"]
    frames = []
    for i in range(n):
        t = i / FPS
        a = out_cubic(t / 0.28)
        b = in_cubic((t - (dur - 0.3)) / 0.3)
        dx = int((cw + 40) * ((1 - a) + b))
        card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rectangle([0, 0, cw, 82], fill=YEL)
        d.text((cw // 2, 43), "UNIVERSITY RANKINGS", font=fh, fill=BLK, anchor="mm")
        d.rectangle([0, 82, cw, chh], fill=GRY)
        for k, lab in enumerate(rows):
            tk = row_times[k]
            if t < tk:
                continue
            s = out_back((t - tk) / 0.22)
            ry = 112 + k * 112
            off = int((1 - clamp(s)) * 120)
            d.text((34 + off, ry + 38), lab, font=fr, fill=WHT, anchor="lm")
            d.rectangle([cw - 190 + off, ry, cw - 34 + off, ry + 78], fill=RED)
            d.text((cw - 112 + off, ry + 40), "#1", font=fr, fill=WHT, anchor="mm")
        if t >= spec_time:
            s = out_back((t - spec_time) / 0.22)
            sy = 468
            hh = int(150 * clamp(s))
            d.rectangle([20, sy, cw - 20, sy + hh], fill=RED)
            if hh > 120:
                d.text((cw // 2, sy + 34), "SPECIALISATION", font=fs, fill=YEL, anchor="mm")
                d.text((cw // 2, sy + 98), "VIOLENCE & ANGER MGMT", font=fs2, fill=WHT, anchor="mm")
        im = Image.new("RGBA", (cw + 60, chh), (0, 0, 0, 0))
        paste_clip(im, card, dx, 0)
        frames.append(im)
    return frames, (1190, 150)


# ---------------------------------------------------------------- universe zoom (full screen)
def stars_zoom(dur=1.0):
    n = nframes(dur)
    rnd = random.Random(5)
    stars = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.02, 1.0), rnd.uniform(0.5, 1.0)) for _ in range(420)]
    fb = anton(210)
    frames = []
    cx, cy = W // 2, H // 2
    for i in range(n):
        t = i / FPS
        k = 0.8 + 6.5 * (t / dur) ** 2
        im = Image.new("RGBA", (W, H), (6, 8, 20, 255))
        d = ImageDraw.Draw(im)
        for (ang, r0, br) in stars:
            r1 = r0 * (1 + k * 0.9)
            r2 = r0 * (1 + max(0.0, k - 1.4) * 0.9)
            R = 1100.0
            x1, y1 = cx + math.cos(ang) * r1 * R * 0.5, cy + math.sin(ang) * r1 * R * 0.5
            x2, y2 = cx + math.cos(ang) * r2 * R * 0.5, cy + math.sin(ang) * r2 * R * 0.5
            c = int(120 + 135 * br)
            wd = 1 + int(r1 * 2.4)
            d.line([x2, y2, x1, y1], fill=(c, c, 255 if br > 0.7 else c), width=wd)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gr = int(60 + 260 * (t / dur))
        gd.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=(255, 235, 190, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(40))
        im.alpha_composite(glow)
        d = ImageDraw.Draw(im)
        if t > 0.35:
            s = out_back((t - 0.35) / 0.25)
            f = anton(int(60 + 150 * clamp(s)))
            d.text((cx, cy), "UNIVERSE", font=f, fill=YEL, anchor="mm")
        frames.append(im)
    return frames, (0, 0)


# ---------------------------------------------------------------- cigarette sticker (drawn onto a still)
def draw_cigarette(img, mouth, angle_deg=-14, length=215, thick=20, smoke=True):
    """Draw a cartoon cigarette whose filter end sits at `mouth`, pointing away to the right."""
    pad = 260
    layer = Image.new("RGBA", (length + pad * 2, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0 = pad, 330
    d.rectangle([x0, y0 - thick // 2, x0 + 70, y0 + thick // 2], fill=(238, 140, 40))
    d.rectangle([x0 + 70, y0 - thick // 2, x0 + length - 26, y0 + thick // 2], fill=WHT)
    d.rectangle([x0 + length - 26, y0 - thick // 2, x0 + length - 10, y0 + thick // 2], fill=(150, 150, 150))
    d.ellipse([x0 + length - 16, y0 - thick // 2 - 2, x0 + length + 12, y0 + thick // 2 + 2], fill=(255, 90, 20))
    if smoke:
        sm = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sm)
        for off, ph in ((0, 0.0), (26, 1.7), (-24, 3.1)):
            pts = []
            for k in range(26):
                yy = y0 - 18 - k * 10
                xx = x0 + length + off + math.sin(k * 0.55 + ph) * (6 + k * 0.9)
                pts.append((xx, yy))
            sd.line(pts, fill=(215, 215, 225, 170), width=20, joint="curve")
        sm = sm.filter(ImageFilter.GaussianBlur(9))
        layer.alpha_composite(sm)
    layer = layer.rotate(-angle_deg, center=(x0, y0), resample=Image.BICUBIC)
    img.alpha_composite(layer, (int(mouth[0] - x0), int(mouth[1] - y0)))
    return img


# ---------------------------------------------------------------- LIFETIME BAN stamp
def banned_stamp(dur=2.6):
    n = nframes(dur)
    rnd = random.Random(9)
    cw, chh = 1300, 520
    f = anton(190)
    frames = []
    for i in range(n):
        t = i / FPS
        base = Image.new("RGBA", (1180, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([0, 0, 1179, 319], 26, outline=RED, width=18)
        d.rounded_rectangle([38, 38, 1141, 281], 12, outline=RED, width=5)
        d.text((590, 166), "LIFETIME BAN", font=f, fill=RED, anchor="mm")
        base = base.rotate(7, expand=True, resample=Image.BICUBIC)
        u = t / 0.17
        sc = 1.0 + 1.6 * (1 - in_cubic(u)) if u < 1 else 1.0
        alpha = int(255 * clamp(u * 1.6))
        base = base.resize((int(base.width * sc), int(base.height * sc)), Image.BICUBIC)
        if alpha < 255:
            a = base.getchannel("A").point(lambda p: p * alpha // 255)
            base.putalpha(a)
        im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        sx = rnd.randint(-9, 9) if 0.17 <= t < 0.5 else 0
        sy = rnd.randint(-7, 7) if 0.17 <= t < 0.5 else 0
        im.alpha_composite(base, ((cw - base.width) // 2 + sx, (chh - base.height) // 2 + sy))
        frames.append(im)
    return frames, (310, 400)


def save_seq(frames, outdir):
    outdir = pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("*.png"):
        old.unlink()
    for i, fr in enumerate(frames):
        fr.save(outdir / f"{i:04d}.png")
    return len(frames)
