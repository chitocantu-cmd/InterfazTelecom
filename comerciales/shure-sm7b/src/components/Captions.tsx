import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { SAFE } from "../config/brand";
import { EASE, ramp } from "../lib/time";
import { VO, wordTimes } from "../lib/words";
import { TYPE } from "./Type";

/**
 * Subtítulos integrados de la locución (para ver sin sonido). Una línea sobria en la zona segura inferior,
 * las palabras se encienden al ritmo de la voz. Las frases que ya están en pantalla como tipografía
 * principal (caption: false en timeline.json) no se duplican.
 */
export const Captions: React.FC<{ variant?: "cine" | "toon" }> = ({ variant = "cine" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const lines = VO.filter((l) => l.caption);
  const active = lines.find((l, i) => {
    const next = lines[i + 1];
    const until = Math.min(l.end + 0.4, next ? next.start - 0.05 : Infinity);
    return t >= l.start - 0.08 && t < until;
  });
  if (!active) return null;
  const next = lines[lines.indexOf(active) + 1];
  const until = Math.min(active.end + 0.4, next ? next.start - 0.05 : Infinity);
  const o = Math.min(ramp(t, active.start - 0.08, active.start + 0.12, EASE.out), 1 - ramp(t, until - 0.18, until, EASE.in));
  const words = wordTimes(active);
  const toon = variant === "toon";
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: SAFE.left,
          width: SAFE.right - SAFE.left - 20,
          top: SAFE.bottom - 76,
          display: "flex",
          flexWrap: "wrap",
          columnGap: "0.28em",
          rowGap: 4,
          opacity: o,
          ...TYPE.body,
          fontSize: 36,
          fontWeight: 500,
          lineHeight: 1.18,
          textShadow: "0 2px 14px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.6)",
          // versión cartoon: caja de narración de tinta con texto de papel (se lee sobre cualquier viñeta)
          ...(toon
            ? {
                width: "auto",
                maxWidth: SAFE.right - SAFE.left - 20,
                top: "auto",
                bottom: 1920 - SAFE.bottom + 6,
                padding: "8px 18px 10px",
                background: "#141216",
                color: "#F6F0E4",
                border: "4px solid #F6F0E4",
                boxShadow: "8px 8px 0 #141216",
                fontStretch: "88%",
                fontWeight: 700,
                fontSize: 34,
                textShadow: "none",
                transform: `translateY(${(1 - o) * 14}px)`,
              }
            : {}),
        }}
      >
        {words.map((w, i) => {
          const lit = ramp(t, w.at - 0.04, w.at + 0.12, EASE.out);
          return (
            <span key={i} style={{ opacity: (toon ? 0.45 : 0.38) + (toon ? 0.55 : 0.62) * lit }}>
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
