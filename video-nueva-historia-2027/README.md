# Una nueva historia · Año Nuevo 2027 · Interfaz

Corto animado en 3D de 30 s (1080 × 1920, 60 fps). El guion visual está en [PLAN.md](PLAN.md).
La historia: Lucía le da a su papá Beto una estrella de papel antes de su último proyecto del año. La estrella lo acompaña en el chaleco todo el día y vuelve con él a casa para los fuegos artificiales.

## Cómo está hecho
1. **Personajes y escenarios** (`blender/`, Blender como módulo de Python, Cycles)
   - `figura.py`: modelado por campos de distancia (volúmenes suaves, como de barro) y materiales.
   - `personajes.py`: el reparto. Cada personaje se define una sola vez, así es idéntico en todas las escenas.
   - `actor.py`: esqueleto, gestos, parpadeo, respiración y ropa de cada personaje.
   - `escenario.py` y `cuadros.py`: calle, casa, Cerro de la Silla, ciudad, papel picado, fuegos y Canelo.
   - `pelicula.py` y `tomas.py`: las nueve tomas animadas.
2. **Render de las tomas**: `blender/rodaje.sh <carpeta> 75 5 30 1.25` (si se corta, continúa donde iba). Luego `intermedios.py` elige los cuadros a 60 fps que hay que rodar de verdad y `SOLO=lista.txt python3 pelicula.py N <carpeta>/tN 75 5 60 0/1 0 99 1.25` los rueda; el revelado completa el resto siguiendo el movimiento.
3. **Revelado**: `python3 blender/revelado.py <carpeta>/tN public/tomas/tN.mp4 N <duración>` suaviza el grano siguiendo el movimiento, amplía a 1080 × 1920 y aplica el color.
4. **Audio** (`audio/`): `musica.py` (partitura original), `efectos.py` (sonido directo), `mezcla.py` (voz, música y efectos a −16 LUFS) → `public/audio/mezcla.wav`. `tiempos.py` guarda los momentos del montaje. Requiere `fluidsynth` y la variable `SF2` con la ruta a FluidR3_GM.sf2.
5. **Montaje en Remotion** (`src/`): `Corto.tsx` une tomas, transiciones de papel recortado, textos, logotipo y audio. `npx remotion render NuevaHistoria out/Interfaz-Una-Nueva-Historia-2027.mp4`

`estilo/cuadros/` conserva los seis fotogramas aprobados y `audio/voces/` las muestras de voz (se usó la 1, «cercana»). Los cuadros y las tomas renderizadas no se guardan en git.

Python: `bpy`, `numpy`, `scipy`, `scikit-image`, `opencv-python-headless`, `Pillow`, `soundfile`, `mido`, `pyloudnorm`. `node_modules` puede ser un enlace al de `../video-feliz-2027`.

## Recursos y licencias
| Recurso | Origen | Licencia |
| --- | --- | --- |
| Personajes, escenarios, papel picado | Originales de este proyecto | Propios |
| Logotipo | interfaz.com.mx, sin redibujar | Interfaz |
| Alegreya y Alegreya Sans | Huerta Tipográfica | SIL OFL 1.1 |
| Voces 1–3 | Voz sintética, Chatterbox Multilingual es-MX/LatAm (Resemble AI), timbres también sintéticos | MIT |
| Música «La estrella de papel» | Partitura original de este proyecto | Propia |
| Guitarra | FluidR3 GM (Frank Wen) | MIT |
| Piano, cuerdas, arpa y campanas | VSCO 2 Community Edition (Versilian Studios) | CC0 1.0 |
| Sonidos reales | Freesound / FSD50K, lista en `audio/sonidos/FUENTES.md` | CC0 1.0 |
