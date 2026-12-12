"""Music bed + sound effects, all synthesized (no licensing issues).
Usage: python3 audio.py cues.json   -> music.wav, sfx.wav
cues.json = {
  "duration": 54.2,            # total video length (s)
  "whoosh": [4.4, 14.5, ...],  # scene transitions
  "pop":    [0.3, 1.0, ...],   # text pops
  "thunk":  [7.4],             # object lands / hits
  "ding":   [43.7],            # key-term reveal
  "hum":    [22.6, 45.6],      # optional [start, end] machine hum, or []
  "riser_to": 51.42,           # outro: riser ends + music cuts + impact here
  "key": "Am"                  # "Am" (default) or "C" or "Em"
}
"""
import json, sys
import numpy as np, soundfile as sf

c = json.load(open(sys.argv[1]))
sr = 48000; DUR = c["duration"] + 0.4; N = int(sr * DUR); rng = np.random.default_rng(1)
t = np.arange(N) / sr

def place(buf, x, at, g=1.0):
    s = int(at * sr)
    if s >= len(buf): return
    e = min(len(buf), s + len(x)); buf[s:e] += g * x[:e - s]

def sweep_noise(d, a0, a1, power=1.0):
    n = int(sr * d); x = rng.standard_normal(n); y = np.zeros(n); acc = 0.0
    for i in range(n):
        a = a0 + (a1 - a0) * (i / n) ** power; acc += a * (x[i] - acc); y[i] = acc
    return y / (np.abs(y).max() + 1e-9)

def whoosh(d=0.55):
    tt = np.arange(int(sr * d)) / sr
    return np.sin(np.pi * tt / d) ** 2 * sweep_noise(d, 0.02, 0.27)

def pop():
    tt = np.arange(int(sr * 0.12)) / sr
    return np.sin(2 * np.pi * np.cumsum(900 - 5000 * tt) / sr) * np.exp(-tt / 0.03)

def thunk():
    n = int(sr * 0.35); tt = np.arange(n) / sr
    return np.sin(2 * np.pi * (90 - 60 * tt) * tt) * np.exp(-tt / 0.09) + 0.3 * rng.standard_normal(n) * np.exp(-tt / 0.02)

def ding():
    tt = np.arange(int(sr * 1.2)) / sr
    return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) / k for k, f in enumerate([1320, 1980, 2640], 1))

sfx = np.zeros(N)
for x in c.get("whoosh", []): place(sfx, whoosh(), x - 0.15, 0.55)
for x in c.get("pop", []): place(sfx, pop(), x, 0.35)
for x in c.get("thunk", []): place(sfx, thunk(), x, 0.7)
for x in c.get("ding", []): place(sfx, ding(), x, 0.35)
if c.get("hum"):
    a, b = c["hum"]; m = (t > a) & (t < b); tt = t[m]
    sfx[m] += 0.05 * (np.sin(2 * np.pi * 100 * tt) + 0.5 * np.sin(2 * np.pi * 200 * tt) + 0.25 * np.sin(2 * np.pi * 300 * tt)) \
        * np.minimum(1, (tt - a) / 1.0) * np.minimum(1, (b - tt) / 0.5)

# ---- music: 104 bpm light electronic loop ----
keys = {"Am": [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],
        "C": [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]],
        "Em": [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]]}
prog = keys.get(c.get("key", "Am"), keys["Am"])
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
beat = 60 / 104; mus = np.zeros(N)
def kick():
    tt = np.arange(int(sr * 0.3)) / sr; return np.sin(2 * np.pi * (50 + 90 * np.exp(-tt / 0.04)) * tt) * np.exp(-tt / 0.12)
def hat():
    n = int(sr * 0.05); tt = np.arange(n) / sr; return np.diff(rng.standard_normal(n), prepend=0) * np.exp(-tt / 0.012) * 0.5
def clap():
    n = int(sr * 0.2); tt = np.arange(n) / sr; return rng.standard_normal(n) * np.exp(-tt / 0.05) * 0.5
for b in range(int(DUR / beat)):
    tb = b * beat
    if tb < 0.2: continue
    place(mus, kick(), tb, 0.9 if b % 2 == 0 else 0.5)
    if b % 2: place(mus, clap(), tb, 0.35)
    place(mus, hat(), tb + beat / 2, 0.6)
    ch = prog[(b // 4) % 4]
    for k in range(2):
        tt = np.arange(int(sr * beat / 2)) / sr
        place(mus, np.sin(2 * np.pi * nt(ch[(b * 2 + k) % 3] + 12) * tt) * np.exp(-tt / 0.15) * 0.35, tb + k * beat / 2)
    tt = np.arange(int(sr * beat)) / sr
    place(mus, np.sin(2 * np.pi * nt(ch[0] - 24) * tt) * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.4) * 0.6, tb)
    if b % 4 == 0:
        tt = np.arange(int(sr * beat * 4)) / sr
        pad = sum(np.sin(2 * np.pi * nt(m) * tt) + 0.2 * np.sin(2 * np.pi * nt(m) * 1.004 * tt) for m in ch)
        place(mus, pad * np.minimum(1, tt / 0.6) * np.minimum(1, (beat * 4 - tt) / 0.3) * 0.12, tb)
mus *= np.minimum(1, t / 1.0) * np.minimum(1, np.maximum(0, DUR - t) / 1.5)
mus /= np.abs(mus).max()

# ---- outro: riser -> music cut -> impact ----
if c.get("riser_to"):
    T = c["riser_to"]; cut = int(T * sr)
    m = (t > T - 1.3) & (t < T); mus[m] *= np.linspace(1, 0.6, m.sum()); mus[cut:] = 0
    d = 1.3; tt = np.arange(int(sr * d)) / sr
    rise = sweep_noise(d, 0.01, 0.41, 2) * (tt / d) ** 2 + 0.4 * np.sin(2 * np.pi * np.cumsum(200 + 900 * (tt / d) ** 2) / sr) * (tt / d) ** 2
    place(sfx, rise, T - d, 0.45)
    n = int(sr * 2.8); tt = np.arange(n) / sr
    imp = np.sin(2 * np.pi * (45 + 120 * np.exp(-tt / 0.05)) * tt) * np.exp(-tt / 0.6) + 0.5 * rng.standard_normal(n) * np.exp(-tt / 0.04) \
        + np.convolve(rng.standard_normal(n) * np.exp(-tt / 0.9), np.ones(40) / 40, "same") * 0.15 \
        + sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 1.2) for f in [110, 164.8, 220, 261.6, 329.6]) * 0.12
    place(sfx, imp, T, 0.8)

sf.write("music.wav", mus * 0.9, sr)
sf.write("sfx.wav", sfx / (np.abs(sfx).max() + 1e-9) * 0.95, sr)
print("music.wav + sfx.wav written")
