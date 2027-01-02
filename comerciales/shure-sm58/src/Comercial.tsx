import React, { useEffect, useState } from "react";
import { AbsoluteFill, Sequence, continueRender, delayRender, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { Grain } from "./components/Finish";
import { FPS, T } from "./config/theme";
import { fontsReady } from "./lib/fonts";
import { Cierre } from "./scenes/Cierre";
import { DetalleCuerpo, DetalleRejilla, DetalleXLR } from "./scenes/Detalles";
import { Escenario } from "./scenes/Escenario";
import { Hero } from "./scenes/Hero";
import { Macro } from "./scenes/Macro";

const fr = (s: number) => Math.round(s * FPS);
const span = ([a, b]: readonly [number, number], extra = 0) => ({ from: fr(a), durationInFrames: fr(b) - fr(a) + extra });

/** Comercial Shure SM58-LC · «Este año, hazte escuchar» · 18 s · 1080×1920 · 30 fps · sin locución. */
export const Comercial: React.FC = () => {
  const [handle] = useState(() => delayRender("fuentes"));
  useEffect(() => {
    fontsReady.then(() => continueRender(handle));
  }, [handle]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence {...span(T.macro)} name="00–03 Macro rejilla">
        <Macro />
      </Sequence>
      <Sequence {...span(T.hero)} name="03–07 Héroe">
        <Hero />
      </Sequence>
      <Sequence {...span(T.d1)} name="07 Claridad vocal">
        <DetalleRejilla />
      </Sequence>
      <Sequence {...span(T.d2)} name="08.3 Construcción resistente">
        <DetalleCuerpo />
      </Sequence>
      <Sequence {...span(T.d3)} name="09.7 Diseñado para el escenario">
        <DetalleXLR />
      </Sequence>
      <Sequence {...span(T.stage)} name="11–14 Escenario">
        <Escenario />
      </Sequence>
      <Sequence {...span(T.end)} name="14–18 Cierre">
        <Cierre />
      </Sequence>
      <Grain opacity={0.07} />
      <Audio src={staticFile("audio/sm58_musica.wav")} />
    </AbsoluteFill>
  );
};
