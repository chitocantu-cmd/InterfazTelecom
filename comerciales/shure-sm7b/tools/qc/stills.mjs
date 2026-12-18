// Renderiza cuadros sueltos para revisión creativa (un solo bundle para todos).
// Uso: node tools/qc/stills.mjs <composición> <salida> <seg1,seg2,...> [escala]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [comp = "ComercialSM7B", outDir = "out/qc", times = "1,4,8", scale = "0.5"] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
// En entornos sin acceso a remotion.media: REMOTION_BROWSER=/ruta/a/chrome-headless-shell
const browserExecutable = process.env.REMOTION_BROWSER || null;
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable });
for (const t of times.split(",").map(Number)) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(t * composition.fps));
  const output = path.join(outDir, `${comp}-${t.toFixed(2).padStart(5, "0")}.jpg`);
  await renderStill({ composition, serveUrl, output, frame, scale: Number(scale), imageFormat: "jpeg", jpegQuality: 88, browserExecutable });
  console.log(output);
}
