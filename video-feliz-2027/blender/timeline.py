"""Línea de tiempo única: cámara, parámetros de materiales y fuegos. La leen Blender y Remotion (cam.json)."""
import json
import math as M
import os
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

FPS = 60
DUR = 28.5
N = int(DUR * FPS)
HERE = os.path.dirname(os.path.abspath(__file__))
ZERO = (2.88, 15.9)      # centro del hueco del «0» de arriba (lo ajusta build)

# plano: (inicio, fin, [(t, pos, objetivo, lente, giro)])
SHOTS = {
    "s1": (0.0, 9.0, [
        (0.0, (-10.5, -17.0, 1.3), (-0.5, 0, 7.5), 17, -0.10),
        (1.4, (-7.0, -20.5, 3.2), (0, 0, 9.8), 17.5, -0.05),
        (2.7, (0.8, -22.5, 9.0), (0.4, 0, 11.3), 18, 0.02),
        (3.35, (2.7, -17.0, 14.0), (2.3, 6, 14.6), 18, 0.06),
        (3.85, (2.9, -2.0, 15.9), (2.6, 60, 14.0), 17, 0.03),
        (4.35, (2.2, 40.0, 15.2), (0.5, 130, 11.5), 16, -0.04),
        (4.95, (3.4, 74.0, 13.4), (-1.5, 160, 12.5), 16, -0.07),
        (5.7, (3.0, 112.0, 11.0), (-3.5, 190, 13.5), 16.5, 0.05),
        (6.5, (4.0, 152.0, 10.0), (-13.0, 222, 13.5), 17, 0.09),
        (7.3, (3.0, 188.0, 12.5), (-15.0, 262, 18.0), 17, 0.05),
        (8.05, (0.0, 232.0, 19.0), (3.0, 420, 55.0), 17.5, -0.03),
        (8.6, (0.0, 268.0, 30.0), (4.0, 470, 130.0), 18, 0.0),
        (9.0, (0.0, 285.0, 38.0), (4.0, 400, 210.0), 18, 0.0),
    ]),
    "s3": (9.0, 13.5, [
        (9.0, (-6.0, -21.5, 2.6), (-1.0, 0, 34.0), 18, 0.0),
        (9.4, (-5.6, -21.0, 2.6), (0, 0, 10.6), 18.5, -0.03),
        (10.2, (-5.4, -18.5, 2.8), (0, 0, 10.2), 18.5, -0.05),
        (10.5, (-5.2, -17.3, 2.8), (0, 0, 10.2), 18, -0.07),
        (11.2, (-3.4, -16.8, 3.2), (0, 0, 10.0), 18, -0.04),
        (11.5, (5.2, -17.3, 4.0), (0, 0, 10.0), 18, 0.06),
        (12.2, (4.2, -16.4, 3.4), (0, 0, 9.8), 18, 0.04),
        (12.5, (0.5, -16.8, 1.5), (0, 0, 10.4), 17, 0.0),
        (13.1, (0.2, -14.8, 2.2), (0, 0, 10.6), 17, 0.0),
        (13.5, (0.0, -10.5, 6.0), (0, 0, 10.9), 17, 0.0),
    ]),
    "s4": (13.5, 21.2, [
        (13.5, (0.0, -8.2, 9.0), (0, 0, 10.9), 16, 0.05),
        (13.85, (-1.0, -13.0, 5.6), (0, 0, 10.6), 16.5, 0.02),
        (14.6, (-3.8, -17.6, 3.0), (0, 0, 8.4), 17.6, -0.03),
        (16.0, (-4.8, -18.6, 2.8), (0, 0, 7.0), 18.2, -0.03),
        (18.5, (0.0, -20.2, 3.4), (0, 0, 6.8), 18.6, 0.0),
        (20.7, (4.6, -20.4, 3.8), (0, 0, 7.1), 18.8, 0.025),
        (21.2, (4.8, -20.0, 3.8), (0, 0, 24.0), 19, 0.02),
    ]),
    "s5": (21.2, 28.5, [
        (21.2, (-3.4, -25.0, 9.0), (0.6, 0, 33.0), 22, -0.03),
        (21.75, (-2.6, -25.6, 9.0), (0.3, 0, 10.5), 22.5, -0.015),
        (23.2, (-0.9, -27.0, 9.0), (0.1, 0, 9.1), 24, 0.0),
        (25.5, (0.0, -27.5, 9.0), (0, 0, 9.0), 24.8, 0.0),
        (28.5, (0.0, -27.0, 9.0), (0, 0, 9.0), 25.2, 0.0),
    ]),
}
HIT = 13.5
BEATS = (10.5, 11.5, 12.5)


def track():
    """Cámara por cuadro: pos, objetivo, lente, giro."""
    P, T, L, R = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N), np.zeros(N)
    for a, b, keys in SHOTS.values():
        k = np.array([q[0] for q in keys])
        i0, i1 = round(a * FPS), min(round(b * FPS), N)
        pad = 30
        t = np.clip((np.arange(i0 - pad, i1 + pad)) / FPS, k[0], k[-1])
        f = lambda c: gaussian_filter1d(PchipInterpolator(k, np.array(c, float))(t), 5.5, axis=0, mode="nearest")[pad:pad + i1 - i0]
        P[i0:i1] = f([q[1] for q in keys])
        T[i0:i1] = f([q[2] for q in keys])
        L[i0:i1] = f([q[3] for q in keys])
        R[i0:i1] = f([q[4] for q in keys])
    # respiración de cámara y sacudida en los golpes
    tt = np.arange(N) / FPS
    for ax, (f1, f2) in enumerate(((0.31, 0.83), (0.27, 0.71), (0.37, 0.93))):
        T[:, ax] += 0.10 * np.sin(2 * M.pi * f1 * tt + ax) + 0.04 * np.sin(2 * M.pi * f2 * tt + 2 * ax)
    for b, amp in [(x, 0.16) for x in BEATS] + [(HIT, 0.75)]:
        d = np.clip(tt - b, 0, None)
        env = np.where(tt >= b, amp * np.exp(-d * 6.5), 0)
        T[:, 0] += env * np.sin(d * 67)
        T[:, 2] += env * np.sin(d * 81 + 1)
    return P, T, L, R


def fireworks():
    """Programa de fuegos: t de explosión, posición, color, tamaño, tipo. Caen en los tiempos de la música (120 BPM)."""
    r = np.random.default_rng(2027)
    out = [dict(t=HIT + 0.02, p=(0, 30, 28), c="gold", s=2.0, k="peony"),
           dict(t=HIT + 0.12, p=(-21, 32, 31), c="red", s=1.5, k="peony"),
           dict(t=HIT + 0.22, p=(22, 32, 36), c="gold", s=1.5, k="willow"),
           dict(t=HIT + 0.60, p=(-14, 30, 48), c="white", s=1.35, k="peony")]
    cols = ["gold", "red", "white", "gold", "blue", "red", "gold", "white"]
    kinds = ["peony", "willow", "peony", "ring", "peony", "willow", "peony"]
    n = 0
    for i, b in enumerate(np.arange(HIT + 1.0, 20.9, 0.5)):
        for j in range(3 if i % 4 == 0 else 2):
            side = (-1) ** (i + j)
            hi = (i + j) % 3 == 0
            x = side * (r.uniform(3, 13) if hi else r.uniform(15, 25))
            z = r.uniform(47, 56) if hi else r.uniform(27, 45)
            out.append(dict(t=float(b + j * 0.17), p=(float(x), float(r.uniform(24, 38)), float(z)), c=cols[n % 8], s=float(r.uniform(1.05, 1.7)), k=kinds[n % 7]))
            n += 1
    # cierre: fuegos lejanos y suaves en lo alto, lejos de los textos
    for t, x, z, c in ((22.5, -24, 78, "gold"), (23.5, 22, 84, "red"), (24.5, -6, 92, "gold"), (25.5, 25, 80, "gold"), (26.5, -23, 86, "red"), (27.3, 8, 91, "gold")):
        out.append(dict(t=t, p=(x, 60, z), c=c, s=1.25, k="willow"))
    return out


def shift(t):
    """Descentramiento vertical de lente (tipo perspectiva arquitectónica): sube el logotipo sin inclinar la cámara."""
    return 0.28 if t >= 21.2 else 0.0


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ramp(t, a, b, v0=0.0, v1=1.0):
    return v0 + (v1 - v0) * ease((t - a) / (b - a))


def flash(t):
    f = 0.0
    for w in FW:
        if t >= w["t"] and w["p"][1] < 50:
            f += w["s"] * M.exp(-(t - w["t"]) / 0.28)
    return f


FW = fireworks()


def params(t):
    """Valores de los nodos animables y grupos visibles en el instante t."""
    v = dict(wtime=t * 0.5, sky=1.0, pulse=t * 9.0, eqtime=t * 2.6, fpulse=t * 1.15, studio_rot=0.0, gold_gain=0.9,
             city_wave=9999.0, city=1.5, strips=1.5, cerro=1.0, dis26=-1.0, disc=-1.0, grow26=3.0, growc=3.0, dawn=0.0,
             wave=-9.0, chase=t * 7.0, bulb=5.0, enamel=0.42, flash=0.0, neon=4.0, city_amb=1.0)
    g = set()
    if t < 9.0:
        g |= {"city"}
        if t < 4.6:
            g |= {"n2026"}
        if t < 4.1:
            g |= {"cables"}
        v["grow26"] = ramp(t, -0.55, 1.6, -0.05, 1.55)
        v["growc"] = ramp(t, -1.1, 1.3, -0.1, 1.6)
        v["fibra26_gain"] = 0.55 + 0.75 * ease((t - 1.2) / 0.8)
        v["oro26_amb"] = 1.0
        v["sky"] = 0.45 + 0.55 * ease((t - 3.4) / 1.5)
        v["vidrio26_gain"] = 0.30 * ease((t - 0.2) / 1.4)
        v["city_wave"] = float(np.interp(t, [0, 3.3, 3.9, 4.6, 6.0, 7.5, 9.0], [10, 12, 70, 130, 250, 480, 900]))
        v["studio_rot"] = 0.9 - 0.45 * t
    elif t < HIT:
        g |= {"city"}
        if t < 10.7:
            g |= {"n2026"}
            v["dis26"] = float(np.interp(t, [9.55, 10.45], [-0.1, 1.15]))
        v["fibra26_gain"] = 1.3
        for ch, b in zip("321", BEATS):
            if b - 0.14 <= t < b + 0.92:
                g |= {"cd" + ch}
                v["dis" + ch] = float(np.interp(t, [b - 0.14, b, b + 0.55, b + 0.93], [1.1, -0.1, -0.1, 1.15]))
        v["neon"] = 2.2 + 5 * max((M.exp(-(t - b) * 5) if t >= b else 0) for b in BEATS)
        dim = ramp(t, 12.7, 13.4)
        v["city"] = 1.5 * (1 - 0.75 * dim)
        v["strips"] = 1.5 * (1 - 0.75 * dim)
        v["sky"] = 1.0 - 0.55 * dim
        v["studio_rot"] = 0.5 * (t - 9)
    elif t < 21.2:
        g |= {"city", "n2027"}
        d = t - HIT
        v["wave"] = d * 17.0 - 1.0
        v["bulb"] = 5.0 + 7 * M.exp(-d * 2.2)
        v["enamel"] = 0.42 * ease(d / 0.9) + 0.02
        v["flash"] = 0.45 * flash(t)
        v["gold_gain"] = 0.90 + 0.35 * M.exp(-d * 3)
        v["sky"] = 1.0 + 0.10 * v["flash"]
        v["studio_rot"] = -0.4 + 0.22 * d
        v["city"] = 1.5 + 1.2 * M.exp(-d * 2)
    else:
        g |= {"logo", "skyline"}
        v["dawn"] = 0.55 + 0.45 * ramp(t, 21.2, 25.0)
        v["studio_rot"] = -1.2 + 0.16 * (t - 21.2)
        v["logo_line"] = 1.0
        v["logo_bar"] = 0.95
        v["lsweep"] = float(np.interp(t, [21.5, 22.5, 23.4], [-16.5, 8.0, 30.0]))
        v["sky"] = 1.0
    return v, g


BAR_T0 = 21.75          # primera barra; una cada 45 ms


def export(path):
    P, T, L, R = track()
    from mathutils import Vector, Quaternion
    fr = []
    for i in range(N):
        p, t = Vector(P[i]), Vector(T[i])
        q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), R[i])
        fr += [round(x, 5) for x in (*p, q.x, q.y, q.z, q.w, L[i], shift(i / FPS))]
    json.dump({"fps": FPS, "n": N, "stride": 9, "sensor": 36, "frames": fr, "fireworks": FW, "hit": HIT, "beats": BEATS, "bar_t0": BAR_T0}, open(path, "w"))
