// Contenido de las pantallas LED, dibujado cuadro a cuadro.
import { cl, tr, sv, sale, entra, az, golpe, ritmo, M } from "./util";
type C = CanvasRenderingContext2D;
const rgba = (r: number, g: number, b: number, a: number) => `rgba(${r},${g},${b},${a})`;

const barras = (c: C, w: number, h: number, t: number, a: number, oro = false) => {
  const n = Math.round(w / 26), p = w / n;
  for (let i = 0; i < n; i++) {
    const v = (.25 + .75 * Math.abs(Math.sin(i * 1.7 + Math.floor(t * 8) * 2.1) * Math.sin(t * 5 + i * .6))) * (.45 + .55 * ritmo(t) + (t < 4 ? .2 : 0));
    const m = Math.floor(v * h * .034);
    for (let k = 0; k < m; k++) { c.fillStyle = oro || k > 15 ? rgba(255, 176, 60, a) : rgba(30, 110 + k * 7, 255, a * .8); c.fillRect(i * p + 3, h - (k + 1) * 13, p - 6, 9); }
  }
};
const anillos = (c: C, x: number, y: number, t: number, col: [number, number, number], a: number, R: number) => {
  for (let k = 0; k < 5; k++) { const u = (t * .9 + k / 5) % 1; c.strokeStyle = rgba(...col, a * (1 - u)); c.lineWidth = 3 + 9 * (1 - u); c.beginPath(); c.arc(x, y, 30 + R * u, 0, 7); c.stroke(); }
};
const rayosDig = (c: C, x: number, y: number, t: number, a: number, oro: boolean, R: number) => {
  for (let i = 0; i < 44; i++) {
    const g = i / 44 * Math.PI * 2 + az(i) * .1, u = (t * (.55 + .5 * az(i + 9)) + az(i + 5)) % 1, r0 = 40 + R * u, l = 20 + 90 * u;
    c.strokeStyle = oro && i % 3 ? rgba(255, 190, 80, a * (1 - u)) : rgba(70, 150, 255, a * (1 - u)); c.lineWidth = 3 + 4 * u;
    c.beginPath(); c.moveTo(x + Math.cos(g) * r0, y + Math.sin(g) * r0); c.lineTo(x + Math.cos(g) * (r0 + l), y + Math.sin(g) * (r0 + l)); c.stroke();
  }
};

const numero = (c: C, w: number, h: number, t: number, t0: number, n: string, dur: number) => {
  const u = t - t0, g = golpe(t, t0, 5), oro = n === "1", x = w / 2, y = h * .5;
  const col: [number, number, number] = oro ? [255, 184, 64] : [60, 140, 255];
  const f = c.createRadialGradient(x, y, 10, x, y, h * .62); f.addColorStop(0, rgba(...col, .5 + .4 * g)); f.addColorStop(.5, rgba(col[0] * .3, col[1] * .3, col[2] * .4, .5)); f.addColorStop(1, "rgba(0,0,6,.2)"); c.fillStyle = f; c.fillRect(0, 0, w, h);
  rayosDig(c, x, y, t * 1.5, .9, oro, h * .6); anillos(c, x, y, t, col, .35 + .5 * g, h * .5);
  // aro de la cuenta, se consume con el segundo
  c.lineWidth = 15; c.strokeStyle = rgba(255, 255, 255, .13); c.beginPath(); c.arc(x, y, w * .44, 0, 7); c.stroke();
  c.strokeStyle = oro ? "#ffd27a" : "#9fd0ff"; c.beginPath(); c.arc(x, y, w * .44, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - cl(u / dur))); c.stroke();
  for (let i = 0; i < 60; i++) { const q = i / 60 * Math.PI * 2, r = w * .478; c.fillStyle = rgba(255, 255, 255, i % 5 ? .25 : .7); c.beginPath(); c.arc(x + Math.cos(q) * r, y + Math.sin(q) * r, i % 5 ? 1.5 : 3, 0, 7); c.fill(); }
  const s = 1 + .7 * Math.exp(-u * 13) - .05 * sv(cl(u / dur)), im = t > M.negro - .22 ? 1 - entra(tr(t, M.negro - .22, M.negro), 2) : 1;
  c.save(); c.translate(x, y); c.scale(s * im + .001, s * (im * .9 + .1)); c.font = "900 560px SairaXC"; c.textAlign = "center"; c.textBaseline = "alphabetic";
  const m = c.createLinearGradient(0, -200, 0, 200);
  if (oro) { m.addColorStop(0, "#fff6d8"); m.addColorStop(.45, "#ffc24a"); m.addColorStop(.52, "#a85f0c"); m.addColorStop(.6, "#ffdf8e"); m.addColorStop(1, "#e08a1c"); }
  else { m.addColorStop(0, "#ffffff"); m.addColorStop(.45, "#c3d4ee"); m.addColorStop(.52, "#4a6796"); m.addColorStop(.6, "#eef5ff"); m.addColorStop(1, "#86a6d6"); }
  c.shadowColor = rgba(...col, 1); c.shadowBlur = 50; c.fillStyle = m; c.fillText(n, 0, 193); c.shadowBlur = 0; c.lineWidth = 5; c.strokeStyle = "rgba(255,255,255,.85)"; c.strokeText(n, 0, 193);
  c.restore();
  // rebanadas desplazadas en el golpe
  if (u < .16) for (let i = 0; i < 9; i++) { const yy = az(i + t0 * 7) * h, hh = 10 + 40 * az(i + 3), dx = (az(i * 3 + Math.floor(t * 30)) - .5) * 130 * (1 - u / .16); c.drawImage(c.canvas, 0, yy, w, hh, dx, yy, w, hh); }
};

export const pinta = (c: C, t: number, lateral: boolean) => {
  const w = c.canvas.width, h = c.canvas.height, x = w / 2, y = h * .5; c.globalCompositeOperation = "source-over"; c.fillStyle = "#000002"; c.fillRect(0, 0, w, h);
  if (t < 4) {
    // encendido por franjas: cada módulo arranca con un parpadeo
    const n = 10; for (let i = 0; i < n; i++) for (let j = 0; j < (lateral ? 1 : 4); j++) {
      const o = (lateral ? .5 : 1.0) + (Math.abs(i - 4.5) * .16) + az(i * 7 + j * 3 + (lateral ? 50 : 0)) * .55, e = t > o ? (t < o + .12 ? (Math.floor(t * 30) % 2 ? 1 : .15) : 1) : 0; if (!e) continue;
      const b = .30 + .5 * golpe(t, o, 4); c.fillStyle = rgba(8, 50 + 60 * b, 255, b * e); c.fillRect(j * w / 4, i * h / n, (lateral ? w : w / 4) - 2, h / n - 2);
    }
    const a = tr(t, 1.6, 2.6); c.globalCompositeOperation = "lighter"; barras(c, w, h, t, .6 * a); if (!lateral) { anillos(c, x, y, t, [90, 170, 255], .55 * a, h * .6); rayosDig(c, x, y, t, .5 * a, t > 3, h * .6); }
  } else if (t < 8) {
    const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#03103a"); g.addColorStop(.5, "#0b3fb8"); g.addColorStop(1, "#02081e"); c.fillStyle = g; c.fillRect(0, 0, w, h); c.globalCompositeOperation = "lighter";
    for (let i = 0; i < 7; i++) { const q = ((t * .9 + i / 7) % 1) * (h + w * 2) - w; c.strokeStyle = i % 3 ? "rgba(70,160,255,.5)" : "rgba(255,180,70,.7)"; c.lineWidth = 16; c.beginPath(); c.moveTo(-20, q + w / 2); c.lineTo(x, q); c.lineTo(w + 20, q + w / 2); c.stroke(); }
    barras(c, w, h, t, .9);
  } else if (t < M.negro) {
    const [n, a, d] = t < M.dos ? ["3", M.tres, 1] as const : t < M.uno ? ["2", M.dos, 1] as const : ["1", M.uno, 1.5] as const;
    if (lateral) { c.globalCompositeOperation = "lighter"; const oro = n === "1"; c.fillStyle = oro ? rgba(255, 150, 40, .25 + .6 * golpe(t, a, 4)) : rgba(20, 80, 255, .25 + .6 * golpe(t, a, 4)); c.fillRect(0, 0, w, h); const m = Math.floor((1 - cl((t - a) / d)) * 30); for (let k = 0; k < m; k++) { c.fillStyle = oro ? "#ffc864" : "#7fc0ff"; c.fillRect(8, h - (k + 1) * (h / 30) + 3, w - 16, h / 30 - 7); } }
    else numero(c, w, h, t, a, n, d);
  } else if (t < M.boom) { /* silencio */ }
  else {
    const q = sale(tr(t, 16.7, 17.4)), a = 1 - q * .55, g = c.createRadialGradient(x, y, 10, x, y, h * .6); const f = golpe(t, M.boom, 2.2);
    g.addColorStop(0, q > .5 ? rgba(20, 90, 255, .5) : rgba(255, 160 + 60 * f, 60 + 120 * f, .34 + .6 * f)); g.addColorStop(.6, rgba(10, 40, 150, .55)); g.addColorStop(1, "rgba(0,4,30,.6)"); c.fillStyle = g; c.fillRect(0, 0, w, h); c.globalCompositeOperation = "lighter";
    // fuegos digitales: estallidos hechos de píxeles cuadrados
    for (let b = 0; b < 9; b++) { const t0 = M.boom + b * .55, u = t - t0; if (u < 0 || u > 1.5) continue; const bx = w * (.15 + .7 * az(b + 2)), by = h * (.12 + .5 * az(b + 20)), R = 190 * sale(u / 1.2), al = (1 - u / 1.5) * a; for (let i = 0; i < 60; i++) { const an = i / 20 * Math.PI * 2 + b, r = R * (1 - .28 * Math.floor(i / 20)), s = 9 * (1 - u / 1.8); c.fillStyle = b % 2 ? rgba(255, 200, 90, al) : rgba(120, 190, 255, al); c.fillRect(Math.round((bx + Math.cos(an) * r) / 9) * 9, Math.round((by + Math.sin(an) * r + 50 * u * u) / 9) * 9, s, s); } }
    rayosDig(c, x, y, t, .35 * a, t < 16.7, h * .6); barras(c, w, h, t, .55 * a, t < 16.7);
  }
  // recorrido de refresco
  c.globalCompositeOperation = "lighter"; const s = ((t * .7) % 1) * h; c.fillStyle = "rgba(255,255,255,.05)"; if (t > 1.2 && !(t > M.negro && t < M.boom)) c.fillRect(0, s, w, 60);
};
