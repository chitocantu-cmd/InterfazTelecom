import React from "react";
import { Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR, SANS, SERIF } from "./estilo";
import { Estrella } from "./Estrella";

const lim = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const suave = Easing.bezier(0.22, 0.8, 0.28, 1);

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

/** La misma frase, que aparece palabra por palabra y se despide con calma. */
export const FraseViva: React.FC<{ lineas: string[]; top: number; en: number; sale: number; size?: number; color?: string; sombra?: string }> = ({ lineas, top, en, sale, size = 88, color = COLOR.crema, sombra = "rgba(40,18,30,.45)" }) => {
  const { fps } = useVideoConfig();
  const s = useCurrentFrame() / fps;
  if (s < en || s > sale + 0.45) return null;
  const fuera = interpolate(s, [sale, sale + 0.42], [1, 0], { ...lim, easing: Easing.inOut(Easing.sin) });
  let k = 0;
  return (
    <div style={{ position: "absolute", left: 30, right: 30, whiteSpace: "nowrap", top, textAlign: "center", fontFamily: SERIF, fontWeight: 700, fontSize: size, lineHeight: 1.08, letterSpacing: "-0.005em", color, opacity: fuera, textShadow: `0 2px 5px ${sombra}, 0 6px 34px ${sombra}` }}>
      {lineas.map((l) => (
        <div key={l}>
          {l.split(" ").map((w, i) => {
            const t0 = en + 0.075 * k++;
            const u = interpolate(s, [t0, t0 + 0.6], [0, 1], { ...lim, easing: suave });
            return (
              <span key={i} style={{ display: "inline-block", whiteSpace: "pre", opacity: u, transform: `translateY(${(1 - u) * 26}px)` }}>
                {w + (i < l.split(" ").length - 1 ? " " : "")}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

const Sube: React.FC<{ en: number; dy?: number; dur?: number; estilo: React.CSSProperties; children: React.ReactNode }> = ({ en, dy = 22, dur = 0.8, estilo, children }) => {
  const { fps } = useVideoConfig();
  const u = interpolate(useCurrentFrame() / fps, [en, en + dur], [0, 1], { ...lim, easing: suave });
  return <div style={{ ...estilo, opacity: u, transform: `translateY(${(1 - u) * dy}px)` }}>{children}</div>;
};

/** Felicitación: la estrella de Lucía sale del chaleco de Beto, sube y abre el logotipo oficial. */
export const CierreAnimado: React.FC<{ en: number }> = ({ en }) => {
  const { fps } = useVideoConfig();
  const s = useCurrentFrame() / fps;
  if (s < en) return null;
  const v = interpolate(s, [en, en + 0.85], [0, 1], { ...lim, easing: Easing.bezier(0.45, 0.05, 0.25, 1) });
  const P0 = [612, 1500], P1 = [900, 900], P2 = [540, 300];
  const x = (1 - v) ** 2 * P0[0] + 2 * v * (1 - v) * P1[0] + v * v * P2[0];
  const y = (1 - v) ** 2 * P0[1] + 2 * v * (1 - v) * P1[1] + v * v * P2[1];
  const abre = interpolate(s, [en + 0.74, en + 1.45], [0, 1], { ...lim, easing: suave });
  const linea = { position: "absolute", left: 0, right: 0, textAlign: "center" } as const;
  const feliz = "¡FELIZ 2027!";
  return (
    <>
      <div style={{ position: "absolute", left: 270, top: 214, width: 540, clipPath: `inset(-10% ${(50 - 56 * abre).toFixed(2)}% -10% ${(50 - 56 * abre).toFixed(2)}%)`, opacity: abre > 0 ? 1 : 0 }}>
        <Img src={staticFile("marca/interfaz-logo.png")} style={{ width: 540, display: "block" }} />
      </div>
      {abre < 1 && <Estrella x={x} y={y} r={(34 + 46 * v) * (1 - abre * 0.55)} giro={-200 * (1 - v) + 120 * abre} opacity={interpolate(s, [en, en + 0.12], [0, 1], lim) * interpolate(abre, [0.12, 0.62], [1, 0], lim)} />}
      <div style={{ ...linea, top: 412, fontFamily: SERIF, fontWeight: 800, fontSize: 164, lineHeight: 1, color: COLOR.rojo, letterSpacing: "-0.01em", fontVariantNumeric: "lining-nums", whiteSpace: "pre" }}>
        {feliz.split("").map((c, i) => {
          const u = interpolate(s, [en + 1.2 + 0.035 * i, en + 1.85 + 0.035 * i], [0, 1], { ...lim, easing: Easing.bezier(0.2, 1.25, 0.35, 1) });
          return (
            <span key={i} style={{ display: "inline-block", whiteSpace: "pre", opacity: Math.min(1, u * 1.6), transform: `translateY(${(1 - u) * 46}px)` }}>
              {c}
            </span>
          );
        })}
      </div>
      <Sube en={en + 2.1} estilo={{ ...linea, top: 596, fontFamily: SERIF, fontWeight: 700, fontSize: 58, lineHeight: 1.1, color: COLOR.noche }}>
        Gracias por permitirnos
        <br />
        ser parte de tu historia
      </Sube>
      <Sube en={en + 2.95} estilo={{ ...linea, top: 752, fontFamily: SERIF, fontStyle: "italic", fontWeight: 500, fontSize: 48, lineHeight: 1, color: COLOR.tinta }}>
        Con cariño, el equipo de Interfaz
      </Sube>
      <Sube en={en + 3.5} dy={12} estilo={{ ...linea, bottom: 34, fontFamily: SANS, fontWeight: 700, fontSize: 40, lineHeight: 1, color: COLOR.rojo }}>
        interfaz.com.mx
      </Sube>
    </>
  );
};
