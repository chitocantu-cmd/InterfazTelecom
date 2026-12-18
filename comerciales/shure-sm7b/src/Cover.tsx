import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Grain, Haze, SafeZones, Vignette } from "./components/Atmosphere";
import { ProductPlate } from "./components/ProductPlate";
import { TYPE } from "./components/Type";
import { BRAND, FONTS } from "./config/brand";
import { CommercialProps } from "./config/schema";
import "./lib/fonts";
import { HERO_LIGHT } from "./scenes/S05Hero";

/**
 * Portada para Instagram Reels (1080×1920). Todo lo importante queda dentro del recorte central 3:4
 * (1080×1440, y 240–1680) que Instagram usa en la cuadrícula del perfil, y también dentro del 4:5.
 */
export const Cover: React.FC<CommercialProps> = (p) => {
  const logo = BRAND.logo.onBlack;
  const logoW = 340;
  return (
    <AbsoluteFill style={{ background: "#020203" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 72% 40% at 50% 47%, #1e1e23 0%, #0b0b0e 48%, #030304 78%)" }} />
      <Haze opacity={0.5} angle={108} x={66} />
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1080,
          top: 1010,
          display: "flex",
          justifyContent: "center",
          fontFamily: FONTS.display,
          fontStretch: "62%",
          fontWeight: 800,
          fontSize: 440,
          lineHeight: 0.8,
          letterSpacing: "-0.02em",
          backgroundImage: "linear-gradient(176deg, #FAFAF7 0%, #C9CACC 30%, #7E8084 52%, #D7D8DA 70%, #6A6C70 100%)",
          WebkitBackgroundClip: "text",
          color: "transparent",
        }}
      >
        {p.copy.heroWord}
      </div>
      <ProductPlate
        shot={{ plate: "lateral", focus: [1500, 1450], at: [540, 860], scale: 0.4 }}
        light={{ ...HERO_LIGHT(p.accent), exposure: 1.02, sweep: { progress: 0.52, angle: 72, width: 12, opacity: 0.8 } }}
      />
      <div style={{ position: "absolute", left: 80, top: 300, width: 920 }}>
        <div style={{ ...TYPE.display, fontSize: 92, lineHeight: 0.92 }}>
          {p.copy.opening.replace(/\.+$/, "")}
          <span style={{ color: p.accent }}>…</span>
        </div>
        <div style={{ ...TYPE.display, fontSize: 92, lineHeight: 0.92, marginTop: 8 }}>
          {p.copy.reveal.replace(/\.$/, "")}
          <span style={{ color: p.accent }}>.</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: 80, top: 1430, width: 920, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ ...TYPE.label, fontSize: 26, color: "rgba(242,242,238,0.8)" }}>
          {p.copy.productBrand} <span style={{ color: p.accent }}>·</span> {p.copy.productModel}
          {p.price.show ? (
            <>
              {" "}
              <span style={{ color: p.accent }}>·</span> {p.price.amount} {p.price.currency}
            </>
          ) : null}
        </div>
        <Img src={staticFile(logo.src)} style={{ width: logoW, height: (logoW * logo.h) / logo.w, mixBlendMode: "screen" }} />
      </div>
      <Vignette strength={0.5} />
      <Grain opacity={0.06} />
      {p.version.showSafeZones ? <SafeZones /> : null}
    </AbsoluteFill>
  );
};
