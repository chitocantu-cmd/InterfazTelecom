import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
import { FONTS } from "../config/brand";

/**
 * Tipografías locales (OFL, Google Fonts): Archivo variable (ancho 62–125 %, peso 100–900) para titulares
 * y IBM Plex Mono para etiquetas técnicas. Se cargan una vez al importar este módulo; Remotion espera
 * a que estén listas antes de capturar cada cuadro.
 */
export const fontsReady = Promise.all([
  loadFont({ family: FONTS.display, url: staticFile("fonts/Archivo-Variable.ttf"), weight: "100 900", stretch: "62% 125%", format: "truetype" }),
  loadFont({ family: FONTS.mono, url: staticFile("fonts/IBMPlexMono-Regular.ttf"), weight: "400", format: "truetype" }),
  loadFont({ family: FONTS.mono, url: staticFile("fonts/IBMPlexMono-Medium.ttf"), weight: "500", format: "truetype" }),
]);
