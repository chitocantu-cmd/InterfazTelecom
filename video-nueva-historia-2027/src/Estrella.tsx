import React from "react";

/** Picos de la estrella de papel de Lucía, alrededor de (0,0). */
export const picos = (r: number, giro = 0, punta = 0.42): [number, number][] =>
  Array.from({ length: 10 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5 + (giro * Math.PI) / 180;
    const q = i % 2 === 0 ? r : r * punta;
    return [q * Math.cos(a), q * Math.sin(a)];
  });

export const recorteEstrella = (x: number, y: number, r: number, giro: number) => `polygon(${picos(r, giro).map(([a, b]) => `${(x + a).toFixed(1)}px ${(y + b).toFixed(1)}px`).join(",")})`;

/** Estrella con dobleces, como la que hizo Lucía. */
export const Estrella: React.FC<{ x: number; y: number; r: number; giro?: number; opacity?: number }> = ({ x, y, r, giro = 0, opacity = 1 }) => {
  const p = picos(r, 0);
  const tono = ["#e8242c", "#b50b12"];
  return (
    <svg width={r * 3} height={r * 3} viewBox={`${-r * 1.5} ${-r * 1.5} ${r * 3} ${r * 3}`} style={{ position: "absolute", left: x - r * 1.5, top: y - r * 1.5, opacity, filter: `drop-shadow(0 ${r * 0.06}px ${r * 0.1}px rgba(90,20,10,.35))` }}>
      <g transform={`rotate(${giro})`}>
        {p.map((a, i) => {
          const b = p[(i + 1) % 10];
          return <polygon key={i} points={`0,0 ${a.join(",")} ${b.join(",")}`} fill={tono[i % 2]} stroke={tono[i % 2]} strokeWidth={r * 0.012} strokeLinejoin="round" />;
        })}
      </g>
    </svg>
  );
};
