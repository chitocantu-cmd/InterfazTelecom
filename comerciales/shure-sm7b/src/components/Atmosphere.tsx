import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { SAFE } from "../config/brand";

/** Grano de película animado (8 placas precalculadas, cambia cada 2 cuadros a 60 fps = 30 fps de grano). */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.075 }) => {
  const frame = useCurrentFrame();
  const i = Math.floor(frame / 2) % 8;
  return (
    <AbsoluteFill style={{ mixBlendMode: "overlay", opacity, pointerEvents: "none" }}>
      {/* se montan las 8 para que todas estén decodificadas; sólo una es visible */}
      {Array.from({ length: 8 }).map((_, n) => (
        <Img key={n} src={staticFile(`fx/grain-${n}.png`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: n === i ? 1 : 0 }} />
      ))}
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.75 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      background: `radial-gradient(ellipse 85% 62% at 50% 46%, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength * 0.6}) 80%, rgba(0,0,0,${strength}) 100%)`,
    }}
  />
);

/** Haz de luz lateral en el aire del estudio (muy sutil, sólo da volumen). */
export const Haze: React.FC<{ opacity: number; angle?: number; color?: string; x?: number }> = ({ opacity, angle = 102, color = "255,255,255", x = 72 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      opacity,
      mixBlendMode: "screen",
      background: `linear-gradient(${angle}deg, rgba(${color},0) ${x - 30}%, rgba(${color},0.16) ${x - 6}%, rgba(${color},0.05) ${x + 8}%, rgba(${color},0) ${x + 26}%)`,
    }}
  />
);

/** Guía de zonas seguras de Reels/TikTok (sólo para revisión; no se renderiza en las versiones finales). */
export const SafeZones: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: SAFE.top, background: "rgba(0,160,255,0.28)" }} />
    <div style={{ position: "absolute", left: 0, top: SAFE.bottom, width: 1080, height: 1920 - SAFE.bottom, background: "rgba(0,160,255,0.28)" }} />
    <div style={{ position: "absolute", left: SAFE.right, top: 760, width: 1080 - SAFE.right, height: SAFE.bottom - 760, background: "rgba(0,160,255,0.28)" }} />
    <div
      style={{
        position: "absolute",
        left: SAFE.left,
        top: SAFE.top,
        width: SAFE.right - SAFE.left,
        height: SAFE.bottom - SAFE.top,
        border: "2px dashed rgba(0,200,255,0.8)",
      }}
    />
  </AbsoluteFill>
);
