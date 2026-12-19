"""Recursos de la versión "Papel" (diorama de papel recortado).

- public/papel/textura.png        textura de papel (fibras y grano), repetible sin costuras, gris medio
                                   para mezclar en "soft-light" sobre cualquier color.
- public/papel/sm7b-<vista>.png   la FOTOGRAFÍA OFICIAL del SM7B recortada como en un collage: el producto
                                   queda intacto (mismos píxeles y proporciones) y sólo se le agrega por fuera
                                   un borde de papel blanco, como un recorte de revista.

Uso:  python tools/assets/papel_assets.py
"""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public/papel"
RNG = np.random.default_rng(7)


def tileable_noise(n: int, beta: float, rng) -> np.ndarray:
    """Ruido 1/f^beta periódico (se genera en frecuencia, así se repite sin costuras)."""
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx**2 + fy**2)
    f[0, 0] = 1
    spec = (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))) / f**beta
    spec[0, 0] = 0
    x = np.real(np.fft.ifft2(spec))
    return (x - x.mean()) / x.std()


def paper_texture(n: int = 1024) -> np.ndarray:
    rng = np.random.default_rng(11)
    base = 0.55 * tileable_noise(n, 1.15, rng) + 0.35 * tileable_noise(n, 0.6, rng) + 0.25 * rng.normal(size=(n, n))
    # fibras: trazos cortos y curvos, claros y oscuros, que dan vuelta en los bordes (repetible)
    fib = np.zeros((n * 3, n * 3), np.float32)
    for _ in range(2600):
        x, y = rng.uniform(n, 2 * n, 2)
        ang = rng.uniform(0, np.pi)
        L = rng.uniform(8, 46)
        bend = rng.normal(0, 0.25)
        pts = []
        for s in np.linspace(0, 1, 8):
            a = ang + bend * s
            pts.append((x + np.cos(a) * L * s, y + np.sin(a) * L * s))
        val = rng.choice([1.0, -1.0], p=[0.6, 0.4]) * rng.uniform(0.4, 1.0)
        cv2.polylines(fib, [np.int32(pts)], False, float(val), 1, cv2.LINE_AA)
    fib = fib[n : 2 * n, n : 2 * n] + fib[0:n, n : 2 * n] + fib[2 * n :, n : 2 * n] + fib[n : 2 * n, 0:n] + fib[n : 2 * n, 2 * n :]
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6)
    tex = base * 0.09 + fib * 0.10
    img = np.clip(0.5 + tex, 0, 1)
    return (img * 255).astype(np.uint8)


def cutout(src: Path, dst: Path, size: int = 3000, border: int = 32) -> None:
    """Recorte de collage: producto intacto + borde de papel por fuera de su silueta."""
    im = Image.open(src).convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    u = size / 1500  # los parámetros del borde se pensaron a 1500 px
    a = np.array(im)
    pad = border * 3
    canvas = np.zeros((size + 2 * pad, size + 2 * pad, 4), np.uint8)
    canvas[pad : pad + size, pad : pad + size] = a
    alpha = canvas[:, :, 3]
    solid = (alpha > 128).astype(np.uint8) * 255
    # cierra huecos pequeños (entre el soporte y el cuerpo) para que el borde corra como un corte con tijera
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border * 2 + 1, border * 2 + 1))
    grown = cv2.dilate(solid, k)
    grown = cv2.morphologyEx(grown, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(41 * u) | 1, int(41 * u) | 1)))
    # contorno ligeramente irregular (hecho a mano): desplaza el borde con ruido suave
    h, w = grown.shape
    nx = cv2.GaussianBlur(RNG.normal(size=(h, w)).astype(np.float32), (0, 0), 9 * u) * 26 * u
    ny = cv2.GaussianBlur(RNG.normal(size=(h, w)).astype(np.float32), (0, 0), 9 * u) * 26 * u
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    grown = cv2.remap(grown, gx + nx, gy + ny, cv2.INTER_LINEAR)
    grown = cv2.GaussianBlur(grown, (0, 0), 1.0 * u)
    grown = np.maximum(grown, solid)  # el borde nunca invade el producto
    paper = np.zeros_like(canvas)
    tex = paper_texture(256)
    tex = np.tile(tex, (h // 256 + 1, w // 256 + 1))[:h, :w].astype(np.float32) / 255
    base = np.array([247, 243, 234], np.float32)
    paper[:, :, :3] = np.clip(base[None, None, :] * (0.92 + 0.16 * tex[:, :, None]), 0, 255).astype(np.uint8)
    paper[:, :, 3] = grown
    # producto encima del papel (composición "over" con el alfa original)
    fa = canvas[:, :, 3:4].astype(np.float32) / 255
    rgb = canvas[:, :, :3].astype(np.float32) * fa + paper[:, :, :3].astype(np.float32) * (1 - fa)
    out = np.dstack([rgb.astype(np.uint8), np.maximum(grown, canvas[:, :, 3])])
    Image.fromarray(out).save(dst, optimize=True)
    print(dst.relative_to(ROOT), out.shape[1], "x", out.shape[0], "margen", pad)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(paper_texture(1024)).save(OUT / "textura.png", optimize=True)
    print("public/papel/textura.png")
    for name in ["lateral", "tres-cuartos", "trasera"]:
        cutout(ROOT / f"public/product/sm7b-{name}.webp", OUT / f"sm7b-{name}.png")


if __name__ == "__main__":
    main()
