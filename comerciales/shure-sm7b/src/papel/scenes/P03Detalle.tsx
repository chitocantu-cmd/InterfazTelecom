import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import { wordTimes } from "../../lib/words";
import { Cam, camAt, clamp01, CutText, Cutout, Finish, Glow, HangTag, Layer, Paper, Ribbon, smooth, spline, step, TornSheet } from "../kit";
import { PAPEL, TYPE_P } from "../theme";
import { voP } from "../vo";
import { P2_EXIT_FOCUS } from "./P02Voz";

const R = PAPEL.room;
const T0 = 6;

/** el SM7B grande: el mismo punto de la foto con el que terminó la escena 2 queda al centro */
const S = 0.62;
const W = (ox: number, oy: number): [number, number] => [540 + (ox - P2_EXIT_FOCUS[0]) * S, 960 + (oy - P2_EXIT_FOCUS[1]) * S];

/** planos: frente (rejilla) → soporte → parte trasera; entre uno y otro, un barrido rápido de cámara */
const CAM_KEYS: { t: number; cam: Cam }[] = [
  { t: 0, cam: { x: 540, y: 960, z: 1.0 } },
  { t: 1.5, cam: { x: 650, y: 950, z: 1.03 } },
  { t: 1.72, cam: { x: W(1500, 1650)[0] - 60, y: W(1500, 1650)[1] + 40, z: 1.08 } },
  { t: 3.0, cam: { x: W(1500, 1650)[0] + 30, y: W(1500, 1650)[1] + 20, z: 1.11 } },
  { t: 3.22, cam: { x: 1790, y: 560, z: 1.04 } },
  { t: 4.5, cam: { x: 1870, y: 540, z: 1.0 } },
  { t: 5.0, cam: { x: 1910, y: 480, z: 0.82 } },
];

/** fondo desenfocado: el cuarto de la escena 2 visto muy de cerca (pared, ventana y lámpara como bokeh) */
const Bokeh: React.FC<{ t: number }> = ({ t }) => {
  const dots = Array.from({ length: 26 }).map((_, i) => {
    const warm = random(`bk${i}`) > 0.45;
    return {
      x: -200 + random(`bkx${i}`) * 3000,
      y: 200 + random(`bky${i}`) * 1500,
      r: 26 + random(`bkr${i}`) * 70,
      c: warm ? "255, 196, 110" : "140, 190, 255",
      o: 0.1 + random(`bko${i}`) * 0.16 + 0.03 * Math.sin(step(t) * 3 + i),
    };
  });
  return (
    <>
      <AbsoluteFill style={{ left: -1200, right: -2600, top: -800, bottom: -800, background: `linear-gradient(90deg, #13293A 0%, ${R.wall} 30%, ${R.wallLit} 55%, ${R.wall} 75%, #10222F 100%)` }} />
      {dots.map((d, i) => (
        <div key={i} style={{ position: "absolute", left: d.x - d.r, top: d.y - d.r, width: d.r * 2, height: d.r * 2, borderRadius: "50%", background: `rgba(${d.c},${d.o})`, boxShadow: `0 0 18px rgba(${d.c},${d.o * 0.6})` }} />
      ))}
    </>
  );
};

/** etiqueta de patrón cardioide: dibujo polar sencillo (r = 1 + cos θ), lóbulo hacia el frente del micrófono */
const Cardioid: React.FC = () => {
  const pts = Array.from({ length: 73 }).map((_, i) => {
    const th = (i / 72) * Math.PI * 2;
    const r = 34 * (1 + Math.cos(th));
    return `${(80 - r * Math.cos(th)).toFixed(1)},${(50 + r * Math.sin(th)).toFixed(1)}`;
  });
  return (
    <svg width={232} height={145} viewBox="0 0 160 100" style={{ marginTop: 4 }}>
      {[16, 32, 48].map((r) => (
        <circle key={r} cx={80} cy={50} r={r} fill="none" stroke="rgba(23,21,43,0.25)" strokeWidth={1.5} />
      ))}
      <line x1={8} y1={50} x2={152} y2={50} stroke="rgba(23,21,43,0.25)" strokeWidth={1.5} />
      <polygon points={pts.join(" ")} fill="rgba(229,9,20,0.18)" stroke={PAPEL.red} strokeWidth={3.5} strokeLinejoin="round" />
      <circle cx={80} cy={50} r={4} fill={PAPEL.ink} />
    </svg>
  );
};

const TagText: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ ...TYPE_P.label, fontSize: 27, fontWeight: 600, color: PAPEL.ink, lineHeight: 1.15, padding: "0 18px" }}>{children}</div>
);

/**
 * 03 — CADA PALABRA, CADA DETALLE, CADA HISTORIA (0:06–0:11). Recorrido de cerca por el SM7B real (foto oficial
 * recortada): rejilla, soporte y parte trasera. El listón de la voz entra por la rejilla y sale por detrás; los
 * rasgos cuelgan en etiquetas con hilo rojo. Una hoja de papel rasgado barre hacia la escena 4.
 */
export const P03Detalle: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const T = t + T0;
  const ts = step(t);
  const cam = camAt(CAM_KEYS, t);

  // el listón viene de la izquierda (la boca, fuera de cuadro), entra por la rejilla y sale por la parte trasera
  const ribbon = spline(
    [
      [-420, 1010],
      [-100, 990],
      [200, 985],
      W(400, 1900),
      W(1400, 1700),
      W(2500, 1400),
      W(2900, 1180),
      [W(2900, 1180)[0] + 160, W(2900, 1180)[1] - 160],
      [W(2900, 1180)[0] + 140, W(2900, 1180)[1] - 420],
      [W(2900, 1180)[0] - 60, W(2900, 1180)[1] - 620],
      [W(2900, 1180)[0] - 380, W(2900, 1180)[1] - 860],
    ],
    520,
  );
  const head = 0.32 + 0.68 * smooth(clamp01(ts / 4.4));
  const tail = 0.18 * smooth(clamp01((ts - 0.4) / 4.4));

  // frases grandes (las mismas de la locución) en el borde inferior del cuadro
  const lines = (["p3", "p4", "p5"] as const).map((id) => voP(id));
  const showFrom = [0, 1.6, 3.1];
  const showTo = [1.6, 3.1, 5.0];
  const rod = W(1500, 0);
  const cyl = W(1175, 0);

  // salida: hoja rasgada que sube desde abajo
  const wipe = smooth(clamp01((t - 4.55) / 0.45));
  const sheetTop = 2000 - wipe * 2100;

  return (
    <AbsoluteFill style={{ background: R.wall, overflow: "hidden" }}>
      <Layer cam={cam} k={0.35} blur={7}>
        <Bokeh t={t} />
      </Layer>
      <Layer cam={cam} k={1} lift={10}>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          <Ribbon path={ribbon} from={tail} to={head} width={86} twist={0.006} phase={ts * 1.6} />
        </svg>
      </Layer>
      <Layer cam={cam} k={1}>
        {/* extremo del brazo que tapa el corte superior de la foto */}
        <Paper>
          <rect x={rod[0] - 16} y={rod[1] - 900} width={32} height={880} fill={R.arm} />
          <rect x={cyl[0] - 90} y={rod[1] - 110} width={rod[0] - cyl[0] + 170} height={130} rx={26} fill={R.arm} />
          <rect x={cyl[0] - 66} y={rod[1] - 84} width={rod[0] - cyl[0] + 120} height={18} rx={9} fill="#3A3A44" />
        </Paper>
        <Cutout view="lateral" focus={P2_EXIT_FOCUS} at={[540, 960]} scale={S} shadow={40} />
        <Glow x={W(900, 1700)[0]} y={W(900, 1700)[1]} r={520} opacity={0.1} />
      </Layer>
      {/* etiquetas colgadas del techo, cerca de cada parte */}
      <Layer cam={cam} k={1}>
        <HangTag t={T} at={6.3} anchor={[W(560, 0)[0] + 40, -760]} len={1200} w={330} h={170} seed="tag1">
          <TagText>{p.copy.feature1}</TagText>
        </HangTag>
        <HangTag t={T} at={7.8} anchor={[W(1500, 0)[0] + 270, -700]} len={860} w={330} h={300} seed="tag2">
          <TagText>{p.copy.feature2}</TagText>
          <Cardioid />
        </HangTag>
        <HangTag t={T} at={9.3} anchor={[1700, -900]} len={1020} w={320} h={170} seed="tag3">
          <TagText>{p.copy.feature3}</TagText>
        </HangTag>
      </Layer>
      {/* frase de la locución, recortada en papel */}
      {lines.map((l, i) => {
        if (t < showFrom[i] || t >= showTo[i]) return null;
        const words = wordTimes(l, l.text);
        return (
          <div key={l.id} style={{ position: "absolute", left: 80, top: 1296, display: "flex", gap: 26 }}>
            {words.map((w, j) => (
              <CutText key={j} text={w.text} size={118} t={T} at={w.at - 0.04} seed={`${l.id}w${j}`} shadow={16} />
            ))}
          </div>
        );
      })}
      <Finish vignette={0.5} />
      <TornSheet top={sheetTop} bottom={4200} />
    </AbsoluteFill>
  );
};
