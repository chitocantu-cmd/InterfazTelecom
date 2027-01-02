import React from "react";
import { Composition } from "remotion";
import { Comercial } from "./Comercial";
import { DURATION, FPS, H, W } from "./config/theme";

export const RemotionRoot: React.FC = () => (
  <Composition id="SM58-Enero-2027" component={Comercial} durationInFrames={DURATION} fps={FPS} width={W} height={H} />
);
