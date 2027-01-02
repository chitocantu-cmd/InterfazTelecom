import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { LightSweep } from "../components/LightSweep";
import { Reveal } from "../components/Reveal";
import { COPY } from "../config/product";
import { C, FONT } from "../config/theme";
import { easeOut, lerp } from "../lib/anim";

const MIC = staticFile("sm58/sm58_frente.png");
const SHADOW = staticFile("sm58/sm58_frente_sombra.png");
// medidas de tools/assets (public/sm58/meta.json)
const MW = 723, MH = 2312, PAD = { l: 260, t: 200, r: 900, b: 260 };
const H_DISP = 1120;
const S = H_DISP / MH;
const BOTTOM = 1592;

/** 03–07 s · SM58 completo, de pie en un fondo infinito blanco cálido, luz de softbox y sombra real. */
export const Hero: React.FC = () => {
  const f = useCurrentFrame();
  const w = MW * S;
  const left = 540 - w / 2;
  const top = BOTTOM - H_DISP;
  const cam = lerp(f, [0, 120], [1.055, 1.0], easeOut);
  const exposure = lerp(f, [0, 20], [1.18, 1], easeOut);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${cam})`, transformOrigin: "50% 64%", filter: `brightness(${exposure})` }}>
        <Img src={staticFile("sm58/fondo_estudio.jpg")} style={{ width: 1080, height: 1920 }} />
        <Img
          src={SHADOW}
          style={{
            position: "absolute",
            left: left - PAD.l * S,
            top: top - PAD.t * S,
            width: (MW + PAD.l + PAD.r) * S,
            height: (MH + PAD.t + PAD.b) * S,
          }}
        />
        <div style={{ position: "absolute", left, top, width: w, height: H_DISP }}>
          <Img src={MIC} style={{ width: "100%", height: "100%" }} />
          <LightSweep mask={MIC} progress={lerp(f, [14, 112], [0, 1])} angle={168} band={12} opacity={0.34} />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: C.paper, opacity: lerp(f, [0, 14], [1, 0], easeOut) }} />
      <div style={{ position: "absolute", top: 244, left: 0, right: 0, textAlign: "center", fontFamily: FONT }}>
        <Reveal at={10} dur={26}>
          <div style={{ fontSize: 86, fontWeight: 500, letterSpacing: "0.16em", color: C.ink, marginRight: "-0.16em" }}>
            {COPY.heroTitle}
          </div>
        </Reveal>
        <div style={{ width: lerp(f, [20, 36], [0, 56], easeOut), height: 3, background: C.red, margin: "22px auto 26px" }} />
        <Reveal at={26} dur={24}>
          <div style={{ fontSize: 44, fontWeight: 300, color: C.ink2, letterSpacing: "0.005em" }}>{COPY.heroSub}</div>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};
