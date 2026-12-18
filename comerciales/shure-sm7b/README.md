# Comercial Shure SM7B · Interfaz de Monterrey

**Antes de que te vean, te escuchan.** Comercial vertical (1080×1920, 25 s, 60 fps) para Reels de
Instagram/Facebook y TikTok, hecho en Remotion. Las tomas, la música, los efectos y la locución están
sincronizados desde un solo archivo de tiempos.

| Entregable | Archivo (`out/`) |
| --- | --- |
| Comercial con locución | `Interfaz_Shure-SM7B_Reel_1080x1920_60fps.mp4` |
| Versión sin locución | `Interfaz_Shure-SM7B_Reel_SinLocucion_1080x1920_60fps.mp4` |
| Portada para Reels | `Interfaz_Shure-SM7B_Portada_1080x1920.png` |

## Comandos

```bash
npm i
npm run dev            # Remotion Studio: comercial, versión sin voz, portada y cada escena por separado
npm run render         # MP4 H.264 + AAC con locución
npm run render:sinvoz  # MP4 sin locución (música y efectos)
npm run portada        # portada PNG
```

Equivalente sin scripts:

```bash
npx remotion render ComercialSM7B out/Interfaz_Shure-SM7B_Reel_1080x1920_60fps.mp4 --codec=h264 --audio-codec=aac --audio-bitrate=320k --crf=16 --pixel-format=yuv420p
```

En una máquina sin acceso a internet para descargar el navegador de Remotion, agregue
`--browser-executable=/ruta/a/chrome-headless-shell`.

## Estructura

```
src/
  config/
    timeline.json     ← tiempos de escenas, cortes, frases de locución y efectos (lo leen Remotion y el audio)
    schema.ts         ← textos, precio y versión, editables en el panel derecho de Studio
    brand.ts          ← colores, logotipo, tipografías y zonas seguras de Reels/TikTok
    product.ts        ← fotografías del producto, planos de detalle y fotos de contexto
    vo-timing.json    ← inicio y fin reales de cada frase (generado por el audio)
  components/
    ProductPlate.tsx  ← sistema reutilizable de producto: cámara 2D + luz simulada (barrido, sombra, contornos, reflejo)
    Type.tsx, Captions.tsx, Cardioid.tsx, Atmosphere.tsx
  scenes/             ← S01 Silencio · S02 Revelación · S03 Precisión · S04 Hecho para crear · S05 Hero · S06 Cierre
  Commercial.tsx, Cover.tsx, Root.tsx
public/
  product/  context/  brand/  fonts/  fx/  audio/
tools/
  voice/generate_vo.py      ← locución (TTS local)
  audio/build_audio.py      ← música original, diseño sonoro, mezcla y masterización
  assets/prepare_assets.py  ← máscaras de silueta y de luz de contorno, grano
  qc/stills.mjs, qc/sheet.py ← cuadros sueltos y hojas de contacto para revisión
```

## Editar

- **Textos y precio:** `src/config/schema.ts` (o el panel de props en Studio). El precio se muestra sólo con
  `price.show: true`. Se verificó el 18 de diciembre de 2026 en
  [interfaz.com.mx/producto/3/shure-sm7b](https://www.interfaz.com.mx/producto/3/shure-sm7b): **$10,199 MXN, IVA incluido**.
  Vuelva a comprobarlo antes de cada publicación.
  En Studio los cambios del panel de props se ven al instante; para que queden guardados, escríbalos en
  `schema.ts` (Studio avisa que no puede guardarlos solo porque los valores viven en ese archivo).
- **Tiempos:** `src/config/timeline.json`. Después de mover frases o golpes, regenere el audio (abajo).
- **Zonas seguras:** active `version.showSafeZones` en Studio para ver la interfaz de Reels/TikTok encima.

## Audio

Todo el audio es original, generado por código (sin bibliotecas de terceros): música electrónica mínima en
re menor a 120 BPM, con los compases alineados a los cortes (3, 11, 17, 21 y 25 s), graves controlados,
silencios antes de cada golpe y efectos mecánicos sincronizados con cada plano de detalle. La mezcla baja la
música 10 dB bajo la voz y se masteriza a −14 LUFS con pico máximo de −1.2 dBFS.

```bash
pip install -r tools/requirements.txt
python tools/voice/generate_vo.py --models <carpeta con kokoro-v1.0.onnx y voices-v1.0.bin>
python tools/audio/build_audio.py
```

`build_audio.py` escribe `public/audio/master_vo.wav`, `master_novo.wav`, las pistas separadas
(`public/audio/stems/`) y `src/config/vo-timing.json`.

### Locución

La locución incluida es **provisional**: voz sintética local (Kokoro-82M, voz `em_alex`, español latinoamericano,
licencia Apache-2.0). Para la versión final se recomienda un locutor profesional: grabe cada frase por separado,
guárdela como `audio-src/vo/p1.wav … p8.wav` (48 kHz) y ejecute `python tools/audio/build_audio.py`. Los
subtítulos, el texto sincronizado y la mezcla se ajustan solos a la duración real de cada frase.

Guion: "Antes de que te vean, te escuchan. Cada palabra. Cada detalle. Cada historia. Shure SM7B. El micrófono
profesional para llevar tus ideas al sonido. Encuéntralo en Interfaz."

## Reutilizar el formato con otro producto

1. Copie esta carpeta y reemplace las fotos de `public/product/` (recortes oficiales con transparencia) y
   `public/context/`.
2. Ajuste `tools/assets/prepare_assets.py` y ejecútelo para generar las máscaras de silueta y de luz.
3. Defina en `src/config/product.ts` las placas, los planos de detalle (foco en píxeles de la foto, nunca se
   deforma ni se rota el producto) y los contextos.
4. Cambie textos y precio en `schema.ts`, tiempos y guion en `timeline.json`; regenere locución y audio.

## Procedencia de los recursos

- **Fotografías del SM7B:** biblioteca de producto de Shure
  ([shure.com/es-MX/productos/microfonos/sm7b](https://www.shure.com/es-MX/productos/microfonos/sm7b)): vista
  lateral, posterior y 3/4, y fotos de uso (podcast, voz, streaming, creación de contenido). Todas verificadas
  como SM7B; se descartaron imágenes del SM7dB, MV7, MVX2U y accesorios. Su uso publicitario corresponde a
  Interfaz como distribuidor; confirme las condiciones de uso de imágenes de Shure para su canal.
- **Logotipo de Interfaz:** archivos oficiales de interfaz.com.mx (`/assets/branding/interfaz-logo.png`,
  `/assets/logo.png`), sin redibujar ni recolorear.
- **Tipografías:** Archivo e IBM Plex Mono (SIL Open Font License, licencias en `public/fonts/`).
- **Música y efectos:** originales, sintetizados en `tools/audio/`.
- **Datos técnicos mostrados:** micrófono dinámico, patrón cardioide y respuesta plana/sonido natural, según la
  página del fabricante. No se muestran cifras ni componentes que no aparezcan en las fuentes.
