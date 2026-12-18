/**
 * Producto y plan de planos. Para reutilizar el formato con otro producto, reemplace este archivo:
 * - `plates`: recortes oficiales (PNG/WebP con transparencia), su tamaño y las máscaras generadas
 *   por tools/assets/prepare_assets.py.
 * - `shots`: encuadres expresados en coordenadas de la foto original (foco en px de la imagen, escala en
 *   px de pantalla por px de imagen). Así nunca se deforma el producto: sólo se encuadra y se ilumina.
 * - `contexts`: fotografías de uso con el punto de interés para el reencuadre vertical.
 *
 * Fuente de las fotografías: shure.com/es-MX/productos/microfonos/sm7b (biblioteca de producto de Shure):
 * vista lateral, vista posterior y vista 3/4.
 * Todas verificadas como SM7B (se descartaron imágenes del SM7dB, MV7i, MVX2U y accesorios).
 */
export type Plate = {
  src: string;
  w: number;
  h: number;
  /** silueta (alfa) para enmascarar luces */
  mask: string;
  /** máscaras de luz de contorno por dirección */
  rims: Record<string, string>;
  /** px (de la imagen) desde arriba en los que la foto original corta el soporte: se funde a negro */
  fadeTop?: number;
};

export type Shot = {
  plate: keyof typeof PLATES;
  /** punto de la imagen (px) que se coloca en `at` (px de pantalla) */
  focus: [number, number];
  at: [number, number];
  scale: number;
  /** sustituye el fundido superior de la placa (px de imagen) para planos cerrados del montaje */
  fadeTop?: number;
};

export const PLATES = {
  lateral: {
    src: "product/sm7b-lateral.webp",
    w: 3000,
    h: 3000,
    mask: "product/sm7b-lateral-mascara.png",
    rims: {
      derecha: "product/sm7b-lateral-rim-derecha.png",
      izquierda: "product/sm7b-lateral-rim-izquierda.png",
      superior: "product/sm7b-lateral-rim-superior.png",
    },
    fadeTop: 760,
  },
  trasera: {
    src: "product/sm7b-trasera.webp",
    w: 3000,
    h: 3000,
    mask: "product/sm7b-trasera-mascara.png",
    rims: { derecha: "product/sm7b-trasera-rim-derecha.png" },
    fadeTop: 700,
  },
  tresCuartos: {
    src: "product/sm7b-tres-cuartos.webp",
    w: 3000,
    h: 3000,
    mask: "product/sm7b-tres-cuartos-mascara.png",
    rims: {
      derecha: "product/sm7b-tres-cuartos-rim-derecha.png",
      superior: "product/sm7b-tres-cuartos-rim-superior.png",
    },
    fadeTop: 600,
  },
} satisfies Record<string, Plate>;

/** Planos de detalle de la escena 03 (orden = orden de corte en timeline.json → cuts.precision). */
export const DETAIL_SHOTS: { id: string; label: string; from: Shot; to: Shot; sweepAngle: number }[] = [
  {
    id: "rejilla",
    label: "Rejilla y paravientos",
    from: { plate: "lateral", focus: [700, 1760], at: [560, 700], scale: 1.18 },
    to: { plate: "lateral", focus: [640, 1790], at: [540, 700], scale: 1.32 },
    sweepAngle: 112,
  },
  {
    id: "cuerpo",
    label: "Cuerpo y acabado",
    from: { plate: "lateral", focus: [2250, 1180], at: [520, 740], scale: 0.98 },
    to: { plate: "lateral", focus: [2150, 1220], at: [540, 740], scale: 1.06 },
    sweepAngle: 74,
  },
  {
    id: "conexion",
    label: "Conexión XLR",
    from: { plate: "lateral", focus: [1250, 470], at: [560, 760], scale: 1.18, fadeTop: 240 },
    to: { plate: "lateral", focus: [1250, 520], at: [540, 760], scale: 1.26, fadeTop: 240 },
    sweepAngle: 96,
  },
  {
    id: "montaje",
    label: "Montaje de lira",
    from: { plate: "tresCuartos", focus: [1560, 1300], at: [560, 700], scale: 1.05 },
    to: { plate: "tresCuartos", focus: [1530, 1330], at: [540, 700], scale: 1.16 },
    sweepAngle: 80,
  },
  {
    id: "controles",
    label: "Controles posteriores",
    from: { plate: "trasera", focus: [1500, 1600], at: [540, 640], scale: 1.05 },
    to: { plate: "trasera", focus: [1500, 1620], at: [540, 640], scale: 1.16 },
    sweepAngle: 100,
  },
];

/**
 * Contextos de uso (escena 04). focus = punto de la foto que queda en el centro horizontal (y al 42 % de la
 * altura) del cuadro; scale = acercamiento sobre el encuadre mínimo que llena el 9:16; exposure iguala fotos
 * de distinta clave (la de voz es de clave alta).
 */
export const CONTEXTS = [
  { id: "podcast", label: "Podcast", src: "context/podcast.jpg", w: 2000, h: 2000, focus: [1100, 760] as [number, number], scale: 1.0, exposure: 1.0 },
  { id: "voz", label: "Grabación vocal", src: "context/voz.webp", w: 2048, h: 1365, focus: [1180, 560] as [number, number], scale: 1.42, exposure: 0.6 },
  { id: "streaming", label: "Streaming", src: "context/streaming.jpg", w: 2000, h: 2000, focus: [965, 470] as [number, number], scale: 1.25, exposure: 1.0 },
  { id: "contenido", label: "Creación de contenido", src: "context/contenido.jpg", w: 2000, h: 2000, focus: [840, 700] as [number, number], scale: 1.0, exposure: 0.95 },
];
