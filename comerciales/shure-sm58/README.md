# Shure SM58-LC · «Este año, hazte escuchar» · enero 2027

Comercial vertical para Interfaz de Monterrey (interfaz.com.mx): 18 s, 1080×1920 (9:16), 30 fps, sin locución.
Está pensado para Instagram Reels y Facebook Ads, y se renderiza localmente con Remotion.
Es un proyecto independiente del comercial del SM7B.

Archivo final: `out/Interfaz-Shure-SM58-Enero-2027.mp4`. La carpeta `out/` no se sube a Git.

## Uso

```bash
npm ci
npm run dev        # Remotion Studio
npm run render     # → out/Interfaz-Shure-SM58-Enero-2027.mp4
npm run portada    # → out/Interfaz-Shure-SM58-Enero-2027-Portada.png
```

Si no hay internet para que Remotion descargue su navegador, pase uno local con `--browser-executable=<ruta a chrome-headless-shell>`.

Las capas fotográficas (`public/sm58/`) y la música (`public/audio/sm58_musica.wav`) ya están en el repositorio.
Para regenerarlas:

```bash
pip install numpy scipy pillow soundfile pyloudnorm
python tools/assets/prepare_sm58.py   # descarga los originales de Shure y crea las capas
python tools/audio/build_music.py     # música y efectos originales
```

## Guion (storyboard)

| Tiempo | Plano | Texto |
|---|---|---|
| 00–03 s | Macro de la rejilla sobre negro profundo. Una luz rasante la recorre y revela la malla; la luz sube hasta exponer el cuadro en blanco cálido. | «Este año, hazte escuchar» |
| 03–07 s | SM58 completo, de pie en un fondo infinito blanco cálido, con luz de softbox, sombra proyectada, sombra de contacto y reflejo que recorre el metal. | «SHURE SM58» · «Una voz. Toda la presencia.» |
| 07–11 s | Tres cortes de detalle: rejilla sobre negro, banda y cuerpo, conector XLR de 3 pines. | «Claridad vocal» · «Construcción resistente» · «Diseñado para el escenario» |
| 11–14 s | Fotografía oficial de Shure: un SM58 en escenario, a contraluz. Sólo hay movimiento de cámara y la respiración de la luz existente. | — |
| 14–18 s | Cierre minimalista con el producto, el precio, la tienda, WhatsApp y el logotipo oficial de Interfaz. | SHURE SM58-LC · $2,550 MXN · IVA incluido · «Encuéntralo en nuestra tienda» · interfaz.com.mx · WhatsApp 81 2202 1700 |

## Precio

- **Verificado el 2 de enero de 2027** en https://www.interfaz.com.mx/producto/1/shure-sm58.
- La página muestra «Modelo SM58-LC · $2,550 MXN · IVA incluido».
- Sus datos estructurados dicen `price 2550`, `priceCurrency MXN`, `availability InStock`.
- El cierre incluye la leyenda «Precio vigente al 2 de enero de 2027. Sujeto a cambios y disponibilidad.».
- No hay descuentos ni promociones.
- Si el precio cambia, edite `src/config/product.ts` y vuelva a renderizar.

## Procedencia de los recursos

- **Fotografías del producto.** Son de la biblioteca de producto de Shure (products.shureweb.eu), enlazada desde la página oficial https://www.shure.com/es-MX/productos/microfonos/sm58.
  - Las URL exactas están en `tools/assets/sources.json`.
  - Sólo se usan fotos del SM58 con la banda «SHURE SM58» y sin interruptor (SM58-LC).
  - Se descartaron las del SM58S, Beta 58A, SM57, SM86 y los accesorios.
  - El micrófono no se redibuja, no se deforma y no se genera con IA. Cada capa es la foto original recortada con su propio canal alfa.
  - La profundidad de campo es un desenfoque gaussiano graduado. Las sombras se calculan a partir de la silueta real.
  - La rejilla en macro del inicio es la imagen oficial en alta resolución de la rejilla del SM58 (la misma pieza que monta el micrófono).
- **Fotografía de contexto.** Imagen oficial de uso de Shure, de la misma biblioteca. Sólo se reencuadró a 9:16.
- **Logotipo de Interfaz.** Archivo oficial del sitio (`/assets/branding/interfaz-logo.png`), sin redibujar ni recolorear.
- **Tipografía.** Inter Tight (SIL Open Font License 1.1), en `public/fonts/` con su licencia.
- **Música y efectos.** Son originales: se sintetizan por código en `tools/audio/build_music.py`, sin muestras de terceros y sin voz.
  - Instrumentos: piano de fieltro, colchón cálido, bajo suave y un pulso de fieltro.
  - Efectos discretos: el barrido de luz, aire en los cortes, el clic del seguro XLR y un brillo suave en el precio.
  - Mezcla: −15 LUFS integrados, pico −2.1 dBFS, sin golpes fuertes.

## Estructura

```
src/config/product.ts   precio, textos y datos de contacto
src/config/theme.ts     paleta, tipografía y línea de tiempo
src/scenes/             Macro, Hero, Detalles (3), Escenario, Cierre
src/components/         Reveal (texto), LightSweep (reflejo enmascarado), Label, Finish (grano y viñeta)
tools/assets/           preparación de las fotografías oficiales
tools/audio/            música original
tools/qc/stills.mjs     cuadros sueltos para revisión
```
