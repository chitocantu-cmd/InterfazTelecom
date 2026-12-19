import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { Captions } from "./components/Captions";
import { Grain, SafeZones, Vignette } from "./components/Atmosphere";
import { CommercialProps } from "./config/schema";
import { sec, TL } from "./lib/time";
import "./lib/fonts";
import { S01Silence } from "./scenes/S01Silence";
import { S02Reveal } from "./scenes/S02Reveal";
import { S03Precision } from "./scenes/S03Precision";
import { S04Create } from "./scenes/S04Create";
import { S05Hero } from "./scenes/S05Hero";
import { S06Close } from "./scenes/S06Close";

type SceneId = keyof typeof TL.scenes;
export const SCENES: { id: SceneId; name: string; C: React.FC<{ p: CommercialProps }> }[] = [
  { id: "silence", name: "01 Silencio", C: S01Silence },
  { id: "reveal", name: "02 Revelación", C: S02Reveal },
  { id: "precision", name: "03 Precisión", C: S03Precision },
  { id: "create", name: "04 Hecho para crear", C: S04Create },
  { id: "hero", name: "05 Hero", C: S05Hero },
  { id: "close", name: "06 Cierre", C: S06Close },
];

/** Una escena suelta con el mismo acabado (grano, viñeta) que el comercial: para revisar en Studio. */
export const SceneOnly: React.FC<CommercialProps & { scene: SceneId }> = ({ scene, ...p }) => {
  const s = SCENES.find((x) => x.id === scene)!;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <s.C p={p} />
      <Vignette strength={0.55} />
      <Grain />
      {p.version.showSafeZones ? <SafeZones /> : null}
    </AbsoluteFill>
  );
};

/**
 * El comercial completo. Cada escena es una <Sequence> con su propio tiempo local; los tiempos salen de
 * timeline.json, el mismo archivo que usa tools/audio/build_audio.py para colocar música, efectos y voz.
 */
export const Commercial: React.FC<CommercialProps> = (p) => {
  const vo = p.version.withVoiceover;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SCENES.map(({ id, name, C }) => {
        const sc = TL.scenes[id];
        return (
          <Sequence key={id} name={name} from={sec(sc.from)} durationInFrames={sec(sc.to) - sec(sc.from)} premountFor={sec(1)}>
            <C p={p} />
          </Sequence>
        );
      })}
      <Vignette strength={0.55} />
      <Grain />
      {vo && p.version.showCaptions ? <Captions /> : null}
      {p.version.showSafeZones ? <SafeZones /> : null}
      <Audio src={staticFile(vo ? "audio/master_vo.wav" : "audio/master_novo.wav")} />
    </AbsoluteFill>
  );
};
