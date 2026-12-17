#!/usr/bin/env python3
"""Audio energy envelope of a film slice, to find clean in/out points around a spoken line.
uv run --no-project -q --with numpy python tools/env.py SLICE.mp4 SLICE_OFFSET_S FILM_START_S FILM_END_S [BLOCK_MS=100]
Prints one cell per block: film time + dBFS (RMS); '.' marks blocks under -45 dB."""
import subprocess, sys
import numpy as np
sl, off, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
blk = float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else 0.1
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a - off:.3f}", "-t", f"{b - a:.3f}", "-i", sl, "-vn", "-ac", "1", "-ar", "16000",
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype="<f4")
n = int(16000 * blk)
out = []
for i in range(0, len(x) - n + 1, n):
    r = np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12)
    d = 20 * np.log10(r)
    t = a + i / 16000
    out.append(f"{int(t // 60)}:{t % 60:05.2f} {d:5.0f}" if d > -45 else f"{int(t // 60)}:{t % 60:05.2f}     .")
for i in range(0, len(out), 6):
    print("  |  ".join(out[i:i + 6]))
