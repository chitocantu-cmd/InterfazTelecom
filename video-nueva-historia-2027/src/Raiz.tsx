import "./estilo";
import React from "react";
import { Composition, Still } from "remotion";
import { Corto } from "./Corto";
import { Cuadro } from "./Cuadro";

export const Raiz: React.FC = () => (
  <>
    <Composition id="NuevaHistoria" component={Corto} width={1080} height={1920} fps={60} durationInFrames={1800} />
    {[1, 2, 3, 4, 5, 6].map((n) => (
      <Still key={n} id={`Cuadro-${n}`} component={Cuadro} width={1080} height={1920} defaultProps={{ n }} />
    ))}
  </>
);
