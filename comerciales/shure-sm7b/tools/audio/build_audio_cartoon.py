"""Banda sonora de la versión Cartoon: misma locución y mismo pulso (120 BPM, compases en 3, 11, 17,
21 y 25 s) que la versión cinematográfica, con música juguetona original en re mayor y efectos de
caricatura sincronizados con cada gag visual.

Salidas: public/audio/cartoon_vo.wav, public/audio/cartoon_novo.wav
Uso:     python tools/audio/build_audio_cartoon.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from build_audio import ROOT, SFXT, TL, beat, buf, build_vo, duck_curve, master, write  # noqa: E402
from dsp import SR, db, delay_pingpong, n_samples, place, reverb, shelf, sos_filter, stereo  # noqa: E402
import instruments as I  # noqa: E402
import toon_instruments as T  # noqa: E402

N_ = I.note
SILENCES = [2.92, 10.92, 16.92, 23.92]


def bar_chords() -> list[list[str]]:
    """Un acorde por compás (2 s) desde 3.0 s: D · Bm · G · A, en ciclo."""
    cyc = [["D3", "F#3", "A3"], ["B2", "D3", "F#3"], ["G2", "B2", "D3"], ["A2", "C#3", "E3"]]
    return [cyc[i % 4] for i in range(11)]


def build_music() -> dict[str, np.ndarray]:
    st = {k: buf() for k in ["intro", "bass", "keys", "drums", "hits"]}
    chords = bar_chords()

    # --- 0–3 s: de puntitas. Pizzicato a negras, woodblock tic-tac, silbato que sube al golpe
    for k, nm in enumerate(["D3", "A2", "D3", "A2", "F#3", "E3"]):
        t = 0.5 + k * 0.5 - 0.5
        if t < 0.3:
            continue
        place(st["intro"], stereo(T.pizz(N_(nm), 0.3), pan=-0.15), t, db(-17))
    for k in range(4):
        place(st["intro"], stereo(T.woodblock(1250 if k % 2 == 0 else 900), pan=0.3), 1.0 + k * 0.5, db(-26))
    place(st["intro"], stereo(T.slide_whistle(380, 1500, 0.5), pan=0.1), 2.4, db(-16))

    # --- golpes: 3.0 ¡pum!, 11.0 y 17.0 ¡tarán!, 21.0 suave, 24.0 final
    def bam(t: float, chord: list[str], big: bool = True, stab: float = 1.1) -> None:
        place(st["hits"], stereo(I.kick(0.5, 160, 45, 1.2)), t, db(-6 if big else -10))
        place(st["hits"], stereo(I.snap(0.3), width=0.4), t, db(-12))
        place(st["hits"], stereo(T.crash(1.8 if big else 1.0), width=1.0), t, db(-19 if big else -24))
        place(st["hits"], stereo(T.brass_stab(chord, stab if big else 0.6), width=0.6), t, db(-9 if big else -14))

    # en 3.0 y 17.0 la voz entra 0.2–0.5 s después: el golpe es corto y deja el espacio libre
    bam(3.0, ["D4", "F#4", "A4", "D5"], stab=0.42)
    bam(11.0, ["D4", "F#4", "A4", "B4"], big=False)
    bam(17.0, ["D4", "F#4", "A4", "E5"], stab=0.5)
    bam(21.0, ["G3", "B3", "D4", "A4"], big=False)
    # final: "¡ta-dá!" — dos golpes cortos y el acorde grande en 24.0
    place(st["hits"], stereo(T.brass_stab(["A3", "C#4", "E4"], 0.18)), 23.5, db(-14))
    place(st["hits"], stereo(T.brass_stab(["A3", "C#4", "E4"], 0.18)), 23.75, db(-14))
    bam(24.0, ["D4", "F#4", "A4", "D5"])
    place(st["hits"], reverb(stereo(T.glock(N_("D6"), 1.6), pan=0.2), wet=0.35, t60=1.6), 24.0, db(-18))

    # --- bajo saltarín: tónica y octava a corcheas, más ligero mientras habla la voz
    for b in np.arange(0, 42, 0.5):
        t = beat(b)
        if t >= 24.0:
            break
        bar = int(b // 4)
        root = chords[bar][0]
        f = N_(root[:-1] + str(int(root[-1]) - 1)) if root[-1] != "2" else N_(root)
        if int(b * 2) % 2 == 1:
            f *= 2  # salto de octava en el contratiempo
        place(st["bass"], stereo(T.bounce_bass(f, 0.2)), t, db(-16))

    # --- marimba: arpegio del acorde a semicorcheas en 3–6 y 11–21; motivo en el cierre
    def arp(t0: float, t1: float, gain: float) -> None:
        b = (t0 - 3.0) / 0.5
        while beat(b) < t1:
            t = beat(b)
            bar = int(b // 4)
            ch = chords[min(bar, len(chords) - 1)]
            seq = [ch[0], ch[1], ch[2], ch[1]]
            nm = seq[int(round(b * 4)) % 4]
            nm = nm[:-1] + str(int(nm[-1]) + 2)
            place(st["keys"], stereo(T.marimba(N_(nm), 0.4), pan=0.25 if int(round(b * 4)) % 2 else -0.25), t, db(gain))
            b += 0.25

    arp(3.0, 6.0, -17)
    arp(6.0, 11.0, -21)   # detrás de "Cada palabra / detalle / historia"
    arp(11.0, 17.0, -16)
    arp(17.0, 21.0, -23)
    # motivo del cierre: una frase de marimba que pregunta y responde
    motif = [("A5", 0), ("F#5", 0.5), ("A5", 1.0), ("B5", 1.5), ("A5", 2.25), ("F#5", 2.5), ("D5", 2.75)]
    for nm, off in motif:
        place(st["keys"], stereo(T.marimba(N_(nm), 0.5), pan=0.15), 21.0 + off, db(-17))
    st["keys"] = delay_pingpong(st["keys"], 0.375, feedback=0.25, mix=0.18)[:, : st["keys"].shape[1]]

    # --- batería: bombo en 1 y 3, palmas en 2 y 4, shaker a corcheas (desde 11 s el ritmo completo)
    for b in np.arange(0, 42, 0.5):
        t = beat(b)
        if t >= 24.0:
            break
        full = 11.0 <= t < 21.0
        if int(b) % 2 == 0 and b == int(b) and (full or t >= 21.0 or (3.0 <= t < 6.0 and int(b) % 4 == 0)):
            place(st["drums"], stereo(I.kick(0.35, 130, 48, 0.9)), t, db(-13))
        if int(b) % 2 == 1 and b == int(b) and (full or t >= 21.0):
            place(st["drums"], stereo(T.clap(), width=0.5), t, db(-17))
        place(st["drums"], stereo(T.shaker(), pan=0.35), t + 0.25, db(-25 if full else -29))
    # en precisión: tic de woodblock a negras (reloj de "detalle")
    for b in np.arange(6, 16, 1.0):
        place(st["drums"], stereo(T.woodblock(1400), pan=-0.3), beat(b), db(-27))

    # silencios antes de cada golpe
    gate = np.ones(st["hits"].shape[1])
    for s in SILENCES:
        i0, i1 = n_samples(s), n_samples(s + 0.08)
        gate[i0:i1] = 0
        ramp = n_samples(0.012)
        gate[i0 - ramp:i0] = np.linspace(1, 0, ramp)
    for k in ["intro", "bass", "keys", "drums"]:
        st[k] *= gate
    # cola: todo termina limpio antes de 25 s
    n = st["hits"].shape[1]
    tail = np.ones(n)
    i0 = n_samples(24.55)
    tail[i0:] = np.linspace(1, 0, n - i0) ** 2
    for k in st:
        st[k] *= tail
    return st


def build_sfx() -> np.ndarray:
    b = buf()
    # apertura: un 'pop' de iris y el clic de encendido con resorte
    place(b, stereo(T.pop(700, 220, 0.08)), 0.18, db(-18))
    place(b, stereo(I.breath(0.9), width=0.3), SFXT["breath"] + 0.25, db(-30))
    place(b, stereo(T.boing(240, 0.5), pan=0.2), SFXT["powerOn"], db(-22))
    # nombre del producto: 'ding'
    place(b, reverb(stereo(T.glock(N_("A6")), pan=0.15), wet=0.3, t60=1.4), SFXT["nameTing"], db(-20))
    # un gag sonoro por cada plano de detalle
    m = SFXT["mechanical"]
    place(b, stereo(T.boing(150, 0.6), pan=-0.2), m["grille"], db(-19))
    place(b, stereo(T.pop(), pan=0.2), m["body"], db(-19))
    place(b, reverb(stereo(I.xlr_latch(), pan=0.15), wet=0.15, t60=0.5), m["xlr"] - 0.05, db(-17))
    place(b, stereo(T.bloop(), pan=0.25), m["xlr"] + 0.05, db(-24))
    place(b, stereo(T.zip_up(0.26), pan=-0.15), m["mount"], db(-22))
    for k, t in enumerate([m["switches"], m["switches"] + 0.18]):
        place(b, stereo(T.bloop(400 + 200 * k, 1100 + 300 * k, 0.1), pan=0.2 * (1 if k else -1)), t, db(-22))
    # paneles del cómic: 'swish' + 'pop' al aterrizar
    for t in TL["cuts"]["create"]:
        place(b, stereo(T.swish(0.26), pan=0.4), t - 0.2, db(-22))
        place(b, stereo(T.pop(820, 240, 0.08)), t + 0.02, db(-21))
    # hero: brillo del precio y del logotipo
    place(b, stereo(T.twinkle([N_("A6"), N_("D7"), N_("F#7")])), 18.85, db(-30))
    place(b, stereo(T.swish(0.3), pan=-0.3), 20.85, db(-22))
    place(b, stereo(T.pop(900, 300, 0.07)), 21.5, db(-21))
    return b


def main() -> None:
    print("música cartoon…")
    st = build_music()
    music = sum(st.values())
    # carácter brillante de caricatura: un poco más de aire y menos sub
    music = shelf(shelf(music, 3000, 3.0, "high"), 60, -2.0, "low")
    st["hits"] = shelf(shelf(st["hits"], 3000, 3.0, "high"), 60, -2.0, "low")
    print("efectos cartoon…")
    sfx = build_sfx()
    print("locución…")
    vo, _ = build_vo()

    duck = duck_curve(vo, -10.0)
    hits = st["hits"]
    hits_low = sos_filter(hits, "lowpass", 140, order=4)
    music_ducked = (music - hits) * duck + hits_low * np.sqrt(duck) + (hits - hits_low) * duck
    sfx_ducked = sfx * np.sqrt(duck)  # los gags se apartan un poco cuando habla la voz

    mix_vo = music_ducked * db(-1.0) + sfx_ducked * db(3.0) + vo
    mix_novo = music * db(-1.0) + sfx * db(3.0)
    out = ROOT / "public/audio"
    m_vo, m_novo = master(mix_vo), master(mix_novo)
    write(out / "cartoon_vo.wav", m_vo)
    write(out / "cartoon_novo.wav", m_novo)

    import pyloudnorm as pyln

    meter = pyln.Meter(SR)
    for name, x in [("music", music), ("sfx", sfx), ("vo", vo), ("cartoon_vo", m_vo), ("cartoon_novo", m_novo)]:
        print(f"{name:13s} LUFS {meter.integrated_loudness(x.T):6.1f}  pico {20 * np.log10(np.max(np.abs(x)) + 1e-12):6.1f} dBFS")
    # voz contra música por frase, en la banda de la palabra (300 Hz – 4 kHz)
    bed = sos_filter(music_ducked * db(-1) + sfx_ducked * db(3), "bandpass", [300, 4000])
    vob = sos_filter(vo, "bandpass", [300, 4000])
    for item in TL["vo"]:
        a, b_ = n_samples(item["at"]), n_samples(item["at"] + 1.0)
        v = np.sqrt(np.mean(vob[:, a:b_] ** 2)) + 1e-9
        mm = np.sqrt(np.mean(bed[:, a:b_] ** 2)) + 1e-9
        print(f"  {item['id']}  voz sobre música+efectos (banda de voz): {20 * np.log10(v / mm):5.1f} dB")


if __name__ == "__main__":
    main()
