// Tipografía: cromo y oro con barrido de luz, dibujada en una capa que recibe el mismo brillo que el escenario.
import { W, H, cl, tr, sale, entra, mz, ritmo, M } from "./util";
type C = CanvasRenderingContext2D;
type L = { s: string; f: string; y: number; w?: number; px?: number; esp?: number; t: number; oro?: boolean; modo: "golpe" | "sube" | "abre" };
const CROMO: [number, string][] = [[0, "#ffffff"], [.3, "#d3deee"], [.5, "#7b8fb2"], [.53, "#33466b"], [.58, "#f4f8ff"], [.78, "#b9c8e0"], [1, "#7f93b8"]];
const DORADO: [number, string][] = [[0, "#fff4cf"], [.3, "#ffcf5e"], [.5, "#d0831c"], [.53, "#7a4207"], [.58, "#ffe9ad"], [.78, "#f6b541"], [1, "#c07a17"]];
const aux = typeof document !== "undefined" ? document.createElement("canvas") : (null as unknown as HTMLCanvasElement);

const linea = (c: C, l: L, t: number, sal: number, late: number) => {
  const u = t - l.t; if (u < 0) return;
  c.font = `${l.f.replace("$", "100")}`; (c as any).letterSpacing = `${(l.esp ?? 0) * 100}px`;
  const px = l.px ?? 100 * (l.w ?? 900) / c.measureText(l.s).width; const esp = (l.esp ?? 0) * px;
  const a = aux.getContext("2d")!; const hh = Math.ceil(px * 1.5); aux.width = W; aux.height = hh; const base = px * 1.12;
  a.font = l.f.replace("$", String(px)); a.textBaseline = "alphabetic"; (a as any).letterSpacing = "0px";
  // letra por letra
  const an = [...l.s].map((_, i) => { (a as any).letterSpacing = `${esp}px`; return a.measureText(l.s.slice(0, i)).width; }); (a as any).letterSpacing = `${esp}px`; const tot = a.measureText(l.s).width - esp; (a as any).letterSpacing = "0px";
  const n = l.s.length; const g = a.createLinearGradient(0, base - px * .7, 0, base + px * .04); for (const [p, k] of l.oro ? DORADO : CROMO) g.addColorStop(p, k); a.fillStyle = g;
  for (let i = 0; i < n; i++) {
    const d = l.modo === "golpe" ? 0 : Math.abs(i - (l.modo === "abre" ? n / 2 : 0)) * .014, v = sale(cl((u - d) / .34), 4), o = entra(cl((sal - d * .5) / .8), 2); if (v <= 0) continue;
    const ab = l.modo === "abre" ? (an[i] + 0 - tot / 2) * (1 - v) * .35 : 0; a.globalAlpha = cl((u - d) / .1) * (1 - cl(sal * 1.3 - d * .5));
    a.fillText(l.s[i], (W - tot) / 2 + an[i] + ab, base + (l.modo === "sube" ? (1 - v) * px * .8 : 0) - o * px * .5);
  }
  a.globalAlpha = 1; a.globalCompositeOperation = "source-atop";
  const sw = mz(-400, W + 500, cl((u - .15) / .8)), sg = a.createLinearGradient(sw - 120, 0, sw + 120, hh * .4); sg.addColorStop(0, "rgba(255,255,255,0)"); sg.addColorStop(.5, "rgba(255,255,255,1)"); sg.addColorStop(1, "rgba(255,255,255,0)"); a.fillStyle = sg; a.fillRect(0, 0, W, hh);
  const s = (l.modo === "golpe" ? 1 + 1.1 * Math.exp(-u * 15) : 1) * (1 + .012 * late) * (1 + .012 * u);
  c.save(); c.translate(W / 2, l.y); c.scale(s, s); c.globalAlpha = l.modo === "golpe" ? cl(u / .07) : 1; c.shadowColor = "rgba(0,2,14,.95)"; c.shadowBlur = px * .16; c.drawImage(aux, -W / 2, -base); c.shadowBlur = px * .05; c.shadowOffsetY = px * .025; c.drawImage(aux, -W / 2, -base); c.restore();
};
const filo = (c: C, y: number, t: number, t0: number, sal: number, oro: boolean, ancho = 620) => {
  const u = sale(tr(t, t0, t0 + .5)) * (1 - sal); if (u <= 0) return; const w = ancho * u, g = c.createLinearGradient(W / 2 - w / 2, 0, W / 2 + w / 2, 0), k = oro ? "255,200,100" : "120,190,255";
  g.addColorStop(0, `rgba(${k},0)`); g.addColorStop(.5, `rgba(${k},1)`); g.addColorStop(1, `rgba(${k},0)`); c.fillStyle = g; c.fillRect(W / 2 - w / 2, y, w, 4);
};
const XC9 = "900 $px SairaXC", C8 = "800 $px SairaC", C6 = "600 $px SairaC", S5 = "500 $px Saira";
const B: { a: number; b: number; l: L[]; f?: [number, number, boolean, number?][] }[] = [
  { a: .9, b: 3.78, l: [{ s: "GRACIAS", f: XC9, y: 930, w: 820, t: .95, modo: "golpe", oro: true }, { s: "POR SER PARTE DE", f: C6, y: 1052, px: 84, esp: .1, t: 1.5, modo: "sube" }, { s: "NUESTRO 2026", f: XC9, y: 1268, w: 880, t: 2, modo: "golpe" }], f: [[1320, 2.2, false]] },
  { a: 4, b: 7.72, l: [{ s: "UN AÑO LLENO DE", f: C8, y: 1262, px: 92, esp: .07, t: 4.12, modo: "sube" }, { s: "GRANDES", f: XC9, y: 1500, w: 800, t: 4.5, modo: "golpe", oro: true }, { s: "MOMENTOS", f: XC9, y: 1716, w: 860, t: 5, modo: "golpe" }] },
  { a: 12.9, b: 16.35, l: [{ s: "¡FELIZ AÑO NUEVO!", f: XC9, y: 1400, w: 930, t: 13, modo: "golpe" }], f: [[1450, 13.2, true]] },
  { a: 18, b: 99, l: [{ s: "QUE ESTE 2027 ESTÉ LLENO DE", f: C6, y: 1478, px: 60, esp: .05, t: 18, modo: "sube" }, { s: "ÉXITO Y GRANDES MOMENTOS", f: XC9, y: 1600, w: 960, t: 18.5, modo: "golpe", oro: true }, { s: "Son los deseos de Producciones Caballo", f: S5, y: 1712, px: 43, esp: .01, t: 19.25, modo: "sube" }], f: [[1640, 19, false, 520]] },
];
export const escribe = (c: C, t: number) => {
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); const r = ritmo(t);
  for (const b of B) { if (t < b.a || t > b.b + .25) continue; const s = tr(t, b.b, b.b + .22); for (const [y, t0, o, w] of b.f ?? []) filo(c, y, t, t0, s, o, w); for (const l of b.l) linea(c, l, t, s, r); }
};
void M;
