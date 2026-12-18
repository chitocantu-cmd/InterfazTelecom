import { zColor } from "@remotion/zod-types";
import { z } from "zod";

/**
 * Propiedades editables desde Remotion Studio (panel derecho) o con --props al renderizar.
 * Textos, precio y opciones de versión viven aquí; los tiempos viven en timeline.json.
 */
export const commercialSchema = z.object({
  version: z.object({
    withVoiceover: z.boolean().describe("Incluye locución (si es false se usa la mezcla sin voz)"),
    showCaptions: z.boolean().describe("Subtítulos integrados de la locución"),
    showSafeZones: z.boolean().describe("Guía de zonas seguras de Reels/TikTok (sólo para revisar)"),
  }),
  copy: z.object({
    opening: z.string(),
    reveal: z.string(),
    productBrand: z.string(),
    productModel: z.string(),
    feature1: z.string(),
    feature2: z.string(),
    feature3: z.string(),
    create1: z.string(),
    create2: z.string(),
    create3: z.string(),
    heroWord: z.string(),
    heroTagline: z.string(),
    closeHeadline: z.string(),
    available: z.string(),
    authorized: z.string(),
    site: z.string(),
    whatsapp: z.string(),
  }),
  price: z.object({
    show: z.boolean().describe("Mostrar sólo si el precio sigue publicado en interfaz.com.mx"),
    amount: z.string(),
    currency: z.string(),
    note: z.string(),
  }),
  accent: zColor(),
});

export type CommercialProps = z.infer<typeof commercialSchema>;

export const defaultCommercialProps: CommercialProps = {
  version: { withVoiceover: true, showCaptions: true, showSafeZones: false },
  copy: {
    opening: "ANTES DE QUE TE VEAN...",
    reveal: "TE ESCUCHAN.",
    productBrand: "SHURE",
    productModel: "SM7B",
    feature1: "MICRÓFONO DINÁMICO",
    feature2: "PATRÓN CARDIOIDE",
    feature3: "SONIDO NATURAL",
    create1: "TU VOZ.",
    create2: "TU HISTORIA.",
    create3: "TU SONIDO.",
    heroWord: "SM7B",
    heroTagline: "CREADO PARA VOCES QUE IMPORTAN.",
    closeHeadline: "HAZ QUE TU VOZ SE ESCUCHE.",
    available: "Disponible en Interfaz.",
    authorized: "Distribuidor autorizado Shure.",
    site: "interfaz.com.mx",
    whatsapp: "81 2202 1700",
  },
  // Verificado el 18 de diciembre de 2026 en interfaz.com.mx/producto/3/shure-sm7b: "$10,199 MXN · IVA incluido".
  price: { show: true, amount: "$10,199", currency: "MXN", note: "IVA incluido" },
  accent: "#E50914",
};

export const noVoiceoverProps: CommercialProps = {
  ...defaultCommercialProps,
  version: { withVoiceover: false, showCaptions: false, showSafeZones: false },
};
