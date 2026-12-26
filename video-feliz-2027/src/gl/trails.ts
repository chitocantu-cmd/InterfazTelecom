import * as THREE from "three";
import { Cam, camPos, clamp01, COLORS, rng, SceneData, smooth } from "./scene";

const additive = {
  transparent: true,
  depthWrite: false,
  depthTest: true,
  side: THREE.DoubleSide,
  blending: THREE.CustomBlending,
  blendSrc: THREE.OneFactor,
  blendDst: THREE.OneFactor,
  blendEquation: THREE.AddEquation,
} as const;

/** Fuegos artificiales: cada estrella es una cinta con física cerrada (arrastre + gravedad). */
export const makeFireworks = (cam: Cam) => {
  const K = 13;
  const base = new Float32Array((K + 1) * 2 * 3);
  const idx: number[] = [];
  for (let i = 0; i <= K; i++) {
    base.set([i / K, -1, 0], i * 6);
    base.set([i / K, 1, 0], i * 6 + 3);
    if (i < K) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  }
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(base, 3));
  g.setIndex(idx);
  const C: number[] = [];
  const D: number[] = [];
  const Q: number[] = [];
  const R: number[] = [];
  const r = rng(99);
  for (const f of cam.fireworks) {
    const big = f.t < cam.hit + 0.3;
    const n = f.k === "ring" ? 90 : big ? 260 : 170;
    const v = 21 * f.s;
    const tilt = r() * 3;
    const tilt2 = r() * 1.2;
    const c = COLORS[f.c];
    for (let i = 0; i < n; i++) {
      let x: number, y: number, z: number;
      let sp = v;
      if (f.k === "ring") {
        const a = (i / n) * Math.PI * 2;
        const X = Math.cos(a);
        const Z = Math.sin(a);
        x = X;
        y = Z * Math.sin(tilt2);
        z = Z * Math.cos(tilt2);
        const cx = x * Math.cos(tilt) - z * Math.sin(tilt);
        z = x * Math.sin(tilt) + z * Math.cos(tilt);
        x = cx;
        sp *= 0.95 + 0.08 * r();
      } else {
        // esfera de Fibonacci con variación: capas exterior e interior
        const q = 1 - (2 * (i + 0.5)) / n;
        const a = i * 2.399963 + r() * 0.35;
        const s = Math.sqrt(1 - q * q);
        x = Math.cos(a) * s;
        y = Math.sin(a) * s;
        z = q;
        sp *= i % 4 === 0 ? 0.42 + 0.2 * r() : 0.86 + 0.2 * r();
      }
      C.push(f.p[0], f.p[1], f.p[2], f.t);
      D.push(x * sp, y * sp, z * sp, f.k === "willow" ? 1 : 0);
      const cc = i % 4 === 0 && f.k !== "willow" ? COLORS.gold : c;
      Q.push(cc[0], cc[1], cc[2]);
      R.push(r(), r(), 0);
    }
    // cometa de lanzamiento
    if (f.t > cam.hit + 0.3) {
      C.push(f.p[0], f.p[1], f.p[2], f.t);
      D.push((r() - 0.5) * 7, 0, 0, 0);
      Q.push(...COLORS.gold);
      R.push(r(), r(), 1);
    }
  }
  g.setAttribute("c", new THREE.InstancedBufferAttribute(new Float32Array(C), 4));
  g.setAttribute("d", new THREE.InstancedBufferAttribute(new Float32Array(D), 4));
  g.setAttribute("q", new THREE.InstancedBufferAttribute(new Float32Array(Q), 3));
  g.setAttribute("r", new THREE.InstancedBufferAttribute(new Float32Array(R), 3));
  g.instanceCount = C.length / 4;
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: { t: { value: 0 }, desde: { value: 0 }, res: { value: new THREE.Vector2() }, mirror: { value: 1 }, gain: { value: 1 } },
    vertexShader: /* glsl */ `
uniform float desde; attribute vec4 c,d; attribute vec3 q,r; uniform float t,mirror,gain; uniform vec2 res;
varying vec3 vCol; varying float vX;
vec3 P(float a){
  if(r.z>0.5){ float e=1.0-pow(1.0-clamp(a,0.0,1.0),2.0); vec3 b=vec3(c.x+d.x,c.y,0.0); vec3 p=mix(b,c.xyz,e); p.x+=sin(a*9.0)*0.15; return p; }
  float k = d.w>0.5?1.9:2.5; float gr = d.w>0.5?3.4:2.1;
  return c.xyz + d.xyz*(1.0-exp(-k*a))/k - vec3(0.0,0.0,gr*a*a*0.5+ (d.w>0.5?0.5*a*a*a*0.35:0.0));
}
void main(){
  float life = r.z>0.5?1.0:(d.w>0.5?2.1:1.35)*(0.72+0.42*r.x);
  float age = r.z>0.5 ? (t-(c.w-0.75))/0.75 : t-c.w;
  float tail = r.z>0.5?0.42:(d.w>0.5?0.62:0.26);
  float u = position.x;
  float a1 = age - tail*u, a0=max(a1,0.0);
  if(c.w<desde || (r.z>0.5 && c.w>21.2) || age<0.0 || age>life){ gl_Position=vec4(2.0,2.0,2.0,1.0); return; }
  vec3 w = P(a0), w2 = P(a0+0.02);
  w.z*=mirror; w2.z*=mirror;
  if(mirror<0.0){ w.x += sin(w.z*0.7+t*2.0)*0.30; w2.x += sin(w2.z*0.7+t*2.0)*0.30; }
  vec4 A = projectionMatrix*viewMatrix*vec4(w,1.0), B = projectionMatrix*viewMatrix*vec4(w2,1.0);
  if(A.w<0.2||B.w<0.2){ gl_Position=vec4(2.0,2.0,2.0,1.0); return; }
  vec2 s = (B.xy/B.w-A.xy/A.w)*res; float L=length(s); vec2 nn = L>1e-4? vec2(-s.y,s.x)/L : vec2(0.0,1.0);
  float wpx = (r.z>0.5?3.2:2.3)*(1.0-0.55*u)*res.y/1920.0*(mirror<0.0?2.6:1.0);
  A.xy += nn*position.y*wpx/res*2.0*A.w;
  gl_Position = A;
  float f = clamp(age/life,0.0,1.0);
  float br = (1.0-smoothstep(0.55,1.0,f))*(1.0-u)*(1.0-u)*step(0.0,a1);
  // crepitar al final
  br *= mix(1.0, step(0.45,fract(sin(floor(t*24.0)*12.9+r.y*78.2)*43758.5))*1.7, smoothstep(0.45,0.8,f));
  vec3 col = mix(q, vec3(1.0,0.86,0.66), exp(-age*5.5)*0.85*(1.0-u));
  vCol = col*br*gain*(r.z>0.5?2.6:3.4); vX=position.y;
}`,
    fragmentShader: /* glsl */ `
precision highp float; varying vec3 vCol; varying float vX;
void main(){ gl_FragColor=vec4(vCol*exp(-vX*vX*3.2),1.0); }`,
  });
  const o = new THREE.Mesh(g, m);
  o.frustumCulled = false;
  return o;
};

/** Resplandores suaves (centro de cada fuego, cabezas de cometa, impacto). */
export const makeGlows = (max = 48) => {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const p = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4);
  const c = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3);
  g.setAttribute("p", p);
  g.setAttribute("c", c);
  g.instanceCount = 0;
  const m = new THREE.ShaderMaterial({
    ...additive,
    vertexShader: /* glsl */ `
attribute vec4 p; attribute vec3 c; varying vec2 v; varying vec3 vC;
void main(){ v=position.xy; vC=c; vec4 q=viewMatrix*vec4(p.xyz,1.0); q.xy+=position.xy*p.w; gl_Position=projectionMatrix*q; }`,
    fragmentShader: /* glsl */ `
precision highp float; varying vec2 v; varying vec3 vC;
void main(){ float r=length(v); float a=pow(max(1.0-r,0.0),2.6); gl_FragColor=vec4(vC*a,1.0); }`,
  });
  const o = new THREE.Mesh(g, m);
  o.frustumCulled = false;
  const set = (list: { p: [number, number, number]; r: number; c: [number, number, number] }[]) => {
    const n = Math.min(list.length, max);
    for (let i = 0; i < n; i++) {
      p.set([...list[i].p, list[i].r], i * 4);
      c.set(list[i].c, i * 3);
    }
    p.needsUpdate = true;
    c.needsUpdate = true;
    g.instanceCount = n;
    o.visible = n > 0;
  };
  return { o, set };
};

/** Cintas de luz de forma libre (hélice de fibra que guía la cámara, pulsos de datos, cohetes del logotipo). */
export const makeRibbons = (maxRibbons: number, seg: number) => {
  const g = new THREE.BufferGeometry();
  const nV = maxRibbons * (seg + 1) * 2;
  const pos = new THREE.BufferAttribute(new Float32Array(nV * 3), 3);
  const nxt = new THREE.BufferAttribute(new Float32Array(nV * 3), 3);
  const inf = new THREE.BufferAttribute(new Float32Array(nV * 3), 3); // lado, ancho, u
  const col = new THREE.BufferAttribute(new Float32Array(nV * 3), 3);
  const idx: number[] = [];
  for (let r = 0; r < maxRibbons; r++) {
    for (let i = 0; i < seg; i++) {
      const a = (r * (seg + 1) + i) * 2;
      idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
  }
  g.setAttribute("position", pos);
  g.setAttribute("nxt", nxt);
  g.setAttribute("inf", inf);
  g.setAttribute("col", col);
  g.setIndex(idx);
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: { res: { value: new THREE.Vector2() }, mirror: { value: 1 }, gain: { value: 1 }, px: { value: 1 } },
    vertexShader: /* glsl */ `
attribute vec3 nxt,inf,col; uniform vec2 res; uniform float mirror,gain,px; varying vec3 vC; varying float vX;
void main(){
  vec3 a=position,b=nxt; a.z*=mirror; b.z*=mirror;
  vec4 A=viewMatrix*vec4(a,1.0),B=viewMatrix*vec4(b,1.0);
  float z=max(-A.z,0.05);
  // recorte manual contra el plano cercano
  if(-A.z<0.25){ gl_Position=vec4(2.0,2.0,2.0,1.0); vC=vec3(0.0); vX=0.0; return; }
  if(-B.z<0.2){ B.xyz=A.xyz+(B.xyz-A.xyz)*0.02; }
  vec4 PA=projectionMatrix*A, PB=projectionMatrix*B;
  vec2 s=(PB.xy/PB.w-PA.xy/PA.w)*res; float L=length(s); vec2 n=L>1e-5?vec2(-s.y,s.x)/L:vec2(0.0,1.0);
  float w=max(inf.y*px/z,1.6);
  float e=min(1.0,inf.y*px/z/1.6);
  PA.xy+=n*inf.x*w/res*2.0*PA.w; gl_Position=PA;
  vC=col*gain*e*smoothstep(0.25,1.6,z); vX=inf.x;
}`,
    fragmentShader: /* glsl */ `
precision highp float; varying vec3 vC; varying float vX;
void main(){ float c=exp(-vX*vX*18.0)*1.5+exp(-vX*vX*3.0)*0.28; gl_FragColor=vec4(vC*c,1.0); }`,
  });
  const o = new THREE.Mesh(g, m);
  o.frustumCulled = false;
  let used = 0;
  return {
    o,
    begin: () => {
      used = 0;
    },
    /** pts: posiciones de cabeza a cola; bright(u) 0=cabeza */
    add: (pts: THREE.Vector3[], width: number, c: [number, number, number], bright: (u: number) => number) => {
      if (used >= maxRibbons) return;
      const n = pts.length - 1;
      for (let i = 0; i <= seg; i++) {
        const x = (i / seg) * n;
        const k = Math.min(Math.floor(x), n - 1);
        const p = pts[k].clone().lerp(pts[k + 1], x - k);
        const x2 = Math.min(x + n / seg, n);
        const k2 = Math.min(Math.floor(x2), n - 1);
        let q = pts[k2].clone().lerp(pts[k2 + 1], x2 - k2);
        if (i === seg) q = p.clone().add(p.clone().sub(pts[n - 1].clone().lerp(pts[n], 0.5)));
        const u = i / seg;
        const b = bright(u);
        for (let s = 0; s < 2; s++) {
          const v = (used * (seg + 1) + i) * 2 + s;
          pos.setXYZ(v, p.x, p.y, p.z);
          nxt.setXYZ(v, q.x, q.y, q.z);
          inf.setXYZ(v, s ? 1 : -1, width * (1 - 0.6 * u), u);
          col.setXYZ(v, c[0] * b, c[1] * b, c[2] * b);
        }
      }
      used++;
    },
    end: () => {
      g.setDrawRange(0, used * seg * 6);
      pos.needsUpdate = nxt.needsUpdate = inf.needsUpdate = col.needsUpdate = true;
      o.visible = used > 0;
    },
  };
};

/** Trayectoria de la hélice: tres fibras que se trenzan delante de la cámara y la llevan por la ciudad. */
export const helix = (d: Cam, t: number, phase: number) => {
  const pts: THREE.Vector3[] = [];
  const colorR = 1;
  for (let i = 0; i <= 44; i++) {
    const tau = t - i * 0.011;
    // adelanto respecto a la cámara
    const lead = 0.42;
    const c = camPos(d, (tau + lead) * d.fps);
    const c2 = camPos(d, (tau + lead + 0.03) * d.fps);
    const f = c2.clone().sub(c);
    if (f.lengthSq() < 1e-6) f.set(0, 1, 0);
    f.normalize();
    const side = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 0, 1)).normalize();
    const up = new THREE.Vector3().crossVectors(side, f);
    const a = tau * 8.5 + phase;
    const thru = Math.exp(-Math.pow((tau + lead - 3.9) / 0.16, 2)); // se cierra para pasar por el cero
    const rad = (2.5 + 0.8 * Math.sin(tau * 2.2 + phase)) * (1 - 0.78 * thru) * colorR;
    pts.push(c.add(side.multiplyScalar(Math.cos(a) * rad)).add(up.multiplyScalar(Math.sin(a) * rad * 0.85 - 1.7 * (1 - thru))));
  }
  return pts;
};

export type RibbonSet = ReturnType<typeof makeRibbons>;
export type GlowSet = ReturnType<typeof makeGlows>;
type G = { p: [number, number, number]; r: number; c: [number, number, number] };
const mul = (c: [number, number, number], k: number): [number, number, number] => [c[0] * k, c[1] * k, c[2] * k];

const comets = (() => {
  const r = rng(404);
  return Array.from({ length: 70 }, () => ({ lane: r(), off: r(), v: 95 + 90 * r(), h: r(), c: r() }));
})();

/** Actualiza cintas y resplandores para el instante t. */
export const updateLights = (d: SceneData, t: number, rib: RibbonSet, glow: GlowSet) => {
  const G_: G[] = [];
  const cam = d.cam;
  rib.begin();
  if (t > 2.7 && t < 9.0) {
    const k = smooth(2.7, 3.3, t) * (1 - smooth(8.7, 9.0, t));
    (["gold", "red", "blue"] as const).forEach((c, i) => {
      const pts = helix(cam, t, (i * Math.PI * 2) / 3);
      rib.add(pts, 0.15, COLORS[c], (u) => k * 3.6 * Math.pow(1 - u, 1.4));
      rib.add(pts.slice(0, 14), 0.06, [1, 0.85, 0.65], (u) => k * 4 * Math.pow(1 - u, 2));
      G_.push({ p: pts[0].toArray() as [number, number, number], r: 1.5, c: mul(COLORS[c], 1.5 * k) });
    });
  }
  if (t > 3.9 && t < 9.0) {
    // pulsos de datos sobre las fibras de la avenida
    const lanes = [-7.5, -6.9, -0.5, 0, 6.9, 7.5];
    const cy = camPos(cam, t * 60).y;
    for (const q of comets) {
      const x = lanes[Math.floor(q.lane * 6)];
      const y = 46 + ((q.off * 620 + q.v * (t - 3.9)) % 620);
      if (y < cy - 5 || y > cy + 190) continue;
      const c = q.c < 0.45 ? COLORS.gold : q.c < 0.75 ? COLORS.red : q.c < 0.9 ? COLORS.white : COLORS.blue;
      const z = 0.12 + (q.h > 0.8 ? (q.h - 0.8) * 22 : 0);
      rib.add([new THREE.Vector3(x, y, z), new THREE.Vector3(x, y - 7 - 9 * q.h, z)], 0.10, c, (u) => 3.2 * Math.pow(1 - u, 1.8));
    }
  }
  if (t > 20.9 && t < 24.6) {
    // los cohetes suben y se vuelven las barras del logotipo
    d.bars.forEach((b, i) => {
      const t0 = cam.bar_t0 + i * 0.045;
      const e = (tt: number) => {
        const u = clamp01((tt - (t0 - 0.6)) / 0.6);
        return 1 - Math.pow(1 - u, 2.2);
      };
      const z = (tt: number) => 2 + (b.z0 - 2) * e(tt);
      const sway = (tt: number) => b.x * (0.55 + 0.45 * e(tt)) + Math.sin(tt * 7 + i) * 0.5 * (1 - e(tt));
      const k = smooth(t0 - 0.6, t0 - 0.45, t) * (1 - smooth(t0, t0 + 0.4, t));
      if (k > 0) {
        const pts = Array.from({ length: 16 }, (_, j) => {
          const tt = Math.min(t, t0) - j * 0.022;
          return new THREE.Vector3(sway(tt), -0.7, z(tt));
        });
        rib.add(pts, 0.13, COLORS.red, (u) => k * 4 * Math.pow(1 - u, 1.5));
        rib.add(pts, 0.05, COLORS.white, (u) => k * 3 * Math.pow(1 - u, 2.2));
        G_.push({ p: [pts[0].x, -0.8, pts[0].z], r: 0.9, c: mul(COLORS.gold, 1.3 * k) });
      }
      const h = t - t0;
      if (h > 0 && h < 0.6) G_.push({ p: [b.x, -0.9, (b.z0 + b.z1) / 2], r: 1.7, c: mul(COLORS.red, 1.3 * Math.exp(-h * 7)) });
    });
  }
  rib.end();
  for (const f of cam.fireworks) {
    const h = t - f.t;
    if (t >= 21.2 && f.t < 21.2) continue; // cada plano enciende sólo sus fuegos
    if (h > -0.02 && h < 1.3) {
      const far = f.p[1] > 50 ? 0.45 : 1;
      G_.push({ p: f.p, r: 26 * f.s, c: mul(f.c === "white" ? [1, 0.62, 0.34] : COLORS[f.c], (f.c === "white" ? 0.42 : 0.62) * far * Math.exp(-Math.max(h, 0) * 4.2)) });
      if (h < 0.35) G_.push({ p: f.p, r: 5 * f.s, c: mul(COLORS.white, 2.0 * far * Math.exp(-Math.max(h, 0) * 14)) });
    }
  }
  // cuenta: anillo de energía por golpe
  for (const b of cam.beats) {
    const h = t - b;
    if (h > 0 && h < 0.6) G_.push({ p: [0, 3, 10.5], r: 19, c: mul(b === cam.beats[1] ? COLORS.blue : COLORS.red, 0.7 * Math.exp(-h * 6)) });
  }
  // implosión: núcleo que se carga antes de 2027
  if (t > 13.0 && t < cam.hit + 0.5) {
    const k = smooth(13.0, cam.hit, t);
    const f = t > cam.hit ? Math.exp(-(t - cam.hit) * 16) : 1;
    G_.push({ p: [0, -1.2, 10.6], r: 1.2 + 3.6 * k, c: mul(COLORS.white, 2.0 * k * f) });
    G_.push({ p: [0, -1.2, 10.6], r: 9 * k + 2, c: mul(COLORS.gold, 0.6 * k * f) });
  }
  glow.set(G_);
};

/** Onda expansiva sobre el agua. */
export const makeShock = () => {
  const g = new THREE.PlaneGeometry(400, 400);
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: { rad: { value: 0 }, k: { value: 0 }, col: { value: new THREE.Vector3() } },
    vertexShader: `varying vec2 v; void main(){ v=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: /* glsl */ `
precision highp float; varying vec2 v; uniform float rad,k; uniform vec3 col;
void main(){ float r=length(v); float w=1.2+rad*0.10; float a=exp(-pow((r-rad)/w,2.0)); float a2=exp(-pow((r-rad*0.7)/(w*0.6),2.0))*0.4;
  float rip=0.75+0.25*sin(v.x*1.7+sin(v.y*2.3)*2.0);
  gl_FragColor=vec4(col*(a+a2)*k*rip,1.0); }`,
  });
  const o = new THREE.Mesh(g, m);
  o.position.z = 0.03;
  return o;
};

/** Malla sólo de profundidad para que las partículas pasen por delante y por detrás del 3D de Blender. */
export const makeOccluder = (d: SceneData, name: string) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(d.arr(name + "_v") as Float32Array, 3));
  g.setIndex(new THREE.BufferAttribute(d.arr(name + "_f") as Uint32Array, 1));
  const m = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
  const o = new THREE.Mesh(g, m);
  o.renderOrder = -10;
  o.frustumCulled = false;
  return o;
};
