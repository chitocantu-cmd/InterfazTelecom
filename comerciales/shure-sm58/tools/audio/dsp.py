"""Utilidades de síntesis y procesamiento (todo original, generado por código).

Todas las señales son float32/float64 a SR. Los buffers estéreo tienen forma (2, N).
"""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- básicos
def n_samples(sec: float) -> int:
    return int(round(sec * SR))


def t_axis(sec: float) -> np.ndarray:
    return np.arange(n_samples(sec)) / SR


def db(x: float) -> float:
    return 10 ** (x / 20)


def stereo(mono: np.ndarray, pan: float = 0.0, width: float = 0.0) -> np.ndarray:
    """Panorama de potencia constante. pan -1..1. width añade decorrelación Haas suave."""
    ang = (pan + 1) * np.pi / 4
    l, r = np.cos(ang) * mono, np.sin(ang) * mono
    if width > 0:
        d = int(0.011 * SR * width)
        r = np.concatenate([np.zeros(d), r[:-d]]) if d else r
    return np.vstack([l, r])


def place(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0) -> None:
    """Suma sig (mono o estéreo) en buf (estéreo) a partir de `at` segundos."""
    if sig.ndim == 1:
        sig = np.vstack([sig, sig])
    i0 = n_samples(at)
    if i0 < 0:
        sig = sig[:, -i0:]
        i0 = 0
    i1 = min(buf.shape[1], i0 + sig.shape[1])
    if i1 > i0:
        buf[:, i0:i1] += gain * sig[:, : i1 - i0]


def fade(sig: np.ndarray, fin: float = 0.0, fout: float = 0.0) -> np.ndarray:
    out = sig.copy()
    n = out.shape[-1]
    if fin > 0:
        k = min(n, n_samples(fin))
        out[..., :k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    if fout > 0:
        k = min(n, n_samples(fout))
        out[..., n - k :] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return out


def exp_env(n: int, tau: float) -> np.ndarray:
    return np.exp(-np.arange(n) / (tau * SR))


def adsr(n: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    na, nd, nr = n_samples(a), n_samples(d), n_samples(r)
    ns = max(0, n - na - nd - nr)
    e = np.concatenate([
        np.linspace(0, 1, max(na, 1)) ** 1.6,
        1 - (1 - s) * (1 - np.exp(-np.linspace(0, 5, max(nd, 1)))) / (1 - np.exp(-5)),
        np.full(ns, s),
        s * np.linspace(1, 0, max(nr, 1)) ** 2,
    ])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


# ---------------------------------------------------------------- ruido y osciladores
def white(n: int) -> np.ndarray:
    return RNG.standard_normal(n)


def pink(n: int) -> np.ndarray:
    # Filtro de Paul Kellet (aprox.) vía IIR
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    x = signal.lfilter(b, a, white(n))
    return x / (np.std(x) + 1e-9)


def brown(n: int) -> np.ndarray:
    x = np.cumsum(white(n))
    x = signal.sosfilt(signal.butter(1, 20, "hp", fs=SR, output="sos"), x)
    return x / (np.std(x) + 1e-9)


def phase_from_freq(freq: np.ndarray | float, n: int) -> np.ndarray:
    f = np.broadcast_to(np.asarray(freq, dtype=float), (n,))
    return np.cumsum(f) / SR


def sine(freq, n: int, phase0: float = 0.0) -> np.ndarray:
    return np.sin(2 * np.pi * (phase_from_freq(freq, n) + phase0))


def _polyblep(t: np.ndarray, dt: np.ndarray) -> np.ndarray:
    out = np.zeros_like(t)
    m1 = t < dt
    x = t[m1] / dt[m1]
    out[m1] = x + x - x * x - 1
    m2 = t > 1 - dt
    x = (t[m2] - 1) / dt[m2]
    out[m2] = x * x + x + x + 1
    return out


def saw(freq, n: int, phase0: float | None = None) -> np.ndarray:
    """Diente de sierra limitado en banda (polyBLEP)."""
    f = np.broadcast_to(np.asarray(freq, dtype=float), (n,))
    p0 = RNG.random() if phase0 is None else phase0
    ph = (p0 + np.cumsum(f) / SR) % 1.0
    dt = f / SR
    return 2 * ph - 1 - _polyblep(ph, dt)


def supersaw(freq: float, n: int, voices: int = 5, detune_cents: float = 9.0) -> np.ndarray:
    out = np.zeros(n)
    for i in range(voices):
        c = (i - (voices - 1) / 2) / max(1, (voices - 1) / 2) * detune_cents
        out += saw(freq * 2 ** (c / 1200), n)
    return out / voices


# ---------------------------------------------------------------- filtros
def sos_filter(x: np.ndarray, kind: str, f, order: int = 2) -> np.ndarray:
    sos = signal.butter(order, f, kind, fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=-1)


def peaking(x: np.ndarray, f0: float, gain_db: float, q: float = 1.0) -> np.ndarray:
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / SR
    alpha = np.sin(w0) / (2 * q)
    b = [1 + alpha * A, -2 * np.cos(w0), 1 - alpha * A]
    a = [1 + alpha / A, -2 * np.cos(w0), 1 - alpha / A]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def shelf(x: np.ndarray, f0: float, gain_db: float, kind: str = "low") -> np.ndarray:
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / SR
    alpha = np.sin(w0) / 2 * np.sqrt(2)
    cw = np.cos(w0)
    sA = 2 * np.sqrt(A) * alpha
    if kind == "low":
        b = [A * ((A + 1) - (A - 1) * cw + sA), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sA)]
        a = [(A + 1) + (A - 1) * cw + sA, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sA]
    else:
        b = [A * ((A + 1) + (A - 1) * cw + sA), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sA)]
        a = [(A + 1) - (A - 1) * cw + sA, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sA]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def svf_sweep(x: np.ndarray, cutoff: np.ndarray, q: float = 0.8, mode: str = "lp") -> np.ndarray:
    """Filtro de estado variable (TPT, Zavalishin) con frecuencia de corte variable por muestra.
    Implementado en bloques de 32 muestras para que sea rápido en numpy."""
    n = len(x)
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), (n,))
    out = np.zeros(n)
    ic1 = ic2 = 0.0
    k = 1.0 / q
    B = 32
    for s in range(0, n, B):
        e = min(n, s + B)
        fc = float(np.clip(cutoff[s], 20, SR * 0.45))
        g = np.tan(np.pi * fc / SR)
        a1 = 1 / (1 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        for i in range(s, e):
            v0 = x[i]
            v3 = v0 - ic2
            v1 = a1 * ic1 + a2 * v3
            v2 = ic2 + a2 * ic1 + a3 * v3
            ic1 = 2 * v1 - ic1
            ic2 = 2 * v2 - ic2
            if mode == "lp":
                out[i] = v2
            elif mode == "bp":
                out[i] = v1
            else:
                out[i] = v0 - k * v1 - v2
    return out


try:  # aceleración opcional
    from numba import njit

    @njit(cache=True)
    def _svf_numba(x, cutoff, q, mode, sr):
        n = len(x)
        out = np.zeros(n)
        ic1 = 0.0
        ic2 = 0.0
        k = 1.0 / q
        for i in range(n):
            fc = min(max(cutoff[i], 20.0), sr * 0.45)
            g = np.tan(np.pi * fc / sr)
            a1 = 1 / (1 + g * (g + k))
            a2 = g * a1
            a3 = g * a2
            v0 = x[i]
            v3 = v0 - ic2
            v1 = a1 * ic1 + a2 * v3
            v2 = ic2 + a2 * ic1 + a3 * v3
            ic1 = 2 * v1 - ic1
            ic2 = 2 * v2 - ic2
            if mode == 0:
                out[i] = v2
            elif mode == 1:
                out[i] = v1
            else:
                out[i] = v0 - k * v1 - v2
        return out

    def svf_sweep(x, cutoff, q=0.8, mode="lp"):  # type: ignore[no-redef]
        c = np.ascontiguousarray(np.broadcast_to(np.asarray(cutoff, dtype=float), (len(x),)))
        return _svf_numba(np.ascontiguousarray(x, dtype=float), c, float(q), {"lp": 0, "bp": 1, "hp": 2}[mode], float(SR))
except Exception:  # pragma: no cover
    pass


# ---------------------------------------------------------------- dinámica y saturación
def saturate(x: np.ndarray, drive: float = 2.0) -> np.ndarray:
    return np.tanh(x * drive) / np.tanh(drive)


def envelope_follower(x: np.ndarray, attack: float, release: float) -> np.ndarray:
    mono = np.max(np.abs(x), axis=0) if x.ndim == 2 else np.abs(x)
    # aproximación vectorizada: suavizado de pico con ventanas
    a = int(max(1, attack * SR))
    r = int(max(1, release * SR))
    peak = signal.lfilter([1 - np.exp(-1 / r)], [1, -np.exp(-1 / r)], mono)
    peak = np.maximum(peak, signal.lfilter([1 - np.exp(-1 / a)], [1, -np.exp(-1 / a)], mono))
    return peak


def compress(x: np.ndarray, thresh_db: float, ratio: float, attack: float = 0.01, release: float = 0.15, makeup_db: float = 0.0) -> np.ndarray:
    env = envelope_follower(x, attack, release) + 1e-9
    lvl = 20 * np.log10(env)
    over = np.maximum(0, lvl - thresh_db)
    gr = -over * (1 - 1 / ratio)
    g = 10 ** ((gr + makeup_db) / 20)
    return x * g


def limiter(x: np.ndarray, ceiling_db: float = -1.0, lookahead: float = 0.004, release: float = 0.08) -> np.ndarray:
    """Limitador con anticipación (sobremuestreo 4x para picos reales aproximados)."""
    ceiling = db(ceiling_db)
    up = signal.resample_poly(x, 4, 1, axis=-1)
    peak = np.max(np.abs(up), axis=0)
    peak = peak.reshape(-1, 4).max(axis=1)[: x.shape[-1]]
    need = np.minimum(1.0, ceiling / (peak + 1e-12))
    la = int(lookahead * SR)
    # mínimo móvil hacia adelante (anticipación)
    from scipy.ndimage import minimum_filter1d

    g = minimum_filter1d(need, size=2 * la + 1, origin=0)
    # liberación suave
    rel = np.exp(-1 / (release * SR))
    g_s = signal.lfilter([1 - rel], [1, -rel], g)
    g_s = np.minimum(g_s, g)
    g_s = minimum_filter1d(g_s, size=la + 1)
    sm = np.convolve(g_s, np.hanning(la * 2 + 1) / np.hanning(la * 2 + 1).sum(), mode="same")
    return x * np.minimum(sm, 1.0)


# ---------------------------------------------------------------- reverberación por convolución
_IR_CACHE: dict = {}


def make_ir(t60: float = 2.2, predelay: float = 0.02, damp: float = 0.5, er: bool = True, seed: int = 3) -> np.ndarray:
    key = (t60, predelay, damp, er, seed)
    if key in _IR_CACHE:
        return _IR_CACHE[key]
    rng = np.random.default_rng(seed)
    n = n_samples(t60 * 1.3)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        noise = rng.standard_normal(n)
        bands = [
            (sos_filter(noise, "lowpass", 400), t60 * 1.15),
            (sos_filter(noise, "bandpass", [400, 2500]), t60),
            (sos_filter(noise, "bandpass", [2500, 7000]), t60 * (1 - 0.55 * damp)),
            (sos_filter(noise, "highpass", 7000), t60 * (1 - 0.8 * damp)),
        ]
        ir = np.zeros(n)
        for b, tt in bands:
            ir += b * np.exp(-6.91 * t / tt)
        ir *= 1 - np.exp(-t / 0.012)  # ataque difuso
        if er:
            for k in range(9):
                d = int((0.007 + 0.006 * k + rng.random() * 0.004) * SR)
                if d < n:
                    ir[d] += (0.55 ** (k * 0.5)) * (1 if rng.random() > 0.5 else -1) * 3
        pd = n_samples(predelay)
        ir = np.concatenate([np.zeros(pd), ir])[:n]
        chans.append(ir)
    ir = np.vstack(chans)
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    _IR_CACHE[key] = ir
    return ir


def reverb(x: np.ndarray, wet: float = 0.25, t60: float = 2.2, predelay: float = 0.02, damp: float = 0.5, tail: float | None = None) -> np.ndarray:
    """Devuelve dry + wet. x mono o estéreo. Extiende la longitud con la cola."""
    if x.ndim == 1:
        x = np.vstack([x, x])
    ir = make_ir(t60, predelay, damp)
    tail_n = n_samples(tail if tail is not None else t60 * 1.2)
    xp = np.pad(x, ((0, 0), (0, tail_n)))
    w = np.vstack([signal.fftconvolve(xp[c], ir[c])[: xp.shape[1]] for c in range(2)])
    return xp * (1 - wet * 0.5) + w * wet


def delay_pingpong(x: np.ndarray, time: float, feedback: float = 0.35, mix: float = 0.25, taps: int = 5, lp: float = 4500) -> np.ndarray:
    if x.ndim == 1:
        x = np.vstack([x, x])
    d = n_samples(time)
    out = np.pad(x, ((0, 0), (0, d * taps)))
    src = sos_filter(x.mean(axis=0), "lowpass", lp)
    for k in range(1, taps + 1):
        ch = k % 2
        g = mix * feedback ** (k - 1)
        out[ch, d * k : d * k + len(src)] += g * src
        src = sos_filter(src, "lowpass", lp * 0.9)
    return out


def normalize_peak(x: np.ndarray, peak_db: float = -1.0) -> np.ndarray:
    return x * (db(peak_db) / (np.max(np.abs(x)) + 1e-12))
