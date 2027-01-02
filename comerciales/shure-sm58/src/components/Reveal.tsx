import React from "react";
import { useCurrentFrame } from "remotion";
import { easeOut, lerp } from "../lib/anim";

/**
 * Revelado editorial de una línea: el texto sube desde una ventana enmascarada,
 * con entrada de opacidad y un desenfoque mínimo que se asienta (como un foco que llega).
 */
export const Reveal: React.FC<{
  at: number;
  dur?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ at, dur = 22, style, children }) => {
  const f = useCurrentFrame();
  const p = lerp(f, [at, at + dur], [0, 1], easeOut);
  return (
    <div style={{ overflow: "hidden", paddingBottom: "0.14em", marginBottom: "-0.14em", ...style }}>
      <div
        style={{
          transform: `translateY(${(1 - p) * 62}%)`,
          opacity: lerp(f, [at, at + dur * 0.7], [0, 1]),
          filter: `blur(${(1 - p) * 5}px)`,
        }}
      >
        {children}
      </div>
    </div>
  );
};
