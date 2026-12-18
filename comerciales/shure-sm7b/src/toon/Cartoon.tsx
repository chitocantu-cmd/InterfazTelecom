import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { Captions } from "../components/Captions";
import { SafeZones } from "../components/Atmosphere";
import { BRAND } from "../config/brand";
import { CommercialProps } from "../config/schema";
import { sec, TL } from "../lib/time";
import "../lib/fonts";
import { CaptionBox, Halftone, Lettering, Sunburst, ToonPlate, Twinkle } from "./kit";
import { LETTER, TOON } from "./theme";
import { T01Silence } from "./scenes/T01Silence";
import { T02Reveal } from "./scenes/T02Reveal";
import { T03Precision } from "./scenes/T03Precision";
import { T04Create } from "./scenes/T04Create";
import { T05Hero } from "./scenes/T05Hero";
import { T06Close } from "./scenes/T06Close";

type SceneId = keyof typeof TL.scenes;
export const TOON_SCENES: { id: SceneId; name: string; C: React.FC<{ p: CommercialProps }> }[] = [
  { id: "silence", name: "01 Silencio", C: T01Silence },
  { id: "reveal", name: "02 Revelación", C: T02Reveal },
  { id: "precision", name: "03 Precisión", C: T03Precision },
  { id: "create", name: "04 Hecho para crear", C: T04Create },
  { id: "hero", name: "05 Hero", C: T05Hero },
  { id: "close", name: "06 Cierre", C: T06Close },
];

/** Una escena cartoon suelta, para revisar en Studio. */
export const CartoonSceneOnly: React.FC<CommercialProps & { scene: SceneId }> = ({ scene, ...p }) => {
  const s = TOON_SCENES.find((x) => x.id === scene)!;
  return (
    <AbsoluteFill style={{ background: TOON.paper }}>
      <s.C p={p} />
      {p.version.showSafeZones ? <SafeZones /> : null}
    </AbsoluteFill>
  );
};

/**
 * Versión Cartoon del comercial: mismo guion, misma locución y mismos tiempos (timeline.json) que la
 * cinematográfica, con música y efectos propios (tools/audio/build_audio_cartoon.py).
 */
export const Cartoon: React.FC<CommercialProps> = (p) => {
  const vo = p.version.withVoiceover;
  return (
    <AbsoluteFill style={{ background: TOON.paper }}>
      {TOON_SCENES.map(({ id, name, C }) => {
        const sc = TL.scenes[id];
        return (
          <Sequence key={id} name={name} from={sec(sc.from)} durationInFrames={sec(sc.to) - sec(sc.from)} premountFor={sec(1)}>
            <C p={p} />
          </Sequence>
        );
      })}
      {vo && p.version.showCaptions ? <Captions variant="toon" /> : null}
      {p.version.showSafeZones ? <SafeZones /> : null}
      <Audio src={staticFile(vo ? "audio/cartoon_vo.wav" : "audio/cartoon_novo.wav")} />
    </AbsoluteFill>
  );
};

/**
 * Portada cartoon para Reels (1080×1920). Lo importante queda dentro del recorte 3:4 del perfil
 * (y 240–1680). El micrófono cuelga desde arriba, como en el comercial: el corte de la foto queda fuera.
 */
export const CartoonCover: React.FC<CommercialProps> = (p) => {
  const logo = BRAND.logo.transparent;
  const logoW = 300;
  return (
    <AbsoluteFill style={{ background: p.accent, overflow: "hidden" }}>
      <Sunburst a={p.accent} b={TOON.redDeep} rot={-6} cy={30} rays={26} style={{ inset: -60 }} />
      <Halftone color={TOON.ink} cell={24} dot={3.4} opacity={0.16} fade="radial-gradient(circle at 50% 30%, transparent 30%, black 85%)" />

      <div style={{ position: "absolute", left: 0, width: 1080, top: 640, display: "flex", justifyContent: "center", transform: "rotate(-4deg)" }}>
        <Lettering size={380} strokeW={14} shadow={{ dx: 26, dy: 26, color: TOON.ink, depth: 7 }}>
          {p.copy.heroWord}
        </Lettering>
      </div>
      <ToonPlate shot={{ plate: "lateral", focus: [1500, 1450], at: [540, 470], scale: 0.36 }} sticker shadow={{ dx: 20, dy: 20, color: TOON.ink }} swing={-1.5} />

      <div style={{ position: "absolute", left: 80, top: 1080, transform: "rotate(-2deg)", transformOrigin: "0% 50%" }}>
        <CaptionBox bg={TOON.ink} shadow={TOON.paper} pad="12px 24px 6px">
          <Lettering size={76} fill={TOON.paper} stroke={TOON.ink} strokeW={0}>
            {p.copy.opening.replace(/\.+$/, "")}…
          </Lettering>
        </CaptionBox>
      </div>
      <div style={{ position: "absolute", left: 70, top: 1196, transform: "rotate(-2deg)", transformOrigin: "0% 50%" }}>
        <Lettering size={178} strokeW={12} shadow={{ dx: 14, dy: 14, color: TOON.ink, depth: 4 }}>
          {p.copy.reveal}
        </Lettering>
      </div>

      <div style={{ position: "absolute", left: 80, top: 1440 }}>
        <CaptionBox shadow={TOON.ink} pad="14px 26px" style={{ width: 920, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div>
            <div style={{ ...LETTER.comic, fontSize: 58, color: TOON.ink }}>
              {p.copy.productBrand} {p.copy.productModel}
            </div>
            {p.price.show ? (
              <div style={{ ...LETTER.info, fontSize: 34, fontWeight: 900, color: p.accent }}>
                {p.price.amount} {p.price.currency}
              </div>
            ) : null}
          </div>
          <Img src={staticFile(logo.src)} style={{ width: logoW, height: (logoW * logo.h) / logo.w }} />
        </CaptionBox>
      </div>
      <Twinkle size={70} style={{ position: "absolute", left: 870, top: 250, transform: "rotate(12deg)" }} />
      <Twinkle size={46} style={{ position: "absolute", left: 150, top: 330 }} />
      {p.version.showSafeZones ? <SafeZones /> : null}
    </AbsoluteFill>
  );
};
