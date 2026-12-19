"""Paso 1 de la locución Papel: diseña el timbre del locutor a partir de una descripción escrita (Qwen3-TTS VoiceDesign).

La voz no se clona de ninguna persona: Qwen3-TTS la crea desde el texto de VOZ. El resultado sólo se usa como
referencia de timbre para el paso 2 (locutar_chatterbox_mx.py), que pone el acento mexicano y la interpretación.

Modelo: Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign (Hugging Face), licencia Apache-2.0.
Requisitos (entorno aparte): pip install qwen-tts soundfile   (instala torch y transformers)
Uso:
  python tools/voice/disenar_voz_qwen.py --model <carpeta del modelo> [--seed 1000]
Salida: audio-src/vo-papel/referencia/timbre_locutor_grave.wav  (en CPU tarda ~1–3 min)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = Path(__file__).resolve().parents[2]
TEXTO = ("Antes de que te vean... te escuchan. Cada palabra. Cada detalle. Cada historia. "
         "Shure, ese eme siete be. El micrófono profesional para llevar tus ideas al sonido. Encuéntralo en Interfaz.")
VOZ = ("A mature Mexican male radio announcer in his forties. Deep, warm, velvety baritone, close-mic broadcast "
       "presence. Calm, confident and intimate, unhurried pacing with dramatic pauses. Neutral Mexican Spanish accent.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--out", default=str(ROOT / "audio-src/vo-papel/referencia/timbre_locutor_grave.wav"))
    a = ap.parse_args()
    torch.set_num_threads(4)
    torch.manual_seed(a.seed)
    model = Qwen3TTSModel.from_pretrained(a.model, device_map="cpu", dtype=torch.float32)
    wavs, sr = model.generate_voice_design(text=TEXTO, instruct=VOZ, language="Spanish",
                                           do_sample=True, temperature=0.8, top_p=0.9, max_new_tokens=600)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sf.write(a.out, np.asarray(wavs[0], dtype=np.float32), sr)
    print("timbre:", a.out)


if __name__ == "__main__":
    main()
