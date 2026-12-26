import * as THREE from "three";
import { COLORS, rng, SceneData, smooth } from "./scene";

const NOISE = /* glsl */ `
vec3 flow(vec3 p, float t){
  return vec3(
    sin(p.y*0.42+t*1.3)+sin(p.z*0.31-t*0.9)*0.7+sin((p.x+p.z)*0.9+t*2.1)*0.3,
    sin(p.z*0.37+t*1.1)+sin(p.x*0.45+t*0.7)*0.7+sin((p.y-p.x)*0.8-t*1.7)*0.3,
    sin(p.x*0.40-t*1.2)+sin(p.y*0.33+t*0.8)*0.7+sin((p.z+p.y)*0.85+t*1.9)*0.3);
}`;

const POINT_FRAG = /* glsl */ `
precision highp float;
varying vec3 vCol; varying float vSize; varying float vSpark;
void main(){
  vec2 q = gl_PointCoord*2.0-1.0;
  float r = length(q);
  if(r>1.0) discard;
  float core = exp(-r*r*5.0);
  float disc = smoothstep(1.0,0.86,r)*(0.55+0.45*smoothstep(0.35,0.95,r));
  float k = smoothstep(9.0,26.0,vSize);
  float a = mix(core, disc*0.42, k);
  // destello en cruz para las más brillantes
  float star = (exp(-abs(q.x)*26.0)*exp(-abs(q.y)*3.2)+exp(-abs(q.y)*26.0)*exp(-abs(q.x)*3.2));
  a += star*vSpark*(1.0-k);
  gl_FragColor = vec4(vCol*a,1.0);
}`;

const additive = {
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.CustomBlending,
  blendSrc: THREE.OneFactor,
  blendDst: THREE.OneFactor,
  blendEquation: THREE.AddEquation,
} as const;

/** El enjambre: 26 000 partículas que son, sucesivamente, 2026 → 3 → 2 → 1 → 2027. */
export const makeSwarm = (d: SceneData) => {
  const keys = ["t2026", "t3", "t2", "t1", "t2027"];
  const n = d.arr("t2026").length / 3;
  const g = new THREE.BufferGeometry();
  keys.forEach((k, i) => g.setAttribute(`a${i}`, new THREE.BufferAttribute(d.arr(k) as Float32Array, 3)));
  g.setAttribute("position", new THREE.BufferAttribute(d.arr("t2026") as Float32Array, 3));
  const r = rng(77);
  const rnd = new Float32Array(n * 4);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < 4; j++) rnd[i * 4 + j] = r();
    const u = r();
    const c = u < 0.62 ? COLORS.gold : u < 0.78 ? COLORS.white : u < 0.93 ? COLORS.red : COLORS.blue;
    col.set(c, i * 3);
  }
  g.setAttribute("rnd", new THREE.BufferAttribute(rnd, 4));
  g.setAttribute("col", new THREE.BufferAttribute(col, 3));
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: {
      t: { value: 0 }, px: { value: 1 }, focus: { value: 20 }, coc: { value: 0 },
      mirror: { value: 1 }, gain: { value: 1 },
    },
    vertexShader: /* glsl */ `
attribute vec3 a0,a1,a2,a3,a4; attribute vec4 rnd; attribute vec3 col;
uniform float t,px,focus,coc,mirror,gain;
varying vec3 vCol; varying float vSize; varying float vSpark;
${NOISE}
float e3(float x){ x=clamp(x,0.0,1.0); return x*x*x*(x*(x*6.0-15.0)+10.0); }
vec3 hop(vec3 a, vec3 b, float s, float dur, float spread, float amp, out float mv){
  float e = e3((t - s - rnd.x*spread)/dur);
  mv = sin(3.14159*e);
  vec3 p = mix(a,b,e);
  p += flow(p*0.8+rnd.yzw*2.0, t*1.6)*amp*mv*(0.5+rnd.y);
  p.y -= mv*amp*(rnd.z*2.6-0.6);
  return p;
}
void main(){
  vec3 p; float mv=0.0; float hold=0.0;
  float br = 1.0;
  if(t < 9.0){
    // llegan corriendo sobre el agua y trepan al 2026
    float an = rnd.y*6.2831;
    vec3 far = vec3(cos(an)*(26.0+rnd.z*40.0), sin(an)*(20.0+rnd.z*40.0)-6.0, 0.3+rnd.w*rnd.w*9.0);
    p = hop(far, a0, -0.75, 1.55, 1.0, 1.5, mv);
    hold = 1.0-mv;
    br = 1.0-smoothstep(3.9,4.3,t);
  } else if(t < 10.98){ p = hop(a0,a1, 9.5, 0.72, 0.28, 2.3, mv); hold=1.0-mv; }
  else if(t < 11.98){ p = hop(a1,a2, 11.0, 0.36, 0.14, 1.7, mv); hold=1.0-mv; }
  else if(t < 12.98){ p = hop(a2,a3, 12.0, 0.36, 0.14, 1.7, mv); hold=1.0-mv; }
  if(t >= 9.0 && t < 12.98) br = mix(1.0,0.30,mv); // en vuelo se agolpan: se baja la energía para conservar el oro
  else if(t < 9.0) {}
  else if(t < 13.5){
    // implosión: todo se concentra en un punto
    vec3 c = vec3(0.0,-1.0,10.6)+ (rnd.yzw-0.5)*0.9;
    float e = pow(clamp((t-12.98-rnd.x*0.1)/0.40,0.0,1.0),2.2);
    float an = e*5.5; vec3 q = a3-vec3(0.0,0.0,10.6);
    q.xz = mat2(cos(an),-sin(an),sin(an),cos(an))*q.xz;
    p = mix(q+vec3(0.0,0.0,10.6)+flow(a3,t)*0.8*sin(3.14*e), c, e); mv=0.7; br = mix(0.55,0.05,smoothstep(0.0,0.75,e));
  } else {
    // explosión y construcción del 2027
    float d = t-13.5;
    vec3 dir = normalize(rnd.yzw-0.5+vec3(1e-3));
    vec3 blast = vec3(0.0,-1.0,10.6)+dir*vec3(20.0,13.0,17.0)*(0.35+rnd.x)*(1.0-exp(-d*5.0));
    float e = e3((d-0.10-rnd.x*0.45)/0.75);
    p = mix(blast, a4, e) + flow(blast*0.5,t*1.5)*1.3*sin(3.14159*e);
    mv = 1.0-e; hold=e;
    br = mix(0.16,1.0,smoothstep(0.05,0.55,d))*mix(1.0,0.6,smoothstep(0.9,2.2,d));
    if(p.z<0.05) p.z = 0.05+0.1*rnd.y;
  }
  p.z *= mirror;
  if(mirror<0.0) p.x += sin(p.z*2.2+t*3.0+p.y)*0.16;
  vec4 mvp = modelViewMatrix*vec4(p,1.0);
  float z = -mvp.z;
  gl_Position = projectionMatrix*mvp;
  float tw = pow(0.5+0.5*sin(t*(5.0+rnd.z*9.0)+rnd.w*40.0), 6.0);
  float base = mix(1.0, 0.16+1.5*tw*step(0.72,rnd.x), hold);
  float w = (0.030+0.045*rnd.w*rnd.w)*(1.0+0.7*mv);
  float s = w*px/z;
  float blur = coc*abs(1.0/z-1.0/focus)*px;
  float sz = max(s*2.6,1.6)+blur;
  float energy = min(1.0,(s*2.6*s*2.6)/(1.6*1.6)) * pow(max(s*2.6,1.6)/sz,1.6);
  gl_PointSize = min(sz,120.0);
  vSize = blur; vSpark = tw*hold*step(0.93,rnd.x)*1.2;
  if(vSpark>0.2) gl_PointSize = min(gl_PointSize*3.4,60.0);
  vCol = mix(col, vec3(1.0,0.85,0.65), 0.25*mv)*base*br*gain*energy*(2.2+1.3*mv);
  if(z<0.3 || br<=0.0) gl_Position = vec4(2.0,2.0,2.0,1.0);
}`,
    fragmentShader: POINT_FRAG,
  });
  const o = new THREE.Points(g, m);
  o.frustumCulled = false;
  return o;
};

/** Polvo dorado alrededor de la cámara, con bokeh. */
export const makeDust = (n = 1100) => {
  const r = rng(5);
  const s = new Float32Array(n * 4);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < 4; j++) s[i * 4 + j] = r();
    const u = r();
    col.set(u < 0.7 ? COLORS.gold : u < 0.88 ? COLORS.white : u < 0.96 ? COLORS.red : COLORS.blue, i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute("rnd", new THREE.BufferAttribute(s, 4));
  g.setAttribute("col", new THREE.BufferAttribute(col, 3));
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: { t: { value: 0 }, px: { value: 1 }, focus: { value: 20 }, coc: { value: 0 }, gain: { value: 1 }, cam: { value: new THREE.Vector3() }, rise: { value: 0.5 } },
    vertexShader: /* glsl */ `
attribute vec4 rnd; attribute vec3 col; uniform float t,px,focus,coc,gain,rise; uniform vec3 cam;
varying vec3 vCol; varying float vSize; varying float vSpark;
${NOISE}
void main(){
  vec3 R = vec3(34.0,44.0,34.0);
  vec3 q = rnd.xyz*R + vec3(0.25*t, -0.4*t, rise*t*(0.5+rnd.w));
  q += flow(rnd.xyz*20.0, t*0.35)*0.8;
  vec3 lo = cam - vec3(17.0,2.0,14.0);
  vec3 p = lo + mod(q-lo, R);
  vec4 mvp = modelViewMatrix*vec4(p,1.0); float z=-mvp.z;
  gl_Position = projectionMatrix*mvp;
  float s = (0.022+0.05*rnd.w*rnd.w)*px/z*2.4;
  float blur = coc*abs(1.0/z-1.0/focus)*px;
  float sz = max(s,1.7)+blur;
  gl_PointSize = min(sz,130.0);
  float tw = 0.55+0.45*sin(t*(1.5+rnd.y*4.0)+rnd.x*50.0);
  float edge = smoothstep(0.6,2.4,z)*smoothstep(43.0,30.0,z)*step(0.05,p.z);
  vSize = blur; vSpark = 0.0;
  vCol = col*tw*gain*edge*2.4*min(1.0,s/1.7)*pow(max(s,1.7)/sz,1.25);
  if(z<0.6) gl_Position=vec4(2.0,2.0,2.0,1.0);
}`,
    fragmentShader: POINT_FRAG,
  });
  const o = new THREE.Points(g, m);
  o.frustumCulled = false;
  return o;
};

export const makeStars = (n = 900) => {
  const r = rng(91);
  const pos = new Float32Array(n * 3);
  const rnd = new Float32Array(n * 4);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const a = (r() - 0.5) * 3.4 + Math.PI / 2;
    const h = 0.32 + 1.2 * r();
    pos.set([Math.cos(a) * Math.cos(h) * 5000, Math.sin(a) * Math.cos(h) * 5000, Math.sin(h) * 5000], i * 3);
    for (let j = 0; j < 4; j++) rnd[i * 4 + j] = r();
    col.set(r() < 0.7 ? [0.8, 0.85, 1.0] : [1.0, 0.75, 0.5], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("rnd", new THREE.BufferAttribute(rnd, 4));
  g.setAttribute("col", new THREE.BufferAttribute(col, 3));
  const m = new THREE.ShaderMaterial({
    ...additive,
    uniforms: { t: { value: 0 }, px: { value: 1 }, gain: { value: 1 } },
    vertexShader: /* glsl */ `
attribute vec4 rnd; attribute vec3 col; uniform float t,px,gain;
varying vec3 vCol; varying float vSize; varying float vSpark;
void main(){
  gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);
  float b = rnd.x*rnd.x*rnd.x;
  gl_PointSize = 2.0+3.0*b; vSize=0.0; vSpark=0.0;
  vCol = col*gain*(0.10+0.8*b)*(0.7+0.3*sin(t*(2.0+rnd.y*4.0)+rnd.z*30.0));
}`,
    fragmentShader: POINT_FRAG,
  });
  const o = new THREE.Points(g, m);
  o.frustumCulled = false;
  return o;
};

/** Confeti tridimensional: hojuelas metálicas que giran y destellan. */
export const makeConfetti = (n = 1500) => {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const r = rng(314);
  const a = new Float32Array(n * 4);
  const b = new Float32Array(n * 4);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < 4; j++) {
      a[i * 4 + j] = r();
      b[i * 4 + j] = r();
    }
    const u = r();
    col.set(u < 0.5 ? [1.0, 0.52, 0.12] : u < 0.78 ? [0.85, 0.01, 0.015] : u < 0.92 ? [0.95, 0.88, 0.8] : [0.03, 0.2, 0.9], i * 3);
  }
  g.setAttribute("ra", new THREE.InstancedBufferAttribute(a, 4));
  g.setAttribute("rb", new THREE.InstancedBufferAttribute(b, 4));
  g.setAttribute("col", new THREE.InstancedBufferAttribute(col, 3));
  g.instanceCount = n;
  const m = new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    transparent: true,
    depthWrite: false,
    uniforms: { t: { value: 0 }, hit: { value: 13.5 }, fade: { value: 1 } },
    vertexShader: /* glsl */ `
attribute vec4 ra,rb; attribute vec3 col; uniform float t,hit,fade;
varying vec3 vCol; varying vec3 vN; varying vec3 vV; varying float vA;
mat3 rot(vec3 ax,float a){ ax=normalize(ax); float c=cos(a),s=sin(a),o=1.0-c;
  return mat3(o*ax.x*ax.x+c,o*ax.x*ax.y+ax.z*s,o*ax.z*ax.x-ax.y*s,o*ax.x*ax.y-ax.z*s,o*ax.y*ax.y+c,o*ax.y*ax.z+ax.x*s,o*ax.z*ax.x+ax.y*s,o*ax.y*ax.z-ax.x*s,o*ax.z*ax.z+c); }
void main(){
  float d = t-hit-0.03-ra.w*ra.w*4.2;
  float side = ra.x<0.5?-1.0:1.0;
  // dos cañones laterales + lluvia desde arriba
  vec3 v0 = vec3(-side*(4.0+15.0*rb.x), -7.0+13.0*rb.y, 26.0+20.0*rb.z);
  vec3 p0 = vec3(side*13.0, -4.0+rb.w*7.0, 0.5);
  float k = 1.9;
  vec3 p = p0+v0*(1.0-exp(-k*d))/k;
  p.z -= 2.3*d*(0.7+0.6*rb.w) - 0.0;
  p.x += sin(d*(1.6+rb.x*2.0)+rb.y*6.28)*0.9*smoothstep(0.4,1.4,d);
  p.y += cos(d*(1.4+rb.z*2.0)+rb.x*6.28)*0.7*smoothstep(0.4,1.4,d);
  mat3 R = rot(vec3(rb.x-0.5,rb.y-0.5,rb.z-0.5)+0.01, d*(5.0+9.0*rb.w)+rb.x*6.28);
  vec3 q = R*(position*vec3(0.075+0.05*ra.y,0.13+0.07*ra.z,0.0));
  vN = R*vec3(0.0,0.0,1.0);
  vec4 w = vec4(p+q,1.0);
  vV = normalize(cameraPosition-w.xyz);
  gl_Position = projectionMatrix*viewMatrix*w;
  vCol = col;
  float dist = distance(cameraPosition,w.xyz);
  vA = step(0.0,d)*smoothstep(0.1,0.7,p.z)*fade*smoothstep(1.5,4.0,dist);
  if(vA<=0.0) gl_Position=vec4(2.0,2.0,2.0,1.0);
}`,
    fragmentShader: /* glsl */ `
precision highp float; varying vec3 vCol,vN,vV; varying float vA;
void main(){
  vec3 n = normalize(vN); if(dot(n,vV)<0.0) n=-n;
  vec3 r = reflect(-vV,n);
  float up = max(r.z,0.0);
  float sp = pow(max(dot(r,normalize(vec3(-0.4,-0.7,0.6))),0.0),14.0)+pow(max(dot(r,normalize(vec3(0.6,-0.3,0.75))),0.0),22.0);
  vec3 c = vCol*(0.22+0.75*up)+ (vCol*0.6+0.4)*sp*2.6;
  gl_FragColor = vec4(c,vA);
}`,
  });
  const o = new THREE.Mesh(g, m);
  o.frustumCulled = false;
  return o;
};

/** Encuadre del enfoque por plano. */
export const focusAt = (t: number) => (t < 3.3 ? 18 : t < 9 ? 60 : t < 21.2 ? 19 : 27);
export const cocAt = (t: number) => (t < 3.0 ? 0.034 : t < 3.6 ? 0.034 * (1 - smooth(3.0, 3.6, t)) + 0.004 : t < 9 ? 0.004 : t < 21.2 ? 0.028 : 0.04);
