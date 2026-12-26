import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { Stage } from "./Stage";
import { Titles } from "./Titles";

/** Las luces del 2027 terminan de caer y se funden en el cielo del amanecer (paso de 21.2 s). */
const Fundido: React.FC = () => {
  const n = useCurrentFrame() - 1271;
  if (n < 1 || n > 26) return null;
  const k = interpolate(n, [0, 26], [1, 0], { easing: Easing.out(Easing.quad) });
  const baja = 27 * 26 * (1 - Math.exp(-n / 26));
  return (
    <AbsoluteFill style={{ mixBlendMode: "lighten", opacity: k }}>
      <Img
        src={staticFile("scene/ultimo-2027.jpg")}
        style={{ position: "absolute", width: 1080, height: 1920, transform: `translateY(${baja}px)`, filter: `blur(${n * 0.35}px)`, maskImage: "linear-gradient(180deg, transparent, #000 22%)", WebkitMaskImage: "linear-gradient(180deg, transparent, #000 22%)" }}
      />
    </AbsoluteFill>
  );
};

export const Film: React.FC<{ plates: string; audio: boolean; titles: boolean }> = ({ plates, audio, titles }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Stage plates={plates} />
      <Fundido />
      {titles ? (
        <AbsoluteFill style={{ opacity: interpolate(f, [1689, 1708], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
          <Titles />
        </AbsoluteFill>
      ) : null}
      {audio ? <Audio src={staticFile("audio/mezcla.wav")} /> : null}
    </AbsoluteFill>
  );
};
