import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Shot } from "../../config/product";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, ramp, TL } from "../../lib/time";
import { CaptionBox, Halftone, ImpactFrame, Lettering, pop, shake, SpeedLines, Sunburst, ToonPlate, Twinkle } from "../kit";
import { LETTER, TOON } from "../theme";

const T0 = TL.scenes.hero.from;
const T1 = TL.scenes.hero.to;

/** Encuadre del producto en el hero; la escena 06 parte de aquí (continuidad). */
export const TOON_HERO_SHOT: Shot = { plate: "lateral", focus: [1500, 1450], at: [540, 470], scale: 0.355 };

/**
 * 05 HERO (0:17–0:21) — ¡TARÁN! Cuadro de impacto y el SM7B cae colgando sobre rayos rojos, como
 * estampa con sombra dura. "SM7B" monumental con extrusión, la frase en cinta de tinta y el precio en
 * etiqueta roja (sólo si price.show).
 */
export const T05Hero: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const end = T1 - T0;
  const [sx, sy] = shake(t, 0, 0.34, 24);
  const drop = Math.min(pop(t, 0.03, { damping: 9, stiffness: 140, mass: 0.7 }), 1.05);
  const swing = 2.2 * Math.sin(t * 5) * Math.exp(-t * 0.9) + 0.6 * Math.sin(t * 2.1);
  const exit = ramp(t, end - 0.22, end, EASE.in);
  const shot: Shot = { ...TOON_HERO_SHOT, at: [TOON_HERO_SHOT.at[0], TOON_HERO_SHOT.at[1] - (1 - drop) * 980] };
  const letters = p.copy.heroWord.split("");
  const tag = pop(t, 0.95, { damping: 11 });
  const price = pop(t, 1.85, { damping: 8, stiffness: 190 });

  return (
    <AbsoluteFill style={{ background: TOON.red, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px)` }}>
        <Sunburst a={p.accent} b={TOON.redDeep} rot={-t * 10} cy={26} rays={26} style={{ inset: -60 }} />
        <Halftone color={TOON.ink} cell={24} dot={3.4} opacity={0.15} fade="radial-gradient(circle at 50% 28%, transparent 30%, black 85%)" />
        <SpeedLines t={t} color={TOON.ink} cx={540} cy={500} inner={600} opacity={1 - ramp(t, 0.1, 0.8)} seed="hero" />

        {/* SM7B monumental, detrás del micrófono */}
        <div style={{ position: "absolute", left: 0, width: 1080, top: 668, display: "flex", justifyContent: "center", gap: 6, transform: `rotate(-4deg) scale(${1 - exit * 0.4})`, opacity: 1 - exit }}>
          {letters.map((ch, i) => {
            const s = pop(t, 0.12 + i * 0.07, { damping: 8, stiffness: 230 });
            return (
              <div key={i} style={{ transform: `scale(${s}) translateY(${Math.sin(t * 3 + i) * 6}px)`, transformOrigin: "50% 90%" }}>
                <Lettering size={400} strokeW={14} shadow={{ dx: 26, dy: 26, color: TOON.ink, depth: 7 }}>
                  {ch}
                </Lettering>
              </div>
            );
          })}
        </div>

        <ToonPlate shot={shot} sticker shadow={{ dx: 22, dy: 22, color: TOON.ink }} swing={swing} />

        <div style={{ position: "absolute", left: 80, top: 1088, transformOrigin: "0% 50%", transform: `scale(${tag * (1 - exit)}) rotate(-1.5deg)` }}>
          <CaptionBox bg={TOON.ink} shadow={TOON.paper} pad="12px 24px 6px">
            <Lettering size={58} fill={TOON.paper} stroke={TOON.ink} strokeW={0}>
              {p.copy.heroTagline}
            </Lettering>
          </CaptionBox>
        </div>

        {p.price.show && price > 0 ? (
          <div style={{ position: "absolute", left: 96, top: 1222, transformOrigin: "20% 50%", transform: `scale(${price * (1 - exit)}) rotate(-3deg)` }}>
            <CaptionBox bg={p.accent} shadow={TOON.ink} pad="10px 30px 12px">
              <div style={{ display: "flex", alignItems: "flex-end", gap: 16 }}>
                <Lettering size={118} strokeW={8} shadow={{ dx: 6, dy: 6, color: TOON.ink, depth: 1 }}>
                  {p.price.amount}
                </Lettering>
                <div style={{ paddingBottom: 14 }}>
                  <Lettering size={56} strokeW={6}>
                    {p.price.currency}
                  </Lettering>
                  <div style={{ ...LETTER.label, fontSize: 24, letterSpacing: "0.08em", color: TOON.paper, marginTop: 4 }}>{p.price.note}</div>
                </div>
              </div>
            </CaptionBox>
            {[
              [-34, -30, 54, 0],
              [600, -26, 40, 0.06],
              [560, 140, 34, 0.12],
            ].map(([x, y, s, d], i) => (
              <Twinkle key={i} size={s} style={{ position: "absolute", left: x, top: y, transform: `scale(${pop(t, 1.9 + d, { damping: 7 })}) rotate(${t * 80}deg)` }} />
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
      <ImpactFrame t={t} at={0} dur={0.05} cy={480} />
    </AbsoluteFill>
  );
};
