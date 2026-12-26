"""Vectoriza el logotipo oficial (interfaz.com.mx/assets/logo.png) sin redibujarlo: contornos subpíxel."""
import json, os
import numpy as np, cv2
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(os.path.join(HERE, "logo-oficial.jpg")).astype(np.float32) / 255
K = 4
im = cv2.resize(im, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
im = cv2.GaussianBlur(im, (0, 0), 3.2)
b, g, r = cv2.split(im)

def contours(mask):
    cs, hi = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for i, c in enumerate(cs):
        if hi[0][i][3] != -1 or len(c) < 40:
            continue
        ext = smooth(c[:, 0, :])
        holes, j = [], hi[0][i][2]
        while j != -1:
            if len(cs[j]) > 40:
                holes.append(smooth(cs[j][:, 0, :]))
            j = hi[0][j][0]
        out.append((ext, holes))
    return out

def smooth(p, w=7):
    p = p.astype(float)
    k = np.hanning(w + 2)[1:-1]; k /= k.sum()
    q = np.vstack([p[-w:], p, p[:w]])
    q = np.c_[np.convolve(q[:, 0], k, "same"), np.convolve(q[:, 1], k, "same")][w:-w]
    s = Polygon(q).buffer(0).simplify(0.9)
    if s.geom_type != "Polygon": s = max(s.geoms, key=lambda a: a.area)
    return np.array(s.exterior.coords)[:-1] / K

ink = r > 0.5                       # contorno blanco + barras rojas
red = (r > 0.55) & (g < 0.42)
H, W = ink.shape
res = {"w": W / K, "h": H / K, "outline": [], "fill": [], "red": []}
for e, h in contours(ink):
    res["outline"].append({"e": e.round(2).tolist(), "h": [x.round(2).tolist() for x in h]})
for e, h in contours(red):
    res["red"].append({"e": e.round(2).tolist(), "h": []})
print("contornos", len(res["outline"]), "rojos", len(res["red"]), [ (round(Polygon(o['e']).area), len(o['h'])) for o in res['outline']])
json.dump(res, open(os.path.join(HERE, "logo.json"), "w"))

def path(pts): return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W/K:.0f} {H/K:.0f}">']
svg.append('<path fill="#050505" d="' + "".join(path(o["e"]) for o in res["outline"]) + '"/>')
svg.append('<path fill="#fff" fill-rule="evenodd" d="' + "".join(path(o["e"]) + "".join(path(h) for h in o["h"]) for o in res["outline"]) + '"/>')
svg.append('<path fill="#fb1a12" d="' + "".join(path(o["e"]) for o in res["red"]) + '"/></svg>')
open(os.path.join(HERE, "..", "public", "brand", "interfaz-logo.svg"), "w").write("".join(svg))
