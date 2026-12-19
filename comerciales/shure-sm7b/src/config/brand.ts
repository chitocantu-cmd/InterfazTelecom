/**
 * Identidad de Interfaz de Monterrey.
 * Colores tomados de las hojas de estilo de interfaz.com.mx (--lp-red, --hx-red2, --lp-bg).
 * El logotipo es el archivo oficial del sitio (interfaz.com.mx/assets/logo.png), sin redibujar ni recolorear.
 */
export const BRAND = {
  name: "Interfaz",
  legalName: "Interfaz de Monterrey, S.A. de C.V.",
  colors: {
    carbon: "#08080A",
    carbon2: "#111114",
    graphite: "#1B1B20",
    red: "#E50914",
    redDeep: "#B9040C",
    redLight: "#FF3B43",
    white: "#F2F2EE",
    mute: "#9A9A96",
    metalHi: "#F5F5F2",
    metalMid: "#9C9EA2",
    metalLo: "#4A4C50",
  },
  logo: {
    /** versión sobre negro (1600 px). Se usa con mix-blend-mode: screen sobre fondos oscuros. */
    onBlack: { src: "brand/interfaz-logo-fondo-negro.jpg", w: 1600, h: 510 },
    /** versión con transparencia (800 px) */
    transparent: { src: "brand/interfaz-logo.png", w: 800, h: 247 },
  },
} as const;

export const FONTS = {
  display: "Archivo",
  mono: "IBM Plex Mono",
  /** rotulación de cómic, sólo en la versión Cartoon */
  comic: "Bangers",
  /** titulares de papel recortado, sólo en la versión Papel (Fraunces, ejes SOFT/WONK/opsz) */
  paper: "Fraunces",
} as const;

/** Zonas seguras para Reels y TikTok en 1080×1920 (interfaces de la app encima del video). */
export const SAFE = {
  top: 220,
  bottom: 1920 - 410,
  left: 80,
  right: 1080 - 150,
  width: 1080,
  height: 1920,
} as const;
