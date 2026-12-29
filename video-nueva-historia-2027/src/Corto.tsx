import React from "react";
import { AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CierreAnimado, FraseViva } from "./Textos";
import { COLOR } from "./estilo";
import { recorteEstrella } from "./Estrella";
import { TOMAS } from "./tiempos";

const lim = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const crece = Easing.bezier(0.55, 0.02, 0.35, 1);

/** Una toma 3D ya revelada (public/tomas/tN.mp4). */
const Toma: React.FC<{ n: number; children?: React.ReactNode; estilo?: React.CSSProperties }> = ({ n, estilo, children }) => {
  const { fps } = useVideoConfig();
  const t = TOMAS[n - 1];
  return (
    <Sequence from={Math.round(t.en * fps)} durationInFrames={Math.round(t.dur * fps)} name={`Toma ${n}`}>
      <AbsoluteFill style={estilo}>
        <OffthreadVideo src={staticFile(`tomas/t${n}.mp4`)} muted style={{ width: 1080, height: 1920 }} />
        {children}
      </AbsoluteFill>
    </Sequence>
  );
};

/** Apertura de papel recortado: una figura que crece y deja ver la siguiente escena. */
const Apertura: React.FC<{ n: number; en: number; dur: number; forma: (u: number, borde: number) => string }> = ({ n, en, dur, forma }) => {
  const { fps } = useVideoConfig();
  const s = useCurrentFrame() / fps;
  if (s < en) return null;
  const u = interpolate(s, [en, en + dur], [0, 1], { ...lim, easing: crece });
  const abierta = s >= en + dur;
  return (
    <>
      {!abierta && <AbsoluteFill style={{ backgroundColor: COLOR.crema, clipPath: forma(u, 1) }} />}
      <Toma n={n} estilo={abierta ? undefined : { clipPath: forma(u, 0) }} />
    </>
  );
};

const estrella = (x: number, y: number) => (u: number, b: number) => recorteEstrella(x + (540 - x) * u, y + (960 - y) * u, 34 + 3500 * u ** 2.1 + b * (10 + 60 * u), 40 * u);
const circulo = (x: number, y: number, r0: number) => (u: number, b: number) => `circle(${(r0 + 2150 * u ** 1.7 + b * (12 + 34 * u)).toFixed(1)}px at ${(x + (540 - x) * u).toFixed(1)}px ${(y + (960 - y) * u).toFixed(1)}px)`;
const ventana = (x: number, y: number, w: number, h: number) => (u: number, b: number) => {
  const k = u ** 1.8;
  const m = b * (8 + 26 * u);
  const l = (x - w / 2) * (1 - k) - m, r = (1080 - x - w / 2) * (1 - k) - m, t = (y - h / 2) * (1 - k) - m, d = (1920 - y - h / 2) * (1 - k) - m;
  return `inset(${t.toFixed(1)}px ${r.toFixed(1)}px ${d.toFixed(1)}px ${l.toFixed(1)}px round ${(6 + 22 * (1 - u)).toFixed(1)}px)`;
};

const Disuelve: React.FC<{ n: number; dur: number }> = ({ n, dur }) => {
  const { fps } = useVideoConfig();
  const s = useCurrentFrame() / fps;
  const en = TOMAS[n - 1].en;
  return <Toma n={n} estilo={{ opacity: interpolate(s, [en, en + dur], [0, 1], { ...lim, easing: Easing.inOut(Easing.sin) }) }} />;
};

export const Corto: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: COLOR.noche }}>
    <Toma n={1} />
    <Apertura n={2} en={4.8} dur={0.4} forma={estrella(420, 1312)} />
    <Apertura n={3} en={6.8} dur={0.3} forma={circulo(672, 540, 120)} />
    <Disuelve n={4} dur={0.05} />
    <Disuelve n={5} dur={0.25} />
    <Disuelve n={6} dur={0.12} />
    <Apertura n={7} en={14.92} dur={0.34} forma={ventana(640, 1540, 74, 66)} />
    <Disuelve n={8} dur={0.17} />
    <Disuelve n={9} dur={0.35} />
    <FraseViva en={0.95} sale={4.55} top={112} lineas={["Cada año comienza", "con una oportunidad"]} />
    <FraseViva en={9.5} sale={12.0} top={92} lineas={["Y se construye", "con grandes personas"]} />
    <FraseViva en={18.75} sale={23.35} top={118} size={75} lineas={["Que nunca nos falten motivos", "para seguir adelante"]} sombra="rgba(4,8,30,.6)" />
    <CierreAnimado en={24.0} />
    <Audio src={staticFile("audio/mezcla.wav")} />
  </AbsoluteFill>
);
