import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { DETAIL_SHOTS, Shot } from "../../config/product";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, k, ramp, TL } from "../../lib/time";
import { vo } from "../../lib/words";
import { CaptionBox, Halftone, Lettering, pop, ToonPlate } from "../kit";
import { LETTER, TOON } from "../theme";

const T0 = TL.scenes.precision.from;
const T1 = TL.scenes.precision.to;

/** Encuadres de las viñetas de detalle (mismas piezas reales que la versión cinematográfica). */
const PANEL = { x: 60, y: 300, w: 960, h: 760 };
const TOON_SHOTS: { from: Shot; to: Shot }[] = [
  { from: { plate: "lateral", focus: [900, 1700], at: [580, 690], scale: 0.6 }, to: { plate: "lateral", focus: [900, 1700], at: [560, 690], scale: 0.66 } },
  { from: { plate: "lateral", focus: [2150, 1200], at: [520, 680], scale: 0.72 }, to: { plate: "lateral", focus: [2150, 1200], at: [540, 680], scale: 0.79 } },
  { from: { plate: "lateral", focus: [1250, 520], at: [560, 660], scale: 0.86 }, to: { plate: "lateral", focus: [1250, 520], at: [540, 660], scale: 0.92 } },
  { from: { plate: "tresCuartos", focus: [1530, 1330], at: [540, 680], scale: 0.78 }, to: { plate: "tresCuartos", focus: [1530, 1330], at: [540, 680], scale: 0.84 } },
  { from: { plate: "trasera", focus: [1500, 1620], at: [540, 700], scale: 0.86 }, to: { plate: "trasera", focus: [1500, 1620], at: [540, 700], scale: 0.92 } },
];

/** Diagrama cardioide de cómic: r = ½(1 + cos θ), 0° hacia arriba = frente del micrófono. */
const ToonCardioid: React.FC<{ size: number; draw: number; color: string }> = ({ size, draw, color }) => {
  const c = size / 2;
  const R = size * 0.4;
  const pts: string[] = [];
  for (let i = 0; i <= 180; i++) {
    const th = (i / 180) * Math.PI * 2;
    const r = 0.5 * (1 + Math.cos(th)) * R;
    pts.push(`${(c + r * Math.sin(th)).toFixed(1)},${(c - r * Math.cos(th) + R * 0.35).toFixed(1)}`);
  }
  return (
    <svg width={size} height={size} style={{ overflow: "visible" }}>
      <circle cx={c + 12} cy={c + 12} r={c - 6} fill={TOON.ink} />
      <circle cx={c} cy={c} r={c - 6} fill={TOON.paper} stroke={TOON.ink} strokeWidth={8} />
      <circle cx={c} cy={c + R * 0.35} r={R} fill="none" stroke={TOON.ink} strokeWidth={2.5} strokeDasharray="8 8" opacity={0.6} />
      <polygon points={pts.join(" ")} fill={color} stroke={TOON.ink} strokeWidth={7} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} fillOpacity={draw} />
      <text x={c} y={34} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={20} fontWeight={500} fill={TOON.ink}>
        0°
      </text>
    </svg>
  );
};

/**
 * 03 PRECISIÓN (0:06–0:11) — viñetas de detalle que entran deslizándose a ritmo (rejilla, cuerpo, XLR,
 * montaje, controles). Las tres características se estampan con la voz; el cardioide aparece como
 * calcomanía sobre la viñeta.
 */
export const T03Precision: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const cuts = TL.cuts.precision.map((c) => c - T0);
  const end = T1 - T0;
  const cur = cuts.reduce((n, c, j) => (t >= c ? j : n), 0);

  const panelFor = (n: number) => {
    const st = cuts[n];
    const stop = n === cuts.length - 1 ? end : cuts[n + 1];
    const dir = n % 2 === 0 ? 1 : -1;
    const inP = n === 0 ? Math.min(pop(t, st, { damping: 12, stiffness: 210 }), 1.04) : pop(t, st - 0.04, { damping: 13, stiffness: 230 });
    const pr = k(t, [st, stop], [0, 1], EASE.linear);
    const def = TOON_SHOTS[n];
    const s = def.from.scale * Math.pow(def.to.scale / def.from.scale, pr);
    const shot: Shot = { plate: def.from.plate, focus: def.from.focus, at: [def.from.at[0] + (def.to.at[0] - def.from.at[0]) * pr, def.from.at[1]], scale: s };
    const dx = n === 0 ? 0 : (1 - inP) * 1180 * dir;
    const sc = n === 0 ? 0.6 + 0.4 * inP : 1;
    const rot = (n % 2 ? -0.9 : 0.9) + (1 - Math.min(inP, 1)) * 6 * dir;
    return (
      <div
        key={n}
        style={{
          position: "absolute",
          left: PANEL.x,
          top: PANEL.y,
          width: PANEL.w,
          height: PANEL.h,
          transform: `translateX(${dx}px) rotate(${rot}deg) scale(${sc})`,
        }}
      >
        <div style={{ position: "absolute", inset: 0, background: TOON.ink, transform: "translate(16px, 16px)" }} />
        <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: TOON.paper, border: `${TOON.line}px solid ${TOON.ink}` }}>
          <Halftone color={p.accent} cell={20} dot={4} opacity={0.32} />
          <div style={{ position: "absolute", left: -PANEL.x - TOON.line, top: -PANEL.y - TOON.line, width: 1080, height: 1920 }}>
            <ToonPlate shot={shot} />
          </div>
        </div>
      </div>
    );
  };

  // características, ligadas a "Cada palabra / detalle / historia"
  const f = [vo("p3").start - T0 - 0.1, vo("p4").start - T0 - 0.1, vo("p5").start - T0 - 0.1];
  const outs = [f[1] - 0.12, f[2] - 0.12, end];
  const feats = [p.copy.feature1, p.copy.feature2, p.copy.feature3];
  const fi = f.reduce((n, at, j) => (t >= at ? j : n), -1);

  const label = DETAIL_SHOTS[cur].label;
  const labelIn = pop(t, cuts[cur], { damping: 12, stiffness: 260 });
  const card = pop(t, f[1] + 0.05, { damping: 9 });
  const cardOut = ramp(t, outs[1] - 0.1, outs[1] + 0.1, EASE.in);

  return (
    <AbsoluteFill style={{ background: TOON.paper, overflow: "hidden" }}>
      <Halftone color={TOON.paperDeep} cell={22} dot={4.4} />
      {cur > 0 && t < cuts[cur] + 0.4 ? panelFor(cur - 1) : null}
      {panelFor(cur)}

      {/* rótulo de la pieza */}
      <div style={{ position: "absolute", left: 60, top: 212, transformOrigin: "0% 50%", transform: `scale(${labelIn})` }}>
        <CaptionBox bg={TOON.ink} shadow={p.accent} pad="10px 18px">
          <div style={{ ...LETTER.label, fontSize: 24, color: TOON.paper }}>
            {String(cur + 1).padStart(2, "0")} / {String(DETAIL_SHOTS.length).padStart(2, "0")} · {label}
          </div>
        </CaptionBox>
      </div>

      {card > 0 && cardOut < 1 ? (
        <div style={{ position: "absolute", left: 740, top: 226, transform: `scale(${card * (1 - cardOut)}) rotate(${8 - 4 * card}deg)` }}>
          <ToonCardioid size={250} draw={ramp(t, f[1] + 0.1, f[1] + 0.8, EASE.dolly)} color={p.accent} />
        </div>
      ) : null}

      {/* característica vigente */}
      {fi >= 0 ? (
        <div style={{ position: "absolute", left: 80, top: 1102, width: 860 }}>
          {feats.map((txt, n) => {
            if (n !== fi && !(n === fi - 1 && t < f[fi] + 0.15)) return null;
            const s = pop(t, f[n], { damping: 9, stiffness: 230 });
            const o = 1 - ramp(t, outs[n] - 0.05, outs[n] + 0.12, EASE.in);
            return (
              <div key={n} style={{ position: "absolute", left: 0, top: 0, transformOrigin: "0% 60%", transform: `scale(${s * o}) rotate(-2deg)` }}>
                <div style={{ ...LETTER.label, fontSize: 22, color: TOON.ink, marginBottom: 20 }}>
                  {String(n + 1).padStart(2, "0")} — 03
                </div>
                <Lettering
                  size={104}
                  fill={p.accent}
                  strokeW={8}
                  shadow={{ dx: 10, dy: 10, color: TOON.ink, depth: 2 }}
                  style={{ maxWidth: 860 }}
                  font={{ ...LETTER.comic, lineHeight: 1.02 }}
                  wrap
                >
                  {txt}
                </Lettering>
              </div>
            );
          })}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
