"""
Prepara las capas fotográficas del comercial SM58-LC a partir de fotografías OFICIALES de Shure.

Nada se redibuja: cada capa es la fotografía original de Shure recortada con su propia máscara
(canal alfa del archivo oficial), con profundidad de campo óptica simulada (desenfoque gaussiano
graduado) y sombras calculadas a partir de la silueta real del producto.

Uso:
    python tools/assets/prepare_sm58.py [--cache DIR]

Descarga (y guarda en caché) los originales desde la biblioteca de producto de Shure
(products.shureweb.eu, enlazada desde https://www.shure.com/es-MX/productos/microfonos/sm58)
y escribe las capas en public/sm58/.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "sm58"

def load_manifest() -> dict:
    return json.loads((Path(__file__).parent / "sources.json").read_text(encoding="utf-8"))


def fetch(url: str, cache: Path) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    name = url.rstrip("/").split("/")[-1]
    dst = cache / name
    if not dst.exists() or dst.stat().st_size == 0:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
            f.write(r.read())
    return dst


def rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255.0


def save_rgba(a: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA").save(path, optimize=True)


def save_rgb_jpg(a: np.ndarray, path: Path, q: int = 93) -> None:
    Image.fromarray(np.clip(a[..., :3] * 255 + 0.5, 0, 255).astype(np.uint8), "RGB").save(
        path, quality=q, subsampling=0, optimize=True
    )


def bbox(a: np.ndarray, thr: float = 0.02) -> tuple[int, int, int, int]:
    ys, xs = np.where(a[..., 3] > thr)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def crop_pad(a: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    """Recorte que admite coordenadas fuera de la imagen (rellena con transparente)."""
    h, w = a.shape[:2]
    out = np.zeros((y1 - y0, x1 - x0, a.shape[2]), np.float32)
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    out[sy0 - y0 : sy1 - y0, sx0 - x0 : sx1 - x0] = a[sy0:sy1, sx0:sx1]
    return out


def gblur(a: np.ndarray, r: float) -> np.ndarray:
    """Desenfoque gaussiano en espacio premultiplicado (sin halos oscuros en bordes)."""
    if r <= 0.05:
        return a.copy()
    from scipy.ndimage import gaussian_filter

    out = np.empty_like(a)
    if a.shape[2] == 4:
        al = a[..., 3:4]
        pm = a[..., :3] * al
        for c in range(3):
            out[..., c] = gaussian_filter(pm[..., c], r)
        out[..., 3] = gaussian_filter(a[..., 3], r)
        out[..., :3] = out[..., :3] / np.maximum(out[..., 3:4], 1e-4)
    else:
        for c in range(a.shape[2]):
            out[..., c] = gaussian_filter(a[..., c], r)
    return out


def depth_of_field(a: np.ndarray, blur_map: np.ndarray, levels=(0, 1.5, 3, 5, 8, 12)) -> np.ndarray:
    """Profundidad de campo: mezcla de varios niveles de desenfoque según un mapa de radio (px)."""
    stack = [gblur(a, r) for r in levels]
    lv = np.array(levels, np.float32)
    m = np.clip(blur_map, lv[0], lv[-1])
    out = np.zeros_like(a)
    for i in range(len(lv) - 1):
        lo, hi = lv[i], lv[i + 1]
        sel = (m >= lo) & (m <= hi)
        t = ((m - lo) / (hi - lo))[..., None]
        blend = stack[i] * (1 - t) + stack[i + 1] * t
        out = np.where(sel[..., None], blend, out)
    return out


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------------------------
def macro(src: np.ndarray) -> None:
    """00–03 s: rejilla en macro. Recorte 9:16 con margen para el movimiento de cámara."""
    # rejilla: bbox ≈ (392, 449)–(2608, 2552) en el original de 3000 px
    x0, y0, w = 850, 150, 1300
    h = int(round(w * 16 / 9))
    c = crop_pad(src, x0, y0, x0 + w, y0 + h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # plano de foco inclinado: nítido en la franja sobre el aro, se pierde hacia la cúpula y los lados
    focus_y = 1180 + (xx - w / 2) * 0.18
    d = np.abs(yy - focus_y)
    blur = smoothstep(120, 900, d) * 9.0 + smoothstep(350, 700, np.abs(xx - w / 2)) * 3.0
    c = depth_of_field(c, blur)
    save_rgba(c, OUT / "macro_rejilla.png")


def hero(src: np.ndarray) -> dict:
    """03–07 s: SM58 completo de pie sobre estudio blanco cálido. Micrófono + sombra (misma retícula)."""
    x0, y0, x1, y1 = bbox(src)
    mic = src[y0:y1, x0:x1]
    save_rgba(mic, OUT / "sm58_frente.png")
    mh, mw = mic.shape[:2]
    # lienzo de sombra en coordenadas del micrófono, con margen
    padL, padR, padT, padB = 260, 900, 200, 260
    H, W = mh + padT + padB, mw + padL + padR
    sil = np.zeros((H, W), np.float32)
    sil[padT : padT + mh, padL : padL + mw] = mic[..., 3]
    from scipy.ndimage import gaussian_filter, shift as ndshift

    # 1) sombra proyectada sobre el fondo infinito: luz principal arriba-izquierda (softbox grande),
    #    la sombra cae atrás-derecha y se abre y suaviza con la distancia a la base.
    cast = ndshift(sil, (-40, 150), order=1)
    yy = np.arange(H, dtype=np.float32)[:, None]
    base_y = padT + mh
    dist = np.clip((base_y - yy) / mh, 0, 1)  # 0 en la base, 1 en la punta
    levels = [gaussian_filter(cast, r) for r in (8, 24, 52, 90)]
    t = dist * 3
    c0 = np.where(t < 1, levels[0] * (1 - t) + levels[1] * t, 0)
    c1 = np.where((t >= 1) & (t < 2), levels[1] * (2 - t) + levels[2] * (t - 1), 0)
    c2 = np.where(t >= 2, levels[2] * (3 - t) + levels[3] * (t - 2), 0)
    castb = (c0 + c1 + c2) * (0.23 - 0.14 * dist)
    # 2) oclusión de contacto: elipses bajo la base
    xx = np.arange(W, dtype=np.float32)[None, :]
    bx = padL + mw / 2
    row = mic[-6:, :, 3].max(axis=0)
    cols = np.where(row > 0.5)[0]
    tail_w = (cols.max() - cols.min()) if len(cols) else mw * 0.5
    def ellipse(cx, cy, rx, ry):
        return np.clip(1 - (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1)
    contact = gaussian_filter(ellipse(bx + 6, base_y + 2, tail_w * 0.56, 12) ** 0.5, 5) * 0.85
    ao = gaussian_filter(ellipse(bx + 40, base_y + 6, tail_w * 1.5, 46), 22) * 0.38
    shadow = np.clip(1 - (1 - castb) * (1 - contact) * (1 - ao), 0, 1)
    out = np.zeros((H, W, 4), np.float32)
    out[..., 0] = 0.16; out[..., 1] = 0.12; out[..., 2] = 0.09  # sombra cálida, nunca gris azulado
    out[..., 3] = shadow
    save_rgba(out, OUT / "sm58_frente_sombra.png")
    return {"mic": [mw, mh], "shadowPad": [padL, padT, padR, padB]}


def rejilla_angulo(src: np.ndarray) -> dict:
    """07–08.3 s «Claridad vocal»: rejilla con el aro y la banda SHURE, sobre negro profundo."""
    x0, y0, x1, y1 = bbox(src)
    w = 1100
    h = int(round(w * 16 / 9))
    cx, cy = x1 - 470, y1 - 470  # centro de la cúpula
    c = crop_pad(src, cx - 620, cy - h // 2 - 120, cx - 620 + w, cy - h // 2 - 120 + h)
    yy, xx = np.mgrid[0 : c.shape[0], 0 : c.shape[1]].astype(np.float32)
    # foco en el frente de la cúpula (abajo-derecha); el cuerpo se va suave hacia arriba-izquierda
    fx, fy = 620 + 120, h // 2 + 120 + 120
    d = np.hypot(xx - fx, (yy - fy) * 0.8)
    blur = smoothstep(260, 900, d) * 10.0
    c = depth_of_field(c, blur)
    save_rgba(c, OUT / "detalle_rejilla.png")
    return {"size": [w, h]}


def xlr(src: np.ndarray) -> dict:
    """09.7–11 s «Diseñado para el escenario»: extremo con conector XLR de 3 pines."""
    x0, y0, x1, y1 = bbox(src)
    full = src[y0:y1, x0:x1]
    save_rgba(full, OUT / "sm58_tres_cuartos.png")
    w = 1200
    h = 1500
    c = crop_pad(src, x1 - w + 60, y1 - h + 120, x1 + 60, y1 + 120)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # foco en la cara del conector (abajo-derecha del recorte)
    fx, fy = w - 60 - 250, h - 120 - 220
    d = np.hypot(xx - fx, yy - fy)
    blur = smoothstep(240, 950, d) * 11.0
    c = depth_of_field(c, blur)
    save_rgba(c, OUT / "detalle_xlr.png")
    return {"size": [w, h], "full": [full.shape[1], full.shape[0]]}


def escenario(path: Path) -> None:
    """11–14 s: fotografía oficial de uso en escenario, reencuadrada a 9:16 sin deformar."""
    im = Image.open(path).convert("RGB")
    w, h = im.size  # 2000×2000
    cw = int(round(h * 9 / 16))
    x0 = w - cw  # el micrófono está en la mitad derecha
    im.crop((x0, 0, x0 + cw, h)).save(OUT / "contexto_escenario.jpg", quality=93, subsampling=0)


def fondos() -> None:
    """Fondo infinito blanco cálido con caída de luz de softbox y grano fino (evita bandas)."""
    rng = np.random.default_rng(58)
    W, H = 1080, 1920
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hi = np.array([248, 245, 239], np.float32) / 255  # centro iluminado
    lo = np.array([226, 218, 206], np.float32) / 255  # caída hacia las orillas

    def save_bg(name, cx, cy, rx, ry, floor=False):
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        t = smoothstep(0.0, 1.35, d)[..., None]
        img = hi * (1 - t) + lo * t
        if floor:
            # curva del fondo infinito: el piso recibe más luz que la pared, transición muy suave
            f = smoothstep(1250, 1750, yy)[..., None]
            img = img * (1 - 0.35 * f) + (hi * 0.995) * (0.35 * f)
        img = img + rng.normal(0, 1.1 / 255, img.shape).astype(np.float32)
        save_rgb_jpg(img, OUT / name, 95)

    save_bg("fondo_estudio.jpg", 430, 760, 900, 1250, floor=True)
    save_bg("fondo_cierre.jpg", 540, 700, 950, 1300)
    # grano de película: 6 cuadros neutros (gris medio) para mezclar en overlay
    for i in range(6):
        g = rng.normal(0.5, 0.11, (960, 540)).astype(np.float32)
        g = np.clip(g, 0, 1)
        Image.fromarray((g * 255).astype(np.uint8), "L").resize((1080, 1920), Image.BILINEAR).save(
            OUT / f"grano_{i}.png", optimize=True
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(ROOT / "tools" / "assets" / ".cache"))
    args = ap.parse_args()
    cache = Path(args.cache)
    man = load_manifest()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {k: fetch(v["url"], cache) for k, v in man["fotos"].items()}
    meta = {}
    macro(rgba(files["rejilla_macro"]))
    meta["hero"] = hero(rgba(files["frente"]))
    meta["rejilla"] = rejilla_angulo(rgba(files["rejilla_angulo"]))
    meta["xlr"] = xlr(rgba(files["tres_cuartos"]))
    escenario(files["escenario"])
    fondos()
    (OUT / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
