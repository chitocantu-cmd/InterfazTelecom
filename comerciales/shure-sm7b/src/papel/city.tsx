import React from "react";
import { AbsoluteFill, random } from "remotion";
import { jit, Paper, poly, rough, spline } from "./kit";
import { PAPEL } from "./theme";

/* =====================================================================================================
 * Monterrey de papel: cielo, luna, Cerro de la Silla, edificios con ventanas y azoteas con tinacos.
 * Ilustración original, dibujada por código (coordenadas de diseño 1080×1920).
 * ===================================================================================================== */

export const Sky: React.FC<{ top: string; mid: string; low: string; split?: number }> = ({ top, mid, low, split = 48 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, ${top} 0%, ${mid} ${split}%, ${low} 100%)` }} />
);

/** estrellas de papel (puntos y destellos de cuatro puntas); titilan por pasos */
export const Stars: React.FC<{ t: number; count?: number; seed?: string; y0?: number; y1?: number; color?: string }> = ({
  t,
  count = 70,
  seed = "st",
  y0 = 0,
  y1 = 1000,
  color = PAPEL.night.star,
}) => (
  <Paper tex={0.5}>
    {Array.from({ length: count }).map((_, i) => {
      const x = random(`${seed}x${i}`) * 1080;
      const y = y0 + random(`${seed}y${i}`) ** 1.3 * (y1 - y0);
      const big = random(`${seed}b${i}`) > 0.86;
      const tw = 0.65 + 0.35 * Math.abs(Math.sin(Math.floor(t * 6) * 0.7 + i));
      if (!big) return <circle key={i} cx={x} cy={y} r={1.6 + random(`${seed}r${i}`) * 2.2} fill={color} opacity={tw * 0.85} />;
      const s = 9 + random(`${seed}s${i}`) * 8;
      const d = `M${x} ${y - s} Q${x + s * 0.18} ${y - s * 0.18} ${x + s} ${y} Q${x + s * 0.18} ${y + s * 0.18} ${x} ${y + s} Q${x - s * 0.18} ${y + s * 0.18} ${x - s} ${y} Q${x - s * 0.18} ${y - s * 0.18} ${x} ${y - s} Z`;
      return <path key={i} d={d} fill={color} opacity={tw} />;
    })}
  </Paper>
);

/** luna de papel con cráteres en relieve */
export const Moon: React.FC<{ x: number; y: number; r: number; color?: string; shade?: string }> = ({ x, y, r, color = PAPEL.night.moon, shade = PAPEL.night.moonShade }) => {
  const pts = Array.from({ length: 64 }).map((_, i) => {
    const a = (i / 64) * Math.PI * 2;
    const rr = r * (1 + (random(`moon${i}`) - 0.5) * 0.012);
    return [x + Math.cos(a) * rr, y + Math.sin(a) * rr] as [number, number];
  });
  return (
    <Paper tex={0.9}>
      <path d={poly(pts)} fill={color} />
      <circle cx={x - r * 0.32} cy={y - r * 0.18} r={r * 0.2} fill={shade} />
      <circle cx={x + r * 0.28} cy={y + r * 0.3} r={r * 0.13} fill={shade} />
      <circle cx={x + r * 0.35} cy={y - r * 0.35} r={r * 0.08} fill={shade} />
      <circle cx={x - r * 0.1} cy={y + r * 0.45} r={r * 0.07} fill={shade} />
    </Paper>
  );
};

/* ------------------------------------------------------------------------- Cerro de la Silla */

/** silueta del Cerro de la Silla: ladera norte larga, pico, la "silla" y los picos del sur */
const CERRO: [number, number][] = [
  [-60, 1050], [40, 1012], [130, 968], [205, 925], [260, 885], [300, 848], [330, 818], [352, 806], [372, 812],
  [395, 838], [425, 885], [455, 925], [488, 946], [520, 934], [548, 900], [575, 856], [598, 818], [618, 794],
  [638, 782], [655, 788], [672, 806], [690, 796], [708, 790], [726, 806], [748, 834], [778, 852], [820, 866],
  [880, 892], [950, 922], [1030, 958], [1140, 998],
];
const CERRO_BACK: [number, number][] = [
  [-60, 1000], [60, 962], [170, 918], [260, 878], [320, 852], [370, 848], [420, 872], [470, 900], [530, 884],
  [600, 846], [660, 822], [720, 818], [790, 836], [870, 862], [960, 896], [1060, 930], [1140, 952],
];

export const Cerro: React.FC<{ dy?: number; color: string; back: string; bottom?: number }> = ({ dy = 0, color, back, bottom = 1920 }) => {
  const shape = (ctrl: [number, number][], seed: string) => {
    const line = rough(spline(ctrl.map(([x, y]) => [x, y + dy] as [number, number]), 160), 1.6, seed);
    return poly([...line, [1140, bottom], [-60, bottom]]);
  };
  return (
    <Paper>
      <path d={shape(CERRO_BACK, "cb")} fill={back} />
      <path d={shape(CERRO, "cm")} fill={color} />
    </Paper>
  );
};

/** lomas (para separar el cerro de la ciudad) */
export const Hills: React.FC<{ y: number; color: string; seed: string; amp?: number }> = ({ y, color, seed, amp = 26 }) => {
  const ctrl: [number, number][] = Array.from({ length: 9 }).map((_, i) => [-60 + i * 150, y - random(`${seed}${i}`) * amp]);
  const line = rough(spline(ctrl, 140), 1.4, seed);
  return (
    <Paper>
      <path d={poly([...line, [1140, 1920], [-60, 1920]])} fill={color} />
    </Paper>
  );
};

/* ------------------------------------------------------------------------------- edificios */

export type Bldg = { x: number; w: number; top: number; kind?: "torre" | "faro" | "plain" | "stepped" };

/** ventanas: cuadrícula de papel; `lit` (0–1) cuántas están encendidas; `wake` enciende más con el tiempo */
const Windows: React.FC<{ b: Bldg; base: number; seed: string; lit: number; dark: string; ww?: number; wh?: number; gx?: number; gy?: number }> = ({
  b,
  base,
  seed,
  lit,
  dark,
  ww = 12,
  wh = 16,
  gx = 10,
  gy = 14,
}) => {
  const cols = Math.max(1, Math.floor((b.w - 16) / (ww + gx)));
  const rows = Math.max(1, Math.floor((base - b.top - 30) / (wh + gy)));
  const ox = b.x + (b.w - (cols * (ww + gx) - gx)) / 2;
  const out: React.ReactNode[] = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const on = random(`${seed}${r}-${c}`) < lit;
      out.push(<rect key={`${r}-${c}`} x={ox + c * (ww + gx)} y={b.top + 22 + r * (wh + gy)} width={ww} height={wh} fill={on ? PAPEL.light.window : dark} />);
    }
  }
  return <>{out}</>;
};

export const Skyline: React.FC<{
  bldgs: Bldg[];
  base: number;
  color: string;
  dark: string;
  seed: string;
  lit: number;
  ww?: number;
  wh?: number;
  gx?: number;
  gy?: number;
}> = ({ bldgs, base, color, dark, seed, lit, ww, wh, gx, gy }) => (
  <Paper>
    {bldgs.map((b, i) => {
      let d: string;
      if (b.kind === "torre") {
        // torre de vidrio con remate escalonado y aguja
        const c = b.x + b.w / 2;
        d = poly(
          rough(
            [
              [b.x, 1920],
              [b.x, b.top + 70],
              [b.x + b.w * 0.12, b.top + 40],
              [b.x + b.w * 0.3, b.top + 22],
              [c - 3, b.top - 40],
              [c + 3, b.top - 40],
              [b.x + b.w * 0.7, b.top + 22],
              [b.x + b.w * 0.88, b.top + 40],
              [b.x + b.w, b.top + 70],
              [b.x + b.w, 1920],
            ],
            0.8,
            `${seed}t${i}`,
          ),
        );
      } else if (b.kind === "stepped") {
        d = poly(
          rough(
            [
              [b.x, 1920],
              [b.x, b.top + 50],
              [b.x + b.w * 0.2, b.top + 50],
              [b.x + b.w * 0.2, b.top],
              [b.x + b.w * 0.8, b.top],
              [b.x + b.w * 0.8, b.top + 30],
              [b.x + b.w, b.top + 30],
              [b.x + b.w, 1920],
            ],
            0.8,
            `${seed}s${i}`,
          ),
        );
      } else {
        d = poly(rough([[b.x, 1920], [b.x, b.top], [b.x + b.w, b.top], [b.x + b.w, 1920]], 0.8, `${seed}p${i}`));
      }
      if (b.kind === "faro") {
        // el Faro del Comercio: losa alta y delgada, naranja
        return <path key={i} d={poly(rough([[b.x, 1920], [b.x, b.top], [b.x + b.w, b.top + 6], [b.x + b.w, 1920]], 0.6, `${seed}f${i}`))} fill="#E0612C" />;
      }
      return (
        <g key={i}>
          <path d={d} fill={color} />
          <Windows b={b.kind === "torre" ? { ...b, top: b.top + 70 } : b} base={base} seed={`${seed}w${i}`} lit={lit} dark={dark} ww={ww} wh={wh} gx={gx} gy={gy} />
        </g>
      );
    })}
  </Paper>
);

/** tinaco de azotea (depósito de agua), con tapa y aros */
export const Tinaco: React.FC<{ x: number; y: number; s?: number; color?: string; hi?: string }> = ({ x, y, s = 1, color = "#0E1230", hi = "#1E2654" }) => {
  const w = 54 * s;
  const h = 62 * s;
  return (
    <g>
      <rect x={x - w * 0.55} y={y - 10 * s} width={w * 1.1} height={10 * s} fill={color} />
      <path d={`M${x - w / 2} ${y - 10 * s} L${x - w / 2} ${y - h} Q${x} ${y - h - 16 * s} ${x + w / 2} ${y - h} L${x + w / 2} ${y - 10 * s} Z`} fill={color} />
      <rect x={x - w / 2} y={y - h * 0.62} width={w} height={4 * s} fill={hi} />
      <rect x={x - w / 2} y={y - h * 0.34} width={w} height={4 * s} fill={hi} />
      <rect x={x - 9 * s} y={y - h - 14 * s} width={18 * s} height={7 * s} rx={2} fill={hi} />
    </g>
  );
};

/** antena de azotea */
export const Antenna: React.FC<{ x: number; y: number; h: number; color?: string }> = ({ x, y, h, color = "#0E1230" }) => (
  <g stroke={color} strokeWidth={4} strokeLinecap="round" fill="none">
    <line x1={x} y1={y} x2={x} y2={y - h} />
    <line x1={x - 26} y1={y - h * 0.7} x2={x + 26} y2={y - h * 0.7} />
    <line x1={x - 18} y1={y - h * 0.85} x2={x + 18} y2={y - h * 0.85} />
    <line x1={x - 10} y1={y - h} x2={x + 10} y2={y - h} />
  </g>
);

/** cable con pájaros de papel posados (se mueven un poco por pasos) */
export const Wire: React.FC<{ t: number; a: [number, number]; b: [number, number]; sag: number; birds?: number[]; color?: string }> = ({
  t,
  a,
  b,
  sag,
  birds = [],
  color = "#05081C",
}) => {
  const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag];
  const at = (u: number): [number, number] => [
    (1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mid[0] + u * u * b[0],
    (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * mid[1] + u * u * b[1],
  ];
  return (
    <g>
      <path d={`M${a[0]} ${a[1]} Q${mid[0]} ${mid[1]} ${b[0]} ${b[1]}`} stroke={color} strokeWidth={3.5} fill="none" />
      {birds.map((u, i) => {
        const [x, y] = at(u);
        const hop = Math.max(0, jit(`bird${i}`, t, 1)) > 0.85 ? -3 : 0;
        return (
          <g key={i} transform={`translate(${x} ${y + hop})`} fill={color}>
            <ellipse cx={0} cy={-13} rx={11} ry={9} />
            <circle cx={9} cy={-21} r={6} />
            <path d="M14 -22 L21 -20 L14 -18 Z" />
            <path d="M-8 -12 L-22 -6 L-9 -6 Z" />
          </g>
        );
      })}
    </g>
  );
};

/** generador determinista de una fila de edificios */
export const row = (seed: string, x0: number, x1: number, topMin: number, topMax: number, wMin: number, wMax: number): Bldg[] => {
  const out: Bldg[] = [];
  let x = x0;
  let i = 0;
  while (x < x1) {
    const w = wMin + random(`${seed}w${i}`) * (wMax - wMin);
    const top = topMin + random(`${seed}t${i}`) * (topMax - topMin);
    out.push({ x, w, top, kind: random(`${seed}k${i}`) > 0.8 ? "stepped" : "plain" });
    x += w + random(`${seed}g${i}`) * 14 - 4;
    i++;
  }
  return out;
};

/** árbol de papel: copa de tres o cuatro círculos rasgados y tronco (primer plano, siempre en contraluz) */
export const Tree: React.FC<{ x: number; y: number; s?: number; seed: string; color?: string; trunk?: string }> = ({
  x,
  y,
  s = 1,
  seed,
  color = "#0D1631",
  trunk = "#0A0F26",
}) => {
  const blobs = [
    [0, -230, 120],
    [-84, -170, 92],
    [86, -160, 98],
    [10, -320, 86],
  ];
  return (
    <g>
      <path d={poly(rough([[x - 12 * s, y], [x - 8 * s, y - 150 * s], [x + 8 * s, y - 150 * s], [x + 14 * s, y]], 1, seed + "t"))} fill={trunk} />
      {blobs.map(([dx, dy, r], i) => {
        const pts: [number, number][] = Array.from({ length: 28 }, (_, j) => {
          const a = (j / 28) * Math.PI * 2;
          const rr = r * s * (1 + (random(`${seed}${i}${j}`) - 0.5) * 0.16);
          return [x + dx * s + Math.cos(a) * rr, y + dy * s + Math.sin(a) * rr];
        });
        return <path key={i} d={poly(pts)} fill={color} />;
      })}
    </g>
  );
};

/** farol de calle con su cono de luz cálida */
export const StreetLamp: React.FC<{ x: number; y: number; h: number; on?: number; color?: string }> = ({ x, y, h, on = 1, color = "#0A0F26" }) => (
  <g>
    <rect x={x - 5} y={y - h} width={10} height={h} fill={color} />
    <path d={`M${x} ${y - h} Q${x} ${y - h - 40} ${x + 44} ${y - h - 40}`} stroke={color} strokeWidth={9} fill="none" />
    <path d={`M${x + 28} ${y - h - 40} L${x + 62} ${y - h - 40} L${x + 56} ${y - h - 26} L${x + 34} ${y - h - 26} Z`} fill={color} />
    <path d={`M${x + 36} ${y - h - 26} L${x + 54} ${y - h - 26} L${x + 140} ${y} L${x - 50} ${y} Z`} fill={`rgba(255,200,110,${0.1 * on})`} />
    <ellipse cx={x + 45} cy={y - h - 25} rx={10} ry={5} fill={`rgba(255,214,140,${on})`} />
  </g>
);
