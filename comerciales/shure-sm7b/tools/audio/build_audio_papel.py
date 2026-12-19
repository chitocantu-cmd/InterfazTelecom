"""Banda sonora de la versión Papel ("Monterrey te escucha"): música original cálida de noche (guitarra de nylon,
piano eléctrico, caja de música, escobillas) y efectos de papel sincronizados con src/config/timeline-papel.json.

Salidas: public/audio/papel_vo.wav, public/audio/papel_novo.wav, src/config/vo-timing-papel.json
Locución: audio-src/vo-papel/<id>.wav (voz sintética: tools/voice/disenar_voz_qwen.py → locutar_chatterbox_mx.py → cortar_frases.py;
          para usar un locutor real basta con reemplazar esos archivos y volver a ejecutar).
Uso:      python tools/audio/build_audio_papel.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).parent))
from build_audio import ROOT, duck_curve, master, write  # noqa: E402
from dsp import (  # noqa: E402
    SR, compress, db, delay_pingpong, envelope_follower, n_samples, peaking, place, reverb, shelf, sos_filter, stereo,
)
import instruments as I  # noqa: E402
import papel_instruments as P  # noqa: E402

TL = json.loads((ROOT / "src/config/timeline-papel.json").read_text())
DUR = TL["durationSec"]
N = n_samples(DUR)
BEAT = 60 / TL["bpm"]
G0 = TL["gridStartSec"]
SFX = TL["sfx"]
SILENCES = [SFX["preHitSilence"], 16.92, 23.92]
NOTE = I.note


def buf() -> np.ndarray:
    return np.zeros((2, N))


# compás → acorde (un compás = 2 s desde 3.0)
CHORDS = {
    3.0: ["G3", "B3", "D4", "F#4"],     # Gmaj7
    5.0: ["A3", "C#4", "E4", "F#4"],    # A6
    7.0: ["F#3", "A3", "C#4", "E4"],    # F#m7
    9.0: ["B2", "F#3", "A3", "D4"],     # Bm7
    11.0: ["G3", "B3", "D4", "F#4"],
    13.0: ["A3", "C#4", "E4", "F#4"],
    15.0: ["F#3", "A3", "C#4", "E4"],
    17.0: ["B2", "F#3", "A3", "D4"],
    19.0: ["G2", "D3", "F#3", "B3"],    # Gmaj7 abierto
    21.0: ["E3", "G3", "B3", "D4", "F#4"],  # Em9
    23.0: ["A2", "D3", "E3", "G3"],     # A7sus4
}
ROOTS = {3.0: "G2", 5.0: "A2", 7.0: "F#2", 9.0: "B1", 11.0: "G2", 13.0: "A2", 15.0: "F#2", 17.0: "B1", 19.0: "G2", 21.0: "E2", 23.0: "A1"}
FINAL = ["D3", "F#3", "A3", "C#4", "E4"]  # Dmaj9 en el golpe final


def chord_at(t: float) -> tuple[list[str], str]:
    k = max(x for x in CHORDS if x <= t) if t >= 3.0 else 3.0
    return CHORDS[k], ROOTS[k]


def word_times(item: dict, dur: float) -> list[float]:
    """Instante aproximado de cada palabra (proporcional a su largo), para los 'pops' de las letras de papel."""
    words = item["text"].split()
    w = np.array([max(2, len(x)) for x in words], float)
    starts = np.concatenate([[0], np.cumsum(w)[:-1]]) / w.sum()
    return [item["at"] + s * dur for s in starts]


# ====================================================================== MÚSICA
def build_music() -> dict[str, np.ndarray]:
    st = {k: buf() for k in ["intro", "keys", "guitar", "bass", "drums", "hits", "box"]}

    # --- 0–3 s: la ciudad duerme. Pedal suave y una frase de caja de música
    d = I.pad(["D2", "A2", "E3"], 3.4, cutoff=(300, 700), attack=1.4, release=0.6, voices=3)
    place(st["intro"], stereo(d, width=1.0), 0.0, db(-24))
    for nm, at in [("F#5", 0.55), ("A5", 0.95), ("E5", 1.35), ("D5", 1.75), ("A5", 2.15), ("B5", 2.45)]:
        place(st["box"], stereo(P.music_box(NOTE(nm), 1.4), pan=0.2), at, db(-21))

    # --- golpes: 3.0 (entramos por la ventana), 17.0 (el SM7B), 24.0 (final); 21.0 suave (amanece)
    def hit(t: float, notes: list[str], big: bool = True) -> None:
        place(st["hits"], stereo(I.kick(0.6, 120, 44, 0.9)), t, db(-8 if big else -13))
        place(st["hits"], stereo(I.sub_boom(1.6, 70, 34)), t, db(-14 if big else -20))
        for k, nm in enumerate(notes):
            place(st["hits"], stereo(P.epiano(NOTE(nm), 2.4, 1.0), pan=-0.3 + 0.15 * k), t + 0.012 * k, db(-15 if big else -18))

    hit(3.0, CHORDS[3.0])
    hit(17.0, ["B2", "F#3", "A3", "D4", "F#4"])
    hit(21.0, CHORDS[21.0], big=False)
    hit(24.0, FINAL)

    # --- piano eléctrico: acorde por compás (3–11 sostenido; 11–21 a contratiempo)
    for t0 in np.arange(5.0, 23.0, 2.0):
        notes, _ = chord_at(t0)
        if t0 in (17.0, 21.0):
            continue
        if 11.0 <= t0 < 21.0:
            for off in (0.5, 1.25, 1.5):
                for k, nm in enumerate(notes):
                    place(st["keys"], stereo(P.epiano(NOTE(nm), 0.5, 0.55), pan=-0.25 + 0.15 * k), t0 + off + 0.008 * k, db(-21))
        else:
            for k, nm in enumerate(notes):
                place(st["keys"], stereo(P.epiano(NOTE(nm), 2.1, 0.7), pan=-0.25 + 0.15 * k), t0 + 0.01 * k, db(-17))
    # 23.0: A7sus4 sostenido que resuelve en 24.0
    for k, nm in enumerate(CHORDS[23.0]):
        place(st["keys"], stereo(P.epiano(NOTE(nm), 1.0, 0.6), pan=-0.2 + 0.12 * k), 23.0 + 0.01 * k, db(-18))
    st["keys"] = reverb(st["keys"], wet=0.22, t60=1.8)[:, :N]

    # --- guitarra de nylon: arpegio a corcheas (3.5–17), más denso en 11–17; motivo en el héroe
    for b in np.arange((3.5 - G0) / BEAT, (16.92 - G0) / BEAT, 0.5):
        t = G0 + b * BEAT
        notes, root = chord_at(t)
        seq = [root[:-1] + str(int(root[-1]) + 1), notes[1], notes[2], notes[-1], notes[2], notes[1]]
        i = int(round(b * 2))
        nm = seq[i % len(seq)]
        g = -19 if t < 6.0 else (-20 if t < 11.0 else -18)
        place(st["guitar"], stereo(P.nylon(NOTE(nm), 1.4, 0.45), pan=0.3 if i % 2 else -0.15), t, db(g))
    # héroe (17–21): frase de guitarra + caja de música que contesta
    motif = [("F#4", 0.0), ("A4", 0.5), ("B4", 1.0), ("D5", 1.5), ("C#5", 2.25), ("B4", 2.5), ("A4", 3.0), ("F#4", 3.5)]
    for nm, off in motif:
        place(st["guitar"], stereo(P.nylon(NOTE(nm), 1.6, 0.6), pan=0.1), 17.25 + off, db(-16))
    for nm, off in [("D6", 0.75), ("F#6", 1.75), ("A5", 2.75), ("B5", 3.25)]:
        place(st["box"], stereo(P.music_box(NOTE(nm), 1.3), pan=-0.2), 17.25 + off, db(-24))
    # cierre: la caja de música dice la frase de la apertura y termina en el acorde final
    for nm, off in [("F#5", 0.5), ("A5", 0.9), ("E5", 1.3), ("D5", 1.7), ("A5", 2.1), ("B5", 2.4)]:
        place(st["box"], stereo(P.music_box(NOTE(nm), 1.3), pan=0.15), 21.0 + off, db(-21))
    for k, nm in enumerate(["D5", "F#5", "A5", "D6", "E6"]):
        place(st["box"], stereo(P.music_box(NOTE(nm), 1.6), pan=-0.3 + 0.15 * k), 24.0 + 0.07 * k, db(-19))
    st["box"] = delay_pingpong(st["box"], BEAT * 0.75, feedback=0.3, mix=0.25)[:, :N]
    st["box"] = reverb(st["box"], wet=0.35, t60=2.6)[:, :N]
    st["guitar"] = reverb(st["guitar"], wet=0.18, t60=1.4)[:, :N]

    # --- bajo suave: negras en 6–11, corcheas con salto en 11–21
    for b in np.arange((6.0 - G0) / BEAT, (23.9 - G0) / BEAT, 0.5):
        t = G0 + b * BEAT
        _, root = chord_at(t)
        f = NOTE(root)
        if t < 11.0:
            if b % 1 != 0:
                continue
            place(st["bass"], stereo(P.soft_bass(f, 0.45)), t, db(-15))
        elif t < 21.0:
            ff = f * (2 if (b % 2) == 1.5 else 1)
            place(st["bass"], stereo(P.soft_bass(ff, 0.42)), t, db(-14 if b % 1 == 0 else -18))
        else:
            if b % 2 != 0:
                continue
            place(st["bass"], stereo(P.soft_bass(f, 0.9)), t, db(-16))

    # --- batería de escobillas: entra suave en 6, completa en 11–21
    for b in np.arange((6.0 - G0) / BEAT, (20.92 - G0) / BEAT, 0.25):
        t = G0 + b * BEAT
        full = 11.0 <= t < 21.0
        beat_in_bar = b % 4
        if full and beat_in_bar in (0.0, 1.5, 2.5):
            place(st["drums"], stereo(I.kick(0.4, 110, 46, 0.7)), t, db(-14 if beat_in_bar == 0 else -18))
        if beat_in_bar in (1.0, 3.0):
            place(st["drums"], stereo(P.brush(0.3, 0.7), pan=0.1, width=0.4), t, db(-17 if full else -22))
        if b % 0.5 == 0:
            place(st["drums"], stereo(P.shaker_soft(), pan=0.35), t + 0.25, db(-26 if full else -30))
        elif full:
            place(st["drums"], stereo(P.shaker_soft(0.05), pan=0.4), t, db(-31))

    # silencios antes de los golpes
    gate = np.ones(N)
    for s in SILENCES:
        i0, i1 = n_samples(s), n_samples(s + 0.08)
        gate[i0:i1] = 0
        r = n_samples(0.012)
        gate[i0 - r : i0] = np.linspace(1, 0, r)
    for k in st:
        if k != "hits":
            st[k] *= gate
    tail = np.ones(N)
    i0 = n_samples(24.5)
    tail[i0:] = np.linspace(1, 0, N - i0) ** 2
    for k in st:
        st[k] *= tail
    return st


# ====================================================================== EFECTOS
def build_sfx(vo_timing: list[dict]) -> np.ndarray:
    b = buf()
    vt = {v["id"]: v for v in vo_timing}

    def pops(item_id: str, gain: float, offset: float = -0.04) -> None:
        v = vt[item_id]
        for k, t in enumerate(word_times({"text": v["text"], "at": v["start"]}, v["end"] - v["start"])):
            place(b, stereo(P.paper_pop(seed=k + len(item_id)), pan=-0.3 + 0.15 * k), t + offset, db(gain))

    # --- noche: grillos y ciudad lejana (0–6.0); vuelven bajito en la azotea
    amb = buf()
    place(amb, stereo(P.crickets(6.4), width=1.0), 0.0, db(-31))
    place(amb, stereo(P.city_far(6.4), width=0.8), 0.0, db(-34))
    place(amb, stereo(P.crickets(5.0, seed=11), width=1.0), 11.0, db(-36))
    place(amb, stereo(P.city_far(10.0), width=0.8), 11.0, db(-38))
    env = np.interp(np.arange(N) / SR, [0, 0.8, 2.9, 3.0, 3.1, 5.8, 6.1, 11.0, 11.6, 16.9, 17.0, 21.0], [0, 1, 1, 0.25, 0.25, 0.25, 0, 0, 1, 1, 0.6, 0])
    b += amb * env

    # --- 01: la lámpara se enciende con parpadeo; letras; la cámara entra por la ventana
    for t in (0.30, 0.34, 0.38, 0.42):
        place(b, stereo(P.lamp_click(), pan=0.15), t, db(-22))
    pops("p1", -24)
    place(b, stereo(P.paper_slide(0.7, 900, 5000)), 2.3, db(-22))
    place(b, stereo(P.paper_slide(0.35, 2000, 6000), pan=-0.3), 2.5, db(-26))  # las palabras salen volando

    # --- 02: listón de la voz y letras; la cámara entra a la rejilla
    place(b, stereo(P.paper_pop(0.14)), 3.0, db(-20))
    pops("p2", -23)
    place(b, stereo(P.paper_slide(1.6, 700, 2600, seed=5), pan=0.2, width=0.6), 3.3, db(-27))
    place(b, stereo(P.paper_slide(0.6, 900, 5500)), 5.4, db(-22))

    # --- 03: etiquetas, barridos de cámara, frases; la hoja se rasga hacia la escena 4
    for k, t in enumerate(SFX["tags"]):
        place(b, stereo(P.tag_flap(seed=k), pan=-0.2 + 0.2 * k), t, db(-18))
    for t in (7.45, 8.95):
        place(b, stereo(P.paper_slide(0.32, 1200, 5000, seed=int(t))), t, db(-23))
    for pid in ("p3", "p4", "p5"):
        pops(pid, -25)
    place(b, stereo(P.paper_rip(0.5), width=0.5), 10.55, db(-14))
    place(b, stereo(P.paper_slide(0.45, 800, 3000, seed=9), width=0.5), 11.0, db(-22))

    # --- 04: ventanas que se encienden (clic + campanita), rótulos, cámara que sube, el anuncio
    for k, t in enumerate(SFX["windowLights"]):
        place(b, stereo(I.switch_click(), pan=-0.2 if k % 2 == 0 else 0.25), t, db(-17))
        place(b, reverb(stereo(P.music_box(NOTE(["A5", "C#6", "E6"][k]), 1.2), pan=0.2), wet=0.3, t60=1.4), t + 0.16, db(-22))
        place(b, stereo(P.paper_pop(seed=20 + k)), t + 0.24, db(-24))
        place(b, stereo(P.paper_pop(seed=30 + k)), t + 0.40, db(-25))
    for t in (12.0, 13.25, 14.4):
        place(b, stereo(P.paper_slide(0.4, 700, 3200, seed=int(t * 10))), t, db(-25))
    v6 = vt["p6"]
    brand, model = "SHURE", "SM7B"
    span = max(0.6, v6["end"] - v6["start"] - 0.3)
    for i in range(len(brand)):
        place(b, stereo(P.card_clack(seed=i), pan=-0.4 + 0.08 * i), v6["start"] + i * 0.05, db(-21))
    for mi in range(len(model)):
        at = v6["start"] + 0.45 + mi * ((span - 0.5) / (len(model) - 1)) * 0.8
        place(b, stereo(P.card_clack(seed=10 + mi), pan=0.1 + 0.1 * mi), at, db(-19))
    hum = P.bulb_hum(2.0) * np.interp(np.arange(n_samples(2.0)) / SR, [0, 0.2, 1.6, 2.0], [0, 1, 1, 0])
    place(b, stereo(hum), v6["start"] + 0.05, db(-36))
    place(b, I.riser(0.5, 400, 5000, tone=False), 16.45, db(-26))

    # --- 05: el SM7B cae colgado del hilo; letras; lema; etiqueta de precio
    place(b, stereo(P.string_creak(0.6)), 17.05, db(-26))
    place(b, stereo(P.paper_slide(0.4, 600, 2500, seed=3)), 16.85, db(-24))
    for i in range(4):
        place(b, stereo(P.paper_pop(seed=40 + i), pan=-0.3 + 0.2 * i), 17.12 + i * 0.09, db(-22))
    place(b, stereo(P.paper_pop(0.14, seed=50)), 17.9, db(-21))
    place(b, stereo(P.tag_flap(seed=7), pan=0.35), SFX["priceTag"], db(-17))
    place(b, reverb(stereo(P.music_box(NOTE("A6"), 1.0), pan=0.35), wet=0.3, t60=1.2), SFX["priceTag"] + 0.2, db(-24))

    # --- 06: el telón de noche sube; titular, tarjeta, pájaros; golpe final
    place(b, stereo(P.paper_slide(0.7, 500, 4000, seed=12), width=0.8), 20.95, db(-18))
    for k in range(5):
        place(b, stereo(P.paper_pop(seed=60 + k), pan=-0.3 + 0.12 * k), 21.42 + k * 0.1 + (0.2 if k > 3 else 0), db(-25))
    place(b, stereo(P.paper_pop(0.16, seed=70)), 21.62, db(-19))
    for k, t in enumerate([21.7, 22.3, 22.9, 23.4, 24.25, 24.55]):
        place(b, stereo(P.bird_chirp(seed=k), pan=-0.5 + 0.2 * k), t, db(-30))
    place(b, stereo(P.wing_flutter(0.6), pan=-0.3, width=0.5), 23.9, db(-22))
    return b


# ====================================================================== LOCUCIÓN
def process_vo(x: np.ndarray, sr: int) -> np.ndarray:
    """Cadena de voz para la locución masculina grave: cuerpo sin retumbe, presencia y aire."""
    if x.ndim == 2:
        x = x.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g)
    x = x / (np.max(np.abs(x)) + 1e-9)
    x = sos_filter(x, "highpass", 70, order=2)
    x = shelf(x, 150, 1.0, "low")
    x = peaking(x, 280, -2.5, 1.0)
    x = peaking(x, 3500, 2.5, 0.9)
    x = shelf(x, 9000, 2.0, "high")
    s_band = sos_filter(x, "bandpass", [5500, 9500])
    env = envelope_follower(s_band, 0.002, 0.05)
    gr = np.minimum(1, (db(-22) / (env + 1e-9)) ** 0.5)
    x = x - s_band + s_band * gr
    x = compress(x, -20, 3.0, 0.006, 0.12, makeup_db=4)
    return x / (np.max(np.abs(x)) + 1e-9)


def build_vo() -> tuple[np.ndarray, list[dict]]:
    b = buf()
    timing = []
    for item in TL["vo"]:
        x, sr = sf.read(ROOT / "audio-src/vo-papel" / f"{item['id']}.wav")
        x = process_vo(x, sr)
        dur = len(x) / SR
        place(b, stereo(x), item["at"], db(-3))
        timing.append({"id": item["id"], "text": item["text"], "start": item["at"], "end": round(item["at"] + dur, 3), "caption": item.get("caption", True)})
    b = reverb(b, wet=0.07, t60=0.5, predelay=0.012, damp=0.7)[:, :N]
    return b, timing


def main() -> None:
    print("locución…")
    vo, timing = build_vo()
    print("música…")
    st = build_music()
    music = sum(st.values())
    print("efectos…")
    sfx = build_sfx(timing)

    duck = duck_curve(vo, -10.0)
    hits = st["hits"]
    hits_low = sos_filter(hits, "lowpass", 140, order=4)
    music_ducked = (music - hits) * duck + hits_low * np.sqrt(duck) + (hits - hits_low) * duck
    sfx_ducked = sfx * np.sqrt(duck)

    mix_vo = music_ducked * db(-1.0) + sfx_ducked * db(3.0) + vo
    mix_novo = music * db(-1.0) + sfx * db(3.0)
    out = ROOT / "public/audio"
    m_vo, m_novo = master(mix_vo), master(mix_novo)
    write(out / "papel_vo.wav", m_vo)
    write(out / "papel_novo.wav", m_novo)
    (ROOT / "src/config/vo-timing-papel.json").write_text(json.dumps(timing, indent=2, ensure_ascii=False) + "\n")

    import pyloudnorm as pyln

    meter = pyln.Meter(SR)
    for name, x in [("music", music), ("sfx", sfx), ("vo", vo), ("papel_vo", m_vo), ("papel_novo", m_novo)]:
        print(f"{name:11s} LUFS {meter.integrated_loudness(x.T):6.1f}  pico {20 * np.log10(np.max(np.abs(x)) + 1e-12):6.1f} dBFS")
    bed = sos_filter(music_ducked * db(-1) + sfx_ducked * db(3), "bandpass", [300, 4000])
    vob = sos_filter(vo, "bandpass", [300, 4000])
    for t in timing:
        a, b_ = n_samples(t["start"]), n_samples(t["end"])
        v = np.sqrt(np.mean(vob[:, a:b_] ** 2)) + 1e-9
        mm = np.sqrt(np.mean(bed[:, a:b_] ** 2)) + 1e-9
        print(f"  {t['id']} {t['start']:6.2f}–{t['end']:6.2f}  voz/fondo {20 * np.log10(v / mm):5.1f} dB  {t['text']}")


if __name__ == "__main__":
    main()
