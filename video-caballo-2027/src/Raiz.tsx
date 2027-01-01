import React from "react";
import { Composition } from "remotion";
import { Show } from "./Show";
import { DUR, FPS, H, W } from "./util";
export const Raiz: React.FC = () => <Composition id="Caballo2027" component={Show} durationInFrames={DUR * FPS} fps={FPS} width={W} height={H} />;
