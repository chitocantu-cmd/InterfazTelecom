import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import { wordTimes } from "../../lib/words";
import { Bldg, Cerro, Moon, row, Skyline, Stars } from "../city";
import { Cam, camAt, clamp01, CutText, Cutout, Finish, Glow, Layer, Paper, poly, Ribbon, rough, smooth, spline, step } from "../kit";
import { Creator } from "../people";
import { PAPEL } from "../theme";
import { voP } from "../vo";

const R = PAPEL.room;
const N = PAPEL.night;
const T0 = 3; // inicio de la escena en la línea de tiempo general

/* ------------------------------------------------------------------ geometría del plano (pantalla) */

/** boca de la creadora */
export const MOUTH_P2: [number, number] = [330, 1062];
/** el SM7B: frente de la pantalla antiviento (px de la foto original) colocado frente a la boca */
const MIC_FOCUS: [number, number] = [230, 1850];
const MIC_AT: [number, number] = [400, 1048];
const MIC_S = 0.2;
const onMic = (ox: number, oy: number): [number, number] => [MIC_AT[0] + (ox - MIC_FOCUS[0]) * MIC_S, MIC_AT[1] + (oy - MIC_FOCUS[1]) * MIC_S];
/** punto de la foto al que entra la cámara al final (y donde arranca la escena 3) */
export const P2_EXIT_FOCUS: [number, number] = [500, 1880];
const EXIT = onMic(P2_EXIT_FOCUS[0], P2_EXIT_FOCUS[1]);

const WINDOW = { x: 60, y: 430, w: 380, h: 430 };

/** la ventana del cuarto: el mismo Monterrey de la escena 1, pequeño, con un listón que se va a la ciudad */
const WindowView: React.FC<{ t: number; ribbon: number }> = ({ t, ribbon }) => {
  const S = 0.42;
  const far: Bldg[] = [...row("wv", -30, 1110, 990, 1090, 60, 110), { x: 600, w: 36, top: 900, kind: "faro" }];
  const fly = spline(
    [
      [420, 980],
      [560, 900],
      [700, 960],
      [860, 900],
      [1000, 820],
    ],
    80,
  );
  return (
    <div style={{ position: "absolute", left: WINDOW.x, top: WINDOW.y, width: WINDOW.w, height: WINDOW.h, overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, ${N.skyTop} 0%, ${N.skyMid} 55%, ${N.skyLow} 100%)` }} />
      <div style={{ position: "absolute", left: 190 - 540 * S, top: 250 - 1000 * S, width: 1080, height: 1920, transformOrigin: "0 0", transform: `scale(${S})` }}>
        <Stars t={t} y0={300} y1={820} count={40} seed="wvs" />
        <Moon x={560} y={668} r={82} />
        <Cerro color={N.cerro} back={N.cerroBack} />
        <Skyline bldgs={far} base={1920} color={N.far} dark="#27316A" seed="wv" lit={0.14} ww={10} wh={13} gx={10} gy={14} />
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <Ribbon path={fly} from={Math.max(0, ribbon - 0.45)} to={ribbon} width={22} twist={0.03} />
        </svg>
      </div>
    </div>
  );
};

/** cuarto: pared, ventana con cortina, paneles acústicos y la luz de la lámpara */
const Room: React.FC<{ t: number; flyOut: number }> = ({ t, flyOut }) => (
  <>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 55% at 78% 62%, ${R.wallLit} 0%, ${R.wall} 60%, #142A39 100%)` }} />
    <Paper>
      {/* zoclo y juntas de la pared */}
      <rect x={0} y={1400} width={1080} height={40} fill={R.trim} />
      {/* paneles acústicos (cuadros con cuñas) */}
      {[0, 1].map((r) =>
        [0, 1].map((c) => {
          const x = 726 + c * 150;
          const y = 1010 + r * 150;
          return (
            <g key={`${r}${c}`}>
              <rect x={x} y={y} width={138} height={138} fill="#173040" />
              {[0, 1, 2, 3, 4].map((i) => (
                <rect key={i} x={c + r === 1 ? x + 8 + i * 26 : x} y={c + r === 1 ? y : y + 8 + i * 26} width={c + r === 1 ? 14 : 138} height={c + r === 1 ? 138 : 14} fill="#12283A" />
              ))}
            </g>
          );
        }),
      )}
    </Paper>
    <WindowView t={t} ribbon={flyOut} />
    <Paper>
      {/* marco, cruz y repisa de la ventana */}
      <rect x={WINDOW.x - 14} y={WINDOW.y - 14} width={WINDOW.w + 28} height={WINDOW.h + 28} fill="none" stroke={R.trim} strokeWidth={28} />
      <rect x={WINDOW.x + WINDOW.w / 2 - 6} y={WINDOW.y} width={12} height={WINDOW.h} fill={R.trim} />
      <rect x={WINDOW.x} y={WINDOW.y + WINDOW.h * 0.5 - 6} width={WINDOW.w} height={12} fill={R.trim} />
      <rect x={WINDOW.x - 34} y={WINDOW.y + WINDOW.h + 10} width={WINDOW.w + 68} height={22} fill="#122634" />
      {/* cortina recogida */}
      <path
        d={poly(rough([[WINDOW.x + WINDOW.w + 2, WINDOW.y - 30], [WINDOW.x + WINDOW.w + 74, WINDOW.y - 30], [WINDOW.x + WINDOW.w + 60, WINDOW.y + 220], [WINDOW.x + WINDOW.w + 84, WINDOW.y + WINDOW.h + 40], [WINDOW.x + WINDOW.w + 10, WINDOW.y + WINDOW.h + 40], [WINDOW.x + WINDOW.w + 26, WINDOW.y + 230]], 1.4, "cort"))}
        fill="#8E4E5E"
      />
      <path d={`M${WINDOW.x + WINDOW.w + 22} ${WINDOW.y + 226} L${WINDOW.x + WINDOW.w + 66} ${WINDOW.y + 216}`} stroke="#6E3646" strokeWidth={8} strokeLinecap="round" />
    </Paper>
  </>
);

/** brazo articulado (accesorio genérico, no parte del producto): baja de la derecha y tapa el corte superior de la foto */
const BoomArm: React.FC = () => {
  const rod = onMic(1500, 0);
  const cyl = onMic(1175, 0);
  const bx0 = cyl[0] - 34;
  const bx1 = rod[0] + 26;
  const by = rod[1] - 40;
  const elbow: [number, number] = [760, 500];
  return (
    <Paper>
      <path d={`M${rod[0]} ${by + 6} L${elbow[0]} ${elbow[1]} L1130 430`} stroke={R.arm} strokeWidth={16} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <path d={`M${rod[0] - 18} ${by + 10} L${elbow[0] - 16} ${elbow[1] + 16} L1130 452`} stroke={R.arm} strokeWidth={6} fill="none" strokeLinejoin="round" />
      {/* resortes */}
      {Array.from({ length: 9 }).map((_, i) => {
        const u = 0.25 + i * 0.05;
        const x = elbow[0] + (1130 - elbow[0]) * u;
        const y = elbow[1] + (430 - elbow[1]) * u;
        return <rect key={i} x={x - 3} y={y - 2} width={6} height={30} rx={3} fill="#3A3A44" transform={`rotate(-11 ${x} ${y})`} />;
      })}
      <circle cx={elbow[0]} cy={elbow[1]} r={15} fill="#33333C" />
      <rect x={bx0} y={by} width={bx1 - bx0} height={50} rx={12} fill={R.arm} />
      <rect x={bx0 + 10} y={by + 10} width={bx1 - bx0 - 20} height={8} rx={4} fill="#3A3A44" />
    </Paper>
  );
};

/** escritorio con la lámpara y una taza */
const Desk: React.FC = () => (
  <Paper>
    <path d={poly(rough([[-20, 1440], [1100, 1440], [1100, 1480], [-20, 1480]], 1, "dk"))} fill={R.deskTop} />
    <path d={poly(rough([[-20, 1478], [1100, 1478], [1100, 1940], [-20, 1940]], 1, "df"))} fill={R.desk} />
    <rect x={-20} y={1478} width={1120} height={10} fill="#5A3A26" />
    {/* taza */}
    <path d="M610 1444 L618 1372 L688 1372 L696 1444 Z" fill={PAPEL.cream} />
    <path d="M694 1388 C 724 1388 728 1428 694 1430" stroke={PAPEL.cream} strokeWidth={10} fill="none" />
    <rect x={616} y={1390} width={76} height={14} fill={PAPEL.red} />
    {/* lámpara de escritorio */}
    <ellipse cx={940} cy={1440} rx={70} ry={12} fill="#2A2A32" />
    <path d="M940 1436 L912 1260 L842 1196" stroke="#2A2A32" strokeWidth={12} fill="none" strokeLinejoin="round" strokeLinecap="round" />
    <circle cx={912} cy={1260} r={10} fill="#3A3A44" />
    <path d="M864 1162 L900 1196 L838 1268 L770 1232 Z" fill={R.lampShade} />
    <ellipse cx={806} cy={1254} rx={40} ry={14} fill="#FFF2CC" transform="rotate(28 806 1254)" />
  </Paper>
);

/**
 * 02 — TE ESCUCHAN (0:03–0:06). Adentro de la ventana: la creadora habla y su voz sale como un listón de papel
 * rojo que entra por la rejilla del SM7B, sale por detrás, cruza el cuarto y se va por la ventana a la ciudad.
 * Al final la cámara entra a la pantalla antiviento (encadena con el recorrido de la escena 3).
 */
export const P02Voz: React.FC<{ p: CommercialProps }> = () => {
  const t = useCurrentFrame() / FPS;
  const T = t + T0;
  const line = voP("p2");
  const talking = T >= line.start - 0.02 && T <= line.end + 0.02;
  const words = wordTimes(line, "Te escuchan.");
  const cam: Cam =
    t < 2.35
      ? camAt([{ t: 0, cam: { x: 560, y: 1000, z: 1.0 } }, { t: 2.35, cam: { x: 540, y: 1010, z: 1.06 } }], t)
      : camAt([{ t: 2.35, cam: { x: 540, y: 1010, z: 1.06 } }, { t: 3.0, cam: { x: EXIT[0], y: EXIT[1], z: 3.1 } }], t, (u) => u * u * u);

  // el listón: avanza con la voz y luego su cola lo sigue hasta perderse en la ventana
  const ribbonPath = spline(
    [
      [MOUTH_P2[0] + 8, MOUTH_P2[1] + 2],
      [372, 1058],
      [410, 1050],
      [560, 1004],
      [720, 960],
      [880, 924],
      [960, 900],
      [1010, 840],
      [1000, 760],
      [930, 690],
      [800, 620],
      [640, 590],
      [480, 572],
      [360, 590],
      [260, 640],
      [200, 690],
    ],
    420,
  );
  const ts = step(t);
  const head = smooth(clamp01((ts - 0.22) / 1.75));
  const tail = smooth(clamp01((ts - 1.25) / 1.3)) * 0.995;
  const flyOut = clamp01((ts - 1.85) / 1.0);

  return (
    <AbsoluteFill style={{ background: R.wall, overflow: "hidden" }}>
      <Layer cam={cam} k={0.9}>
        <Room t={t} flyOut={flyOut} />
        <Glow x={820} y={1230} r={420} opacity={0.32} />
      </Layer>
      <Layer cam={cam} k={0.7}>
        <div style={{ position: "absolute", left: 80, top: 236, display: "flex", gap: 30 }}>
          {words.map((w, i) => (
            <CutText key={i} text={w.text} size={142} t={T} at={w.at - 0.04} seed={`p2w${i}`} shadow={16} />
          ))}
        </div>
      </Layer>
      <Layer cam={cam} k={1}>
        <Creator t={t} talk={talking ? 1 : 0} lean={talking ? 2.5 : 1} x={MOUTH_P2[0]} y={MOUTH_P2[1]} scale={1.25} />
      </Layer>
      <Layer cam={cam} k={1} lift={8}>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          <Ribbon path={ribbonPath} from={tail} to={head} width={44} twist={0.011} phase={ts * 2} />
        </svg>
      </Layer>
      <Layer cam={cam} k={1}>
        <BoomArm />
        <Cutout view="lateral" focus={MIC_FOCUS} at={MIC_AT} scale={MIC_S} shadow={22} />
      </Layer>
      <Layer cam={cam} k={1.06} lift={18}>
        <Desk />
      </Layer>
      <Finish vignette={0.5} />
    </AbsoluteFill>
  );
};
