import React, { useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

const FUENTES = [
  ["Bebas Neue", "fonts/BebasNeue.woff2", "400"],
  ["Barlow Condensed", "fonts/BarlowCondensed-600.woff2", "600"],
  ["Barlow Condensed", "fonts/BarlowCondensed-700.woff2", "700"],
] as const;
let fuentes: Promise<unknown> | null = null;
const cargaFuentes = () =>
  (fuentes ??= Promise.all(
    FUENTES.map(async ([familia, archivo, weight]) => {
      const f = new FontFace(familia, `url(${staticFile(archivo)}) format("woff2")`, { weight });
      document.fonts.add(await f.load());
    }),
  ));

const TITULAR = "'Bebas Neue'";
const TEXTO = "'Barlow Condensed'";
const ORO = "linear-gradient(180deg,#FFF9E3 6%,#FFE08A 24%,#F7B53A 44%,#B9670D 53%,#FFC74F 60%,#FFF1BE 78%,#E09A28 96%)";
const BLANCO = "linear-gradient(180deg,#FFFFFF 30%,#FFF3DC 62%,#FFD79A 100%)";
const seg = (t: number, a: number, b: number, e = Easing.out(Easing.cubic)) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

type LineaProps = {
  texto: string;
  /** Centro horizontal y línea base, en píxeles. */
  x?: number;
  y: number;
  tam: number;
  t0: number;
  t1: number;
  fuente?: string;
  peso?: number;
  color?: string;
  /** Profundidad del canto, en píxeles. */
  canto?: number;
  paso?: number;
  espacio?: number;
  /** Momentos en que un brillo recorre las letras. */
  brillos?: number[];
};

/** Titular metálico: cada letra gira desde el fondo, llega al rojo blanco y se enfría. */
const Linea: React.FC<LineaProps> = ({ texto, x = 540, y, tam, t0, t1, fuente = TITULAR, peso = 400, color = BLANCO, canto = 0, paso = 0.028, espacio = 0, brillos = [] }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  if (t < t0 - 0.05 || t > t1 + 0.6) return null;
  const sale = seg(t, t1, t1 + 0.32, Easing.in(Easing.quad));
  const letras = Array.from(texto);
  const base: React.CSSProperties = { fontFamily: fuente, fontWeight: peso, fontSize: tam, letterSpacing: espacio, lineHeight: 1.2, whiteSpace: "pre", display: "flex", justifyContent: "center" };
  const capa = (estilo: (calor: number) => React.CSSProperties, fx: React.CSSProperties = {}) => (
    <div style={{ ...base, position: "absolute", inset: 0, ...fx }}>
      {letras.map((c, i) => {
        const k = seg(t, t0 + i * paso, t0 + i * paso + 0.55, Easing.out(Easing.exp));
        const calor = 1 - seg(t, t0 + i * paso + 0.05, t0 + i * paso + 0.75);
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: Math.min(1, k * 1.6),
              transform: `translateY(${(1 - k) * tam * 0.55}px) rotateX(${(1 - k) * -78}deg) scale(${1 + (1 - k) * 0.18})`,
              transformOrigin: "50% 80%",
              filter: k < 0.985 ? `blur(${(1 - k) * 9}px)` : undefined,
              ...estilo(calor),
            }}
          >
            {c}
          </span>
        );
      })}
    </div>
  );
  const recorte: React.CSSProperties = { WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" };
  const cantos = Array.from({ length: canto }, (_, i) => `0 ${i + 1}px 0 ${i < canto * 0.35 ? "#A5560C" : i < canto * 0.7 ? "#6E2A08" : "#3E0C08"}`);
  const alto = tam * 1.2;
  return (
    <div
      style={{
        position: "absolute",
        left: x - 700,
        width: 1400,
        top: y - tam * (fuente === TITULAR ? 0.9 : 1.0), // línea base real de cada fuente
        height: alto,
        perspective: 1400,
        opacity: 1 - sale,
        transform: `translateY(${-sale * tam * 0.22}px)`,
        filter: sale > 0 ? `blur(${sale * 10}px)` : undefined,
      }}
    >
      {capa(() => ({ color: canto ? "#A5560C" : "#2A0610", textShadow: [...cantos, `0 ${canto + 4}px 10px rgba(12,0,20,.75)`, `0 ${canto + 8}px 38px rgba(12,0,20,.75)`].join(",") }))}
      {capa((q) => ({ ...recorte, backgroundImage: color, filter: `brightness(${1 + q * 0.5})` }))}
      {capa((q) => ({ color: "#FFF4DC", opacity: q * 0.85, textShadow: "0 0 22px rgba(255,170,60,.9), 0 0 60px rgba(255,90,20,.55)" }), { mixBlendMode: "screen" })}
      {brillos.map((b) => {
        const s = (t - b) / 0.75;
        if (s < 0 || s > 1) return null;
        const p = -12 + 124 * s;
        const m = `linear-gradient(105deg, transparent ${p - 9}%, #000 ${p}%, transparent ${p + 6}%)`;
        return (
          <div key={b} style={{ position: "absolute", inset: 0, WebkitMaskImage: m, maskImage: m, mixBlendMode: "screen" }}>
            {capa(() => ({ color: "#fff", textShadow: "0 0 26px rgba(255,220,150,.9)" }))}
          </div>
        );
      })}
    </div>
  );
};

/** Hilo de fibra que se tiende bajo o junto al texto y por el que corre un pulso. */
const Fibra: React.FC<{ y: number; ancho: number; t0: number; t1: number; x?: number }> = ({ y, ancho, t0, t1, x = 540 }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  if (t < t0 || t > t1 + 0.4) return null;
  const k = seg(t, t0, t0 + 0.6, Easing.out(Easing.exp));
  const f = 1 - seg(t, t1, t1 + 0.3);
  const p = (((t - t0) / 1.0) % 1) * 130 - 15;
  return (
    <div style={{ position: "absolute", left: x - (ancho / 2) * k, width: ancho * k, top: y - 2, height: 4, borderRadius: 4, opacity: f, background: "linear-gradient(90deg,rgba(229,9,20,0),#E50914 18%,#FFB020 50%,#E50914 82%,rgba(229,9,20,0))", boxShadow: "0 0 18px rgba(229,9,20,.85)" }}>
      <div style={{ position: "absolute", left: `${p}%`, top: -3, width: 90, height: 10, marginLeft: -45, borderRadius: 10, opacity: p > 0 && p < 100 ? 1 : 0, background: "radial-gradient(closest-side,#fff,rgba(120,180,255,.9) 40%,rgba(30,120,255,0))", boxShadow: "0 0 22px rgba(70,150,255,.8)" }} />
    </div>
  );
};

/** Velo oscuro que separa el texto de la imagen. */
const Velo: React.FC<{ y: number; alto: number; fuerza: number; t0: number; t1: number; tono?: string }> = ({ y, alto, fuerza, t0, t1, tono = "14,2,26" }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const o = seg(t, t0, t0 + 0.5) * (1 - seg(t, t1, t1 + 0.4));
  if (o <= 0) return null;
  return <div style={{ position: "absolute", left: -200, right: -200, top: y - alto / 2, height: alto, opacity: o * fuerza, background: `radial-gradient(closest-side, rgba(${tono},1), rgba(${tono},.72) 45%, rgba(${tono},0))` }} />;
};

const destello = (t: number, a: number) => (t < a ? Math.exp(-(a - t) / 0.04) : Math.exp(-(t - a) / 0.22));
const Destello: React.FC<{ x: number; y: number; t0: number; r?: number }> = ({ x, y, t0, r = 150 }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const k = destello(t, t0);
  if (k < 0.02) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, mixBlendMode: "screen", opacity: k, transform: `rotate(${(t - t0) * 30}deg) scale(${0.4 + 0.6 * k})` }}>
      {[0, 90].map((a) => (
        <div key={a} style={{ position: "absolute", left: -r, top: -r * 0.045, width: r * 2, height: r * 0.09, transform: `rotate(${a}deg)`, background: "radial-gradient(closest-side,#fff,rgba(255,205,120,.75) 25%,rgba(255,140,40,0))" }} />
      ))}
      <div style={{ position: "absolute", left: -r * 0.35, top: -r * 0.35, width: r * 0.7, height: r * 0.7, background: "radial-gradient(closest-side,rgba(255,240,210,.95),rgba(255,170,60,.35) 45%,rgba(255,140,40,0))" }} />
    </div>
  );
};

/** «AÑO NUEVO!» entra enorme y, al compás, se acomoda junto a «¡FELIZ». */
const FelizAnoNuevo: React.FC = () => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const suave = Easing.inOut(Easing.cubic);
  const j1 = seg(t, 17.26, 17.54, suave); // «¡FELIZ» abre lugar
  const j2 = seg(t, 17.30, 17.60, suave); // «AÑO NUEVO!» se ajusta de tamaño y se desplaza
  const j3 = seg(t, 17.44, 17.74, suave); // y sube a la misma línea
  const F = 165;
  const W1 = 1.815 * F;
  const W2 = 3.572 * F;
  const E = 0.16 * F;
  const total = W1 + E + W2;
  const x1 = interpolate(j1, [0, 1], [540, 540 - total / 2 + W1 / 2]);
  const x2 = interpolate(j2, [0, 1], [540, 540 + total / 2 - W2 / 2]);
  const s2 = interpolate(j2, [0, 1], [255 / F, 1]);
  const y2 = interpolate(j3, [0, 1], [1666, 1462]);
  const golpe = 1 + 0.05 * Math.exp(-Math.max(0, t - 15.5) * 7) * (t > 15.5 ? 1 : 0);
  return (
    <>
      <Velo y={1500} alto={560} fuerza={0.78} t0={15.2} t1={20.5} />
      <Fibra y={1408} x={225} ancho={230} t0={15.35} t1={17.15} />
      <Fibra y={1408} x={855} ancho={230} t0={15.35} t1={17.15} />
      <div style={{ position: "absolute", inset: 0, transformOrigin: "540px 1500px", transform: `scale(${golpe})` }}>
        <Linea texto="¡FELIZ" x={x1} y={1462} tam={F} t0={15.3} t1={20.5} color={ORO} canto={9} brillos={[16.4, 18.5, 19.9]} />
        <div style={{ position: "absolute", inset: 0, transformOrigin: `${x2}px ${y2}px`, transform: `scale(${s2})` }}>
          <Linea texto="AÑO NUEVO!" x={x2} y={y2} tam={F} t0={15.5} t1={20.5} color={ORO} canto={9} brillos={[16.5, 18.6, 20.0]} />
        </div>
      </div>
      <Linea texto="Nuevos retos." x={309} y={1562} tam={64} t0={17.6} t1={20.5} fuente={TEXTO} peso={600} paso={0.016} />
      <Linea texto="Grandes proyectos." x={707} y={1562} tam={64} t0={18.15} t1={20.5} fuente={TEXTO} peso={600} paso={0.016} />
      <Linea texto="Infinitas conexiones." y={1640} tam={64} t0={18.75} t1={20.5} fuente={TEXTO} peso={700} color={ORO} paso={0.016} brillos={[20.0]} />
      <Destello x={132} y={1420} t0={16.45} r={130} />
      <Destello x={905} y={1480} t0={16.9} r={170} />
      <Destello x={300} y={1345} t0={18.55} r={120} />
      <Destello x={955} y={1350} t0={19.1} r={150} />
    </>
  );
};

export const Titles: React.FC = () => {
  const [h] = useState(() => delayRender("tipografías"));
  const [listo, setListo] = useState(false);
  React.useEffect(() => {
    cargaFuentes()
      .then(() => setListo(true))
      .then(() => continueRender(h))
      .catch(cancelRender);
  }, [h]);
  if (!listo) return null;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {/* 00–04 · el año que construimos */}
      <Velo y={340} alto={460} fuerza={0.45} t0={0.7} t1={3.2} />
      <Linea texto="UN AÑO DE" y={296} tam={76} t0={0.85} t1={3.2} fuente={TEXTO} peso={700} espacio={10} paso={0.03} />
      <Linea texto="GRANDES PROYECTOS" y={424} tam={142} t0={1.4} t1={3.2} color={ORO} canto={7} brillos={[2.35]} />
      <Fibra y={462} ancho={760} t0={1.5} t1={3.15} />
      <Destello x={932} y={332} t0={2.0} r={130} />

      {/* 04–09 · gracias */}
      <Velo y={430} alto={620} fuerza={0.62} t0={4.7} t1={8.45} />
      <Linea texto="GRACIAS" y={468} tam={350} t0={4.9} t1={8.45} color={ORO} canto={12} paso={0.05} brillos={[6.1, 7.6]} />
      <Linea texto="POR CRECER CON NOSOTROS" y={584} tam={88} t0={5.5} t1={8.45} fuente={TEXTO} peso={700} paso={0.02} brillos={[7.2]} />
      <Fibra y={624} ancho={840} t0={5.8} t1={8.4} />
      <Destello x={150} y={245} t0={5.55} r={150} />
      <Destello x={912} y={300} t0={7.5} r={170} />

      {/* 15–21 · celebración */}
      <FelizAnoNuevo />

      {/* 21–28.5 · cierre de marca */}
      <Velo y={1090} alto={640} fuerza={0.42} t0={22.6} t1={28.6} tono="40,0,24" />
      <Linea texto="SIGAMOS CONECTANDO" y={996} tam={130} t0={22.75} t1={29} paso={0.022} brillos={[24.6, 27.0]} />
      <Linea texto="EL FUTURO" y={1216} tam={277} t0={23.45} t1={29} color={ORO} canto={11} paso={0.04} brillos={[24.75, 27.15]} />
      <Linea texto="Nuestros mejores deseos para este 2027" y={1312} tam={60} t0={23.95} t1={29} fuente={TEXTO} peso={600} paso={0.01} />
      <Linea texto="interfaz.com.mx" y={1442} tam={92} t0={24.25} t1={29} fuente={TEXTO} peso={700} paso={0.02} brillos={[25.6, 27.4]} />
      <Fibra y={1480} ancho={560} t0={25.3} t1={29} />
      <Destello x={870} y={1030} t0={24.0} r={170} />
      <Destello x={205} y={1090} t0={26.0} r={130} />
    </AbsoluteFill>
  );
};
