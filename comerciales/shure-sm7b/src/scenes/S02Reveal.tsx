import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Haze } from "../components/Atmosphere";
import { lerpShot, ProductPlate } from "../components/ProductPlate";
import { MaskLine, Rule, TYPE } from "../components/Type";
import { BRAND, SAFE } from "../config/brand";
import { Shot } from "../config/product";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";

const T0 = TL.scenes.reveal.from;

/**
 * ESCENA 02 — LA REVELACIÓN (0:03–0:06)
 * Golpe de graves: una luz blanca de estudio barre de derecha a izquierda y revela el micrófono real
 * mientras la cámara avanza hacia la rejilla. "TE ESCUCHAN." entra con el golpe; luego el nombre.
 */
export const S02Reveal: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS; // local (0 = 3.0 s)
  const g = (s: number) => s - T0; // global → local

  const A: Shot = { plate: "lateral", focus: [1500, 1480], at: [540, 860], scale: 0.4 };
  const B: Shot = { plate: "lateral", focus: [860, 1720], at: [560, 880], scale: 0.74 };
  const cam = lerpShot(A, B, k(t, [0, 3.0], [0, 1], EASE.dolly));

  const reveal = k(t, [0.0, 1.5], [0, 1], EASE.sweep);
  const flash = 1 - ramp(t, 0, 0.35, EASE.out); // destello del golpe
  const sweep = k(t, [1.5, 2.7], [0, 1], EASE.sweep);

  const nameAt = g(TL.sfx.nameTing);
  // salida hacia el macro de la escena 03: el foco se abre en los últimos cuadros (producto y texto)
  const exitBlur = ramp(t, 2.84, 3.0, EASE.in);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 60% at 62% 44%, #121216 0%, #060607 60%, #020203 100%)" }}>
      <Haze opacity={0.55 * (1 - ramp(t, 1.6, 3.0))} angle={100} x={70 - reveal * 30} />
      <ProductPlate
        shot={cam}
        light={{
          exposure: 0.95 + flash * 0.25,
          contrast: 1.12,
          reveal: { progress: reveal, angle: 250, softness: 18, darkExposure: 0.1 },
          shade: { angle: 90, strength: 0.6, stop: 62 },
          rims: [
            { name: "derecha", color: p.accent, opacity: 0.85, glow: 12 },
            { name: "superior", color: "#FFFFFF", opacity: 0.55 * ramp(t, 0.2, 1.4) },
            { name: "izquierda", color: "#FFFFFF", opacity: 0.25 * ramp(t, 0.8, 2.0) },
          ],
          sweep: { progress: sweep, angle: 70, width: 10, opacity: 0.85 },
          blur: exitBlur * 16,
        }}
      />
      {/* destello de exposición en el golpe */}
      <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.16, mixBlendMode: "screen" }} />

      <div style={{ position: "absolute", left: SAFE.left, top: 1200, width: SAFE.right - SAFE.left }}>
        <MaskLine t={t} inAt={0.0} dur={0.42} outAt={nameAt - 0.32} outDur={0.36} style={{ ...TYPE.display, fontSize: 168, letterSpacing: "-0.015em" }}>
          {p.copy.reveal.replace(/\.$/, "")}
          <span style={{ color: p.accent }}>{p.copy.reveal.endsWith(".") ? "." : ""}</span>
        </MaskLine>
      </div>

      <div style={{ position: "absolute", left: SAFE.left, top: 1186, width: SAFE.right - SAFE.left, filter: exitBlur ? `blur(${exitBlur * 12}px)` : undefined, opacity: 1 - exitBlur * 0.6 }}>
        <Rule t={t} at={nameAt - 0.05} width={120} color={p.accent} thickness={4} style={{ marginBottom: 26 }} />
        <MaskLine t={t} inAt={nameAt} dur={0.65} style={{ ...TYPE.label, fontSize: 30, letterSpacing: "0.42em", color: BRAND.colors.mute, marginBottom: 6 }}>
          {p.copy.productBrand}
        </MaskLine>
        <MaskLine t={t} inAt={nameAt + 0.08} dur={0.75} style={{ ...TYPE.display, fontSize: 196, letterSpacing: "0.005em" }}>
          {p.copy.productModel}
        </MaskLine>
      </div>
    </AbsoluteFill>
  );
};
