import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lerpShot, ProductPlate } from "../components/ProductPlate";
import { MaskLine, Rule, TYPE } from "../components/Type";
import { BRAND, SAFE } from "../config/brand";
import { Shot } from "../config/product";
import { CommercialProps } from "../config/schema";
import { EASE, FPS, k, ramp, TL } from "../lib/time";
import { heroShot, HERO_LIGHT } from "./S05Hero";

const T0 = TL.scenes.close.from;
const T1 = TL.scenes.close.to;

/**
 * ESCENA 06 — CIERRE COMERCIAL (0:21–0:25)
 * El micrófono del plano héroe sube y se recompone (continuidad, sin corte); entra la identidad de Interfaz
 * y los datos de compra, legibles desde 21.5 s hasta el final. 24.0 s: golpe final y destello sobre el logotipo.
 */
export const S06Close: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const end = T1 - T0;
  const stingAt = TL.sfx.hits[TL.sfx.hits.length - 1] - T0;

  const target: Shot = { plate: "lateral", focus: [1500, 1450], at: [540, 772], scale: 0.262 };
  const move = k(t, [0, 1.0], [0, 1], EASE.dolly);
  const shot = lerpShot(heroShot(T0), target, move);
  const settle = k(t, [1.0, end], [0, 1], EASE.linear);
  const finalShot: Shot = { ...shot, scale: shot.scale * (1 + settle * 0.03) };

  const sting = ramp(t, stingAt, stingAt + 0.9, EASE.out);
  const stingFlash = 1 - ramp(t, stingAt, stingAt + 0.5, EASE.out);
  const preSting = t >= stingAt ? 1 : 0;

  const logo = BRAND.logo.transparent;
  const logoW = 640;
  const logoH = (logoW * logo.h) / logo.w;
  const [h1, h2] = splitHeadline(p.copy.closeHeadline);

  return (
    <AbsoluteFill style={{ background: "#020203" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 40% at 50% 38%, #18181c 0%, #0a0a0c 50%, #030304 80%)" }} />
      <ProductPlate
        shot={finalShot}
        light={{ ...HERO_LIGHT(p.accent), exposure: 1 + stingFlash * 0.25 * preSting, sweep: { progress: sting, angle: 72, width: 12, opacity: preSting * 0.9 } }}
      />

      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 40, width: SAFE.right - SAFE.left }}>
        <MaskLine t={t} inAt={0.15} dur={0.6} style={{ ...TYPE.display, fontSize: 108 }}>
          {h1}
        </MaskLine>
        <MaskLine t={t} inAt={0.27} dur={0.6} style={{ ...TYPE.display, fontSize: 108 }}>
          {h2.endsWith(".") ? h2.slice(0, -1) : h2}
          {h2.endsWith(".") ? <span style={{ color: p.accent }}>.</span> : null}
        </MaskLine>
      </div>

      {/* identidad */}
      {/* logotipo oficial (PNG con transparencia), sin redibujar ni recolorear */}
      <div
        style={{
          position: "absolute",
          left: (1080 - logoW) / 2 - 16,
          top: 990,
          width: logoW,
          height: logoH,
          opacity: ramp(t, 0.45, 0.95),
          transform: `translateY(${(1 - ramp(t, 0.45, 1.1, EASE.out)) * 24}px) scale(${1 + stingFlash * preSting * 0.015})`,
        }}
      >
        <Img src={staticFile(logo.src)} style={{ width: "100%", height: "100%" }} />
        {/* destello del golpe final: un brillo que recorre sólo la forma del logotipo (máscara = su alfa) */}
        {preSting ? (
          <div
            style={{
              position: "absolute",
              inset: 0,
              mixBlendMode: "screen",
              background: `linear-gradient(100deg, rgba(255,255,255,0) ${sting * 140 - 34}%, rgba(255,255,255,0.75) ${sting * 140 - 17}%, rgba(255,255,255,0) ${sting * 140}%)`,
              WebkitMaskImage: `url(${staticFile(logo.src)})`,
              maskImage: `url(${staticFile(logo.src)})`,
              WebkitMaskSize: "100% 100%",
              maskSize: "100% 100%",
            }}
          />
        ) : null}
      </div>

      <div style={{ position: "absolute", left: SAFE.left, top: 1196, width: SAFE.right - SAFE.left }}>
        <Rule t={t} at={0.8} width={90} color={p.accent} thickness={3} style={{ marginBottom: 22 }} />
        <MaskLine t={t} inAt={0.85} dur={0.5} style={{ ...TYPE.body, fontSize: 38, fontWeight: 600, color: "rgba(242,242,238,0.94)" }}>
          {p.copy.available}
        </MaskLine>
        <MaskLine t={t} inAt={0.92} dur={0.5} style={{ ...TYPE.body, fontSize: 34, color: BRAND.colors.mute, marginTop: 6 }}>
          {p.copy.authorized}
        </MaskLine>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginTop: 26 }}>
          <MaskLine t={t} inAt={1.0} dur={0.55} style={{ ...TYPE.display, fontSize: 64, fontStretch: "82%", letterSpacing: "0.01em", textTransform: "none" }}>
            {p.copy.site}
          </MaskLine>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 18 }}>
          <MaskLine t={t} inAt={1.12} dur={0.55} style={{ ...TYPE.label, fontSize: 28, color: p.accent, letterSpacing: "0.14em" }}>
            WhatsApp
          </MaskLine>
          <MaskLine t={t} inAt={1.16} dur={0.55} style={{ ...TYPE.display, fontSize: 64, fontStretch: "82%", letterSpacing: "0.02em" }}>
            {p.copy.whatsapp}
          </MaskLine>
        </div>
      </div>
      <AbsoluteFill style={{ background: "#fff", opacity: stingFlash * preSting * 0.1, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

/** Divide el titular en dos líneas equilibradas. */
function splitHeadline(s: string): [string, string] {
  const w = s.split(" ");
  let best = 1;
  let bestDiff = Infinity;
  for (let i = 1; i < w.length; i++) {
    const a = w.slice(0, i).join(" ").length;
    const b = w.slice(i).join(" ").length;
    if (Math.abs(a - b) < bestDiff) {
      bestDiff = Math.abs(a - b);
      best = i;
    }
  }
  return [w.slice(0, best).join(" "), w.slice(best).join(" ")];
}
