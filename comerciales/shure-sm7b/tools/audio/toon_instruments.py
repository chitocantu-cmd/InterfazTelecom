"""Instrumentos y efectos de caricatura (síntesis pura, originales) para la versión Cartoon."""
from __future__ import annotations

import numpy as np

from dsp import SR, adsr, exp_env, n_samples, saturate, sine, sos_filter, supersaw, svf_sweep, white
import instruments as I


def _glide(f0: float, f1: float, n: int, curve: float = 1.0) -> np.ndarray:
    x = np.linspace(0, 1, n) ** curve
    return f0 * (f1 / f0) ** x


def _phase(freq: np.ndarray) -> np.ndarray:
    return 2 * np.pi * np.cumsum(freq) / SR


# ------------------------------------------------------------------ instrumentos melódicos
def marimba(freq: float, dur: float = 0.6) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    # parciales afinados de una barra de marimba (1, 4, 10) con caídas distintas
    x = (np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.32)
         + 0.32 * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t / 0.06)
         + 0.1 * np.sin(2 * np.pi * freq * 9.9 * t) * np.exp(-t / 0.02))
    mallet = sos_filter(white(n_samples(0.012)), "bandpass", [1500, 5000]) * 0.25
    x[: len(mallet)] += mallet * np.linspace(1, 0, len(mallet))
    return x * 0.7


def glock(freq: float, dur: float = 1.4) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.7)
         + 0.4 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t / 0.25)
         + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t / 0.09))
    return x * 0.5


def pizz(freq: float, dur: float = 0.35) -> np.ndarray:
    """Cuerda punteada corta (el clásico 'de puntitas' de las caricaturas)."""
    return I.pluck(freq, dur, bright=1400) * exp_env(n_samples(dur), 0.12) * 1.3


def bounce_bass(freq: float, dur: float = 0.22) -> np.ndarray:
    return I.bass_note(freq, dur, cutoff_peak=1600, decay=0.05) * adsr(n_samples(dur), 0.003, 0.05, 0.7, 0.05)


def brass_stab(notes: list[str], dur: float = 1.2) -> np.ndarray:
    """Acorde de metales sintéticos para el '¡tarán!'."""
    n = n_samples(dur)
    x = sum(supersaw(I.note(nm), n, voices=5, detune_cents=10) for nm in notes) / len(notes) ** 0.6
    cut = 700 + 4200 * exp_env(n, 0.12)
    x = svf_sweep(x, cut, q=1.2, mode="lp") * adsr(n, 0.012, 0.25, 0.55, 0.35)
    return saturate(x * 1.5, 1.3)


# ------------------------------------------------------------------ percusión
def clap(dur: float = 0.3) -> np.ndarray:
    n = n_samples(dur)
    x = np.zeros(n)
    for k, off in enumerate([0.0, 0.009, 0.018]):
        s = n_samples(off)
        burst = white(n_samples(0.012)) * np.exp(-np.arange(n_samples(0.012)) / (SR * 0.003))
        x[s:s + len(burst)] += burst * (0.8 if k < 2 else 1.0)
    tail = white(n) * np.exp(-np.arange(n) / (SR * 0.07))
    x[n_samples(0.02):] += tail[: n - n_samples(0.02)] * 0.8
    return sos_filter(x, "bandpass", [900, 3200]) * 1.6


def shaker(dur: float = 0.07) -> np.ndarray:
    n = n_samples(dur)
    env = adsr(n, 0.012, 0.03, 0.2, 0.02)
    return sos_filter(white(n), "highpass", 6000) * env * 0.5


def woodblock(freq: float = 1150, dur: float = 0.12) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.4 * t)) * np.exp(-t / 0.025) * 0.7


def crash(dur: float = 2.0) -> np.ndarray:
    n = n_samples(dur)
    x = sos_filter(white(n), "highpass", 4500) * np.exp(-np.arange(n) / (SR * 0.6))
    return x * 0.45


# ------------------------------------------------------------------ efectos de caricatura
def slide_whistle(f0: float, f1: float, dur: float) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    f = _glide(f0, f1, n, 0.8) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    x = np.sin(_phase(f)) + 0.08 * sos_filter(white(n), "bandpass", [1500, 4000])
    return x * adsr(n, 0.03, 0.1, 0.9, 0.06) * 0.45


def boing(f0: float = 180, dur: float = 0.7) -> np.ndarray:
    """Resorte: el tono oscila rápido y se va apagando."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    wob = 1 + 0.45 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / 0.22)
    f = f0 * wob * (1 + 0.5 * np.exp(-t / 0.05))
    x = np.sin(_phase(f) + 0.8 * np.sin(_phase(f * 2)))
    return x * np.exp(-t / 0.28) * 0.5


def pop(f0: float = 900, f1: float = 180, dur: float = 0.09) -> np.ndarray:
    n = n_samples(dur)
    f = _glide(f0, f1, n, 0.6)
    x = np.sin(_phase(f)) * np.exp(-np.arange(n) / (SR * 0.025))
    click = white(n_samples(0.004)) * 0.4
    x[: len(click)] += click
    return x * 0.8


def bloop(f0: float = 320, f1: float = 980, dur: float = 0.12) -> np.ndarray:
    n = n_samples(dur)
    f = _glide(f0, f1, n, 1.4)
    return np.sin(_phase(f)) * adsr(n, 0.005, 0.03, 0.7, 0.05) * 0.55


def zip_up(dur: float = 0.28) -> np.ndarray:
    n = n_samples(dur)
    cut = _glide(800, 7000, n, 1.0)
    x = svf_sweep(white(n), cut, q=4.0, mode="bp")
    # textura de dientes de cierre: pulsos rápidos
    teeth = 0.5 + 0.5 * np.sign(np.sin(_phase(_glide(40, 120, n))))
    return x * teeth * adsr(n, 0.01, 0.05, 0.8, 0.04) * 0.6


def twinkle(freqs: list[float], spacing: float = 0.06) -> np.ndarray:
    out = np.zeros(n_samples(spacing * len(freqs) + 1.2))
    for k, f in enumerate(freqs):
        g = glock(f, 1.0)
        s = n_samples(k * spacing)
        out[s:s + len(g)] += g * 0.7
    return out


def swish(dur: float = 0.3) -> np.ndarray:
    n = n_samples(dur)
    cut = _glide(500, 5000, n, 0.7)
    return svf_sweep(white(n), cut, q=1.5, mode="bp") * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.7


__all__ = [k for k in dir() if not k.startswith("_")]
_ = (sine,)
