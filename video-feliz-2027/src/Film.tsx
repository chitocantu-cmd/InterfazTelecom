import React from "react";
import { AbsoluteFill, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { Stage } from "./Stage";
import { Titles } from "./Titles";

export const Film: React.FC<{ plates: string; audio: boolean; titles: boolean }> = ({ plates, audio, titles }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Stage plates={plates} />
      {titles ? (
        <AbsoluteFill style={{ opacity: interpolate(f, [1689, 1708], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
          <Titles />
        </AbsoluteFill>
      ) : null}
      {audio ? <Audio src={staticFile("audio/mezcla.wav")} /> : null}
    </AbsoluteFill>
  );
};
