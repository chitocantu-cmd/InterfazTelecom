import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, k, ramp, TL } from "../../lib/time";
import { vo, wordTimes } from "../../lib/words";
import { CaptionBox, Halftone, pop, ToonPlate } from "../kit";
import { LETTER, TOON } from "../theme";

/**
 * 01 SILENCIO (0:00–0:03) — iris de caricatura: se abre sobre la silueta del SM7B colgando en la oscuridad.
 * En el "clic" de encendido el micrófono se enciende (pasa de silueta a color) con un rebote y se
 * balancea. La narración entra en una caja de cómic, palabra por palabra con la voz. El iris se cierra
 * justo antes del golpe de 0:03.
 */
export const T01Silence: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const on = TL.sfx.powerOn;
  const cx = 540;
  const cy = 560;
  const R = k(t, [0.12, 0.85, 2.7, 2.92], [0, 640, 640, 0], EASE.out);
  const lit = t >= on ? 1 : 0;
  const u = t - on;
  const bump = lit ? 1 + 0.07 * Math.sin(u * 22) * Math.exp(-u * 6) : 1;
  const swing = lit ? 3.2 * Math.sin(u * 5.2) * Math.exp(-u * 1.1) : 0;
  const antic = 1 - 0.05 * ramp(t, 2.4, 2.7, EASE.in);
  const shock = lit && u < 0.5 ? 1 - ramp(u, 0.25, 0.5) : 0;

  const line = vo("p1");
  const words = wordTimes(line, p.copy.opening);
  const boxIn = pop(t, line.start - 0.18, { damping: 11 });
  const split = Math.ceil(words.length / 2) + (words.length > 4 ? 0 : 0);

  return (
    <AbsoluteFill style={{ background: TOON.ink }}>
      <AbsoluteFill style={{ clipPath: `circle(${R}px at ${cx}px ${cy}px)` }}>
        <AbsoluteFill style={{ background: TOON.paper }} />
        <Halftone color={TOON.paperDeep} cell={20} dot={4.4} fade="radial-gradient(circle at 50% 30%, transparent 25%, black 70%)" />
        <ToonPlate
          shot={{ plate: "lateral", focus: [1500, 1450], at: [540, 520], scale: 0.36 }}
          scaleMul={bump * antic}
          swing={swing}
          silhouette={lit ? 0 : 1}
          shadow={{ dx: 16, dy: 16, color: "rgba(20,18,22,0.18)" }}
        />
        {/* líneas de "¡clic!" alrededor del micrófono al encenderse */}
        {shock > 0 ? (
          <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: shock }}>
            {[
              [70, 420, 20, 380],
              [60, 520, 0, 525],
              [80, 620, 25, 665],
              [1010, 300, 1065, 260],
              [1020, 400, 1075, 400],
              [1005, 500, 1060, 540],
            ].map(([x1, y1, x2, y2], i) => (
              <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={TOON.ink} strokeWidth={10} strokeLinecap="round" />
            ))}
          </svg>
        ) : null}
      </AbsoluteFill>
      {/* borde rojo del iris */}
      {R > 4 ? (
        <div
          style={{
            position: "absolute",
            left: cx - R,
            top: cy - R,
            width: 2 * R,
            height: 2 * R,
            borderRadius: R,
            border: `12px solid ${p.accent}`,
            boxSizing: "border-box",
          }}
        />
      ) : null}

      {/* narración */}
      {boxIn > 0 && t < 2.92 ? (
        <div
          style={{
            position: "absolute",
            left: 80,
            top: 1230,
            transformOrigin: "0% 50%",
            transform: `scale(${0.6 + 0.4 * boxIn}) rotate(${-3 + 1.5 * boxIn}deg)`,
            opacity: Math.min(1, boxIn * 2),
          }}
        >
          <CaptionBox shadow={p.accent} pad="20px 30px 14px">
            {[words.slice(0, split), words.slice(split)].map((row, r) => (
              <div key={r} style={{ display: "flex", gap: "0.22em", ...LETTER.comic, fontSize: 104, color: TOON.ink }}>
                {row.map((w, i) => {
                  const s = pop(t, w.at - 0.04, { damping: 9, stiffness: 220 });
                  return (
                    <span key={i} style={{ display: "inline-block", transform: `scale(${s})`, transformOrigin: "50% 80%" }}>
                      {w.text}
                    </span>
                  );
                })}
              </div>
            ))}
          </CaptionBox>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
