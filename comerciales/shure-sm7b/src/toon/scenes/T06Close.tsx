import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lerpShot } from "../../components/ProductPlate";
import { BRAND } from "../../config/brand";
import { Shot } from "../../config/product";
import { CommercialProps } from "../../config/schema";
import { EASE, FPS, k, TL } from "../../lib/time";
import { Bubble, Burst, CaptionBox, Halftone, pop, Sunburst, ToonPlate, Twinkle } from "../kit";
import { LETTER, TOON } from "../theme";
import { TOON_HERO_SHOT } from "./T05Hero";

const T0 = TL.scenes.close.from;

const LOGO_TOP = 968;
const CLOSE_SHOT: Shot = { plate: "lateral", focus: [1500, 1450], at: [540, 372], scale: 0.26 };

/**
 * 06 CIERRE (0:21–0:25) — los rayos se recogen en un círculo y el micrófono sube a su lugar (mismo
 * encuadre que el hero, sin corte). El SM7B "dice" el titular en un globo; entran el logotipo oficial de
 * Interfaz y los datos de compra, legibles desde 0:21.9 hasta el final. En 0:24 el "¡ta-dá!" final.
 */
export const T06Close: React.FC<{ p: CommercialProps }> = ({ p }) => {
  const t = useCurrentFrame() / FPS;
  const sting = TL.sfx.hits[TL.sfx.hits.length - 1] - T0;
  const move = k(t, [0, 0.6], [0, 1], EASE.dolly);
  const shot = lerpShot(TOON_HERO_SHOT, CLOSE_SHOT, move);
  const swing = 1.6 * Math.sin(t * 4) * Math.exp(-t * 0.8) + (t > sting ? 3 * Math.sin((t - sting) * 7) * Math.exp(-(t - sting) * 2) : 0);
  const iris = k(t, [0, 0.55], [1500, 0], EASE.in);

  const bubble = pop(t, 0.15, { damping: 10 });
  const logoIn = pop(t, 0.45, { damping: 10 });
  const info = pop(t, 0.8, { damping: 12, stiffness: 200 });
  const ta = pop(t, sting, { damping: 7, stiffness: 200 });
  const logoBounce = t > sting ? 1 + 0.08 * Math.sin((t - sting) * 18) * Math.exp(-(t - sting) * 5) : 1;

  const logo = BRAND.logo.transparent;
  const logoW = 600;
  const logoH = (logoW * logo.h) / logo.w;
  const words = p.copy.closeHeadline.split(" ");
  const half = Math.ceil(words.length / 2) + 1;
  const lines = [words.slice(0, half).join(" "), words.slice(half).join(" ")];

  return (
    <AbsoluteFill style={{ background: TOON.paper, overflow: "hidden" }}>
      <Halftone color={p.accent} cell={22} dot={4.2} opacity={0.22} fade="linear-gradient(to bottom, black 0%, transparent 55%)" />
      {/* los rayos del hero se recogen en un círculo */}
      {iris > 0 ? (
        <AbsoluteFill style={{ clipPath: `circle(${iris}px at 540px 420px)` }}>
          <Sunburst a={p.accent} b={TOON.redDeep} rot={-(t + 4) * 10} cy={22} rays={26} style={{ inset: -60 }} />
        </AbsoluteFill>
      ) : null}

      <ToonPlate shot={shot} sticker shadow={{ dx: 16, dy: 16, color: TOON.ink }} swing={swing} />

      {/* "¡ta-dá!" final: estallido detrás del logotipo (y detrás del globo y los datos) */}
      {ta > 0 ? (
        <div style={{ position: "absolute", left: 540 - 250, top: LOGO_TOP + logoH / 2 - 250, transform: `scale(${ta}) rotate(${t * 20}deg)` }}>
          <Burst r={230} points={18} inner={0.8} fill={TOON.white} />
        </div>
      ) : null}

      {/* el titular, dicho por el micrófono */}
      {bubble > 0 ? (
        <div style={{ position: "absolute", left: 90, top: 636, transformOrigin: "15% 0%", transform: `scale(${bubble})` }}>
          <Bubble w={900} h={290} tail={{ x: 150, to: [130, -150], side: "top" }}>
            <div style={{ ...LETTER.comic, fontSize: 104, color: TOON.ink, lineHeight: 0.98 }}>
              <div>{lines[0]}</div>
              <div>
                {lines[1].replace(/\.$/, "")}
                <span style={{ color: p.accent }}>{lines[1].endsWith(".") ? "." : ""}</span>
              </div>
            </div>
          </Bubble>
        </div>
      ) : null}

      {/* logotipo oficial, con estallido en el golpe final */}
      <div style={{ position: "absolute", left: (1080 - logoW) / 2, top: LOGO_TOP, width: logoW, height: logoH, transform: `scale(${logoIn * logoBounce})` }}>
        <Img src={staticFile(logo.src)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
        {ta > 0
          ? [
              [-60, -40, 60, 0],
              [logoW + 10, -10, 46, 0.06],
              [logoW - 40, logoH + 10, 38, 0.1],
              [10, logoH + 6, 34, 0.14],
            ].map(([x, y, s, d], i) => (
              <Twinkle key={i} size={s} style={{ position: "absolute", left: x, top: y, transform: `scale(${pop(t, sting + d, { damping: 7 })}) rotate(${t * 90}deg)` }} />
            ))
          : null}
      </div>

      {/* datos de compra */}
      <div style={{ position: "absolute", left: 80, top: 1214, transformOrigin: "0% 0%", transform: `scale(${info})` }}>
        <CaptionBox shadow={p.accent} pad="16px 28px 18px" style={{ width: 846, boxSizing: "border-box" }}>
          <div style={{ ...LETTER.info, fontSize: 38, fontWeight: 800, color: TOON.ink }}>{p.copy.available}</div>
          <div style={{ ...LETTER.info, fontSize: 31, fontWeight: 600, color: TOON.gray }}>{p.copy.authorized}</div>
          <div style={{ height: 3, background: TOON.ink, margin: "12px 0 10px", width: 120 }} />
          <div style={{ ...LETTER.info, fontSize: 58, fontWeight: 900, fontStretch: "82%", color: TOON.ink, lineHeight: 1.05 }}>{p.copy.site}</div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 16, marginTop: 4 }}>
            <span style={{ ...LETTER.label, fontSize: 24, color: p.accent, fontWeight: 500 }}>WhatsApp</span>
            <span style={{ ...LETTER.info, fontSize: 58, fontWeight: 900, fontStretch: "82%", color: TOON.ink, lineHeight: 1.05 }}>{p.copy.whatsapp}</span>
          </div>
        </CaptionBox>
      </div>
    </AbsoluteFill>
  );
};
