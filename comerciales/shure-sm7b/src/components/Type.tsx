import React, { CSSProperties } from "react";
import { FONTS } from "../config/brand";
import { EASE, k, ramp } from "../lib/time";

/** Estilos tipográficos del comercial (Archivo condensada + IBM Plex Mono para etiquetas técnicas). */
export const TYPE = {
  display: {
    fontFamily: FONTS.display,
    fontStretch: "70%",
    fontWeight: 780,
    textTransform: "uppercase",
    letterSpacing: "-0.01em",
    lineHeight: 0.9,
    color: "#F2F2EE",
  } satisfies CSSProperties,
  displayWide: {
    fontFamily: FONTS.display,
    fontStretch: "100%",
    fontWeight: 600,
    textTransform: "uppercase",
    letterSpacing: "0.06em",
    lineHeight: 1.1,
    color: "#F2F2EE",
  } satisfies CSSProperties,
  body: {
    fontFamily: FONTS.display,
    fontStretch: "92%",
    fontWeight: 500,
    letterSpacing: "0.005em",
    lineHeight: 1.2,
    color: "#F2F2EE",
  } satisfies CSSProperties,
  label: {
    fontFamily: FONTS.mono,
    fontWeight: 500,
    textTransform: "uppercase",
    letterSpacing: "0.16em",
    fontSize: 24,
    lineHeight: 1.2,
    color: "rgba(242,242,238,0.72)",
  } satisfies CSSProperties,
};

/**
 * Línea que aparece desde una máscara (sube desde abajo de su propia caja) y se va por arriba.
 * `t` en segundos locales; `inAt`/`outAt` en segundos.
 */
export const MaskLine: React.FC<{
  t: number;
  inAt: number;
  outAt?: number;
  dur?: number;
  outDur?: number;
  style?: CSSProperties;
  children: React.ReactNode;
  pad?: number;
}> = ({ t, inAt, outAt, dur = 0.7, outDur = 0.45, style, children, pad = 0.18 }) => {
  const pin = ramp(t, inAt, inAt + dur, EASE.out);
  const pout = outAt !== undefined ? ramp(t, outAt, outAt + outDur, EASE.in) : 0;
  const y = (1 - pin) * 105 - pout * 105;
  if (pin <= 0 || pout >= 1) return null;
  return (
    <div style={{ overflow: "hidden", paddingTop: `${pad}em`, paddingBottom: `${pad}em`, marginTop: `-${pad}em`, marginBottom: `-${pad}em` }}>
      <div style={{ transform: `translateY(${y}%)`, ...style }}>{children}</div>
    </div>
  );
};

/** Palabras que aparecen sincronizadas con la locución (desenfoque → nitidez). */
export const SyncedWords: React.FC<{
  t: number;
  words: { text: string; at: number }[];
  style?: CSSProperties;
  wordStyle?: (i: number) => CSSProperties;
  /** índice de la palabra tras la cual se fuerza el salto de línea */
  breakAfter?: number;
}> = ({ t, words, style, wordStyle, breakAfter }) => (
  <div style={{ display: "flex", flexWrap: "wrap", columnGap: "0.24em", ...style }}>
    {words.map((w, i) => {
      const p = ramp(t, w.at, w.at + 0.42, EASE.out);
      return (
        <React.Fragment key={i}>
        <span
          style={{
            display: "inline-block",
            opacity: p,
            filter: `blur(${(1 - p) * 10}px)`,
            transform: `translateY(${(1 - p) * 0.12}em)`,
            ...(wordStyle ? wordStyle(i) : {}),
          }}
        >
          {w.text}
        </span>
        {breakAfter === i ? <span style={{ flexBasis: "100%", height: 0 }} /> : null}
        </React.Fragment>
      );
    })}
  </div>
);

/** Regla fina que se dibuja de izquierda a derecha. */
export const Rule: React.FC<{ t: number; at: number; dur?: number; width: number; color: string; thickness?: number; style?: CSSProperties }> = ({
  t,
  at,
  dur = 0.6,
  width,
  color,
  thickness = 3,
  style,
}) => <div style={{ width: width * ramp(t, at, at + dur, EASE.out), height: thickness, background: color, ...style }} />;

/** Contador que se desvanece y desplaza como etiqueta técnica (01, 02…). */
export const Tag: React.FC<{ t: number; at: number; out?: number; children: React.ReactNode; style?: CSSProperties }> = ({ t, at, out, children, style }) => {
  const o = out !== undefined ? k(t, [at, at + 0.35, out, out + 0.3], [0, 1, 1, 0], EASE.out) : ramp(t, at, at + 0.35);
  return <div style={{ ...TYPE.label, opacity: o, transform: `translateX(${(1 - Math.min(1, o * 1.2)) * -14}px)`, ...style }}>{children}</div>;
};
