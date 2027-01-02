// Renderiza cuadros sueltos para revisión: node tools/qc/stills.mjs <salida> <seg1,seg2,...> [escala]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [out, secs, scale = "0.5"] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browserExecutable = process.env.REMOTION_CHROME || null;
const composition = await selectComposition({ serveUrl, id: "SM58-Enero-2027", browserExecutable });
for (const s of secs.split(",").map(Number)) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(s * composition.fps));
  const file = path.join(out, `f_${String(s.toFixed(2)).padStart(5, "0")}.png`);
  await renderStill({ serveUrl, composition, frame, output: file, scale: Number(scale), browserExecutable });
  console.log(file);
}
