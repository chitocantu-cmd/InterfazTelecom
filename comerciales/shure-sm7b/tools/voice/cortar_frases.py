"""Paso 3 de la locución Papel: corta la lectura completa en las frases p1…p8 del comercial.

Alinea palabra por palabra la lectura con el guion (alineación forzada con wav2vec2 CTC en español) y corta a la
mitad de cada pausa entre frases, con 30 ms de entrada y 160 ms de cola. Las pausas internas de más de 0.3 s se
acortan a 0.25 s (p. ej. "Shure… SM7B"), para que cada frase quepa en su lugar de la línea de tiempo.

Modelo: jonatasgrosman/wav2vec2-large-xlsr-53-spanish (Hugging Face), licencia Apache-2.0.
Requisitos: torch, torchaudio, transformers, librosa, soundfile (el mismo entorno de locutar_chatterbox_mx.py sirve)
Uso:
  python tools/voice/cortar_frases.py --w2v <carpeta del modelo>
Salida: audio-src/vo-papel/p1.wav … p8.wav  → luego: python tools/audio/build_audio_papel.py
Para un locutor profesional basta con grabar p1…p8 con esos nombres y omitir los pasos 1–3.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import torch
import torchaudio
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

ROOT = Path(__file__).resolve().parents[2]
VO = ROOT / "audio-src/vo-papel"
# Lo que el locutor dice en cada frase (grafías fonéticas incluidas), en el orden de timeline-papel.json
FRASES = ["antes de que te vean", "te escuchan", "cada palabra", "cada detalle", "cada historia",
          "shure ese eme siete be", "el micrófono profesional para llevar tus ideas al sonido", "encuéntralo en interfaz"]


def alinear(x: np.ndarray, sr: int, modelo: str) -> list[tuple[float, float]]:
    """Inicio y fin (s) del habla de cada frase."""
    proc = Wav2Vec2Processor.from_pretrained(modelo)
    model = Wav2Vec2ForCTC.from_pretrained(modelo).eval()
    vocab = proc.tokenizer.get_vocab()
    blank, sep = vocab.get("<pad>", 0), vocab.get("|")
    x16 = librosa.resample(x, orig_sr=sr, target_sr=16000)
    with torch.inference_mode():
        em = torch.log_softmax(model(proc(x16, sampling_rate=16000, return_tensors="pt").input_values).logits, dim=-1)
    fps = em.shape[1] / (len(x16) / 16000)
    tokens, dueno = [], []
    for fi, frase in enumerate(FRASES):
        for palabra in "".join(c for c in frase if c in vocab or c == " ").split():
            if tokens and sep is not None:
                tokens.append(sep)
                dueno.append(-1)
            for c in palabra:
                tokens.append(vocab[c])
                dueno.append(fi)
    ali, _ = torchaudio.functional.forced_align(em, torch.tensor([tokens], dtype=torch.int32), blank=blank)
    tramos: dict[int, tuple[int, int]] = {}
    ti, prev = -1, blank
    for f, t in enumerate(ali[0].tolist()):
        if t != blank and (t != prev or prev == blank):
            ti += 1
        if t != blank and ti < len(dueno) and dueno[ti] >= 0:
            a, b = tramos.get(dueno[ti], (f, f))
            tramos[dueno[ti]] = (min(a, f), max(b, f))
        prev = t
    return [(tramos[k][0] / fps, (tramos[k][1] + 1) / fps) for k in range(len(FRASES))]


def acortar_pausas(seg: np.ndarray, sr: int, max_s: float = 0.3, nueva_s: float = 0.25) -> np.ndarray:
    """Recorta el centro de cada silencio interno (−36 dB) de más de max_s hasta dejarlo en nueva_s, con fundido de 10 ms."""
    hop = int(0.01 * sr)
    rms = np.array([np.sqrt(np.mean(seg[i:i + hop] ** 2) + 1e-12) for i in range(0, len(seg) - hop, hop)])
    sil = 20 * np.log10(rms / rms.max()) < -36
    trozos, pos, i = [], 0, 0
    while i < len(sil):
        if not sil[i]:
            i += 1
            continue
        j = i
        while j < len(sil) and sil[j]:
            j += 1
        if i > 0 and j < len(sil) and (j - i) * 0.01 > max_s:
            quitar = (j - i) * hop - int(nueva_s * sr)
            c0 = (i + j) * hop // 2 - quitar // 2
            trozos.append(seg[pos:c0])
            pos = c0 + quitar
        i = j
    trozos.append(seg[pos:])
    out = trozos[0]
    xf = int(0.01 * sr)
    for t in trozos[1:]:
        out = np.concatenate([out[:-xf], out[-xf:] * np.linspace(1, 0, xf) + t[:xf] * np.linspace(0, 1, xf), t[xf:]])
    return out


def ajustar(seg: np.ndarray, sr: int) -> np.ndarray:
    h = int(0.005 * sr)
    r = np.array([np.sqrt(np.mean(seg[i:i + h] ** 2) + 1e-12) for i in range(0, len(seg) - h, h)])
    on = np.where(20 * np.log10(r / r.max()) > -48)[0]
    seg = seg[max(0, on[0] * h - int(0.03 * sr)):min(len(seg), (on[-1] + 1) * h + int(0.16 * sr))].copy()
    f = int(0.008 * sr)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    return seg


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--w2v", required=True)
    ap.add_argument("--lectura", default=str(VO / "referencia/lectura_completa.wav"))
    a = ap.parse_args()
    torch.set_num_threads(4)
    x, sr = sf.read(a.lectura, dtype="float32")
    x = x.mean(1) if x.ndim > 1 else x
    habla = alinear(x, sr, a.w2v)
    cortes = [0.0] + [(habla[k][1] + habla[k + 1][0]) / 2 for k in range(len(FRASES) - 1)] + [len(x) / sr]
    info = []
    for k in range(len(FRASES)):
        seg = ajustar(acortar_pausas(x[int(cortes[k] * sr):int(cortes[k + 1] * sr)].copy(), sr), sr)
        sf.write(VO / f"p{k + 1}.wav", seg, sr)
        info.append({"id": f"p{k + 1}", "duracion": round(len(seg) / sr, 3), "habla_en_lectura": [round(v, 2) for v in habla[k]]})
        print(f"p{k + 1} {len(seg) / sr:.2f}s  {FRASES[k]}")
    (VO / "referencia/cortes.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
