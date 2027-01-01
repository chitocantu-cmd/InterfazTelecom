# Producciones Caballo · «Que comience el espectáculo del 2027»

Felicitación vertical de 22 s (1080×1920, 30 fps) hecha en Remotion con un escenario de concierto en Three.js.

| Tiempo | Escena |
|---|---|
| 0–4 | Los reflectores se encienden uno por uno · GRACIAS POR SER PARTE DE NUESTRO 2026 |
| 4–8 | Vuelo sobre el escenario, bocinas, consola y público · UN AÑO LLENO DE GRANDES MOMENTOS |
| 8–12 | 3, 2, 1 en las pantallas LED y medio segundo de silencio |
| 12–17 | 2027, pirotecnia y confeti · ¡FELIZ AÑO NUEVO! |
| 17–22 | El caballo sale de la pantalla LED · QUE ESTE 2027 ESTÉ LLENO DE ÉXITO Y GRANDES MOMENTOS |

- `src/util.ts` tiempos clave · `src/escenario.ts` escenario, luces y cámara · `src/pantalla.ts` contenido LED · `src/textos.ts` tipografía · `src/sistemas.ts` haces, chispas y acabado
- `audio/musica.py` tema original sincronizado (120 BPM)

## Volver a generarlo

1. Poner el logotipo animado en `marca/logo-animado.mov` (no se publica aquí por ser material del cliente) y extraer sus 150 cuadros:
   `ffmpeg -i marca/logo-animado.mov -vf "median=radius=1,gblur=.6,scale=1080:-2:flags=area,hqdn3d=2:2:3:3,curves=all='0/0 .045/0 .2/.17 1/1'" -start_number 0 -q:v 2 public/caballo/%03d.jpg`
2. `npm install`, `npm run audio` (requiere numpy, scipy, soundfile, pyloudnorm y la biblioteca VSCO-2 CE en `$VSCO`) y `npm run render`

## Licencias

Música, escenario y animación originales. Metales: VSCO-2 CE (CC0). Público y pirotecnia: FSD50K/Freesound (CC0, ver `audio/sonidos/FUENTES.md`). Tipografía Saira (SIL OFL). Logotipo: propiedad de Producciones Caballo.
