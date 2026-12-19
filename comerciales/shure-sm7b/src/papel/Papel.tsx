import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, Img, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { Captions } from "../components/Captions";
import { SafeZones } from "../components/Atmosphere";
import { CommercialProps } from "../config/schema";
import tl from "../config/timeline-papel.json";
import { sec } from "../lib/time";
import { BRAND } from "../config/brand";
import "../lib/fonts";
import { Strip, TEXTURE } from "./kit";
import { CUTOUTS, PAPEL } from "./theme";
import { VO_P } from "./vo";
import { P01Ciudad } from "./scenes/P01Ciudad";
import { P02Voz } from "./scenes/P02Voz";
import { P03Detalle } from "./scenes/P03Detalle";
import { P04Creadores } from "./scenes/P04Creadores";
import { P05Hero } from "./scenes/P05Hero";
import { P06Amanecer } from "./scenes/P06Amanecer";

type SceneId = keyof typeof tl.scenes;
export const PAPEL_SCENES: { id: SceneId; name: string; C: React.FC<{ p: CommercialProps }> }[] = [
  { id: "silence", name: "01 La ciudad duerme", C: P01Ciudad },
  { id: "reveal", name: "02 Te escuchan", C: P02Voz },
  { id: "precision", name: "03 Cada detalle", C: P03Detalle },
  { id: "create", name: "04 La ciudad crea", C: P04Creadores },
  { id: "hero", name: "05 Shure SM7B", C: P05Hero },
  { id: "close", name: "06 Amanece", C: P06Amanecer },
];

/** Las texturas y recortes se usan como fondos e imágenes de filtros SVG: se cargan antes del primer cuadro. */
const usePreload = () => {
  const [h] = useState(() => delayRender("papel: texturas y recortes"));
  useEffect(() => {
    const srcs = [TEXTURE, ...Object.values(CUTOUTS), "product/sm7b-lateral.webp"].map((s) => staticFile(s));
    Promise.all(
      srcs.map((src) => {
        const img = new Image();
        img.src = src;
        return img.decode().catch(() => undefined);
      }),
    ).then(() => continueRender(h));
  }, [h]);
};

export const PapelSceneOnly: React.FC<CommercialProps & { scene: SceneId }> = ({ scene, ...p }) => {
  usePreload();
  const s = PAPEL_SCENES.find((x) => x.id === scene)!;
  return (
    <AbsoluteFill style={{ background: PAPEL.ink }}>
      <s.C p={p} />
      {p.version.showSafeZones ? <SafeZones /> : null}
    </AbsoluteFill>
  );
};

/**
 * Versión Papel: "Monterrey te escucha". Mismo guion y misma duración; locución nueva, música y efectos propios
 * (tools/audio/build_audio_papel.py), tiempos en src/config/timeline-papel.json.
 */
export const Papel: React.FC<CommercialProps> = (p) => {
  usePreload();
  const vo = p.version.withVoiceover;
  return (
    <AbsoluteFill style={{ background: PAPEL.ink }}>
      {PAPEL_SCENES.map(({ id, name, C }) => {
        const sc = tl.scenes[id];
        return (
          <Sequence key={id} name={name} from={sec(sc.from)} durationInFrames={sec(sc.to) - sec(sc.from)} premountFor={sec(1)}>
            <C p={p} />
          </Sequence>
        );
      })}
      {vo && p.version.showCaptions ? <Captions variant="papel" lines={VO_P} /> : null}
      {p.version.showSafeZones ? <SafeZones /> : null}
      {vo ? <Audio src={staticFile("audio/papel_vo.wav")} /> : <Audio src={staticFile("audio/papel_novo.wav")} />}
    </AbsoluteFill>
  );
};


/**
 * Portada para Reels (1080×1920; lo importante queda dentro del recorte 3:4 de la cuadrícula, y 240–1680):
 * el SM7B colgado frente a la luna, "SM7B", la idea del comercial y el logotipo de Interfaz en una etiqueta.
 */
export const PapelCover: React.FC<CommercialProps> = (p) => {
  usePreload();
  const logo = BRAND.logo.transparent;
  return (
    <AbsoluteFill style={{ background: PAPEL.ink }}>
      <P05Hero p={p} cover atTime={3.4} />
      <div style={{ position: "absolute", left: 0, width: 1080, top: 1400, display: "flex", justifyContent: "center" }}>
        <Strip rot={1.4} pad="22px 40px 18px" shadow={16}>
          <Img src={staticFile(logo.src)} style={{ width: 360, height: (360 * logo.h) / logo.w, display: "block" }} />
        </Strip>
      </div>
    </AbsoluteFill>
  );
};
