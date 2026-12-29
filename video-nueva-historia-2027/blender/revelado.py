"""Revela una toma: suaviza el grano entre cuadros siguiendo el movimiento, amplía a 1080×1920, completa a 60 fps si falta algún cuadro y aplica el color aprobado.
Uso: python3 revelado.py <carpeta de cuadros> <salida.mp4> <toma> <duración s>"""
import sys, os, glob, subprocess, numpy as np, cv2
cv2.setNumThreads(2); F = np.float32
LOOK = {1: (1.08, 1.04, .22, .22), 2: (1.12, 1.05, .14, .22), 3: (1.06, 1.04, .18, .20), 4: (1.06, 1.05, .22, .22), 5: (1.06, 1.05, .26, .22), 6: (1.05, 1.03, .34, .22), 7: (1.0, 1.03, .34, .22), 8: (1.0, 1.0, .42, .22), 9: (1.12, 1.05, .08, .06)}
ASTRO = {1: (110, 170, 235), 7: (150, 130, 110), 9: (120, 175, 235)}  # resplandor (BGR) del sol y la luna
FUNDIDO = {3: (37, (.84, .66, .48, .32, .19, .09, .03))}  # la pantalla de la sala se enciende en ~0.1 s, sin destello
W, H = 1080, 1920; MATRIZ = lambda s: np.array([[.213 + .787 * s, .715 - .715 * s, .072 - .072 * s], [.213 - .213 * s, .715 + .285 * s, .072 - .072 * s], [.213 - .213 * s, .715 - .715 * s, .072 + .928 * s]], F)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gris = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
_g = {}
def malla(h, w):
    if (h, w) not in _g: _g[h, w] = np.stack(np.meshgrid(np.arange(w, dtype=F), np.arange(h, dtype=F)), -1)
    return _g[h, w]
def lleva(x, fl): return cv2.remap(x, malla(*fl.shape[:2]) + fl, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def vecino(ref, otro):
    """El cuadro vecino llevado a la posición de ref y cuánto confiar en él en cada punto."""
    f = dis.calc(gris(ref), gris(otro), None); q = lleva(otro, f).astype(F); r = ref.astype(F); d = cv2.GaussianBlur(np.abs(q - r).max(2), (0, 0), 1.6); return q, np.exp(-(d / 7.) ** 2)
def suave(ant, act, sig):
    s, w = act.astype(F) * 1.0, np.ones(act.shape[:2], F)
    for o in (ant, sig):
        if o is not None: q, k = vecino(act, o); s += q * (k * .8)[..., None]; w += k * .8
    return s / w[..., None]
def limpia_borde(x):
    """Quita el escalonado: promedia cada borde marcado a lo largo de su propia dirección, sin tocar el detalle."""
    g = cv2.cvtColor(np.clip(x, 0, 255), cv2.COLOR_BGR2GRAY); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(g, cv2.CV_32F, 0, 1) / 8; B = lambda a: cv2.GaussianBlur(a, (0, 0), 2.2); xx, yy, xy = B(gx * gx), B(gy * gy), B(gx * gy)
    an = .5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2; coh = np.sqrt((xx - yy) ** 2 + 4 * xy * xy) / (xx + yy + 1e-3); f = np.sqrt(xx + yy); m = (np.clip((coh - .72) / .2, 0, 1) * np.clip((f - 2.) / 3., 0, 1))[..., None]
    t = np.stack([np.cos(an), np.sin(an)], -1).astype(F); s = x * .22; w = .22
    for k, p in ((1.1, .19), (2.2, .13), (3.3, .07)):
        for q in (-k, k): s = s + p * cv2.remap(x, malla(*x.shape[:2]) + t * q, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); w += p
    return x + (s / w - x) * m
def medio(a, b):
    """Cuadro intermedio por flujo óptico en ambos sentidos."""
    ga, gb = gris(a), gris(b); f, g = dis.calc(ga, gb, None), dis.calc(gb, ga, None); x, y = lleva(a, g * .5).astype(F), lleva(b, f * .5).astype(F)
    ca = np.abs(lleva(f, g) + g).sum(2); cb = np.abs(lleva(g, f) + f).sum(2); wa, wb = np.exp(-cv2.GaussianBlur(ca, (0, 0), 2) / 3) + 1e-3, np.exp(-cv2.GaussianBlur(cb, (0, 0), 2) / 3) + 1e-3; return np.clip((x * wa[..., None] + y * wb[..., None]) / (wa + wb)[..., None], 0, 255).astype(np.uint8)


def main():
    dc, sal, n, dur = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); N = int(round(dur * 60)); fs = {int(f[-9:-4]): f for f in glob.glob(dc + '/?????.png')}; lee = lambda i: cv2.imread(fs[i]); sat, con, halo, vin = LOOK[n]; M = MATRIZ(sat)[::-1, ::-1]
    yy, xx = np.mgrid[0:H, 0:W].astype(F); r = np.hypot((xx - W * .5) / (W * .78), (yy - H * .52) / (H * .62)); va = np.clip((r - .55) / .70, 0, 1)[..., None] * vin; vc = np.array([30, 12, 24], F); rng = np.random.default_rng(n)
    g = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(F), (0, 0), .7) * 2.1 for _ in range(12)]
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'fast', '-crf', '11', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '2', sal], stdin=subprocess.PIPE)
    ks = sorted(fs); hechos = {}; inter = 0
    def cuadro(i):
        nonlocal inter
        if i < 0 or i >= N: return None
        if i not in hechos:
            if i in fs: hechos[i] = lee(i)
            else:
                a = max([k for k in ks if k < i], default=None); b = min([k for k in ks if k > i], default=None); inter += 1
                hechos[i] = lee(b) if a is None else lee(a) if b is None else medio(lee(a), lee(b))
            for k in [k for k in hechos if k < i - 4]: del hechos[k]
        return hechos[i]
    for i in range(N):
        x = suave(cuadro(i - 1), cuadro(i), cuadro(i + 1))
        if n in FUNDIDO and 0 < i - FUNDIDO[n][0] <= len(FUNDIDO[n][1]): q = FUNDIDO[n][1][i - FUNDIDO[n][0] - 1]; x = x * (1 - q) + lee(FUNDIDO[n][0]).astype(F) * q
        x = cv2.resize(x, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(F); x = limpia_borde(x); x = x + .45 * (x - cv2.GaussianBlur(x, (0, 0), 1.3)); x = np.clip(x @ M.T, 0, 255); x = np.clip((x - 127.5) * con + 127.5, 0, 255)
        p = cv2.resize(np.clip((x * .92 - 127.5) * 1.6 + 127.5, 0, 255), (W // 4, H // 4), interpolation=cv2.INTER_AREA); p = cv2.resize(cv2.GaussianBlur(p, (0, 0), 6.5), (W, H), interpolation=cv2.INTER_LINEAR); x += halo * p * (1 - x / 255)
        if n in ASTRO: b = np.clip((cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA).min(2) - 236) / 14, 0, 1); b = np.minimum(cv2.GaussianBlur(b, (0, 0), 4) * 3, 1) * .55 + np.minimum(cv2.GaussianBlur(b, (0, 0), 15) * 2.5, 1) * .8; x += cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.array(ASTRO[n], F) * (1 - x / 255)
        x += (vc - x) * va
        x += g[(i * 5) % 12][..., None] * (.55 + .45 * np.sin(np.pi * np.clip(x.mean(2, keepdims=True) / 255, 0, 1))); ff.stdin.write(np.clip(x + .5, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print(f'toma {n}: {N} cuadros, {inter} intermedios', flush=True)


if __name__ == '__main__': main()
