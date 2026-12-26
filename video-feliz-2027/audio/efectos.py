"""Diseño sonoro sincronizado con public/scene/cam.json (cuenta, impacto, fuegos y barras del logotipo)."""
import json
from motor import *
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../public/scene/cam.json")))
P = "Percussion/"; fx, seco = Bus(), Bus()          # fx → sala grande; seco → casi directo
T = lambda d: np.arange(int(d * SR)) / SR
ruido = lambda d: rng.standard_normal((int(d * SR), 2))
def barrido(x, f0, f1, q=.7, bloques=64):
    """Paso banda con frecuencia que viaja (bloques solapados)."""
    n = len(x); h = n // bloques; w = np.hanning(2 * h)[:, None]; y = np.zeros_like(x)
    for k in range(-1, bloques):
        a, b = max(0, k * h), min(n, (k + 2) * h); f = f0 * (f1 / f0) ** np.clip((k + 1) / bloques, 0, 1)
        s = filt(x[a:b], 'band', [f * (1 - q / 2), min(f * (1 + q), SR * .45)]); y[a:b] += s * w[(a - k * h):(a - k * h) + b - a]
    return y
def whoosh(t, d, f0, f1, g, pico=.6, pan0=-.7, pan1=.7):
    y = barrido(ruido(d), f0, f1); u = np.linspace(0, 1, len(y)); e = np.where(u < pico, (u / pico) ** 2.4, ((1 - u) / (1 - pico)) ** 1.6)
    p = pan0 + (pan1 - pan0) * u; y = y * e[:, None] * np.stack([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)], 1); y /= np.abs(y).max()
    fx.add(t - pico * d, y, g)
def cristal(t, m, g, pan=0., d=1.1):
    u = T(d); f = hz(m); y = sum(a * np.sin(2 * np.pi * f * r * u + rng.random() * 6) * np.exp(-u / (d * c)) for r, a, c in ((1, 1, .28), (2.01, .45, .16), (3.02, .25, .10), (5.43, .12, .05)))
    fx.add(t, y * np.minimum(1, u / .001), g, pan)
def dato(t, g, pan, m=84):                           # pulso digital: dos saltos muy cortos
    u = T(.07); f = hz(m) * np.where(u < .022, 1, 1.5); y = np.sin(2 * np.pi * np.cumsum(f) / SR + 1.4 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)) * np.exp(-u / .018)
    fx.add(t, filt(y, 'high', 900), g, pan)
def zip_(t, d, m0, m1, g, pan=0.):                   # pulso de luz que recorre la fibra
    u = T(d); f = hz(m0) * (hz(m1) / hz(m0)) ** (u / d); y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * u / d) ** 1.5
    n = barrido(ruido(d), hz(m0) * 2, hz(m1) * 3, .5); n /= np.abs(n).max(); fx.add(t, y[:, None] * .5 + n[:len(y)] * .6, g, pan)
def boom(t, g, f0=95, f1=34, dec=.55, d=2.2, ruid=.5):
    u = T(d); f = f1 + (f0 - f1) * np.exp(-u / .06); y = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u / dec)); n = filt(ruido(d), 'low', 420) * np.exp(-u / .16)[:, None]
    seco.add(t, y, g); fx.add(t, n / np.abs(n).max(), g * ruid)

pentaC = [M for k in (84, 96) for M in (k, k + 2, k + 4, k + 7, k + 9)]; pentaD = [m + 2 for m in pentaC]
# 0–3.5 · se encienden las partículas y la fibra del 2026
whoosh(1.15, 2.2, 300, 5200, .16, .55, -.5, .5)
for k in range(64):
    t = 3.4 * rng.random() ** .85; cristal(t, rng.choice(pentaC) + 12 * (rng.random() < .3), .010 + .014 * rng.random(), rng.uniform(-.9, .9), .7)
for k in range(18): dato(.3 + k * .17 + .03 * rng.random(), .028, rng.uniform(-.8, .8), rng.choice([72, 79, 84, 91]))
zip_(1.45, .55, 60, 84, .11, -.4); zip_(2.45, .55, 64, 88, .10, .4)
# 3.5–9 · vuelo a través del cero y conexiones que encienden la ciudad
whoosh(3.92, 1.7, 240, 3400, .60, .55, -.2, .2); boom(3.92, .30, 70, 38, .35, 1.2, .3)
for t, a, b, p in ((4.5,57,81,-.7),(5.0,60,84,.7),(5.5,64,88,-.5),(6.0,60,84,.5),(6.5,64,88,-.8),(7.0,67,91,.8),(7.5,62,86,-.4),(8.0,67,91,.4),(8.5,71,95,0)): zip_(t - .12, .42, a, b, .115, p)
for k in range(44): dato(4.4 + k * .1035, .020 + .010 * (k % 4 == 0), rng.uniform(-.9, .9), rng.choice([79, 84, 88, 91, 96]))
for t in (4.62, 5.12, 5.62, 6.12, 6.62, 7.12, 7.62, 8.12): cristal(t, rng.choice(pentaC), .035, rng.uniform(-.7, .7), 1.2)
whoosh(9.0, 1.3, 500, 4200, .34, .6, .6, -.6)
# 9–13.2 · el 2026 se deshace, 3 · 2 · 1
for k in range(150): cristal(9.05 + 1.5 * rng.random() ** 1.4, rng.choice(pentaC) + 12 * (rng.random() < .5), .006 + .012 * rng.random(), rng.uniform(-1, 1), .45)
g = ruido(1.6) * (rng.random((int(1.6 * SR), 1)) < .004) ; g = filt(g, 'high', 3000); g *= np.linspace(1, .1, len(g))[:, None]; fx.add(9.0, g / np.abs(g).max(), .10)
tick = one(P + "Triangle6-Hit_v2_rr1_Sum.wav") if os.path.exists(f"{LIB}/{P}Triangle6-Hit_v2_rr1_Sum.wav") else None
anv = one(P + "Anvil_Hit1_v2_Sum.wav", dur=1.6)
for k, t in enumerate(S["beats"]):
    whoosh(t, .62, 380, 5200, .30 + .06 * k, .82, (-.7, .7, -.4)[k], 0); boom(t, .62 + .10 * k, 110 + 10 * k, 40, .42, 1.6, .55); fx.add(t, anv, .085 + .02 * k, 0)
    m = (69, 71, 73)[k]
    for j, h in enumerate((0, 7, 12, 19)): cristal(t + .004 * j, m + 12 + h, .075, (-.4, .4, -.15, .15)[j], 1.6)
    for j in range(26): cristal(t + .5 + .42 * rng.random(), rng.choice(pentaD), .008, rng.uniform(-.9, .9), .35)
    if k < 3: dato(t + .5, .06, 0, 84 + 2 * k)
u = T(1.75); f = 180 * (3200 / 180) ** ((u / 1.75) ** 1.5)       # tensión hacia el cero
y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + saw(f * .5, len(u)) * .12) * (u / 1.75) ** 2.6; fx.add(11.45, y, .22)
n = barrido(ruido(2.6), 260, 7600, .8); n *= np.linspace(0, 1, len(n))[:, None] ** 2.6; fx.add(10.62, n / np.abs(n).max(), .30)
u = T(.34); f = 900 * np.exp(-u / .12) + 40; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / .34) ** .8; seco.add(13.14, y, .09)   # implosión
# 13.5 · nace el 2027
boom(13.5, 1.05, 170, 31, .95, 3.4, .8); boom(13.505, .5, 260, 55, .25, 1., .6)
c = filt(ruido(1.6), 'high', 2200) * np.exp(-T(1.6) / .30)[:, None]; fx.add(13.5, c / np.abs(c).max(), .34)
whoosh(13.92, 1.5, 6000, 420, .30, .22, 0, 0)
for j, m in enumerate((74, 78, 81, 86, 90, 93, 98)): cristal(13.5 + .012 * j, m, .085, (-1) ** j * .12 * j, 2.8)
for k in range(130): cristal(13.55 + 3.2 * rng.random() ** 1.5, rng.choice(pentaD) + 12 * (rng.random() < .4), .006 + .014 * rng.random(), rng.uniform(-1, 1), .6)
# fuegos artificiales: silbido, estallido y crepitar en su posición y a su distancia
for q in S["fireworks"]:
    t, (x, y, z), s = q["t"], q["p"], q["s"]; pan = float(np.clip(x / 26, -.9, .9)); a = .20 * s ** .8 * (1 if t < 21.2 else .55) * (1.15 if abs(t - 13.6) > .5 else .6)
    lej = float(np.clip((y - 10) / 80, 0, .8)); u = T(1.5)
    n = filt(ruido(1.5), 'low', 900 - 600 * lej) * np.exp(-u / (.10 + .10 * lej))[:, None]; b = np.sin(2 * np.pi * np.cumsum(44 + 70 * np.exp(-u / .03)) / SR) * np.exp(-u / .16)
    seco.add(t + .015, n / np.abs(n).max() * .7 + b[:, None] * .7, a * .62, pan * .8); fx.add(t + .015, n / np.abs(n).max(), a * .8, pan)
    if 14.3 < t < 21.2:
        d = .55; h = T(d); w = np.sin(2 * np.pi * np.cumsum(1500 + 1500 * (h / d) + 40 * np.sin(2 * np.pi * 21 * h)) / SR) * np.sin(np.pi * h / d) ** 2; fx.add(t - .72, w, .012 * s, pan)
    dens = {"gold": .0030, "white": .0024}.get(q["c"], .0011); L = 1.5 if q["k"] != "peony" else 1.1
    g = ruido(L) * (rng.random((int(L * SR), 2)) < dens); g = filt(g, 'band', [2600, 11000]); h = T(L); g *= (np.minimum(1, h / .16) * np.exp(-h / (L * .36)))[:, None]
    fx.add(t + .16, g / (np.abs(g).max() + 1e-9), a * .42, pan)
# 21.2 · los cohetes se convierten en las barras del logotipo
whoosh(21.2, 1.5, 300, 4600, .42, .62, -.8, .8)
for k in range(11):
    t = S["bar_t0"] + .045 * k; p = -.6 + .12 * k; zip_(t - .34, .40, 62 + k, 86 + k, .045, p); dato(t, .060, p, [74,76,78,81,83,86,88,90,93,95,98][k])
boom(21.75, .30, 80, 36, .5, 1.8, .3)
whoosh(22.55, .9, 900, 7800, .13, .6, -.7, .7)
for k in range(46): cristal(22.2 + 5.6 * rng.random(), rng.choice(pentaD), .005 + .010 * rng.random(), rng.uniform(-.9, .9), .8)
for j, m in enumerate((74, 81, 86, 90)): cristal(25.5 + .03 * j, m, .040, (-1) ** j * .3, 2.4)

if __name__ == "__main__":
    h = ir(3.4, .03, 8500, 5); w = rev(fx.x + .35 * seco.x, h) * .30; e = np.ones(len(w)); i0, i1 = int(13.22 * SR), int(13.5 * SR); e[i0:i1] = np.linspace(1, .0, i1 - i0) ** 2
    y = filt(fx.x, 'high', 45) + seco.x + w * e[:, None]; d = os.environ.get("TMP_AUDIO", "/tmp")
    np.save(d + "/efectos.npy", y.astype(np.float32)); sf.write(d + "/efectos.wav", y[:N] / np.abs(y).max() * .9, SR); print("pico", np.abs(y).max())
