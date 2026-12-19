import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import { wordTimes } from "../../lib/words";
import { Antenna, Bldg, Cerro, Hills, Moon, row, Sky, Skyline, Stars, Tinaco, Tree, Wire } from "../city";
import { Cam, camAt, clamp01, CutText, Cutout, Finish, Glow, Layer, Paper, poly, rough, step } from "../kit";
import { Silhouette } from "../people";
import { PAPEL } from "../theme";
import { voP } from "../vo";

const N = PAPEL.night;

/** la ventana de la creadora (coordenadas del mundo, plano k = 1) */
export const WIN = { x: 600, y: 1262, w: 132, h: 160 };
const WIN_C: [number, number] = [WIN.x + WIN.w / 2, WIN.y + WIN.h / 2];

const FAR: Bldg[] = [
  ...row("far", -30, 180, 1000, 1080, 60, 110),
  { x: 186, w: 82, top: 770, kind: "torre" },
  ...row("far2", 274, 820, 960, 1090, 54, 120),
  { x: 826, w: 30, top: 880, kind: "faro" },
  ...row("far3", 862, 1120, 990, 1080, 60, 110),
];
const MID: Bldg[] = row("mid", -40, 1140, 1140, 1260, 90, 170);

/** El edificio de la creadora: fachada ciruela, ventanas con marco y repisa (unas con tele, otras con cortina). */
const FACADE = "#2E2550";
const FACADE_DARK = "#211B3F";
const HomeBuilding: React.FC<{ t: number; lit: number }> = ({ t, lit }) => {
  const X0 = 430;
  const X1 = 880;
  const TOP = 1196;
  const wins: React.ReactNode[] = [];
  for (let r = 0; r < 4; r++) {
    for (let c = 0; c < 3; c++) {
      const x = X0 + 30 + c * 140;
      const y = TOP + 66 + r * 190;
      if (x === WIN.x && y === WIN.y) continue;
      const kind = random(`hw${r}${c}`);
      const tv = kind > 0.78;
      const curtain = kind < 0.3;
      wins.push(
        <g key={`${r}${c}`}>
          <rect x={x} y={y} width={WIN.w} height={WIN.h} fill={tv ? "#243266" : "#17153A"} />
          {tv ? <rect x={x} y={y} width={WIN.w} height={WIN.h} fill={`rgba(120,170,255,${0.06 + 0.05 * (Math.floor(t * 6 + r) % 2)})`} /> : null}
          {curtain ? <rect x={x} y={y} width={WIN.w} height={WIN.h * 0.62} fill="#2A2350" /> : null}
          <rect x={x + WIN.w / 2 - 3} y={y} width={6} height={WIN.h} fill={FACADE_DARK} />
          <rect x={x} y={y + WIN.h * 0.42} width={WIN.w} height={5} fill={FACADE_DARK} />
          <rect x={x - 10} y={y + WIN.h} width={WIN.w + 20} height={10} fill="#1A1535" />
        </g>,
      );
    }
  }
  return (
    <>
      <Paper>
        <path d={poly(rough([[X0, 1920], [X0, TOP], [X1, TOP], [X1, 1920]], 1.2, "home"))} fill={FACADE} />
        {/* juntas de losa y bajante */}
        {[0, 1, 2, 3].map((r) => (
          <rect key={r} x={X0} y={TOP + 40 + r * 190} width={X1 - X0} height={4} fill={FACADE_DARK} />
        ))}
        <rect x={X1 - 22} y={TOP} width={7} height={1920 - TOP} fill={FACADE_DARK} />
        <rect x={X0 - 8} y={TOP - 14} width={X1 - X0 + 16} height={18} fill="#1A1535" />
        {wins}
        <Tinaco x={512} y={TOP - 14} s={1.15} />
        <Tinaco x={600} y={TOP - 14} s={1.0} />
        <Antenna x={820} y={TOP - 14} h={120} />
      </Paper>
      {/* la ventana encendida: luz cálida, cortina y la sombra de la creadora con su SM7B en el brazo */}
      <div style={{ position: "absolute", left: WIN.x, top: WIN.y, width: WIN.w, height: WIN.h, overflow: "hidden", opacity: lit }}>
        <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 40% 45%, #FFE2A0 0%, ${PAPEL.light.window} 45%, ${PAPEL.light.windowDeep} 100%)` }} />
        <svg width={WIN.w} height={WIN.h} style={{ position: "absolute", inset: 0 }}>
          <Silhouette x={-8} y={46} s={0.36} hair="bun" phones t={t} seed="w0" color="#3A1E1A" />
          {/* brazo articulado que baja del techo hasta el soporte del micrófono */}
          <path d="M70 -4 L104 20 L110 48" stroke="#3A1E1A" strokeWidth={3.4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        <Cutout view="lateral" focus={[300, 1880]} at={[80, 106]} scale={0.03} silhouette="brightness(0.15) sepia(1) saturate(2) hue-rotate(-20deg)" />
        <div style={{ position: "absolute", left: 0, top: 0, width: 18, height: WIN.h, background: "#E88A3A" }} />
        <div style={{ position: "absolute", right: 0, top: 0, width: 10, height: WIN.h, background: "#E88A3A" }} />
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <rect x={WIN.x - 4} y={WIN.y - 4} width={WIN.w + 8} height={WIN.h + 8} fill="none" stroke="#1A1535" strokeWidth={8} />
        <rect x={WIN.x - 10} y={WIN.y + WIN.h} width={WIN.w + 20} height={10} fill="#1A1535" />
      </svg>
    </>
  );
};

/**
 * 01 — LA CIUDAD DUERME (0:00–0:03). Monterrey de noche en capas de papel: luna, Cerro de la Silla, edificios
 * con tinacos. Una sola ventana encendida. La cámara se acerca a ella mientras se lee "Antes de que te vean…";
 * en el golpe de 0:03 entra por la ventana.
 */
export const P01Ciudad: React.FC<{ p: CommercialProps }> = () => {
  const t = useCurrentFrame() / FPS;
  const cam: Cam =
    t < 2.5
      ? camAt([{ t: 0, cam: { x: 540, y: 980, z: 1.02 } }, { t: 2.5, cam: { x: 612, y: 1270, z: 1.9 } }], t)
      : camAt([{ t: 2.5, cam: { x: 612, y: 1270, z: 1.9 } }, { t: 3.0, cam: { x: WIN_C[0], y: WIN_C[1], z: 9 } }], t, (u) => u * u * u);
  const line = voP("p1");
  const words = wordTimes(line, "Antes de que te vean…");
  // la lámpara se enciende con un parpadeo
  const lit = t >= 0.42 ? 1 : t >= 0.3 ? Math.floor(t * 24) % 2 : 0;

  return (
    <AbsoluteFill style={{ background: N.skyTop, overflow: "hidden" }}>
      <Layer cam={cam} k={0}>
        <Sky top={N.skyTop} mid={N.skyMid} low={N.skyLow} split={45} />
      </Layer>
      <Layer cam={cam} k={0.05}>
        <Stars t={t} y0={60} y1={980} />
      </Layer>
      <Layer cam={cam} k={0.08} lift={14}>
        <Moon x={560} y={668} r={82} />
        <Glow x={560} y={668} r={300} color="244, 234, 213" opacity={0.16} />
      </Layer>
      {/* "Antes de que te vean…" recortado en el cielo */}
      <Layer cam={cam} k={0.1}>
        <div style={{ position: "absolute", left: 80, top: 330, width: 900 }}>
          <div style={{ display: "flex", gap: 26, flexWrap: "wrap", rowGap: 4, width: 760 }}>
            {words.map((w, i) => {
              // antes de entrar por la ventana, las palabras se desprenden y salen volando (por pasos)
              const out = clamp01((step(t) - (2.5 + i * 0.04)) / 0.25);
              const dir = random(`p1o${i}`) - 0.5;
              return (
                <div key={i} style={{ transform: `translate(${dir * 160 * out}px, ${-420 * out * out}px) rotate(${dir * 50 * out}deg)` }}>
                  <CutText text={w.text} size={124} t={t} at={w.at - 0.05} seed={`p1w${i}`} shadow={14} />
                </div>
              );
            })}
          </div>
        </div>
      </Layer>
      <Layer cam={cam} k={0.2} lift={16} blur={0.6}>
        <Cerro color={N.cerro} back={N.cerroBack} />
      </Layer>
      <Layer cam={cam} k={0.34} lift={14} blur={0.4}>
        <Hills y={1066} color={N.hills} seed="h1" />
      </Layer>
      <Layer cam={cam} k={0.52} lift={12}>
        <Skyline bldgs={FAR} base={1920} color={N.far} dark="#27316A" seed="far" lit={0.12} ww={8} wh={11} gx={8} gy={12} />
      </Layer>
      <Layer cam={cam} k={0.76} lift={16}>
        <Skyline bldgs={MID} base={1920} color={N.mid} dark="#232C63" seed="mid" lit={0.06} ww={14} wh={18} gx={14} gy={20} />
      </Layer>
      <Layer cam={cam} k={1} lift={22}>
        <Glow x={WIN_C[0]} y={WIN_C[1]} r={260} opacity={0.5 * lit} />
        <HomeBuilding t={t} lit={lit} />
      </Layer>
      <Layer cam={cam} k={1.18} lift={20} blur={0.8}>
        <Paper>
          <Tree x={250} y={1930} s={1.35} seed="tr1" />
          <Tree x={1000} y={1960} s={1.15} seed="tr2" color="#0C142D" />
        </Paper>
      </Layer>
      <Layer cam={cam} k={1.35} lift={20} blur={1.6}>
        <Paper>
          <Wire t={t} a={[-60, 1560]} b={[1140, 1450]} sag={80} birds={[0.18, 0.24, 0.71]} />
          <path d={poly(rough([[-60, 1920], [-60, 1800], [380, 1790], [400, 1740], [470, 1740], [480, 1786], [1140, 1776], [1140, 1920]], 1.5, "fg"))} fill={N.fore} />
        </Paper>
      </Layer>
      <Finish vignette={0.55} />
    </AbsoluteFill>
  );
};
