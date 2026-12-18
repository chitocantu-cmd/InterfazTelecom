import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { MaskLine, TYPE } from "../components/Type";
import { BRAND, SAFE } from "../config/brand";
import { CONTEXTS } from "../config/product";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";

const T0 = TL.scenes.create.from;
const T1 = TL.scenes.create.to;
const W = 1080;
const H = 1920;

type Ctx = (typeof CONTEXTS)[number];

/** Encuadre vertical de una foto horizontal/cuadrada: el foco queda en el centro horizontal, sin dejar bordes. */
const ContextShot: React.FC<{ c: Ctx; zoom: number; dx: number; dy: number; flash: number; blur: number }> = ({ c, zoom, dx, dy, flash, blur }) => {
  const s = (H / c.h) * c.scale * zoom;
  const w = c.w * s;
  const h = c.h * s;
  let left = W / 2 - c.focus[0] * s + dx;
  let top = H * 0.42 - c.focus[1] * s + dy;
  left = Math.min(0, Math.max(W - w, left));
  top = Math.min(0, Math.max(H - h, top));
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(c.src)}
        style={{
          position: "absolute",
          left,
          top,
          width: w,
          height: h,
          // gradación común: carbón, contraste alto, color casi monocromo; la marca pone el rojo
          filter: `saturate(0.28) contrast(1.2) brightness(${(0.74 + flash * 0.35) * c.exposure}) blur(${blur}px)`,
        }}
      />
      {/* tono frío-neutro en sombras para unificar fotos de distinta temperatura */}
      <AbsoluteFill style={{ background: "#0d0e12", mixBlendMode: "color", opacity: 0.35 }} />
      <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(2,2,3,0.96) 0%, rgba(2,2,3,0.84) 32%, rgba(2,2,3,0.5) 47%, rgba(2,2,3,0.0) 62%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(2,2,3,0.6) 0%, rgba(2,2,3,0) 20%)" }} />
    </AbsoluteFill>
  );
};

/**
 * ESCENA 04 — HECHO PARA CREAR (0:11–0:17)
 * Cuatro contextos reales con el SM7B (podcast, voz, streaming, contenido). Continuidad: un avance de cámara
 * que nunca se detiene a través de los cortes, la misma gradación y una cortina de luz (blanca con borde rojo)
 * que cruza el cuadro en cada corte, a tiempo con el bombo. El texto se apila en paralaje sobre las fotos.
 */
export const S04Create: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const cuts = TL.cuts.create.map((c) => c - T0);
  const end = T1 - T0;
  const blackout = t >= end - 0.08;
  const WIPE = 0.2;

  const idx = (time: number) => {
    let n = 0;
    cuts.forEach((c, j) => {
      if (time >= c) n = j;
    });
    return n;
  };
  const cur = idx(t);
  const nextCut = cuts[cur + 1];
  const inWipe = nextCut !== undefined && t >= nextCut - WIPE && t < nextCut;
  const wipeP = inWipe ? k(t, [nextCut - WIPE, nextCut], [0, 1], EASE.sweep) : 0;

  // avance continuo de cámara a través de todo el montaje
  const globalZoom = k(t, [0, end], [1.03, 1.17], EASE.linear);
  const shotFor = (n: number) => {
    const c = CONTEXTS[n];
    const st = cuts[n];
    const local = t - st;
    const flash = 1 - ramp(local, 0, 0.22, EASE.out);
    return (
      <ContextShot
        key={c.id}
        c={c}
        zoom={globalZoom * (1 + flash * 0.05)}
        dx={k(t, [st, st + 2], [26, -26], EASE.linear) * (n % 2 ? -1 : 1)}
        dy={0}
        flash={st === 0 ? flash * 0.6 : flash * 0.25}
        blur={0}
      />
    );
  };

  const lines = [p.copy.create1, p.copy.create2, p.copy.create3];
  const lineAt = [cuts[0] + 0.06, cuts[1] + 0.05, cuts[2] + 0.05];
  const parallax = k(t, [0, end], [30, -40], EASE.linear);

  if (blackout) return <AbsoluteFill style={{ background: "#000" }} />;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {shotFor(cur)}
      {inWipe ? (
        <>
          <AbsoluteFill style={{ clipPath: `inset(0 ${100 - wipeP * 100}% 0 0)` }}>{shotFor(cur + 1)}</AbsoluteFill>
          {/* cortina de luz */}
          <div
            style={{
              position: "absolute",
              top: 0,
              left: wipeP * W - 60,
              width: 120,
              height: H,
              background: `linear-gradient(90deg, rgba(229,9,20,0) 0%, ${p.accent} 30%, #ffffff 50%, ${BRAND.colors.redLight} 70%, rgba(229,9,20,0) 100%)`,
              filter: "blur(10px)",
              mixBlendMode: "screen",
              opacity: 0.9,
            }}
          />
          <div style={{ position: "absolute", top: 0, left: wipeP * W - 2, width: 4, height: H, background: "#fff", opacity: 0.85 }} />
        </>
      ) : null}

      {/* etiqueta del contexto */}
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 30, display: "flex", gap: 18, alignItems: "center" }}>
        <div style={{ width: 10, height: 10, borderRadius: 5, background: p.accent }} />
        {CONTEXTS.map((c, n) =>
          n === cur ? (
            <MaskLine key={c.id} t={t} inAt={cuts[n] + 0.02} dur={0.35} style={{ ...TYPE.label, fontSize: 24, color: "rgba(242,242,238,0.82)" }}>
              {String(n + 1).padStart(2, "0")} · {c.label}
            </MaskLine>
          ) : null,
        )}
      </div>

      {/* texto apilado: la línea vigente en blanco, las anteriores se quedan como eco */}
      <div style={{ position: "absolute", left: SAFE.left, top: 1010 + parallax, width: SAFE.right - SAFE.left }}>
        {lines.map((txt, n) => {
          const active = n === Math.min(cur, 2) || cur >= 3;
          const dim = active ? 1 : 0.3;
          const last = txt.endsWith(".");
          return (
            <div key={n} style={{ height: 112, opacity: dim }}>
              <MaskLine t={t} inAt={lineAt[n]} dur={0.5} style={{ ...TYPE.display, fontSize: 116 }}>
                {last ? txt.slice(0, -1) : txt}
                {last ? <span style={{ color: p.accent }}>.</span> : null}
              </MaskLine>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
