import voTiming from "../config/vo-timing.json";

export type VoLine = { id: string; text: string; start: number; end: number; caption: boolean };
export const VO: VoLine[] = voTiming as VoLine[];

export const vo = (id: string): VoLine => {
  const l = VO.find((v) => v.id === id);
  if (!l) throw new Error(`Frase ${id} no encontrada en vo-timing.json`);
  return l;
};

const syllables = (w: string) => {
  const m = w.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").match(/[aeiouy]+/g);
  // siglas: cada letra se pronuncia ("SM7B" = e-se e-me sie-te be)
  if (/^[A-Z0-9]{3,}$/.test(w.replace(/[^A-Za-z0-9]/g, ""))) return w.replace(/[^A-Za-z0-9]/g, "").length * 1.6;
  return Math.max(1, m ? m.length : 1);
};

/**
 * Estima el inicio de cada palabra dentro de una frase (por sílabas). Basta para revelar texto
 * al ritmo de la voz; si se usa una locución grabada, se recalcula sola con su duración real.
 */
export const wordTimes = (line: VoLine, text?: string): { text: string; at: number }[] => {
  const words = (text ?? line.text).split(/\s+/).filter(Boolean);
  const weights = words.map((w) => syllables(w) + 0.6);
  const total = weights.reduce((a, b) => a + b, 0);
  const span = Math.max(0.2, line.end - line.start - 0.12);
  let acc = 0;
  return words.map((w, i) => {
    const at = line.start + (acc / total) * span;
    acc += weights[i];
    return { text: w, at };
  });
};
