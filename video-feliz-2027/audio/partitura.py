"""«Conectados hacia el futuro» — música original, 120 BPM. Do mayor → pedal de La → Re mayor en el 2027 (13.5 s)."""
from motor import *
B = .5; HIT = 13.5
M = midi
VS = Inst("Strings/Violin Section/susVib", 2, r'v2'); VT = Inst("Strings/Violin Section/Trem", 2); VP = Inst("Strings/Violin Section/Spic", 2, r'v2')
AS = Inst("Strings/Viola Section/susvib", 2, r'v2'); AP = Inst("Strings/Viola Section/spic", 2, r'v2')
CS = Inst("Strings/Cello Section/susvib", 2, r'v3'); CP = Inst("Strings/Cello Section/spic", 2, r'v2')
KS = Inst("Strings/Solo Contrabass/SusVib", 2, r'v3'); KP = Inst("Strings/Solo Contrabass/Spic", 2, r'v1')
HN = Inst("Brass/F Horn/sus", 2, r'v[23]'); TP = Inst("Brass/Trumpet/sus", 2, r'v3'); TS = Inst("Brass/Trumpet/stac", 2, r'v3')
TB = Inst("Brass/Tenor Trombone/sus", 2, r'v3'); TT = Inst("Brass/Tenor Trombone/stac", 2, r'v3'); TU = Inst("Brass/Tuba/sus", 2, r'v[23]')
HP = Inst("Strings/Harp", 1); GL = Inst("Percussion/Glock", 2); PN = Inst("Keys/Upright Nr1", 1, r'_f_'); PM = Inst("Keys/Upright Nr1", 1, r'_mf_')

bus = {k: Bus() for k in ("cuerdas", "metal", "piano", "synth", "perc", "bajo")}
def ch(s): return [M(x) for x in s.split()]

# ───────── armonía por compás (inicio, dur, acorde de cuerdas, bajo) ─────────
BARS = [
 (0.0, 1.5, "A3 C4 E4 G4",    "F2"),
 (1.5, 2.0, "A3 C4 E4 G4",    "F2"),
 (3.5, 2.0, "G3 C4 E4 G4",    "E2"),
 (5.5, 2.0, "A3 C4 E4 G4",    "A2"),
 (7.5, 2.0, "G3 B3 D4 G4",    "G2"),
 (9.5, 2.0, "A3 D4 E4 G4",    "A1"),
 (11.5,1.7, "A3 C#4 E4 G4",   "A1"),
 (13.5,2.0, "A3 D4 F#4 A4",   "D2"),
 (15.5,2.0, "A3 C#4 E4 A4",   "C#2"),
 (17.5,2.0, "B3 D4 F#4 A4",   "B1"),
 (19.5,2.0, "B3 D4 G4 A4",    "G1"),
 (21.5,2.0, "B3 D4 F#4 A4",   "G1"),
 (23.5,1.0, "A3 D4 E4 A4",    "A1"),
 (24.5,1.0, "A3 C#4 E4 A4",   "A1"),
 (25.5,3.0, "A3 D4 F#4 A4",   "D2"),
]
dyn = [(0,.22),(1.5,.40),(3.5,.52),(5.5,.60),(9.3,.72),(10.5,.70),(12.9,1.05),(13.2,.0),(13.45,.0),(13.5,1.15),(15.0,1.0),(19.5,1.1),(21.3,1.2),(21.6,.62),(25.4,.8),(26.5,.75),(28.5,.55)]
Dy = env(dyn)

for i, (t, d, c, b) in enumerate(BARS):
    n = ch(c); full = 13.5 <= t < 21.5; end = t >= 21.5
    for k, m in enumerate(n):                       # cuerdas sostenidas
        ins = (CS, AS, AS, VS)[k]; p = (.45, .2, -.1, -.5)[k]
        if t < 13: ins = (CS, AS, VT if t >= 9 else AS, VT if t >= 9 else VS)[k]
        bus["cuerdas"].add(t - .03, ins.note(m, d + .06, .62, rel=.45, att=.10 if not full else .03), pan=p)
        if full or end: bus["cuerdas"].add(t - .02, VS.note(m + 12, d + .05, .34, rel=.5, att=.05, tune=4), pan=-.35 + .2 * k)
    bm = M(b); bus["cuerdas"].add(t - .02, CS.note(max(bm, 36), d + .05, .60, rel=.4, att=.08), pan=.4)
    bus["bajo"].add(t, KS.note(bm if bm >= 28 else bm + 12, d, .55, rel=.3, att=.05), pan=.25)
    # colchón sintético con filtro que se abre
    cut = np.interp(t, [0, 9.5, 11.5, 13.5, 21, 21.5, 28], [700, 1700, 2600, 6500, 6500, 2400, 1800])
    for m in n: bus["synth"].add(t, supersaw(m, d, cut=cut, a=.25 if not full else .01, r=.5) * (.045 if full else .03))
    # subgrave
    s = int((d + .1) * SR); f = hz(bm if bm >= 33 else bm + 12); f = f if f < 75 else f / 2
    if t >= 1.5: bus["bajo"].add(t, np.sin(2 * np.pi * f * np.arange(s) / SR) * adsr(s, .02, 5, 1, .1) * (.20 if full else .11 if not end else .12))

# ───────── pulso de fibra: arpegio digital en semicorcheas ─────────
def pluck(m, v, cut=2600, dec=.13):
    n = int(.42 * SR); t = np.arange(n) / SR; f = hz(m)
    x = saw(f, n) * .5 + saw(f * 1.004, n, .3) * .5; lo = filt(x, 'low', cut * .45); hi = filt(x, 'low', cut)
    return (lo * np.exp(-t / dec) + (hi - lo) * np.exp(-t / (dec * .35))) * np.minimum(1, t / .002) * v
pat = [0, 2, 1, 3, 2, 4, 3, 5]
for t, d, c, b in BARS:
    if t < 1.5: continue
    n = ch(c); lad = n + [m + 12 for m in n]; k = 0
    while k * .125 < d - .01:
        tt = t + k * .125
        if not (13.18 < tt < 13.49) and tt < 27.0:
            on = np.interp(tt, [1.5, 3.5, 5.5, 9.4, 9.5, 13, 13.5, 21.3, 21.5, 27], [.10, .30, .42, .5, .32, .8, .55, .55, .30, .05])
            cut = np.interp(tt, [1.5, 9.5, 11, 13.2, 13.5, 21.4, 21.5, 27], [900, 2600, 1500, 7000, 5200, 5200, 2600, 1200])
            acc = 1.25 if k % 4 == 0 else (.95 if k % 2 == 0 else .75)
            y = pluck(lad[pat[k % 8]] + 12, on * acc * .13, cut); pan = (-.55, .55)[k % 2]
            bus["synth"].add(tt, y, pan=pan); bus["synth"].add(tt + .1875, y, .33, -pan); bus["synth"].add(tt + .375, y, .16, pan)
        k += 1

# ───────── ostinato de spiccato ─────────
for t, d, c, b in BARS:
    if not (3.5 <= t < 21.5): continue
    n = ch(c); k = 0
    while k * .25 < d - .01:
        tt = t + k * .25
        if tt < 13.2 or tt >= 13.5:
            v = np.interp(tt, [3.5, 9.4, 9.5, 13, 13.5, 21.5], [.34, .62, .5, 1.0, .95, 1.0]) * (1.15 if k % 2 == 0 else .82)
            bus["cuerdas"].add(tt - .012, CP.note(M(b) + 12 if M(b) < 45 else M(b), .20, v * .85, rel=.12), pan=.4)
            bus["cuerdas"].add(tt - .012, AP.note(n[1 + k % 2], .20, v * .62, rel=.12), pan=.1)
            if tt >= 5.5:
                bus["cuerdas"].add(tt - .012, VP.note(n[(3, 2, 3, 2, 3, 1, 3, 2)[k % 8]] + 12, .20, v * .62, rel=.12), pan=-.45)
                bus["cuerdas"].add(tt + .113, VP.note(n[2 + k % 2] + 12, .11, v * .40, rel=.10), pan=-.45)
        k += 1

# ───────── tema ─────────
def linea(notas, inst, v, pan=0., oct=0, dest="cuerdas", rel=.3, att=.02, leg=.04, ant=.02):
    for t, d, m in notas: bus[dest].add(t - ant, inst.note(M(m) + oct, d + leg, v, rel=rel, att=att), pan=pan)
# motivo «conexión»: tres notas que suben y se abren (La-Re-Mi → Fa#)
semilla = [(1.5,.5,"C5"),(2.0,.5,"D5"),(2.5,1.0,"E5"),(3.5,1.5,"G5"),(5.0,.5,"E5"),
           (5.5,.5,"C5"),(6.0,.5,"D5"),(6.5,1.0,"E5"),(7.5,1.0,"D5"),(8.5,.5,"G5"),(9.0,.5,"B5")]
linea(semilla, PM, .75, -.1, 0, "piano", rel=1.2); linea(semilla, PM, .34, .15, 12, "piano", rel=1.2)
linea(semilla[5:], VS, .42, -.4, 0, att=.06, leg=.08)
linea([(0.25,.5,"E5"),(0.75,.7,"G5")], PM, .45, .1, 0, "piano", rel=1.4)
tema = [(13.5,.75,"D5"),(14.25,.25,"E5"),(14.5,1.0,"F#5"),(15.5,1.0,"E5"),(16.5,.5,"C#5"),(17.0,.5,"E5"),
        (17.5,.75,"F#5"),(18.25,.25,"G5"),(18.5,1.0,"A5"),(19.5,.75,"B5"),(20.25,.25,"A5"),(20.5,.5,"G5"),(21.0,.5,"A5")]
linea(tema, VS, .95, -.45, 0, rel=.35); linea(tema, VS, .55, -.25, 12, rel=.35)
linea(tema, HN, .85, .35, -12, "metal", rel=.25); linea(tema, HN, .55, .55, -12, "metal", rel=.25, ant=.0)
linea(tema[:3] + tema[6:], TP, .46, -.2, 0, "metal", rel=.2)
linea(tema, CS, .55, .4, -12, rel=.3)
# cierre: el motivo vuelve íntimo al revelarse el logotipo
cierre = [(21.5,1.0,"B4"),(22.5,1.0,"D5"),(23.5,1.0,"E5"),(24.5,1.0,"C#5"),(25.5,.5,"D5"),(26.0,.5,"E5"),(26.5,.5,"F#5"),(27.0,1.5,"A5")]
linea(cierre, PM, .66, -.1, 0, "piano", rel=1.4); linea(cierre, VS, .50, -.4, 0, att=.08, leg=.08, rel=.6); linea(cierre[4:], HN, .34, .4, -12, "metal", att=.05, rel=.6)

# ───────── metales: coral del clímax ─────────
for t, d, c, b in BARS:
    if t == 11.5:                                    # crescendo de metales sobre la dominante
        for m, ins, p in (("A2",TB,.5),("E3",TB,.4),("C#4",HN,-.3),("G4",HN,.2)):
            y = ins.note(M(m), 1.62, .8, rel=.06); y *= np.linspace(.05, 1, len(y))[:, None] ** 1.8; bus["metal"].add(t, y, pan=p)
    if 13.5 <= t < 21.5:
        n = ch(c)
        for m, ins, p, v in ((n[0]-12,TB,.5,.75),(n[1]-12,TB,.35,.65),(n[2]-12,TB,.6,.6),(M(b) if M(b) >= 29 else M(b)+12,TU,.3,.7),(n[2],HN,-.35,.5),(n[3],TP,-.15,.28)):
            y = ins.note(m, d, v, rel=.2); e = np.interp(np.arange(len(y)) / SR, [0, .05, .5, d, d + .2], [1.15, 1.15, .72, .85, .8]); bus["metal"].add(t, y * e[:, None], pan=p)
        for q in ((0, 1.) , (1.5, .7)):              # acentos de trompeta
            for m in n[1:]: bus["metal"].add(t + q[0] * B * 1, TS.note(m + (12 if m < 64 else 0), .16, .34 * q[1], rel=.1), pan=-.2)
for m, ins, v in (("D2",TU,.5),("D3",TB,.42),("A3",TB,.36),("F#4",HN,.36)): bus["metal"].add(25.5, ins.note(M(m), 2.0, v, rel=.8, att=.12), pan=.2)

# ───────── piano, arpa y campanas ─────────
for t, d, c, b in BARS:
    if 13.5 <= t < 21.5:
        for m in ch(c) + [M(b) + 12, M(b) + 24]: bus["piano"].add(t, PN.note(m, 1.6, .55, rel=.4), pan=.0)
        for m in ch(c)[1:]: bus["piano"].add(t + .75, PN.note(m + 12, .5, .34, rel=.3)); bus["piano"].add(t + 1.25, PN.note(m + 12, .5, .30, rel=.3))
    if t >= 21.5:
        for k, m in enumerate([M(b) + 12] + ch(c)): bus["piano"].add(t + k * .02, PM.note(m, 1.9, .42, rel=.8))
    if t >= 21.5 or t < 9.5:
        n = ch(c); q = n + [m + 12 for m in n]
        for k in range(int(d / .25)): bus["piano"].add(t + k * .25, HP.note(q[k % 8] , .6, .30 if t > 1 else .18, rel=.8), pan=.35)
penta = [M(x) for x in "D5 E5 F#5 A5 B5 D6 E6 F#6 A6 B6 D7".split()]
for k, m in enumerate(penta):                         # 11 barras del logotipo = 11 notas
    v = .30 + .022 * k; tt = 21.75 + .045 * k
    bus["piano"].add(tt, GL.note(m, .5, v, rel=1.6), pan=-.6 + .12 * k); bus["piano"].add(tt, HP.note(m - 12, .5, v * .8, rel=1.2), pan=-.5 + .1 * k)
for tt, m, v in ((13.5,"D7",.5),(13.5,"A6",.5),(14.5,"F#7",.34),(15.5,"E7",.38),(16.5,"C#7",.3),(17.5,"F#7",.36),(18.5,"A6",.36),(19.5,"B6",.4),(20.5,"G6",.34),(21.0,"A6",.34),
                 (25.5,"D6",.34),(26.0,"E6",.34),(26.5,"F#6",.36),(27.0,"A6",.42),(27.0,"D7",.26)):
    bus["piano"].add(tt, GL.note(M(m), .5, v, rel=1.8), pan=.3)
for k in range(22):                                   # glissando de arpa hacia el logotipo
    e = [0, 2, 4, 6, 7, 9, 11]; m = 50 + 12 * (k // 7) + e[k % 7] ; bus["piano"].add(21.02 + k * .021, HP.note(m, .3, .20 + .012 * k, rel=.5), pan=-.5 + .045 * k)

# ───────── percusión ─────────
P = "Percussion/"
def kick(v=1.):
    n = int(.42 * SR); t = np.arange(n) / SR; f = 47 + 95 * np.exp(-t / .028)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .15) + .25 * filt(rng.standard_normal(n), 'high', 2500) * np.exp(-t / .004)) * v
def clap(v=1.):
    n = int(.30 * SR); t = np.arange(n) / SR; x = filt(rng.standard_normal((n, 2)), 'band', [900, 5200])
    e = sum(np.where(t >= d, np.exp(-(t - d) / .009), 0) for d in (0, .011, .021)) * .6 + np.where(t >= .028, np.exp(-(t - .028) / .075), 0)
    return x * e[:, None] * v
def hat(v=1., d=.03):
    n = int(.12 * SR); t = np.arange(n) / SR; return filt(rng.standard_normal((n, 2)), 'high', 7800) * np.exp(-t / d)[:, None] * v
bd = [one(P + f"BDrumNewhit_v{v}_rr{r}_Sum.wav") for v in (5, 7) for r in (1, 2)]
tamb = [one(P + f"Tamb1-Hit_v{v}_rr{r}_Sum.wav", dur=.4) for v in (1, 2) for r in (1, 2)]
casc = [one(P + f"Sleighbells_Hit_v1_rr{r}_Mid.wav", dur=.6) for r in (1, 2)]
sn = [one(P + f, dur=.5) for f in sorted(os.path.basename(g) for g in glob.glob(f"{LIB}/{P}Snare2-HitSN_v*"))[-3:]]
p = bus["perc"]
for k in range(int((21.5 - 3.5) / .5)):               # bombo
    t = 3.5 + k * .5
    if t in (13.0,): continue
    if 9.5 <= t < 13.5: continue
    v = np.interp(t, [3.5, 9, 13.5], [.30, .50, .78]); p.add(t, kick(v))
for k in range(int((21.4 - 5.5) / .25)):              # aire: shaker, pandero y cascabel
    t = 5.5 + k * .25
    if 9.4 <= t < 13.5: continue
    big = t >= 13.5; p.add(t, hat(.05 if big else .03, .035 if k % 2 else .02), pan=.35)
    if big:
        p.add(t, tamb[k % 4], .15 if k % 2 else .10, -.4); p.add(t, casc[k % 2], .20 if k % 2 == 0 else .12, .45)
for k in range(8):                                    # contratiempos festivos
    t = 14.0 + k; p.add(t, clap(.30)); p.add(t, sn[k % len(sn)], .34, .1)
for t in (15.25, 17.25, 19.25): p.add(t, sn[0], .16, .1)
for k, t in enumerate([20.5, 20.75, 21.0, 21.125, 21.25, 21.375]): p.add(t, sn[k % len(sn)], .20 + .03 * k, .1); p.add(t, bd[k % 2], .20 + .04 * k, -.1)
TI = {2: 46.8, 3: 49.4, 4: 52.4, 5: 54.3}
def timp(t, m, v, k=3):
    i = min(TI, key=lambda q: abs(TI[q] - m)); f = P + f"Timpani/Timpani{i}_Hit_v{4 if i < 5 else 3}_rr{1 + k % 2}_Sum.wav"
    p.add(t, one(f, speed=2 ** ((m - TI[i]) / 12)), v, -.2)
for t, m, v in ((10.5,45,.55),(11.5,45,.65),(12.5,49,.75),(13.5,50,.95),(14.25,50,.3),(14.5,45,.4),(15.5,49,.5),(17.5,47,.5),(19.5,43,.55),(21.0,45,.4),(21.25,45,.45),(25.5,50,.28)): timp(t, m, v)
for k in range(12): t = 12.0 + k * .1; timp(t, 45, .10 + .032 * k, k)
for t, v in ((3.5,.32),(7.5,.35),(10.5,.75),(11.5,.85),(12.5,.95),(13.5,1.15),(15.5,.5),(17.5,.55),(19.5,.6),(21.5,.35),(25.5,.28)): p.add(t, bd[int(t) % 4], v)
roll = one(P + "Snare2-rollSN_v5_rr1_Sum.wav"); nr = int(1.72 * SR); r = np.resize(roll, (nr, 2)) if len(roll) < nr else roll[:nr]
p.add(11.5, r * np.linspace(0, 1, nr)[:, None] ** 2.2, .50)
rl = roll[:int(.95 * SR)]; p.add(20.5, rl * np.linspace(0, 1, len(rl))[:, None] ** 2, .30)
def inv(path, d, g, t_fin, **k):                       # platillo invertido que acaba en t_fin
    y = one(path, **k)[:int(d * SR)][::-1]; y = y * np.linspace(0, 1, len(y))[:, None] ** 1.5; p.add(t_fin - len(y) / SR, y, g)
cr = [P + f"cymbal-crash1_ff_rr{r}.wav" for r in (1, 2)]
inv(cr[0], 1.6, .28, 3.5); inv(cr[1], 1.3, .30, 9.5); inv(cr[0], 1.9, .55, 13.2); inv(cr[1], 1.4, .40, 21.5)
for t, g, s in ((3.5,.16,1.),(5.5,.12,1.1),(13.5,.62,1.),(13.52,.45,.86),(15.5,.26,1.05),(17.5,.34,.95),(19.5,.32,1.),(21.5,.34,.9),(25.5,.16,1.)): p.add(t, one(cr[int(t) % 2], speed=s), g, .3 if int(t) % 2 else -.3)
p.add(13.5, one(P + "gongHit_fff.wav"), .42)
for t, g, k in ((1.45,.16,1),(9.0,.18,2),(21.55,.26,3),(25.45,.24,4)): p.add(t, one(P + f"BellTree_Stroke{k}_v1_Sum.wav"), g, .2)

if __name__ == "__main__":
    hall, sala = ir(3.0, .022, 7500, 1), ir(1.1, .006, 9000, 2)
    G = dict(cuerdas=.62, metal=.72, piano=.95, synth=5.2, perc=1.0, bajo=1.25)
    WET = dict(cuerdas=(.42, hall), metal=(.40, hall), piano=(.34, hall), synth=(.22, hall), perc=(.18, hall), bajo=(.05, sala))
    mix = np.zeros_like(bus["perc"].x)
    duck = np.ones(len(mix)); 
    for k in range(int((21.5 - 13.5) / .5)):          # respiración con el bombo
        i = int((13.5 + k * .5) * SR); n = int(.22 * SR); duck[i:i+n] = np.minimum(duck[i:i+n], .62 + .38 * np.linspace(0, 1, n) ** 1.2)
    for k, b in bus.items():
        x = b.x * G[k]
        if k in ("cuerdas", "metal", "piano", "synth"): x = filt(x, 'high', 95 if k != "synth" else 140)
        if k in ("cuerdas", "metal", "synth"): x = x * Dy[:len(x), None]
        if k in ("synth", "cuerdas", "bajo"): x = x * duck[:, None]
        w, h = WET[k]; r = rev(x, h) * w; e = np.ones(len(x)); i0, i1 = int(13.2 * SR), int(13.5 * SR)
        e[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2; e[i1:i1+1] = 1   # el vacío antes del 2027
        y = x + r * e[:, None]; print(f"{k:8s} rms {20*np.log10(np.sqrt((y[:N]**2).mean())+1e-9):6.1f} dB  clímax {20*np.log10(np.sqrt((y[int(13.5*SR):int(17.5*SR)]**2).mean())+1e-9):6.1f}"); mix += y
    np.save(os.environ.get("TMP_AUDIO", "/tmp") + "/musica.npy", mix.astype(np.float32))
    sf.write(os.environ.get("TMP_AUDIO", "/tmp") + "/musica.wav", mix[:N] / np.abs(mix).max() * .9, SR); print("pico", np.abs(mix).max())
