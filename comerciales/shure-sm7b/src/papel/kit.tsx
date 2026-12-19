import React, { CSSProperties, useId } from "react";
import { AbsoluteFill, Img, random, spring, staticFile } from "remotion";
import { FPS } from "../lib/time";
import { CUT_FACTOR, CUT_MARGIN, CUT_SIZE, CUTOUTS, PAPEL, TYPE_P } from "./theme";

/* =====================================================================================================
 * Kit de la versión Papel. Todo es función del tiempo de la escena (segundos): cualquier cuadro se puede
 * renderizar solo. Las piezas se animan "en stop-motion" (pasos de 1/12 s con un temblor mínimo, como si
 * se movieran a mano); la cámara se desliza suave, como un dolly real sobre la maqueta.
 * ===================================================================================================== */

export const STEP_FPS = 12;
export const TEXTURE = "papel/textura.png";

/** tiempo cuantizado a pasos de stop-motion */
export const step = (t: number, fps = STEP_FPS) => Math.floor(t * fps + 1e-6) / fps;

/** temblor de "mano" por paso (±amp), distinto por pieza */
export const jit = (seed: string, t: number, amp = 1) => (random(`${seed}-${Math.floor(t * STEP_FPS + 1e-6)}`) - 0.5) * 2 * amp;

/** resorte evaluado en pasos de stop-motion (0 → 1, con rebote) */
export const popS = (t: number, at: number, cfg: { damping?: number; stiffness?: number; mass?: number } = {}) => {
  const ts = step(t);
  if (ts < at) return 0;
  return spring({ frame: (ts - at) * FPS, fps: FPS, config: { damping: cfg.damping ?? 11, stiffness: cfg.stiffness ?? 160, mass: cfg.mass ?? 0.6 } });
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const smooth = (u: number) => {
  const x = clamp01(u);
  return x * x * (3 - 2 * x);
};

/* --------------------------------------------------------------------------------------- cámara */

/** Cámara de la maqueta: punto del mundo (px de diseño 1080×1920) que queda al centro, y zoom. */
export type Cam = { x: number; y: number; z: number };
export const CAM0: Cam = { x: 540, y: 960, z: 1 };

export const camAt = (keys: { t: number; cam: Cam }[], t: number, ease: (u: number) => number = smooth): Cam => {
  if (t <= keys[0].t) return keys[0].cam;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i];
    const b = keys[i + 1];
    if (t <= b.t) {
      const u = ease((t - a.t) / (b.t - a.t));
      return { x: lerp(a.cam.x, b.cam.x, u), y: lerp(a.cam.y, b.cam.y, u), z: a.cam.z * Math.pow(b.cam.z / a.cam.z, u) };
    }
  }
  return keys[keys.length - 1].cam;
};

/**
 * Capa de la maqueta a una profundidad `k` (0 = fondo infinito, 1 = plano principal, >1 = primer plano).
 * La cámara la desplaza y la acerca en proporción a k (paralaje). `lift` es la separación de la capa con la
 * de atrás: define la sombra que proyecta (papel recortado sobre papel). `blur` simula la profundidad de campo
 * de una maqueta fotografiada de cerca.
 */
export const Layer: React.FC<{ cam: Cam; k: number; lift?: number; blur?: number; children: React.ReactNode; style?: CSSProperties }> = ({
  cam,
  k,
  lift = 0,
  blur = 0,
  children,
  style,
}) => {
  const z = 1 + (cam.z - 1) * k;
  const cx = 540 + (cam.x - 540) * k;
  const cy = 960 + (cam.y - 960) * k;
  const filters = [
    // borde de corte iluminado arriba + sombra suave hacia abajo: cada capa parece cartulina separada de la de atrás
    lift > 0 ? `drop-shadow(0px -1.5px 0px rgba(255,240,220,0.10)) drop-shadow(${(lift * 0.18).toFixed(1)}px ${(lift * 0.62).toFixed(1)}px ${(lift * 0.75).toFixed(1)}px rgba(2,3,14,0.62))` : "",
    blur > 0 ? `blur(${blur.toFixed(2)}px)` : "",
  ]
    .filter(Boolean)
    .join(" ");
  return (
    <AbsoluteFill
      style={{
        transformOrigin: "0 0",
        transform: `translate(540px, 960px) scale(${z}) translate(${-cx}px, ${-cy}px)`,
        filter: filters || undefined,
        ...style,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/* ---------------------------------------------------------------------------------------- papel */

/**
 * Lienzo SVG cuyo contenido se vuelve papel: a todo lo que se dibuja dentro se le aplica la fibra y el grano
 * de public/papel/textura.png (mezcla "soft-light", recortada a la forma), así cualquier color parece cartulina.
 */
export const Paper: React.FC<{ w?: number; h?: number; x?: number; y?: number; tex?: number; children: React.ReactNode; style?: CSSProperties }> = ({
  w = 1080,
  h = 1920,
  x = 0,
  y = 0,
  tex = 0.85,
  children,
  style,
}) => {
  const id = "pp" + useId().replace(/[^a-zA-Z0-9]/g, "");
  return (
    <svg width={w} height={h} viewBox={`${x} ${y} ${w} ${h}`} style={{ position: "absolute", left: x, top: y, overflow: "visible", ...style }}>
      <defs>
        <filter id={id} filterUnits="userSpaceOnUse" x={x - 40} y={y - 40} width={w + 80} height={h + 80} colorInterpolationFilters="sRGB">
          <feImage href={staticFile(TEXTURE)} x={0} y={0} width={512} height={512} preserveAspectRatio="none" result="t0" />
          <feTile in="t0" result="t1" />
          <feComponentTransfer in="t1" result="t2">
            <feFuncA type="linear" slope={tex} />
          </feComponentTransfer>
          <feBlend in="t2" in2="SourceGraphic" mode="soft-light" result="b" />
          <feComposite in="b" in2="SourceGraphic" operator="in" />
        </filter>
      </defs>
      <g filter={`url(#${id})`}>{children}</g>
    </svg>
  );
};

/** Borde "cortado a mano": desplaza ligeramente los vértices de un polígono (determinista por semilla). */
export const rough = (pts: [number, number][], amp: number, seed: string): [number, number][] =>
  pts.map(([x, y], i) => [x + (random(`${seed}x${i}`) - 0.5) * 2 * amp, y + (random(`${seed}y${i}`) - 0.5) * 2 * amp]);

export const poly = (pts: [number, number][]) => "M" + pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join(" L") + " Z";

/** curva suave (Catmull-Rom) por puntos de control → polilínea densa */
export const spline = (ctrl: [number, number][], n = 240): [number, number][] => {
  const out: [number, number][] = [];
  const P = [ctrl[0], ...ctrl, ctrl[ctrl.length - 1]];
  const segs = ctrl.length - 1;
  for (let i = 0; i <= n; i++) {
    const g = (i / n) * segs;
    const s = Math.min(segs - 1, Math.floor(g));
    const u = g - s;
    const [p0, p1, p2, p3] = [P[s], P[s + 1], P[s + 2], P[s + 3]];
    const f = (a: number, b: number, c: number, d: number) =>
      0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u * u * u);
    out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
  }
  return out;
};

const hex = (c: string) => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
export const mix = (a: string, b: string, u: number) => {
  const A = hex(a);
  const B = hex(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * u)).join(",")})`;
};

/**
 * Listón de papel que gira sobre sí mismo mientras viaja (la voz). Se dibuja por tramos: cara roja al frente,
 * reverso más oscuro, y se adelgaza cuando queda de canto. `from`/`to` (0–1) recorren la curva.
 */
export const Ribbon: React.FC<{
  path: [number, number][];
  from: number;
  to: number;
  width: number;
  twist?: number;
  phase?: number;
  front?: string;
  back?: string;
}> = ({ path, from, to, width, twist = 0.012, phase = 0, front = PAPEL.red, back = PAPEL.redBack }) => {
  if (to <= from) return null;
  const L: number[] = [0];
  for (let i = 1; i < path.length; i++) L.push(L[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
  const total = L[L.length - 1];
  const a = from * total;
  const b = to * total;
  const segs: React.ReactNode[] = [];
  const pt = (i: number) => {
    const p = path[i];
    const q = path[Math.min(path.length - 1, i + 1)];
    const r = path[Math.max(0, i - 1)];
    const dx = q[0] - r[0];
    const dy = q[1] - r[1];
    const d = Math.hypot(dx, dy) || 1;
    const th = L[i] * twist + phase;
    const c = Math.cos(th);
    const taper = Math.min(1, (L[i] - a) / 60, (b - L[i]) / 40);
    const hw = (width / 2) * (0.12 + 0.88 * Math.abs(c)) * Math.max(0.15, taper);
    return { x: p[0], y: p[1], nx: -dy / d, ny: dx / d, hw, c };
  };
  for (let i = 0; i < path.length - 1; i++) {
    if (L[i + 1] < a || L[i] > b) continue;
    const p = pt(i);
    const q = pt(i + 1);
    const side = (p.c + q.c) / 2 >= 0;
    const lit = Math.abs((p.c + q.c) / 2);
    const col = side ? mix(front, "#FFFFFF", 0.1 * lit) : mix(back, "#000000", 0.25 * (1 - lit));
    const d = `M${(p.x + p.nx * p.hw).toFixed(1)} ${(p.y + p.ny * p.hw).toFixed(1)} L${(q.x + q.nx * q.hw).toFixed(1)} ${(q.y + q.ny * q.hw).toFixed(1)} L${(q.x - q.nx * q.hw).toFixed(1)} ${(q.y - q.ny * q.hw).toFixed(1)} L${(p.x - p.nx * p.hw).toFixed(1)} ${(p.y - p.ny * p.hw).toFixed(1)} Z`;
    segs.push(<path key={i} d={d} fill={col} stroke={col} strokeWidth={0.8} />);
  }
  return <g>{segs}</g>;
};

/* -------------------------------------------------------------------------------------- producto */

const RAW = { lateral: "product/sm7b-lateral.webp", tresCuartos: "product/sm7b-tres-cuartos.webp", trasera: "product/sm7b-trasera.webp" } as const;

/**
 * El SM7B: la fotografía oficial recortada como collage (public/papel/sm7b-*.png). Se coloca por un punto de
 * la foto original de 3000 px (`focus`) en `at`, con escala uniforme. Sólo admite giro en el plano (balanceo);
 * nunca se deforma ni se muestra una cara que no esté en la foto.
 */
export const Cutout: React.FC<{
  view?: keyof typeof CUTOUTS;
  focus: [number, number];
  at: [number, number];
  scale: number;
  rot?: number;
  pivot?: [number, number];
  shadow?: number;
  /** filtro CSS para dibujarlo como silueta exacta (usa la foto original, sin el borde de papel) */
  silhouette?: string;
  style?: CSSProperties;
}> = ({ view = "lateral", focus, at, scale, rot = 0, pivot, shadow = 18, silhouette, style }) => {
  const raw = Boolean(silhouette);
  const factor = raw ? 1 : CUT_FACTOR;
  const margin = raw ? 0 : CUT_MARGIN;
  const k = scale / factor; // px de pantalla por px del archivo
  const fx = focus[0] * factor + margin;
  const fy = focus[1] * factor + margin;
  const W = (raw ? 3000 : CUT_SIZE) * k;
  const left = at[0] - fx * k;
  const top = at[1] - fy * k;
  const pv = pivot ?? at;
  return (
    <div style={{ position: "absolute", inset: 0, transformOrigin: `${pv[0]}px ${pv[1]}px`, transform: `rotate(${rot}deg)`, ...style }}>
      <Img
        src={staticFile(raw ? RAW[view] : CUTOUTS[view])}
        style={{
          position: "absolute",
          left,
          top,
          width: W,
          height: W,
          // silueta: la forma exacta de la foto, en sombra (para las ventanas de la ciudad)
          filter: silhouette ? silhouette : `drop-shadow(0px ${(shadow * 0.5).toFixed(1)}px ${(shadow * 0.8).toFixed(1)}px rgba(4,6,20,0.5))`,
        }}
      />
    </div>
  );
};

/* --------------------------------------------------------------------------------------- texto */

/**
 * Titular de letras recortadas: cada letra es una pieza de papel con su giro y su altura, entra de golpe
 * (stop-motion) y proyecta sombra sobre lo de atrás.
 */
export const CutText: React.FC<{
  text: string;
  size: number;
  color?: string;
  t: number;
  at: number;
  stagger?: number;
  seed: string;
  style?: CSSProperties;
  shadow?: number;
  accentLast?: string;
}> = ({ text, size, color = PAPEL.cream, t, at, stagger = 0.045, seed, style, shadow = 10, accentLast }) => {
  const chars = Array.from(text);
  let n = 0;
  return (
    <div
      style={{
        ...TYPE_P.head,
        fontSize: size,
        display: "inline-flex",
        flexWrap: "nowrap",
        whiteSpace: "pre",
        filter: `drop-shadow(0px ${shadow * 0.5}px ${shadow * 0.6}px rgba(4,6,20,0.45))`,
        ...style,
      }}
    >
      {chars.map((ch, i) => {
        if (ch === " ") return <span key={i}>{" "}</span>;
        const s = popS(t, at + n++ * stagger, { damping: 9, stiffness: 240 });
        const r = (random(`${seed}r${i}`) - 0.5) * 7 + jit(`${seed}${i}`, t, 0.5);
        const dy = (random(`${seed}y${i}`) - 0.5) * size * 0.06;
        const isAccent = accentLast && i === chars.length - 1;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              transform: `translateY(${dy}px) rotate(${r}deg) scale(${s})`,
              transformOrigin: "50% 70%",
              color: "transparent",
          // eslint-disable-next-line @remotion/no-background-image -- la textura se precarga con delayRender (usePreload en Papel.tsx)
              backgroundImage: `url(${staticFile(TEXTURE)}), linear-gradient(${isAccent ? accentLast : color}, ${isAccent ? accentLast : color})`,
              backgroundSize: "300px 300px, 100% 100%",
              backgroundBlendMode: "soft-light",
              WebkitBackgroundClip: "text",
              backgroundClip: "text",
            }}
          >
            {ch}
          </span>
        );
      })}
    </div>
  );
};

/** Tira de papel con texto (subtítulos, rótulos, frases). */
export const Strip: React.FC<{ children: React.ReactNode; bg?: string; rot?: number; pad?: string; shadow?: number; style?: CSSProperties }> = ({
  children,
  bg = PAPEL.cream,
  rot = -1.5,
  pad = "12px 22px 12px",
  shadow = 12,
  style,
}) => (
  <div
    style={{
      display: "inline-block",
      padding: pad,
      transform: `rotate(${rot}deg)`,
      backgroundColor: bg,
          // eslint-disable-next-line @remotion/no-background-image -- la textura se precarga con delayRender (usePreload en Papel.tsx)
      backgroundImage: `url(${staticFile(TEXTURE)})`,
      backgroundSize: "300px 300px",
      backgroundBlendMode: "soft-light",
      clipPath: "polygon(0.6% 4%, 99% 0%, 100% 92%, 1.4% 100%)",
      filter: `drop-shadow(0px ${shadow * 0.5}px ${shadow * 0.7}px rgba(4,6,20,0.45))`,
      ...style,
    }}
  >
    {children}
  </div>
);

/**
 * Etiqueta de cartón colgando de un hilo rojo (rasgos del producto, precio). Cae y se balancea en stop-motion.
 * `anchor` es el punto de donde cuelga el hilo; la etiqueta queda `len` px más abajo.
 */
export const HangTag: React.FC<{
  t: number;
  at: number;
  anchor: [number, number];
  len: number;
  w: number;
  h: number;
  seed: string;
  children: React.ReactNode;
  bg?: string;
}> = ({ t, at, anchor, len, w, h, seed, children, bg = PAPEL.tag }) => {
  const ts = step(t);
  if (ts < at) return null;
  const u = ts - at;
  const drop = Math.min(1, popS(t, at, { damping: 8, stiffness: 170 }));
  const swing = 9 * Math.exp(-u * 1.6) * Math.sin(u * 7.5) + 1.2 * Math.sin(u * 1.7 + random(seed) * 6) + jit(seed, t, 0.4);
  const L = len * (0.35 + 0.65 * drop);
  return (
    <div style={{ position: "absolute", left: anchor[0], top: anchor[1], width: 0, height: 0, transform: `rotate(${swing}deg)`, transformOrigin: "0 0" }}>
      <svg width={4} height={L + 4} style={{ position: "absolute", left: -2, top: 0, overflow: "visible" }}>
        <line x1={2} y1={0} x2={2} y2={L + 14} stroke={PAPEL.string} strokeWidth={3} strokeLinecap="round" />
        <circle cx={2} cy={0} r={5} fill={PAPEL.string} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: -w / 2,
          top: L,
          width: w,
          height: h,
          backgroundColor: bg,
          // eslint-disable-next-line @remotion/no-background-image -- la textura se precarga con delayRender (usePreload en Papel.tsx)
          backgroundImage: `url(${staticFile(TEXTURE)})`,
          backgroundSize: "300px 300px",
          backgroundBlendMode: "soft-light",
          clipPath: `polygon(18% 0%, 82% 0%, 100% ${(36 / h) * 100}%, 100% 100%, 0% 100%, 0% ${(36 / h) * 100}%)`,
          filter: "drop-shadow(0px 8px 10px rgba(4,6,20,0.5))",
        }}
      >
        <div style={{ position: "absolute", left: w / 2 - 9, top: 12, width: 18, height: 18, borderRadius: 9, background: "rgba(23,21,43,0.85)" }} />
        <div style={{ position: "absolute", inset: 0, top: 40, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", textAlign: "center" }}>
          {children}
        </div>
      </div>
    </div>
  );
};

/** Halo de luz cálida (lámpara, ventanas): se suma a lo de atrás. */
export const Glow: React.FC<{ x: number; y: number; r: number; color?: string; opacity?: number }> = ({ x, y, r, color = "255, 196, 98", opacity = 0.6 }) => (
  <div
    style={{
      position: "absolute",
      left: x - r,
      top: y - r,
      width: 2 * r,
      height: 2 * r,
      borderRadius: "50%",
      background: `radial-gradient(circle, rgba(${color},${opacity}) 0%, rgba(${color},${opacity * 0.35}) 35%, rgba(${color},0) 70%)`,
      mixBlendMode: "screen",
      pointerEvents: "none",
    }}
  />
);

/** Grano y viñeta de "foto de maqueta" sobre todo el cuadro. */
export const Finish: React.FC<{ vignette?: number }> = ({ vignette = 0.5 }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(5,6,18,${vignette}) 100%)` }} />
  </AbsoluteFill>
);

/**
 * Hoja de papel rasgado que barre el cuadro (transición entre escenas). Cubre todo lo que queda entre `top` y
 * `bottom` (px de pantalla); los dos bordes son rasgados y proyectan sombra.
 */
export const TornSheet: React.FC<{ top: number; bottom: number; color?: string; seed?: string }> = ({ top, bottom, color = PAPEL.night.skyMid, seed = "sheet" }) => {
  if (bottom <= top || bottom < -80 || top > 2000) return null;
  const edge = (y: number, s: string, dir: 1 | -1): [number, number][] =>
    Array.from({ length: 37 }, (_, i) => {
      const x = -40 + i * 32.2;
      const n = (random(`${s}${i}`) - 0.5) * 26 + Math.sin(i * 1.7 + s.length) * 8;
      return [x, y + n * dir] as [number, number];
    });
  const a = edge(top, seed + "a", 1);
  const b = edge(bottom, seed + "b", -1).reverse();
  return (
    <AbsoluteFill style={{ filter: "drop-shadow(0px -10px 16px rgba(2,3,14,0.55)) drop-shadow(0px 12px 18px rgba(2,3,14,0.55))" }}>
      <Paper>
        <path d={poly([...a, ...b])} fill={color} />
        {/* fibras blancas del rasgado */}
        <path d={poly([...a, ...a.map(([x, y]) => [x, y + 7] as [number, number]).reverse()])} fill="rgba(246,239,225,0.55)" />
      </Paper>
    </AbsoluteFill>
  );
};

/** "ANTES DE QUE TE VEAN..." → "Antes de que te vean…" (titulares de papel en tipo oración) */
export const sentence = (s: string) => {
  const low = s.toLocaleLowerCase("es-MX").replace(/\.\.\./g, "…");
  return low.charAt(0).toLocaleUpperCase("es-MX") + low.slice(1);
};
