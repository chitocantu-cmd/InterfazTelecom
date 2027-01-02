/**
 * Datos comerciales del Shure SM58-LC.
 *
 * Precio verificado en la tienda de Interfaz el 2 de enero de 2027:
 *   https://www.interfaz.com.mx/producto/1/shure-sm58  →  «Modelo SM58-LC · $2,550 MXN · IVA incluido»
 *   datos estructurados de la página: price 2550, priceCurrency MXN, availability InStock.
 * Si el precio cambia, actualice `price` y `priceCheckedOn` y vuelva a renderizar.
 */
export const PRODUCT = {
  brand: "SHURE",
  model: "SM58",
  sku: "SM58-LC",
  price: "$2,550",
  currency: "MXN",
  taxNote: "IVA incluido",
  priceCheckedOn: "2 de enero de 2027",
  storeUrl: "interfaz.com.mx",
  whatsapp: "81 2202 1700",
} as const;

/** Textos del guion (ninguna característica técnica inventada; sólo frases de campaña). */
export const COPY = {
  opening: ["Este año,", "hazte escuchar"],
  heroTitle: "SHURE SM58",
  heroSub: "Una voz. Toda la presencia.",
  details: ["Claridad vocal", "Construcción resistente", "Diseñado para el escenario"],
  cta: "Encuéntralo en nuestra tienda",
} as const;
