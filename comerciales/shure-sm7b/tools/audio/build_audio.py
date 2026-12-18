"""Construye la banda sonora completa del comercial a partir de src/config/timeline.json.

Salidas:
  public/audio/master_vo.wav      mezcla final con locución (-14 LUFS, -1 dBTP)
  public/audio/master_novo.wav    versión sin locución (música sin ducking)
  public/audio/stems/*.wav        música, música con ducking, efectos y locución por separado
  src/config/vo-timing.json       inicio y fin reales de cada frase (para subtítulos)

Uso:  python tools/audio/build_audio.py            (desde la raíz del proyecto)
La locución se lee de audio-src/vo/<id>.wav (generada con tools/voice/generate_vo.py
o grabada por un locutor: basta con reemplazar los archivos y volver a ejecutar).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).parent))
from dsp import (  # noqa: E402
    SR, compress, db, delay_pingpong, envelope_follower, fade, limiter, n_samples, peaking,
    place, reverb, shelf, sos_filter, stereo,
)
import instruments as I  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TL = json.loads((ROOT / "src/config/timeline.json").read_text())
DUR = TL["durationSec"]
N = n_samples(DUR)
BEAT = 60 / TL["bpm"]
G0 = TL["gridStartSec"]
SFXT = TL["sfx"]


def beat(b: float) -> float:
    """Tiempo absoluto del pulso b (0 = inicio de la rejilla, 3.0 s)."""
    return G0 + b * BEAT


def buf() -> np.ndarray:
    return np.zeros((2, N))


# ====================================================================== MÚSICA
def build_music() -> dict[str, np.ndarray]:
    drone_b, pad_b, rhythm_b, bass_b, hits_b, fx_b = buf(), buf(), buf(), buf(), buf(), buf()

    # --- drone de Re (pedal armónico de todo el comercial)
    d = I.drone(I.note("D1"), 23.2)
    env = np.interp(np.arange(len(d)) / SR, [0, 1.6, 3.0, 6.0, 11.0, 17.0, 21.0, 23.2], [0, 0.35, 0.8, 0.85, 0.9, 1.0, 0.8, 0.0])
    place(drone_b, d * env, 1.0, db(-21))
    d2 = I.pad(["D2", "A2"], 23.2, cutoff=(260, 520), attack=1.5, release=1.0, voices=3)
    place(drone_b, stereo(d2 * env, width=1.0), 1.0, db(-17))

    # --- pads (armonía mínima: i - VI - iv, cierre en quinta abierta)
    sections = [
        (["D2", "A2", "F3", "E4"], 3.0, 3.2, (500, 1500), -11),          # revelación
        (["D2", "A2", "F3", "C4", "E4"], 6.0, 2.2, (700, 1900), -13),   # precisión
        (["D2", "Bb2", "F3", "A3", "D4"], 8.0, 3.1, (800, 2200), -13),
        (["D2", "A2", "F3", "C4", "E4"], 11.0, 2.2, (900, 2600), -13),  # crear
        (["Bb1", "F2", "D3", "A3", "C4"], 13.0, 2.2, (900, 2800), -13),
        (["G1", "D2", "Bb2", "F3", "A3"], 15.0, 2.2, (1000, 3000), -13),
        (["Bb1", "F2", "D3", "A3", "C4", "F4"], 17.0, 2.2, (1200, 3600), -12),  # héroe
        (["D2", "A2", "D3", "E3", "A3", "D4"], 19.0, 5.0, (900, 2400), -12),   # cierre
    ]
    for notes, at, dur, cut, g in sections:
        p = I.pad(notes, dur + 0.9, cutoff=cut, attack=0.35 if at != 3.0 else 1.4, release=0.9)
        place(pad_b, stereo(p, 0, width=1.0), at, db(g))
    pad_b = reverb(pad_b, wet=0.45, t60=3.4, predelay=0.03)[:, :N]

    # --- precisión: tics de 16avos (reloj, mecánica fina) con crescendo
    for k in range(int((11.0 - 6.0) / (BEAT / 4))):
        t = 6.0 + k * BEAT / 4
        if t >= 10.92:
            break
        acc = 1.0 if k % 4 == 2 else (0.55 if k % 2 == 0 else 0.35)
        cres = 0.45 + 0.55 * (t - 6.0) / 5.0
        place(rhythm_b, stereo(I.tick(3100 + 300 * (k % 3), 0.04), pan=0.35 if k % 2 else -0.35), t, db(-22) * acc * cres)
    # bajo pulsante en corcheas desde 7.0
    for k in range(int((10.92 - 7.0) / (BEAT / 2))):
        t = 7.0 + k * BEAT / 2
        f = I.note("D1") if (k // 8) % 2 == 0 else I.note("D1")
        place(bass_b, I.bass_note(f * 2, BEAT / 2 * 0.95, cutoff_peak=900 + 160 * k / 8), t, db(-15) * (0.7 + 0.3 * (k % 2 == 0)))
    for t in (7.0, 9.0):
        place(rhythm_b, I.kick(0.8, 120, 40, 0.6), t, db(-12))

    # --- crear: groove de medio tiempo, firme pero cinematográfico
    roots = {11.0: "D1", 13.0: "Bb0", 15.0: "G0"}
    for bar_start, root in roots.items():
        for b in np.arange(0, 4, 0.5):
            t = bar_start + b * BEAT
            if t >= 16.92:
                continue
            place(bass_b, I.bass_note(I.note(root) * 2, BEAT / 2 * 0.92, cutoff_peak=1800), t, db(-14) * (1.0 if b % 1 == 0 else 0.7))
        for b, g in [(0, 0), (1.75, -4), (2.5, -6)]:
            place(rhythm_b, I.kick(0.9, 150, 48, 1.0), bar_start + b * BEAT, db(-12 + g))
        place(rhythm_b, reverb(I.snap(), wet=0.35, t60=1.4)[:, : n_samples(1.2)], bar_start + 2 * BEAT, db(-13))
        for b in np.arange(0, 4, 0.25):
            t = bar_start + b * BEAT
            if t >= 16.92:
                continue
            acc = 1.0 if (b % 1) == 0.5 else 0.45
            place(rhythm_b, stereo(I.hat(0.05, 8500), pan=0.4 if (b * 4) % 2 else -0.3), t, db(-27) * acc)
    # motivo pulsado (arpegio) con eco: identidad melódica sobria
    motif = ["D4", "A4", "F4", "E4", "D4", "A4", "C5", "A4"]
    arp_b = buf()
    for k in range(24):
        t = 11.0 + k * BEAT / 2
        if t >= 16.92:
            break
        nm = motif[k % len(motif)]
        if 13.0 <= t < 15.0:
            nm = {"F4": "F4", "E4": "D4", "C5": "C5"}.get(nm, nm)
        place(arp_b, stereo(I.pluck(I.note(nm), 0.42, 2600 + 700 * (k % 4 == 0)), pan=-0.25 if k % 2 else 0.25), t, db(-14))
    arp_b = delay_pingpong(arp_b, BEAT * 0.75, feedback=0.4, mix=0.35)[:, :N]
    arp_b = reverb(arp_b, wet=0.3, t60=2.2)[:, :N]
    rhythm_b += arp_b

    # --- héroe: latido grave lento + campanas
    for t in (19.0,):
        place(rhythm_b, I.kick(1.2, 110, 38, 0.3), t, db(-14))
    for t, nm in [(17.02, "A5"), (18.5, "D6"), (20.0, "E6")]:
        place(fx_b, stereo(reverb(I.bell(I.note(nm), 2.4), wet=0.55, t60=3.0)[0], pan=0.2), t, db(-20))

    # --- cierre: tic de reloj muy discreto y acorde final
    for k in range(6):
        place(rhythm_b, stereo(I.tick(2400, 0.03), pan=0.2), 21.5 + k * BEAT, db(-32))
    st = I.stab(["D2", "A2", "D3", "A3", "D4"], 1.8)
    place(hits_b, reverb(stereo(st, width=1.0), wet=0.4, t60=2.6), 24.0, db(-11))

    # --- impactos sincronizados con la imagen
    for t in TL["sfx"]["hits"]:
        big = t in (3.0, 17.0, 24.0)
        place(hits_b, I.sub_boom(3.0 if big else 2.2, 86 if big else 74, 34), t, db(-10 if big else -12))
        place(hits_b, I.body_thump(), t, db(-8))
        place(hits_b, reverb(stereo(I.transient(0.08), width=0.6), wet=0.5, t60=2.8), t, db(-11 if big else -14))
        place(hits_b, reverb(stereo(I.metal_ring(1180 if big else 1480, 2.8), width=1.0), wet=0.6, t60=3.2), t, db(-20))
    for t in TL["sfx"]["softHits"]:
        place(hits_b, I.sub_boom(2.0, 60, 30), t, db(-14))
        place(hits_b, I.whoosh(0.7, 300, 2600, 0.5, -0.5), t - 0.35, db(-18))

    # --- subidas y respiraciones invertidas antes de cada golpe
    place(fx_b, I.reverse_swell(1.4, 1400), 3.0 - 1.4, db(-17))
    place(fx_b, stereo(I.riser(1.9, 220, 6500), width=0.8), 11.0 - 1.9, db(-18))
    place(fx_b, I.reverse_swell(1.0, 2600), 11.0 - 1.0, db(-18))
    place(fx_b, stereo(I.riser(1.6, 250, 7000), width=0.8), 17.0 - 1.6, db(-19))
    place(fx_b, I.reverse_swell(1.2, 1800), 17.0 - 1.2, db(-16))
    place(fx_b, I.reverse_swell(0.6, 2200), 24.0 - 0.6, db(-15))

    # bus: graves controlados (los teléfonos no reproducen sub; lo que importa son los armónicos)
    for s in (drone_b, bass_b, hits_b, rhythm_b):
        s[:] = shelf(s, 90, -3.5, "low")
    stems = {"drone": drone_b, "pad": pad_b, "rhythm": rhythm_b, "bass": bass_b, "hits": hits_b, "fx": fx_b}
    # silencio estratégico antes de los golpes (corte limpio)
    for t, width in [(SFXT["preHitSilence"], 3.0 - SFXT["preHitSilence"]), (10.92, 0.08), (16.92, 0.08), (23.92, 0.08)]:
        g = np.ones(N)
        a, b = n_samples(t), n_samples(t + width)
        ramp = n_samples(0.012)
        g[a - ramp : a] = np.linspace(1, 0, ramp)
        g[a:b] = 0
        for k, s in stems.items():
            if k == "hits":
                continue  # los impactos viven en el tiempo del golpe, no antes
            s *= g
    # final: cola natural y silencio total en el último cuadro
    end = np.ones(N)
    a = n_samples(24.55)
    end[a:] = np.cos(np.linspace(0, np.pi / 2, N - a)) ** 2
    for s in stems.values():
        s *= end
    return stems


# ====================================================================== EFECTOS
def build_sfx() -> np.ndarray:
    b = buf()
    # tono de sala casi imperceptible en la apertura: el silencio "suena" a estudio real
    rt = I.room_tone(3.0)
    place(b, stereo(rt * np.linspace(0.3, 1, len(rt)), width=1.0), 0.0, db(-50))
    place(b, stereo(I.breath(0.9), width=0.3), SFXT["breath"], db(-27))
    place(b, reverb(stereo(I.relay_click(), pan=0.1), wet=0.18, t60=0.7), SFXT["powerOn"], db(-15))
    place(b, stereo(I.power_hum(1.95), width=0.5), SFXT["powerOn"] + 0.02, db(-31))
    place(b, I.air_shimmer(1.5), SFXT["lightSweep"], db(-24))
    place(b, reverb(stereo(I.bell(I.note("A6"), 1.8), pan=0.15), wet=0.5, t60=2.5), SFXT["nameTing"], db(-26))
    m = SFXT["mechanical"]
    place(b, stereo(I.mesh_focus(0.8), width=0.8), m["grille"], db(-22))
    place(b, I.whoosh(0.45, 600, 5000, -0.5, 0.5), m["grille"] - 0.2, db(-24))
    place(b, stereo(I.metal_sheen(0.9), pan=-0.2, width=0.6), m["body"] - 0.1, db(-24))
    place(b, reverb(stereo(I.xlr_latch(), pan=0.15), wet=0.15, t60=0.6), m["xlr"] - 0.08, db(-15))
    place(b, reverb(stereo(I.ratchet(5), pan=-0.1), wet=0.12, t60=0.5), m["mount"], db(-19))
    for k, t in enumerate([m["switches"], m["switches"] + 0.22]):
        place(b, reverb(stereo(I.switch_click(), pan=0.12 * (1 if k else -1)), wet=0.12, t60=0.5), t, db(-15))
    # transiciones de cámara en el montaje
    for t in TL["cuts"]["create"][1:]:
        place(b, I.whoosh(0.42, 500, 4200, -0.7, 0.7), t - 0.24, db(-21))
        place(b, stereo(I.transient(0.05, 3000, 10000)), t, db(-24))
    for t in TL["cuts"]["precision"][1:]:
        place(b, I.whoosh(0.32, 900, 6000, 0.6, -0.6), t - 0.16, db(-27))
    return b


# ====================================================================== LOCUCIÓN
def process_vo(x: np.ndarray, sr: int) -> np.ndarray:
    if x.ndim == 2:
        x = x.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g)
    x = x / (np.max(np.abs(x)) + 1e-9)
    x = sos_filter(x, "highpass", 75, order=2)
    x = shelf(x, 140, 2.5, "low")         # cuerpo y cercanía (efecto de proximidad)
    x = peaking(x, 320, -2.5, 1.0)        # menos "caja"
    x = peaking(x, 3800, 2.0, 0.9)        # presencia e inteligibilidad
    x = shelf(x, 9500, 1.5, "high")       # aire
    # de-esser simple: comprime sólo la banda sibilante
    s_band = sos_filter(x, "bandpass", [5500, 9500])
    env = envelope_follower(s_band, 0.002, 0.05)
    gr = np.minimum(1, (db(-22) / (env + 1e-9)) ** 0.5)
    x = x - s_band + s_band * gr
    x = compress(x, -20, 3.0, 0.006, 0.12, makeup_db=4)
    return x / (np.max(np.abs(x)) + 1e-9)


def build_vo() -> tuple[np.ndarray, list[dict]]:
    b = buf()
    timing = []
    vo_dir = ROOT / "audio-src/vo"
    for item in TL["vo"]:
        f = vo_dir / f"{item['id']}.wav"
        x, sr = sf.read(f)
        x = process_vo(x, sr)
        dur = len(x) / SR
        place(b, stereo(x), item["at"], db(-3))
        timing.append({"id": item["id"], "text": item["text"], "start": item["at"], "end": round(item["at"] + dur, 3), "caption": item.get("caption", True)})
    # sala muy corta y discreta: la voz se siente en un espacio real, no seca de laboratorio
    b = reverb(b, wet=0.08, t60=0.55, predelay=0.012, damp=0.7)[:, :N]
    return b, timing


def duck_curve(vo: np.ndarray, depth_db: float = -9.0) -> np.ndarray:
    env = envelope_follower(vo, 0.02, 0.35)
    env = env / (np.max(env) + 1e-9)
    act = np.clip(env * 6, 0, 1)
    look = n_samples(0.08)
    act = np.concatenate([act[look:], np.zeros(look)])  # anticipación
    win = np.hanning(n_samples(0.18))
    act = np.convolve(act, win / win.sum(), mode="same")
    return db(depth_db) ** np.clip(act, 0, 1)


# ====================================================================== MEZCLA
def loudness(x: np.ndarray) -> float:
    import pyloudnorm as pyln

    return pyln.Meter(SR).integrated_loudness(x.T)


def master(x: np.ndarray, target_lufs: float = -14.0) -> np.ndarray:
    x = sos_filter(x, "highpass", 25, order=2)
    x = compress(x, -16, 1.8, 0.03, 0.25)  # cohesión
    for _ in range(3):
        lu = loudness(x)
        x = x * db(target_lufs - lu)
        x = limiter(x, -1.2)
    return x


def write(path: Path, x: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, x.T.astype(np.float32), SR, subtype="PCM_24")


def main() -> None:
    print("música…")
    stems = build_music()
    music = sum(stems.values())
    print("efectos…")
    sfx = build_sfx()
    print("locución…")
    vo, timing = build_vo()

    duck = duck_curve(vo, -10.0)
    hits = stems["hits"]
    hits_low = sos_filter(hits, "lowpass", 140, order=4)
    hits_high = hits - hits_low
    # los graves del golpe se mantienen (no compiten con la voz); el resto se aparta para la palabra
    music_ducked = (music - hits) * duck + hits_low * np.sqrt(duck) + hits_high * duck

    mix_vo = music_ducked * db(-1.0) + sfx * db(4.0) + vo * db(0.0)
    mix_novo = music * db(-1.0) + sfx * db(4.0)

    out = ROOT / "public/audio"
    write(out / "stems/music.wav", music)
    write(out / "stems/music_ducked.wav", music_ducked)
    write(out / "stems/sfx.wav", sfx)
    write(out / "stems/vo.wav", vo)
    m_vo, m_novo = master(mix_vo), master(mix_novo)
    write(out / "master_vo.wav", m_vo)
    write(out / "master_novo.wav", m_novo)
    (ROOT / "src/config/vo-timing.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False))

    import pyloudnorm as pyln

    meter = pyln.Meter(SR)
    for name, x in [("music", music), ("music_ducked", music_ducked), ("sfx", sfx), ("vo", vo), ("master_vo", m_vo), ("master_novo", m_novo)]:
        print(f"{name:14s} LUFS {meter.integrated_loudness(x.T):6.1f}  pico {20*np.log10(np.max(np.abs(x))+1e-12):6.1f} dBFS")
    for t in timing:
        print(f"  {t['id']} {t['start']:6.2f}–{t['end']:6.2f}  {t['text']}")


if __name__ == "__main__":
    main()
