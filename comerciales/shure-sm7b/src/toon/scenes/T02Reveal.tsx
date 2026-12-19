import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, k, ramp, TL } from "../../lib/time";
import { vo, wordTimes } from "../../lib/words";
import { CaptionBox, Halftone, ImpactFrame, Lettering, pop, shake, SpeedLines, Sunburst, ToonPlate, Twinkle } from "../kit";
import { LETTER, TOON } from "../theme";

const T0 = TL.scenes.reveal.from;

/**
 * 02 REVELACIÓN (0:03–0:06) — ¡PUM! Cuadro de impacto, rayos rojos y el SM7B cae desde arriba con rebote.
 * "TE ESCUCHAN." se estampa palabra por palabra con la voz; en el "ding" aparece la placa SHURE SM7B.
 */
export const T02Reveal: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const [sx, sy] = shake(t, 0, 0.36, 26);
  const drop = Math.min(pop(t, 0.03, { damping: 9, stiffness: 150, mass: 0.7 }), 1.05);
  const swing = 2.6 * Math.sin(t * 6) * Math.exp(-t * 1.2);
  const nameAt = TL.sfx.nameTing - T0;
  const line = vo("p2");
  const words = wordTimes(line, p.copy.reveal).map((w) => ({ ...w, at: w.at - T0 }));
  const shrink = ramp(t, nameAt - 0.1, nameAt + 0.25, EASE.out);
  const badge = pop(t, nameAt, { damping: 9 });

  return (
    <AbsoluteFill style={{ background: TOON.red, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px)` }}>
        <Sunburst a={p.accent} b={TOON.redDeep} rot={t * 14} cy={28} style={{ inset: -60 }} />
        <Halftone color={TOON.ink} cell={24} dot={3.4} opacity={0.16} fade="radial-gradient(circle at 50% 30%, transparent 30%, black 85%)" />
        <SpeedLines t={t} color={TOON.ink} cx={540} cy={520} inner={560} opacity={1 - ramp(t, 0.15, 0.9)} />
        <ToonPlate
          shot={{ plate: "lateral", focus: [1500, 1450], at: [540, 470 - (1 - drop) * 950], scale: 0.355 }}
          sticker
          shadow={{ dx: 20, dy: 20, color: TOON.ink }}
          swing={swing}
        />

        {/* TE ESCUCHAN. */}
        <div
          style={{
            position: "absolute",
            left: 80,
            top: k(t, [nameAt - 0.1, nameAt + 0.25], [930, 880], EASE.out),
            transformOrigin: "0% 0%",
            transform: `rotate(-5deg) scale(${1 - 0.22 * shrink})`,
          }}
        >
          {[words.slice(0, 1), words.slice(1)].map((row, r) => (
            <div key={r} style={{ display: "flex", gap: 30, marginTop: r ? -6 : 0 }}>
              {row.map((w, i) => {
                const s = pop(t, w.at - 0.06, { damping: 8, stiffness: 240 });
                                return (
                  <div key={i} style={{ transform: `scale(${s})`, transformOrigin: "30% 90%" }}>
                    <Lettering size={200} strokeW={12} shadow={{ dx: 16, dy: 16, color: TOON.ink, depth: 4 }}>
                      {w.text}
                    </Lettering>
                  </div>
                );
              })}
            </div>
          ))}
        </div>

        {/* placa SHURE SM7B */}
        {badge > 0 ? (
          <div style={{ position: "absolute", left: 80, top: 1215, transformOrigin: "10% 50%", transform: `scale(${badge}) rotate(${2 - 2 * badge + 1.5}deg)` }}>
            <CaptionBox bg={TOON.ink} shadow={TOON.paper} pad="14px 30px 10px">
              <div style={{ ...LETTER.label, fontSize: 32, color: TOON.paper, letterSpacing: "0.4em" }}>{p.copy.productBrand}</div>
              <Lettering size={150} fill={p.accent} stroke={TOON.paper} strokeW={6}>
                {p.copy.productModel}
              </Lettering>
            </CaptionBox>
            {[
              [520, -40, 70, 0],
              [560, 120, 46, 0.08],
              [-40, -30, 40, 0.14],
            ].map(([x, y, s, d], i) => {
              const tw = pop(t, nameAt + 0.05 + d, { damping: 7 });
              return <Twinkle key={i} size={s} style={{ position: "absolute", left: x, top: y, transform: `scale(${tw}) rotate(${t * 90}deg)` }} />;
            })}
          </div>
        ) : null}
      </AbsoluteFill>
      <ImpactFrame t={t} at={0} dur={0.05} cy={520} />
    </AbsoluteFill>
  );
};
