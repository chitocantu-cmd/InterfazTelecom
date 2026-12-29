"""Elige qué cuadros intermedios hay que rodar de verdad: donde el flujo óptico no explica bien el movimiento (manos rápidas, parpadeos, luces).
Mide el peor recuadro del cuadro, no el promedio, para que no se escape una mano pequeña.
Uso: python3 intermedios.py <carpeta de cuadros> <lista.txt> [umbral]"""
import sys, glob, cv2, numpy as np, revelado as R
d, sal, um = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else .30
fs = {int(f[-9:-4]) for f in glob.glob(d + '/?????.png')}; L = lambda i: cv2.imread(f'{d}/{i:05d}.png'); P = []
for i in sorted(fs):
    if i + 1 in fs or i + 2 not in fs: continue
    a, b = L(i), L(i + 2); ga, gb = R.gris(a), R.gris(b); f, g = R.dis.calc(ga, gb, None), R.dis.calc(gb, ga, None); x, y = R.lleva(a, g * .5).astype(np.float32), R.lleva(b, f * .5).astype(np.float32)
    e = (cv2.GaussianBlur(np.abs(x - y).max(2), (0, 0), 1.5) > 40).astype(np.float32); P.append((i + 1, float(cv2.blur(e, (36, 36)).max())))
mal = [i for i, e in P if e > um]; open(sal, 'w').write('\n'.join(map(str, mal))); q = np.array([e for _, e in P]); print(d.split('/')[-1], len(P), 'por revisar ·', len(mal), 'por rodar · percentiles', [round(float(np.percentile(q, k)), 2) for k in (25, 50, 75, 90, 100)], flush=True)
