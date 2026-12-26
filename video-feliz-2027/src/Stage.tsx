import React, { useLayoutEffect, useRef, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { cocAt, focusAt, makeConfetti, makeDust, makeStars, makeSwarm } from "./gl/particles";
import { makePost } from "./gl/post";
import { loadScene, SceneData, setCamera, smooth } from "./gl/scene";
import { makeFireworks, makeGlows, makeOccluder, makeRibbons, makeShock, updateLights } from "./gl/trails";

type Rig = ReturnType<typeof buildRig>;

const occludersAt = (t: number): string[] => {
  if (t < 4.6) return ["n2026", "city"];
  if (t < 9.0) return ["city"];
  if (t < 9.9) return ["n2026", "city"];
  if (t >= 10.5 && t < 11.05) return ["cd3", "city"];
  if (t >= 11.5 && t < 12.05) return ["cd2", "city"];
  if (t >= 12.5 && t < 13.0) return ["cd1", "city"];
  if (t < 13.5) return ["city"];
  if (t < 21.2) return ["n2027", "city"];
  return ["logo", "skyline"];
};

const buildRig = (canvas: HTMLCanvasElement, w: number, h: number, d: SceneData) => {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  gl.setPixelRatio(1);
  gl.setSize(w, h, false);
  gl.autoClear = false;
  gl.outputColorSpace = THREE.LinearSRGBColorSpace; // la conversión a sRGB la hace el último pase
  const cam = new THREE.PerspectiveCamera();
  const scene = new THREE.Scene();
  const occ: Record<string, THREE.Mesh> = {};
  const occM: Record<string, THREE.Mesh> = {};
  for (const k of ["n2026", "city", "cd3", "cd2", "cd1", "n2027", "logo", "skyline"]) {
    occ[k] = makeOccluder(d, k);
    scene.add(occ[k]);
    if (k !== "city" && k !== "skyline") {
      occM[k] = makeOccluder(d, k);
      occM[k].scale.z = -1;
      scene.add(occM[k]);
    }
  }
  const stars = makeStars();
  const swarm = makeSwarm(d);
  const swarmM = swarm.clone();
  swarmM.material = (swarm.material as THREE.ShaderMaterial).clone();
  (swarmM.material as THREE.ShaderMaterial).uniforms.mirror.value = -1;
  const dust = makeDust();
  const fw = makeFireworks(d.cam);
  const fwM = fw.clone();
  fwM.material = (fw.material as THREE.ShaderMaterial).clone();
  (fwM.material as THREE.ShaderMaterial).uniforms.mirror.value = -1;
  const rib = makeRibbons(80, 40);
  const ribM = rib.o.clone();
  ribM.material = (rib.o.material as THREE.ShaderMaterial).clone();
  (ribM.material as THREE.ShaderMaterial).uniforms.mirror.value = -1;
  const glow = makeGlows();
  const shock = makeShock();
  const confetti = makeConfetti();
  confetti.renderOrder = 5;
  scene.add(stars, glow.o, fw, fwM, rib.o, ribM, swarm, swarmM, shock, dust, confetti);
  const post = makePost(w, h);
  const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
  black.needsUpdate = true;
  return { gl, cam, scene, occ, occM, stars, swarm, swarmM, dust, fw, fwM, rib, ribM, glow, shock, confetti, post, black, w, h, d };
};

const U = (o: THREE.Object3D) => ((o as THREE.Mesh).material as THREE.ShaderMaterial).uniforms;

const draw = (r: Rig, frame: number, plate: THREE.Texture | null) => {
  const { d, w, h } = r;
  const t = frame / d.cam.fps;
  setCamera(r.cam, d.cam, frame, w / h);
  const lens = d.cam.frames[frame * d.cam.stride + 7];
  const px = (lens / d.cam.sensor) * h; // píxeles por unidad a distancia 1
  const on = new Set(occludersAt(t));
  for (const k of Object.keys(r.occ)) r.occ[k].visible = on.has(k);
  for (const k of Object.keys(r.occM)) r.occM[k].visible = on.has(k);

  const H = d.cam.hit;
  for (const o of [r.swarm, r.swarmM]) {
    const u = U(o);
    u.t.value = t;
    u.px.value = px;
    u.focus.value = focusAt(t);
    u.coc.value = cocAt(t);
    o.visible = t < 4.35 || (t >= 9.0 && t < 21.2);
  }
  U(r.swarmM).gain.value = 0.4;
  const du = U(r.dust);
  du.t.value = t;
  du.px.value = px;
  du.focus.value = focusAt(t);
  du.coc.value = cocAt(t) * 1.25;
  du.cam.value.copy(r.cam.position);
  du.gain.value = t < 3.3 ? 0.75 : t < 9 ? 0.55 : t < H ? 0.6 : t < 21.2 ? 0.9 : 0.8;
  U(r.stars).t.value = t;
  U(r.stars).gain.value = t < 9 ? 0.8 : t < H ? 0.9 : t < 21.2 ? 0.5 : 0.75;
  for (const o of [r.fw, r.fwM]) {
    U(o).t.value = t;
    U(o).desde.value = t < 21.2 ? 0 : 21.2;
    U(o).res.value.set(w, h);
    o.visible = t > H - 0.1;
  }
  U(r.fw).gain.value = t < 21.2 ? 1.0 : 0.5;
  U(r.fwM).gain.value = t < 21.2 ? 0.30 : 0.12;
  updateLights(d, t, r.rib, r.glow);
  for (const o of [r.rib.o, r.ribM]) {
    U(o).res.value.set(w, h);
    U(o).px.value = px;
  }
  U(r.ribM).gain.value = 0.35;
  r.ribM.visible = r.rib.o.visible && t < 21.2;
  const s = t - H;
  r.shock.visible = s > 0 && s < 1.6;
  if (r.shock.visible) {
    U(r.shock).rad.value = 70 * (1 - Math.exp(-s * 1.7));
    U(r.shock).k.value = 2.6 * Math.exp(-s * 2.6);
    U(r.shock).col.value.set(1, 0.42, 0.1);
  }
  r.confetti.visible = t > H && t < 21.2;
  U(r.confetti).t.value = t;

  r.gl.setRenderTarget(r.post.hdr);
  r.gl.setClearColor(0x000000, 1);
  r.gl.clear(true, true, true);
  r.gl.render(r.scene, r.cam);

  // acabado
  const f = r.post.final;
  const beat = Math.max(0, ...d.cam.beats.map((b) => (t >= b ? Math.exp(-(t - b) * 8) : 0)));
  const hit = s >= 0 ? Math.exp(-s * 5) : 0;
  f.bloomK.value = t < 9 ? 0.17 : t < H ? 0.18 + 0.12 * beat : t < 21.2 ? 0.14 + 0.12 * hit : 0.09;
  f.rayK.value = (t > 12.95 && t < H ? 0.6 * smooth(12.95, H, t) : 0) + (s >= 0 && s < 2.2 ? 0.55 * Math.exp(-s * 2.0) : 0) + (t >= 21.2 ? 0.02 : 0);
  const c = new THREE.Vector3(0, 0, t < 21.2 ? 10.6 : 16).project(r.cam);
  r.post.rays.c.value.set(c.x * 0.5 + 0.5, c.y * 0.5 + 0.5);
  r.post.rays.len.value = 0.75;
  const speed = smooth(3.4, 3.8, t) * (1 - smooth(4.3, 5.0, t));
  f.ca.value = 0.0012 + 0.006 * beat + 0.016 * hit + 0.005 * speed;
  f.seed.value = (frame * 7) % 251;
  // destellos: cruce por el cero, cambio de plano, golpes, 2027 y llegada del logotipo
  const pulse = (a: number, up: number, dn: number) => (t < a ? Math.exp(-(a - t) / up) : Math.exp(-(t - a) / dn));
  f.flash.value =
    0.5 * pulse(3.9, 0.03, 0.12) + 0.10 * beat + 1.25 * (s >= 0 ? Math.exp(-s * 17) : Math.exp(s * 45)) + 0.55 * pulse(21.2, 0.05, 0.16) + 0.25 * pulse(22.4, 0.05, 0.2);
  if (t > 11.4 && t < 12) f.flashC.value.set(0.3, 0.5, 1.0);
  else if (Math.abs(s) < 0.5) f.flashC.value.set(1.0, 0.70, 0.36);
  else f.flashC.value.set(1.0, 0.36, 0.10);
  f.fade.value = smooth(-0.05, 0.25, t) * (1 - smooth(28.15, 28.48, t));
  f.vig.value = 0.34;
  r.post.render(r.gl, plate ?? r.black, 1);
};

/** Capa 3D completa: placas trazadas en Blender Cycles + partículas, fuegos y luz en Three.js. */
export const Stage: React.FC<{ plates: string }> = ({ plates }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const rig = useRef<Promise<Rig> | null>(null);
  const [boot] = useState(() => delayRender("escena 3D", { timeoutInMilliseconds: 120000 }));

  useLayoutEffect(() => {
    const h = delayRender(`cuadro ${frame}`, { timeoutInMilliseconds: 120000 });
    let dead = false;
    rig.current ??= loadScene().then((d) => buildRig(ref.current as HTMLCanvasElement, width, height, d));
    const img = new Image();
    img.src = staticFile(`${plates}/${String(frame).padStart(4, "0")}.jpg`);
    const ready = img.decode().then(() => img).catch(() => null);
    Promise.all([rig.current, ready])
      .then(([r, im]) => {
        if (dead) return;
        let tex: THREE.Texture | null = null;
        if (im) {
          tex = new THREE.Texture(im);
          tex.colorSpace = THREE.SRGBColorSpace;
          tex.minFilter = tex.magFilter = THREE.LinearFilter;
          tex.generateMipmaps = false;
          tex.needsUpdate = true;
        }
        draw(r, frame, tex);
        tex?.dispose();
        continueRender(boot);
      })
      .catch((e) => cancelRender(e))
      .finally(() => continueRender(h));
    return () => {
      dead = true;
      continueRender(h);
    };
  }, [frame, plates, width, height, boot]);

  return <canvas ref={ref} width={width} height={height} style={{ position: "absolute", inset: 0, width, height }} />;
};
