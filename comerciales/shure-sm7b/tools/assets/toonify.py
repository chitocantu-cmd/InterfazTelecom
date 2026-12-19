"""
Versión cartoon (cómic pop) de las fotografías oficiales, para la variante "Cartoon" del comercial.

El producto NO se redibuja: se toma el recorte oficial y se le aplica sombreado plano (cel shading) y
tinta sobre los mismos píxeles. La silueta, las proporciones y cada pieza quedan exactamente como en la
foto de Shure; sólo cambia el tratamiento.

  producto  → public/toon/product/<nombre>.png   (RGBA, mismo tamaño que el original)
  contextos → public/toon/context/<nombre>.jpg   (tinta negra + semitono sobre papel)

Uso: python tools/assets/toonify.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "public"
OUT = PUB / "toon"

INK = np.array([20, 18, 22], np.float32)
PAPER = np.array([246, 240, 228], np.float32)


def _remove_specks(mask: np.ndarray, min_area: int) -> np.ndarray:
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_area
    return keep[lab]


def _keep_long(mask: np.ndarray, min_len: int) -> np.ndarray:
    """Conserva sólo trazos largos (bordes reales de piezas), no la textura de la espuma."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    span = np.maximum(stats[:, cv2.CC_STAT_WIDTH], stats[:, cv2.CC_STAT_HEIGHT])
    keep = span >= min_len
    keep[0] = False
    return keep[lab]


def toon_product(src: Path, out: Path, tones: list[tuple[int, int, int]], outline: int = 16,
                 inner: int = 5, smooth: int = 4, band_sigma: float = 11, median: int = 25,
                 spec_pct: float = 99.0, sticker: int = 26) -> None:
    """band_sigma/median: cuánto se simplifican las manchas de tono (alto para la espuma, bajo para
    piezas con serigrafía como la placa posterior)."""
    im = np.asarray(Image.open(src).convert("RGBA"))
    rgb = im[..., :3].copy()
    alpha = im[..., 3]
    inside = alpha > 127
    H, W = alpha.shape
    k = W / 3000  # escala de los parámetros respecto a 3000 px

    # 1) suavizado que respeta bordes: aplana la espuma y el metal en zonas grandes
    work = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for _ in range(smooth):
        work = cv2.bilateralFilter(work, 9, 40, 9)
    if smooth > 1:
        work = cv2.edgePreservingFilter(work, flags=cv2.RECURS_FILTER, sigma_s=40, sigma_r=0.25)
    lum_s = cv2.cvtColor(work, cv2.COLOR_RGB2GRAY).astype(np.float32)
    lum = cv2.resize(lum_s, (W, H), interpolation=cv2.INTER_CUBIC)
    # para las bandas se usa una versión aún más suave: la espuma queda en manchas limpias, no en granos
    lum_b = cv2.GaussianBlur(lum, (0, 0), band_sigma * k)

    # 2) tonos planos: se normaliza la luminancia del objeto y se corta en bandas
    vals = lum[inside]
    lo, hi = np.percentile(vals, 2), np.percentile(vals, 99.6)
    n = np.clip((lum_b - lo) / (hi - lo + 1e-6), 0, 1)
    edges_t = [0.2, 0.42, 0.7]  # cortes entre tonos (oscuro → claro)
    band = np.digitize(n, edges_t)
    # limpieza de islas pequeñas de cada tono (moda local)
    band = band.astype(np.uint8)
    for _ in range(2):
        band = cv2.medianBlur(band, int(median * k) | 1)
    pal = np.array(tones, np.float32)
    col = pal[np.clip(band, 0, len(pal) - 1)]

    # 3) tinta interior: contornos de las bandas grandes + bordes fuertes de la foto
    small = cv2.GaussianBlur(lum_s, (0, 0), 2.2).astype(np.uint8)
    canny = cv2.Canny(small, 34, 84)
    canny = cv2.resize(canny, (W, H), interpolation=cv2.INTER_NEAREST) > 0
    canny = _keep_long(canny, int(90 * k))
    lines = cv2.dilate(canny.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(inner * k) | 1,) * 2)) > 0

    # 4) contorno exterior grueso, dibujado HACIA ADENTRO de la silueta (no la engorda)
    ins_u8 = inside.astype(np.uint8)
    er = cv2.erode(ins_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(outline * k) * 2 + 1,) * 2))
    rim = (ins_u8 > 0) & (er == 0)

    ink = (lines | rim) & inside
    col[ink] = INK
    # luces altas y serigrafía (logotipo, marcas de los interruptores) tomadas de la foto original, nítidas
    lum_o = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.2 * k)
    spec = (lum_o > max(np.percentile(lum_o[inside], spec_pct), 120)) & inside
    spec = _remove_specks(spec, int(60 * k * k))
    col[spec] = np.array([252, 252, 250], np.float32)

    outa = np.dstack([col.astype(np.uint8), alpha])
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(outa, "RGBA").save(out, optimize=True)
    print("toon", out.name)

    # versión "estampa": borde de papel alrededor de la silueta (por fuera) para fondos de color,
    # y la silueta ampliada sola, que Remotion usa como máscara para la sombra dura de cómic
    r = int(sticker * k)
    dil = cv2.dilate(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    dil = cv2.GaussianBlur(dil, (0, 0), 1.2 * k)
    st = np.zeros_like(outa)
    st[..., :3] = PAPER.astype(np.uint8)
    st[..., 3] = dil
    a = alpha[..., None].astype(np.float32) / 255
    st[..., :3] = (outa[..., :3] * a + st[..., :3] * (1 - a)).astype(np.uint8)
    # el corte superior de la foto (soporte) no lleva borde: el producto cuelga del borde del cuadro
    st[: r + 2, :, 3] = alpha[: r + 2]
    Image.fromarray(st, "RGBA").save(out.with_name(out.stem + "-estampa.png"), optimize=True)
    sil = np.zeros((H, W, 4), np.uint8)
    sil[..., :3] = 255
    sil[..., 3] = st[..., 3]
    Image.fromarray(sil, "RGBA").resize((W // 2, H // 2), Image.LANCZOS).save(out.with_name(out.stem + "-silueta.png"), optimize=True)


def halftone(gray: np.ndarray, cell: int, angle: float = 45.0) -> np.ndarray:
    """Semitono de puntos: 1 = tinta. `gray` 0 (negro) … 1 (blanco)."""
    H, W = gray.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.deg2rad(angle)
    u = (xx * np.cos(a) + yy * np.sin(a)) / cell
    v = (-xx * np.sin(a) + yy * np.cos(a)) / cell
    du = u - np.floor(u) - 0.5
    dv = v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv)  # 0 en el centro de la celda … 0.707 en la esquina
    r = np.sqrt(np.clip(1 - gray, 0, 1) / np.pi)  # radio con área proporcional a la oscuridad
    return d < r


def toon_context(src: Path, out: Path, long_side: int = 1600, accent: tuple[int, int, int] | None = None) -> None:
    im = Image.open(src).convert("RGB")
    s = long_side / max(im.size)
    im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    rgb = np.asarray(im)
    work = rgb.copy()
    for _ in range(3):
        work = cv2.bilateralFilter(work, 9, 45, 9)
    gray = cv2.cvtColor(work, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = cv2.GaussianBlur(gray, (0, 0), 1.2)
    lo, hi = np.percentile(g, 3), np.percentile(g, 97)
    g = np.clip((g - lo) / (hi - lo + 1e-6), 0, 1)

    # tres zonas: tinta llena, semitono, papel
    solid = g < 0.2
    mid = (g >= 0.2) & (g < 0.72)
    shade = np.clip((g - 0.2) / 0.52, 0, 1)  # 0 = oscuro … 1 = claro dentro de la zona media
    dots = halftone(0.25 + 0.7 * shade, cell=9, angle=45) & mid

    # líneas de tinta a partir de bordes (umbral adaptativo sobre la imagen suavizada)
    g8 = (g * 255).astype(np.uint8)
    edges = cv2.adaptiveThreshold(cv2.medianBlur(g8, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 6) == 0
    edges &= _remove_specks(edges, 40)

    col = np.empty(rgb.shape, np.float32)
    col[:] = PAPER
    if accent is not None:
        # las luces de fondo toman el color de marca, muy suave
        acc = np.array(accent, np.float32)
        light = g > 0.86
        col[light] = PAPER * 0.82 + acc * 0.18
    col[dots] = INK
    col[solid | edges] = INK
    Image.fromarray(col.astype(np.uint8)).save(out, quality=90)
    print("toon", out.name)


if __name__ == "__main__":
    grays = [(38, 38, 44), (78, 80, 88), (128, 131, 140), (196, 199, 206)]
    for name in ["sm7b-lateral", "sm7b-tres-cuartos"]:
        toon_product(PUB / f"product/{name}.webp", OUT / f"product/{name}.png", grays)
    # la placa posterior lleva el logotipo y las marcas de los interruptores: se simplifica poco
    toon_product(PUB / "product/sm7b-trasera.webp", OUT / "product/sm7b-trasera.png", grays,
                 smooth=1, band_sigma=1.5, median=5, spec_pct=96.5)
    (OUT / "context").mkdir(parents=True, exist_ok=True)
    for name, ext in [("podcast", "jpg"), ("voz", "webp"), ("streaming", "jpg"), ("contenido", "jpg")]:
        toon_context(PUB / f"context/{name}.{ext}", OUT / f"context/{name}.jpg")
