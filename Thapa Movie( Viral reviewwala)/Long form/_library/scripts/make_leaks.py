# Premium light-leak transition (user round 3): warm full-frame flash peaking ON the cut (frame 3),
# then the client's stock leak light sweeps left -> right in a soft band and fades out. 1.0 s, ProRes 4444 with alpha.
import subprocess, numpy as np, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]
STOCK = P.parents[2] / "12887629_3840_2160_30fps.mp4"
OUT = P / "03_assets/graphics/leaks"; OUT.mkdir(parents=True, exist_ok=True)
W, H, N = 1920, 1080, 30
xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
warm = np.array([255, 236, 205], np.float32)

def frames(fn):  # ONE bright texture frame of the stock leak, 2x wide so it can pan across
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(STOCK), "-vf", f"select=eq(n\\,{fn}),scale={2*W}:{H}", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, 2 * W, 3).astype(np.float32) / 255

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

for n, ss in enumerate([814, 880, 245], 1):
    fr = frames(ss)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(OUT / f"sweep_{n}.mov")], stdin=subprocess.PIPE)
    for f in range(N):
        ox = int(W * ease((f - 2) / 26)); src = fr[0][:, W - ox:2 * W - ox] if True else None  # texture drifts left -> right
        L = src.max(axis=2)
        # 1) flash: up over 3 frames, hold 2, gone by frame 11
        flash = 0.92 * (ease(f / 3) if f <= 3 else 1 - ease((f - 5) / 6) if f > 5 else 1.0)
        # 2) sweep band travelling left -> right, fading as it goes
        c = -0.25 + 1.5 * ease((f - 2) / 26)
        band = np.exp(-((xs - c) / 0.20) ** 2) + 0.35 * np.exp(-((xs - c + 0.18) / 0.30) ** 2)  # bright head + soft tail
        s = (ease((f - 2) / 4)) * (1 - ease((f - 14) / 15))
        lk = np.clip(L * 1.15, 0, 1) ** 1.3 * band * s
        a = np.clip(flash + lk, 0, 1)
        col = (flash[..., None] if np.ndim(flash) else flash) * warm / 255 + lk[..., None] * np.clip(src * 1.25 + 0.1, 0, 1)
        col = np.clip(col / np.maximum(a, 1e-4)[..., None], 0, 1)
        rgba = np.dstack([col * 255, a * 255]).astype(np.uint8) if np.ndim(a) else None
        enc.stdin.write(rgba.tobytes())
    enc.stdin.close(); enc.wait(); print("wrote", OUT / f"sweep_{n}.mov")
