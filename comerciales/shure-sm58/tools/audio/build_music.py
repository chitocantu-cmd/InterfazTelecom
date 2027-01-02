"""
Música original y diseño sonoro del comercial SM58-LC «Este año, hazte escuchar».

Todo se genera por síntesis en este archivo (sin muestras, sin librerías de terceros, sin voz):
piano de fieltro (parciales inarmónicos + martillo de fieltro), colchón cálido, bajo suave,
pulso de fieltro y efectos discretos (barrido de luz, transiciones de aire, clic del conector XLR).

Tonalidad: Re mayor, 60 BPM, rubato sobre la línea de tiempo del video (18 s):
  00–03  Dadd9   rejilla en macro, barrido de luz
  03–07  Gmaj7   SM58 de cuerpo completo
  07–11  Bm9 → Gmaj9   tres detalles (pulso de fieltro muy suave)
  11–14  Em9 → A7sus4  escenario
  14–18  Dmaj9   cierre, precio y tienda

Uso:  python tools/audio/build_music.py   →  public/audio/sm58_musica.wav (48 kHz, estéreo, 24 bits)
Mezcla: −15 LUFS integrados, pico ≤ −1.5 dBFS. Sin golpes fuertes.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from dsp import (  # noqa: E402
    SR, adsr, brown, db, exp_env, fade, limiter, n_samples, pink, place, reverb,
    shelf, sine, sos_filter, stereo, supersaw, svf_sweep, white, peaking,
)

ROOT = Path(__file__).resolve().parents[2]
DUR = 18.0
RNG = np.random.default_rng(2027)


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


NOTES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def nm(s: str) -> int:
    """'F#4' → número MIDI"""
    base = NOTES[s[0]]
    i = 1
    if s[i] == "#":
        base += 1; i += 1
    elif s[i] == "b":
        base -= 1; i += 1
    return base + 12 * (int(s[i:]) + 1)


# ============================================================ instrumentos
def felt_piano(m: int, dur: float = 3.5, vel: float = 0.6) -> np.ndarray:
    """Piano con sordina de fieltro: parciales inarmónicos, dos cuerdas levemente desafinadas."""
    f0 = hz(m)
    n = n_samples(dur)
    t = np.arange(n) / SR
    B = 0.00035 * (1 + max(0, m - 60) / 30)
    x = np.zeros(n)
    bright = 0.35 + 0.5 * vel
    for k in range(1, 14):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        amp = (1 / k ** 1.25) * np.exp(-(k - 1) * (1.2 - bright) * 0.55)
        tau = 3.2 * (f0 / 220) ** -0.35 / (1 + 0.32 * (k - 1))
        for det in (-0.7, 0.7):
            ph = RNG.random()
            x += amp * 0.5 * np.sin(2 * np.pi * (fk * (1 + det / 1731) * t + ph)) * np.exp(-t / tau)
    # doble caída (prompt + aftersound)
    x *= 0.65 + 0.35 * np.exp(-t / 0.35)
    att = 1 - np.exp(-t / 0.006)
    x *= att
    # martillo de fieltro: golpe sordo y corto
    hn = n_samples(0.05)
    ham = sos_filter(white(hn), "bandpass", [f0 * 0.8, min(3500, f0 * 6)]) * exp_env(hn, 0.008)
    x[:hn] += ham * 0.08
    x = sos_filter(x, "lowpass", 1800 + 2600 * vel)
    rel = np.ones(n)
    rn = n_samples(0.35)
    rel[-rn:] = np.linspace(1, 0, rn) ** 2
    return x * rel * vel


def warm_pad(notes: list[int], dur: float, cutoff: float = 900) -> np.ndarray:
    n = n_samples(dur)
    x = np.zeros(n)
    for m in notes:
        x += supersaw(hz(m), n, voices=5, detune_cents=7) * 0.25
        x += sine(hz(m), n) * 0.35
    t = np.linspace(0, 1, n)
    cut = cutoff * (0.75 + 0.25 * np.sin(np.pi * t))
    x = svf_sweep(x, cut, q=0.6, mode="lp")
    x *= adsr(n, min(1.4, dur * 0.35), 0.5, 0.85, min(1.2, dur * 0.3))
    return x / (len(notes) ** 0.6)


def soft_bass(m: int, dur: float) -> np.ndarray:
    n = n_samples(dur)
    f = hz(m)
    x = sine(f, n) + 0.18 * sine(2 * f, n) + 0.05 * sine(3 * f, n)
    return x * adsr(n, 0.12, 0.6, 0.7, min(0.9, dur * 0.4))


def felt_tick(bright: float = 0.5) -> np.ndarray:
    """Pulso de fieltro: golpecito amortiguado, sin ataque agresivo."""
    n = n_samples(0.09)
    x = sos_filter(white(n), "bandpass", [1800, 4200 + 2500 * bright]) * exp_env(n, 0.012)
    x += sine(170, n) * exp_env(n, 0.02) * 0.25
    return x * (1 - np.exp(-np.arange(n) / (0.0015 * SR))) * 0.5


# ============================================================ efectos de sonido (discretos)
def light_sweep(dur: float = 2.4) -> np.ndarray:
    """La luz que recorre la rejilla: aire brillante que cruza de izquierda a derecha."""
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    bell = np.sin(np.pi * t) ** 2.2
    cut = 3000 + 6000 * np.sin(np.pi * t) ** 1.5
    x = svf_sweep(pink(n), cut, q=1.1, mode="bp") * 0.5
    parts = sum(sine(hz(m), n, RNG.random()) * (0.05 / (i + 1)) for i, m in enumerate([nm("A6"), nm("E7"), nm("F#7")]))
    x = (x + parts * (0.7 + 0.3 * np.sin(2 * np.pi * 5.5 * t * dur))) * bell
    pan = -0.7 + 1.4 * t
    ang = (pan + 1) * np.pi / 4
    return np.vstack([x * np.cos(ang), x * np.sin(ang)])


def air_whoosh(dur: float = 0.7, f0: float = 400, f1: float = 2600, pan_from: float = -0.4, pan_to: float = 0.4) -> np.ndarray:
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    bell = np.sin(np.pi * t) ** 3
    cut = f0 + (f1 - f0) * np.sin(np.pi * t)
    x = svf_sweep(pink(n), cut, q=0.9, mode="bp")
    x = x / (np.max(np.abs(x)) + 1e-9) * bell
    pan = pan_from + (pan_to - pan_from) * t
    ang = (pan + 1) * np.pi / 4
    return np.vstack([x * np.cos(ang), x * np.sin(ang)])


def swell_to(dur: float = 1.2) -> np.ndarray:
    """Crescendo de aire muy suave que desemboca en el corte (sin impacto)."""
    n = n_samples(dur)
    t = np.linspace(0, 1, n)
    env = t ** 2.5 * (1 - np.clip((t - 0.93) / 0.07, 0, 1))
    x = svf_sweep(pink(n), 600 + 5000 * t ** 2, q=0.7, mode="lp") * env
    return stereo(x, 0, 0.6)


def xlr_click() -> np.ndarray:
    """Seguro del conector XLR: dos clics metálicos pequeños y cercanos."""
    out = np.zeros(n_samples(0.12))
    for at, g, f in ((0.0, 1.0, 5200), (0.034, 0.6, 6100)):
        n = n_samples(0.03)
        c = sos_filter(white(n), "bandpass", [f * 0.7, f * 1.3]) * exp_env(n, 0.003)
        c += np.sin(2 * np.pi * 2900 * np.arange(n) / SR) * exp_env(n, 0.004) * 0.3
        i = n_samples(at)
        out[i : i + n] += c * g
    return out


def glint(m: int = nm("A6"), dur: float = 2.2) -> np.ndarray:
    """Brillo suave (campana de vidrio) para la aparición del precio."""
    n = n_samples(dur)
    t = np.arange(n) / SR
    f = hz(m)
    x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.2)) * np.exp(-t / 0.7)
    return x * (1 - np.exp(-t / 0.004)) * 0.4


def room_tone(dur: float) -> np.ndarray:
    n = n_samples(dur)
    return sos_filter(brown(n), "bandpass", [60, 500]) * 0.5


# ============================================================ arreglo
CHORDS = [
    # (inicio, fin, bajo, pad, notas del piano [(t relativo, nota, velocidad)])
    (0.0, 3.0, "D2", ["D3", "A3", "E4", "F#4"],
     [(0.55, "F#5", 0.34), (1.55, "E5", 0.3), (2.25, "A5", 0.28)]),
    (3.0, 7.0, "G2", ["G3", "D4", "F#4", "B4"],
     [(0.0, "B4", 0.5), (0.0, "D5", 0.42), (0.6, "F#5", 0.38), (1.5, "A5", 0.34), (2.5, "E5", 0.32), (3.3, "D5", 0.3)]),
    (7.0, 9.0, "B1", ["B2", "F#3", "A3", "D4", "C#5"],
     [(0.0, "F#5", 0.42), (0.5, "D5", 0.32), (1.0, "C#6", 0.32), (1.5, "A5", 0.3)]),
    (9.0, 11.0, "G1", ["G2", "D3", "F#3", "A3", "B4"],
     [(0.0, "B5", 0.36), (0.5, "F#5", 0.3), (1.0, "A5", 0.32), (1.5, "D5", 0.3)]),
    (11.0, 12.6, "E2", ["E3", "B3", "D4", "F#4", "G4"],
     [(0.0, "G5", 0.42), (0.0, "B4", 0.36), (0.6, "F#5", 0.34), (1.1, "D5", 0.3)]),
    (12.6, 14.0, "A1", ["A2", "E3", "G3", "D4", "E4"],
     [(0.0, "E5", 0.38), (0.45, "D5", 0.32), (0.9, "C#5", 0.34)]),
    (14.0, 18.0, "D2", ["D3", "A3", "C#4", "E4", "F#4"],
     [(0.0, "D4", 0.5), (0.0, "A4", 0.44), (0.0, "F#5", 0.46), (0.06, "C#6", 0.34), (0.9, "E5", 0.3), (1.9, "A5", 0.28)]),
]


def build() -> np.ndarray:
    N = n_samples(DUR)
    piano = np.zeros((2, N)); pad = np.zeros((2, N)); bass = np.zeros((2, N))
    pulse = np.zeros((2, N)); sfx = np.zeros((2, N))

    for i, (a, b, bn, pn, pno) in enumerate(CHORDS):
        tail = 1.2 if i < len(CHORDS) - 1 else 0.0
        length = (b - a) + tail
        p = warm_pad([nm(x) for x in pn], length, cutoff=700 + 120 * i)
        place(pad, stereo(p, 0, 0.8), a - (0.25 if i else 0), 1.0)
        if i > 0:
            place(bass, soft_bass(nm(bn), b - a + 0.4), a, 1.0)
        for (dt, nt, v) in pno:
            m = nm(nt)
            place(piano, stereo(felt_piano(m, 4.0, v), np.clip((m - 66) / 24, -0.5, 0.5), 0.15), a + dt, 1.0)

    # pulso de fieltro en corcheas, sólo 7–14 s, con dinámica que respira
    t = 7.0
    k = 0
    while t < 13.95:
        acc = 1.0 if k % 2 == 0 else 0.55
        g = acc * (0.55 if t < 11 else 0.8) * (0.85 + 0.3 * RNG.random())
        place(pulse, stereo(felt_tick(0.35 + 0.3 * (k % 2)), 0.25 * (-1) ** k, 0.2), t + RNG.normal(0, 0.004), g)
        t += 0.5
        k += 1

    # efectos
    place(sfx, light_sweep(2.5), 0.25, 0.55)
    place(sfx, swell_to(1.1), 1.95, 0.35)
    for at, (f0, f1) in zip((6.93, 8.26, 9.6, 10.93), ((350, 2200), (420, 2600), (380, 2400), (300, 1900))):
        place(sfx, air_whoosh(0.6, f0, f1, -0.35, 0.35), at - 0.3, 0.16)
    place(sfx, stereo(xlr_click(), 0.15), 10.05, 0.22)
    place(sfx, stereo(room_tone(3.0), 0, 0.9), 11.0, 0.05)
    place(sfx, stereo(glint(nm("A6")), 0.2, 0.5), 14.55, 0.2)
    place(sfx, stereo(glint(nm("E7"), 1.8), -0.2, 0.5), 15.35, 0.1)

    # buses
    piano = shelf(piano, 250, -2, "low")
    piano_w = reverb(piano, wet=0.42, t60=2.8, predelay=0.03, damp=0.55)[:, :N]
    pad_w = reverb(pad, wet=0.35, t60=3.2, predelay=0.02, damp=0.6)[:, :N]
    pulse_w = reverb(pulse, wet=0.28, t60=1.6, predelay=0.015, damp=0.6)[:, :N]
    sfx_w = reverb(sfx, wet=0.3, t60=2.2, predelay=0.02, damp=0.5)[:, :N]
    bass = sos_filter(bass, "lowpass", 320)

    mix = (piano_w * db(-3) + pad_w * db(-13) + bass * db(-11) + pulse_w * db(-17) + sfx_w * db(-6))
    mix = peaking(mix, 3200, -1.5, 0.8)  # suaviza presencia: nada estridente en teléfonos
    mix = sos_filter(mix, "highpass", 32)
    mix = fade(mix, 0.25, 1.6)
    return mix


def loudness(x: np.ndarray) -> float:
    import pyloudnorm as pyln
    return pyln.Meter(SR).integrated_loudness(x.T)


def master(x: np.ndarray, target: float = -15.0, peak: float = -1.5) -> np.ndarray:
    for _ in range(3):
        x = x * db(target - loudness(x))
        x = limiter(x, peak, lookahead=0.005, release=0.12)
    return x


def main() -> None:
    import soundfile as sf
    x = master(build())
    out = ROOT / "public" / "audio" / "sm58_musica.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, x.T.astype(np.float32), SR, subtype="PCM_24")
    print(f"{out}  LUFS={loudness(x):.2f}  pico={20*np.log10(np.max(np.abs(x))):.2f} dBFS  dur={x.shape[1]/SR:.3f}s")


if __name__ == "__main__":
    main()
