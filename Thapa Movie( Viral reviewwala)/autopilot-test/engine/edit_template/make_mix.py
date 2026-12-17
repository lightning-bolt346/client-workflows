"""Full mix: Adobe voice + section music beds (~24 dB under voice, drops on story beats) + SFX locked to cues.json.
Writes 04_audio/mix_full.wav (48k stereo, -14 LUFS, TP <= -1 dBTP after 4x oversampled limiter) + stems."""
import json, subprocess
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1]
A = R / "04_audio"; SFX = A / "sfx"; MU = A / "music"
RISER_HIT = 1.6
TL_PRE = json.load(open(R / "05_edit/timeline.json"))["pre"]
SR = 48000
D = json.load(open(R / "05_edit/remotion/public/cues.json"))
CUES, DUR, VEND = D["cues"], D["dur"], D["voiceEnd"]
N = int(DUR * SR) + SR

def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()

def lufs(x):
    raw = x.astype(np.float32).tobytes()
    out = subprocess.run(["ffmpeg", "-nostdin", "-f", "f32le", "-ac", str(x.shape[1]), "-ar", str(SR), "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode()
    return float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])

db = lambda g: 10 ** (g / 20)
voice = load(A / "voice_adobe.wav", 2)
mix_v = np.zeros((N, 2), np.float32); mix_v[:len(voice)] = voice[:N]
VL = lufs(voice)

# ---------------- music: sections (start, end, file, offset_in_track) ----------------
ch = [c["s"] for c in CUES if c["k"] == "chapter"]  # 5 chapter cards (in the take gaps)
SECT = [(0.0, ch[0] + 1.0, "es_last_frontier.wav", 0.0),         # hook + roar: dark sci-fi build
        (ch[0] + 1.0, ch[1] + 1.0, "es_last_frontier.wav", 40.0),  # trailer breakdown
        (ch[1] + 1.0, ch[2] + 1.0, "hook_verticallimit.wav", 0.0),  # SpaceGodzilla theory: tension build
        (ch[2] + 1.0, ch[3] + 1.0, "deadlock.wav", 0.0),           # New Empire recap: action
        (ch[3] + 1.0, ch[4] + 1.0, "corrective_damage.wav", 0.0),  # why it could be a hit: energetic sci-fi
        (ch[4] + 1.0, DUR, "es_last_frontier.wav", 95.0)]          # verdict + trailer-style ending
music = np.zeros((N, 2), np.float32)
XF = 1.2
for s, e, f, off in ([] if __import__("os").environ.get("SFXLIST") else SECT):
    p = MU / f
    if not p.exists():
        print("  ! missing music", f); continue
    m = load(p)
    m = m * db((VL - 24) - lufs(m[int(off * SR): int((off + 60) * SR)]))  # bed 24 dB under the voice
    a, b = int(s * SR), min(N, int((e + XF) * SR))
    seg = m[int(off * SR): int(off * SR) + (b - a)]
    if len(seg) < b - a:
        seg = np.concatenate([seg] * (1 + (b - a) // max(1, len(seg))))[: b - a]
    env = np.ones(len(seg), np.float32)
    k = int(XF * SR); env[:k] = np.linspace(0, 1, k); env[-k:] = np.minimum(env[-k:], np.linspace(1, 0, k))
    music[a:b] += seg * env[:, None]
gain = np.ones(N, np.float32)
def ramp(s, e, g, f=0.4):
    a, b = int(s * SR), int(e * SR); fa = int(f * SR)
    gain[a:b] *= g
    gain[max(0, a - fa):a] *= np.linspace(1, g, a - max(0, a - fa)); gain[b:b + fa] *= np.linspace(g, 1, len(gain[b:b + fa]))
for c in CUES:
    if c["k"] == "chapter": ramp(c["s"], c["e"], db(9))          # no voice on chapter cards: bed lifts
    if c["k"] == "black" and c["s"] > 1: ramp(c["s"], c["e"], 0.0, 0.05)  # silence before a reveal
ramp(0, TL_PRE, db(6))                                             # roar pre-roll
a = int((VEND + 0.3) * SR); g2 = np.ones(N, np.float32); g2[a:] = db(10); g2[a:a + SR] = np.linspace(1, db(10), SR)
g2[-2 * SR:] *= np.linspace(1, 0, 2 * SR)
music *= (gain * g2)[:, None]

# ---------------- SFX (each one listened to with earshot; only on key visual moments) ----------------
fx = np.zeros((N, 2), np.float32)
_cache = {}
LOG = []
def put(name, t, vol_db, d=None):
    LOG.append((round(t, 2), name, vol_db))
    import os
    if os.environ.get("SFXLIST"): return
    p = SFX / name
    if name not in _cache: _cache[name] = load(p)
    x = _cache[name]
    if d: x = x[: int(d * SR)]
    a = int(max(0, t) * SR); b = min(N, a + len(x))
    fx[a:b] += x[: b - a] * db(vol_db)
put("gz_roar.wav", 0.9, -3); put("boom_dark.wav", 1.0, -8)                                   # official trailer roar on black
title = [c for c in CUES if c["k"] == "shot" and c["s"] > 14 and c["s"] < 17][0]["s"]
put("riser_gritty.wav", title - RISER_HIT, -6)                 # modern riser lands on the title
for c in sorted(CUES, key=lambda c: c["s"]):
    k, s = c["k"], c["s"]
    if k == "chapter": put("es_whoosh_mid.wav", s - 0.2, -18); put("boom_dark.wav", s, -11)
    elif k == "bigword" and "SPACE" in c.get("text", ""): put("boom_braam.wav", s, -5)
    elif k == "bigword": put("boom_dark.wav", s, -10)
    elif k == "split": put("es_whoosh_mid.wav", s - 0.15, -16)
    elif k == "subscribe": put("es_click.wav", s + 0.93, -14); put("es_click.wav", s + 1.67, -15); put("es_chime.wav", s + 1.72, -22)
    elif k == "logo": put("gz_roar.wav", s, -9); put("boom_braam.wav", s, -10)

import os
if os.environ.get("SFXLIST"):
    json.dump(LOG, open(A / "sfx_log.json", "w")); raise SystemExit
# ---------------- sum, master ----------------
bus = mix_v + music + fx
np.save(A / "mixbus.npy", bus) if False else None
for nm, x in (("stem_voice", mix_v), ("stem_music", music), ("stem_sfx", fx)):
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_s24le", str(A / f"{nm}.wav")], input=x.astype(np.float32).tobytes())
L = lufs(bus)
bus *= db(-14.5 - L)
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                "-af", "aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=disabled,aresample=48000", "-c:a", "pcm_s24le", str(A / "mix_full.wav")],
               input=bus.astype(np.float32).tobytes(), check=True)
print("voice LUFS", VL, "premaster", L)
