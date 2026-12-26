"""Motor de audio: muestreador orquestal (VSCO-2 CE, CC0), síntesis, reverberación y mezcla."""
import glob, os, re, functools
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample

SR = 48000
DUR = 28.5
N = int(SR * DUR)
LIB = os.environ.get("VSCO", "/home/user/sgossner/vsco-2-ce")
PC = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
rng = np.random.default_rng(2027)

def midi(n):
    m = re.match(r'([A-G]#?)(-?\d)$', n.replace('Bb','A#').replace('Eb','D#').replace('Ab','G#').replace('Db','C#').replace('Gb','F#'))
    return PC[m[1]] + 12 * (int(m[2]) + 1)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def filt(x, kind, f, order=2, zero=False):
    s = butter(order, np.clip(np.array(f, float) / (SR / 2), 1e-5, .999), kind, output='sos')
    return (sosfiltfilt if zero else sosfilt)(s, x, axis=0)

@functools.lru_cache(maxsize=None)
def load(path):
    x, sr = sf.read(path, always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    m = np.abs(x).max(1); on = int(np.argmax(m > .06 * m.max()))
    x = x[max(0, on - int(.004 * sr)):]
    return x.astype(np.float64), sr

def shift(x, ratio, n):
    """Lee x con un paso `ratio` (interpolación cúbica suficiente para ±2 semitonos)."""
    p = np.arange(n) * ratio; p = p[p < len(x) - 3]; i = p.astype(int); f = (p - i)[:, None]
    i = np.maximum(i, 1); a, b, c, d = x[i-1], x[i], x[i+1], x[i+2]
    return b + .5 * f * (c - a + f * (2*a - 5*b + 4*c - d + f * (3*(b - c) + d - a)))

class Inst:
    """Carpeta de muestras → zonas por altura; normaliza el nivel de cada muestra."""
    def __init__(s, folder, off, layer=None, name=None, dec=False):
        s.z = {}; s.k = 0; s.dec = dec
        for f in sorted(glob.glob(f"{LIB}/{folder}/*.wav")):
            b = os.path.basename(f)
            m = re.search(name or r'_([A-G]#?)(-?\d)(?=[_.])', b)
            if not m or (layer and not re.search(layer, b)): continue
            s.z.setdefault(PC[m[1]] + 12 * (int(m[2]) + off), []).append(f)
        assert s.z, folder
    def note(s, m, dur, vel=1., rel=.25, att=.0, tune=0.):
        k = min(s.z, key=lambda q: (abs(q - m), q)); fs = s.z[k]; f = fs[s.k % len(fs)]; s.k += 1
        x, sr = load(f); r = 2 ** ((m + tune / 100 - k) / 12) * sr / SR
        n = int((dur + rel) * SR); y = shift(x, r, n)
        ref = np.sqrt((y[int(.0*SR):int(min(dur, .6) * SR) + 1] ** 2).mean()) + 1e-6
        y = y * (.12 / ref) * vel
        e = np.ones(len(y))
        if att: a = min(int(att * SR), len(e)); e[:a] *= np.sin(np.linspace(0, np.pi/2, a)) ** 2
        r0 = min(int(dur * SR), len(e)); e[r0:] *= np.cos(np.linspace(0, np.pi/2, len(e) - r0)) ** 2 if len(e) > r0 else 1
        return y * e[:, None]

def one(path, gain=1., speed=1., dur=None, norm=True):
    x, sr = load(f"{LIB}/{path}"); n = int((dur or 60) * SR); y = shift(x, speed * sr / SR, min(n, int(len(x) / speed * SR / sr) + 1))
    if norm: y = y / (np.abs(y).max() + 1e-9)
    if dur: f = min(len(y), int(.05 * SR)); y = y.copy(); y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y * gain

class Bus:
    def __init__(s, n=N + 4 * SR): s.x = np.zeros((n, 2))
    def add(s, t, y, g=1., pan=0.):
        if y.ndim == 1: y = np.stack([y, y], 1)
        i = int(round(t * SR)); j0 = max(0, -i); i = max(i, 0); y = y[j0:]
        n = min(len(y), len(s.x) - i)
        if n <= 0: return
        l, r = np.cos((pan + 1) * np.pi / 4) * 2 ** .5, np.sin((pan + 1) * np.pi / 4) * 2 ** .5
        s.x[i:i+n] += y[:n] * np.array([l, r]) * g

def ir(t60=2.6, pre=.018, bright=7500, seed=1):
    r = np.random.default_rng(seed); n = int(t60 * 1.15 * SR); t = np.arange(n) / SR
    x = r.standard_normal((n, 2)); hi = filt(x, 'low', bright); lo = filt(x, 'low', 1400)
    y = lo * np.exp(-6.9 * t / t60)[:, None] * 1.7 + (hi - lo) * np.exp(-6.9 * t / (t60 * .55))[:, None]
    y = filt(y, 'high', 140); y *= np.minimum(1, t / .012)[:, None]
    for k in range(14):
        d = int((.007 + .055 * r.random()) * SR); y[d, r.integers(2)] += r.choice([-1, 1]) * (9 - .5 * k)
    y = np.concatenate([np.zeros((int(pre * SR), 2)), y]); return y / np.sqrt((y ** 2).sum(0))

def rev(x, h): return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)

def env(points, n=None, curve=1.):
    """Envolvente lineal por tramos [(t, v), …] a frecuencia de audio."""
    t, v = zip(*points); return np.interp(np.arange(n or N + 4 * SR) / SR, t, v) ** curve

def adsr(n, a, d, s, r):
    t = np.arange(n) / SR; L = n / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    return e * np.clip((L - t) / max(r, 1e-4), 0, 1)

def saw(f, n, ph=0.):
    """Diente de sierra PolyBLEP; f escalar o vector."""
    dt = np.broadcast_to(np.asarray(f, float) / SR, (n,)); p = (np.cumsum(dt) + ph) % 1; y = 2 * p - 1
    a = p < dt; u = p[a] / dt[a]; y[a] -= u + u - u * u - 1
    b = p > 1 - dt; u = (p[b] - 1) / dt[b]; y[b] -= u * u + u + u + 1
    return y

def supersaw(m, dur, voices=6, det=14, cut=3000, a=.02, r=.3):
    n = int((dur + r) * SR); y = np.zeros((n, 2))
    for k in range(voices):
        c = (k / (voices - 1) - .5) * 2; s = saw(hz(m + c * det / 100), n, rng.random()); p = c * .8 * (-1) ** k
        y += np.stack([s * (1 - p) / 2, s * (1 + p) / 2], 1)
    y = filt(y / voices, 'low', cut); return y * adsr(n, a, 9, 1, r)[:, None]

def tpdb(x): return 20 * np.log10(np.abs(resample(x, len(x) * 4, axis=0)).max() + 1e-12)
