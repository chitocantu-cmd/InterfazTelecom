import React from "react";
import { Composition, Folder, Still } from "remotion";
import { Commercial, SCENES, SceneOnly } from "./Commercial";
import { Cover } from "./Cover";
import { commercialSchema, CommercialProps, defaultCommercialProps, noVoiceoverProps } from "./config/schema";
import { DURATION_FRAMES, FPS, sec, TL } from "./lib/time";
import { Cartoon, CartoonCover, CartoonSceneOnly, TOON_SCENES } from "./toon/Cartoon";
import { Papel, PapelCover, PapelSceneOnly, PAPEL_SCENES } from "./papel/Papel";
import TLP from "./config/timeline-papel.json";

const W = 1080;
const H = 1920;

/** Componentes estables por escena (cada uno muestra sólo su escena, con su duración real). */
const SCENE_COMPONENTS = Object.fromEntries(
  SCENES.map(({ id }) => {
    const C: React.FC<CommercialProps> = (props) => <SceneOnly {...props} scene={id} />;
    return [id, C];
  }),
) as Record<(typeof SCENES)[number]["id"], React.FC<CommercialProps>>;

const TOON_SCENE_COMPONENTS = Object.fromEntries(
  TOON_SCENES.map(({ id }) => {
    const C: React.FC<CommercialProps> = (props) => <CartoonSceneOnly {...props} scene={id} />;
    return [id, C];
  }),
) as Record<(typeof TOON_SCENES)[number]["id"], React.FC<CommercialProps>>;

const PAPEL_SCENE_COMPONENTS = Object.fromEntries(
  PAPEL_SCENES.map(({ id }) => {
    const C: React.FC<CommercialProps> = (props) => <PapelSceneOnly {...props} scene={id} />;
    return [id, C];
  }),
) as Record<(typeof PAPEL_SCENES)[number]["id"], React.FC<CommercialProps>>;

const sceneSlug = (name: string) =>
  name
    .replace(/^\d+\s*/, "")
    .replace(/\s+/g, "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");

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
              id={`Escena0${i + 1}-${sceneSlug(name)}`}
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
      <Folder name="Cartoon">
        <Composition
          id="ComercialSM7B-Cartoon"
          component={Cartoon}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={defaultCommercialProps}
        />
        <Composition
          id="ComercialSM7B-Cartoon-SinLocucion"
          component={Cartoon}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={noVoiceoverProps}
        />
        <Still id="Portada-Cartoon" component={CartoonCover} width={W} height={H} schema={commercialSchema} defaultProps={defaultCommercialProps} />
        <Folder name="Cartoon-Escenas">
          {TOON_SCENES.map(({ id, name }, i) => {
            const sc = TL.scenes[id];
            return (
              <Composition
                key={id}
                id={`Cartoon0${i + 1}-${sceneSlug(name)}`}
                component={TOON_SCENE_COMPONENTS[id]}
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
      </Folder>
      <Folder name="Papel">
        <Composition
          id="ComercialSM7B-Papel"
          component={Papel}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={defaultCommercialProps}
        />
        <Composition
          id="ComercialSM7B-Papel-SinLocucion"
          component={Papel}
          durationInFrames={DURATION_FRAMES}
          fps={FPS}
          width={W}
          height={H}
          schema={commercialSchema}
          defaultProps={noVoiceoverProps}
        />
        <Still id="Portada-Papel" component={PapelCover} width={W} height={H} schema={commercialSchema} defaultProps={defaultCommercialProps} />
        <Folder name="Papel-Escenas">
          {PAPEL_SCENES.map(({ id, name }, i) => {
            const sc = TLP.scenes[id];
            return (
              <Composition
                key={id}
                id={`Papel0${i + 1}-${sceneSlug(name)}`}
                component={PAPEL_SCENE_COMPONENTS[id]}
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
      </Folder>
    </>
  );
};
