"""Partitura original «La estrella de papel»: guitarra de nylon, piano y cuerdas. Re mayor, 80 ppm, 10 compases = 30 s."""
import subprocess, sys, mido
from motor import *
D = os.environ.get("TMP_AUDIO", "/tmp"); SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2"); NEG = .75
def T(b):
    """Pulso → segundos; el último compás respira (ritardando)."""
    return b * NEG if b <= 35 else 35 * NEG + (b - 35) * NEG * (1 + .055 * (b - 35))
m = midi; H = lambda k=.007: float(rng.normal(0, k))
VS = Inst("Strings/Violin Section/susVib", 2, r'v1') if any('v1' in f for f in os.listdir(LIB + "/Strings/Violin Section/susVib")) else Inst("Strings/Violin Section/susVib", 2); AS = Inst("Strings/Viola Section/susvib", 2, r'v1'); CS = Inst("Strings/Cello Section/susvib", 2, r'v[12]'); KS = Inst("Strings/Solo Contrabass/SusVib", 2, r'v[12]')
PM = Inst("Keys/Upright Nr1", 1, r'_mf_'); PP = Inst("Keys/Upright Nr1", 1, r'_(p|mp|pp)_') if any(re.search(r'_(p|mp|pp)_', f) for f in os.listdir(LIB + "/Keys/Upright Nr1")) else PM; HP = Inst("Strings/Harp", 1); GL = Inst("Percussion/Glock", 2)

# ── armonía: dos acordes por compás ──────────────────────────────────────────
A = {'D': ('D3', 'A3 D4 F#4'), 'D9': ('D3', 'A3 E4 F#4'), 'D/F#': ('F#2', 'A3 D4 F#4'), 'G': ('G2', 'D3 B3 D4'), 'G7': ('G2', 'D3 B3 F#4'), 'A': ('A2', 'E3 A3 C#4'), 'As': ('A2', 'E3 A3 D4'), 'Bm': ('B2', 'F#3 B3 D4'), 'F#m': ('F#2', 'C#3 A3 E4'), 'Em': ('E2', 'B2 G3 D4'), 'A/C#': ('C#3', 'E3 A3 E4')}
PRO = ['D9', 'D/F#', 'G7', 'A', 'Bm', 'F#m', 'G', 'A', 'Em', 'As', 'G7', 'D/F#', 'D', 'A/C#', 'Bm', 'G', 'D', 'G', 'D', 'D9']

# ── guitarra (nylon, FluidR3 — MIT) ─────────────────────────────────────────
def guitarra():
    ev = []; FZA = [.72, .74, .70, .74, .66, .66, .74, .78, .50, .46, .60, .74, .86, .86, .84, .86, .72, .64, .50, 0]
    for i, c in enumerate(PRO):
        b0 = 2 * i; ba, up = A[c]; up = up.split(); f = FZA[i]
        if not f: continue
        if i < 18: pat = [(0, ba, 1.), (.5, up[0], .66), (1, up[2], .84), (1.5, up[1], .66)] if i % 2 == 0 else [(0, ba, .95), (.5, up[1], .66), (1, up[2], .80), (1.25, up[1], .52), (1.5, up[0], .62)]
        else: pat = [(0, ba, .9), (.12, up[0], .7), (.24, up[1], .7), (.36, up[2], .8)]
        if 12 <= i < 16: pat += [(0.03, up[0], .55), (.06, up[1], .55), (.09, up[2], .6)]
        for d, n, k in pat: ev.append((T(b0 + d) + H(), m(n), int(np.clip(127 * f * k + rng.normal(0, 3), 18, 118)), T(b0 + max(d + 1.6, 2.05)) if n == ba else T(b0 + d + 1.5)))
    mid = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); tr.append(mido.Message('program_change', program=24))
    q = sorted([(max(0, a), 1, n, w) for a, n, w, z in ev] + [(z, 0, n, 0) for a, n, w, z in ev]); t0 = 0
    for t, on, n, w in q: d = int(round(t * 1000)); tr.append(mido.Message('note_on' if on else 'note_off', note=n, velocity=w, time=d - t0)); t0 = d
    mid.save(D + '/gtr.mid'); subprocess.run(['fluidsynth', '-ni', '-R', '0', '-C', '0', '-g', '1.0', '-r', str(SR), '-F', D + '/gtr.wav', SF2, D + '/gtr.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(D + '/gtr.wav', always_2d=True); return x
gt = guitarra(); G = Bus(); G.add(0, gt / (np.sqrt((gt[:20 * SR] ** 2).mean()) + 1e-9) * .05)
g = filt(G.x, 'high', 85); G.x = g + .22 * filt(g, 'high', 3500)

# ── piano: el motivo «la estrella» (La Re Mi Fa#) ───────────────────────────
MEL = [  # (pulso, nota, duración, fuerza)
    (2, 'A4', .5, .50), (2.5, 'D5', .5, .55), (3, 'E5', .5, .58), (3.5, 'F#5', 1.4, .66), (5, 'G5', .5, .54), (5.5, 'F#5', .5, .52), (6, 'E5', 1.2, .58), (7.25, 'A4', .75, .44),
    (8, 'F#5', 1.5, .56), (9.5, 'D5', .5, .46), (10, 'E5', 1.0, .52), (11, 'C#5', 1.0, .46), (12, 'D5', 1.0, .52), (13, 'E5', .5, .54), (13.5, 'F#5', .5, .56), (14, 'A5', 1.5, .64), (15.5, 'G5', .5, .52),
    (16, 'G5', 1.0, .46), (17, 'F#5', .5, .40), (17.5, 'E5', .5, .40), (18, 'D5', 1.0, .42), (19, 'E5', 1.0, .42),
    (20, 'F#5', 1.0, .48), (21, 'E5', .5, .50), (21.5, 'F#5', .5, .54), (22, 'A5', 1.5, .70), (23.5, 'B5', .25, .60), (23.75, 'C#6', .25, .66),
    (24, 'D6', 1.5, .80), (25.5, 'C#6', .5, .64), (26, 'A5', 1.5, .72), (27.5, 'B5', .5, .60), (28, 'B5', 1.0, .70), (29, 'A5', .5, .62), (29.5, 'F#5', .5, .60), (30, 'G5', .5, .62), (30.5, 'A5', .5, .66), (31, 'B5', .5, .70), (31.5, 'C#6', .5, .76),
    (32, 'D6', 2.0, .80), (33.5, 'A4', .5, .48), (34, 'D5', .5, .50), (34.5, 'E5', .5, .52), (35, 'F#5', 1.4, .60), (36.5, 'E5', .5, .44), (37, 'D5', 1.6, .50), (38.5, 'A5', .5, .42), (39, 'D6', 2.5, .46)]
P = Bus()
def pno(b, n, d, f, pan=.0, k=1.): P.add(T(b) + H(), filt(PM.note(m(n), max(.3, T(b + d) - T(b)) + .25, f, rel=.55), 'low', 1700 + 6200 * f), k, pan)
for b, n, d, f in MEL: pno(b, n, d, f, .12)
for b, n, d, f in MEL:
    if 24 <= b < 33: pno(b + .012, n[:-1] + str(int(n[-1]) - 1), d, f * .55, .05)
for i, c in enumerate(PRO):
    b0 = 2 * i; ba, up = A[c]; f = [0, 0, .30, .32, .34, .34, .38, .42, .30, .26, .32, .46, .56, .54, .54, .58, .50, .36, .34, 0][i]
    if f:
        lo = m(ba) - (12 if m(ba) >= 43 else 0); P.add(T(b0) + H(), filt(PM.note(lo, T(b0 + 2) - T(b0) + .2, f, rel=.6), 'low', 2600), .9, -.18)
        for j, q in enumerate(up.split()): P.add(T(b0 + (.5 + .5 * j if i < 11 or i > 15 else .5 * j + .25)) + H(), filt(PM.note(m(q), 1.1, f * .62, rel=.6), 'low', 3000), .85, -.10 + .05 * j)

# ── cuerdas ──────────────────────────────────────────────────────────────────
C = Bus(); 
def arco(I, b, n, d, f, pan, att=.35, rel=.7, mano=2):
    for k in range(mano): C.add(T(b) - .06 + H(.012), I.note(m(n), T(b + d) - T(b) + .10, f / mano ** .5, rel=rel, att=att, tune=H(4)), 1, pan + .08 * (k - .5))
VOZ = {'D9': 'D3 A3 F#4 A4', 'D': 'D3 A3 F#4 D5', 'D/F#': 'F#2 A3 D4 A4', 'G7': 'G2 D3 B3 F#4', 'G': 'G2 D3 B3 G4', 'A': 'A2 E3 C#4 E4', 'As': 'A2 E3 D4 E4', 'Bm': 'B2 F#3 D4 F#4', 'F#m': 'F#2 C#3 A3 E4', 'Em': 'E2 B2 G3 D4', 'A/C#': 'C#3 A3 E4 A4'}
FC = [0, 0, .20, .26, .30, .30, .36, .44, .16, .14, .30, .56, .78, .76, .76, .84, .72, .50, .40, .28]
for i, c in enumerate(PRO):
    f = FC[i]
    if not f: continue
    v_ = VOZ[c].split(); b0 = 2 * i; d = 2.06 if i < 19 else 1.9
    arco(KS, b0, v_[0][:-1] + str(int(v_[0][-1]) - (0 if m(v_[0]) < 40 else 1)), d, f * .55, .10, .30, mano=1) if i > 9 else None
    arco(CS, b0, v_[0], d, f * .85, .28); arco(CS, b0, v_[1], d, f * .60, .22); arco(AS, b0, v_[2], d, f * .70, -.05); (arco(VS, b0, v_[3], d, f * .55, -.32) if i > 3 else arco(AS, b0, v_[3], d, f * .5, -.12))
# violín cantando: sostiene la melodía cuando la familia se abraza y en la terraza
for b, n, d, f in [(20, 'F#5', 2.0, .30), (22, 'A5', 1.5, .58), (23.5, 'B5', .25, .60), (23.75, 'C#6', .3, .64)] + [x for x in MEL if 24 <= x[0] < 32] + [(32, 'D6', 3.0, .60), (35, 'A5', 2.0, .34), (37, 'F#5', 2.8, .28)]:
    k = .80 if 24 <= b < 32 else .8; arco(VS, b, n, d, f * k, -.30, .10 if d < 1 else .16, .45); 
    if 24 <= b < 33: arco(VS, b, n[:-1] + str(int(n[-1]) - 1), d, f * .55, -.18, .12, .45)
# contracanto de violonchelo: apagar las luces y volver a casa
for b, n, d, f in [(16, 'E3', 1.5, .34), (17.5, 'G3', .5, .32), (18, 'A3', 1.0, .36), (19, 'B3', 1.0, .38), (20, 'D4', 1.5, .44), (21.5, 'E4', .5, .46), (22, 'F#4', 2.0, .60), (24, 'A4', 2., .55), (26, 'E4', 2., .5), (28, 'D4', 2, .5), (30, 'B3', 2, .55), (32, 'A3', 4, .4)]: arco(CS, b, n, d, f, .30, .18, .5)

# ── arpa y campanitas: ventanas que se encienden, estrella, logotipo ─────────
X = Bus()
for k, (t, n) in enumerate([(13.60, 'D5'), (13.71, 'F#5'), (13.83, 'A5'), (13.94, 'E5'), (14.06, 'B5'), (14.19, 'D6'), (14.34, 'F#6'), (14.54, 'A6')]): X.add(t, HP.note(m(n), 1.2, .34, rel=.8), .9, -.5 + .14 * k); X.add(t + .01, GL.note(m(n), 1.0, .16, rel=.8), .55, .5 - .14 * k)
for k, n in enumerate('A3 D4 F#4 A4 D5 F#5 A5 D6'.split()): X.add(T(32) - .42 + .055 * k, HP.note(m(n), 2.2, .30 + .03 * k, rel=1.2), .8, -.4 + .1 * k)
for b, n, f in ((3.45 / .75, 'F#6', .13), (32.02, 'D6', .22), (32.5, 'A6', .14), (35, 'F#6', .12), (39, 'D7', .13)): X.add(T(b), GL.note(m(n), 2.0, f, rel=1.4), .8, .25)

L = N + 4 * SR; sala, plato = ir(2.7, .020, 6200, 11), ir(1.6, .010, 5200, 12)
mez = (G.x * 1.25 + rev(G.x, plato) * .16) * 1.0 + (P.x * .95 + rev(P.x, sala) * .20) * 1.05 + (filt(C.x, 'high', 60) * .62 + rev(C.x, sala) * .34) * .60 + X.x * .55 + rev(X.x, sala) * .30
if __name__ == '__main__':
    np.save(D + '/musica.npy', mez.astype(np.float32)); 
    for n_, b_ in (('guitarra', G.x), ('piano', P.x), ('cuerdas', C.x), ('arpa', X.x)): print(n_, [round(20 * np.log10(np.sqrt((b_[int(s * SR):int((s + 3) * SR)] ** 2).mean()) + 1e-9), 1) for s in range(0, 30, 3)])
    sf.write(D + '/musica.wav', mez[:N] / np.abs(mez).max() * .8, SR); print('total', [round(20 * np.log10(np.sqrt((mez[int(s * SR):int((s + 3) * SR)] ** 2).mean()) + 1e-9), 1) for s in range(0, 30, 3)])
