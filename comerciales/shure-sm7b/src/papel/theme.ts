import { CSSProperties } from "react";
import { BRAND, FONTS } from "../config/brand";

/**
 * Versión "Papel": Monterrey en diorama de papel recortado. Noche azul con ventanas cálidas, la voz como un
 * listón de papel rojo Interfaz, y un amanecer detrás del Cerro de la Silla para el cierre.
 */
export const PAPEL = {
  night: {
    skyTop: "#0B1130",
    skyMid: "#182251",
    skyLow: "#2A3970",
    moon: "#F4EAD5",
    moonShade: "#E3D3B2",
    star: "#F4EAD5",
    cerroBack: "#4C5A9C",
    cerro: "#3A4785",
    hills: "#2A3469",
    far: "#202A5C",
    mid: "#19214D",
    near: "#131A40",
    fore: "#0B0F2A",
  },
  light: { window: "#FFC65E", windowDeep: "#F4A43C", glow: "255, 196, 98", cool: "#9CC9FF" },
  room: {
    wall: "#1D394B",
    wallLit: "#2E5669",
    trim: "#16303F",
    desk: "#6E4930",
    deskTop: "#8C5F3F",
    hoodie: "#E3A43B",
    hoodieShade: "#C2852A",
    skin: "#C98B63",
    skinShade: "#A96E4C",
    hair: "#1E1517",
    hairHi: "#3A2A2C",
    phones: "#1A1A20",
    phonesPad: "#2C2C34",
    plant: "#3F7E5C",
    plantDark: "#2B5E45",
    arm: "#24242B",
    lampShade: "#F0D9A8",
  },
  dawn: {
    skyTop: "#F3A483",
    skyMid: "#F9C9A0",
    skyLow: "#FFE6C6",
    sun: BRAND.colors.red,
    cerroBack: "#C98793",
    cerro: "#A9637A",
    hills: "#86486A",
    city: "#5C2C52",
    fore: "#3A1B3A",
  },
  red: BRAND.colors.red,
  redBack: "#9C0610",
  cream: "#F6EFE1",
  creamDeep: "#E7DBC3",
  ink: "#17152B",
  kraft: "#D2B07E",
  tag: "#EFE3C8",
  string: "#B4171E",
} as const;

export const TYPE_P = {
  /** titulares de papel recortado */
  head: {
    fontFamily: FONTS.paper,
    fontWeight: 850,
    fontVariationSettings: '"opsz" 144, "SOFT" 100, "WONK" 1',
    letterSpacing: "-0.01em",
    lineHeight: 0.95,
  } satisfies CSSProperties,
  info: { fontFamily: FONTS.display, fontStretch: "92%", fontWeight: 700, lineHeight: 1.15 } satisfies CSSProperties,
  label: { fontFamily: FONTS.mono, fontWeight: 500, textTransform: "uppercase", letterSpacing: "0.12em" } satisfies CSSProperties,
};

/** Recortes del SM7B (fotografía oficial a resolución completa + borde de papel): 3192 px, 96 px de margen. */
export const CUTOUTS = {
  lateral: "papel/sm7b-lateral.png",
  tresCuartos: "papel/sm7b-tres-cuartos.png",
  trasera: "papel/sm7b-trasera.png",
} as const;
export const CUT_SIZE = 3192;
export const CUT_MARGIN = 96;
export const CUT_FACTOR = 1;
