// Sistemas instanciados: haces/chispas (cintas orientadas a cámara) y destellos (sprites), más el acabado de imagen.
import * as T from "three";
import { V3 } from "./util";

const ruido = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return .5*vn(p)+.3*vn(p*2.1+7.)+.2*vn(p*4.3+3.);}`;

abstract class Inst {
  g = new T.InstancedBufferGeometry(); m!: T.ShaderMaterial; malla!: T.Mesh; n = 0; at: Record<string, T.InstancedBufferAttribute> = {};
  constructor(public max: number, campos: Record<string, number>, vs: string, fs: string) {
    this.g.setAttribute("position", new T.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]);
    for (const k in campos) { const a = new T.InstancedBufferAttribute(new Float32Array(max * campos[k]), campos[k]); a.setUsage(T.DynamicDrawUsage); this.g.setAttribute(k, a); this.at[k] = a; }
    this.m = new T.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, side: T.DoubleSide, uniforms: { t: { value: 0 } } });
    this.malla = new T.Mesh(this.g, this.m); this.malla.frustumCulled = false;
  }
  limpia() { this.n = 0; }
  sube(t: number) { this.g.instanceCount = this.n; for (const k in this.at) { const a = this.at[k]; a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } this.m.uniforms.t.value = t; }
}
/** tipo 0 = haz con niebla, 1 = chispa con cabeza brillante, 2 = láser */
export class Rayos extends Inst {
  constructor(max: number) {
    super(max, { o: 3, d: 3, w: 2, c: 3, k: 2 }, `attribute vec3 o,d,c;attribute vec2 w,k;varying vec2 q;varying vec3 vc,vp;varying vec2 vk;varying float fr;
void main(){vec3 P=o+d*position.y;vec3 V=normalize(cameraPosition-P);vec3 D=normalize(d);vec3 S=cross(D,V);float sl=length(S);S/=max(sl,1e-3);q=position.xy;vk=k;vc=c;fr=max(dot(D,V),0.);vec3 p=P+S*position.x*mix(w.x,w.y,position.y);vp=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      `uniform float t;varying vec2 q;varying vec3 vc,vp;varying vec2 vk;varying float fr;${ruido}
void main(){float x=abs(q.x);float a;if(vk.x<.5){float e=exp(-x*x*4.5)*(1.-x*x);float al=pow(1.-q.y,1.35)*(1.+2.5*exp(-q.y*14.));float n=.45+1.1*fbm(vec2(vp.x*.55+vp.z*.4-t*.35,vp.y*.5+t*.12+vk.y));a=e*al*n*(1.+5.*pow(fr,10.));}
else if(vk.x<1.5){a=(1.-x*x)*q.y*q.y*(q.y>.93?2.2:1.);}else{a=(exp(-x*x*30.)*2.+exp(-x*x*3.5)*.25)*(1.-q.y*q.y)*(.5+.9*vn(vec2(q.y*26.+vk.y*9.,t*2.)));}
if(vk.x<1.5)a*=smoothstep(.6,4.,-(viewMatrix*vec4(vp,1.)).z);gl_FragColor=vec4(vc*a,0.);}`);
  }
  pon(o: V3, d: V3, w0: number, w1: number, c: V3, i: number, tipo = 0, s = 0) {
    if (this.n >= this.max || i <= .002) return; const n = this.n++, { o: O, d: D, w: Wd, c: C, k: K } = this.at; O.setXYZ(n, ...o); D.setXYZ(n, ...d); Wd.setXY(n, w0, w1); C.setXYZ(n, c[0] * i, c[1] * i, c[2] * i); K.setXY(n, tipo, s);
  }
}
/** tipo 0 = resplandor, 1 = humo, 2 = disco desenfocado, 3 = estrella con destello horizontal */
export class Destellos extends Inst {
  constructor(max: number) {
    super(max, { o: 3, c: 3, k: 4 }, `attribute vec3 o,c;attribute vec4 k;varying vec2 q;varying vec3 vc;varying vec4 vk;
void main(){q=vec2(position.x,position.y*2.-1.);vk=k;vc=c;vec4 p=viewMatrix*vec4(o,1.);p.xy+=q*k.y;p.z+=k.w;gl_Position=projectionMatrix*p;}`,
      `uniform float t;varying vec2 q;varying vec3 vc;varying vec4 vk;${ruido}
void main(){float r=length(q);if(r>1.)discard;float a,op=0.;if(vk.x<.5){a=pow(1.-r,2.)*.35+.06/(r*r*9.+.06)*(1.-r);}
else if(vk.x<1.5){float n=fbm(q*1.6+vk.z*17.+vec2(t*.1,-t*.25));a=smoothstep(1.,.1,r)*smoothstep(.25,.75,n);op=a*.35;a*=.6;}
else if(vk.x<2.5){a=smoothstep(1.,.92,r)*(.5+.5*smoothstep(.55,.95,r));}
else{a=.05/(r*r*16.+.05)*(1.-r)+exp(-abs(q.y)*60.)*pow(1.-abs(q.x),3.)*.9+exp(-abs(q.x)*90.)*pow(1.-abs(q.y),4.)*.4;}
gl_FragColor=vec4(vc*a,op);}`);
  }
  pon(o: V3, r: number, c: V3, i: number, tipo = 0, s = 0, z = .25) {
    if (this.n >= this.max || i <= .002) return; const n = this.n++, { o: O, c: C, k: K } = this.at; O.setXYZ(n, ...o); C.setXYZ(n, c[0] * i, c[1] * i, c[2] * i); K.setXYZW(n, tipo, r, s, z);
  }
}

const VS = `varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export class Acabado {
  esc = new T.Scene(); cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); q: T.Mesh; rt: Record<string, T.WebGLRenderTarget> = {}; niv: T.WebGLRenderTarget[] = []; sub: T.WebGLRenderTarget[] = [];
  m: Record<string, T.ShaderMaterial>;
  constructor(public r: T.WebGLRenderer, public w: number, public h: number) {
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.esc.add(this.q);
    const o = { type: T.HalfFloatType, depthBuffer: false }; this.rt.mez = new T.WebGLRenderTarget(w, h, o); this.rt.an1 = new T.WebGLRenderTarget(w >> 2, h >> 2, o); this.rt.an2 = new T.WebGLRenderTarget(w >> 2, h >> 2, o);
    for (let i = 1; i <= 6; i++) { this.niv.push(new T.WebGLRenderTarget(w >> i, h >> i, o)); this.sub.push(new T.WebGLRenderTarget(w >> i, h >> i, o)); }
    const mk = (fs: string, u: Record<string, unknown>) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: `varying vec2 v;${ruido}` + fs, depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, { value: x }])) });
    this.m = {
      // escenario + caballo (de la pantalla LED al frente) + textos
      mez: mk(`uniform sampler2D a,hor,tx;uniform vec4 re;uniform float ha,led,osc,tg;uniform vec2 px;
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
void main(){vec3 c=texture2D(a,v).rgb;vec2 p=vec2(v.x,1.-v.y)*px;
if(ha>0.){vec2 q=(p-re.xy)/re.zw;vec2 e=(q-.5)*2.;float m=smoothstep(1.25,.35,length(e*vec2(.95,1.02)));c*=mix(1.,.10+.9*(1.-m),osc);c*=1.-osc*.93*smoothstep(1350.,1440.,p.y)*smoothstep(1860.,1740.,p.y);
if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec3 k=lin(texture2D(hor,vec2(q.x,1.-q.y)).rgb);c*=mix(1.,.38,ha*(1.-osc));float b=smoothstep(0.,.06,q.x)*smoothstep(1.,.94,q.x)*smoothstep(0.,.05,q.y)*smoothstep(1.,.95,q.y);b=mix(1.,b,1.-led);vec2 g=fract(q*vec2(130.,195.))-.5;float d=smoothstep(.5,.22,length(g));k*=mix(1.,d*2.9,led);c=c*(1.-clamp(max(k.r,max(k.g,k.b))*3.,0.,1.)*b*ha*(1.-.5*led))+k*b*ha*1.25;}}
vec4 x=texture2D(tx,v);c=mix(c,lin(x.rgb/max(x.a,1e-3))*tg,x.a);gl_FragColor=vec4(c,1.);}`, { a: null, hor: null, tx: null, re: new T.Vector4(), ha: 0, led: 0, osc: 0, tg: 1, px: new T.Vector2(1080, 1920) }),
      baja: mk(`uniform sampler2D a;uniform vec2 d;uniform float u;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)*d;vec3 s=min(texture2D(a,v+o).rgb,vec3(24.));c+=s;}c*=.25;if(u>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(u*.55,u*1.6,l);}gl_FragColor=vec4(c,1.);}`, { a: null, d: new T.Vector2(), u: 0 }),
      sube: mk(`uniform sampler2D a,b;uniform vec2 d;uniform float k;void main(){vec3 c=texture2D(a,v).rgb*4.;c+=(texture2D(a,v+vec2(d.x,0.)).rgb+texture2D(a,v-vec2(d.x,0.)).rgb+texture2D(a,v+vec2(0.,d.y)).rgb+texture2D(a,v-vec2(0.,d.y)).rgb)*2.;c+=texture2D(a,v+d).rgb+texture2D(a,v-d).rgb+texture2D(a,v+vec2(d.x,-d.y)).rgb+texture2D(a,v+vec2(-d.x,d.y)).rgb;gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*k,1.);}`, { a: null, b: null, d: new T.Vector2(), k: 1 }),
      anam: mk(`uniform sampler2D a;uniform float e;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-8;i<=8;i++){float f=float(i);float w=exp(-abs(f)*.28);vec3 x=texture2D(a,v+vec2(f*e,0.)).rgb;c+=max(x-.35*step(e,.008),0.)*w;s+=w;}gl_FragColor=vec4(c/s,1.);}`, { a: null, e: 0 }),
      fin: mk(`uniform sampler2D a,b,s;uniform float t,fl,ab,br,an,ne;uniform vec3 fc;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 c=v-.5;float r=dot(c,c);vec2 d=c*ab*(.25+r*3.);vec3 k=vec3(texture2D(a,v+d).r,texture2D(a,v).g,texture2D(a,v-d).b);k+=texture2D(b,v).rgb*br;vec3 q=texture2D(s,v).rgb;k+=dot(q,vec3(.33))*vec3(.16,.42,1.)*an+q*an*.3;
k+=fc*fl*(1.-r*1.1);k*=1.-r*.95;k=aces(k*.82);k=pow(k,vec3(1./2.2));k=mix(k,k*k*(3.-2.*k),.18);k+=(h21(v*vec2(1080.,1920.)+fract(t*7.13)*91.)-.5)*.022;gl_FragColor=vec4(k*ne,1.);}`, { a: null, b: null, s: null, t: 0, fl: 0, ab: 0, br: .1, an: .5, ne: 1, fc: new T.Color(1, 1, 1) }),
    };
  }
  pasa(m: string, u: Record<string, unknown>, sal: T.WebGLRenderTarget | null) { const k = this.m[m]; for (const n in u) k.uniforms[n].value = u[n]; this.q.material = k; this.r.setRenderTarget(sal); this.r.render(this.esc, this.cam); }
  brillo(src: T.Texture) {
    let a = src, w = this.w, h = this.h; const d = (w: number, h: number) => new T.Vector2(.5 / w, .5 / h);
    for (let i = 0; i < 6; i++) { this.pasa("baja", { a, d: d(w, h).multiplyScalar(i ? 1.6 : 1), u: i ? 0 : .85 }, this.niv[i]); a = this.niv[i].texture; w = this.niv[i].width; h = this.niv[i].height; }
    let s = this.niv[5].texture; for (let i = 4; i >= 0; i--) { const q = this.niv[i + 1]; this.pasa("sube", { a: s, b: this.niv[i].texture, d: new T.Vector2(1 / q.width, 1 / q.height), k: 1.05 }, this.sub[i]); s = this.sub[i].texture; }
    this.pasa("anam", { a: this.niv[1].texture, e: .0065 }, this.rt.an1); this.pasa("anam", { a: this.rt.an1.texture, e: .03 }, this.rt.an2);
    return [s, this.rt.an2.texture];
  }
}
