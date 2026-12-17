"""Tulip Monsella mix: Adobe-cleaned voice + Cycles (Epidemic Sound) edit + SFX -> master.
uv run -q --with numpy --with soundfile --with scipy python mix_m.py
"""
import json, os, subprocess, sys
IMGV = len(sys.argv) > 1 and sys.argv[1] == 'img'
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

SR = 48000
H = os.path.dirname(os.path.abspath(__file__))
VO = 0.8
DLG = 65.33
CLOSE_END = DLG + 12.6 * VO
DUR = CLOSE_END + 2.967
N = int(DUR * SR)
db = lambda x: 10 ** (x / 20)


def load(p):
    a, sr = sf.read(p, always_2d=True)
    if a.shape[1] == 1: a = np.repeat(a, 2, 1)
    a = a[:, :2]
    if sr != SR: g = np.gcd(sr, SR); a = resample_poly(a, SR // g, sr // g, axis=0)
    return a.astype(np.float32)


def fade(a, fi=0.02, fo=0.03):
    a = a.copy(); k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]; k = int(fo * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]; return a


# ---------- voice: Adobe takes, cut exactly like the picture ----------
voice = np.zeros((N, 2), np.float32)
for s in json.load(open(f'{H}/cut.json')):
    src = load(f"{H}/adobe/{s['clip']}.wav")
    a = fade(src[int(s['src_in'] * SR):int(s['src_out'] * SR)])
    i = int(s['t0'] * SR); voice[i:i + len(a)] += a[:N - i]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/adobe/IMG_3667.wav', '-t', '12.5', '-af', 'atempo=1.25', f'{H}/vo125.wav'], check=True)
src = load(f'{H}/vo125.wav')
a = fade(src, 0.01, 0.15); i = int(DLG * SR); voice[i:i + len(a)] += a
sf.write(f'{H}/v_pre.wav', voice, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/v_pre.wav', '-af',
                'highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3500:t=q:w=1.3:g=1.2,deesser=i=0.3,'
                'acompressor=threshold=-21dB:ratio=2.5:attack=8:release=140:makeup=2,loudnorm=I=-15:TP=-2:LRA=6',
                '-ar', str(SR), f'{H}/v_stem.wav'], check=True)
voice = load(f'{H}/v_stem.wav')[:N]; voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))

# ---------- music: Cycles by Cushy (Epidemic Sound) ----------
music = np.zeros((N, 2), np.float32); t = np.arange(N) / SR
# Bang Bang (Matt Large, Epidemic Sound), tempo-matched so 7 bars = drop-to-drop gap (9.84 -> 28.5)
full = load(f'{H}/bang/full_s.wav'); dr = load(f'{H}/bang/drums_s.wav'); n = min(len(full), len(dr))
nodr = full[:n] - dr[:n]                         # track without drums: bass + melody
BAR = 2.73 / 1.0241                              # stretched bar length
B0 = 0.01 / 1.0241                               # stretched downbeat of bar 0
t0 = B0 + 4 * BAR - 9.84                         # source time that puts bar 4 on video 9.84
def put(arr, v0, v1, off, fi=0.03, fo=0.03):
    a = fade(arr[int((off + v0) * SR):int((off + v1) * SR)], fi, fo); i = int(v0 * SR); music[i:i + len(a)] += a[:N - i]
BREAK = 9.84 + 6 * BAR                           # 26.2: last bar before the reveal drops the drums
put(nodr, 0.0, 9.84, t0, fi=0.25, fo=0.005)       # intro: bass + melody only, under the question
put(full, 9.84, BREAK, t0, fi=0.005, fo=0.005)       # drums enter on "Golf Course Road"
put(nodr, BREAK, 28.5, t0, fi=0.005, fo=0.005)       # break into the reveal
put(full, 28.5, DUR, t0 + 28.5 - 9.84, fi=0.005, fo=1.3)   # drums back on "Tulip Monsella", to the end
g = np.full(N, db(-14.5), np.float32)            # body bed
g[t < 9.84] = db(-12.0)                          # intro (no drums)
g[(t >= 26.02) & (t < 28.5)] = db(-12.0)         # break: let it breathe into the reveal
g[(t >= DLG) & (t < CLOSE_END)] = db(-12.0)      # closing voice-over
g[t >= CLOSE_END] = db(-7.5)                     # end card
k = int(0.1 * SR); g = np.convolve(g, np.ones(k) / k, mode='same').astype(np.float32)
music *= g[:, None] * db(-2.0)
env = np.convolve(np.abs(voice).max(1), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode='same')
duck = np.where(env > 0.03, db(-3.5), 1.0).astype(np.float32)
duck = np.convolve(duck, np.ones(int(0.18 * SR)) / int(0.18 * SR), mode='same')
music *= duck[:, None]

# ---------- SFX ----------
S = {}
K = f'{H}/../TRON_reel_kit/sfx'
for f in os.listdir(K):
    if f.endswith('.wav'): a = load(f'{K}/{f}'); S[f[:-4]] = a / (np.abs(a).max() + 1e-9)
sfx = np.zeros((N, 2), np.float32)
def P(name, tt, gdb, align='start', pan=0.0):
    a = S[name] * db(gdb)
    if pan: a = a * np.array([1 - max(pan, 0), 1 + min(pan, 0)], np.float32)
    off = int(np.argmax(np.abs(a).max(1))) if align == 'peak' else (len(a) if align == 'end' else 0)
    i = int(tt * SR) - off; s0 = max(i, 0); a = a[s0 - i:]; e = min(s0 + len(a), N)
    if e > s0: sfx[s0:e] += a[:e - s0]
P('riser_sharp', 1.0, -13, 'end'); P('low_hit', 1.0, -10, 'peak'); P('whoosh_med', 0.12, -13, 'peak'); P('whoosh_air', 6.0, -13, 'peak')
for b in [10.84, 20.64, 26.95, 36.52, 55.52]: P('click', b, -9)          # Rohil's message bubbles
for c in [3.04, 12.72, 15.12, 23.42]: P('switch_metal', c, -14, pan=0.2)  # brief chips added
P('riser_sharp', 9.84, -11, 'end'); P('swish_bright', 9.84, -9, 'peak'); P('low_boom', 9.84, -8, 'peak')
P('riser_cymbal', 28.52, -8, 'end'); P('low_boom', 28.52, -6, 'peak'); P('stinger', 28.52, -9, 'peak')
for i in range(4): P('switch_metal', 28.67 + i * 0.09, -16, pan=(-0.2, -0.07, 0.07, 0.2)[i])  # chips turn to MATCH
P('whoosh_air', 30.35, -10, 'peak')
P('swish_fast', 35.08, -10, 'peak'); P('stinger', 35.08, -10, 'peak')
# (39.72 hit moved below)
tt, gap = 45.22, 0.1
while tt < 46.4: P('count_ticks', tt, -19); tt += gap; gap = max(0.045, gap * 0.88)
P('click', 46.42, -9)
for a_ in [57.72, 60.84]:
    P('swish_bright', a_, -10, 'peak'); P('low_hit', a_ + 0.35, -13, 'peak')
    tt = a_ + 0.05
    while tt < a_ + 0.9: P('count_ticks', tt, -21); tt += 0.06
P('riser_sharp', DLG, -9, 'end'); P('low_boom', DLG, -8, 'peak'); P('whoosh_med', DLG, -11, 'peak')
for a_ in [3.12, 5.14]: P('switch_metal', DLG + a_ * VO + 0.05, -12)
P('stinger', DLG + 11.58 * VO, -13, 'peak')
P('swish_bright', CLOSE_END, -10, 'peak')

TY = load(f'{H}/sfx_typing.wav'); TY = TY / (np.abs(TY).max() + 1e-9)
BUB = [(0.0, 6.2, 66), (10.94, 17.1, 72), (20.74, 25.05, 50), (27.05, 28.45, 10), (36.62, 39.55, 36), (55.62, 56.85, 29)]
for s0, e0, n in BUB:
    d = min((e0 - s0) * 0.7, n * 0.03); a = TY[:int(d * SR)].copy() * db(-23)
    k = int(0.04 * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(s0 * SR); sfx[i:i + len(a)] += a[:N - i]
for c in [5.94, 16.7, 20.63, 29.33, 36.59, 44.08, 48.63, 56.87]: P('swish_fast', c, -22, 'peak')
P('low_hit', 39.72, -9, 'peak'); P('whoosh_air', 39.72, -13, 'peak')
P('whoosh_med', 35.08, -12, 'peak')

if IMGV:
    for a_ in [7.5, 51.0]: P('whoosh_air', a_ + 0.2, -14, 'peak')
    for a_ in [31.15, 32.9, 52.38]: P('swish_fast', a_ + 0.1, -19, 'peak')
    P('whoosh_air', 30.45, -15, 'peak')

# ---------- mix + master ----------
for nm, a in [('voice', voice), ('music', music), ('sfx', sfx)]: sf.write(f'{H}/stem_{nm}.wav', a, SR, subtype='PCM_24')
mix = voice + music + sfx
sf.write(f'{H}/mix_pre.wav', mix, SR, subtype='PCM_24')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{H}/mix_pre.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
L = float(r.split('I:')[-1].split('LUFS')[0]); gain = -14.0 - L
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/mix_pre.wav', '-af', f'volume={gain}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled',
                '-c:a', 'pcm_s24le', f'{H}/master_m' + ('_img' if IMGV else '') + '.wav'], check=True)
print('pre', L, 'gain', round(gain, 2))
