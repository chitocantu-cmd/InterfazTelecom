# Una nueva historia · Año Nuevo 2027 · Interfaz

Corto animado en 3D de 30 s (1080 × 1920, 60 fps). El guion visual está en [PLAN.md](PLAN.md).
**Etapa actual: validación de estilo.** Seis fotogramas y tres muestras de voz; el video se produce después de aprobarlos.

## Cómo está hecho
- `blender/figura.py`: modelado por campos de distancia (volúmenes suaves, como de barro) y materiales.
- `blender/personajes.py`: el reparto. Cada personaje se define una sola vez, así es idéntico en todas las escenas; la pose y el gesto se dan aparte.
- `blender/escenario.py`: calle, casa, Cerro de la Silla, Sierra Madre, ciudad, papel picado, fuegos y Canelo.
- `blender/cuadros.py`: las seis escenas. `python3 blender/cuadros.py <1–6> salida.png [pct] [muestras] [detalle]`
- `src/`: composición en Remotion (textos, logotipo, acabado). `npx remotion still Cuadro-1 out/cuadros/Cuadro-1.png`
- `estilo/cuadros/`: los seis fotogramas de prueba. Las placas sin texto (`public/placas/`) no se guardan en git; cada una se genera con
  `python3 blender/cuadros.py N public/placas/cuadro-N.png 100 24 1.0`.
- `audio/voces/`: muestras de voz. `une.py` une las frases con pausas; `nivela.py` ajusta el nivel sin compresor.

Python: `bpy`, `numpy`, `scikit-image`, `scipy`, `Pillow`. `node_modules` puede ser un enlace al de `../video-feliz-2027`.

## Recursos y licencias
| Recurso | Origen | Licencia |
| --- | --- | --- |
| Personajes, escenarios, papel picado | Originales de este proyecto | Propios |
| Logotipo | interfaz.com.mx, sin redibujar | Interfaz |
| Alegreya y Alegreya Sans | Huerta Tipográfica | SIL OFL 1.1 |
| Voces 1–3 | Voz sintética, Chatterbox Multilingual es-MX/LatAm (Resemble AI), timbres también sintéticos | MIT |
