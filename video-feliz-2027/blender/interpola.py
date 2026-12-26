"""Completa las placas intermedias de los planos lentos por flujo óptico bidireccional (DIS).
Cada hueco se rellena entre las dos placas trazadas más próximas del mismo plano."""
import os, sys
from multiprocessing import Pool
import cv2, numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else "public/plates"
SAL = sys.argv[2] if len(sys.argv) > 2 else D
N, PLANOS = 1710, ((0, 540), (540, 810), (810, 1272), (1272, 1710))    # cortes en 9.0, 13.5 y 21.2 s
cv2.setNumThreads(1)

def hueco(q):
    fa, fb = q; a, b = (cv2.imread(f"{D}/{k:04d}.jpg").astype(np.float32) for k in q)
    # el flujo se calcula sobre luminancia comprimida: las luces muy brillantes no dominan
    g = [cv2.cvtColor((255 * (x / 255) ** .6).astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in (a, b)]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
    ab, ba = dis.calc(g[0], g[1], None), dis.calc(g[1], g[0], None)
    h, w = g[0].shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    R = lambda i, u: cv2.remap(i, xx + u[..., 0], yy + u[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    err = np.linalg.norm(ab + R(ba, ab), axis=2)             # consistencia ida y vuelta
    k = cv2.GaussianBlur(np.clip((err - 1.5) / 3, 0, 1), (0, 0), 3)[..., None]
    for f in range(fa + 1, fb):
        s = (f - fa) / (fb - fa); m = (R(a, -s * ab) * (1 - s) + R(b, -(1 - s) * ba) * s) * (1 - k) + (a * (1 - s) + b * s) * k
        cv2.imwrite(f"{SAL}/{f:04d}.jpg", np.clip(m, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return fb - fa - 1

if __name__ == "__main__":
    hay = [f for f in range(N) if os.path.exists(f"{D}/{f:04d}.jpg")]; q = []
    for a, b in PLANOS:
        p = [f for f in hay if a <= f < b]; q += [(x, y) for x, y in zip(p, p[1:]) if y - x > 1]
        for f in [*range(a, p[0]), *range(p[-1] + 1, b)]: cv2.imwrite(f"{SAL}/{f:04d}.jpg", cv2.imread(f"{D}/{(p[0] if f < p[0] else p[-1]):04d}.jpg"), [cv2.IMWRITE_JPEG_QUALITY, 95]); print("borde repetido", f)
    with Pool(int(os.environ.get("HILOS", 4))) as P: print("interpolados", sum(P.imap_unordered(hueco, q)), "· hueco máximo", max([y - x for x, y in q], default=0))
