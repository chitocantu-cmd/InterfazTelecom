import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ProductPlate } from "../components/ProductPlate";
import { SyncedWords, TYPE } from "../components/Type";
import { BRAND, SAFE } from "../config/brand";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";
import { vo, wordTimes } from "../lib/words";

/**
 * ESCENA 01 — EL SILENCIO (0:00–0:03)
 * Negro total. Respiración. El equipo se enciende (relevador + parpadeo de la luz) y una delgada luz roja
 * lateral dibuja el contorno del SM7B. El texto llega palabra por palabra con la voz.
 * 2.92 s: corte a negro absoluto (silencio estratégico antes del golpe).
 */
export const S01Silence: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS; // la escena empieza en 0: tiempo local = global
  const powerOn = TL.sfx.powerOn;
  const blackout = t >= TL.sfx.preHitSilence;

  // la luz se enciende con el relevador: dos parpadeos rápidos y luego sube lenta
  const flick = t < powerOn ? 0 : t < powerOn + 0.05 ? 0.85 : t < powerOn + 0.09 ? 0.15 : t < powerOn + 0.13 ? 0.7 : 1;
  const rise = ramp(t, powerOn + 0.1, 2.75, EASE.dolly);
  const rim = flick * (0.35 + 0.65 * rise);

  // cámara: avance casi imperceptible (tensión)
  const scale = k(t, [0, 3], [0.345, 0.37], EASE.linear);
  const drift = k(t, [0, 3], [14, -6], EASE.linear);

  const line = vo("p1");
  const words = wordTimes(line, p.copy.opening);

  if (blackout) return <AbsoluteFill style={{ background: "#000" }} />;

  return (
    <AbsoluteFill style={{ background: "#020203" }}>
      {/* la fuente de luz: una tira vertical roja fuera de foco a la derecha */}
      <div
        style={{
          position: "absolute",
          left: 1010,
          top: 260,
          width: 10,
          height: 1180,
          borderRadius: 10,
          background: `linear-gradient(to bottom, rgba(0,0,0,0), ${p.accent} 18%, ${BRAND.colors.redLight} 50%, ${p.accent} 82%, rgba(0,0,0,0))`,
          filter: "blur(9px)",
          opacity: rim * 0.85,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: rim * 0.55,
          background: `radial-gradient(ellipse 55% 45% at 100% 48%, rgba(229,9,20,0.32) 0%, rgba(229,9,20,0.08) 45%, rgba(0,0,0,0) 75%)`,
          mixBlendMode: "screen",
        }}
      />
      <ProductPlate
        shot={{ plate: "lateral", focus: [1500, 1480], at: [540 + drift, 860], scale }}
        light={{
          exposure: 0.05 + 0.07 * rise * flick,
          contrast: 1.2,
          shade: { angle: 90, strength: 0.85, stop: 80 },
          rims: [
            { name: "derecha", color: p.accent, opacity: rim, glow: 14 },
            { name: "superior", color: BRAND.colors.redLight, opacity: rim * 0.28 },
          ],
        }}
      />
      <div style={{ position: "absolute", left: SAFE.left, top: 1190, width: SAFE.right - SAFE.left }}>
        <SyncedWords
          t={t}
          words={words}
          breakAfter={balancedBreak(words.map((w) => w.text))}
          style={{ ...TYPE.display, fontSize: 116, rowGap: 6, color: "rgba(242,242,238,0.94)" }}
          wordStyle={(i) => (i === words.length - 1 ? { color: "rgba(242,242,238,0.94)" } : {})}
        />
      </div>
    </AbsoluteFill>
  );
};

/** Índice de la palabra tras la cual partir una frase en dos líneas de largo parecido. */
function balancedBreak(ws: string[]): number {
  const total = ws.join(" ").length;
  let acc = 0;
  let best = 0;
  let bestDiff = Infinity;
  ws.forEach((w, i) => {
    acc += w.length + (i ? 1 : 0);
    const d = Math.abs(total - acc - acc);
    if (d < bestDiff && i < ws.length - 1) {
      bestDiff = d;
      best = i;
    }
  });
  return best;
}
