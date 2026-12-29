import "./estilo";
import React from "react";
import { Still } from "remotion";
import { Cuadro } from "./Cuadro";

export const Raiz: React.FC = () => (
  <>
    {[1, 2, 3, 4, 5, 6].map((n) => (
      <Still key={n} id={`Cuadro-${n}`} component={Cuadro} width={1080} height={1920} defaultProps={{ n }} />
    ))}
  </>
);
