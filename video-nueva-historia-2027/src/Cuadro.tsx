import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Cierre, Frase } from "./Textos";

/** Acabado común: halo suave de luz, viñeta ligera. Sin partículas ni destellos añadidos. */
const Placa: React.FC<{ n: number; halo?: number; vineta?: number; filtro?: string }> = ({ n, halo = 0.22, vineta = 0.22, filtro }) => {
  const src = staticFile(`placas/cuadro-${n}.png`);
  return (
    <>
      <Img src={src} style={{ width: 1080, height: 1920, filter: filtro }} />
      <Img src={src} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, filter: "brightness(.92) contrast(1.6) blur(26px)", mixBlendMode: "screen", opacity: halo }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 62% at 50% 52%, transparent 55%, rgba(24,12,30,${vineta}) 125%)` }} />
    </>
  );
};

export const Cuadro: React.FC<{ n: number }> = ({ n }) => (
  <AbsoluteFill style={{ backgroundColor: "#14213f" }}>
    {n === 1 && (
      <>
        <Placa n={1} filtro="saturate(1.08) contrast(1.04)" />
        <Frase top={112} lineas={["Cada año comienza", "con una oportunidad"]} />
      </>
    )}
    {n === 2 && <Placa n={2} filtro="saturate(1.12) contrast(1.05)" halo={0.14} />}
    {n === 3 && (
      <>
        <Placa n={3} filtro="saturate(1.06) contrast(1.05)" />
        <Frase top={92} lineas={["Y se construye", "con grandes personas"]} />
      </>
    )}
    {n === 4 && <Placa n={4} halo={0.34} filtro="contrast(1.03)" />}
    {n === 5 && (
      <>
        <Placa n={5} halo={0.42} />
        <Frase top={118} size={75} lineas={["Que nunca nos falten motivos", "para seguir adelante"]} sombra="rgba(4,8,30,.6)" />
      </>
    )}
    {n === 6 && (
      <>
        <Placa n={6} halo={0.08} vineta={0.06} filtro="saturate(1.12) contrast(1.05)" />
        <Cierre />
      </>
    )}
  </AbsoluteFill>
);
