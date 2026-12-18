import React from "react";
import { Composition, Folder, Still } from "remotion";
import { Commercial, SCENES, SceneOnly } from "./Commercial";
import { Cover } from "./Cover";
import { commercialSchema, CommercialProps, defaultCommercialProps, noVoiceoverProps } from "./config/schema";
import { DURATION_FRAMES, FPS, sec, TL } from "./lib/time";

const W = 1080;
const H = 1920;

/** Componentes estables por escena (cada uno muestra sólo su escena, con su duración real). */
const SCENE_COMPONENTS = Object.fromEntries(
  SCENES.map(({ id }) => {
    const C: React.FC<CommercialProps> = (props) => <SceneOnly {...props} scene={id} />;
    return [id, C];
  }),
) as Record<(typeof SCENES)[number]["id"], React.FC<CommercialProps>>;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="Comercial">
        <Composition
          id="ComercialSM7B"
          component={Commercial}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={defaultCommercialProps}
        />
        <Composition
          id="ComercialSM7B-SinLocucion"
          component={Commercial}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={noVoiceoverProps}
        />
        <Still id="Portada" component={Cover} width={W} height={H} schema={commercialSchema} defaultProps={defaultCommercialProps} />
      </Folder>
      <Folder name="Escenas">
        {SCENES.map(({ id, name }, i) => {
          const sc = TL.scenes[id];
          return (
            <Composition
              key={id}
              id={`Escena0${i + 1}-${name.replace(/^\d+\s*/, "").replace(/\s+/g, "").normalize("NFD").replace(/[\u0300-\u036f]/g, "")}`}
              component={SCENE_COMPONENTS[id]}
              durationInFrames={sec(sc.to) - sec(sc.from)}
              fps={FPS}
              width={W}
              height={H}
              schema={commercialSchema}
              defaultProps={defaultCommercialProps}
            />
          );
        })}
      </Folder>
    </>
  );
};
