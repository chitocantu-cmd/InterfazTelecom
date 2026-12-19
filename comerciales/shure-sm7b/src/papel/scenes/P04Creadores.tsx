import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import tl from "../../config/timeline-papel.json";
import { Antenna, Bldg, Cerro, Moon, row, Sky, Skyline, Stars, Tinaco } from "../city";
import { camAt, clamp01, CutText, Cutout, Finish, Glow, Layer, Paper, poly, popS, Ribbon, rough, sentence, smooth, spline, step, TornSheet } from "../kit";
import { Silhouette } from "../people";
import { PAPEL, TYPE_P } from "../theme";
import { voP } from "../vo";

const N = PAPEL.night;
const T0 = 11;
const LIGHTS = tl.sfx.windowLights; // 3 ventanas: se encienden cuando llega la cámara
const SHADOW = "#1A0E14";
const MIC_SIL = "brightness(0) opacity(0.9)";

/* ------------------------------------------------------------------------- edificio (mundo, k = 1) */

const FACADE = "#29275A";
const FACADE_DARK = "#1D1B45";
const X0 = 70;
const X1 = 1010;
const ROOF = -160;

type Win = { x: number; y: number; w: number; h: number; at: number; bg: string; label: string };

/** ventana encendida: fondo de luz, escena en sombra chinesca, cortinas y marco */
const LitWindow: React.FC<{ win: Win; T: number; children: React.ReactNode }> = ({ win, T, children }) => {
  const ts = step(T);
  const on = ts >= win.at + 0.16 ? 1 : ts >= win.at ? Math.floor(ts * 24) % 2 : 0;
  return (
    <>
      <div style={{ position: "absolute", left: win.x, top: win.y, width: win.w, height: win.h, overflow: "hidden", background: "#15133A" }}>
        <div style={{ position: "absolute", inset: 0, opacity: on }}>
          <div style={{ position: "absolute", inset: 0, background: win.bg }} />
          {children}
          <div style={{ position: "absolute", left: 0, top: 0, width: 26, height: win.h, background: "rgba(150,60,40,0.55)" }} />
          <div style={{ position: "absolute", right: 0, top: 0, width: 26, height: win.h, background: "rgba(150,60,40,0.55)" }} />
        </div>
      </div>
      <Glow x={win.x + win.w / 2} y={win.y + win.h / 2} r={win.w * 0.95} opacity={0.42 * on} />
    </>
  );
};

/** nota musical de papel */
const Note: React.FC<{ x: number; y: number; s: number; r: number }> = ({ x, y, s, r }) => (
  <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} fill={PAPEL.cream}>
    <ellipse cx={0} cy={0} rx={13} ry={9} transform="rotate(-20)" />
    <rect x={10} y={-46} width={5} height={46} />
    <path d="M15 -46 C 30 -40 34 -30 28 -18 C 30 -28 24 -34 15 -34 Z" />
  </g>
);

/** cantante, el SM7B frente a la boca colgado de un brazo; notas de papel que salen por la ventana */
const Singer: React.FC<{ t: number }> = ({ t }) => (
  <>
    <svg width={360} height={300} style={{ position: "absolute", inset: 0 }}>
      <Silhouette x={20} y={50} s={0.66} hair="long" phones t={t} seed="sing" color={SHADOW} />
      <path d="M298 -4 L 296 50" stroke={SHADOW} strokeWidth={7} />
      <rect x={266} y={38} width={50} height={18} rx={6} fill={SHADOW} />
    </svg>
    <Cutout view="lateral" focus={[230, 1850]} at={[196, 186]} scale={0.064} silhouette={MIC_SIL} />
  </>
);

const SingerNotes: React.FC<{ t: number; at: number; x: number; y: number }> = ({ t, at, x, y }) => {
  const ts = step(t);
  if (ts < at) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      {[0, 1, 2, 3].map((i) => {
        const u = ts - at - i * 0.32;
        if (u < 0) return null;
        const k = u % 1.3;
        return <Note key={i} x={x + 40 * i + k * 70} y={y - k * 160} s={1.1 - k * 0.3} r={Math.sin(ts * 6 + i) * 14} />;
      })}
    </svg>
  );
};

/** podcast: dos personas frente a frente, cada una con su SM7B (vista lateral y de tres cuartos, sin espejear) */
const Podcast: React.FC<{ t: number }> = ({ t }) => (
  <>
    <svg width={400} height={300} style={{ position: "absolute", inset: 0 }}>
      <Silhouette x={-26} y={70} s={0.6} hair="short" phones t={t} seed="pa" color={SHADOW} />
      <Silhouette x={426} y={66} s={0.6} flip hair="bun" phones t={t} seed="pb" color={SHADOW} />
      <rect x={0} y={262} width={400} height={40} fill={SHADOW} />
      <path d="M150 -4 L 150 60 M 262 -4 L 262 54" stroke={SHADOW} strokeWidth={6} />
      <rect x={126} y={50} width={46} height={16} rx={5} fill={SHADOW} />
      <rect x={238} y={44} width={46} height={16} rx={5} fill={SHADOW} />
    </svg>
    <Cutout view="lateral" focus={[230, 1850]} at={[120, 188]} scale={0.058} silhouette={MIC_SIL} />
    <Cutout view="tresCuartos" focus={[2700, 1840]} at={[282, 184]} scale={0.058} silhouette={MIC_SIL} />
  </>
);

/** streamer con gorra frente a su monitor (luz fría) */
const Streamer: React.FC<{ t: number }> = ({ t }) => {
  const ts = step(t);
  const flick = 0.85 + 0.15 * Math.abs(Math.sin(ts * 7.3));
  return (
    <>
      <div style={{ position: "absolute", left: 250, top: 70, width: 160, height: 120, background: `rgba(140,200,255,${flick})`, boxShadow: `0 0 60px rgba(140,200,255,${0.6 * flick})` }} />
      <svg width={360} height={300} style={{ position: "absolute", inset: 0 }}>
        <rect x={246} y={66} width={170} height={128} fill="none" stroke={SHADOW} strokeWidth={10} />
        <rect x={318} y={194} width={22} height={50} fill={SHADOW} />
        <rect x={280} y={240} width={100} height={12} fill={SHADOW} />
        <Silhouette x={-34} y={58} s={0.62} hair="cap" phones t={t} seed="st" color={SHADOW} />
        <path d="M200 -4 L 200 58" stroke={SHADOW} strokeWidth={6} />
        <rect x={176} y={48} width={48} height={16} rx={5} fill={SHADOW} />
        <rect x={0} y={270} width={360} height={30} fill={SHADOW} />
      </svg>
      <Cutout view="lateral" focus={[230, 1850]} at={[148, 172]} scale={0.052} silhouette={MIC_SIL} />
    </>
  );
};

/** ventanas apagadas del resto de la fachada */
const DarkWindows: React.FC<{ skip: Win[] }> = ({ skip }) => {
  const out: React.ReactNode[] = [];
  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 4; c++) {
      const x = X0 + 50 + c * 228;
      const y = ROOF + 90 + r * 236;
      const w = 160;
      const h = 150;
      if (skip.some((s) => x + w > s.x - 30 && x < s.x + s.w + 30 && y + h > s.y - 40 && y < s.y + s.h + 110)) continue;
      const lit = random(`dw${r}${c}`) > 0.9;
      out.push(
        <g key={`${r}${c}`}>
          <rect x={x} y={y} width={w} height={h} fill={lit ? "#5A4A6E" : "#15133A"} />
          <rect x={x + w / 2 - 3} y={y} width={6} height={h} fill={FACADE_DARK} />
          <rect x={x - 8} y={y + h} width={w + 16} height={10} fill={FACADE_DARK} />
        </g>,
      );
    }
  }
  return <>{out}</>;
};

/** anuncio de azotea: letras de cartón que se encienden una a una */
const RoofSign: React.FC<{ T: number; brand: string; model: string }> = ({ T, brand, model }) => {
  const line = voP("p6");
  const chars = [...Array.from(brand.toUpperCase()), " ", ...Array.from(model.toUpperCase())];
  const n = chars.length;
  const cw = 78;
  const gap = 8;
  const total = n * cw + (n - 1) * gap;
  const x0 = 540 - total / 2;
  const y = ROOF - 400;
  const span = Math.max(0.6, line.end - line.start - 0.3);
  return (
    <>
      <Paper>
        {/* andamio del anuncio */}
        {[x0 + 60, 540, x0 + total - 60].map((x, i) => (
          <g key={i}>
            <rect x={x - 6} y={y + 140} width={12} height={ROOF - y - 140} fill="#121033" />
            <path d={`M${x - 70} ${ROOF} L${x} ${y + 150} L${x + 70} ${ROOF}`} stroke="#121033" strokeWidth={6} fill="none" />
          </g>
        ))}
        <rect x={x0 - 30} y={y + 130} width={total + 60} height={18} fill="#121033" />
      </Paper>
      {chars.map((ch, i) => {
        if (ch === " ") return null;
        // "Shure" de golpe; "ese eme siete be" letra por letra, como se pronuncia
        const mi = i - brand.length - 1;
        const at = mi < 0 ? line.start + i * 0.05 : line.start + 0.45 + mi * ((span - 0.5) / Math.max(1, model.length - 1)) * 0.8;
        const s = popS(T, at, { damping: 10, stiffness: 220 });
        const isModel = i > brand.length;
        const sway = (random(`rs${i}`) - 0.5) * 5;
        return (
          <React.Fragment key={i}>
            <Glow x={x0 + i * (cw + gap) + cw / 2} y={y + 64} r={110} color={isModel ? "255, 80, 80" : "255, 214, 140"} opacity={0.35 * Math.min(1, s)} />
            <div
              style={{
                position: "absolute",
                left: x0 + i * (cw + gap),
                top: y,
                width: cw,
                height: 128,
                transform: `scale(${s}) rotate(${sway}deg)`,
                transformOrigin: "50% 100%",
                background: isModel ? PAPEL.red : PAPEL.cream,
                color: isModel ? PAPEL.cream : PAPEL.ink,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                ...TYPE_P.head,
                fontSize: 104,
                lineHeight: 1,
                paddingTop: 6,
                boxShadow: "0 8px 14px rgba(2,3,14,0.55)",
              }}
            >
              {ch}
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

/**
 * 04 — LA CIUDAD CREA (0:11–0:17). La cámara sube por la fachada de un edificio de Monterrey: se encienden tres
 * ventanas (cantante, podcast, streamer), cada una con su SM7B en silueta exacta y su rótulo. De cada ventana sale un
 * listón rojo que sube hasta la azotea, donde un anuncio de cartón se enciende: SHURE SM7B. Luego la cámara mira
 * a la luna (escena 5).
 */
export const P04Creadores: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const T = t + T0;
  const ts = step(t);
  const L = LIGHTS.map((x) => x - T0);
  const wins: Win[] = [
    { x: 130, y: 1180, w: 360, h: 300, at: LIGHTS[0], bg: "radial-gradient(circle at 60% 40%, #FFE0A0 0%, #FFB64E 55%, #E5843A 100%)", label: p.copy.create1 },
    { x: 590, y: 700, w: 400, h: 300, at: LIGHTS[1], bg: "radial-gradient(circle at 50% 35%, #FFD9B8 0%, #F79A78 55%, #D9666A 100%)", label: p.copy.create2 },
    { x: 130, y: 220, w: 360, h: 300, at: LIGHTS[2], bg: "radial-gradient(circle at 75% 35%, #CFE6FF 0%, #7FA8E8 55%, #4B5FB8 100%)", label: p.copy.create3 },
  ];
  const cam = camAt(
    [
      { t: 0, cam: { x: 520, y: 1330, z: 1.18 } },
      { t: L[1] - 0.3, cam: { x: 500, y: 1300, z: 1.21 } },
      { t: L[1], cam: { x: 760, y: 860, z: 1.18 } },
      { t: L[2] - 0.3, cam: { x: 780, y: 830, z: 1.21 } },
      { t: L[2], cam: { x: 330, y: 400, z: 1.18 } },
      { t: 3.4, cam: { x: 320, y: 370, z: 1.21 } },
      { t: 3.82, cam: { x: 540, y: ROOF - 240, z: 1.0 } },
      { t: 5.55, cam: { x: 540, y: ROOF - 280, z: 1.04 } },
      { t: 6.0, cam: { x: 540, y: ROOF - 900, z: 1.6 } },
    ],
    t,
  );

  // listones: de cada ventana hasta el anuncio de la azotea y de ahí hacia la luna
  const sign = ROOF - 330;
  const ribbons: [number, number][][] = [
    spline([[310, 1180], [390, 1090], [528, 980], [536, 700], [520, 420], [528, 120], [500, -60], [380, sign + 40], [330, sign - 260], [470, sign - 640], [540, sign - 900]], 260),
    spline([[790, 700], [850, 600], [960, 420], [1020, 160], [960, -40], [820, sign + 30], [760, sign - 300], [600, sign - 650], [545, sign - 900]], 260),
    spline([[310, 220], [240, 120], [170, -20], [180, ROOF - 80], [260, sign + 50], [180, sign - 320], [420, sign - 700], [535, sign - 900]], 220),
  ];
  const far: Bldg[] = [...row("p4f", -40, 1120, 1000, 1080, 60, 120), { x: 210, w: 80, top: 930, kind: "torre" }, { x: 820, w: 30, top: 960, kind: "faro" }];

  // apertura: la hoja rasgada de la escena 3 termina de subir
  const reveal = smooth(clamp01(t / 0.42));

  return (
    <AbsoluteFill style={{ background: N.skyTop, overflow: "hidden" }}>
      <Layer cam={cam} k={0}>
        <Sky top="#070B22" mid={N.skyTop} low={N.skyMid} split={50} />
      </Layer>
      <Layer cam={cam} k={0.3}>
        <div style={{ position: "absolute", left: 0, top: -1500, width: 1080, height: 1920 }}>
          <Stars t={t} y0={0} y1={1900} count={90} seed="p4s" />
        </div>
        <div style={{ position: "absolute", left: 0, top: 400, width: 1080, height: 1920 }}>
          <Stars t={t} y0={0} y1={1500} count={50} seed="p4t" />
        </div>
      </Layer>
      <Layer cam={cam} k={0.6} lift={14}>
        <div style={{ position: "absolute", left: 0, top: -1400, width: 1080, height: 1920 }}>
          <Moon x={540} y={1000} r={190} />
          <Glow x={540} y={1000} r={520} color="244, 234, 213" opacity={0.2} />
        </div>
      </Layer>
      {/* Cerro de la Silla y la ciudad lejana: aparecen detrás del anuncio al llegar a la azotea */}
      <Layer cam={cam} k={0.45} lift={12} blur={0.6}>
        <div style={{ position: "absolute", left: 0, top: -440, width: 1080, height: 1920 }}>
          <Cerro color={N.cerro} back={N.cerroBack} />
        </div>
      </Layer>
      <Layer cam={cam} k={0.52} lift={10}>
        <div style={{ position: "absolute", left: 0, top: -640, width: 1080, height: 1920 }}>
          <Skyline bldgs={far} base={1920} color={N.far} dark="#27316A" seed="p4f" lit={0.16} ww={9} wh={12} gx={9} gy={13} />
        </div>
      </Layer>
      {/* edificios vecinos, más lejos */}
      <Layer cam={cam} k={0.78} lift={12} blur={0.8}>
        <Paper y={-1200} h={3400}>
          <path d={poly(rough([[-80, 2200], [-80, 40], [140, 40], [140, -140], [210, -140], [210, 2200]], 1.2, "nb1"))} fill={N.mid} />
          <path d={poly(rough([[880, 2200], [880, -60], [1160, -60], [1160, 2200]], 1.2, "nb2"))} fill={N.mid} />
          {Array.from({ length: 14 }).map((_, i) => (
            <rect key={i} x={i % 2 ? 930 : 20} y={-20 + i * 150} width={46} height={60} fill={random(`nbw${i}`) > 0.6 ? "#FFC65E" : "#232C63"} opacity={0.85} />
          ))}
        </Paper>
      </Layer>
      <Layer cam={cam} k={1} lift={22}>
        <Paper y={-1200} h={3400}>
          <path d={poly(rough([[X0, 2300], [X0, ROOF], [X1, ROOF], [X1, 2300]], 1.4, "fac"))} fill={FACADE} />
          {Array.from({ length: 10 }).map((_, r) => (
            <rect key={r} x={X0} y={ROOF + 60 + r * 236} width={X1 - X0} height={5} fill={FACADE_DARK} />
          ))}
          <rect x={X1 - 36} y={ROOF} width={9} height={2400} fill={FACADE_DARK} />
          <DarkWindows skip={wins} />
          {/* barandales de los balcones bajo las ventanas encendidas */}
          {wins.map((w, i) => (
            <g key={i}>
              <rect x={w.x - 24} y={w.y + w.h} width={w.w + 48} height={14} fill={FACADE_DARK} />
              <rect x={w.x - 24} y={w.y + w.h + 74} width={w.w + 48} height={8} fill="#121033" />
              {Array.from({ length: Math.floor((w.w + 48) / 22) }).map((_, j) => (
                <rect key={j} x={w.x - 22 + j * 22} y={w.y + w.h + 14} width={5} height={62} fill="#121033" />
              ))}
            </g>
          ))}
          {/* azotea */}
          <rect x={X0 - 14} y={ROOF - 22} width={X1 - X0 + 28} height={26} fill="#121033" />
          <Tinaco x={200} y={ROOF - 22} s={1.5} />
          <Tinaco x={300} y={ROOF - 22} s={1.25} />
          <Antenna x={930} y={ROOF - 22} h={190} />
        </Paper>
        <LitWindow win={wins[0]} T={T}>
          <Singer t={t} />
        </LitWindow>
        <SingerNotes t={T} at={LIGHTS[0] + 0.3} x={wins[0].x + wins[0].w - 40} y={wins[0].y + 30} />
        <LitWindow win={wins[1]} T={T}>
          <Podcast t={t} />
        </LitWindow>
        <LitWindow win={wins[2]} T={T}>
          <Streamer t={t} />
        </LitWindow>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          {ribbons.map((r, i) => {
            const a = wins[i].at - T0 + 0.25;
            const head = 0.72 * smooth(clamp01((ts - a) / (3.95 - a))) + 0.28 * smooth(clamp01((ts - 4.6) / 1.4));
            return <Ribbon key={i} path={r} from={0} to={head} width={34} twist={0.014} phase={ts * 2 + i} />;
          })}
        </svg>
        {/* rótulos de papel bajo cada ventana */}
        {wins.map((w, i) => {
          const words = sentence(w.label).split(" ");
          return (
            <div key={i} style={{ position: "absolute", left: w.x - 10, top: w.y + w.h + 96, display: "flex", gap: 20, transform: `rotate(${i % 2 ? 2 : -2.5}deg)` }}>
              {words.map((word, j) => (
                <CutText key={j} text={word} size={88} t={T} at={w.at + 0.22 + j * 0.16} seed={`lb${i}${j}`} shadow={12} />
              ))}
            </div>
          );
        })}
        <RoofSign T={T} brand={p.copy.productBrand} model={p.copy.productModel} />
      </Layer>
      <Finish vignette={0.5} />
      <TornSheet top={-2400} bottom={1980 - reveal * 2100} />
    </AbsoluteFill>
  );
};
