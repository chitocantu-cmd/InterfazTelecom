import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Reveal } from "../components/Reveal";
import { C, FONT } from "../config/theme";
import { COPY } from "../config/product";
import { easeIn, easeOut, lerp } from "../lib/anim";

const SRC = staticFile("sm58/macro_rejilla.png");

/**
 * 00–03 s · Macro de la rejilla. Una luz rasante recorre lentamente la malla metálica
 * y revela su textura. La capa base es la misma fotografía en penumbra; la luz es una
 * máscara móvil en espacio de pantalla (como una fuente que se desplaza, no un efecto).
 */
export const Macro: React.FC = () => {
  const f = useCurrentFrame();
  const scale = lerp(f, [0, 90], [1.0, 1.11], (t) => t);
  const rot = lerp(f, [0, 90], [0, -1.2], (t) => t);
  const ty = lerp(f, [0, 90], [0, -26], (t) => t);
  const x = lerp(f, [4, 84], [-30, 132], (t) => t * t * (3 - 2 * t));
  const base = lerp(f, [0, 30], [0.12, 0.3], easeOut);

  const img = (filter: string) => (
    <div
      style={{
        position: "absolute",
        inset: 0,
        transform: `translateY(${ty}px) scale(${scale}) rotate(${rot}deg)`,
        transformOrigin: "50% 62%",
      }}
    >
      <Img src={SRC} style={{ width: 1080, height: 1920, filter }} />
    </div>
  );
  const band = (w: number, a = 1) =>
    `linear-gradient(112deg, rgba(0,0,0,0) ${x - w}%, rgba(0,0,0,${0.5 * a}) ${x - w * 0.42}%, rgba(0,0,0,${a}) ${x}%, rgba(0,0,0,${0.5 * a}) ${x + w * 0.42}%, rgba(0,0,0,0) ${x + w}%)`;

  return (
    <AbsoluteFill style={{ background: C.black }}>
      {img(`brightness(${base}) contrast(1.15)`)}
      {/* luz principal: franja amplia y cálida */}
      <AbsoluteFill style={{ WebkitMaskImage: band(34), maskImage: band(34) }}>
        {img("brightness(1.05) contrast(1.08) sepia(0.14)")}
      </AbsoluteFill>
      {/* brillo especular: franja angosta sobre los alambres */}
      <AbsoluteFill style={{ WebkitMaskImage: band(9, 0.8), maskImage: band(9, 0.8), mixBlendMode: "screen", opacity: 0.55 }}>
        {img("brightness(1.5) contrast(1.35) sepia(0.1)")}
      </AbsoluteFill>
      {/* sombra superior para la lectura del titular */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(5,5,6,0.92) 0%, rgba(5,5,6,0.78) 20%, rgba(5,5,6,0.35) 34%, rgba(5,5,6,0) 46%)",
        }}
      />
      <div style={{ position: "absolute", top: 292, left: 0, right: 0, textAlign: "center", fontFamily: FONT }}>
        <div
          style={{
            width: lerp(f, [10, 26], [0, 52], easeOut),
            height: 3,
            background: C.red,
            margin: "0 auto 34px",
          }}
        />
        <Reveal at={14} dur={24}>
          <div style={{ fontSize: 64, fontWeight: 300, color: "rgba(242,237,228,0.8)", letterSpacing: "0.01em" }}>
            {COPY.opening[0]}
          </div>
        </Reveal>
        <Reveal at={22} dur={26} style={{ marginTop: 4 }}>
          <div style={{ fontSize: 112, fontWeight: 500, color: C.warmWhite, letterSpacing: "-0.025em", lineHeight: 1.05 }}>
            {COPY.opening[1]}
          </div>
        </Reveal>
      </div>
      {/* la luz sube hasta exponer el cuadro en blanco cálido: paso al estudio */}
      <AbsoluteFill style={{ background: C.paper, opacity: lerp(f, [74, 90], [0, 1], easeIn) }} />
    </AbsoluteFill>
  );
};
