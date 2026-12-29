import React from "react";
import { Img, staticFile } from "remotion";
import { COLOR, SANS, SERIF } from "./estilo";

/** Frase de la historia: serif de cuento, en el cielo de cada escena. */
export const Frase: React.FC<{ lineas: string[]; top: number; size?: number; color?: string; sombra?: string }> = ({
  lineas,
  top,
  size = 88,
  color = COLOR.crema,
  sombra = "rgba(40,18,30,.45)",
}) => (
  <div
    style={{
      position: "absolute",
      left: 30,
      right: 30,
      whiteSpace: "nowrap",
      top,
      textAlign: "center",
      fontFamily: SERIF,
      fontWeight: 700,
      fontSize: size,
      lineHeight: 1.08,
      letterSpacing: "-0.005em",
      color,
      textShadow: `0 2px 5px ${sombra}, 0 6px 34px ${sombra}`,
    }}
  >
    {lineas.map((l) => (
      <div key={l}>{l}</div>
    ))}
  </div>
);

/** Cierre: logotipo oficial, felicitación y firma. */
export const Cierre: React.FC = () => (
  <>
    <Img src={staticFile("marca/interfaz-logo.png")} style={{ position: "absolute", left: 270, top: 214, width: 540 }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 412, textAlign: "center", fontFamily: SERIF, fontWeight: 800, fontSize: 164, lineHeight: 1, color: COLOR.rojo, letterSpacing: "-0.01em", fontVariantNumeric: "lining-nums" }}>
      ¡FELIZ 2027!
    </div>
    <div style={{ position: "absolute", left: 60, right: 60, top: 596, textAlign: "center", fontFamily: SERIF, fontWeight: 700, fontSize: 58, lineHeight: 1.1, color: COLOR.noche }}>
      Gracias por permitirnos
      <br />
      ser parte de tu historia
    </div>
    <div style={{ position: "absolute", left: 60, right: 60, top: 752, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 48, lineHeight: 1, color: COLOR.tinta }}>
      Con cariño, el equipo de Interfaz
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 34, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 40, lineHeight: 1, color: COLOR.rojo }}>
      interfaz.com.mx
    </div>
  </>
);
