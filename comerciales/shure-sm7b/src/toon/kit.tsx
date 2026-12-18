import React, { CSSProperties } from "react";
import { AbsoluteFill, Img, random, spring, staticFile } from "remotion";
import { PLATES, Shot } from "../config/product";
import { FPS } from "../lib/time";
import { LETTER, TOON, TOON_PLATES } from "./theme";

/* =====================================================================================================
 * Kit de cómic reutilizable para la versión Cartoon. Todo se anima por tiempo (segundos locales de la
 * escena), sin estado: cualquier cuadro se puede renderizar solo.
 * ===================================================================================================== */

/** Resorte con rebote, 0 → 1 (puede pasar de 1). `at` en segundos locales. */
export const pop = (t: number, at: number, cfg: { damping?: number; stiffness?: number; mass?: number } = {}) =>
  spring({ frame: Math.max(0, (t - at) * FPS), fps: FPS, config: { damping: cfg.damping ?? 10, stiffness: cfg.stiffness ?? 170, mass: cfg.mass ?? 0.6 } }) *
  (t >= at ? 1 : 0);

/** Temblor de cámara que se apaga solo (golpes). Devuelve [dx, dy]. */
export const shake = (t: number, at: number, dur = 0.32, amp = 22): [number, number] => {
  const u = t - at;
  if (u < 0 || u > dur) return [0, 0];
  const d = (1 - u / dur) ** 2 * amp;
  return [Math.sin(u * 97) * d, Math.cos(u * 83 + 1.3) * d * 0.8];
};

/* ----------------------------------------------------------------------------------------- fondos */

/** Trama de semitono (puntos) con el color dado; `fade` desvanece la trama con una máscara. */
export const Halftone: React.FC<{ color: string; cell?: number; dot?: number; opacity?: number; fade?: string; style?: CSSProperties }> = ({
  color,
  cell = 22,
  dot = 4.2,
  opacity = 1,
  fade,
  style,
}) => (
  <AbsoluteFill style={{ overflow: "hidden", opacity, WebkitMaskImage: fade, maskImage: fade, pointerEvents: "none", ...style }}>
    <div
      style={{
        position: "absolute",
        inset: "-40%",
        transform: "rotate(45deg)",
        backgroundImage: `radial-gradient(circle, ${color} ${dot}px, transparent ${dot + 0.8}px)`,
        backgroundSize: `${cell}px ${cell}px`,
      }}
    />
  </AbsoluteFill>
);

/** Rayos de sol de cómic (giran lentamente). */
export const Sunburst: React.FC<{ a: string; b: string; rays?: number; rot: number; cx?: number; cy?: number; style?: CSSProperties }> = ({
  a,
  b,
  rays = 22,
  rot,
  cx = 50,
  cy = 36,
  style,
}) => {
  const w = 360 / rays / 2;
  return (
    <AbsoluteFill
      style={{
        background: `repeating-conic-gradient(from ${rot}deg at ${cx}% ${cy}%, ${a} 0deg ${w}deg, ${b} ${w}deg ${2 * w}deg)`,
        ...style,
      }}
    />
  );
};

/** Líneas de acción radiales (irregulares, se redibujan cada 3 cuadros como en la animación tradicional). */
export const SpeedLines: React.FC<{ t: number; color: string; cx?: number; cy?: number; inner?: number; count?: number; opacity?: number; seed?: string }> = ({
  t,
  color,
  cx = 540,
  cy = 700,
  inner = 430,
  count = 46,
  opacity = 1,
  seed = "sl",
}) => {
  const step = Math.floor((t * FPS) / 3);
  const R = 2200;
  const tris = Array.from({ length: count }).map((_, i) => {
    const r = (k: string) => random(`${seed}-${step}-${i}-${k}`);
    const ang = (i / count) * Math.PI * 2 + r("a") * 0.12;
    const width = 0.008 + r("w") * 0.02;
    const start = inner * (0.85 + r("s") * 0.6);
    const p = (a: number, d: number) => `${cx + Math.cos(a) * d},${cy + Math.sin(a) * d}`;
    return `${p(ang, start)} ${p(ang - width, R)} ${p(ang + width, R)}`;
  });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity, pointerEvents: "none" }}>
      {tris.map((pts, i) => (
        <polygon key={i} points={pts} fill={color} />
      ))}
    </svg>
  );
};

/** Cuadro de impacto (2–3 cuadros en cada golpe): tinta llena con líneas de papel, estilo manga. */
export const ImpactFrame: React.FC<{ t: number; at: number; dur?: number; cx?: number; cy?: number }> = ({ t, at, dur = 0.05, cx = 540, cy = 640 }) =>
  t >= at && t < at + dur ? (
    <AbsoluteFill style={{ background: TOON.ink }}>
      <SpeedLines t={t} color={TOON.paper} cx={cx} cy={cy} inner={120} count={60} seed="impact" />
    </AbsoluteFill>
  ) : null;

/* -------------------------------------------------------------------------------------- producto */

/**
 * El SM7B en versión cartoon con la misma "cámara" 2D que ProductPlate: foco, posición y escala uniforme.
 * Nunca se deforma. `sticker` usa la versión con borde de papel y añade sombra dura desplazada.
 * `swing` gira el conjunto alrededor de `pivot` (el punto del que cuelga) como un péndulo, en el plano.
 */
export const ToonPlate: React.FC<{
  shot: Shot;
  sticker?: boolean;
  shadow?: { dx: number; dy: number; color: string };
  swing?: number;
  pivot?: [number, number];
  scaleMul?: number;
  silhouette?: number;
  style?: CSSProperties;
}> = ({ shot, sticker, shadow, swing = 0, pivot = [540, 0], scaleMul = 1, silhouette = 0, style }) => {
  const plate = PLATES[shot.plate];
  const files = TOON_PLATES[shot.plate];
  const s = shot.scale * scaleMul;
  const W = plate.w * s;
  const H = plate.h * s;
  const left = shot.at[0] - shot.focus[0] * s;
  const top = shot.at[1] - shot.focus[1] * s;
  const src = staticFile(sticker ? files.sticker : files.toon);
  const sil = staticFile(files.silhouette);
  const mask: CSSProperties = { WebkitMaskImage: `url(${sil})`, maskImage: `url(${sil})`, WebkitMaskSize: "100% 100%", maskSize: "100% 100%" };
  return (
    <AbsoluteFill style={{ transformOrigin: `${pivot[0]}px ${pivot[1]}px`, transform: `rotate(${swing}deg)`, ...style }}>
      {shadow ? <div style={{ position: "absolute", left: left + shadow.dx, top: top + shadow.dy, width: W, height: H, background: shadow.color, ...mask }} /> : null}
      <Img src={src} style={{ position: "absolute", left, top, width: W, height: H }} />
      {silhouette > 0 ? <div style={{ position: "absolute", left, top, width: W, height: H, background: TOON.ink, opacity: silhouette, ...mask }} /> : null}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------------------- rotulación */

/**
 * Rotulación de cómic: relleno + contorno de tinta grueso por fuera + sombra dura (o extrusión).
 * Se dibuja en dos capas para que el contorno no se coma el relleno.
 */
export const Lettering: React.FC<{
  children: React.ReactNode;
  size: number;
  fill?: string;
  stroke?: string;
  strokeW?: number;
  shadow?: { dx: number; dy: number; color: string; depth?: number };
  style?: CSSProperties;
  font?: CSSProperties;
  /** permite partir en varias líneas (dentro del ancho de `style.maxWidth`) */
  wrap?: boolean;
}> = ({ children, size, fill = TOON.paper, stroke = TOON.ink, strokeW = 10, shadow, style, font = LETTER.comic, wrap }) => {
  const base: CSSProperties = { ...font, fontSize: size, whiteSpace: wrap ? "normal" : "pre" };
  const depth = shadow?.depth ?? 1;
  const shadows = shadow
    ? Array.from({ length: depth })
        .map((_, i) => `drop-shadow(${(shadow.dx * (i + 1)) / depth}px ${(shadow.dy * (i + 1)) / depth}px 0 ${shadow.color})`)
        .join(" ")
    : undefined;
  return (
    <div style={{ position: "relative", display: "inline-block", ...style }}>
      <div aria-hidden style={{ ...base, color: stroke, WebkitTextStroke: `${strokeW * 2}px ${stroke}`, filter: shadows }}>
        {children}
      </div>
      <div style={{ ...base, position: "absolute", left: 0, top: 0, color: fill }}>{children}</div>
    </div>
  );
};

/** Caja de narración de cómic (rectángulo con borde de tinta y sombra dura). */
export const CaptionBox: React.FC<{ children: React.ReactNode; bg?: string; shadow?: string; pad?: string; style?: CSSProperties }> = ({
  children,
  bg = TOON.paper,
  shadow = TOON.ink,
  pad = "18px 26px",
  style,
}) => (
  <div style={{ display: "inline-block", background: bg, border: `${TOON.line}px solid ${TOON.ink}`, boxShadow: `12px 12px 0 ${shadow}`, padding: pad, ...style }}>
    {children}
  </div>
);

/** Globo de diálogo: un solo trazo (rectángulo redondeado + cola) para que el contorno sea continuo. */
export const Bubble: React.FC<{
  w: number;
  h: number;
  tail: { x: number; to: [number, number]; side?: "top" | "bottom" };
  fill?: string;
  children: React.ReactNode;
  style?: CSSProperties;
}> = ({ w, h, tail, fill = TOON.white, children, style }) => {
  const r = Math.min(70, h / 2);
  const side = tail.side ?? "bottom";
  const tw = 70; // ancho de la base de la cola
  const tx = Math.max(r + 10, Math.min(w - r - tw - 10, tail.x));
  const [px, py] = tail.to;
  const pad = 400;
  const X = (v: number) => v + pad;
  const Y = (v: number) => v + pad;
  const d =
    side === "bottom"
      ? `M ${X(r)} ${Y(0)} H ${X(w - r)} Q ${X(w)} ${Y(0)} ${X(w)} ${Y(r)} V ${Y(h - r)} Q ${X(w)} ${Y(h)} ${X(w - r)} ${Y(h)} H ${X(tx + tw)} L ${X(px)} ${Y(py)} L ${X(tx)} ${Y(h)} H ${X(r)} Q ${X(0)} ${Y(h)} ${X(0)} ${Y(h - r)} V ${Y(r)} Q ${X(0)} ${Y(0)} ${X(r)} ${Y(0)} Z`
      : `M ${X(r)} ${Y(0)} H ${X(tx)} L ${X(px)} ${Y(py)} L ${X(tx + tw)} ${Y(0)} H ${X(w - r)} Q ${X(w)} ${Y(0)} ${X(w)} ${Y(r)} V ${Y(h - r)} Q ${X(w)} ${Y(h)} ${X(w - r)} ${Y(h)} H ${X(r)} Q ${X(0)} ${Y(h)} ${X(0)} ${Y(h - r)} V ${Y(r)} Q ${X(0)} ${Y(0)} ${X(r)} ${Y(0)} Z`;
  return (
    <div style={{ position: "relative", width: w, height: h, ...style }}>
      <svg width={w + 2 * pad} height={h + 2 * pad} style={{ position: "absolute", left: -pad, top: -pad, overflow: "visible" }}>
        <path d={d} fill={TOON.ink} transform="translate(12 12)" />
        <path d={d} fill={fill} stroke={TOON.ink} strokeWidth={TOON.line} strokeLinejoin="round" />
      </svg>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center" }}>{children}</div>
    </div>
  );
};

/** Estallido (estrella de picos) para precio e impactos. */
export const Burst: React.FC<{ r: number; points?: number; inner?: number; fill: string; rot?: number; style?: CSSProperties; seed?: string }> = ({
  r,
  points = 16,
  inner = 0.74,
  fill,
  rot = 0,
  style,
  seed = "burst",
}) => {
  const pts = Array.from({ length: points * 2 }).map((_, i) => {
    const a = (i / (points * 2)) * Math.PI * 2 + (rot * Math.PI) / 180;
    const rr = i % 2 === 0 ? r * (0.94 + random(`${seed}${i}`) * 0.12) : r * inner;
    return `${r + 20 + Math.cos(a) * rr},${r + 20 + Math.sin(a) * rr}`;
  });
  const S = 2 * r + 40;
  return (
    <svg width={S} height={S} style={{ overflow: "visible", ...style }}>
      <polygon points={pts.join(" ")} fill={TOON.ink} transform="translate(12 12)" />
      <polygon points={pts.join(" ")} fill={fill} stroke={TOON.ink} strokeWidth={TOON.line} strokeLinejoin="round" />
    </svg>
  );
};

/** Destello de cuatro puntas. */
export const Twinkle: React.FC<{ size: number; color?: string; style?: CSSProperties }> = ({ size, color = TOON.paper, style }) => {
  const c = size / 2;
  const k = size * 0.13;
  const d = `M ${c} 0 Q ${c + k} ${c - k} ${size} ${c} Q ${c + k} ${c + k} ${c} ${size} Q ${c - k} ${c + k} 0 ${c} Q ${c - k} ${c - k} ${c} 0 Z`;
  return (
    <svg width={size} height={size} style={{ overflow: "visible", ...style }}>
      <path d={d} fill={color} stroke={TOON.ink} strokeWidth={5} strokeLinejoin="round" />
    </svg>
  );
};

/** Viñeta de cómic: borde de tinta, contenido recortado y sombra dura. */
export const Panel: React.FC<{ x: number; y: number; w: number; h: number; children: React.ReactNode; bg?: string; rot?: number; style?: CSSProperties }> = ({
  x,
  y,
  w,
  h,
  children,
  bg = TOON.paper,
  rot = 0,
  style,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, transform: `rotate(${rot}deg)`, ...style }}>
    <div style={{ position: "absolute", inset: 0, background: TOON.ink, transform: "translate(14px, 14px)" }} />
    <div style={{ position: "absolute", inset: 0, background: bg, overflow: "hidden", border: `${TOON.line}px solid ${TOON.ink}` }}>
      <div style={{ position: "absolute", left: -x - TOON.line, top: -y - TOON.line, width: 1080, height: 1920 }}>{children}</div>
    </div>
  </div>
);
