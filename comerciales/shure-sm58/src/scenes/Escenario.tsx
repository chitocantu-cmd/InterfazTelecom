import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Vignette } from "../components/Finish";
import { lerp } from "../lib/anim";

/**
 * 11–14 s · Contexto real: fotografía oficial de Shure de un SM58 en escenario, a contraluz.
 * Sólo se reencuadra y se mueve la cámara; el micrófono no se toca.
 */
export const Escenario: React.FC = () => {
  const f = useCurrentFrame();
  const s = lerp(f, [0, 100], [1.03, 1.13], (t) => t);
  const glow = 0.16 + 0.07 * Math.sin(f / 9) + 0.04 * Math.sin(f / 3.7);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "70% 44%" }}>
        <Img src={staticFile("sm58/contexto_escenario.jpg")} style={{ width: 1080, height: 1920 }} />
        {/* respiración de la luz de escenario (misma fuente que ya está en la foto) */}
        <AbsoluteFill
          style={{
            background: "radial-gradient(circle at 12% 66%, rgba(255,232,190,1) 0%, rgba(255,214,160,0.5) 18%, rgba(255,200,140,0) 46%)",
            mixBlendMode: "screen",
            opacity: glow,
          }}
        />
      </AbsoluteFill>
      <Vignette strength={0.35} color="10,6,2" />
    </AbsoluteFill>
  );
};
