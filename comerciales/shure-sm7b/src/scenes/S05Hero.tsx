import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Haze } from "../components/Atmosphere";
import { ProductPlate } from "../components/ProductPlate";
import { MaskLine, Rule, TYPE } from "../components/Type";
import { BRAND, FONTS, SAFE } from "../config/brand";
import { Shot } from "../config/product";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";

const T0 = TL.scenes.hero.from;
const T1 = TL.scenes.hero.to;
const HERO_WORD_SIZE = 420;
const HERO_WORD_TOP = 760;
/** línea del piso brillante: base de la caja de letras (alto de línea 0.8 + 0.1 em de margen) */
const HERO_FLOOR = HERO_WORD_TOP + HERO_WORD_SIZE * 0.9 - 18;

/** Posición del producto en el plano héroe (tiempo global). La escena 06 parte exactamente de aquí. */
export const heroShot = (tg: number): Shot => ({
  plate: "lateral",
  focus: [1500, 1450],
  at: [540, k(tg, [T0, T1], [566, 548], EASE.linear)],
  scale: k(tg, [T0, T1], [0.372, 0.39], EASE.linear),
});

export const HERO_LIGHT = (accent: string) => ({
  contrast: 1.12,
  shade: { angle: 90, strength: 0.62, stop: 60 },
  rims: [
    { name: "derecha", color: accent, opacity: 0.95, glow: 18 },
    { name: "izquierda", color: "#ffffff", opacity: 0.42 },
    { name: "superior", color: "#ffffff", opacity: 0.38 },
  ],
});

/**
 * ESCENA 05 — HERO SHOT (0:17–0:21)
 * El plano más contundente: el SM7B suspendido sobre negro, luz de estudio y contraluz rojo, delante de
 * un "SM7B" monumental en metal que se refleja en un piso brillante. Cámara lenta y elegante.
 */
export const S05Hero: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const tg = t + T0;
  const end = T1 - T0;
  // corte desde negro directo a luz dura: el producto llega sobreexpuesto y se asienta (sin velo gris)
  const on = ramp(t, 0, 0.05, EASE.linear);
  const flash = 1 - ramp(t, 0, 0.55, EASE.out);
  const sweep = k(t, [1.1, 2.5], [0, 1], EASE.sweep);
  const exit = ramp(t, end - 0.28, end, EASE.in);

  const letters = p.copy.heroWord.split("");
  const typeScale = k(t, [0, end], [1.0, 1.025], EASE.linear);

  return (
    <AbsoluteFill style={{ background: "#020203" }}>
      {/* luz de fondo: un círculo de luz de estudio detrás del producto */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 70% 42% at 52% 40%, #1d1d22 0%, #0c0c0f 45%, #040405 75%)",
          opacity: on,
        }}
      />
      <Haze opacity={0.45 * on} angle={108} x={66} />

      {/* SM7B monumental en metal, detrás del micrófono */}
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1080,
          top: HERO_WORD_TOP,
          display: "flex",
          justifyContent: "center",
          transform: `scale(${typeScale}) translateY(${exit * 40}px)`,
          opacity: 1 - exit,
          WebkitBoxReflect: "below -18px linear-gradient(to bottom, rgba(0,0,0,0) 76%, rgba(255,255,255,0.2) 100%)",
        }}
      >
        {letters.map((ch, i) => {
          const pIn = ramp(t, 0.02 + i * 0.06, 0.5 + i * 0.06, EASE.slam);
          return (
            <div key={i} style={{ overflow: "hidden", padding: "0.05em 0" }}>
              <div
                style={{
                  fontFamily: FONTS.display,
                  fontStretch: "62%",
                  fontWeight: 800,
                  fontSize: HERO_WORD_SIZE,
                  lineHeight: 0.8,
                  letterSpacing: "-0.02em",
                  transform: `translateY(${(1 - pIn) * 100}%)`,
                  backgroundImage: `linear-gradient(176deg, #FAFAF7 0%, #C9CACC 30%, #7E8084 52%, #D7D8DA 70%, #6A6C70 100%)`,
                  backgroundSize: "100% 100%",
                  WebkitBackgroundClip: "text",
                  color: "transparent",
                  filter: "drop-shadow(0 24px 40px rgba(0,0,0,0.6))",
                }}
              >
                {ch}
              </div>
            </div>
          );
        })}
      </div>
      {/* línea de horizonte del piso brillante */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: HERO_FLOOR,
          width: 1080,
          height: 2,
          background: "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.22) 50%, rgba(255,255,255,0) 100%)",
          opacity: on * (1 - exit),
        }}
      />

      <ProductPlate
        shot={heroShot(tg)}
        light={{
          ...HERO_LIGHT(p.accent),
          exposure: on * (0.98 + flash * 0.45),
          sweep: { progress: sweep, angle: 72, width: 12, opacity: 0.95 },
        }}
      />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 35% at 60% 34%, rgba(255,255,255,0.5), rgba(255,255,255,0) 70%)`, opacity: flash * 0.35, mixBlendMode: "screen" }} />

      <div style={{ position: "absolute", left: SAFE.left, top: HERO_FLOOR + 66, width: SAFE.right - SAFE.left, opacity: 1 - exit }}>
        <MaskLine t={t} inAt={0.95} dur={0.7} style={{ ...TYPE.display, fontSize: 54, fontStretch: "66%", letterSpacing: "0.03em", whiteSpace: "nowrap" }}>
          {p.copy.heroTagline.replace(/\.$/, "")}
          {p.copy.heroTagline.endsWith(".") ? <span style={{ color: p.accent }}>.</span> : null}
        </MaskLine>
        {p.price.show ? (
          <div style={{ display: "flex", alignItems: "flex-end", gap: 22, marginTop: 24 }}>
            <Rule t={t} at={1.75} width={64} color={p.accent} thickness={4} style={{ marginBottom: 24 }} />
            <MaskLine t={t} inAt={1.85} dur={0.6} style={{ ...TYPE.display, fontSize: 92, fontStretch: "78%", letterSpacing: "0" }}>
              {p.price.amount} <span style={{ fontSize: 46, letterSpacing: "0.06em" }}>{p.price.currency}</span>
            </MaskLine>
            <MaskLine t={t} inAt={2.1} dur={0.5} style={{ ...TYPE.label, fontSize: 22, color: BRAND.colors.mute, paddingBottom: 14 }}>
              {p.price.note}
            </MaskLine>
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
