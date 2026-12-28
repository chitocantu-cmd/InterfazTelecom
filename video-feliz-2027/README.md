# Interfaz · Feliz 2027 — «Conectados hacia el futuro»

Felicitación de Año Nuevo de Interfaz. Vertical 9:16, 1080 × 1920, 60 fps, 28.5 s.
La pieza terminada es `out/Interfaz-Feliz-2027.mp4` (la carpeta `out/` no se versiona por su peso).

## La idea

Las barras con punto del logotipo de Interfaz son, vistas de otro modo, fuegos artificiales subiendo.
Toda la pieza trabaja hacia esa revelación: la fibra dibuja el 2026, recorre la ciudad, construye el
2027 y, al final, los cohetes suben y **se convierten en las once barras del logotipo**, con el primer
amanecer del año detrás del Cerro de la Silla.

| Tiempo | Escena | Texto |
| --- | --- | --- |
| 0–4 s | 2026 de fibra y partículas; la cámara lo rodea y cruza el «0» | UN AÑO DE GRANDES PROYECTOS |
| 4–9 s | Vuelo por la ciudad: edificios, escenario con pantalla LED, carpas, torre, cámara, avenidas de fibra | GRACIAS POR CRECER CON NOSOTROS |
| 9–13.5 s | El 2026 se deshace; cuenta 3 · 2 · 1 a tempo; vacío | — |
| 13.5–21.2 s | Nace el 2027 monumental; fuegos, confeti | ¡FELIZ AÑO NUEVO! · Nuevos retos. Grandes proyectos. Infinitas conexiones. |
| 21.2–28.5 s | Cohetes → barras del logotipo; amanecer | SIGAMOS CONECTANDO EL FUTURO · Nuestros mejores deseos para este 2027 · interfaz.com.mx |

## Cómo está hecha

1. **Blender Cycles** (`blender/`): modelado procedural y trazado de rayos de numerales, ciudad, agua,
   cerro y logotipo (vectorizado del original en `logo-oficial.jpg`). `timeline.py` es la única línea de
   tiempo; exporta cámara, golpes y fuegos a `public/scene/` para que todo lo demás coincida.
2. **Remotion + Three.js** (`src/`): 26 000 partículas que forman 2026 → 3 → 2 → 1 → 2027, fuegos,
   confeti, fibra, resplandor, rayos y acabado, a 60 fps nativos sobre las placas de Blender.
3. **Tipografía cinética** (`src/Titles.tsx`): Bebas Neue y Barlow Condensed.
4. **Audio** (`audio/`): partitura original a 120 BPM, efectos sincronizados con `public/scene/cam.json`
   y mezcla a −14 LUFS.

## Volver a producirla

```bash
npm install
```

```bash
pip install bpy numpy scipy soundfile opencv-python-headless pyloudnorm
```

Placas 3D (varias horas en CPU; se puede interrumpir y reanudar):

```bash
npm run placas
```

Audio (requiere ffmpeg con Rubber Band y la biblioteca VSCO-2 CE; su ruta va en `VSCO`):

```bash
VSCO=/ruta/a/VSCO-2-CE npm run audio
```

Película:

```bash
npm run render
```

Versión ligera para WhatsApp (menos de 10 MB, 720×1280 a 30 fps): `./exporta-whatsapp.sh`.

- Las placas se trazan a 810 × 1440. El comando anterior traza un cuadro de cada dos y completa los
  intermedios por flujo óptico; en la versión entregada, los tramos con cámara rápida (vuelo, cuenta y
  salida del logotipo) se trazaron cuadro por cuadro. Para hacerlo así, usa `--step 1`.
- `public/scene/ultimo-2027.jpg` es el cuadro 1271 sin títulos: alimenta el fundido hacia el logotipo.
  Si cambias la escena del 2027, vuelve a exportarlo.
- Textos y tiempos: `src/Titles.tsx`.
- Frases, posición y ritmo de la locución: `audio/voz.json`; usa la voz elegida, `1-mujer-luminosa`.
  Para usar un locutor real, guarda su grabación en `audio/`, ponla en `"toma"`, ajusta los cortes
  y ejecuta de nuevo el audio.

- Voces alternativas ya sincronizadas: `audio/voces/`. Para mezclar una sin tocar la principal:
  `cd audio && VOZ=voces/7-hombre-grave.json SALIDA=../out/voz7.wav python3 mezcla.py`.
  La 0 es la de la primera versión (`audio/locucion.wav`) y las 1–4, la primera tanda. Las 5–9 usan otro motor a 48 kHz, van a su velocidad
  original (sin estirar) y llevan `"proceso": "natural"`: compresión, ecualización y sala más ligeras.
  Las 10 y 11 son la tanda tranquila: registro de conversación, sin exclamaciones ni realce de agudos
  (`"brillo"`) y con la música más abajo bajo la voz.
  `muestra-1/2/3` son tres interpretaciones del guion nuevo (hombre, tono de plática) con Chatterbox
  para español de México, sin compresor, ecualización ni eco. `voz_mx.py` es el generador.

## Licencias

| Recurso | Origen | Licencia |
| --- | --- | --- |
| Logotipo | interfaz.com.mx | Propiedad de Interfaz |
| Música y efectos | Originales, compuestos en `audio/partitura.py` y `audio/efectos.py` | Propios del proyecto |
| Muestras orquestales | VSCO-2 Community Edition (Versilian Studios) | CC0 1.0 |
| Locución principal (voz 1) y voces 0–4 | Voz sintética, Qwen3-TTS 1.7B VoiceDesign | Apache 2.0 |
| Muestras 1–3 | Voz sintética, Chatterbox Multilingual es-MX/LatAm (Resemble AI), con timbres también sintéticos | MIT |
| Voces 5–11 | Voz sintética, VoxCPM2 (la 7 parte de la voz *Rodrigo* incluida en ZONOS3-Mini) | Apache 2.0 |
| Bebas Neue, Barlow Condensed | Fontsource | SIL OFL 1.1 |
| Modelos 3D | Procedurales, propios | Propios del proyecto |
| Remotion | remotion.dev | Gratuita para empresas de hasta 3 personas; las más grandes requieren licencia de empresa |
