"""Genera placas derivadas de las fotografías oficiales (sin alterar el producto):

- Máscaras de luz de contorno (rim light) a partir del canal alfa del recorte oficial.
  Se calculan con la normal del borde y una dirección de luz: simulan una luz lateral
  sin deformar ni redibujar el micrófono. El color se aplica en Remotion (rojo, blanco…).
- Mosaicos de grano de película para la textura general.

Uso:  python tools/assets/prepare_assets.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "public"


def rim_masks(src: Path, out_prefix: str, lights: dict[str, tuple[float, float]], work: int = 1500,
              width_px: float = 5.0, texture: float = 0.6) -> None:
    im = Image.open(src).convert("RGBA")
    W, H = im.size
    small = im.resize((work, int(work * H / W)), Image.LANCZOS)
    arr = np.asarray(small).astype(np.float32) / 255
    A = arr[..., 3]
    lum = (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2])
    inside = A > 0.5
    # agujeros diminutos del recorte (no son huecos reales del producto) generarían puntos de luz sueltos
    holes = ndimage.binary_fill_holes(inside) & ~inside
    lab, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, lab, range(1, n + 1))
        inside |= np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz < 900])
    dist = ndimage.distance_transform_edt(inside)
    band = np.exp(-dist / width_px) * A
    Ab = ndimage.gaussian_filter(A, 6)
    gy, gx = np.gradient(Ab)
    mag = np.hypot(gx, gy) + 1e-6
    nx, ny = -gx / mag, -gy / mag  # normal hacia afuera
    # la normal sólo es fiable cerca del borde; hacia adentro se difumina
    tex = np.clip((lum - lum[inside].min()) / (np.percentile(lum[inside], 99) + 1e-6), 0, 1) if inside.any() else lum
    for name, (lx, ly) in lights.items():
        n = np.hypot(lx, ly)
        d = np.clip(nx * lx / n + ny * ly / n, 0, 1) ** 1.4
        rim = band * d * ((1 - texture) + texture * (0.35 + 1.3 * tex))
        rim = np.clip(rim / (np.percentile(rim[rim > 0.02], 99.5) + 1e-6), 0, 1) if (rim > 0.02).any() else rim
        # el borde superior de la foto (soporte cortado por el encuadre original) no recibe luz
        rim[:6, :] = 0
        # sin motas: se descartan islas de luz muy pequeñas
        lab, n = ndimage.label(rim > 0.08)
        if n:
            sizes = ndimage.sum(rim > 0.08, lab, range(1, n + 1))
            rim[np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz < 260])] = 0
        out = np.zeros((rim.shape[0], rim.shape[1], 4), np.uint8)
        out[..., :3] = 255
        out[..., 3] = (rim * 255).astype(np.uint8)
        Image.fromarray(out).resize((W // 2, H // 2), Image.LANCZOS).save(PUB / f"product/{out_prefix}-rim-{name}.png", optimize=True)
        print("rim", out_prefix, name)


def silhouette_mask(src: Path, out: Path, size: int = 1500) -> None:
    """Máscara alfa del recorte (para enmascarar luces y reflejos en CSS)."""
    im = Image.open(src).convert("RGBA")
    a = im.getchannel("A")
    m = Image.new("RGBA", im.size, (255, 255, 255, 0))
    m.putalpha(a)
    m.resize((size, size), Image.LANCZOS).save(out, optimize=True)


def grain_tiles(n: int = 8, size: tuple[int, int] = (540, 960)) -> None:
    rng = np.random.default_rng(11)
    for i in range(n):
        g = rng.standard_normal((size[1], size[0]))
        g = ndimage.gaussian_filter(g, 0.55)
        g = (g - g.min()) / (g.max() - g.min())
        v = (g * 255).astype(np.uint8)
        Image.fromarray(v, "L").save(PUB / f"fx/grain-{i}.png", optimize=True)
    print("grain", n)


if __name__ == "__main__":
    side = PUB / "product/sm7b-lateral.webp"
    # direcciones en coordenadas de imagen (x a la derecha, y hacia abajo)
    rim_masks(side, "sm7b-lateral", {
        "derecha": (1.0, -0.35),     # luz lateral desde la derecha, ligeramente alta
        "izquierda": (-1.0, -0.25),  # contraluz desde la izquierda
        "superior": (0.15, -1.0),    # cenital
    })
    rim_masks(PUB / "product/sm7b-trasera.webp", "sm7b-trasera", {"derecha": (1.0, -0.4)})
    silhouette_mask(side, PUB / "product/sm7b-lateral-mascara.png")
    silhouette_mask(PUB / "product/sm7b-trasera.webp", PUB / "product/sm7b-trasera-mascara.png")
    tq = PUB / "product/sm7b-tres-cuartos.webp"
    rim_masks(tq, "sm7b-tres-cuartos", {"derecha": (1.0, -0.35), "superior": (0.15, -1.0)})
    silhouette_mask(tq, PUB / "product/sm7b-tres-cuartos-mascara.png")
    grain_tiles()
