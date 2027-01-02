import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
import { FONT } from "../config/theme";

/** Inter Tight (SIL OFL 1.1), archivos locales en public/fonts. */
export const fontsReady = Promise.all(
  [200, 300, 400, 500, 600].map((w) =>
    loadFont({ family: FONT, url: staticFile(`fonts/InterTight-${w}.woff2`), weight: String(w), format: "woff2" }),
  ),
);
