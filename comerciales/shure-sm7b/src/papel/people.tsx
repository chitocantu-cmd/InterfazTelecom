import React from "react";
import { jit, Paper, step } from "./kit";
import { PAPEL } from "./theme";

/* =====================================================================================================
 * Personajes de papel (originales). La creadora se dibuja de perfil mirando a la derecha, en un marco local
 * de 520×980 px; el punto de la boca está en MOUTH. Las siluetas de las ventanas son sombras chinescas.
 * ===================================================================================================== */

export const MOUTH: [number, number] = [366, 380];

const R = PAPEL.room;

/**
 * La creadora. `talk` (0–1) abre la boca; `lean` inclina la cabeza hacia el micrófono (grados); `blink` cierra
 * más los ojos. Todo se mueve en pasos de stop-motion.
 */
export const Creator: React.FC<{ t: number; talk: number; lean?: number; x: number; y: number; scale: number; lit?: number }> = ({
  t,
  talk,
  lean = 0,
  x,
  y,
  scale,
  lit = 1,
}) => {
  const ts = step(t);
  const open = talk > 0 ? Math.max(0, talk * (0.35 + 0.65 * Math.abs(Math.sin(ts * 23.7) * Math.cos(ts * 9.1)))) : 0;
  const breathe = Math.sin(ts * 2.4) * 2;
  const headRot = lean + jit("head", t, 0.25);
  // posición: (x, y) es la boca en pantalla
  return (
    <div style={{ position: "absolute", left: x - MOUTH[0] * scale, top: y - MOUTH[1] * scale, width: 520 * scale, height: 980 * scale }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 520, height: 980, transformOrigin: "0 0", transform: `scale(${scale})` }}>
        {/* cuerpo: sudadera con capucha */}
        <div style={{ position: "absolute", inset: 0, transform: `translateY(${breathe}px)`, filter: "drop-shadow(0px 10px 14px rgba(4,6,20,0.45))" }}>
          <Paper w={520} h={980}>
            <path d="M150 512 C 168 470 230 452 262 470 L 268 560 L 150 600 Z" fill={R.hoodieShade} />
            <path
              d="M128 560 C 160 520 250 512 322 538 C 392 566 430 640 446 730 L 470 980 L 40 980 L 66 740 C 74 650 96 590 128 560 Z"
              fill={R.hoodie}
            />
            <path d="M300 548 C 318 600 322 650 316 700" stroke={R.hoodieShade} strokeWidth={6} fill="none" strokeLinecap="round" />
            <path d="M318 556 C 340 606 346 664 340 720" stroke={R.hoodieShade} strokeWidth={5} fill="none" strokeLinecap="round" />
            <circle cx={316} cy={706} r={7} fill={PAPEL.cream} />
            <circle cx={340} cy={726} r={7} fill={PAPEL.cream} />
            <path d="M120 760 C 160 800 250 820 330 806" stroke={R.hoodieShade} strokeWidth={7} fill="none" strokeLinecap="round" opacity={0.7} />
          </Paper>
        </div>
        {/* cuello */}
        <Paper w={520} h={980}>
          <path d="M238 420 L 306 446 L 318 560 C 290 572 250 572 226 556 Z" fill={R.skinShade} />
        </Paper>
        {/* cabeza (gira un poco alrededor del cuello) */}
        <div style={{ position: "absolute", inset: 0, transformOrigin: "270px 470px", transform: `rotate(${headRot}deg)`, filter: "drop-shadow(0px 8px 12px rgba(4,6,20,0.45))" }}>
          <Paper w={520} h={980}>
            {/* chongo */}
            <circle cx={176} cy={128} r={62} fill={R.hair} />
            <path d="M140 96 C 160 80 196 78 214 96" stroke={R.hairHi} strokeWidth={5} fill="none" strokeLinecap="round" />
            {/* cara de perfil */}
            <path
              d="M300 142 C 334 152 348 196 348 230 L 354 256 C 372 284 392 304 398 320 C 394 332 378 340 364 344 C 368 352 372 360 370 368 C 364 374 358 377 354 380 C 362 386 368 394 364 402 C 360 416 358 426 352 436 C 342 454 318 462 296 460 C 268 456 238 440 220 420 L 208 300 C 212 200 250 146 300 142 Z"
              fill={R.skin}
            />
            {/* boca abierta (hablando) */}
            {open > 0.02 ? <ellipse cx={360} cy={381} rx={7 + open * 3} ry={1.5 + open * 7} fill="#3A1418" /> : null}
            {/* labios */}
            <path d="M356 366 C 362 364 370 366 370 369 C 366 372 360 374 354 375 Z" fill="#B65A52" />
            <path d={`M354 ${386 + open * 5} C 360 ${384 + open * 5} 366 ${388 + open * 5} 364 ${396 + open * 4} C 358 ${396 + open * 4} 354 ${392 + open * 5} 352 ${389 + open * 5} Z`} fill="#B65A52" />
            {/* rubor */}
            <circle cx={318} cy={334} r={20} fill="#E2786A" opacity={0.35} />
            {/* ojo cerrado y ceja (concentrada) */}
            <path d="M306 262 Q 321 272 337 262" stroke={R.hair} strokeWidth={4.5} fill="none" strokeLinecap="round" />
            <path d="M311 268 L 306 276 M 320 271 L 318 280 M 329 269 L 331 278" stroke={R.hair} strokeWidth={3} strokeLinecap="round" />
            <path d="M302 236 Q 322 226 342 234" stroke={R.hair} strokeWidth={7} fill="none" strokeLinecap="round" />
            {/* cabello: nuca, coronilla y fleco */}
            <path
              d="M300 128 C 238 108 168 140 148 212 C 132 266 144 326 176 366 C 192 388 206 404 222 420 L 236 300 C 252 232 288 196 334 190 C 344 168 330 138 300 128 Z"
              fill={R.hair}
            />
            <path d="M330 186 C 320 200 300 214 282 222" stroke={R.hairHi} strokeWidth={4} fill="none" strokeLinecap="round" />
            <path d="M246 150 C 214 168 192 210 186 262" stroke={R.hairHi} strokeWidth={4} fill="none" strokeLinecap="round" />
            {/* audífonos: diadema y concha sobre la oreja */}
            <path d="M232 318 C 214 236 226 150 286 112" stroke={R.phones} strokeWidth={22} fill="none" strokeLinecap="round" />
            <path d="M286 112 C 300 106 318 106 330 110" stroke={R.phones} strokeWidth={18} fill="none" strokeLinecap="round" />
            <ellipse cx={236} cy={336} rx={50} ry={64} fill={R.phones} transform="rotate(-8 236 336)" />
            <ellipse cx={244} cy={336} rx={34} ry={46} fill={R.phonesPad} transform="rotate(-8 244 336)" />
            <circle cx={244} cy={336} r={9} fill={PAPEL.red} />
          </Paper>
          {/* luz de la lámpara sobre la cara */}
          <div
            style={{
              position: "absolute",
              left: 250,
              top: 160,
              width: 260,
              height: 340,
              borderRadius: "50%",
              background: `radial-gradient(circle at 70% 50%, rgba(255,200,120,${0.32 * lit}) 0%, rgba(255,200,120,0) 65%)`,
              mixBlendMode: "screen",
            }}
          />
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------------------- siluetas */

export type Pose = "talk" | "sing" | "sit" | "stand";

/**
 * Silueta de perfil (sombra chinesca) para las ventanas. Marco local 300×420, mirando a la derecha
 * (flip la voltea). `hair`: chongo, corto, gorra o largo. `phones`: audífonos.
 */
export const Silhouette: React.FC<{
  x: number;
  y: number;
  s: number;
  flip?: boolean;
  hair?: "bun" | "short" | "cap" | "long";
  phones?: boolean;
  pose?: Pose;
  t: number;
  seed: string;
  color?: string;
}> = ({ x, y, s, flip, hair = "short", phones, pose = "talk", t, seed, color = "#1A1020" }) => {
  const ts = step(t);
  const bob = pose === "sing" ? Math.sin(ts * 5) * 2 : Math.sin(ts * 3 + seed.length) * 1.2;
  const tilt = pose === "sing" ? -8 + Math.sin(ts * 2.2) * 2 : jit(seed, t, 0.6);
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} fill={color}>
      {/* torso */}
      <path d="M40 420 C 46 330 80 290 140 282 C 200 276 248 300 262 360 L 270 420 Z" />
      {pose === "sing" ? <path d="M210 310 C 250 260 262 200 250 160 L 276 150 C 296 196 282 270 236 330 Z" /> : null}
      <g transform={`translate(0 ${bob}) rotate(${tilt} 150 250)`}>
        <path d="M150 268 L 176 236 L 196 290 Z" />
        {/* cabeza de perfil */}
        <path d="M150 90 C 200 88 226 120 228 152 L 238 172 C 244 182 240 186 232 188 L 234 204 C 236 212 230 214 226 214 L 228 228 C 226 244 208 254 186 254 C 160 254 128 244 112 220 C 96 194 96 140 112 116 C 122 100 134 92 150 90 Z" />
        {hair === "bun" ? <circle cx={112} cy={86} r={32} /> : null}
        {hair === "cap" ? <path d="M104 116 C 108 76 150 62 190 72 C 214 78 228 96 232 116 L 268 120 L 266 130 L 104 130 Z" /> : null}
        {hair === "long" ? <path d="M112 110 C 80 150 74 240 92 300 L 150 300 C 128 250 126 190 140 150 Z" /> : null}
        {hair === "short" ? <path d="M108 128 C 108 88 150 70 192 80 C 210 86 222 98 226 114 C 190 104 150 110 126 140 Z" /> : null}
        {phones ? (
          <g>
            <path d="M126 170 C 116 120 140 74 196 70" stroke={color} strokeWidth={14} fill="none" />
            <ellipse cx={134} cy={176} rx={30} ry={38} />
          </g>
        ) : null}
      </g>
    </g>
  );
};
