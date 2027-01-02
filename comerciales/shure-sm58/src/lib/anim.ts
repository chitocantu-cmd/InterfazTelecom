import { Easing, interpolate } from "remotion";

export const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);
export const easeIn = Easing.bezier(0.5, 0, 0.75, 0);

/** interpolación con límites fijos y curva suave por defecto */
export const lerp = (
  f: number,
  input: [number, number],
  output: [number, number],
  easing: (t: number) => number = easeInOut,
) => interpolate(f, input, output, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

export const sec = (s: number, fps = 30) => Math.round(s * fps);
