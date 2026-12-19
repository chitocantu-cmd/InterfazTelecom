"""Instrumentos y efectos de sonido originales (síntesis pura, sin muestras de terceros)."""
from __future__ import annotations

import numpy as np

from dsp import (
    SR, adsr, brown, db, exp_env, fade, n_samples, peaking, pink, reverb, saturate, saw,
    sine, sos_filter, stereo, supersaw, svf_sweep, white, RNG, shelf,
)


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def note(name: str) -> float:
    """'D2', 'A#3', 'Bb3'"""
    name = name.replace("Bb", "A#").replace("Eb", "D#").replace("Ab", "G#")
    pitch, octv = name[:-1], int(name[-1])
    return hz(12 * (octv + 1) + NOTE[pitch])


# ============================================================ percusión
def kick(dur: float = 0.9, f_hi: float = 140, f_lo: float = 42, punch: float = 1.0) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.035)
    body = sine(f, n) * exp_env(n, 0.32)
    click = sos_filter(white(n_samples(0.006)), "bandpass", [1800, 6000]) * np.hanning(n_samples(0.006))
    body[: len(click)] += 0.35 * punch * click
    return saturate(body * 1.2, 1.6) * 0.9


def sub_boom(dur: float = 3.2, f_hi: float = 78, f_lo: float = 31) -> np.ndarray:
    """Impacto grave cinematográfico: barrido descendente + armónicos para que se perciba en teléfonos."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.28)
    s = sine(f, n) * np.exp(-t / 1.1)
    harm = saturate(s * 2.2, 2.5) - s * 0.6  # armónicos 2º/3º audibles en altavoces pequeños
    harm = sos_filter(harm, "lowpass", 420)
    return 0.85 * s + 0.35 * harm


def body_thump(dur: float = 0.5) -> np.ndarray:
    n = n_samples(dur)
    x = sos_filter(white(n), "bandpass", [70, 260], order=2) * exp_env(n, 0.07)
    return saturate(x * 3, 1.5) * 0.6


def transient(dur: float = 0.08, lo: float = 2500, hi: float = 12000) -> np.ndarray:
    n = n_samples(dur)
    return sos_filter(white(n), "bandpass", [lo, hi]) * exp_env(n, 0.012)


def metal_ring(f0: float = 1240, dur: float = 2.5, inharm=(1.0, 2.76, 5.40, 8.93), decay: float = 0.9) -> np.ndarray:
    """Resonancia metálica modal (placa/rejilla), sutil."""
    n = n_samples(dur)
    out = np.zeros(n)
    for i, r in enumerate(inharm):
        out += sine(f0 * r, n, RNG.random()) * exp_env(n, decay / (1 + i * 0.9)) / (1 + i)
    return out * 0.5


def snap(dur: float = 0.35) -> np.ndarray:
    """Golpe seco tipo 'snap' metálico para el contratiempo (no es un clap de librería)."""
    n = n_samples(dur)
    x = np.zeros(n)
    for k, d in enumerate([0.0, 0.007, 0.013]):
        i = n_samples(d)
        burst = sos_filter(white(n - i), "bandpass", [900, 4200]) * exp_env(n - i, 0.018 + 0.03 * (k == 2))
        x[i:] += burst * (0.7 if k < 2 else 1.0)
    tone = sine(np.full(n, 196.0), n) * exp_env(n, 0.05) * 0.35
    return saturate((x + tone) * 1.4, 1.3) * 0.6


def hat(dur: float = 0.06, tone: float = 9000, open_: bool = False) -> np.ndarray:
    n = n_samples(0.25 if open_ else dur)
    x = sos_filter(white(n), "highpass", tone) * exp_env(n, 0.09 if open_ else 0.014)
    return x * 0.5


def tick(f: float = 3100, dur: float = 0.05) -> np.ndarray:
    """Tic mecánico de precisión (FM corto)."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    m = np.sin(2 * np.pi * f * 1.41 * t) * 3 * exp_env(n, 0.006)
    return np.sin(2 * np.pi * f * t + m) * exp_env(n, 0.009) * 0.6


# ============================================================ texturas y transiciones
def riser(dur: float = 1.6, f0: float = 250, f1: float = 7000, tone: bool = True) -> np.ndarray:
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    cut = f0 * (f1 / f0) ** (t ** 1.5)
    x = svf_sweep(pink(n), cut, q=1.6, mode="bp")
    x /= np.max(np.abs(x)) + 1e-9
    amp = t ** 2.2
    out = x * amp
    if tone:
        fr = note("D3") * 2 ** (t ** 1.8 * 1.0)  # una octava hacia arriba, tensión
        out += 0.18 * saturate(saw(fr, n), 1.2) * amp * t
        out = sos_filter(out, "lowpass", 9000)
    return out


def reverse_swell(dur: float = 1.2, color: float = 1800) -> np.ndarray:
    n = n_samples(dur)
    x = sos_filter(pink(n), "bandpass", [color * 0.3, color * 3]) * exp_env(n, dur * 0.25)
    x = reverb(x, wet=0.9, t60=1.6, predelay=0.0)[:, :n]
    x = x[:, ::-1]
    return x / (np.max(np.abs(x)) + 1e-9)


def whoosh(dur: float = 0.55, f0: float = 500, f1: float = 4500, pan_from: float = -0.6, pan_to: float = 0.6) -> np.ndarray:
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    bell = np.sin(np.pi * t) ** 2.4
    cut = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) ** 1.3
    x = svf_sweep(pink(n), cut, q=1.3, mode="bp")
    x = x / (np.max(np.abs(x)) + 1e-9) * bell
    pan = pan_from + (pan_to - pan_from) * t
    ang = (pan + 1) * np.pi / 4
    return np.vstack([x * np.cos(ang), x * np.sin(ang)])


def air_shimmer(dur: float = 1.4) -> np.ndarray:
    """Barrido de luz: aire brillante con parciales suaves."""
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    bell = np.sin(np.pi * t) ** 2
    x = sos_filter(pink(n), "highpass", 5200) * 0.5
    parts = sum(sine(f, n, RNG.random()) * (0.15 / (i + 1)) for i, f in enumerate([note("A6"), note("E7"), note("D7")]))
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 7 * np.linspace(0, dur, n))
    return reverb((x + parts * trem) * bell, wet=0.6, t60=2.5)


# ============================================================ efectos mecánicos y de estudio
def breath(dur: float = 0.85) -> np.ndarray:
    """Inhalación sutil cerca del micrófono (ruido con formantes)."""
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    e = np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** 1.5 * (0.6 + 0.4 * t)
    src = pink(n)
    x = (
        sos_filter(src, "bandpass", [600, 1100]) * 0.6
        + sos_filter(src, "bandpass", [1500, 2400]) * 0.9
        + sos_filter(src, "bandpass", [2600, 4200]) * 0.5
        + sos_filter(src, "highpass", 6000) * 0.12
    )
    cut = 1800 + 1600 * t
    x = svf_sweep(x, cut, q=0.6, mode="lp") * e
    return x / (np.max(np.abs(x)) + 1e-9)


def relay_click() -> np.ndarray:
    n = n_samples(0.25)
    out = np.zeros(n)
    for d, g in [(0.0, 1.0), (0.0065, 0.45), (0.011, 0.2)]:
        i = n_samples(d)
        m = n - i
        c = sos_filter(white(m), "bandpass", [1800, 7000]) * exp_env(m, 0.0025)
        c += sine(np.full(m, 185.0), m) * exp_env(m, 0.02) * 0.6
        c += sine(np.full(m, 3150.0), m) * exp_env(m, 0.012) * 0.25
        out[i:] += g * c
    return out


def power_hum(dur: float = 2.0) -> np.ndarray:
    """Zumbido cálido de equipo encendiéndose (60 Hz, red eléctrica de México), muy discreto."""
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    x = sum(sine(np.full(n, 60.0 * k), n) / k ** 1.3 for k in range(1, 7))
    x = sos_filter(x, "lowpass", 600)
    warm = sine(note("D2") * (1 + 0.002 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR)), n) * 0.3
    return (x * 0.6 + warm) * (1 - np.exp(-t * 6)) * np.cos(t * np.pi / 2) ** 0.5


def switch_click() -> np.ndarray:
    n = n_samples(0.12)
    c = sos_filter(white(n), "bandpass", [2500, 9000]) * exp_env(n, 0.0018)
    c += sine(np.full(n, 2830.0), n) * exp_env(n, 0.018) * 0.22  # muelle
    c += sine(np.full(n, 420.0), n) * exp_env(n, 0.008) * 0.35  # cuerpo de plástico
    return c


def xlr_latch() -> np.ndarray:
    n = n_samples(0.4)
    out = np.zeros(n)
    m = n_samples(0.09)
    slide = sos_filter(white(m), "bandpass", [2200, 8000]) * np.hanning(m) * 0.35
    out[:m] += slide
    i = n_samples(0.095)
    k = relay_click()[: n - i]
    out[i : i + len(k)] += k * 0.9
    out += 0.12 * np.pad(metal_ring(2100, 0.3, decay=0.08), (0, max(0, n - n_samples(0.3))))[:n]
    return out


def ratchet(count: int = 5, spacing: float = 0.032) -> np.ndarray:
    n = n_samples(count * spacing + 0.12)
    out = np.zeros(n)
    for k in range(count):
        i = n_samples(k * spacing * (1 + 0.08 * RNG.standard_normal()))
        c = tick(2600 + RNG.random() * 500, 0.04) * (0.9 - k * 0.12)
        out[i : i + len(c)] += c[: n - i]
    return out


def mesh_focus(dur: float = 0.7) -> np.ndarray:
    """Textura de rejilla al enfocar: granos finos de ruido metálico."""
    n = n_samples(dur)
    out = np.zeros(n)
    for _ in range(70):
        i = int(RNG.random() ** 0.7 * (n - 800))
        g = sos_filter(white(400), "bandpass", [4000, 11000]) * np.hanning(400) * RNG.random()
        out[i : i + 400] += g
    return out * np.linspace(1, 0.2, n) * 0.5


def metal_sheen(dur: float = 0.9) -> np.ndarray:
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    cut = 1500 * (8000 / 1500) ** t
    x = svf_sweep(pink(n), cut, q=4.0, mode="bp")
    return x / (np.max(np.abs(x)) + 1e-9) * np.sin(np.pi * t) ** 2


def room_tone(dur: float) -> np.ndarray:
    n = n_samples(dur)
    x = sos_filter(brown(n) * 0.5 + pink(n) * 0.15, "bandpass", [40, 2500])
    return x / (np.max(np.abs(x)) + 1e-9)


# ============================================================ instrumentos tonales
def pad(notes: list[str], dur: float, cutoff=(500, 1400), attack: float = 1.2, release: float = 1.5, voices: int = 5) -> np.ndarray:
    n = n_samples(dur)
    out = np.zeros(n)
    for nm in notes:
        out += supersaw(note(nm), n, voices=voices, detune_cents=11)
    out /= max(1, len(notes)) ** 0.7
    t = np.linspace(0, 1, n)
    c0, c1 = cutoff
    cut = c0 + (c1 - c0) * np.sin(np.pi * t) ** 1.2 + 60 * np.sin(2 * np.pi * 0.25 * np.arange(n) / SR)
    out = svf_sweep(out, cut, q=0.75, mode="lp")
    return out * adsr(n, attack, 0.5, 0.85, release)


def drone(freq: float, dur: float) -> np.ndarray:
    n = n_samples(dur)
    s = sine(freq, n) + 0.35 * sine(freq * 2, n) + 0.1 * sine(freq * 3, n)
    return s / 1.45


def bass_note(freq: float, dur: float, cutoff_peak: float = 900, decay: float = 0.11) -> np.ndarray:
    n = n_samples(dur)
    x = 0.6 * saw(freq, n) + 0.5 * sine(freq, n)
    cut = 120 + cutoff_peak * exp_env(n, decay)
    x = svf_sweep(x, cut, q=1.1, mode="lp")
    return saturate(x * adsr(n, 0.004, 0.08, 0.6, 0.04) * 1.4, 1.3)


def pluck(freq: float, dur: float = 0.45, bright: float = 3200) -> np.ndarray:
    n = n_samples(dur)
    x = 0.7 * saw(freq, n) + 0.3 * saw(freq * 2.003, n)
    cut = 300 + bright * exp_env(n, 0.07)
    x = svf_sweep(x, cut, q=1.4, mode="lp") * exp_env(n, 0.22)
    return x * 0.8


def bell(freq: float, dur: float = 2.2) -> np.ndarray:
    n = n_samples(dur)
    t = np.arange(n) / SR
    m = np.sin(2 * np.pi * freq * 3.5 * t) * 1.6 * exp_env(n, 0.4)
    return np.sin(2 * np.pi * freq * t + m) * exp_env(n, 0.75) * 0.5


def stab(notes: list[str], dur: float = 1.6) -> np.ndarray:
    """Acorde de cierre (quinta abierta, sin tercera): firme y elegante."""
    n = n_samples(dur)
    x = sum(supersaw(note(nm), n, voices=7, detune_cents=14) for nm in notes) / len(notes) ** 0.6
    cut = 400 + 5200 * exp_env(n, 0.09)
    x = svf_sweep(x, cut, q=0.9, mode="lp") * exp_env(n, 0.55)
    return saturate(x * 1.6, 1.4)


__all__ = [n for n in dir() if not n.startswith("_")]
_ = (db, fade, peaking, shelf, stereo)
