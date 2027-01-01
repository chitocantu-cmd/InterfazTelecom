// El escenario, su iluminación y la coreografía completa en función del tiempo.
import * as T from "three";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import dig from "./digitos.json";
import { Acabado, Destellos, Rayos } from "./sistemas";
import { pinta } from "./pantalla";
import { escribe } from "./textos";
import { AZUL, CIAN, H, M, ORO, PLATA, V3, W, az, cl, entra, golpe, mz, mz3, ritmo, sale, sv, tr } from "./util";

const caja = (x: number, y: number, z: number, w: number, h: number, d: number) => new T.BoxGeometry(w, h, d).translate(x, y, z);
const tubo = (a: V3, b: V3, r: number) => { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), g = new T.CylinderGeometry(r, r, d.length(), 6, 1, true); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); return g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); };
/** torre o puente de truss de sección cuadrada */
const truss = (a: V3, b: V3, s = .36) => {
  const A = new T.Vector3(...a), B = new T.Vector3(...b), D = B.clone().sub(A), L = D.length(), n = Math.round(L / s), u = D.clone().normalize(), p = Math.abs(u.y) > .9 ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 1, 0), q = u.clone().cross(p).normalize(); const e = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const P = (k: number, i: number): V3 => { const c = A.clone().addScaledVector(D, i / n).addScaledVector(p, e[k % 4][0] * s / 2).addScaledVector(q, e[k % 4][1] * s / 2); return [c.x, c.y, c.z]; }; const g: T.BufferGeometry[] = [];
  for (let k = 0; k < 4; k++) { g.push(tubo(P(k, 0), P(k, n), .028)); for (let i = 0; i < n; i++) g.push(tubo(P(k + (i % 2), i), P(k + 1 - (i % 2), i + 1), .013)); }
  return g;
};
const hacia = (a: V3, b: V3): V3 => { const d: V3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1; return [d[0] / l, d[1] / l, d[2] / l]; };
const por = (d: V3, k: number): V3 => [d[0] * k, d[1] * k, d[2] * k]; const mas = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

type Foco = { g: "arr" | "med" | "piso" | "torre"; u: number; i: number; p: V3 };
const FOCOS: Foco[] = [];
for (let i = 0; i < 9; i++) { const u = i / 4 - 1; FOCOS.push({ g: "arr", u, i, p: [u * 4.9, 9.15, -2.6] }); }
for (let i = 0; i < 8; i++) { const u = i / 3.5 - 1; FOCOS.push({ g: "med", u, i, p: [u * 4.6, 10.05, 1] }); }
for (let i = 0; i < 10; i++) { const u = i / 4.5 - 1; FOCOS.push({ g: "piso", u, i, p: [u * 4.9, .28, -3.35] }); }
for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1; FOCOS.push({ g: "torre", u: s, i, p: [s * 5.35, 1.4 + (i >> 1) * 1.75, -1.6] }); }

export const PARED = { w: 5.2, h: 7.8, y: 4.55, z: -4 };

/** luz de cada foco: dirección, color e intensidad */
const luz = (f: Foco, t: number): [V3, V3, number, number] => {
  const k = FOCOS.indexOf(f), arriba = f.g === "piso", lado = f.g === "torre"; let D: V3, C: V3, I = 1, L = 15;
  const abanico = (a: number, z: number): V3 => hacia([0, 0, 0], arriba ? [f.u * a, 1, z] : lado ? [-f.u, (f.i >> 1) * .22 - .35 + a * .3, z] : [f.u * a, -1, z]);
  if (t < 4) {
    const o = arriba ? .3 + Math.abs(f.u) * .55 : lado ? 1 + (f.i >> 1) * .125 : f.g === "arr" ? 1.5 + Math.abs(f.u) * .5 : 2 + Math.abs(f.u) * .5; if (t < o) return [[0, 1, 0], AZUL, 0, 1];
    const c = sv(tr(t, 2.5, 3.5)), s = Math.sin(t * 1.3 + k * .7); D = mz3(abanico(.35 + .25 * s, .22 + .3 * Math.sin(t + k)), hacia(f.p, [f.u * 1.5, arriba ? 9 : .2, .9]), c); D = hacia([0, 0, 0], D);
    C = mz3(k % 3 === 0 ? PLATA : AZUL, k % 2 ? PLATA : ORO, c * .8); I = (.55 + 1.5 * golpe(t, o, 5)) * (1 - .62 * c) + .35 * golpe(t, 3.5, 4);
  } else if (t < 8) {
    const b = Math.floor((t - 4) * 2), u = ((t - 4) * 2) % 1, m = b % 4, q = (m === 0 ? .9 : m === 1 ? -.7 : m === 2 ? .25 : 1.3) * (1 - .18 * u); D = abanico(q + .12 * Math.sin(k * 2.4 + b), m % 2 ? .75 : .15 + .25 * Math.sin(k));
    C = (k + b) % 4 === 0 ? ORO : (k + b) % 3 === 0 ? PLATA : (k + b) % 2 ? CIAN : AZUL; I = .5 + 1.3 * ritmo(t);
  } else if (t < M.negro) {
    const a = t < 9 ? 8 : t < 10 ? 9 : 10, n = a - 8, u = t - a; const s = sale(u / .5, 4); D = abanico(mz(.05, [1.15, -.75, 1.5][n], s) + .08 * Math.sin(t * 7 + k), mz(.9, [.15, .4, .05][n], s)); C = n === 0 ? (k % 2 ? AZUL : CIAN) : n === 1 ? (k % 2 ? PLATA : AZUL) : k % 2 ? ORO : PLATA;
    I = .16 + .75 * Math.exp(-u * 3.2); if (n === 2) { const c = entra(tr(t, 10.6, M.negro), 2); D = hacia([0, 0, 0], mz3(D, hacia(f.p, [0, 4.2, -3]), c)); I += .8 * c * (.6 + .4 * Math.sin(t * 60 + k)); if (t > 11.36) I *= 1 - tr(t, 11.36, 11.46); }
  } else if (t < M.boom) return [[0, 1, 0], AZUL, 0, 1];
  else if (t < 16.5) { const u = t - 12, b = Math.floor(u / 2) % 2; D = abanico((b ? 1.15 : .7) * sale(u / .7) + .3 * Math.sin(t * 1.5 + k * .55), .2 + .3 * Math.sin(t * 1.1 + k)); C = k % 3 === 2 ? PLATA : k % 4 === 1 ? CIAN : ORO; I = .55 + 1.0 * ritmo(t) + 1.1 * golpe(t, 12, 2.4); }
  else { const e = tr(t, 16.5, 17.3); D = abanico(mz(1.1, .85, e) + .28 * Math.sin(t * .9 + k * .6), .12 + .2 * Math.sin(t * .8 + k)); C = k % 4 === 1 ? ORO : k % 3 === 0 ? PLATA : k % 2 ? CIAN : AZUL; I = .6 + .75 * ritmo(t) + .35 * golpe(t, 17, 2.5) + .4 * golpe(t, 21, 2); }
  return [D, C, I, L];
};

type Cam = { p: V3; a: V3; r: number; fov: number; set: 0 | 1 | 2 };
const camara = (t: number): Cam => {
  const h = (k: number, a: number) => a * (Math.sin(t * 1.7 + k) + .5 * Math.sin(t * 3.1 + k * 2)); let c: Cam;
  if (t < 4) { const u = sv(t / 4); c = { p: [mz(-.8, .2, u), mz(.35, 1.5, u), mz(15.5, 11.6, u)], a: [0, mz(3.1, 4.1, u), -3], r: 0, fov: 50, set: 0 }; }
  else if (t < 5) { const u = sale(t - 4, 2); c = { p: [mz(-5.2, 1.6, u), mz(11.6, 8.6, u), mz(4.5, 9.2, u)], a: [mz(.5, 0, u), mz(2.2, 3.6, u), -2], r: mz(-.5, .1, u), fov: 58, set: 0 }; }
  else if (t < 6) { const u = sale(t - 5, 2); c = { p: [mz(-2.3, .5, u), mz(.5, 1.5, u), mz(3.0, 4.0, u)], a: [mz(.3, 0, u), mz(2.6, 2.3, u), 0], r: mz(.22, -.04, u), fov: 55, set: 1 }; }
  else if (t < 7) { const u = sale(t - 6, 2); c = { p: [mz(1.7, -.5, u), mz(1.5, 2.2, u), mz(1.9, 2.35, u)], a: [mz(-.5, .05, u), mz(-.1, .1, u), mz(-1.0, -1.15, u)], r: mz(-.25, .08, u), fov: 50, set: 2 }; }
  else if (t < 8) { const u = sale(t - 7, 2); c = { p: [mz(3.4, -.6, u), mz(.9, 1.7, u), mz(15, 12.5, u)], a: [0, 4.4, -3], r: mz(.13, 0, u), fov: 50, set: 0 }; }
  else if (t < M.boom) { const a = t < 9 ? 8 : t < 10 ? 9 : 10, u = t - a, n = a - 8; c = { p: [[0, -.9, .9][n] * (1 - sale(u, 3) * .9), 4.2, mz(10.6 - n * .5, 8.9 - n * .5, sale(u / .9, 4)) + (n === 2 ? -1.6 * entra(tr(t, 10.5, 11.5), 2) : 0)], a: [0, 4.4, -4], r: [.0, -.07, .07][n] * (1 - sale(u, 3)), fov: 50, set: 0 }; }
  else if (t < 17) { const u = t - 12, e = entra(tr(t, 16.35, 17), 2); c = { p: [mz(.9 * Math.sin(u * .55), 0, e), mz(mz(1.1, 2.5, sale(u / 2.2)), 4.3, e), mz(mz(8.6, 11.6, sale(u / 1.6, 3)) + .12 * u, 9.2, e)], a: [0, mz(3.5, 4.5, e), mz(0, -4, e)], r: .03 * Math.sin(u * .8) * (1 - e), fov: 50, set: 0 }; }
  else { const u = tr(t, 17, 22); c = { p: [0, 4.3, mz(9.2, 8, sale(u, 2))], a: [0, 4.5, -4], r: 0, fov: 50, set: 0 }; }
  const q = t >= 8 && t < 12 || t > 16.9 ? .2 : 1, s = .09 * (golpe(t, 8, 9) + golpe(t, 9, 9) + golpe(t, 10, 9) + 1.5 * golpe(t, 12, 5) + .7 * golpe(t, 17, 6));
  c.p = [c.p[0] + h(0, .035 * q) + s * Math.sin(t * 71), c.p[1] + h(2, .03 * q) + s * Math.cos(t * 63), c.p[2]]; return c;
};

const silueta = () => {
  const c = document.createElement("canvas"); c.width = 2048; c.height = 512; const x = c.getContext("2d")!; let s = 5; const r = () => az(s++);
  const figura = (X: number, b: number, e: number) => {
    x.beginPath(); x.ellipse(X, b - 92 * e, 27 * e, 34 * e, 0, 0, 7); x.fill(); x.beginPath(); x.ellipse(X, b + 40 * e, 74 * e, 92 * e, 0, 0, 7); x.fill(); x.fillRect(X - 13 * e, b - 70 * e, 26 * e, 40 * e);
    x.lineCap = "round"; x.lineJoin = "round"; const m = r(); for (const d of m < .3 ? [] : m < .62 ? [r() < .5 ? 1 : -1] : [1, -1]) { const hx = X + d * (58 + 30 * r()) * e, cx = X + d * (84 + 20 * r()) * e; x.lineWidth = 23 * e; x.beginPath(); x.moveTo(X + d * 56 * e, b - 16 * e); x.lineTo(cx, b - 95 * e); x.lineTo(hx, b - (185 + 40 * r()) * e); x.stroke(); x.beginPath(); x.arc(hx, b - 212 * e, 15 * e, 0, 7); x.fill(); }
  };
  const todos = () => { s = 5; for (let i = 0; i < 19; i++) figura(i * 112 + 30 * r(), 372 + 36 * r(), .84 + .26 * r()); };
  x.fillStyle = x.strokeStyle = "#ffffff"; todos(); x.globalCompositeOperation = "source-atop"; x.save(); x.translate(0, 5); x.fillStyle = x.strokeStyle = "#04060c"; todos(); x.restore(); x.fillStyle = "#04060c"; x.globalCompositeOperation = "destination-over"; x.fillRect(0, 470, 2048, 42);
  const t = new T.CanvasTexture(c); t.wrapS = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
};

export type Show = { dibuja: (t: number, caballo: HTMLImageElement | null) => void };
export const creaShow = (canvas: HTMLCanvasElement): Show => {
  const R = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }); R.setPixelRatio(1); R.setSize(W, H, false); R.autoClear = false; R.outputColorSpace = T.LinearSRGBColorSpace; R.toneMapping = T.NoToneMapping;
  const E = new T.Scene(), cam = new T.PerspectiveCamera(50, W / H, .1, 120), esp = new T.PerspectiveCamera(); esp.matrixAutoUpdate = false; esp.matrixWorldAutoUpdate = false;
  const rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 }), rr = new T.WebGLRenderTarget(W >> 1, H >> 1, { type: T.HalfFloatType }); const fin = new Acabado(R, W, H);
  const oscuro = new T.MeshStandardMaterial({ color: "#14161c", metalness: .75, roughness: .42, side: T.DoubleSide }), metal = new T.MeshStandardMaterial({ color: "#b9c2d2", metalness: .9, roughness: .35, side: T.DoubleSide });
  // ambiente para los reflejos del metal: cajas de luz azules, blancas y doradas
  const amb = new T.Scene(); amb.background = new T.Color(.006, .008, .02); const pan = (x: number, y: number, z: number, w: number, h: number, c: V3, k: number) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c[0] * k, c[1] * k, c[2] * k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); amb.add(m); };
  pan(0, 7, 5, 14, 1.4, [1, .93, .8], 7); pan(-7, 2, 5, 1.2, 9, [1, .72, .35], 6); pan(7, 1, 5, 1.2, 9, CIAN, 5); pan(0, -5, 6, 14, 1.2, ORO, 3); pan(3, 3, 8, .8, 6, [1, 1, 1], 7); pan(-3, 0, 9, 1.4, 5, [1, .85, .6], 2.5); pan(0, 2, -8, 10, 6, AZUL, 2);
  const env = new T.PMREMGenerator(R).fromScene(amb, .02).texture; E.environment = env; E.environmentIntensity = .12;
  // para las caras del 2027: sólo luz blanca y cálida, así el oro nunca vira a verde
  amb.clear(); amb.background = new T.Color(.05, .035, .02); pan(0, 8, 4, 16, 2.2, [1, .95, .85], 5); pan(-6, 1, 7, 1.6, 10, [1, .8, .5], 4.5); pan(6, 1, 7, 1.6, 10, [1, .85, .6], 4); pan(0, -6, 5, 16, 2.4, [1, .6, .25], 2.2); pan(0, 0, 10, 9, 9, [1, .78, .48], .85); pan(1.8, 1, 9.5, .7, 8, [1, .97, .9], 5); pan(-2.6, 0, 9.5, .35, 8, [1, .97, .9], 4);
  const envO = new T.PMREMGenerator(R).fromScene(amb, .03).texture;

  const esc = new T.Group(), baf = new T.Group(), con = new T.Group(); E.add(esc, baf, con);
  // —— escenario
  const g: T.BufferGeometry[] = [...truss([-5.9, 9.5, -2.6], [5.9, 9.5, -2.6]), ...truss([-5.9, 10.4, 1], [5.9, 10.4, 1]), ...truss([-5.7, 0, -2.6], [-5.7, 9.4, -2.6]), ...truss([5.7, 0, -2.6], [5.7, 9.4, -2.6]), ...truss([-5.9, -1.2, 1], [-5.9, 10.4, 1]), ...truss([5.9, -1.2, 1], [5.9, 10.4, 1]), ...truss([-5.9, 10.4, 1], [-5.7, 9.5, -2.6]), ...truss([5.9, 10.4, 1], [5.7, 9.5, -2.6])];
  esc.add(new T.Mesh(mergeGeometries(g.map(x => x.toNonIndexed())), metal));
  const tx = (w: number, h: number) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; return { c: c.getContext("2d")!, t }; };
  const LP = tx(520, 780), LL = tx(110, 780);
  const led = (t: T.Texture, w: number, h: number) => new T.ShaderMaterial({ uniforms: { a: { value: t }, n: { value: new T.Vector2(w, h) }, k: { value: 1.5 } }, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: `uniform sampler2D a;uniform vec2 n;uniform float k;varying vec2 v;void main(){vec2 q=v*n;vec3 c=texture2D(a,v).rgb;float f=max(fwidth(q.x),fwidth(q.y));vec2 g=fract(q)-.5;float d=smoothstep(.52,.2,length(g))*1.9;c*=mix(d,1.,smoothstep(.25,.6,f));vec2 m=abs(fract(v*n/130.)-.5);c*=1.-.35*smoothstep(.494,.499,max(m.x,m.y));gl_FragColor=vec4(c*k+vec3(.0015,.002,.004),1.);}`, side: T.DoubleSide });
  const mp = led(LP.t, 260, 390), ml = led(LL.t, 55, 390); const pared = new T.Mesh(new T.PlaneGeometry(PARED.w, PARED.h), mp); pared.position.set(0, PARED.y, PARED.z); esc.add(pared); esc.add(new T.Mesh(mergeGeometries([caja(0, PARED.y, -4.15, 5.5, 8.1, .2), caja(0, .22, -3.5, 11.6, .44, 1.3)]), oscuro));
  for (const s of [-1, 1]) { const m = new T.Mesh(new T.PlaneGeometry(1.1, 7.8), ml); m.position.set(s * 3.75, PARED.y, -3.55); m.rotation.y = -s * .35; esc.add(m); const n = new T.Mesh(new T.BoxGeometry(1.25, 8, .12), oscuro); n.position.set(s * 3.78, PARED.y, -3.66); n.rotation.y = -s * .35; esc.add(n); }
  // arreglos lineales colgados
  const al: T.BufferGeometry[] = []; for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const a = i * .035 + i * i * .006, b = new T.BoxGeometry(1.15, .36, .5).rotateX(a); b.translate(s * 4.75, 8.9 - i * .385, 1.55 - Math.sin(a) * i * .16); al.push(b); for (const q of [-.33, .33]) { const f = new T.BoxGeometry(.42, .29, .02).rotateX(a); f.translate(s * 4.75 + q, 8.9 - i * .385, 1.82 - Math.sin(a) * i * .16); al.push(f); } } esc.add(new T.Mesh(mergeGeometries(al), new T.MeshStandardMaterial({ color: "#20242e", metalness: .5, roughness: .5, side: T.DoubleSide })));
  // tarima: piso reflejante y canto luminoso
  const piso = new T.ShaderMaterial({ uniforms: { a: { value: rr.texture }, res: { value: new T.Vector2(W, H) }, tin: { value: new T.Color() } }, vertexShader: "varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}", fragmentShader: `uniform sampler2D a;uniform vec2 res;uniform vec3 tin;varying vec3 p;float h(vec2 q){return fract(sin(dot(q,vec2(12.99,78.23)))*43758.5);}
void main(){vec2 u=gl_FragCoord.xy/res;vec3 c=vec3(0.);float w=0.;float j=h(gl_FragCoord.xy);for(int i=0;i<10;i++){float f=(float(i)+j)/10.;float k=1.-f*.8;c+=min(texture2D(a,u+vec2((h(gl_FragCoord.xy+float(i))-.5)*.014*f,-f*f*.11+.0)).rgb,vec3(5.))*k;w+=k;}c/=w;vec3 V=normalize(cameraPosition-p);float F=.16+.84*pow(1.-max(V.y,0.),4.);vec2 g=abs(fract(p.xz/vec2(1.))-.5);float l=smoothstep(.485,.497,max(g.x,g.y));gl_FragColor=vec4(c*F*.85*(1.-.6*l)+tin*(.012+.02*l),1.);}` });
  const tar = new T.Mesh(new T.PlaneGeometry(12.6, 7.4).rotateX(-Math.PI / 2), piso); tar.position.set(0, 0, -1.3); esc.add(tar); esc.add(new T.Mesh(mergeGeometries([caja(0, -.75, 2.3, 12.6, 1.4, .1)]), oscuro));
  const canto = new T.MeshBasicMaterial(); esc.add(new T.Mesh(mergeGeometries([caja(0, -.06, 2.37, 12.6, .05, .05), caja(0, .47, -2.84, 11.6, .035, .03)]), canto));
  // público
  const gente: T.Mesh[] = []; const sil = silueta(); for (let i = 0; i < 4; i++) { const m = new T.ShaderMaterial({ uniforms: { a: { value: sil }, k: { value: new T.Color() }, d: { value: i * .37 } }, transparent: true, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "uniform sampler2D a;uniform vec3 k;uniform float d;varying vec2 v;void main(){vec4 c=texture2D(a,vec2(v.x*1.5+d,v.y));if(c.a<.02)discard;float b=max(c.r,max(c.g,c.b));gl_FragColor=vec4(mix(vec3(.0025,.003,.006),k,smoothstep(.25,1.,b)),c.a);}" }); const q = new T.Mesh(new T.PlaneGeometry(15, 2.5), m); q.position.set(0, -1, 4 + i * 1.7); gente.push(q); esc.add(q); }
  // cabezas móviles
  const cab = new T.InstancedMesh(mergeGeometries([new T.CylinderGeometry(.15, .11, .34, 12).toNonIndexed(), new T.BoxGeometry(.42, .1, .2).translate(0, -.1, 0).toNonIndexed()]), oscuro, FOCOS.length), lente = new T.InstancedMesh(new T.CircleGeometry(.12, 16).rotateX(-Math.PI / 2).translate(0, .175, 0), new T.MeshBasicMaterial({ side: T.DoubleSide }), FOCOS.length); cab.frustumCulled = lente.frustumCulled = false; esc.add(cab, lente);
  // —— 2027 en oro y cromo
  const num = new T.Group(); esc.add(num);
  const gd = tx(8, 512); { const q = gd.c.createLinearGradient(0, 0, 0, 512); for (const [p, k] of [[0, "#fff0bd"], [.28, "#ffc03c"], [.5, "#b8650c"], [.535, "#5e2f04"], [.56, "#ffe6a0"], [.78, "#f5a623"], [1, "#9a5208"]] as [number, string][]) q.addColorStop(p, k); gd.c.fillStyle = q; gd.c.fillRect(0, 0, 8, 512); gd.t.repeat.set(.001, 1 / dig.cap); gd.t.wrapS = T.RepeatWrapping; gd.t.needsUpdate = true; }
  const oroF = new T.MeshStandardMaterial({ map: gd.t, metalness: 1, roughness: .24, envMap: envO }), crom = new T.MeshStandardMaterial({ color: "#fff0d4", metalness: 1, roughness: .1, envMap: env });
  const D = dig as unknown as Record<string, { d: string; w: number }> & { cap: number }; const esN = 2.15 / D.cap, digs: T.Mesh[] = []; let an = 0; const esp0 = 14; for (const c of "2027") an += D[c].w + esp0; let px = -an / 2;
  for (const c of "2027") { const sh = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${D[c].d}"/></svg>`).paths.flatMap(p => SVGLoader.createShapes(p)); const ge = new T.ExtrudeGeometry(sh, { depth: 105, bevelEnabled: true, bevelThickness: 17, bevelSize: 9, bevelOffset: -6, bevelSegments: 4, curveSegments: 10 }); ge.translate(-D[c].w / 2, -D.cap / 2, -52); ge.scale(esN, esN, esN); const m = new T.Mesh(ge, [oroF, crom]); m.userData.x = (px + D[c].w / 2 + esp0 / 2) * esN; px += D[c].w + esp0; digs.push(m); num.add(m); }
  // —— muro de subgraves
  { const c: T.BufferGeometry[] = [], a: T.BufferGeometry[] = []; for (let i = -1; i <= 1; i++) for (let j = 0; j < 4; j++) { c.push(caja(i * 1.34, .66 + j * 1.34, -.55, 1.3, 1.3, 1)); for (const s of [-1, 1]) for (const r of [-1, 1]) a.push(caja(i * 1.34 + s * .6, .66 + j * 1.34 + r * .6, -.03, .1, .1, .05)); } baf.add(new T.Mesh(mergeGeometries(c), new T.MeshStandardMaterial({ color: "#1a1d25", metalness: .3, roughness: .6 })), new T.Mesh(mergeGeometries(a), metal)); }
  const conoG = new T.LatheGeometry([[.47, .0], [.45, .03], [.4, .025], [.36, -.02], [.17, -.2]].map(p => new T.Vector2(...p as [number, number])), 48).rotateX(Math.PI / 2), cupula = new T.MeshStandardMaterial({ color: "#dfe7f5", metalness: 1, roughness: .36, envMap: env }), domo = new T.SphereGeometry(.19, 28, 14, 0, 7, 0, 1.25).rotateX(Math.PI / 2).translate(0, 0, -.25), aro = new T.TorusGeometry(.5, .035, 10, 56), collar = new T.CylinderGeometry(.53, .56, .28, 48, 1, true).rotateX(Math.PI / 2).translate(0, 0, -.14), luzA = new T.TorusGeometry(.56, .012, 6, 56); const conoM = new T.MeshStandardMaterial({ color: "#4a5060", metalness: .4, roughness: .42, side: T.DoubleSide }), aroL = new T.MeshBasicMaterial(); const conos: T.Group[] = [];
  const cro = new T.MeshStandardMaterial({ color: "#dfe7f5", metalness: 1, roughness: .16, envMap: env, side: T.DoubleSide }); for (let i = -1; i <= 1; i++) for (let j = 0; j < 4; j++) { const q = new T.Group(); q.position.set(i * 1.34, .66 + j * 1.34, .24); const mv = new T.Group(); mv.add(new T.Mesh(conoG, conoM), new T.Mesh(domo, cupula)); q.add(mv, new T.Mesh(collar, oscuro), new T.Mesh(aro, cro), new T.Mesh(luzA, aroL)); q.userData.m = mv; conos.push(q); baf.add(q); }
  // —— consola
  const nc = 26; { const a = new T.Mesh(new T.BoxGeometry(7, .2, 3.4), new T.MeshStandardMaterial({ color: "#12141b", metalness: .6, roughness: .38 })); a.position.set(0, -.1, 0); con.add(a); const r: T.BufferGeometry[] = []; for (let i = 0; i <= nc; i++) r.push(caja((i - nc / 2) * .25, .004, 0, .006, .01, 3.2)); con.add(new T.Mesh(mergeGeometries(r), metal)); const s: T.BufferGeometry[] = []; for (let i = 0; i < nc; i++) s.push(caja((i + .5 - nc / 2) * .25, .003, .85, .014, .008, 1.15)); con.add(new T.Mesh(mergeGeometries(s), new T.MeshBasicMaterial({ color: "#000" }))); }
  const fad = new T.InstancedMesh(mergeGeometries([caja(0, .05, 0, .11, .1, .2), caja(0, .102, 0, .1, .006, .018)]), cro, nc), per = new T.InstancedMesh(new T.CylinderGeometry(.05, .062, .1, 16), cro, nc * 4), bot = new T.InstancedMesh(new T.BoxGeometry(.13, .05, .08), new T.MeshBasicMaterial(), nc * 3), vu = new T.InstancedMesh(new T.BoxGeometry(.15, .02, .035), new T.MeshBasicMaterial(), nc * 16); for (const m of [fad, per, bot, vu]) { m.frustumCulled = false; con.add(m); }
  // luces sobre los objetos
  const l1 = new T.PointLight("#2f6bff", 1, 40, 1.4), l2 = new T.PointLight("#ffb050", 1, 40, 1.4), l3 = new T.PointLight("#dfeaff", 1, 40, 1.4); E.add(l1, l2, l3, new T.HemisphereLight("#3b5cae", "#05060c", .25));
  const ray = new Rayos(9000), des = new Destellos(900); ray.malla.renderOrder = 5; des.malla.renderOrder = 6; E.add(ray.malla, des.malla);
  // confeti: uno dentro del escenario y otro delante de todo
  const confM = () => new T.MeshBasicMaterial({ side: T.DoubleSide }); const C1 = new T.InstancedMesh(new T.PlaneGeometry(.085, .15), confM(), 1500), C2 = new T.InstancedMesh(new T.PlaneGeometry(.085, .15), confM(), 64); C1.frustumCulled = C2.frustumCulled = false; C1.setColorAt(0, new T.Color(1, 1, 1)); C2.setColorAt(0, new T.Color(1, 1, 1)); E.add(C1); const F = new T.Scene(); F.add(C2);
  const tc = document.createElement("canvas"); tc.width = W; tc.height = H; const tcx = tc.getContext("2d")!, tt = new T.CanvasTexture(tc); tt.colorSpace = T.NoColorSpace; tt.premultiplyAlpha = true; tt.generateMipmaps = false; tt.minFilter = T.LinearFilter;
  const hor = new T.Texture(); hor.colorSpace = T.NoColorSpace; hor.minFilter = T.LinearFilter; hor.generateMipmaps = false;
  const O = new T.Object3D(), Y = new T.Vector3(0, 1, 0), v = new T.Vector3(), K = new T.Color();

  const confeti = (m: T.InstancedMesh, t: number, frente: boolean) => {
    m.visible = t >= M.boom; if (!m.visible) return; const up = new T.Vector3(0, .4, 1).normalize();
    for (let i = 0; i < m.count; i++) {
      const s = i + (frente ? 5000 : 0), lado = i % 2 ? 1 : -1; let x: number, y: number, z: number;
      if (frente) { const P = 5.2, u = (t + az(s) * P) % P; x = (i % 2 ? 1 : -1) * (.92 + .9 * az(s + 1)) + Math.sin(t * 1.3 + i) * .08; y = 8.6 - u * 1.9; z = 3.4 + az(s + 2) * 1.8; if (t - u < 11.6) y = -99; }
      else { const o = i % 5 === 0 ? 14 + az(s) * .2 : 12 + az(s) * .25, u = t - o; if (u < 0) { O.position.set(0, -99, 0); O.updateMatrix(); m.setMatrixAt(i, O.matrix); continue; } const k = 2.1, vx = -lado * (1.5 + 8 * az(s + 1)), vy = 15 + 15 * az(s + 2), vz = (az(s + 3) - .35) * 9, e = (1 - Math.exp(-k * u)) / k, vt = 1.0 + .7 * az(s + 4); x = lado * 4.6 + vx * e + .3 * Math.sin(u * 2 + i); y = .3 + vy * e - vt * Math.max(0, u - .5); z = .9 + vz * e + .2 * Math.cos(u * 2.3 + i); if (y < .02) { if (z < 2.3) y = .02; else y = -99; } }
      O.position.set(x, y, z); const w = 3 + 6 * az(s + 5), q = y <= .021 ? 0 : 1; O.rotation.set(q ? t * w + i : Math.PI / 2, q ? t * w * .6 + i * 2 : 0, i); O.scale.setScalar(.7 + .6 * az(s + 7)); O.updateMatrix(); m.setMatrixAt(i, O.matrix);
      v.set(0, 0, 1).applyEuler(O.rotation); const b = .22 + 1.5 * Math.pow(Math.abs(v.dot(up)), 6) + .35 * Math.abs(v.z), c = i % 10 < 5 ? ORO : i % 10 < 8 ? PLATA : CIAN; m.setColorAt(i, K.setRGB(c[0] * b, c[1] * b, c[2] * b));
    } m.instanceMatrix.needsUpdate = true; m.instanceColor!.needsUpdate = true;
  };
  const fuego = (t: number, t0: number, c: V3, col: V3, n: number, vel: number, s0: number) => {
    const s = t - t0; if (s > -.55 && s < 0) { const q = 1 + s / .55, y = mz(0, c[1], sale(q, 2)); ray.pon([c[0], y - .9, c[2]], [0, .9, 0], .01, .05, ORO, 2.5, 1); } if (s < 0 || s > 2.3) return; des.pon(c, 5 * vel / 9, col, 2.6 * Math.exp(-s * 6), 0);
    for (let i = 0; i < n; i++) { const a = az(s0 + i) * 6.283, b = Math.acos(2 * az(s0 + i + .5) - 1), d: V3 = [Math.sin(b) * Math.cos(a), Math.cos(b), Math.sin(b) * Math.sin(a) * .5], V = vel * (.82 + .2 * az(i + s0 * 2)), k = 1.7, P = (u: number): V3 => { const e = (1 - Math.exp(-k * u)) / k; return [c[0] + d[0] * V * e, c[1] + d[1] * V * e - .9 * u * u, c[2] + d[2] * V * e]; }, A = P(Math.max(0, s - .16)), B = P(s); const al = Math.pow(1 - s / 2.3, 1.3) * (s > .9 ? .45 + .9 * az(i + Math.floor(t * 20)) : 1); ray.pon(A, [B[0] - A[0], B[1] - A[1], B[2] - A[2]], .012, .05, i % 6 === 0 ? PLATA : col, 2.6 * al, 1); }
  };
  const fuente = (t: number, x: number, z: number, a: number, b: number, alto: number, s0: number) => {
    if (t < a || t > b + .9) return; for (let i = 0; i < 95; i++) { const P = .85, u = (t + az(s0 + i) * P) % P; if (t - u < a || t - u > b) continue; const w = Math.floor((t + az(s0 + i) * P) / P), r1 = az(s0 + i * 3 + w * 17) - .5, r2 = az(s0 + i * 5 + w * 13) - .5, vy = alto * (2.3 + .6 * az(i + w)), f = (q: number): V3 => [x + r1 * 1.5 * q, .1 + vy * q - 3.1 * alto * .62 * q * q, z + r2 * 1.2 * q], A = f(Math.max(0, u - .045)), B = f(u); ray.pon(A, [B[0] - A[0], B[1] - A[1], B[2] - A[2]], .008, .026, [1, .74, .36], 3.2 * (1 - u / P), 1); } des.pon([x, .3, z], 1.1, ORO, .9, 0);
  };

  const dibuja = (t: number, im: HTMLImageElement | null) => {
    const c = camara(t), r = ritmo(t), q = c.set, apagado = t >= M.negro && t < M.boom; cam.fov = c.fov; cam.position.set(...c.p); cam.up.set(Math.sin(c.r), Math.cos(c.r), 0); cam.lookAt(...c.a); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    esc.visible = q === 0; baf.visible = q === 1; con.visible = q === 2; ray.limpia(); des.limpia(); confeti(C1, t, false); C1.visible &&= q === 0; confeti(C2, t, true);
    let CA: V3 = AZUL;
    if (q === 0) {
      pinta(LP.c, t, false); pinta(LL.c, t, true); LP.t.needsUpdate = LL.t.needsUpdate = true; mp.uniforms.k.value = t < 4 ? 1.1 : t < 8 ? 1.05 : t < 12 ? .95 : mz(1.0, .5, tr(t, 16.9, 17.5)); ml.uniforms.k.value = mp.uniforms.k.value * .9;
      const dor = t >= M.uno && t < M.negro || t >= 12 && t < 16.8; CA = dor ? ORO : t >= 9 && t < 10 ? PLATA : CIAN; const ca = t < 4 ? .25 * tr(t, .1, .8) + 1.2 * tr(t, 2, 3.5) : apagado ? 0 : .8 + 1.6 * (r + golpe(t, 8, 4) + golpe(t, 9, 4) + golpe(t, 10, 4)); canto.color.setRGB(CA[0] * ca, CA[1] * ca, CA[2] * ca);
      FOCOS.forEach((f, k) => {
        const [d, col, I, L] = luz(f, t); const tip = mas(f.p, por(d, .2)); O.position.set(...f.p); O.quaternion.setFromUnitVectors(Y, v.set(...d)); O.scale.setScalar(1); O.updateMatrix(); cab.setMatrixAt(k, O.matrix); lente.setMatrixAt(k, O.matrix); lente.setColorAt(k, K.setRGB(...por(col, .03 + I * 3)));
        if (I > 0) { const g = f.g === "piso" ? .62 : f.g === "torre" ? .3 : .55; ray.pon(tip, por(d, L), .1, f.g === "torre" ? .55 : .95, col, I * g, 0, az(k)); const ac = Math.pow(Math.max(0, v.dot(new T.Vector3(...hacia(f.p, c.p)))), 6); des.pon(tip, .45 + 1.1 * ac, col, I * (.5 + 1.7 * ac), ac > .5 ? 3 : 0); }
      });
      cab.instanceMatrix.needsUpdate = lente.instanceMatrix.needsUpdate = lente.instanceColor!.needsUpdate = true;
      // láseres: abanicos desde los lados de la pantalla
      const la = t >= 3 && t < 4 ? tr(t, 3, 3.3) : t >= 7 && t < 8 ? 1 : t >= 8 && t < 11.4 ? .9 * (golpe(t, 8, 1.5) + golpe(t, 9, 1.5) + golpe(t, 10, .6)) : t >= 12 ? (t < 16.5 ? .55 + .5 * r : .5 + .6 * r + golpe(t, 17, 2)) : 0;
      if (la > 0) for (const s of [-1, 1]) for (let i = 0; i < 11; i++) { const a = (i / 10 - .5) * (1.1 + .45 * Math.sin(t * 1.9)) + s * .25 * Math.sin(t * 1.2), d = hacia([0, 0, 0], [Math.sin(a) - s * .25, .24 + .5 * Math.cos(t * .9 + s) * .4 + .25, .9]); ray.pon([s * 2.9, 8.75, -3.6], por([d[0], -d[1] * .9, d[2]], 24), .03, .07, t >= 12 && t < 16.5 && i % 2 ? ORO : t >= 10 && t < 11.5 ? ORO : [.06, .5, 1], .55 * la, 2, i); }
      // niebla baja y humo
      const hu = t < 4 ? .25 + .5 * tr(t, 1, 3) : apagado ? 0 : .8; for (let i = 0; i < 16; i++) des.pon([(az(i) - .5) * 13 + Math.sin(t * .3 + i), .2 + az(i + 30) * 1.3, -3 + az(i + 60) * 5], 1.9 + az(i + 9), CA, .05 * hu * (1 + r), 1, i); for (let i = 0; i < 9; i++) des.pon([(az(i + 7) - .5) * 11, 4 + az(i + 31) * 6, -2 + az(i + 61) * 3], 3.2, t >= 12 && t < 16.8 && i % 2 ? ORO : AZUL, .04 * hu * (1 + r), 1, i + 40);
      // columnas de CO₂ en los golpes grandes
      for (const t0 of [7, 12, 14, 17]) { const u = t - t0; if (u < 0 || u > 1.5) continue; for (const x of [-4.1, -2.9, 2.9, 4.1]) for (let i = 0; i < 9; i++) { const q2 = i / 9, al = Math.min(1, u * 5) * Math.exp(-Math.max(0, u - .45) * 2.6); des.pon([x + (az(i + x) - .5) * .5 * (q2 + u), .2 + q2 * 5.2 * sale(u / .35), 1.4], .28 + .75 * q2 + u * .5, t0 === 17 ? CIAN : PLATA, .34 * al * (1 - q2 * .6), 1, i + x); } }
      for (const x of [-4.4, -3.3, 3.3, 4.4]) { fuente(t, x, 1.7, 12, 13.6, 3.4, x * 50 + 400); fuente(t, x, 1.7, 15, 16.2, 2.8, x * 60 + 900); fuente(t, x, 1.7, 21, 21.6, 2.8, x * 70 + 900); }
      if (t > 11.3) { const B: [number, V3, V3][] = [[12.05, [0, 11.4, -9], ORO], [12.3, [-4.6, 9.6, -8], CIAN], [12.55, [4.6, 10.2, -8], ORO], [13.1, [-2.4, 12.4, -9], PLATA], [13.6, [3.4, 12, -9], AZUL], [14, [-4.4, 10.6, -8], ORO], [14.1, [4.4, 9.4, -8], CIAN], [14.8, [0, 12.6, -9], ORO], [15.4, [-3.8, 11.5, -9], CIAN], [15.9, [3.8, 11, -9], ORO], [17.05, [-4.8, 11, -9], CIAN], [17.2, [4.8, 11.4, -9], ORO], [21, [-4.4, 11, -9], ORO], [21.05, [4.4, 11.3, -9], CIAN]]; B.forEach(([a, p, k], i) => fuego(t, a, p, k, 130, 7.5, i * 300 + 50)); }
      if (t > 7 && t < 8 || t > 12 || t < 4) for (let i = 0; i < 26; i++) des.pon([(az(i + 200) - .5) * 12, -.35 + az(i + 220) * .7, 4.3 + az(i + 240) * 5], .05, PLATA, (t < 4 ? tr(t, 1.5, 3) : 1) * (.8 + .8 * Math.sin(t * 2 + i * 3)) * .9, 0);
      gente.forEach((m, i) => { const sa = t >= 4 ? Math.abs(Math.sin(t * Math.PI * 2 + i * .5)) * .1 * (apagado ? 0 : 1) : .02 * Math.sin(t * 2 + i); m.position.y = (t >= 12 ? .12 : -.62) + i * -.05 + sa; m.position.x = .15 * Math.sin(t * .8 + i * 2); const k = (t < 4 ? .03 + .5 * tr(t, 1.5, 3.4) : apagado ? .012 : .35 + .8 * r + golpe(t, 8, 3) + golpe(t, 9, 3) + golpe(t, 10, 3)) * (1 - i * .12); (m.material as T.ShaderMaterial).uniforms.k.value.setRGB(CA[0] * k, CA[1] * k, CA[2] * k); });
      // 2027
      num.visible = t >= M.boom && t < 17; if (num.visible) { const u = t - M.boom, e = entra(tr(t, 16.35, 16.95), 3); num.position.set(0, 3.55 + .05 * Math.sin(t * 1.6) + e * .8, .5 + e * 9.5); digs.forEach((m, i) => { const a = sale(cl((u - i * .05) / .75), 4); m.position.set(m.userData.x * (1 + e * 1.8) * (2.2 - 1.2 * a), (1 - a) * -2.5, (1 - a) * 5); m.rotation.set((1 - a) * -1.2, (1 - a) * (i % 2 ? 4 : -4) + .16 * Math.sin(t * 1.25 + i * .25) + e * (i - 1.5) * .7, 0); m.scale.setScalar(.35 + .65 * a + .03 * r); }); const gi = t * .8; oroF.envMapRotation.set(.15 * Math.sin(gi), .42 * Math.sin(gi * .9), 0); crom.envMapRotation.copy(oroF.envMapRotation); const k = 1.15 + .5 * r + 1.6 * golpe(t, 12, 2.5); oroF.envMapIntensity = k; crom.envMapIntensity = k * 1.05;
        for (let i = 0; i < 9; i++) { const u2 = (t * .9 + az(i + 70)) % 1, w = Math.floor(t * .9 + az(i + 70)); des.pon([(az(i * 5 + w) - .5) * 4.5, 3.6 + (az(i * 7 + w) - .5) * 2, .95 + e * 9.5], .5, [1, .9, .7], 1.5 * Math.sin(u2 * Math.PI) ** 4 * (1 - e), 3); } for (const s of [-1, 1]) ray.pon([s * .2, 0, -1], [s * 1.2, 11, -2], .7, 2.6, ORO, .3 * sale(u) * (1 - e), 0, 9); }
      if (apagado) { const u = tr(t, M.negro, M.boom), y = mz(4.3, 2.6, entra(u, 2)); des.pon([0, y, 0], .35 + .25 * Math.sin(t * 50), ORO, 1.6 * (1 - .4 * u), 3); ray.pon([0, y + .7 * u, 0], [0, -.7 * u, 0], .004, .02, ORO, 2, 1); }
      const at = t >= 12 && t < 17; l1.position.set(-3.5, 6, at ? -1.5 : 4); l2.position.set(3.5, at ? 7 : 3, at ? -1.5 : 5); l3.position.set(0, 9, -1); const b = t < 4 ? .1 + .9 * tr(t, .8, 3) : apagado ? .03 : 1; l1.intensity = 30 * b; l2.intensity = (dor ? 40 : 12) * b; l3.intensity = (14 + 30 * r) * b; piso.uniforms.tin.value.setRGB(CA[0] * b, CA[1] * b, CA[2] * b);
    } else if (q === 1) {
      const k2 = Math.exp(-(((t * 2) % 1) * 5)); conos.forEach((g2, i) => { (g2.userData.m as T.Group).position.z = .1 * k2 * Math.cos(((t * 2) % 1) * 26) + .004 * Math.sin(t * 90 + i); }); const a = .6 + 2.6 * k2; aroL.color.setRGB(...por(CIAN, a)); cro.envMapRotation.set(0, t * 2.2, 0); cro.envMapIntensity = .9 + .8 * k2;
      l1.position.set(-3, 2, 3.5); l2.position.set(3, 4, 2.5); l3.position.set(0, 5.5, 2); l1.intensity = 30 + 50 * k2; l2.intensity = 30; l3.intensity = 10 + 25 * k2;
      for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, d = hacia([0, 0, 0], [-s * (.35 + .1 * i * .3), .5 + .4 * Math.sin(t * 3 + i), -.25 + .5 * az(i)]); ray.pon([s * 2.9, -.3 + (i >> 1) * 1, .7 + az(i) * .9], por(d, 8), .05, .6, i % 4 === 0 ? ORO : i % 3 ? AZUL : CIAN, .28 + .5 * k2, 0, i); }
      for (let i = 0; i < 260; i++) { const g2 = conos[i % 12].position, u = ((t * 2) % 1) * .5, a2 = az(i) * 6.28, R2 = .1 + .5 * az(i + 400), z = .15 + u * (2 + 3.5 * az(i + 800)) * (1 - u * .6), w = Math.floor(t * 2), A: V3 = [g2.x + Math.cos(a2 + w) * R2, g2.y + Math.sin(a2 + w) * R2, z]; ray.pon(A, [Math.cos(a2 + w) * .03, Math.sin(a2 + w) * .03, .07], .004, .011, i % 3 ? CIAN : ORO, 2.2 * (1 - u * 2), 1); }
    } else {
      const X = (i: number) => (i + .5 - nc / 2) * .25; for (let i = 0; i < nc; i++) { const f = .5 + .5 * Math.sin(t * 2.4 + i * .5), z = mz(1.35, .4, f * .8 + .1); O.rotation.set(0, 0, 0); O.scale.setScalar(1); O.position.set(X(i), 0, z); O.updateMatrix(); fad.setMatrixAt(i, O.matrix); for (let j = 0; j < 4; j++) { O.position.set(X(i), .05, .05 - j * .19 - .1); O.updateMatrix(); per.setMatrixAt(i * 4 + j, O.matrix); } for (let j = 0; j < 3; j++) { O.position.set(X(i), .02, -.74 - j * .12); O.updateMatrix(); bot.setMatrixAt(i * 3 + j, O.matrix); const e = az(i * 3 + j + Math.floor(t * 4) * 31) > .45 ? 2.6 : .12, k = j === 0 ? ORO : j === 1 ? AZUL : PLATA; bot.setColorAt(i * 3 + j, K.setRGB(...por(k, e))); } const nv = (.3 + .7 * Math.abs(Math.sin(i * 1.9 + Math.floor(t * 12) * 1.3))) * (.5 + .5 * r) * 16; for (let j = 0; j < 16; j++) { O.position.set(X(i), .01, -1.12 - j * .05); O.updateMatrix(); vu.setMatrixAt(i * 16 + j, O.matrix); const e = j < nv ? 2.4 : .04; vu.setColorAt(i * 16 + j, K.setRGB(...por(j > 12 ? [1, .25, .06] : j > 9 ? ORO : CIAN, e * .3))); } }
      for (const m of [fad, per, bot, vu]) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } cro.envMapRotation.set(0, t * 1.4, 0); cro.envMapIntensity = .42;
      l1.position.set(-2, 1.6, -1.5); l2.position.set(2, 1.3, 1.4); l3.position.set(0, 2.5, 0); l1.intensity = 9 + 10 * r; l2.intensity = 6; l3.intensity = 4;
      // el concierto, desenfocado al fondo
      for (let i = 0; i < 70; i++) { const k = i % 5 === 0 ? ORO : i % 3 === 0 ? PLATA : i % 2 ? AZUL : CIAN; des.pon([(az(i) - .5) * 13, -4.5 + az(i + 100) * 7.5, -7 - az(i + 200) * 4], .25 + .4 * az(i + 300), k, (.25 + .5 * az(i + 400)) * (.5 + .9 * (i % 2 ? r : 1 - r)), 2); } for (let i = 0; i < 9; i++) ray.pon([(i - 4) * 1.5, 7.5, -9], por(hacia([0, 0, 0], [Math.sin(t * 3 + i) * .6, -1, .1]), 9), .25, 1.3, i % 3 ? AZUL : ORO, .35 + .4 * r, 0, i); des.pon([0, 1, -8], 7, AZUL, .35 + .4 * r, 0);
    }
    ray.sube(t); des.sube(t); R.setClearColor(new T.Color(q === 2 ? .002 : .0008, .0015, .006), 1);
    if (q === 0) { const S = new T.Matrix4().makeScale(1, -1, 1); esp.projectionMatrix.copy(cam.projectionMatrix); esp.projectionMatrixInverse.copy(cam.projectionMatrixInverse); esp.matrixWorld.multiplyMatrices(S, cam.matrixWorld); esp.matrixWorldInverse.copy(cam.matrixWorldInverse).multiply(S); tar.visible = false; gente.forEach(m => m.visible = false); R.setRenderTarget(rr); R.clear(); R.render(E, esp); tar.visible = true; gente.forEach(m => m.visible = true); }
    R.setRenderTarget(rt); R.clear(); R.render(E, cam);
    // caballo: nace en la pantalla LED y sale hacia el público
    escribe(tcx, t); tt.needsUpdate = true; let ha = 0; const re = fin.m.mez.uniforms.re.value as T.Vector4;
    if (im) { if (hor.image !== im) { hor.image = im; hor.needsUpdate = true; } const A = v.set(-PARED.w / 2, PARED.y + PARED.h / 2, PARED.z).project(cam).clone(), B = new T.Vector3(PARED.w / 2, PARED.y - PARED.h / 2, PARED.z).project(cam), ex = sv(tr(t, 17.15, 17.95)), a: number[] = [(A.x + 1) / 2 * W, (1 - A.y) / 2 * H, (B.x - A.x) / 2 * W, (A.y - B.y) / 2 * H], b2 = [25, -38, 1030, 1545]; re.set(mz(a[0], b2[0], ex), mz(a[1], b2[1], ex), mz(a[2], b2[2], ex), mz(a[3], b2[3], ex)); ha = tr(t, 16.75, 17.02); }
    const sal = im ? sv(tr(t, 17.15, 17.9)) : 0; fin.pasa("mez", { a: rt.texture, hor, tx: tt, ha, led: 1 - sal, osc: sal, tg: .9 + .1 * r }, fin.rt.mez);
    if (C2.visible) { R.render(F, cam); }
    const [bl, an2] = fin.brillo(fin.rt.mez.texture); const g2 = golpe(t, 8, 11) + golpe(t, 9, 11) + golpe(t, 10, 11), corte = [4, 5, 6, 7].reduce((s, x) => s + golpe(t, x, 16), 0), boom = golpe(t, 12, 7), cab2 = golpe(t, 17, 8) + .35 * golpe(t, 21, 6); const fc = t >= 12 && t < 16.5 || t >= 10 && t < 11.5 ? new T.Color(1, .78, .42) : new T.Color(.5, .74, 1);
    fin.pasa("fin", { a: fin.rt.mez.texture, b: bl, s: an2, t, fl: .1 * g2 + .32 * corte + 1.0 * boom + .22 * cab2, ab: .004 + .03 * (g2 + corte * .7 + boom + .3 * golpe(t, 17, 8)), br: .085, an: .42, fc, ne: tr(t, 0, .25) * (1 - tr(t, 21.72, 21.97)) }, null);
  };
  return { dibuja };
};
