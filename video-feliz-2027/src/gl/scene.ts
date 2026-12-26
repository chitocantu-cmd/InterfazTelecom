import * as THREE from "three";
import { staticFile } from "remotion";

export type Firework = { t: number; p: [number, number, number]; c: string; s: number; k: string };
export type Cam = {
  fps: number; n: number; stride: number; sensor: number; frames: number[];
  fireworks: Firework[]; hit: number; beats: number[]; bar_t0: number;
};
export type Bar = { x: number; z0: number; z1: number };
export type SceneData = {
  cam: Cam;
  bars: Bar[];
  arr: (name: string) => Float32Array | Uint32Array;
};

let cache: Promise<SceneData> | null = null;

/** Carga una sola vez lo que exportó Blender: cámara, fuegos, oclusores y blancos de partículas. */
export const loadScene = (): Promise<SceneData> => {
  cache ??= (async () => {
    const [cam, meta, bin] = await Promise.all([
      fetch(staticFile("scene/cam.json")).then((r) => r.json()),
      fetch(staticFile("scene/geo.json")).then((r) => r.json()),
      fetch(staticFile("scene/geo.bin")).then((r) => r.arrayBuffer()),
    ]);
    return {
      cam,
      bars: meta.bars,
      arr: (k: string) => {
        const m = meta[k];
        return m.t === "f" ? new Float32Array(bin, m.o, m.n) : new Uint32Array(bin, m.o, m.n);
      },
    } as SceneData;
  })();
  return cache;
};

/** Reproduce la cámara de Blender (Z arriba, lente en mm, desplazamiento vertical de lente). */
export const setCamera = (cam: THREE.PerspectiveCamera, d: Cam, frame: number, aspect: number) => {
  const o = Math.min(Math.max(Math.round(frame), 0), d.n - 1) * d.stride;
  const f = d.frames;
  cam.position.set(f[o], f[o + 1], f[o + 2]);
  cam.quaternion.set(f[o + 3], f[o + 4], f[o + 5], f[o + 6]);
  const lens = f[o + 7];
  const shift = f[o + 8];
  const near = 0.1;
  const far = 6000;
  const top = (near * (d.sensor / 2)) / lens;
  const sh = shift * 2 * top;
  cam.near = near;
  cam.far = far;
  cam.projectionMatrix.makePerspective(-top * aspect, top * aspect, top + sh, -top + sh, near, far);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  cam.updateMatrixWorld(true);
};

export const camPos = (d: Cam, frame: number) => {
  const x = Math.min(Math.max(frame, 0), d.n - 1.001);
  const i = Math.floor(x);
  const k = x - i;
  const a = i * d.stride;
  const b = a + d.stride;
  const f = d.frames;
  return new THREE.Vector3(f[a] + (f[b] - f[a]) * k, f[a + 1] + (f[b + 1] - f[a + 1]) * k, f[a + 2] + (f[b + 2] - f[a + 2]) * k);
};

/** Generador determinista (mulberry32): cada cuadro se puede renderizar por separado. */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (a: number, b: number, x: number) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};

export const COLORS: Record<string, [number, number, number]> = {
  gold: [1.0, 0.5, 0.13],
  red: [1.0, 0.035, 0.03],
  white: [1.0, 0.82, 0.62],
  blue: [0.08, 0.3, 1.0],
};
