"""Rohil reel v2 mix: voice (Adobe-enhanced if present) + licensed track + SFX -> stems + master.
Run: uv run -q --with numpy --with soundfile --with scipy python mix2.py
"""
import json, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

SR = 48000
DUR = 72.0
N = int(DUR * SR)
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(H, '../..'))


def load(p):
    a, sr = sf.read(p, always_2d=True)
    if a.shape[1] == 1: a = np.repeat(a, 2, 1)
    a = a[:, :2]
    if sr != SR:
        g = np.gcd(sr, SR); a = resample_poly(a, SR // g, sr // g, axis=0)
    return a.astype(np.float32)


def db(x): return 10 ** (x / 20)


def place(buf, a, t, gain_db=0.0, align='start', pan=0.0, fade_out=0.0):
    a = a * db(gain_db)
    if fade_out: k = int(fade_out * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]
    if pan: a = a * np.array([1 - max(pan, 0), 1 + min(pan, 0)], np.float32)
    if align == 'peak': off = int(np.argmax(np.abs(a).max(1)))
    elif align == 'end': off = len(a)
    else: off = 0
    i = int(t * SR) - off
    s0 = max(i, 0); a = a[s0 - i:]
    e = min(s0 + len(a), N)
    if e > s0: buf[s0:e] += a[:e - s0]


# ---------------- voice ----------------
cut = json.load(open(f'{H}/cut.json'))
ADOBE = f'{ROOT}/audio_clean/ROHIL_all_raw_for_adobe_enhanced.wav'
order = ['IMG_3612', 'IMG_3613', 'IMG_3614', 'IMG_3615', 'IMG_3616']
voice = np.zeros((N, 2), np.float32)
if os.path.exists(ADOBE):
    src = load(ADOBE)
    lens = [sf.info(f'{ROOT}/raw_audio/{c}.wav').duration for c in order]
    starts = dict(zip(order, np.cumsum([0] + [l + 2.0 for l in lens[:-1]])))
    for s in cut:
        a = src[int((starts[s['clip']] + s['src_in']) * SR):][:int(s['dur'] * SR)].copy()
        f = int(0.012 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
        voice[int(s['t0'] * SR):int(s['t0'] * SR) + len(a)] += a
    vsrc = 'adobe'
else:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/base_raw.mov', '-vn', '-ac', '2', '-ar', str(SR),
                    '-af', 'highpass=f=80,afftdn=nf=-28,lowpass=f=15000', f'{H}/voice_raw.wav'], check=True)
    a = load(f'{H}/voice_raw.wav'); voice[:len(a)] = a[:N]
    vsrc = 'raw+afftdn'
sf.write(f'{H}/voice_pre.wav', voice, SR)
# polish: gentle EQ, de-ess, compression, loudness
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/voice_pre.wav', '-af',
                'highpass=f=75,equalizer=f=220:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,'
                'deesser=i=0.35,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,'
                'loudnorm=I=-15:TP=-2:LRA=5', '-ar', str(SR), f'{H}/voice_stem.wav'], check=True)
voice = load(f'{H}/voice_stem.wav')[:N]
voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))

# ---------------- music ----------------
trk = load(f'{ROOT}/music/thank_you_instrumental.wav')
music = np.zeros((N, 2), np.float32)
def seg(v0, v1, t0, fi=0.02, fo=0.02):
    a = trk[int(t0 * SR):int((t0 + v1 - v0) * SR)].copy()
    k = int(fi * SR); a[:k] *= np.linspace(0, 1, k)[:, None]
    k = int(fo * SR); a[-k:] *= np.linspace(1, 0, k)[:, None]
    music[int(v0 * SR):int(v0 * SR) + len(a)] += a
M_IN = 17.22 - 14.5          # track's drop lands on "Number 1"
seg(M_IN, 65.6, 0.0, fi=0.6, fo=0.45)   # fades out under the riser into "stand out"
seg(END := 67.15, DUR, 42.68, fi=0.03, fo=1.6)  # back on a bar for the end card
# level: bed ~16 LU under voice, lifted where the voice rests, end card up
t = np.arange(N) / SR
g = np.full(N, db(-17.0), np.float32)
g[(t >= 66.9)] = db(-6.0)
for a0, a1 in [(15.45, 17.2), (29.9, 30.6), (45.6, 45.95), (56.9, 57.6)]:  # small breaths between ideas
    m = (t >= a0) & (t < a1); g[m] = db(-12.0)
k = int(0.12 * SR); g = np.convolve(g, np.ones(k) / k, mode='same').astype(np.float32)
music *= g[:, None]
# sidechain-ish: dip the bed a further 3 dB while the voice is loud
env = np.abs(voice).max(1); k = int(0.08 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')
duck = np.where(env > 0.03, db(-3), 1.0).astype(np.float32)
k = int(0.15 * SR); duck = np.convolve(duck, np.ones(k) / k, mode='same')
music *= duck[:, None]
music[t >= 66.9] /= duck[t >= 66.9][:, None]

# ---------------- SFX ----------------
S = {}
for f in os.listdir(f'{H}/sfx'):
    if f.endswith('.wav'):
        a = load(f'{H}/sfx/{f}'); S[f[:-4]] = a / (np.abs(a).max() + 1e-9)
s = S['strike']; S['strike'] = s[int(0.5 * SR):int(1.0 * SR)].copy(); S['strike'][-2400:] *= np.linspace(1, 0, 2400)[:, None]
sfx = np.zeros((N, 2), np.float32)
P = lambda *a, **k: place(sfx, *a, **k)
SIGNS = [17.22, 30.66, 42.24, 45.98]
WHIPS = [18.2, 20.4, 31.4, 33.52, 43.08, 46.8, 49.68, 50.7]
# cold open: frame-1 hit + counter ticks accelerating into 250+
P(S['boom_deep'], 0.0, -9)
tt, gap = 0.03, 0.11
while tt < 1.12:
    P(S['count_ticks'], tt, -12 + 4 * tt, pan=0.15 * np.sin(tt * 20)); tt += gap; gap = max(0.045, gap * 0.86)
P(S['low_hit'], 1.18, -10, 'peak')
P(S['swish_fast'], 4.5, -10, 'peak')
tt = 4.6
while tt < 5.25: P(S['count_ticks'], tt, -16); tt += 0.065
# obvious checks card
P(S['whoosh_air'], 9.1, -9, 'peak'); P(S['switch_metal'], 9.18, -9); P(S['switch_metal'], 10.08, -9, pan=0.2)
P(S['strike'], 12.24, -10)
P(S['low_boom'], 12.62, -6, 'peak')
# numbered signs: riser into a hit + bright swish, white flash on picture
for s in SIGNS:
    P(S['riser_sharp'], s, -7, 'end')
    P(S['stinger'], s, -5, 'peak'); P(S['swish_bright'], s, -9, 'peak')
for i, w in enumerate(WHIPS): P(S['swish_fast'], w, -9, 'peak', pan=0.25 if i % 2 else -0.25)
# beyond the boundary: whoosh in, low hit as the ring and icons expand
P(S['whoosh_air'], 28.0, -9, 'peak'); P(S['low_hit'], 28.66, -9, 'peak')
for k in range(4): P(S['click'], 28.95 + k * 0.12, -12, pan=(-0.3, 0.3, -0.15, 0.15)[k])
# basement checks
for c in [37.0, 38.04, 38.88]: P(S['switch_metal'], c + 0.06, -9)
# brochure -> black & white
P(S['page'], 57.66, -8); P(S['low_hit'], 58.8, -12, 'peak')
# recap card
P(S['riser_sharp'], 59.96, -10, 'end'); P(S['stinger'], 59.96, -6, 'peak'); P(S['swish_bright'], 59.96, -10, 'peak')
for i in range(4): P(S['switch_metal'], 59.96 + 0.25 + i * 0.28 + 0.12, -10)
# into "stand out.": riser alone (music out), then braam (in A, the track's key) + sub boom
P(S['riser_cymbal'], 66.12, -6, 'end')
P(S['braam'], 66.12, -6, 'peak'); P(S['boom_deep'], 66.12, -9)
# end card
P(S['swish_bright'], END, -9, 'peak')
P(S['whoosh_air'], END + 0.5, -11, 'peak')
P(S['click'], END + 0.9, -9)

# ---------------- mix + master ----------------
for nm, a in [('voice', voice), ('music', music), ('sfx', sfx)]: sf.write(f'{H}/{nm}_stem_mix.wav', a, SR, subtype='PCM_24')
mix = voice + music + sfx
sf.write(f'{H}/mix_pre.wav', mix, SR, subtype='PCM_24')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{H}/mix_pre.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
L = float(r.split('I:')[-1].split('LUFS')[0])
gain = -14.0 - L
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/mix_pre.wav', '-af',
                f'volume={gain}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled', '-c:a', 'pcm_s24le', f'{H}/master.wav'], check=True)
for nm in ['voice', 'music', 'sfx']:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{nm}_stem_mix.wav', '-af', f'volume={gain}dB', '-c:a', 'pcm_s24le', f'{H}/{nm}_stem.final.wav'], check=True)
print('voice source:', vsrc, '| pre LUFS', L, '| gain', round(gain, 2))
