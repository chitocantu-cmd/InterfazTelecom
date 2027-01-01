import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { creaShow, Show as S } from "./escenario";
import { FPS, H, M, W } from "./util";

const fuente = async (n: string, a: string, p: string) => { const f = new FontFace(n, `url(${staticFile("fuentes/" + a + ".woff2")})`, { weight: p }); await f.load(); document.fonts.add(f); };
const imagen = (u: string) => new Promise<HTMLImageElement>((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });

export const Show: React.FC = () => {
  const f = useCurrentFrame(), ref = useRef<HTMLCanvasElement>(null), [show, pon] = useState<S | null>(null); const { delayRender, continueRender, cancelRender } = useDelayRender();
  useEffect(() => {
    const h = delayRender("montando el escenario");
    (async () => {
      await Promise.all([fuente("SairaXC", "saira-extra-condensed-latin-900-normal", "900"), fuente("SairaXC", "saira-extra-condensed-latin-700-normal", "700"), fuente("SairaC", "saira-condensed-latin-800-normal", "800"), fuente("SairaC", "saira-condensed-latin-600-normal", "600"), fuente("Saira", "saira-latin-500-normal", "500")]);
      pon(creaShow(ref.current!)); continueRender(h);
    })().catch(cancelRender);
  }, []);
  useEffect(() => {
    if (!show) return; const h = delayRender("cuadro " + f); const t = f / FPS, n = Math.min(149, Math.max(0, f - M.caballo * FPS));
    (async () => { const im = t >= M.galope ? await imagen(staticFile(`caballo/${String(n).padStart(3, "0")}.jpg`)) : null; show.dibuja(t, im); continueRender(h); })().catch(cancelRender);
  }, [f, show]);
  return <AbsoluteFill style={{ background: "#000" }}><canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} /><Audio src={staticFile("audio/mezcla.wav")} /></AbsoluteFill>;
};
