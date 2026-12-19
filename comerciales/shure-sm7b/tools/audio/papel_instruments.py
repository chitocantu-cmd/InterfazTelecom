"""Instrumentos y efectos de la versión Papel (todo sintetizado aquí: sin muestras de terceros).

Música cálida de noche: guitarra de nylon (Karplus-Strong), piano eléctrico FM, caja de música, escobillas.
Efectos de papel: rasgado, roce, aleteo de etiqueta, cartón que aterriza; noche de Monterrey: grillos, ciudad
lejana, pájaros del amanecer.
"""
from __future__ import annotations

import numpy as np

from dsp import SR, adsr, brown, exp_env, n_samples, peaking, pink, sine, sos_filter, white

RNG = np.random.default_rng(7)

try:  # el lazo de la cuerda es muestra a muestra: numba lo acelera si está instalado
    from numba import njit
except ImportError:  # pragma: no cover
    def njit(f):
        return f


@njit
def _ks(buf: np.ndarray, n: int, frac: float, damp: float) -> np.ndarray:
    out = np.zeros(n)
    L = buf.shape[0]
    for i in range(n):
        a = buf[i % L]
        b = buf[(i + 1) % L]
        out[i] = (1 - frac) * a + frac * b
        buf[i % L] = damp * (a + b)
    return out


# ------------------------------------------------------------------------------------ música
def nylon(freq: float, dur: float = 1.6, bright: float = 0.5) -> np.ndarray:
    """Cuerda pulsada (Karplus-Strong con pérdida en el lazo) y cuerpo de guitarra."""
    n = n_samples(dur)
    period = SR / freq
    p = int(period)
    frac = period - p
    exc = RNG.uniform(-1, 1, p)
    exc = sos_filter(exc, "lowpass", 1200 + 5000 * bright, order=1)
    damp = 0.4965 + 0.003 * bright
    out = _ks(np.concatenate([exc, np.zeros(1)]), n, frac, damp)
    out = peaking(out, 210, 5.0, 1.2)
    out = peaking(out, 2400, 2.0, 1.0)
    out *= np.minimum(1, np.linspace(0, 1, n) * 400)
    out *= exp_env(n, dur * 0.55)
    return out / (np.max(np.abs(out)) + 1e-9)


def epiano(freq: float, dur: float = 1.8, vel: float = 0.8) -> np.ndarray:
    """Piano eléctrico FM: portadora 1:1 con índice que decae + campanita (tine) 14:1."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    idx = (1.2 + 1.8 * vel) * np.exp(-t * 4.0)
    mod = np.sin(2 * np.pi * freq * t) * idx
    body = np.sin(2 * np.pi * freq * t + mod)
    tine = np.sin(2 * np.pi * freq * 14.0 * t) * np.exp(-t * 28) * 0.18 * vel
    env = np.exp(-t * (1.3 + freq / 900)) * np.minimum(1, t * 300)
    rel = np.ones(n)
    r = n_samples(0.12)
    rel[-r:] = np.linspace(1, 0, r)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.6 * t)
    return (body * 0.9 + tine) * env * rel * trem


def music_box(freq: float, dur: float = 1.6) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t * 3.2)
    x += 0.35 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 9)
    x += 0.12 * np.sin(2 * np.pi * freq * 9.1 * t) * np.exp(-t * 22)
    x *= np.minimum(1, t * 2000)
    return x


def soft_bass(freq: float, dur: float = 0.5) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) * np.exp(-t * 6)
    env = np.minimum(1, t * 250) * np.exp(-t * 2.2)
    rel = np.ones(n)
    r = n_samples(0.05)
    rel[-r:] = np.linspace(1, 0, r)
    return sos_filter(x * env * rel, "lowpass", 900, order=2)


def brush(dur: float = 0.28, tap: float = 0.6) -> np.ndarray:
    """Escobilla en el parche: barrido de ruido con ataque suave + golpecito."""
    n = n_samples(dur)
    x = sos_filter(white(n), "bandpass", [1800, 9000])
    env = adsr(n, 0.03, 0.08, 0.35, 0.12)
    x = x * env
    k = n_samples(0.03)
    x[:k] += tap * sos_filter(white(k), "bandpass", [900, 4000]) * exp_env(k, 0.008)
    return x * 0.6


def shaker_soft(dur: float = 0.09) -> np.ndarray:
    n = n_samples(dur)
    return sos_filter(white(n), "bandpass", [5000, 12000]) * adsr(n, 0.015, 0.02, 0.4, 0.04) * 0.5


# --------------------------------------------------------------------------------- papel
def crackle(n: int, density: float, lo: float = 1500, hi: float = 7000, seed: int = 0) -> np.ndarray:
    """Chasquidos finos de fibra de papel (impulsos aleatorios filtrados)."""
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    k = int(density * n / SR)
    pos = rng.integers(0, n, k)
    x[pos] = rng.uniform(-1, 1, k) * rng.uniform(0.2, 1, k)
    return sos_filter(x, "bandpass", [lo, hi], order=2)


def paper_rip(dur: float = 0.45, seed: int = 1) -> np.ndarray:
    """Rasgado: ruido modulado por crujidos rápidos que se aceleran, banda 700–6000 Hz."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    rate = 40 + 90 * t / dur
    ph = np.cumsum(rate / SR)
    am = np.abs(np.sin(np.pi * ph)) ** 6 * rng.uniform(0.5, 1, n)
    x = sos_filter(white(n), "bandpass", [700, 6000]) * (0.3 + am)
    x += crackle(n, 1600, 1200, 8000, seed) * 3
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06)
    return x * env


def paper_slide(dur: float = 0.5, f0: float = 1200, f1: float = 4000, seed: int = 2) -> np.ndarray:
    """Roce de papel que se desliza (whoosh de papel)."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    x = pink(n)
    lo = sos_filter(x, "bandpass", [f0 * 0.6, f0 * 1.6])
    hi = sos_filter(x, "bandpass", [f1 * 0.6, min(f1 * 1.6, 18000)])
    u = t / dur
    x = lo * (1 - u) + hi * u
    x += crackle(n, 500, 1500, 7000, seed) * 1.5
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.5
    return x * env


def paper_pop(dur: float = 0.12, seed: int = 3) -> np.ndarray:
    """Pieza de cartulina que aterriza: golpecito sordo + chasquido de papel."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (180 * np.exp(-t * 30) + 90) * t) * np.exp(-t * 45)
    snap = sos_filter(white(n), "bandpass", [1800, 6500]) * np.exp(-t * 90)
    return thump * 0.8 + snap * 0.7 + crackle(n, 400, 2000, 7000, seed) * 0.6


def tag_flap(seed: int = 4) -> np.ndarray:
    """Etiqueta que cae y aletea: dos o tres aleteos de papel y el hilo que se tensa."""
    n = n_samples(0.5)
    x = np.zeros(n)
    rng = np.random.default_rng(seed)
    for k, at in enumerate([0.0, 0.07, 0.15]):
        i = n_samples(at)
        m = n_samples(0.05)
        burst = sos_filter(white(m), "bandpass", [700 + 300 * k, 4000]) * exp_env(m, 0.012) * rng.uniform(0.6, 1)
        x[i : i + m] += burst
    # hilo que se tensa: cuerda aguda muy corta
    i = n_samples(0.16)
    s = nylon(880 + 120 * rng.uniform(), 0.3, 0.9) * 0.25
    x[i : i + len(s)] += s[: n - i]
    return x


def card_clack(seed: int = 5) -> np.ndarray:
    """Letra de cartón que se voltea en el anuncio: clac seco + roce."""
    n = n_samples(0.16)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 620 * t) * np.exp(-t * 70) * 0.5
    snap = sos_filter(white(n), "bandpass", [1500, 5000]) * np.exp(-t * 60)
    return tone + snap + crackle(n, 300, 2000, 6000, seed) * 0.5


def lamp_click() -> np.ndarray:
    n = n_samples(0.08)
    t = np.arange(n) / SR
    return sos_filter(white(n), "bandpass", [2000, 8000]) * np.exp(-t * 120) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 90) * 0.4


def bulb_hum(dur: float) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.15 * np.sin(2 * np.pi * 360 * t)
    return x * 0.25


def string_creak(dur: float = 0.6) -> np.ndarray:
    """Hilo que se estira al colgar el micrófono (crujido grave y corto)."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    f = 160 + 60 * np.sin(2 * np.pi * 3 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    x = sos_filter(x * (0.4 + crackle(n, 300, 400, 3000)), "bandpass", [250, 2500])
    return x * np.sin(np.pi * t / dur)


# ------------------------------------------------------------------------------ ambiente
def crickets(dur: float, seed: int = 8) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    x = np.zeros(n)
    for c in range(3):
        f = 4300 + 600 * c + rng.uniform(-80, 80)
        rate = 2.2 + 0.7 * c
        chirp_gate = (np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)) > 0.55).astype(float)
        pulse = (np.sin(2 * np.pi * 34 * t) > 0).astype(float)
        g = sos_filter(chirp_gate * pulse, "lowpass", 300, order=1)
        x += np.sin(2 * np.pi * f * t) * g * (0.6 + 0.4 * rng.uniform())
    return x * 0.3


def city_far(dur: float) -> np.ndarray:
    n = n_samples(dur)
    x = sos_filter(brown(n), "lowpass", 420, order=2)
    return x / (np.max(np.abs(x)) + 1e-9)


def bird_chirp(seed: int = 9) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(rng.integers(2, 4)):
        dur = rng.uniform(0.05, 0.09)
        n = n_samples(dur)
        t = np.arange(n) / SR
        f0, f1 = rng.uniform(3000, 3800), rng.uniform(4200, 5600)
        f = f0 + (f1 - f0) * (t / dur) ** 0.7
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur)
        out.append(s)
        out.append(np.zeros(n_samples(rng.uniform(0.03, 0.06))))
    return np.concatenate(out) * 0.5


def wing_flutter(dur: float = 0.5) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    am = (np.sin(2 * np.pi * 14 * t) > 0.2).astype(float)
    am = sos_filter(am, "lowpass", 120, order=1)
    return sos_filter(pink(n), "bandpass", [400, 3000]) * am * np.sin(np.pi * t / dur)


def tone(freq: float, dur: float) -> np.ndarray:
    return sine(freq, n_samples(dur))
