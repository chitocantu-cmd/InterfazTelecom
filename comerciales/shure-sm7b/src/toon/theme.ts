import { CSSProperties } from "react";
import { BRAND, FONTS } from "../config/brand";
import { PLATES } from "../config/product";

/**
 * Versión Cartoon: cómic pop con la paleta de Interfaz (rojo corporativo, tinta y papel).
 * Mismo guion, misma locución y mismos tiempos (timeline.json) que la versión cinematográfica.
 */
export const TOON = {
  paper: "#F6F0E4",
  paperDeep: "#E9DDC6",
  ink: "#141216",
  red: BRAND.colors.red,
  redDeep: BRAND.colors.redDeep,
  white: "#FFFFFF",
  gray: "#6E6A64",
  /** grosor de la tinta en bordes de viñetas y cajas */
  line: 9,
} as const;

type PlateKey = keyof typeof PLATES;

/** Versiones cartoon de las placas oficiales (generadas por tools/assets/toonify.py, mismas medidas). */
export const TOON_PLATES: Record<PlateKey, { toon: string; sticker: string; silhouette: string }> = {
  lateral: {
    toon: "toon/product/sm7b-lateral.png",
    sticker: "toon/product/sm7b-lateral-estampa.png",
    silhouette: "toon/product/sm7b-lateral-silueta.png",
  },
  trasera: {
    toon: "toon/product/sm7b-trasera.png",
    sticker: "toon/product/sm7b-trasera-estampa.png",
    silhouette: "toon/product/sm7b-trasera-silueta.png",
  },
  tresCuartos: {
    toon: "toon/product/sm7b-tres-cuartos.png",
    sticker: "toon/product/sm7b-tres-cuartos-estampa.png",
    silhouette: "toon/product/sm7b-tres-cuartos-silueta.png",
  },
};

export const TOON_CONTEXTS: Record<string, string> = {
  podcast: "toon/context/podcast.jpg",
  voz: "toon/context/voz.jpg",
  streaming: "toon/context/streaming.jpg",
  contenido: "toon/context/contenido.jpg",
};

/** Rotulación de cómic (Bangers) y texto informativo (Archivo, para que datos y precio se lean sin esfuerzo). */
export const LETTER = {
  comic: { fontFamily: FONTS.comic, fontWeight: 400, letterSpacing: "0.02em", lineHeight: 0.92, textTransform: "uppercase" } satisfies CSSProperties,
  info: { fontFamily: FONTS.display, fontStretch: "88%", fontWeight: 700, lineHeight: 1.15, letterSpacing: "0.005em" } satisfies CSSProperties,
  label: { fontFamily: FONTS.mono, fontWeight: 500, textTransform: "uppercase", letterSpacing: "0.14em", fontSize: 22 } satisfies CSSProperties,
};
