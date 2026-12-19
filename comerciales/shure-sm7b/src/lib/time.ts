import { Easing, interpolate } from "remotion";
import timeline from "../config/timeline.json";

export const TL = timeline;
export const FPS = timeline.fps;
export const DURATION_FRAMES = Math.round(timeline.durationSec * timeline.fps);

/** segundos → cuadros */
export const sec = (s: number) => Math.round(s * FPS);

/** Curvas con intención: cada una tiene un uso concreto en el comercial. */
export const EASE = {
  /** entradas tipográficas: llegan rápido y se asientan con elegancia */
  out: Easing.bezier(0.16, 1, 0.3, 1),
  /** movimientos de cámara: aceleración y frenado de dolly real */
  dolly: Easing.bezier(0.45, 0, 0.2, 1),
  /** golpes sincronizados: casi instantáneo, cola corta */
  slam: Easing.bezier(0.05, 0.9, 0.1, 1),
  /** barridos de luz: velocidad constante en el centro, suaves en los extremos */
  sweep: Easing.bezier(0.55, 0.05, 0.35, 0.95),
  /** salidas: se aceleran al irse */
  in: Easing.bezier(0.7, 0, 0.84, 0),
  linear: Easing.linear,
};

const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Interpolación por segundos (t en segundos, mismos tiempos que timeline.json). */
export const k = (t: number, times: number[], values: number[], easing: (n: number) => number = EASE.dolly) =>
  interpolate(t, times, values, { ...CLAMP, easing });

/** 0→1 entre t0 y t1 */
export const ramp = (t: number, t0: number, t1: number, easing: (n: number) => number = EASE.out) =>
  interpolate(t, [t0, t1], [0, 1], { ...CLAMP, easing });

/** ventana con entrada y salida: 0→1→0 */
export const win = (t: number, a: number, b: number, c: number, d: number, easing: (n: number) => number = EASE.out) =>
  interpolate(t, [a, b, c, d], [0, 1, 1, 0], { ...CLAMP, easing });
