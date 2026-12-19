import React from "react";
import { EASE, ramp } from "../lib/time";
import { FONTS } from "../config/brand";

/**
 * Diagrama polar cardioide (r = ½·(1 + cos θ)): representación genérica y exacta del patrón,
 * sin cifras inventadas. 0° = frente del micrófono.
 */
export const Cardioid: React.FC<{ t: number; at: number; size: number; color: string; outAt?: number }> = ({ t, at, size, color, outAt }) => {
  const p = ramp(t, at, at + 1.1, EASE.dolly);
  const grid = ramp(t, at - 0.1, at + 0.5, EASE.out);
  const out = outAt !== undefined ? ramp(t, outAt, outAt + 0.35, EASE.in) : 0;
  if (grid <= 0 || out >= 1) return null;
  const c = size / 2;
  const R = size * 0.46;
  const pts: string[] = [];
  const N = 240;
  for (let i = 0; i <= N; i++) {
    const th = (i / N) * Math.PI * 2;
    const r = 0.5 * (1 + Math.cos(th)) * R;
    // 0° hacia arriba
    const x = c + r * Math.sin(th);
    const y = c - r * Math.cos(th);
    pts.push(`${x.toFixed(2)},${y.toFixed(2)}`);
  }
  const len = 2600;
  return (
    <svg width={size} height={size} style={{ overflow: "visible", opacity: 1 - out }}>
      <g opacity={0.55 * grid} stroke="rgba(242,242,238,0.5)" fill="none" strokeWidth={1}>
        {[0.25, 0.5, 0.75, 1].map((f) => (
          <circle key={f} cx={c} cy={c} r={R * f} strokeDasharray={f === 1 ? undefined : "3 7"} />
        ))}
        <line x1={c} y1={c - R - 14} x2={c} y2={c + R + 14} />
        <line x1={c - R - 14} y1={c} x2={c + R + 14} y2={c} />
      </g>
      <polyline
        points={pts.join(" ")}
        fill={color}
        fillOpacity={0.1 * p}
        stroke={color}
        strokeWidth={3}
        strokeLinejoin="round"
        strokeDasharray={len}
        strokeDashoffset={len * (1 - p)}
        style={{ filter: `drop-shadow(0 0 10px ${color})` }}
      />
      <text x={c} y={c - R - 26} textAnchor="middle" fill="rgba(242,242,238,0.75)" fontFamily={FONTS.mono} fontSize={20} letterSpacing="0.1em" opacity={grid}>
        0°
      </text>
      <text x={c} y={c + R + 44} textAnchor="middle" fill="rgba(242,242,238,0.45)" fontFamily={FONTS.mono} fontSize={20} letterSpacing="0.1em" opacity={grid}>
        180°
      </text>
    </svg>
  );
};
