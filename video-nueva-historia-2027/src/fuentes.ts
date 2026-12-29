import { continueRender, delayRender, staticFile } from "remotion";

const FUENTES = [
  ["Alegreya", "alegreya-latin-800-normal", "800", "normal"],
  ["Alegreya", "alegreya-latin-700-normal", "700", "normal"],
  ["Alegreya", "alegreya-latin-500-italic", "500", "italic"],
  ["Alegreya", "alegreya-latin-700-italic", "700", "italic"],
  ["Alegreya Sans", "alegreya-sans-latin-700-normal", "700", "normal"],
] as const;

export const loadFont = () => {
  const espera = delayRender("Tipografía");
  Promise.all(
    FUENTES.map(async ([familia, archivo, weight, style]) => {
      const f = new FontFace(familia, `url(${staticFile(`fuentes/${archivo}.woff2`)}) format("woff2")`, { weight, style });
      document.fonts.add(await f.load());
    }),
  ).then(() => continueRender(espera));
};
