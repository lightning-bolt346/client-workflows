"""Original (synthesised) SFX for the Kabir Singh roast: boxing-ring bell + censor beep.
No samples are used, so there is nothing to license or fingerprint.
Run: uv run --no-project -q --with numpy python synth_sfx.py <out_dir>
"""
import sys, wave
import numpy as np

SR = 48000
out = sys.argv[1]

def write(path, x, peak_db=-6.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * (10 ** (peak_db / 20))
    st = np.stack([x, x], axis=1)
    pcm = (st * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def bell_strike(f0=880.0, dur=1.6):
    t = np.arange(int(SR * dur)) / SR
    # inharmonic partials of a struck metal bell: ratio, amplitude, decay seconds
    parts = [(1.0, 1.0, 0.9), (2.0, 0.7, 0.7), (2.42, 0.55, 0.55), (3.0, 0.5, 0.45),
             (4.07, 0.35, 0.35), (5.43, 0.25, 0.28), (6.8, 0.15, 0.2)]
    x = np.zeros_like(t)
    for r, a, d in parts:
        x += a * np.sin(2 * np.pi * f0 * r * t + 0.3 * r) * np.exp(-t / d)
    rng = np.random.default_rng(7)
    click = rng.standard_normal(len(t)) * np.exp(-t / 0.004) * 0.6   # hammer tick
    return x + click

def ring(strikes, gap, dur=1.6):
    n = int(SR * (gap * (len(strikes) - 1) + dur))
    y = np.zeros(n)
    for i, g in enumerate(strikes):
        s = bell_strike(dur=dur) * g
        a = int(SR * gap * i); y[a:a + len(s)] += s[: n - a]
    return y

# "ding ding ding": three quick hammer hits, last one rings out
write(f"{out}/synth_ring_bell_x3.wav", ring([0.8, 0.9, 1.0], 0.115))
# single clang
write(f"{out}/synth_ring_bell_x1.wav", ring([1.0], 0.0, dur=1.8))
# censor beep: 1 kHz sine, 0.62 s, 4 ms fades
n = int(SR * 0.62); t = np.arange(n) / SR
b = np.sin(2 * np.pi * 1000 * t)
f = int(SR * 0.004); b[:f] *= np.linspace(0, 1, f); b[-f:] *= np.linspace(1, 0, f)
write(f"{out}/synth_censor_beep_1k.wav", b, peak_db=-12.0)
print("ok")
