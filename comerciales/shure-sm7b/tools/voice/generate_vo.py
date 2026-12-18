"""Genera la locución temporal (TTS local, Kokoro-82M, licencia Apache-2.0) frase por frase.

Cada frase se guarda en audio-src/vo/<id>.wav. Para usar un locutor profesional, graben cada frase
como archivo independiente con el mismo nombre (p1.wav … p8.wav) y ejecuten tools/audio/build_audio.py:
los subtítulos y la mezcla se ajustan solos a la duración real de cada toma.

Uso:  python tools/voice/generate_vo.py --models /ruta/a/modelos-kokoro
Modelos: https://github.com/thewh1teagle/kokoro-onnx/releases (kokoro-v1.0.onnx, voices-v1.0.bin)
"""
import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[2]
TL = json.loads((ROOT / "src/config/timeline.json").read_text())

# Pronunciación controlada en AFI (español latinoamericano, seseo). "Shure" se dice "shur" en México
# y SM7B se lee "ese eme siete be".
PHONEMES = {
    "p4": "kˈaða ðetˈaʝe.",
    "p6": "ʃˈuɾ, ˈese ˈeme sjˈete bˈe.",
}
SPEED = {"p1": 0.86, "p2": 0.84, "p3": 0.9, "p4": 0.9, "p5": 0.9, "p6": 0.86, "p7": 0.96, "p8": 0.88}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--voice", default="em_alex")
    a = ap.parse_args()
    m = Path(a.models)
    k = Kokoro(str(m / "kokoro-v1.0.onnx"), str(m / "voices-v1.0.bin"))
    out = ROOT / "audio-src/vo"
    out.mkdir(parents=True, exist_ok=True)
    for item in TL["vo"]:
        pid = item["id"]
        ph = PHONEMES.get(pid) or k.tokenizer.phonemize(item["text"], "es-419")
        s, sr = k.create(ph, voice=a.voice, speed=SPEED.get(pid, 0.9), lang="es-419", is_phonemes=True)
        amp = np.abs(s)
        idx = np.where(amp > 0.01 * amp.max())[0]
        s = s[max(0, idx[0] - int(0.03 * sr)) : idx[-1] + int(0.1 * sr)]
        sf.write(out / f"{pid}.wav", s, sr)
        print(pid, f"{len(s)/sr:.2f}s", ph)


if __name__ == "__main__":
    main()
