import timing from "../config/vo-timing-papel.json";
import { VoLine } from "../lib/words";

/** Frases de la locución de la versión Papel con sus tiempos reales (los escribe build_audio_papel.py). */
export const VO_P: VoLine[] = timing as VoLine[];

export const voP = (id: string): VoLine => {
  const l = VO_P.find((v) => v.id === id);
  if (!l) throw new Error(`Frase ${id} no encontrada en vo-timing-papel.json`);
  return l;
};
