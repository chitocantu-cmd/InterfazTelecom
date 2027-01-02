import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { LightSweep } from "../components/LightSweep";
import { Reveal } from "../components/Reveal";
import { Vignette } from "../components/Finish";
import { COPY, PRODUCT } from "../config/product";
import { C, FONT } from "../config/theme";
import { easeOut, lerp } from "../lib/anim";

const MIC = staticFile("sm58/sm58_tres_cuartos.png");
const MW = 2146, MH = 1806;

/** 14–18 s · Composición final: producto, modelo, precio verificado, tienda, WhatsApp y logotipo de Interfaz. */
export const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const w = 800, h = (MH * w) / MW;
  const rise = lerp(f, [0, 45], [36, 0], easeOut);
  const drift = Math.sin(f / 22) * 3;
  const center: React.CSSProperties = { position: "absolute", left: 0, right: 0, textAlign: "center", fontFamily: FONT };
  return (
    <AbsoluteFill>
      <Img src={staticFile("sm58/fondo_cierre.jpg")} style={{ width: 1080, height: 1920, position: "absolute" }} />
      <Vignette strength={0.09} />

      {/* logotipo oficial de Interfaz (archivo del sitio, sin redibujar) */}
      <div style={{ ...center, top: 168, opacity: lerp(f, [18, 38], [0, 1]) }}>
        <Img src={staticFile("brand/interfaz-logo.png")} style={{ width: 238, height: (247 * 238) / 800 }} />
      </div>

      <div
        style={{
          position: "absolute",
          left: (1080 - w) / 2,
          top: 318 + rise + drift,
          width: w,
          height: h,
          transform: `scale(${lerp(f, [0, 60], [1.035, 1], easeOut)})`,
          filter: "drop-shadow(0 48px 38px rgba(70,48,28,0.26)) drop-shadow(0 14px 12px rgba(70,48,28,0.16))",
        }}
      >
        <Img src={MIC} style={{ width: "100%", height: "100%" }} />
        <LightSweep mask={MIC} progress={lerp(f, [26, 86], [0, 1])} angle={120} band={12} opacity={0.36} />
      </div>

      <div style={{ ...center, top: 1032 }}>
        <Reveal at={14} dur={24}>
          <div style={{ fontSize: 48, fontWeight: 500, letterSpacing: "0.16em", marginRight: "-0.16em", color: C.ink }}>
            {PRODUCT.brand} {PRODUCT.sku}
          </div>
        </Reveal>
      </div>
      <div style={{ position: "absolute", top: 1106, left: 540 - lerp(f, [22, 38], [0, 32], easeOut), width: lerp(f, [22, 38], [0, 64], easeOut), height: 3, background: C.red }} />
      <div style={{ ...center, top: 1122 }}>
        <Reveal at={26} dur={26}>
          <div style={{ color: C.ink, display: "inline-flex", alignItems: "baseline", gap: 18 }}>
            <span style={{ fontSize: 150, fontWeight: 400, letterSpacing: "-0.035em", lineHeight: 1.08 }}>{PRODUCT.price}</span>
            <span style={{ fontSize: 42, fontWeight: 500, letterSpacing: "0.1em" }}>{PRODUCT.currency}</span>
          </div>
        </Reveal>
      </div>
      <div style={{ ...center, top: 1306 }}>
        <Reveal at={36} dur={22}>
          <div style={{ fontSize: 23, fontWeight: 400, color: C.mute, letterSpacing: "0.01em", lineHeight: 1.45 }}>
            {PRODUCT.taxNote} · Precio vigente al {PRODUCT.priceCheckedOn}.
            <br />
            Sujeto a cambios y disponibilidad.
          </div>
        </Reveal>
      </div>
      <div style={{ ...center, top: 1408 }}>
        <Reveal at={46} dur={24}>
          <div style={{ fontSize: 40, fontWeight: 300, color: C.ink2 }}>{COPY.cta}</div>
        </Reveal>
      </div>
      <div style={{ ...center, top: 1464 }}>
        <Reveal at={52} dur={24}>
          <div style={{ fontSize: 54, fontWeight: 500, color: C.ink, letterSpacing: "-0.01em" }}>{PRODUCT.storeUrl}</div>
        </Reveal>
      </div>
      <div style={{ ...center, top: 1546 }}>
        <Reveal at={60} dur={24}>
          <div style={{ fontSize: 34, fontWeight: 400, color: C.ink2, display: "inline-flex", alignItems: "center", gap: 14 }}>
            <span style={{ width: 9, height: 9, borderRadius: 9, background: C.red, display: "inline-block" }} />
            WhatsApp {PRODUCT.whatsapp}
          </div>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};
