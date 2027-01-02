import React from "react";

/**
 * Reflejo de softbox que recorre una superficie. Se recorta con la máscara alfa de la misma
 * fotografía del producto, así que sólo ilumina el metal y el cuerpo reales, nunca el fondo.
 */
export const LightSweep: React.FC<{
  mask: string; // URL de la fotografía con alfa
  progress: number; // 0 → 1
  angle?: number;
  band?: number; // ancho de la franja en %
  opacity?: number;
  color?: string;
  blend?: React.CSSProperties["mixBlendMode"];
}> = ({ mask, progress, angle = 115, band = 14, opacity = 0.4, color = "255,249,238", blend = "screen" }) => {
  const x = -30 + progress * 160;
  const g = `linear-gradient(${angle}deg, rgba(${color},0) ${x - band}%, rgba(${color},${opacity * 0.45}) ${x - band * 0.45}%, rgba(${color},${opacity}) ${x}%, rgba(${color},${opacity * 0.45}) ${x + band * 0.45}%, rgba(${color},0) ${x + band}%)`;
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: g,
        mixBlendMode: blend,
        WebkitMaskImage: `url(${mask})`,
        maskImage: `url(${mask})`,
        WebkitMaskSize: "100% 100%",
        maskSize: "100% 100%",
        pointerEvents: "none",
      }}
    />
  );
};
