"""Mezcla final: voz cercana al frente, música que respira y sonido directo. −16 LUFS, pico real < −1 dB."""
from motor import *
from tiempos import *
import pyloudnorm as pyln
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import lfilter
D = os.environ.get("TMP_AUDIO", "/tmp"); AQ = os.path.dirname(os.path.abspath(__file__)); SAL = os.environ.get("SALIDA", AQ + "/../public/audio/mezcla.wav")
met = pyln.Meter(SR); lufs = lambda x: met.integrated_loudness(x); db = lambda v: 10 ** (np.asarray(v, float) / 20)
def campana(x, f, g, q=1.):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w) / (2 * q); a0 = 1 + s / A
    return sosfilt(np.array([[(1+s*A)/a0, -2*c/a0, (1-s*A)/a0, 1, -2*c/a0, (1-s/A)/a0]]), x, axis=0)
def nivel(x, ms=12):
    m = (x ** 2).mean(1) if x.ndim == 2 else x ** 2; k = int(ms / 1000 * SR); c = np.cumsum(np.pad(m, (k, k), 'edge')); return np.sqrt(np.maximum((c[2*k:] - c[:-2*k]) / (2 * k), 1e-12))[:len(m)]
def suaviza(g, at, rel):
    h = SR // 1000; q = g[::h]; a, r = np.exp(-1 / at), np.exp(-1 / rel); y = q[0]; o = np.empty_like(q)
    for i, v in enumerate(q): c = a if v < y else r; y = c * y + (1 - c) * v; o[i] = y
    return np.interp(np.arange(len(g)), np.arange(len(q)) * h, o)
def compresor(x, um, rz, at=8, rel=90): return x * db(suaviza(np.minimum(0, (um - 20 * np.log10(nivel(x))) * (1 - 1 / rz)), at, rel))[:, None]
mus, fx = np.load(D + '/musica.npy').astype(float), np.load(D + '/efectos.npy').astype(float); L = len(mus)

# ── voz 1 «cercana», aprobada: cada frase en su lugar, sin alterar la interpretación ──
v, sr = sf.read(AQ + '/voces/voz-1-cercana.flac'); v = v if v.ndim == 1 else v.mean(1); assert sr == SR
n = 20 * np.log10(nivel(v, 20) / nivel(v, 20).max()); on = n > -38; i = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); tr = []
for a, b in zip(i[::2], i[1::2]):
    if tr and a - tr[-1][1] < .52 * SR: tr[-1][1] = b
    elif b - a > .06 * SR: tr.append([a, b])
print('sueltas', [(round(a / SR, 2), round(b / SR, 2)) for a, b in zip(i[::2], i[1::2])]); print('frases', [(round(a / SR, 2), round(b / SR, 2)) for a, b in tr]); assert len(tr) == 4
voz = np.zeros((L, 1)); FR = []
for (k, t), (a, b) in zip(VOZ.items(), tr):
    a, b = max(0, a - int(.06 * SR)), min(len(v), b + int(.16 * SR)); s = v[a:b].copy(); e = int(.03 * SR); s[:e] *= np.linspace(0, 1, e); s[-3 * e:] *= np.linspace(1, 0, 3 * e); j = int((t - .06) * SR); voz[j:j + len(s), 0] += s; FR.append((t, t + (b - a) / SR - .2))
voz = campana(filt(voz, 'high', 75), 240, -1.0, .8); voz = campana(voz, 3800, 1.0, .7); voz *= .1 / np.sqrt((voz[nivel(voz) > .02] ** 2).mean()); voz = compresor(voz, -19, 1.7, 14, 160)
est = np.repeat(voz, 2, 1); est = est + rev(est, ir(.38, .004, 6500, 7)) * .040 + rev(est, ir(1.7, .03, 5200, 8)) * .016
act = np.clip((20 * np.log10(nivel(voz, 60)) + 46) / 14, 0, 1); m = int(.35 * SR); act = maximum_filter1d(act, m, origin=-(m // 2 - 1)); act = maximum_filter1d(act, int(.5 * SR)); g = -suaviza(-suaviza(-act, 160, 160), 160, 650) * -1.   # baja y sube sin que se note
g = -np.abs(g)
def cede(x, gr, me, ag): lo = filt(x, 'low', 220, 1); hi = filt(x, 'high', 4500, 1); mi = x - lo - hi; return lo * db(g * gr)[:, None] + mi * db(g * me)[:, None] + hi * db(g * ag)[:, None]
est *= db(-16.6 - lufs(est[:N])); mus *= db(-17.5 - lufs(mus[int(17 * SR):int(24 * SR)]))
AUTO = env([(0, 3.0), (5, 1.5), (12, 1.5), (13.4, 2.5), (16.3, 2.5), (17.5, 1.5), (18.4, -3.8), (23.3, -4.0), (23.9, .5), (24.6, -2.2), (27.4, -2.2), (28.2, 1.5), (30, 2)], L)
AUTOF = env([(0, 0), (18.3, 0), (18.6, -3.5), (23.3, -3.5), (23.7, 0), (30, 0)], L)
m_, f_ = cede(mus * db(AUTO)[:, None], 3.0, 9.0, 7.0), cede(fx * db(17.5 + AUTOF)[:, None], 3.0, 7.5, 6.0); fon = m_ + f_; mez = fon + est
mez = filt(mez, 'high', 30); mez = compresor(mez, -14, 1.5, 30, 260); a = int(29.35 * SR); mez[a:N] *= np.cos(np.linspace(0, np.pi / 2, N - a))[:, None] ** 1.4; mez = mez[:N]
def limita(x, te=float(db(-1.6))):
    k = int(.005 * SR); p = np.abs(resample(x, len(x) * 2, axis=0)).reshape(-1, 2, 2).max((1, 2)); q = np.minimum(1, te / np.maximum(maximum_filter1d(p, 2 * k + 1), 1e-9)); r = np.exp(-1 / (.12 * SR)); q = np.minimum(q, 1 - lfilter([1 - r], [1, -r], 1 - q)); return x * uniform_filter1d(q, k)[:, None]
for _ in range(4): mez *= db(-16.0 - lufs(limita(mez)))
sal = limita(mez); os.makedirs(os.path.dirname(os.path.abspath(SAL)), exist_ok=True); sf.write(SAL, sal, SR, subtype='PCM_24'); sf.write(D + '/solo_voz.wav', est[:N], SR)
bd = lambda x: filt(x, 'band', [300, 4000]); eb, fb, xb = bd(est), bd(fon), bd(f_)
for a, b in FR: i, j = int(a * SR), int(b * SR); print(f'  voz {a:5.2f}–{b:5.2f}  sobre el fondo (300–4000 Hz): {20 * np.log10(eb[i:j].std() / fb[i:j].std()):4.1f} dB   (efectos aparte {20 * np.log10(eb[i:j].std() / xb[i:j].std()):4.1f})')
st = [lufs(sal[int(t * SR):int((t + 3) * SR)]) for t in np.arange(0, 27.1, 1)]; print('LUFS', round(lufs(sal), 2), 'pico real', round(tpdb(sal), 2), 'dB | corto plazo 3 s:', [round(x, 1) for x in st], '| limitador máx.', round(20 * np.log10(np.abs(mez).max() / db(-1.6)), 1))
