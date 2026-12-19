"""Paso 2 de la locución Papel: lee el guion completo con acento mexicano (Chatterbox Multilingual, afinación es-MX).

Toma el timbre diseñado en el paso 1 y lo interpreta con el modelo de Resemble AI afinado para español de
Latinoamérica y México. Una sola lectura continua del guion conserva la entonación de un locutor real; el paso 3
(cortar_frases.py) la divide en frases.

Modelos (Hugging Face, licencia MIT):
  ResembleAI/chatterbox                           → ve.pt, conds.pt, grapheme_mtl_merged_expanded_v1.json, Cangjie5_TC.json
  ResembleAI/Chatterbox-Multilingual-es-mx-latam  → t3_es_mx_latam.safetensors, s3gen_v3.pt
Arma una carpeta con esos archivos y copia s3gen_v3.pt como s3gen.pt (el script completa los dos búferes fijos que
ese archivo no trae: filtros mel y ventana). Las salidas de Chatterbox llevan la marca de agua inaudible Perth de
Resemble AI.
Requisitos (entorno aparte): pip install "git+https://github.com/resemble-ai/chatterbox@master" soundfile
Uso:
  python tools/voice/locutar_chatterbox_mx.py --ckpt <carpeta> [--seed 7]
Salida: audio-src/vo-papel/referencia/lectura_completa.wav  (en CPU tarda ~1–3 min)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from chatterbox.models.s3gen import S3Gen
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "audio-src/vo-papel/referencia"
# "Shure" y "SM7B" se escriben como se dicen; Chatterbox pronuncia "Interfaz" con la /s/ latinoamericana.
TEXTO = ("Antes de que te vean... te escuchan. Cada palabra. Cada detalle. Cada historia. "
         "Shure, ese eme siete be. El micrófono profesional para llevar tus ideas al sonido. Encuéntralo en Interfaz.")


def completar_s3gen(ckpt: Path) -> None:
    """s3gen_v3.pt no incluye dos búferes deterministas del tokenizador; se toman de un S3Gen recién creado."""
    sd = torch.load(ckpt / "s3gen.pt", map_location="cpu", weights_only=True)
    ref = S3Gen().state_dict()
    faltan = [k for k in ref if k not in sd]
    if faltan:
        for k in faltan:
            sd[k] = ref[k]
        torch.save(sd, ckpt / "s3gen.pt")
        print("s3gen completado:", faltan)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--timbre", default=str(REF / "timbre_locutor_grave.wav"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--exageracion", type=float, default=0.55)
    ap.add_argument("--cfg", type=float, default=0.4)
    ap.add_argument("--out", default=str(REF / "lectura_completa.wav"))
    a = ap.parse_args()
    torch.set_num_threads(4)
    ckpt = Path(a.ckpt)
    completar_s3gen(ckpt)
    model = ChatterboxMultilingualTTS.from_local(ckpt, "cpu", t3_model="t3_es_mx_latam.safetensors")
    torch.manual_seed(a.seed)
    wav = model.generate(TEXTO, audio_prompt_path=a.timbre, exaggeration=a.exageracion, cfg_weight=a.cfg,
                         temperature=0.75, language_id="es")
    sf.write(a.out, wav.squeeze(0).cpu().numpy().astype(np.float32), model.sr)
    print("lectura:", a.out)


if __name__ == "__main__":
    main()
