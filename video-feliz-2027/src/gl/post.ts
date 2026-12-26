import * as THREE from "three";

const VS = `varying vec2 uv_; void main(){ uv_=position.xy*0.5+0.5; gl_Position=vec4(position.xy,0.0,1.0); }`;

const pass = (fs: string, uniforms: Record<string, THREE.IUniform>) =>
  new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: "precision highp float; varying vec2 uv_;\n" + fs, uniforms, depthTest: false, depthWrite: false });

/** Placa de Cycles + luz de partículas en HDR → bloom por pirámide, rayos radiales, corrección y grano. */
export const makePost = (w: number, h: number) => {
  const rt = (x: number, y: number, depth = false) =>
    new THREE.WebGLRenderTarget(x, y, { type: THREE.HalfFloatType, depthBuffer: depth, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
  const hdr = rt(w, h, true);
  const L = 6;
  const down = Array.from({ length: L }, (_, i) => rt(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
  const up = Array.from({ length: L - 1 }, (_, i) => rt(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
  const rays = rt(w >> 2, h >> 2);
  const scene = new THREE.Scene();
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  quad.frustumCulled = false;
  scene.add(quad);
  const cam = new THREE.Camera();

  const mPre = pass(
    `uniform sampler2D s,plate; uniform vec2 px; uniform float plateK;
     void main(){ vec3 c=vec3(0.0),p=vec3(0.0);
       for(int i=0;i<4;i++){ vec2 o=(vec2(float(i/2),mod(float(i),2.0))-0.5)*px; c+=min(texture2D(s,uv_+o).rgb,vec3(12.0)); p+=texture2D(plate,uv_+o).rgb; }
       c*=0.25; p*=0.25*plateK; float l=max(p.r,max(p.g,p.b)); p*=smoothstep(0.42,1.0,l)*0.85;
       gl_FragColor=vec4(c+p,1.0); }`,
    { s: { value: null }, plate: { value: null }, px: { value: new THREE.Vector2() }, plateK: { value: 1 } },
  );
  const mDown = pass(
    `uniform sampler2D s; uniform vec2 px;
     void main(){ vec3 c=texture2D(s,uv_).rgb*4.0; c+=texture2D(s,uv_+px*vec2(-1.0,-1.0)).rgb+texture2D(s,uv_+px*vec2(1.0,-1.0)).rgb+texture2D(s,uv_+px*vec2(-1.0,1.0)).rgb+texture2D(s,uv_+px).rgb; gl_FragColor=vec4(c/8.0,1.0); }`,
    { s: { value: null }, px: { value: new THREE.Vector2() } },
  );
  const mUp = pass(
    `uniform sampler2D s,b; uniform vec2 px; uniform float k;
     void main(){ vec3 c=vec3(0.0); 
       c+=texture2D(s,uv_+px*vec2(-1.0,0.0)).rgb*2.0+texture2D(s,uv_+px*vec2(1.0,0.0)).rgb*2.0+texture2D(s,uv_+px*vec2(0.0,-1.0)).rgb*2.0+texture2D(s,uv_+px*vec2(0.0,1.0)).rgb*2.0;
       c+=texture2D(s,uv_+px*vec2(-1.0,-1.0)).rgb+texture2D(s,uv_+px*vec2(1.0,-1.0)).rgb+texture2D(s,uv_+px*vec2(-1.0,1.0)).rgb+texture2D(s,uv_+px).rgb;
       gl_FragColor=vec4(texture2D(b,uv_).rgb+c/12.0*k,1.0); }`,
    { s: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 0.9 } },
  );
  const mRays = pass(
    `uniform sampler2D s; uniform vec2 c; uniform float len;
     void main(){ vec3 a=vec3(0.0); vec2 d=(c-uv_)*len/28.0; vec2 p=uv_+d*fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5); float w=1.0,t=0.0;
       for(int i=0;i<28;i++){ a+=texture2D(s,p).rgb*w; t+=w; w*=0.955; p+=d; } gl_FragColor=vec4(a/t,1.0); }`,
    { s: { value: null }, c: { value: new THREE.Vector2(0.5, 0.5) }, len: { value: 0.7 } },
  );
  const mFinal = pass(
    `uniform sampler2D hdr,plate,bloom,rays; uniform float bloomK,rayK,ca,seed,flash,fade,plateK,vig; uniform vec3 flashC; uniform vec2 res;
     float n2(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
     vec3 S(vec2 u){ return texture2D(plate,u).rgb*plateK+texture2D(hdr,u).rgb; }
     void main(){
       vec2 d=uv_-0.5; vec3 c;
       if(ca>0.0002){ c=vec3(S(uv_-d*ca).r,S(uv_).g,S(uv_+d*ca).b); } else c=S(uv_);
       c+=texture2D(bloom,uv_).rgb*bloomK+texture2D(rays,uv_).rgb*rayK;
       // destello: sube la exposición y nace del centro; sólo el golpe del 2027 llena el cuadro
       float fr=length((uv_-vec2(0.5,0.54))*vec2(1.0,1.7)); float fk=mix(exp(-fr*fr*11.0),1.0,smoothstep(0.6,1.15,flash));
       c=c*(1.0+0.8*min(flash,1.0))+flashC*flash*fk;
       float v=1.0-vig*smoothstep(0.45,1.15,length(d*vec2(1.0,1.15))*1.55); c*=v;
       // contraste y saturación
       float l=dot(c,vec3(0.2126,0.7152,0.0722)); c=max(mix(vec3(l),c,1.10),0.0);
       // hombro suave: los brillos se funden sin recortar el color
       vec3 hi=0.70+0.30*(1.0-exp(-(c-0.70)/0.42)); c=mix(c,hi,step(vec3(0.70),c));
       c*=fade;
       c=mix(12.92*c,1.055*pow(max(c,vec3(1e-5)),vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c));
       float g=n2(gl_FragCoord.xy+seed*vec2(37.1,17.7))+n2(gl_FragCoord.xy+seed*vec2(11.3,71.9)+5.0)-1.0;
       c+=g*0.016;
       gl_FragColor=vec4(c,1.0); }`,
    {
      hdr: { value: null }, plate: { value: null }, bloom: { value: null }, rays: { value: null }, bloomK: { value: 0.2 }, rayK: { value: 0 }, ca: { value: 0 }, seed: { value: 0 },
      flash: { value: 0 }, flashC: { value: new THREE.Vector3(1, 0.8, 0.55) }, fade: { value: 1 }, plateK: { value: 1 }, vig: { value: 0.35 }, res: { value: new THREE.Vector2(w, h) },
    },
  );

  const run = (gl: THREE.WebGLRenderer, m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) => {
    quad.material = m;
    gl.setRenderTarget(to);
    gl.render(scene, cam);
  };

  return {
    hdr,
    final: mFinal.uniforms,
    rays: mRays.uniforms,
    render: (gl: THREE.WebGLRenderer, plate: THREE.Texture, plateK: number) => {
      mPre.uniforms.s.value = hdr.texture;
      mPre.uniforms.plate.value = plate;
      mPre.uniforms.plateK.value = plateK;
      mPre.uniforms.px.value.set(1 / w, 1 / h);
      run(gl, mPre, down[0]);
      for (let i = 1; i < L; i++) {
        mDown.uniforms.s.value = down[i - 1].texture;
        mDown.uniforms.px.value.set(1 / down[i - 1].width, 1 / down[i - 1].height);
        run(gl, mDown, down[i]);
      }
      for (let i = L - 2; i >= 0; i--) {
        const src = i === L - 2 ? down[L - 1] : up[i + 1];
        mUp.uniforms.s.value = src.texture;
        mUp.uniforms.b.value = down[i].texture;
        mUp.uniforms.px.value.set(1 / src.width, 1 / src.height);
        run(gl, mUp, up[i]);
      }
      if (mFinal.uniforms.rayK.value > 0.001) {
        mRays.uniforms.s.value = down[1].texture;
        run(gl, mRays, rays);
      }
      mFinal.uniforms.hdr.value = hdr.texture;
      mFinal.uniforms.plate.value = plate;
      mFinal.uniforms.plateK.value = plateK;
      mFinal.uniforms.bloom.value = up[0].texture;
      mFinal.uniforms.rays.value = rays.texture;
      run(gl, mFinal, null);
    },
  };
};
