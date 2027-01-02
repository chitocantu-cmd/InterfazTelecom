import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Vignette } from "../components/Finish";
import { Label } from "../components/Label";
import { LightSweep } from "../components/LightSweep";
import { COPY } from "../config/product";
import { C } from "../config/theme";
import { lerp } from "../lib/anim";

const lin = (t: number) => t;
const DUR = 40;

/** 07–08.3 s · Rejilla metálica sobre negro profundo. */
export const DetalleRejilla: React.FC = () => {
  const f = useCurrentFrame();
  const src = staticFile("sm58/detalle_rejilla.png");
  const s = lerp(f, [0, DUR], [1.0, 1.07], lin);
  const tx = lerp(f, [0, DUR], [22, -12], lin);
  const w = 1160, h = (1956 * w) / 1100;
  return (
    <AbsoluteFill style={{ background: C.black }}>
      <AbsoluteFill style={{ transform: `translateX(${tx}px) scale(${s})`, transformOrigin: "60% 58%" }}>
        <div style={{ position: "absolute", left: (1080 - w) / 2, top: (1920 - h) / 2, width: w, height: h }}>
          <Img src={src} style={{ width: "100%", height: "100%", filter: "contrast(1.06) brightness(0.98)" }} />
          <LightSweep mask={src} progress={lerp(f, [0, DUR], [0.1, 0.85])} angle={120} band={16} opacity={0.42} />
        </div>
      </AbsoluteFill>
      <Vignette strength={0.55} color="0,0,0" />
      <Label text={COPY.details[0]} dark top={262} />
    </AbsoluteFill>
  );
};

/** 08.3–09.7 s · Cuerpo del micrófono: banda SHURE SM58 y cuerpo, en blanco cálido. */
export const DetalleCuerpo: React.FC = () => {
  const f = useCurrentFrame();
  const src = staticFile("sm58/sm58_frente.png");
  const w = 860, h = (2312 * w) / 723;
  const top = lerp(f, [0, DUR], [-250, -395], lin);
  return (
    <AbsoluteFill>
      <Img src={staticFile("sm58/fondo_cierre.jpg")} style={{ width: 1080, height: 1920, position: "absolute" }} />
      <div
        style={{
          position: "absolute",
          left: (1080 - w) / 2 + 250,
          top,
          width: w,
          height: h,
          transform: `rotate(${lerp(f, [0, DUR], [-1.2, -0.4], lin)}deg)`,
          filter: "drop-shadow(38px 26px 36px rgba(70,50,30,0.30))",
        }}
      >
        <Img src={src} style={{ width: "100%", height: "100%" }} />
        <LightSweep mask={src} progress={lerp(f, [0, DUR], [0.15, 0.7])} angle={100} band={10} opacity={0.3} />
      </div>
      <Vignette strength={0.1} />
      <Label text={COPY.details[1]} />
    </AbsoluteFill>
  );
};

/** 09.7–11 s · Conector XLR de 3 pines, en blanco cálido. */
export const DetalleXLR: React.FC = () => {
  const f = useCurrentFrame();
  const src = staticFile("sm58/detalle_xlr.png");
  const k = 0.92, w = 1200 * k, h = 1500 * k;
  const left = -30, top = 150;
  const ox = left + (1200 - 310) * k, oy = top + (1500 - 340) * k;
  const s = lerp(f, [0, DUR], [1.0, 1.08], lin);
  return (
    <AbsoluteFill>
      <Img src={staticFile("sm58/fondo_cierre.jpg")} style={{ width: 1080, height: 1920, position: "absolute" }} />
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${ox}px ${oy}px` }}>
        <div style={{ position: "absolute", left, top, width: w, height: h, filter: "drop-shadow(20px 44px 40px rgba(70,50,30,0.32))" }}>
          <Img src={src} style={{ width: "100%", height: "100%" }} />
          <LightSweep mask={src} progress={lerp(f, [0, DUR], [0.2, 0.9])} angle={135} band={12} opacity={0.34} />
        </div>
      </AbsoluteFill>
      <Vignette strength={0.1} />
      <Label text={COPY.details[2]} />
    </AbsoluteFill>
  );
};
