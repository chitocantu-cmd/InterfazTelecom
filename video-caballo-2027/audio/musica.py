"""«Que comience el espectáculo»: tema original, electrónico y cinematográfico. 120 BPM, re menor → fa mayor.
Todos los golpes caen en los tiempos de src/util.ts. Uso: python3 musica.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__)); import numpy as np, soundfile as sf, pyloudnorm as pln
from motor import *
AQ = os.path.dirname(os.path.abspath(__file__)); L = N + 4 * SR
bat, baj, arm, mel, fx, gen = (Bus() for _ in range(6)); T = lambda d: np.arange(int(d * SR)) / SR
real = lambda f: load(f"{AQ}/sonidos/{f}.flac")[0]

# —— sonidos sintetizados
def kick(v=1.):
    t = T(.34); f = 47 + 95 * np.exp(-t * 34) + 70 * np.exp(-t * 160); return v * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * np.minimum(1, t / .0015) + .07 * filt(rng.standard_normal(len(t)), 'band', (1500, 5000)) * np.exp(-t * 190))
def palma(v=1.):
    t = T(.28); n = filt(rng.standard_normal((len(t), 2)), 'band', (900, 5200)); e = sum(np.where(t > d, np.exp(-(t - d) * k), 0) for d, k in ((0, 130), (.011, 130), (.022, 20))); return v * n * e[:, None] * .5
def hat(v=1., d=.05): t = T(d * 4); return v * filt(rng.standard_normal((len(t), 2)), 'band', (7000, 13500)) * np.exp(-t / d)[:, None] * .35
def impacto(v=1., d=2.2):
    t = T(d); f = 34 + 52 * np.exp(-t * 7); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.3) * np.minimum(1, t / .004); n = filt(rng.standard_normal((len(t), 2)), 'low', 1900) * (np.exp(-t * 4.5) * np.minimum(1, t / .006))[:, None] * .5; return v * (s[:, None] * .95 + n)
def sube(d, v=1., f0=300, f1=7500):
    n = int(d * SR); x = rng.standard_normal((n, 2)); u = np.linspace(0, 1, n); y = np.zeros((n, 2)); B = 24
    for k in range(B):
        a, b = int(n * k / B), min(n, int(n * (k + 1) / B) + 900); f = f0 * (f1 / f0) ** (k / B); s = filt(x[max(0, a - 400):b], 'band', (f * .7, f * 1.35))[a - max(0, a - 400):]; w = np.ones(len(s)); m = min(900, len(s) // 2); w[:m] = np.linspace(0, 1, m); w[-m:] = np.linspace(1, 0, m); y[a:b] += s * w[:, None]
    return v * y * (u ** 2.2)[:, None]
def tono(d, m0, m1, v=1.):
    n = int(d * SR); u = np.linspace(0, 1, n); f = hz(m0 + (m1 - m0) * u ** 1.4); y = np.stack([saw(f, n), saw(f * 1.008, n, .4)], 1); return v * filt(y, 'low', 3200) * (u ** 1.8)[:, None] * .22
def pluck(m, d=.22, cut=2600, v=1.):
    n = int(d * 2.2 * SR); t = np.arange(n) / SR; y = sum(saw(hz(m + c), n, rng.random()) for c in (-.07, .07)) * .5; lo = filt(y, 'low', cut * .35); return v * (lo + (filt(y, 'low', cut) - lo) * np.exp(-t * 17)) * np.exp(-t / d * 1.6) * np.minimum(1, t / .002)
def bajo(m, d, v=1., cut=420):
    n = int(d * SR); s = saw(hz(m), n) * .5 + np.sin(2 * np.pi * hz(m) * np.arange(n) / SR) * .8; return v * filt(s, 'low', cut) * adsr(n, .006, .25, .6, .04)
def tambor(m, v=1.):
    t = T(.5); f = hz(m) * (1 + .6 * np.exp(-t * 28)); return v * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + .22 * filt(rng.standard_normal(len(t)), 'band', (400, 2600)) * np.exp(-t * 60))
def casco(v=1.): t = T(.12); return v * (filt(rng.standard_normal(len(t)), 'band', (650, 1500)) * np.exp(-t * 55) * 1.1 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 70) * .5)
def rele(v=1.):  # encendido de un reflector
    x = real('palanca')[:int(.22 * SR)]; x = x / np.abs(x).max(); t = T(.5); b = np.sin(2 * np.pi * (62 * t)) * np.exp(-t * 11) * np.minimum(1, t / .003); y = np.stack([b, b], 1) * .8; y[:len(x)] += x * np.linspace(1, 0, len(x))[:, None] * .35; return v * y

# —— 0–4: se enciende el escenario
rm = [(-12, 0), (0, .2), (7, .2)]
arm.add(0, supersaw(38, 4, cut=420, a=1.2, r=.1), .5); arm.add(0, supersaw(45, 4, cut=600, a=1.6, r=.1), .3, .3); arm.add(1, supersaw(62, 3, cut=900, a=1.5, r=.1), .2, -.3); arm.add(2, supersaw(65, 2, cut=1500, a=1.0, r=.1), .17, .3)
for t, v in ((.3, .9), (.85, .6), (1.0, .55), (1.5, .8), (2., .9), (2.5, .5)): fx.add(t, rele(v), .5, rng.uniform(-.4, .4))
for t in np.arange(1, 4, .5): bat.add(t, kick(.42 + .1 * (t >= 2)), .7)
fx.add(.95, impacto(.55, 1.8)); fx.add(2., impacto(.6, 1.8)); fx.add(2., sube(2., .5, 400, 6500))
NR = [62, 69, 74, 77, 74, 69, 77, 81]
for i in range(16): mel.add(2 + i * .125, pluck(NR[i % 8], .2, 500 + i * 190, .25 + .03 * i), .5, .5 * (-1) ** i)

# —— 4–8 y 12–21: ritmo completo
AC = {4: (38, (62, 65, 69)), 5: (34, (62, 65, 70)), 6: (41, (60, 65, 69)), 7: (36, (60, 64, 67)),
      12: (34, (62, 65, 70, 74)), 13: (41, (60, 65, 69, 72)), 14: (36, (60, 64, 67, 72)), 15: (38, (62, 65, 69, 74)), 16: (34, (62, 65, 70, 74)), 17: (41, (60, 65, 69, 77)), 18: (36, (60, 64, 67, 76)), 19: (38, (62, 65, 69, 77)), 20: (34, (62, 65, 70, 77))}
for s, (b, ac) in AC.items():
    gran = s >= 12; gal = s == 16
    for k in range(2):
        if not gal: bat.add(s + k * .5, kick(1.), .95)
        bat.add(s + k * .5 + .25, hat(.8, .06), .55, .15)
        for q in (.125, .375): bat.add(s + k * .5 + q, hat(.4, .025), .5, -.3)
    if not gal: bat.add(s + .5, palma(.9), .62)
    for k in range(8):
        if k % 4: baj.add(s + k * .125, bajo(b + (12 if k % 4 == 2 and gran else 0), .12, .8, 620 if gran else 480), .55)
        else: baj.add(s + k * .125, bajo(b, .12, .9), .5)
    if gran:
        cut = 1500 if gal else 4200
        for m in ac: arm.add(s, supersaw(m, .96, 6, 13, cut, .008, .09), .17, 0); 
        arm.add(s, supersaw(b + 12, .96, 4, 8, 900, .01, .08), .16)
    else:
        for h in (0, .375, .75):
            for m in ac: arm.add(s + h, supersaw(m, .16, 5, 12, 1500 + 500 * (s - 4), .005, .1), .15)
        for k in range(8): mel.add(s + k * .125, pluck((ac * 3)[k % 3] + 12 * (1 + (k % 4 == 3)), .18, 2600, .55), .36, .55 * (-1) ** k)
for t in (4, 5, 6, 7): fx.add(t, impacto(.34, .9))
fx.add(7, sube(1, .45, 600, 8000)); fx.add(3.5, sube(.5, .3, 900, 7000))
for i in range(4): bat.add(7.5 + i * .125, tambor(45 - 2 * i, .7), .45, .4 - .25 * i)

# —— 8–11.5: cuenta regresiva
for i, t in enumerate((8, 9, 10)):
    fx.add(t, impacto(.85 + .05 * i, 1.6)); bat.add(t, kick(1.), .8)
    for m in ((38, 50, 57), (38, 50, 58), (38, 50, 61, 64))[i]: arm.add(t, supersaw(m, .95 if i < 2 else 1.45, 6, 15, 900 + 500 * i, .006, .12), .25)
    mel.add(t, pluck(74 + [0, 1, 7][i], .7, 5000, 1.), .42); mel.add(t, pluck(86 + [0, 1, 7][i], .6, 6000, .6), .32)
for t in np.arange(8, 11.5, .5): fx.add(t, casco(.5), .35, .3); fx.add(t + .25, casco(.3), .3, -.3)
t = 8.5
while t < 11.48:
    u = (t - 8.5) / 3; bat.add(t, palma(.22 + .42 * u ** 1.6), .55, .12); t += .25 if t < 9.5 else .125 if t < 10.75 else .0625
fx.add(8, tono(3.48, 50, 74, .8)); fx.add(8.5, sube(2.98, .75, 300, 9000))
# silencio: aliento invertido y una chispa de campanilla
x = impacto(1., 1.6)[::-1][-int(.42 * SR):]; fx.add(11.58, filt(x, 'high', 160) * np.linspace(0, 1, len(x))[:, None] ** 2, .42)
mel.add(11.56, pluck(93, .5, 7000, .5), .3); mel.add(11.78, pluck(98, .5, 7000, .4), .28)

# —— 12: 2027
fx.add(12, impacto(1.1, 2.6)); fx.add(17, impacto(.9, 2.2)); fx.add(21, impacto(1., 2.6)); fx.add(14, impacto(.35, 1)); fx.add(13, impacto(.4, 1))
ME = [(12, 74, .25), (12.25, 77, .25), (12.5, 82, .375), (12.875, 81, .375), (13.25, 77, .25), (13.5, 81, .25), (13.75, 84, .25), (14, 79, .375), (14.375, 76, .375), (14.75, 79, .25), (15, 81, .375), (15.375, 77, .375), (15.75, 74, .25),
      (17, 81, .25), (17.25, 84, .25), (17.5, 89, .5), (18, 88, .375), (18.375, 84, .375), (18.75, 79, .25), (19, 81, .25), (19.25, 84, .25), (19.5, 86, .5), (20, 82, .25), (20.25, 84, .25), (20.5, 86, .25), (20.75, 88, .25)]
for t, m, d in ME: mel.add(t, supersaw(m, d * .92, 5, 11, 5200, .006, .12), .25); mel.add(t, supersaw(m - 12, d * .92, 3, 7, 3000, .006, .1), .15); mel.add(t, pluck(m + 12, .22, 6000, .5), .2)
for s in range(12, 21):
    if s != 16:
        for k in range(8): mel.add(s + k * .125, pluck((AC[s][1] * 2)[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12, .13, 3200, .4), .22, .7 * (-1) ** k)
# metales de la orquesta, para el lado cinematográfico
try:
    br = Inst('Brass/Tenor Trombone/sus', 2, r'_v[23]_')
    for s in (8, 9, 10, 12, 13, 14, 15, 17, 18, 19, 20): b = AC[s][0] if s in AC else 38; d = .9; arm.add(s, br.note(b + 12, d, 1., .15, .01), .34, -.2); arm.add(s, br.note(b + 19, d, 1., .15, .01), .26, .2)
    for m in (41, 53, 57, 60): arm.add(21, br.note(m, .85, 1., .5, .01), .3, rng.uniform(-.4, .4))
except AssertionError as e: print('sin metales', e)
# —— 16–17: galope que anuncia al caballo
for k in range(4):
    for q, v, m in ((0, .55, 50), (.0833, .7, 48), (.1667, 1., 43)):
        t = 16 + k * .25 + q * 1.0; g = .55 + .15 * k; bat.add(t, tambor(m, v * g), .8, .25 * (-1) ** k); fx.add(t, casco(v * g), .8, -.25 * (-1) ** k)
bat.add(16, kick(1.), .9); bat.add(16.5, kick(1.), .9); fx.add(16, sube(1, .6, 400, 9000))
for s in (18, 19, 20):  # el galope queda latiendo bajo la melodía
    for k in (0, 2):
        for q, v in ((.25, .5), (.3333, .6), (.4167, .8)): fx.add(s + k * .25 + q, casco(v), .32, .35)
# —— 21: acorde final, fa mayor
for m in (29, 41, 53, 57, 60, 65, 69, 77): arm.add(21, supersaw(m, .3, 6, 12, 4200, .006, .9) * np.exp(-np.arange(int(1.2 * SR)) / SR * 2.1)[:, None], .2 if m > 45 else .26)
mel.add(21, pluck(89, .8, 7000, .9), .3); mel.add(21.0, pluck(96, .9, 7000, .6), .25); bat.add(21, kick(1.), 1.)
# —— público y pirotecnia (grabaciones CC0)
def rec(f, t, v, d=None, fi=.05, fo=.6, pan=0., f0=0.):
    x = real(f)[int(f0 * SR):]; x = x[:int((d or 60) * SR)].copy(); x = x / np.percentile(np.abs(x).max(1), 98); a, b = min(len(x), int(fi * SR)), min(len(x), int(fo * SR)); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5; gen.add(t, filt(x, 'high', 180), v, pan)
rec('fiesta', .6, .05, 3.4, 1.5, .5); rec('fiesta', 7, .10, 4.4, .6, .25, f0=2); rec('fiesta', 11.9, .20, 4.6, .12, 1.5, f0=4); rec('fiesta', 16.7, .17, 5.2, .4, 1., f0=6); rec('hurra', 12.15, .12); rec('hurra', 21, .11)
for t, f, p, v in ((12.05, 'cohete1', 0, .15), (12.55, 'cohete2', .5, .11), (13.1, 'cohete1', -.4, .1), (13.6, 'cohete2', .4, .08), (14.1, 'cohete1', -.5, .1), (14.8, 'cohete2', 0, .1), (15.4, 'cohete1', -.3, .08), (17.1, 'cohete1', .5, .11), (21.03, 'cohete1', -.3, .12)): rec(f, t, v, 1.6, .002, .8, p)

# —— mezcla
n = N; tt = np.arange(L) / SR; duck = np.ones(L)
for s in [x for x in AC if x != 16] + [21, 16]:
    for k in (0, .5) if s != 21 else (0,): i = int((s + k) * SR); m = int(.3 * SR); duck[i:i+m] = np.minimum(duck[i:i+m], .38 + .62 * np.linspace(0, 1, m) ** .8)
H = ir(1.9, .02, 6500); arm_ = (arm.x + .28 * rev(arm.x, H)) * duck[:, None]; mel_ = (mel.x + .30 * rev(mel.x, H)) * (duck ** .55)[:, None]; fx_ = fx.x + .22 * rev(fx.x, ir(2.4, .01, 4000, 3)); bat_ = bat.x + .05 * rev(filt(bat.x, 'high', 300), ir(.7, .005, 7000, 4)); gen_ = gen.x * (.7 + .3 * duck)[:, None]
G = dict(bat=.70, bajo=.62, arm=2.7, mel=2.5, fx=.60, gente=.95)
x = bat_ * G['bat'] + filt(baj.x, 'high', 32) * duck[:, None] * G['bajo'] + filt(arm_, 'high', 75) * G['arm'] + filt(mel_, 'high', 240) * G['mel'] + fx_ * G['fx'] + gen_ * G['gente']
# el silencio de 11.5 es silencio de verdad
g = env([(0, 1), (11.47, 1), (11.53, .10), (11.97, .55), (11.995, 1), (30, 1)]); vol = env([(0, .8), (4, .9), (8, .82), (11, .92), (12, 1), (30, 1)]); x = x * (g * vol)[:, None]
x = filt(x, 'high', 28)[:n]; b = filt(x, 'band', (2600, 5200), 1); x = x - .18 * b  # quita filo a la zona que lastima
med = pln.Meter(SR)
def limita(x, techo):
    k = int(.004 * SR); p = np.abs(x).max(1); from_ = np.maximum(p, 1e-9); q = np.minimum(1, techo / from_)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    return x * uniform_filter1d(minimum_filter1d(q, 2 * k + 1), 2 * k + 1)[:, None]
for _ in range(4): x = x * 10 ** ((-14.5 - med.integrated_loudness(x)) / 20); x = limita(np.tanh(x * .9) / .9, 10 ** (-1.9 / 20))
f = int(.35 * SR); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]; x[:200] *= np.linspace(0, 1, 200)[:, None]
sf.write(f'{AQ}/../public/audio/mezcla.wav', x, SR, subtype='PCM_24'); print('LUFS', round(med.integrated_loudness(x), 1), 'pico', round(tpdb(x), 2), 'dBTP')
print('por segundo', [round(20 * np.log10(np.sqrt((x[i * SR:(i + 1) * SR] ** 2).mean()) + 1e-9)) for i in range(22)])
S = np.abs(np.fft.rfft(x[12 * SR:20 * SR].mean(1))) ** 2; fr = np.fft.rfftfreq(8 * SR, 1 / SR); print('espectro dB', {f'{a}-{b}': round(10 * np.log10(S[(fr >= a) & (fr < b)].sum() / S.sum()), 1) for a, b in ((20, 80), (80, 250), (250, 1000), (1000, 2500), (2500, 6000), (6000, 16000))})
# pista por pista, para revisar el equilibrio en la parte grande
print({k: round(20 * np.log10(np.sqrt((v[12 * SR:16 * SR] ** 2).mean())), 1) for k, v in dict(bat=bat_ * G['bat'], bajo=baj.x * G['bajo'], arm=arm_ * G['arm'], mel=mel_ * G['mel'], fx=fx_ * G['fx'], gente=gen_ * G['gente']).items()})
