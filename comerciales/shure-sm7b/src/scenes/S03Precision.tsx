import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Cardioid } from "../components/Cardioid";
import { lerpShot, ProductPlate } from "../components/ProductPlate";
import { MaskLine, Rule, Tag, TYPE } from "../components/Type";
import { BRAND, SAFE } from "../config/brand";
import { DETAIL_SHOTS } from "../config/product";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";
import { vo } from "../lib/words";

const T0 = TL.scenes.precision.from;
const T1 = TL.scenes.precision.to;

/**
 * ESCENA 03 — PRECISIÓN (0:06–0:11)
 * Cinco planos de detalle reales (rejilla, cuerpo, conexión, montaje, controles) con cortes que se aceleran
 * con la música (1.25 → 1.25 → 1.0 → 0.75 → 0.75 s). Cada corte entra con un ajuste de foco y un barrido
 * de luz. Las tres características verificadas viven en una capa tipográfica continua sobre los cortes.
 */
export const S03Precision: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const g = (s: number) => s - T0;
  const cuts = TL.cuts.precision.map(g);
  const end = g(T1);

  const i = Math.max(0, cuts.findIndex((c, n) => t >= c && (n === cuts.length - 1 || t < cuts[n + 1])));
  const start = cuts[i];
  const stop = i === cuts.length - 1 ? end : cuts[i + 1];
  const shotDef = DETAIL_SHOTS[i];
  const prog = k(t, [start, stop], [0, 1], EASE.linear);
  const cam = lerpShot(shotDef.from, shotDef.to, prog);
  const focusPull = 1 - ramp(t, start, start + 0.2, EASE.out);
  const kick = 1 - ramp(t, start, start + 0.25, EASE.out);
  const blackout = t >= end - 0.08;

  // características (ligadas a la locución "Cada palabra / detalle / historia")
  const f = [vo("p3").start - T0 - 0.1, vo("p4").start - T0 - 0.1, vo("p5").start - T0 - 0.1];
  const feats = [p.copy.feature1, p.copy.feature2, p.copy.feature3];
  const outs = [f[1] - 0.25, f[2] - 0.25, end - 0.22];

  if (blackout) return <AbsoluteFill style={{ background: "#000" }} />;

  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 70% at 55% 42%, #111114 0%, #050506 65%, #020203 100%)" }}>
      <ProductPlate
        shot={{ ...cam, scale: cam.scale * (1 + kick * 0.035) }}
        light={{
          exposure: 0.98 + kick * 0.22,
          contrast: 1.14,
          blur: focusPull * 10,
          shade: { angle: 90, strength: 0.55, stop: 58 },
          rims: [
            { name: "derecha", color: p.accent, opacity: 0.8, glow: 16 },
            { name: "superior", color: "#ffffff", opacity: 0.45 },
          ],
          sweep: { progress: k(t, [start + 0.05, stop], [0, 1], EASE.sweep), angle: shotDef.sweepAngle, width: 11, opacity: 0.9 },
        }}
      />
      {/* piso oscuro para la tipografía: el detalle vive arriba, el texto abajo */}
      <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(2,2,3,0.97) 0%, rgba(2,2,3,0.9) 26%, rgba(2,2,3,0.55) 42%, rgba(2,2,3,0) 58%)" }} />
      {/* contador técnico del plano */}
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 30, display: "flex", gap: 18, alignItems: "center" }}>
        <div style={{ width: 10, height: 10, borderRadius: 5, background: p.accent, opacity: 0.9 }} />
        <div style={{ ...TYPE.label, fontSize: 22, color: "rgba(242,242,238,0.6)" }}>
          {String(i + 1).padStart(2, "0")} / {String(DETAIL_SHOTS.length).padStart(2, "0")} · {shotDef.label}
        </div>
      </div>

      {/* patrón cardioide junto a la segunda característica */}
      <div
        style={{
          position: "absolute",
          left: SAFE.right - 230,
          top: 1150 - 250,
          width: 230,
          height: 230,
          borderRadius: 115,
          background: "radial-gradient(circle, rgba(2,2,3,0.82) 0%, rgba(2,2,3,0.6) 55%, rgba(2,2,3,0) 72%)",
        }}
      >
        <Cardioid t={t} at={f[1] + 0.05} size={230} color={p.accent} outAt={outs[1]} />
      </div>

      <div style={{ position: "absolute", left: SAFE.left, top: 1150, width: SAFE.right - SAFE.left }}>
        {feats.map((txt, n) => {
          const on = t >= f[n] - 0.05 && t < outs[n] + 0.4;
          if (!on) return null;
          return (
            <div key={n} style={{ position: "absolute", left: 0, top: 0, width: "100%" }}>
              <Tag t={t} at={f[n]} out={outs[n]} style={{ color: BRAND.colors.mute, marginBottom: 18 }}>
                {String(n + 1).padStart(2, "0")} — {String(3).padStart(2, "0")}
              </Tag>
              <MaskLine t={t} inAt={f[n] + 0.04} dur={0.55} outAt={outs[n]} outDur={0.32} style={{ ...TYPE.display, fontSize: 100 }}>
                {txt}
              </MaskLine>
              <Rule t={t} at={f[n] + 0.2} dur={0.9} width={ramp(t, outs[n], outs[n] + 0.3) < 1 ? 220 : 0} color={p.accent} thickness={3} style={{ marginTop: 22, opacity: 1 - ramp(t, outs[n], outs[n] + 0.3) }} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
