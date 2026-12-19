import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import tl from "../../config/timeline-papel.json";
import { Bldg, Cerro, Moon, row, Sky, Skyline, Stars } from "../city";
import { camAt, clamp01, CutText, Cutout, Finish, Glow, HangTag, jit, Layer, Paper, popS, Ribbon, sentence, smooth, spline, step, Strip } from "../kit";
import { PAPEL, TYPE_P } from "../theme";

const N = PAPEL.night;
const T0 = 17;

/** el SM7B de tres cuartos: punto de amarre (parte superior del soporte) y frente de la pantalla antiviento */
const S = 0.31;
const TIE: [number, number] = [1533, 0];
const FRONT: [number, number] = [2700, 1840];

/** moño de papel rojo que amarra el soporte al hilo (y tapa el corte superior de la foto) */
const Bow: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <Paper>
    <path d={`M${x} ${y} C ${x - 70} ${y - 50} ${x - 86} ${y + 30} ${x - 6} ${y + 10} Z`} fill={PAPEL.red} />
    <path d={`M${x} ${y} C ${x + 70} ${y - 50} ${x + 86} ${y + 30} ${x + 6} ${y + 10} Z`} fill={PAPEL.red} />
    <path d={`M${x - 4} ${y + 8} L ${x - 30} ${y + 64} L ${x - 14} ${y + 60} L ${x - 2} ${y + 74} Z`} fill={PAPEL.redBack} />
    <path d={`M${x + 4} ${y + 8} L ${x + 26} ${y + 66} L ${x + 12} ${y + 60} L ${x + 2} ${y + 76} Z`} fill={PAPEL.redBack} />
    <rect x={x - 16} y={y - 12} width={32} height={30} rx={8} fill={PAPEL.red} />
  </Paper>
);

/**
 * 05 — SHURE SM7B (0:17–0:21). El SM7B (foto oficial de tres cuartos) baja colgado de un hilo rojo frente a la luna;
 * los listones de las voces de la ciudad suben y entran por su pantalla antiviento. "SM7B" en letras recortadas,
 * el lema en una tira de papel y la etiqueta de precio (sólo si sigue publicado).
 */
export const P05Hero: React.FC<{ p: CommercialProps; cover?: boolean; atTime?: number }> = ({ p, cover, atTime }) => {
  const frame = useCurrentFrame();
  const t = atTime ?? frame / FPS; // la portada fija un instante de la escena
  const T = t + T0;
  const ts = step(t);
  const cam = camAt([{ t: 0, cam: { x: 540, y: 960, z: 1.0 } }, { t: 4, cam: { x: 540, y: 930, z: 1.06 } }], t, (u) => u);

  // caída en el golpe de 0:17 y balanceo en el plano (nunca gira en 3D)
  const drop = popS(t, 0.0, { damping: 9, stiffness: 120, mass: 0.8 });
  const hangY = -230 + drop * 700; // el amarre queda bajo las letras: el hilo cruza "SM7B" sin taparlo // posición del amarre en pantalla
  const swing = 5 * Math.exp(-ts * 0.9) * Math.sin(ts * 3.4) + 0.8 * Math.sin(ts * 1.3) + jit("hero", t, 0.15);
  const at: [number, number] = [540, hangY];
  const rot = (u: [number, number]) => {
    const dx = (u[0] - TIE[0]) * S;
    const dy = (u[1] - TIE[1]) * S;
    const a = (swing * Math.PI) / 180;
    return [at[0] + dx * Math.cos(a) - dy * Math.sin(a), at[1] + dx * Math.sin(a) + dy * Math.cos(a)] as [number, number];
  };
  const front = rot(FRONT);

  // los listones suben desde la ciudad y entran a la rejilla
  const rb = [
    spline([[120, 2000], [60, 1620], [260, 1360], [520, 1260], [front[0] - 120, front[1] + 80], [front[0] - 20, front[1] + 10]], 200),
    spline([[540, 2000], [620, 1700], [500, 1480], [700, 1340], [front[0] - 60, front[1] + 60], [front[0] - 10, front[1] + 6]], 200),
    spline([[1000, 2000], [1080, 1640], [980, 1400], [900, 1240], [front[0] + 10, front[1] + 70], [front[0] - 4, front[1] + 4]], 200),
  ];
  const grow = smooth(clamp01((ts - 0.15) / 1.1));
  const far: Bldg[] = [...row("p5f", -40, 1120, 1560, 1680, 60, 120), { x: 160, w: 80, top: 1450, kind: "torre" }, { x: 860, w: 30, top: 1500, kind: "faro" }];
  const showPrice = p.price.show;
  // en la portada el lema es la idea del comercial
  const tagline = cover ? `${sentence(p.copy.opening).replace(/…$/, ",")} ${sentence(p.copy.reveal).toLocaleLowerCase("es-MX")}` : sentence(p.copy.heroTagline);

  return (
    <AbsoluteFill style={{ background: N.skyTop, overflow: "hidden" }}>
      <Layer cam={cam} k={0}>
        <Sky top="#070B22" mid={N.skyTop} low={N.skyMid} split={55} />
      </Layer>
      <Layer cam={cam} k={0.2}>
        <Stars t={t} y0={40} y1={1500} count={110} seed="p5s" />
      </Layer>
      <Layer cam={cam} k={0.35} lift={18}>
        <Moon x={540} y={830} r={320} />
        <Glow x={540} y={830} r={760} color="244, 234, 213" opacity={0.22} />
      </Layer>
      <Layer cam={cam} k={0.55} lift={12} blur={0.6}>
        <div style={{ position: "absolute", left: 0, top: 560, width: 1080, height: 1920 }}>
          <Cerro color={N.cerro} back={N.cerroBack} />
        </div>
      </Layer>
      <Layer cam={cam} k={0.7} lift={12}>
        <Skyline bldgs={far} base={1920} color={N.far} dark="#27316A" seed="p5f" lit={0.22} ww={10} wh={13} gx={10} gy={14} />
      </Layer>
      {/* SM7B en letras recortadas, detrás del micrófono */}
      <Layer cam={cam} k={0.85}>
        <div style={{ position: "absolute", left: 0, width: 1080, top: cover ? 250 : 180, display: "flex", justifyContent: "center" }}>
          <CutText text={p.copy.heroWord} size={290} color={PAPEL.red} t={t} at={0.12} stagger={0.09} seed="hero" shadow={24} />
        </div>
      </Layer>
      <Layer cam={cam} k={1} lift={6}>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          {rb.map((r, i) => (
            <Ribbon key={i} path={r} from={0} to={grow} width={30} twist={0.016} phase={ts * 2.2 + i} />
          ))}
          {/* hilo del que cuelga */}
          <line x1={540} y1={-40} x2={at[0]} y2={at[1]} stroke={PAPEL.string} strokeWidth={5} />
        </svg>
      </Layer>
      <Layer cam={cam} k={1}>
        <Cutout view="tresCuartos" focus={TIE} at={at} scale={S} rot={swing} pivot={at} shadow={30} />
        <Bow x={at[0]} y={at[1] - 4} />
      </Layer>
      {/* lema y precio */}
      <Layer cam={cam} k={1.05}>
        <div style={{ position: "absolute", left: 0, width: 1080, top: cover ? 1250 : 1206, display: "flex", justifyContent: "center", opacity: popS(t, 0.9) > 0 ? 1 : 0 }}>
          <div style={{ transform: `scale(${popS(t, 0.9, { damping: 12, stiffness: 200 })})` }}>
            <Strip rot={-1.6} pad="14px 30px 16px" shadow={14}>
              <span style={{ ...TYPE_P.info, fontSize: 42, color: PAPEL.ink, letterSpacing: "0.01em" }}>{tagline}</span>
            </Strip>
          </div>
        </div>
        {showPrice ? (
          <HangTag t={T} at={tl.sfx.priceTag} anchor={[884, -20]} len={cover ? 600 : 560} w={250} h={200} seed="price" bg={PAPEL.cream}>
            <div style={{ ...TYPE_P.head, fontSize: 58, color: PAPEL.ink, lineHeight: 1 }}>{p.price.amount}</div>
            <div style={{ ...TYPE_P.label, fontSize: 22, color: PAPEL.red, marginTop: 6, fontWeight: 600 }}>{p.price.currency}</div>
            <div style={{ ...TYPE_P.label, fontSize: 17, color: PAPEL.ink, marginTop: 4, opacity: 0.8 }}>{p.price.note}</div>
          </HangTag>
        ) : null}
      </Layer>
      <Finish vignette={0.5} />
    </AbsoluteFill>
  );
};
