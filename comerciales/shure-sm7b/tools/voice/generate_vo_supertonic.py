"""Locución de la versión Papel con Supertonic 3 (TTS local, sin nube) y control de calidad automático.

Cómo se hizo la voz:
  1. El guion se sintetiza en tres bloques con contexto (frases sueltas muy cortas se pronuncian peor):
       A "Antes de que te vean... te escuchan. Cada palabra. Cada detalle. Cada historia."
       B "Shur, ese eme siete be. El micrófono profesional para llevar tus ideas al sonido."
       C "Encuéntralo en Interfás."
     ("Shur" / "ese eme siete be" / "Interfás" son grafías fonéticas: así el modelo dice "Shure SM7B" y cierra
     "Interfaz" con /s/ latinoamericana en lugar de una z débil.)
  2. Se generan varias tomas por bloque; cada toma se transcribe con Whisper y sólo se aceptan las que dicen
     exactamente el guion. Entre ésas gana la de entonación más viva (mayor variación de tono).
  3. Cada bloque se corta en frases por sus pausas más largas (p1…p8) y cada frase se vuelve a transcribir.

Voz elegida: hablante 6 (masculina, grave), velocidad 0.92, 32 pasos de difusión.
Alternativas escuchables en out/casting-voces/.

Modelos (se descargan aparte, no viven en el repositorio):
  TTS:  https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2
        Supertonic 3 de Supertone: código MIT, modelo con licencia OpenRAIL-M (uso comercial permitido con
        restricciones de uso responsable; ver el LICENSE incluido en el paquete del modelo).
  ASR:  https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2

Requisitos: pip install sherpa-onnx numpy soundfile librosa
Uso:
  python tools/voice/generate_vo_supertonic.py --tts <dir modelo TTS> --asr <dir whisper> [--sid 6] [--speed 0.92]
Salida: audio-src/vo-papel/p1.wav … p8.wav (luego: python tools/audio/build_audio_papel.py)
Para un locutor profesional basta con grabar p1…p8 con esos mismos nombres y omitir este script.
"""
from __future__ import annotations

import argparse
import re
import unicodedata
from pathlib import Path

import librosa
import numpy as np
import sherpa_onnx as so
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
BLOCKS = {
    "A": ("Antes de que te vean... te escuchan. Cada palabra. Cada detalle. Cada historia.", "antes de que te vean te escuchan cada palabra cada detalle cada historia", ["p1", "p2", "p3", "p4", "p5"]),
    "B": ("Shur, ese eme siete be. El micrófono profesional para llevar tus ideas al sonido.", "shure sm7b el microfono profesional para llevar tus ideas al sonido", ["p6", "p7"]),
    "C": ("Encuéntralo en Interfás.", "encuentralo en interfaz", ["p8"]),
}


def words(x: str) -> list[str]:
    x = unicodedata.normalize("NFD", x.lower())
    x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return [w.replace("interfas", "interfaz") for w in re.sub(r"[^a-z0-9 ]", " ", x).split()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tts", required=True)
    ap.add_argument("--asr", required=True)
    ap.add_argument("--sid", type=int, default=6)
    ap.add_argument("--speed", type=float, default=0.92)
    ap.add_argument("--takes", type=int, default=5)
    ap.add_argument("--out", default=str(ROOT / "audio-src/vo-papel"))
    a = ap.parse_args()
    M, W, out = a.tts, a.asr, Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
        supertonic=so.OfflineTtsSupertonicModelConfig(
            duration_predictor=f"{M}/duration_predictor.int8.onnx", text_encoder=f"{M}/text_encoder.int8.onnx",
            vector_estimator=f"{M}/vector_estimator.int8.onnx", vocoder=f"{M}/vocoder.int8.onnx", tts_json=f"{M}/tts.json",
            unicode_indexer=f"{M}/unicode_indexer.bin", voice_style=f"{M}/voice.bin"), num_threads=4)))
    rec = so.OfflineRecognizer.from_whisper(encoder=f"{W}/turbo-encoder.int8.onnx", decoder=f"{W}/turbo-decoder.int8.onnx",
                                            tokens=f"{W}/turbo-tokens.txt", language="es", task="transcribe", num_threads=4)

    def asr(y: np.ndarray, sr: int) -> str:
        st = rec.create_stream()
        st.accept_waveform(16000, librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000))
        rec.decode_stream(st)
        return st.result.text.strip()

    for key, (text, ref, ids) in BLOCKS.items():
        best = None
        for i in range(a.takes):
            g = so.GenerationConfig()
            g.sid, g.num_steps, g.speed = a.sid, 32, a.speed
            g.extra["lang"] = "es"
            r = tts.generate(text, g)
            x, sr = np.array(r.samples, dtype=np.float32), r.sample_rate
            ok = words(asr(x, sr)) == ref.split()
            f0, _, _ = librosa.pyin(librosa.resample(x, orig_sr=sr, target_sr=22050), fmin=60, fmax=300, sr=22050, frame_length=1024)
            v = f0[~np.isnan(f0)]
            score = (ok, float(np.std(12 * np.log2(v / np.median(v)))))
            print(key, i, "ok" if ok else "XX", f"variación {score[1]:.2f} st")
            if best is None or score > best[0]:
                best = (score, x, sr)
        _, x, sr = best
        split(x, sr, ids, out, asr)


def split(x: np.ndarray, sr: int, ids: list[str], out: Path, asr) -> None:
    """Corta el bloque en len(ids) frases por sus pausas más largas; recorta bordes (−48 dB) con 30 ms de entrada y 160 ms de cola."""
    hop = int(0.01 * sr)
    rms = np.array([np.sqrt(np.mean(x[i : i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    sil = 20 * np.log10(rms / rms.max()) < -38
    gaps, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if i > 0 and j < len(sil):
                gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    gaps = sorted(sorted(gaps, reverse=True)[: len(ids) - 1], key=lambda g: g[1])
    cuts = [0] + [(g[1] + g[2]) // 2 for g in gaps] + [len(sil)]
    for k, pid in enumerate(ids):
        seg = x[cuts[k] * hop : cuts[k + 1] * hop].copy()
        h2 = int(0.005 * sr)
        r = np.array([np.sqrt(np.mean(seg[i : i + h2] ** 2) + 1e-12) for i in range(0, len(seg) - h2, h2)])
        on = np.where(20 * np.log10(r / r.max()) > -48)[0]
        seg = seg[max(0, on[0] * h2 - int(0.03 * sr)) : min(len(seg), (on[-1] + 1) * h2 + int(0.16 * sr))]
        f = int(0.008 * sr)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        sf.write(out / f"{pid}.wav", seg, sr)
        print(pid, f"{len(seg) / sr:.2f}s", asr(seg, sr))


if __name__ == "__main__":
    main()
