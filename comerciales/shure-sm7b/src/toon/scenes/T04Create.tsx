import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { CONTEXTS } from "../../config/product";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, k, TL } from "../../lib/time";
import { vo } from "../../lib/words";
import { CaptionBox, Halftone, Lettering, pop } from "../kit";
import { TOON, TOON_CONTEXTS } from "../theme";

const T0 = TL.scenes.create.from;
const T1 = TL.scenes.create.to;

/** Página de cómic (coordenadas de página 1080×1900). Cada viñeta = un contexto real del SM7B. */
const PANELS = [
  { x: 60, y: 230, w: 960, h: 520, cap: { x: 92, y: 628, size: 84 } },
  { x: 60, y: 780, w: 455, h: 560, cap: { x: 82, y: 1250, size: 54 } },
  { x: 545, y: 780, w: 475, h: 560, cap: { x: 567, y: 1250, size: 54 } },
  { x: 60, y: 1370, w: 960, h: 500, cap: { x: 92, y: 1752, size: 84 } },
];
const LONG = 1600; // lado largo de las fotos cartoon (tools/assets/toonify.py)
const SCREEN_C: [number, number] = [540, 760];
/** el papel se extiende más allá de la página para que nunca se vea su borde */
const BLEED = { left: -1400, top: -1400, right: "auto", bottom: "auto", width: 1080 + 2800, height: 1900 + 2800 } as const;

type Cam = { c: [number, number]; z: number };
const camFor = (n: number): Cam => {
  const P = PANELS[n];
  return { c: [P.x + P.w / 2, P.y + P.h / 2], z: Math.min(1000 / P.w, 1100 / P.h) };
};
const OVERVIEW: Cam = { c: [540, 1050], z: 0.66 };

/**
 * 04 HECHO PARA CREAR (0:11–0:17) — una sola página de cómic que la cámara recorre viñeta por viñeta
 * (podcast, grabación vocal, streaming, creación de contenido). Cada foto "aterriza" en su viñeta en el
 * corte musical y su rótulo se estampa con la voz. Al final la cámara se aleja y se ve la página completa.
 */
export const T04Create: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const cuts = TL.cuts.create.map((c) => c - T0);
  const end = T1 - T0;
  const overviewAt = end - 1.05;

  // cámara: llega a cada viñeta justo en su corte, y al final se aleja a la página completa
  const keys: { at: number; cam: Cam }[] = [
    { at: 0, cam: camFor(0) },
    ...cuts.slice(1).flatMap((c, i) => [
      { at: c - 0.32, cam: camFor(i) },
      { at: c + 0.06, cam: camFor(i + 1) },
    ]),
    { at: overviewAt, cam: camFor(3) },
    { at: overviewAt + 0.5, cam: OVERVIEW },
  ];
  let a = keys[0];
  let b = keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    if (t >= keys[i].at) {
      a = keys[i];
      b = keys[i + 1];
    }
  }
  if (t >= keys[keys.length - 1].at) a = b = keys[keys.length - 1];
  const u = a === b ? 1 : k(t, [a.at, b.at], [0, 1], EASE.dolly);
  const z = a.cam.z * Math.pow(b.cam.z / a.cam.z, u);
  const c: [number, number] = [a.cam.c[0] + (b.cam.c[0] - a.cam.c[0]) * u, a.cam.c[1] + (b.cam.c[1] - a.cam.c[1]) * u];
  const tx = SCREEN_C[0] - c[0] * z;
  const ty = SCREEN_C[1] - c[1] * z;

  const capAt = [cuts[0] + 0.06, cuts[1] + 0.05, cuts[2] + 0.05, vo("p6").start - T0 - 0.05];
  const caps = [p.copy.create1, p.copy.create2, p.copy.create3, `${p.copy.productBrand} ${p.copy.productModel}.`];

  return (
    <AbsoluteFill style={{ background: TOON.paperDeep, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1900, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${z})` }}>
        <AbsoluteFill style={{ ...BLEED, background: TOON.paper }} />
        <Halftone color={TOON.paperDeep} cell={22} dot={4.4} style={BLEED} />
        {PANELS.map((P, n) => {
          const ctx = CONTEXTS[n];
          const scale0 = LONG / Math.max(ctx.w, ctx.h);
          const iw = ctx.w * scale0;
          const ih = ctx.h * scale0;
          const land = pop(t, cuts[n], { damping: 12, stiffness: 200 });
          const shown = t >= cuts[n];
          const cover = Math.max(P.w / iw, P.h / ih) * (n === 1 ? 1.25 : 1.08);
          const s = cover * (1 + 0.25 * (1 - Math.min(land, 1))) * (1 + 0.04 * k(t, [cuts[n], end], [0, 1], EASE.linear));
          const fx = ctx.focus[0] * scale0;
          const fy = ctx.focus[1] * scale0;
          let left = P.w / 2 - fx * s;
          let top = P.h * 0.45 - fy * s;
          left = Math.min(0, Math.max(P.w - iw * s, left));
          top = Math.min(0, Math.max(P.h - ih * s, top));
          const capIn = pop(t, capAt[n], { damping: 9, stiffness: 220 });
          return (
            <React.Fragment key={ctx.id}>
              <div style={{ position: "absolute", left: P.x + 14, top: P.y + 14, width: P.w, height: P.h, background: TOON.ink }} />
              <div style={{ position: "absolute", left: P.x, top: P.y, width: P.w, height: P.h, background: TOON.paper, border: `${TOON.line}px solid ${TOON.ink}`, overflow: "hidden" }}>
                {shown ? (
                  <Img
                    src={staticFile(TOON_CONTEXTS[ctx.id])}
                    style={{ position: "absolute", left: left - TOON.line, top: top - TOON.line, width: iw * s, height: ih * s, opacity: Math.min(1, land * 3) }}
                  />
                ) : (
                  <Halftone color={p.accent} cell={18} dot={3.6} opacity={0.35} />
                )}
                {/* destello de entrada */}
                {shown ? <AbsoluteFill style={{ background: TOON.paper, opacity: Math.max(0, 1 - (t - cuts[n]) / 0.12) }} /> : null}
              </div>
              {capIn > 0 ? (
                <div style={{ position: "absolute", left: P.cap.x, top: P.cap.y, transformOrigin: "0% 100%", transform: `scale(${capIn}) rotate(${n % 2 ? 2 : -2}deg)` }}>
                  <CaptionBox shadow={p.accent} pad={`${P.cap.size * 0.16}px ${P.cap.size * 0.3}px ${P.cap.size * 0.06}px`} style={{ borderWidth: Math.max(5, P.cap.size * 0.09) }}>
                    <Lettering size={P.cap.size} fill={TOON.ink} stroke={TOON.ink} strokeW={0}>
                      {caps[n].replace(/\.$/, "")}
                      <span style={{ color: p.accent }}>{caps[n].endsWith(".") ? "." : ""}</span>
                    </Lettering>
                  </CaptionBox>
                </div>
              ) : null}
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
