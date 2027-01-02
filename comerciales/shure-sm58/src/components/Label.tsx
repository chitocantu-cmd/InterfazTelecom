import React from "react";
import { useCurrentFrame } from "remotion";
import { C, FONT } from "../config/theme";
import { easeOut, lerp } from "../lib/anim";
import { Reveal } from "./Reveal";

/** Texto discreto de detalle: filete rojo corto que se dibuja y una línea de texto. */
export const Label: React.FC<{ text: string; dark?: boolean; at?: number; top?: number }> = ({
  text,
  dark = false,
  at = 6,
  top = 1372,
}) => {
  const f = useCurrentFrame();
  const w = lerp(f, [at, at + 14], [0, 40], easeOut);
  return (
    <div style={{ position: "absolute", left: 92, top, display: "flex", flexDirection: "column", gap: 18 }}>
      <div style={{ width: w, height: 3, background: C.red }} />
      <Reveal at={at + 4} dur={20}>
        <div
          style={{
            fontFamily: FONT,
            fontWeight: 400,
            fontSize: 43,
            letterSpacing: "-0.005em",
            color: dark ? C.warmWhite : C.ink,
            whiteSpace: "nowrap",
          }}
        >
          {text}
        </div>
      </Reveal>
    </div>
  );
};
