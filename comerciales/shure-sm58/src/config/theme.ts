/**
 * Dirección de arte: blanco cálido de estudio, negro profundo y acentos rojos de Interfaz.
 * El rojo es el de las hojas de estilo de interfaz.com.mx (--lp-red).
 */
export const C = {
  paper: "#F4F0E9",
  ink: "#121110",
  ink2: "#3B3733",
  mute: "#7A736A",
  black: "#050506",
  warmWhite: "#F2EDE4",
  red: "#E50914",
} as const;

export const FONT = "Inter Tight";

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const DURATION = 18 * FPS;

/** Línea de tiempo (segundos) según el storyboard. */
export const T = {
  macro: [0, 3],
  hero: [3, 7],
  d1: [7, 7 + 4 / 3],
  d2: [7 + 4 / 3, 7 + 8 / 3],
  d3: [7 + 8 / 3, 11],
  stage: [11, 14],
  end: [14, 18],
} as const;
