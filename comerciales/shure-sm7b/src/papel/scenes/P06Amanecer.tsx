import React from "react";
import { AbsoluteFill, Img, random, staticFile, useCurrentFrame } from "remotion";
import { BRAND } from "../../config/brand";
import { CommercialProps } from "../../config/schema";
import { FPS } from "../../lib/time";
import tl from "../../config/timeline-papel.json";
import { Bldg, Cerro, Hills, Moon, row, Sky, Skyline } from "../city";
import { camAt, clamp01, CutText, Cutout, Finish, Glow, Layer, Paper, poly, popS, rough, sentence, smooth, step, TornSheet } from "../kit";
import { PAPEL, TYPE_P } from "../theme";

const D = PAPEL.dawn;
const T0 = 21;
const CERRO_DY = -150;
const SUN_X = 488;

/** pájaros de papel que cruzan el amanecer (aletean por pasos) */
const Birds: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  const ts = step(t);
  if (ts < at) return null;
  return (
    <Paper>
      {[0, 1, 2, 3].map((i) => {
        const u = ts - at - i * 0.08;
        if (u < 0) return null;
        const x = 120 + i * 70 + u * (260 + i * 30);
        const y = 760 - i * 46 - u * (120 + random(`bd${i}`) * 60);
        const flap = Math.floor(ts * 12 + i) % 2 ? 1 : -0.4;
        const s = 1.9 - i * 0.2;
        return (
          <path
            key={i}
            d={`M${x - 26 * s} ${y - 14 * s * flap} Q${x - 10 * s} ${y - 4 * s} ${x} ${y + 4 * s} Q${x + 10 * s} ${y - 4 * s} ${x + 26 * s} ${y - 14 * s * flap} L${x} ${y - 2 * s} Z`}
            fill={PAPEL.ink}
          />
        );
      })}
    </Paper>
  );
};

/** tarjeta de papel crema con el logotipo oficial y los datos de compra */
const Card: React.FC<{ p: CommercialProps; t: number }> = ({ p, t }) => {
  const s = popS(t, 0.62, { damping: 12, stiffness: 170 });
  const line = (at: number) => {
    const u = popS(t, at, { damping: 14, stiffness: 220 });
    return { opacity: clamp01(u * 1.4), transform: `translateY(${(1 - Math.min(1, u)) * 18}px)` };
  };
  const logo = BRAND.logo.transparent;
  const logoW = 450;
  return (
    <div style={{ position: "absolute", left: 80, top: 1000, width: 920, height: 486, transform: `scale(${s}) rotate(-1.2deg)`, transformOrigin: "50% 60%" }}>
      <div style={{ position: "absolute", inset: 0, filter: "drop-shadow(0px 14px 18px rgba(60,20,40,0.45))" }}>
        <Paper w={920} h={486}>
          <path d={poly(rough([[0, 6], [920, 0], [914, 486], [6, 480]], 1.6, "card"))} fill={PAPEL.cream} />
          <path d={poly(rough([[0, 6], [920, 0], [920, 14], [0, 20]], 1, "cardb"))} fill={PAPEL.red} />
        </Paper>
      </div>
      {/* logotipo oficial (PNG con transparencia), sin redibujar ni recolorear */}
      <Img src={staticFile(logo.src)} style={{ position: "absolute", left: 44, top: 44, width: logoW, height: (logoW * logo.h) / logo.w, ...line(0.8) }} />
      <div style={{ position: "absolute", left: 640, top: 0, width: 280, height: 200, ...line(0.9) }}>
        <Cutout view="lateral" focus={[1500, 1300]} at={[130, 118]} scale={0.085} rot={-4} shadow={10} />
      </div>
      <div style={{ position: "absolute", left: 48, top: 212, color: PAPEL.ink }}>
        <div style={{ ...TYPE_P.info, fontSize: 40, ...line(1.0) }}>{p.copy.available}</div>
        <div style={{ ...TYPE_P.info, fontWeight: 500, fontSize: 31, color: "#3A3650", marginTop: 4, ...line(1.08) }}>{p.copy.authorized}</div>
        <div style={{ ...TYPE_P.head, fontSize: 66, marginTop: 18, ...line(1.18) }}>{p.copy.site}</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 14, marginTop: 10, ...line(1.28) }}>
          <span style={{ ...TYPE_P.label, fontSize: 25, fontWeight: 600, color: PAPEL.red }}>WhatsApp</span>
          <span style={{ ...TYPE_P.head, fontSize: 56 }}>{p.copy.whatsapp}</span>
        </div>
      </div>
    </div>
  );
};

/** divide el titular en dos líneas equilibradas */
const split2 = (s: string): [string, string] => {
  const w = s.split(" ");
  let best = 1;
  let diff = Infinity;
  for (let i = 1; i < w.length; i++) {
    const d = Math.abs(w.slice(0, i).join(" ").length - w.slice(i).join(" ").length);
    if (d < diff) {
      diff = d;
      best = i;
    }
  }
  return [w.slice(0, best).join(" "), w.slice(best).join(" ")];
};

/**
 * 06 — AMANECE EN MONTERREY (0:21–0:25). Cambio de decorado: la noche sube como un telón de papel y aparece el
 * amanecer; el sol, rojo Interfaz, sale por la "silla" del cerro. Titular en letras recortadas, tarjeta con el
 * logotipo y los datos de compra. En 0:24, golpe final: el sol late y cruzan pájaros de papel.
 */
export const P06Amanecer: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const ts = step(t);
  const cam = camAt([{ t: 0, cam: { x: 540, y: 960, z: 1.0 } }, { t: 4, cam: { x: 540, y: 950, z: 1.04 } }], t, (u) => u);
  const curtain = smooth(clamp01(ts / 0.55));
  const sunRise = smooth(clamp01((ts - 0.15) / 1.5));
  const stingAt = tl.sfx.hits[3] - T0;
  const sting = popS(t, stingAt, { damping: 7, stiffness: 260 });
  const sunR = 130 + (ts >= stingAt ? 26 * Math.exp(-(ts - stingAt) * 2.5) * Math.cos((ts - stingAt) * 12) * Math.min(1, sting * 3) : 0);
  const sunY = 1010 - sunRise * 250;
  const [h1, h2] = split2(sentence(p.copy.closeHeadline));
  const city: Bldg[] = [...row("p6c", -40, 1120, 930, 1010, 60, 120), { x: 170, w: 80, top: 860, kind: "torre" }, { x: 840, w: 30, top: 900, kind: "faro" }];

  return (
    <AbsoluteFill style={{ background: D.skyLow, overflow: "hidden" }}>
      <Layer cam={cam} k={0}>
        <Sky top={D.skyTop} mid={D.skyMid} low={D.skyLow} split={40} />
      </Layer>
      <Layer cam={cam} k={0.2}>
        <Glow x={SUN_X} y={sunY} r={560} color="255, 120, 90" opacity={0.35 * sunRise} />
        <Paper>
          <circle cx={SUN_X} cy={sunY} r={sunR} fill={D.sun} />
        </Paper>
      </Layer>
      <Layer cam={cam} k={0.3} lift={14}>
        <Cerro dy={CERRO_DY} color={D.cerro} back={D.cerroBack} />
      </Layer>
      <Layer cam={cam} k={0.45} lift={12}>
        <Hills y={930} color={D.hills} seed="p6h" />
      </Layer>
      <Layer cam={cam} k={0.6} lift={12}>
        <Skyline bldgs={city} base={1920} color={D.city} dark="#4A2244" seed="p6c" lit={0.1} ww={10} wh={13} gx={10} gy={14} />
      </Layer>
      <Layer cam={cam} k={0.8} lift={16}>
        <Paper>
          <path d={poly(rough([[-40, 1940], [-40, 1560], [300, 1540], [320, 1500], [400, 1500], [420, 1540], [1120, 1530], [1120, 1940]], 1.4, "p6f"))} fill={D.fore} />
        </Paper>
        <Birds t={t} at={stingAt - 0.1} />
      </Layer>
      {/* titular en letras recortadas (tinta) */}
      <Layer cam={cam} k={0.9}>
        <div style={{ position: "absolute", left: 80, top: 250, width: 920 }}>
          {[h1, h2].map((ln, li) => (
            <div key={li} style={{ display: "flex", gap: 24, marginTop: li ? 6 : 0 }}>
              {ln.split(" ").map((w, j) => (
                <CutText key={j} text={w} size={112} color={PAPEL.ink} t={t} at={0.42 + li * 0.3 + j * 0.1} seed={`cl${li}${j}`} shadow={10} accentLast={li === 1 && j === ln.split(" ").length - 1 ? PAPEL.red : undefined} />
              ))}
            </div>
          ))}
        </div>
      </Layer>
      <Layer cam={cam} k={1}>
        <Card p={p} t={t} />
      </Layer>
      <Finish vignette={0.28} />
      {/* telón de noche que sube (continúa la escena 5) */}
      <AbsoluteFill style={{ transform: `translateY(${-curtain * 2150}px)` }}>
        <TornSheet top={-2400} bottom={1975} color={PAPEL.night.skyTop} seed="telon" />
        <Moon x={540} y={830} r={320} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#FFF6E8", opacity: ts >= stingAt ? 0.18 * Math.exp(-(ts - stingAt) * 6) : 0, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};
