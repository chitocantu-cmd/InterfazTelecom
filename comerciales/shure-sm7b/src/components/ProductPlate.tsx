import React, { CSSProperties } from "react";
import { Img, staticFile } from "remotion";
import { PLATES, Plate, Shot } from "../config/product";

/**
 * Sistema reutilizable de animación de producto.
 *
 * Coloca un recorte oficial del producto con una "cámara" 2D (foco, posición y escala uniformes:
 * nunca deforma ni rota el producto) y le aplica iluminación simulada en capas:
 *   exposure/contrast  → exposición general de la foto
 *   reveal             → barrido de luz que revela la versión iluminada sobre la versión en sombra
 *   shade              → sombra lateral profunda (multiplicar) enmascarada por la silueta
 *   rims               → luces de contorno (máscaras precalculadas) de cualquier color, con halo
 *   sweep              → reflejo especular que recorre el metal / la espuma
 *   reflection         → reflejo discreto sobre una superficie (para el plano héroe)
 */
export type RimLight = { name: string; color: string; opacity: number; glow?: number };
export type Lighting = {
  exposure?: number;
  contrast?: number;
  /** 0→1: avance del barrido que revela la versión iluminada (undefined = siempre iluminada) */
  reveal?: { progress: number; angle?: number; softness?: number; darkExposure?: number };
  shade?: { angle: number; strength: number; stop?: number };
  rims?: RimLight[];
  sweep?: { progress: number; angle: number; width?: number; opacity: number };
  blur?: number;
};

export type Reflection = { floorY: number; opacity: number; blur?: number; fade?: number };

const maskStyle = (url: string): CSSProperties => ({
  WebkitMaskImage: `url(${staticFile(url)})`,
  maskImage: `url(${staticFile(url)})`,
  WebkitMaskSize: "100% 100%",
  maskSize: "100% 100%",
  WebkitMaskRepeat: "no-repeat",
  maskRepeat: "no-repeat",
});

const PlateLayers: React.FC<{ plate: Plate; light: Lighting }> = ({ plate, light }) => {
  const exposure = light.exposure ?? 1;
  const contrast = light.contrast ?? 1.06;
  const img = (exp: number, extra?: CSSProperties) => (
    <Img
      src={staticFile(plate.src)}
      style={{ position: "absolute", inset: 0, width: "100%", height: "100%", filter: `brightness(${exp}) contrast(${contrast})`, ...extra }}
    />
  );
  const r = light.reveal;
  let revealMask: CSSProperties | undefined;
  if (r) {
    const p = r.progress * 140 - 20; // recorre de -20% a 120% para entrar y salir limpio
    const soft = r.softness ?? 22;
    const g = `linear-gradient(${r.angle ?? 250}deg, black ${p - soft}%, transparent ${p + soft}%)`;
    revealMask = { WebkitMaskImage: g, maskImage: g };
  }
  return (
    <>
      {r ? img(r.darkExposure ?? 0.1) : null}
      {r ? img(exposure, revealMask) : img(exposure)}
      {light.shade ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(${light.shade.angle}deg, rgba(0,0,0,${light.shade.strength}) 0%, rgba(0,0,0,${light.shade.strength * 0.55}) ${(light.shade.stop ?? 55) * 0.5}%, rgba(0,0,0,0) ${light.shade.stop ?? 55}%)`,
            mixBlendMode: "multiply",
            ...maskStyle(plate.mask),
          }}
        />
      ) : null}
      {light.sweep && light.sweep.opacity > 0.001 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(${light.sweep.angle}deg, rgba(255,255,255,0) ${light.sweep.progress * 140 - 20 - (light.sweep.width ?? 9)}%, rgba(255,255,255,0.9) ${light.sweep.progress * 140 - 20}%, rgba(255,255,255,0) ${light.sweep.progress * 140 - 20 + (light.sweep.width ?? 9)}%)`,
            mixBlendMode: "soft-light",
            opacity: light.sweep.opacity,
            ...maskStyle(plate.mask),
          }}
        />
      ) : null}
      {light.sweep && light.sweep.opacity > 0.001 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(${light.sweep.angle}deg, rgba(255,255,255,0) ${light.sweep.progress * 140 - 20 - (light.sweep.width ?? 9) * 0.35}%, rgba(255,255,255,0.55) ${light.sweep.progress * 140 - 20}%, rgba(255,255,255,0) ${light.sweep.progress * 140 - 20 + (light.sweep.width ?? 9) * 0.35}%)`,
            mixBlendMode: "screen",
            opacity: light.sweep.opacity * 0.45,
            ...maskStyle(plate.mask),
          }}
        />
      ) : null}
      {(light.rims ?? []).map((rim) =>
        rim.opacity > 0.001 && plate.rims[rim.name] ? (
          <React.Fragment key={rim.name}>
            {rim.glow ? (
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  background: rim.color,
                  opacity: rim.opacity * 0.9,
                  filter: `blur(${rim.glow}px)`,
                  mixBlendMode: "screen",
                  ...maskStyle(plate.rims[rim.name]),
                }}
              />
            ) : null}
            <div
              style={{
                position: "absolute",
                inset: 0,
                background: rim.color,
                opacity: rim.opacity,
                mixBlendMode: "screen",
                ...maskStyle(plate.rims[rim.name]),
              }}
            />
          </React.Fragment>
        ) : null,
      )}
    </>
  );
};

export const ProductPlate: React.FC<{
  shot: Shot;
  light?: Lighting;
  reflection?: Reflection;
  style?: CSSProperties;
}> = ({ shot, light = {}, reflection, style }) => {
  const plate: Plate = PLATES[shot.plate];
  const s = shot.scale;
  const W = plate.w * s;
  const H = plate.h * s;
  const left = shot.at[0] - shot.focus[0] * s;
  const top = shot.at[1] - shot.focus[1] * s;
  const fadeTop = shot.fadeTop ?? plate.fadeTop;
  const fade = fadeTop ? fadeTop * s : 0;
  const containerMask = fade
    ? `linear-gradient(to bottom, transparent ${fade * 0.12}px, rgba(0,0,0,0.35) ${fade * 0.55}px, black ${fade}px)`
    : undefined;
  const body = (
    <div
      style={{
        position: "absolute",
        left,
        top,
        width: W,
        height: H,
        WebkitMaskImage: containerMask,
        maskImage: containerMask,
        filter: light.blur ? `blur(${light.blur}px)` : undefined,
        ...style,
      }}
    >
      <PlateLayers plate={plate} light={light} />
    </div>
  );
  if (!reflection) return body;
  // Espejo respecto al piso: en coordenadas locales (antes de voltear) el piso queda en floorY·s,
  // y el reflejo se desvanece hacia arriba de ese punto (que en pantalla es hacia abajo).
  const floor = top + reflection.floorY * s;
  const mTop = 2 * floor - (top + H);
  const yFloorLocal = reflection.floorY * s;
  const fadePx = (reflection.fade ?? 700) * s;
  const reflMask = `linear-gradient(to bottom, transparent ${yFloorLocal - fadePx}px, rgba(0,0,0,0.85) ${yFloorLocal}px)`;
  return (
    <>
      <div
        style={{
          position: "absolute",
          left,
          top: mTop,
          width: W,
          height: H,
          transform: "scaleY(-1)",
          opacity: reflection.opacity,
          filter: `blur(${reflection.blur ?? 3}px)`,
          WebkitMaskImage: reflMask,
          maskImage: reflMask,
        }}
      >
        <PlateLayers plate={plate} light={{ ...light, sweep: undefined, reveal: undefined }} />
      </div>
      {body}
    </>
  );
};

/** Interpola dos encuadres (foco, posición y escala) con un avance 0→1. */
export const lerpShot = (a: Shot, b: Shot, p: number): Shot => ({
  plate: a.plate,
  focus: [a.focus[0] + (b.focus[0] - a.focus[0]) * p, a.focus[1] + (b.focus[1] - a.focus[1]) * p],
  fadeTop: a.fadeTop,
  at: [a.at[0] + (b.at[0] - a.at[0]) * p, a.at[1] + (b.at[1] - a.at[1]) * p],
  scale: a.scale * Math.pow(b.scale / a.scale, p),
});
