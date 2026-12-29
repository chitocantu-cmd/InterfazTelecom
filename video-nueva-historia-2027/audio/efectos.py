"""Sonido directo: grabaciones reales de dominio público (CC0, ver sonidos/FUENTES.md) sincronizadas con la animación."""
from motor import *
from tiempos import *
D = os.environ.get("TMP_AUDIO", "/tmp"); AQ = os.path.dirname(os.path.abspath(__file__)) + '/sonidos/'; S = TOMA
@functools.lru_cache(maxsize=None)
def cru(n): x, sr = sf.read(AQ + n + '.flac'); return x, sr
def clip(n, a=0, d=None, vel=1., lo=60, hi=None, ent=.004, sal=.05, eq=None):
    """Recorte normalizado a pico 1, con fundidos y filtro."""
    x, sr = cru(n); x = x[int(a * sr):int((a + d) * sr) if d else None]; y = shift(np.repeat(x[:, None], 2, 1), vel * sr / SR, int(len(x) / sr / vel * SR))[:, 0]; y = filt(y, 'high', lo); y = filt(y, 'low', hi) if hi else y
    i, j = max(1, int(ent * SR)), max(1, int(sal * SR)); y[:i] *= np.linspace(0, 1, i); y[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2; return y / (np.abs(y).max() + 1e-9)
db = lambda v: 10 ** (v / 20)
F_, AMB = Bus(), Bus()
def fx(t, y, g, pan=0.): F_.add(t, y, db(g), pan)
def cama(n, t0, t1, g, a=0, ent=.6, sal=.8, lo=120, hi=9000, pan=0., vel=1.):
    """Ambiente continuo; repite el fragmento con cruces si hace falta."""
    x, sr = cru(n); x = x[int(a * sr):]; y = filt(filt(shift(np.repeat(x[:, None], 2, 1), vel * sr / SR, int(len(x) / sr / vel * SR))[:, 0], 'high', lo), 'low', hi); L = int((t1 - t0) * SR); c = SR // 2; o = y[:L].copy()
    while len(o) < L: r = y[:L - len(o) + c].copy(); w = np.linspace(0, 1, c); o[-c:] = o[-c:] * (1 - w) ** .5 + r[:c] * w ** .5; o = np.concatenate([o, r[c:]])
    e = np.ones(L); i, j = int(ent * SR), int(sal * SR); e[:i] = np.sin(np.linspace(0, np.pi / 2, i)) ** 2; e[-j:] = np.cos(np.linspace(0, np.pi / 2, j)) ** 2; o /= np.sqrt((o ** 2).mean()) + 1e-9; AMB.add(t0, o * e, db(g), pan)
def soplo(t, d, g, f, pan=0., forma=1.):
    n = int(d * SR); y = filt(rng.standard_normal(n), 'band', f) * np.sin(np.linspace(0, np.pi, n)) ** forma; fx(t, y / np.abs(y).max(), g, pan)
def paso(t, g, pan=0., vel=1., k=0): fx(t, clip(('paso1', 'paso2')[k % 2], 0, None, vel * (1 + rng.normal(0, .04)), 70, 5200, .003, .08), g, pan)

# ── ambientes ──
r_ = np.cumsum(rng.standard_normal(N)); r_ = filt(filt(r_, 'high', 60), 'low', 420); r_ /= np.sqrt((r_ ** 2).mean())
AMB.add(0, r_[:, None] * env([(0, .35), (4.7, .4), (5.0, .9), (6.7, .9), (7.0, .15), (8.8, .15), (9.2, .6), (11.4, .6), (13.5, .8), (14.9, .6), (18, .5), (24, .4), (30, .3)], N)[:, None] * np.ones((1, 2)), db(-44))
cama('pajaros', 0, 5.3, -44, 0, .3, .9, 900, 9000, .35); cama('pajaros', 4.8, 7.0, -48, 9.5, .3, .3, 900, 9000, -.4); cama('pajaros', 23.6, 30, -48, 3, 1.2, .5, 900, 9000, .3); cama('pajaro_cerca', 24.6, 30, -52, 0, .8, .5, 900, 9000, -.5)
cama('grillos', 12.4, 18.6, -46, 0, 1.0, 1.0, 1800, 8000, -.2); cama('grillos', 14.7, 18.1, -47, 8, .5, .8, 1800, 8000, .5)
cama('fiesta', 18.2, 24.4, -41, 2, 1.0, 1.0, 180, 2400); 

# ── 1 · prepara sus herramientas y recibe la estrella ──
fx(.62, clip('caja', 2.62, .16, 1.0, 200, 8000), -30, -.35); fx(1.12, clip('caja', 2.48, .30, .92, 160, 8500), -23, -.35); fx(1.60, clip('tapa', .76, .55, 1.55, 90, 5200, .004, .3), -23.5, -.35); fx(1.62, clip('golpe', 0, .4, 1.1, 50, 1400), -25, -.35); fx(1.76, clip('broche', .68, .12, .8, 300, 7000), -23, -.35)
soplo(1.72, .55, -37, [500, 3800], -.2); [paso(1.25 + .25 * k, -27 - (k == 0) * 4, .45 - .06 * k, 1.45, k) for k in range(4)]
for t, g in ((2.95, -36), (3.42, -32), (3.52, -35), (4.02, -33), (4.12, -36)): soplo(t, .13, g, [2800, 9500], .1, .6)      # papel de la estrella
paso(4.20, -31, .3, 1.5, 0); paso(4.62, -33, .3, 1.5, 1); fx(3.86, clip('risita', .20, .55, 1.0, 250, 7000, .02, .2), -25, .3); fx(4.22, clip('golpe', 0, .3, 1.3, 60, 900), -30, -.1); soplo(4.80, .42, -33, [900, 7000], 0., .8)      # la estrella se abre

# ── 2 · azotea ──
for k, t in enumerate((S[2] + .10, S[2] + .36, S[2] + .62)): fx(t, clip('matraca', .0, .13, .95 + .03 * k, 300, 9000), -24 - k, .1)
soplo(S[2] + .62, .55, -36, [250, 1100], .25, .7); fx(S[2] + 1.16, clip('tapa', 3.42, .5, 1.25, 120, 4200, .002, .35), -25, .25); cama('jadeo', S[2] + .4, S[3] + .1, -44, 1.0, .3, .2, 300, 6000, .5); fx(S[2] + 1.42, clip('ladrido', 1.19, .55, 1.12, 150, 6000, .003, .3), -28, .5)
# ── 3 · sala de juntas ──
fx(S[3] + .46, clip('broche', 1.02, .10, 1.1, 400, 8000), -25, .3); fx(S[3] + .60, clip('broche', .68, .10, .6, 150, 3000), -28, 0.)
for f, t, g in ((880, .64, -30), (1174.7, .76, -31)): n = int(1.1 * SR); q = np.arange(n) / SR; fx(S[3] + t, np.sin(2 * np.pi * f * q) * np.exp(-q * 5) * np.minimum(1, q / .01), g, .05)
soplo(S[3] + 1.15, 1.05, -35, [200, 1500], 0., 1.6)
# ── 4 · escenario y saludo ──
for k in range(6): fx(S[4] + .42 + .13 * k, clip('golpe', 0, .35, .9 + .03 * k, 60, 2200), -23, -.6 + .24 * k); fx(S[4] + .43 + .13 * k, clip('broche', .68, .08, .55, 200, 3500), -29, -.6 + .24 * k)
fx(S[4] + 1.20, clip('golpe', 0, .22, 1.5, 120, 1800), -27, 0.); soplo(S[4] + 1.12, .22, -36, [400, 2600]); cama('aplauso', S[4] + 1.05, S[5] + .35, -36, 1.8, .45, .5, 220, 6500)
# ── 5 · guarda, apaga y sale ──
fx(S[5] + .29, clip('tapa', .76, .5, 1.6, 90, 4800, .002, .3), -23, -.35); fx(S[5] + .42, clip('broche', .68, .12, .8, 300, 7000), -27, -.35); fx(S[5] + .60, clip('palanca', 1.60, .40, .85, 70, 4000, .004, .25), -26, .3)
for k, t in enumerate((.72, .89, 1.06)): fx(S[5] + t, clip('golpe', 0, .4, .80 - .04 * k, 45, 1500), -24.5, (-.5, 0, .5)[k]); fx(S[5] + t, clip('broche', 1.02, .08, .5, 200, 3000), -29, (-.5, 0, .5)[k])
n = int(1.35 * SR); q = np.arange(n) / SR; z = sum(np.sin(2 * np.pi * f * q) / k for k, f in enumerate((120, 240, 360), 1)) * np.interp(q, [0, .1, .72, .9, 1.06, 1.2, 1.35], [0, 1, 1, .6, .3, 0, 0]); fx(S[5], z / 2, -42)
fx(S[5] + 1.24, clip('broche', .68, .10, .7, 200, 4000), -28); fx(S[5] + 1.31, clip('caja', 2.55, .22, 1.1, 200, 7000), -29, -.3); [paso(S[5] + 1.52 + .32 * k, -25 - 2.5 * k, -.35 - .15 * k, 1., k) for k in range(3)]
soplo(S[7], .36, -36, [500, 4200], 0., .8)
# ── 6 · la ciudad se ilumina ──
fx(S[6] + .35, clip('lejano', .12, 1.0, 1., 300, 1700, .02, .3), -39, -.6)
# ── 7 · el regreso a casa ──
fx(S[7] - .30, clip('puerta', 1.60, 1.15, 1.1, 120, 5000, .05, .35), -24, .35); [paso(S[7] + .02 + .30 * k, -22, -.6 + .2 * k, .97, k) for k in range(3)]
fx(S[7] + .615, clip('caja', 2.50, .32, .85, 120, 6000), -25, -.55); fx(S[7] + .61, clip('golpe', 0, .4, .9, 50, 1300), -23, -.55); [paso(S[7] + .16 + .162 * k, -26, .45 - .06 * k, 1.5, k) for k in range(5)]
fx(S[7] + .30, clip('risa', 1.02, .62, 1.06, 260, 7000, .03, .2), -24, .35); fx(S[7] + .10, clip('ladrido', 1.19, .5, 1.12, 150, 6000, .003, .3), -29, .5); fx(S[7] + 1.24, clip('golpe', 0, .35, 1.15, 50, 800), -22, -.1); soplo(S[7] + 1.18, .40, -31, [350, 2600], -.1, .8); soplo(S[7] + 1.9, .5, -40, [350, 2200], -.1)
cama('jadeo', S[7] + 1.5, S[8] + .3, -49, 3.0, .4, .4, 300, 6000, .5)
# ── 8 · fuegos artificiales, a la distancia ──
for k, (t0, x, r) in enumerate(COHETES):
    t = S[8] + t0 + .10; p = float(np.clip(x / 110, -.8, .8)); g = -21 + 9 * np.log10(r / 30) * 2; hi = 1500 + 40 * r
    if t0 > 0 and k % 2: fx(t - .62, clip('silbido', 5.88, .46, .8, 700, 4500, .1, .2), -38, p)
    if t > S[8] - .2: y = clip(('cohete1', 'cohete2')[k % 2], 0, None, .92 + .03 * (k % 5), 42, hi, .003, .5); fx(t, y, g, p * .8)
    if r > 27: m_ = int(1.5 * SR); c = np.zeros(m_); i = (rng.beta(1.6, 2.6, 80) * (m_ - 400)).astype(int); c[i] = rng.uniform(.2, 1, 80); c = filt(np.convolve(c, np.exp(-np.arange(300) / 40) * rng.standard_normal(300))[:m_], 'band', [1800, 8000]); fx(t + .45, c / np.abs(c).max(), -33, p * .8)
fx(S[8] + .55, clip('hurra', .15, 3.4, .97, 250, 2600, .5, 1.2), -36, -.3)
# ── 9 · primer amanecer ──
fx(28.05, clip('ladrido', 1.19, .55, 1.1, 150, 5500, .003, .3), -34, -.4); fx(28.65, clip('risita', .20, .55, 1.0, 250, 6000, .02, .2), -34, .3)

h1, h2 = ir(.7, .006, 5200, 21), ir(1.9, .03, 3800, 22); w = env([(0, .10), (17.7, .10), (18.0, .45), (24, .40), (24.6, .1), (34, .1)])[:, None]
sal = F_.x + rev(F_.x, h1) * .10 + rev(F_.x, h2) * w * .5 + AMB.x
if __name__ == '__main__':
    np.save(D + '/efectos.npy', sal.astype(np.float32)); sf.write(D + '/efectos.wav', sal[:N] / np.abs(sal).max() * .8, SR); print('efectos por segundo dB:', [int(round(20 * np.log10(np.sqrt((sal[int(s * SR):int((s + 1) * SR)] ** 2).mean()) + 1e-9))) for s in range(30)])
