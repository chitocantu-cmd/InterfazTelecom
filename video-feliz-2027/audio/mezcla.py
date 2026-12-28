"""Mezcla final: locución + música + efectos → public/audio/mezcla.wav (-14 LUFS, pico real ≤ -1 dB)."""
import json, subprocess, sys
from scipy.ndimage import maximum_filter1d
from motor import *
import pyloudnorm as pyln
D = os.environ.get("TMP_AUDIO", "/tmp"); AQUI = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.environ.get("VOZ", AQUI + "/voz.json")))   # toma, cortes y posición de cada frase
SALIDA = os.environ.get("SALIDA", AQUI + "/../public/audio/mezcla.wav")
mus, fx = np.load(D + "/musica.npy").astype(float), np.load(D + "/efectos.npy").astype(float); L = len(mus)
met = pyln.Meter(SR); lufs = lambda x: met.integrated_loudness(x)
db = lambda v: 10 ** (v / 20)

def shelf(x, f, g, hi=True, q=.707):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w) / (2 * q); r = 2 * A ** .5 * s; k = 1 if hi else -1
    b = [A*((A+1)+k*(A-1)*c+r), -2*k*A*((A-1)+k*(A+1)*c), A*((A+1)+k*(A-1)*c-r)]; a = [(A+1)-k*(A-1)*c+r, 2*k*((A-1)-k*(A+1)*c), (A+1)-k*(A-1)*c-r]
    return sosfilt(np.array([[*np.array(b)/a[0], 1, a[1]/a[0], a[2]/a[0]]]), x, axis=0)
def campana(x, f, g, q=1.):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w) / (2 * q); a0 = 1 + s / A
    return sosfilt(np.array([[(1+s*A)/a0, -2*c/a0, (1-s*A)/a0, 1, -2*c/a0, (1-s/A)/a0]]), x, axis=0)
def nivel(x, ms=12):                                 # envolvente RMS
    m = (x ** 2).mean(1) if x.ndim == 2 else x ** 2; k = int(ms / 1000 * SR); c = np.cumsum(np.pad(m, (k, k), 'edge')); return np.sqrt(np.maximum((c[2*k:] - c[:-2*k]) / (2 * k), 1e-12))[:len(m)]
def suaviza(g, at, rel):                             # ataque/caída sobre ganancia en dB (paso de 1 ms)
    h = SR // 1000; q = g[::h].copy(); a, r = np.exp(-1 / at), np.exp(-1 / rel); y = q[0]; o = np.empty_like(q)
    for i, v in enumerate(q): c = a if v < y else r; y = c * y + (1 - c) * v; o[i] = y
    return np.interp(np.arange(len(g)), np.arange(len(q)) * h, o)
def compresor(x, umbral, razon, at=8, rel=90, det=None):
    n = 20 * np.log10(nivel(x if det is None else det)); return x * db(suaviza(np.minimum(0, (umbral - n) * (1 - 1 / razon)), at, rel))[:, None]

# ───── locución ─────
raw, sr = sf.read(os.path.join(AQUI, V["toma"])); raw = raw if raw.ndim == 1 else raw.mean(1)
voz = np.zeros((L, 1))
CEDE = np.ones(L)
def estira(x, k):                                    # Rubber Band conserva tono y formantes
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={k}:formant=preserved:pitchq=quality:transients=smooth", "-f", "f64le", "-"], input=x.tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout).copy()
for f in V["frases"]:
    a, b = f["corte"]; s = raw[int(a * sr):int(b * sr)].copy(); e = min(len(s) // 4, int(.03 * sr)); s[:int(.008*sr)] *= np.linspace(0, 1, int(.008*sr)); s[-e:] *= np.linspace(1, 0, e)
    s = estira(s, f["tempo"]) if abs(f.get("tempo", 1) - 1) > .004 else s; s = resample(s, int(len(s) * SR / sr)); i = int(f["en"] * SR); voz[i:i+len(s), 0] += s * db(f.get("g", 0)); f["fin"] = f["en"] + len(s) / SR
    if f.get("ataque"): m = int(.45 * SR); voz[i:i+m, 0] *= db(f["ataque"] * np.clip(np.linspace(2.2, 0, m), 0, 1))   # asegura la primera sílaba
    CEDE[max(0, i - SR // 5):i + len(s) + SR // 5] = f.get("cede", 1)
CEDE = filt(CEDE, 'low', 2, 1, True)
if V.get("proceso") == "natural":                    # respeta la interpretación: poca ecualización y compresión suave
    BR = V.get("brillo", 1)                          # 0 = timbre original de la toma, sin realce de agudos
    voz = filt(voz, 'high', 70); voz = campana(voz, 250, -1.2, .8); voz = campana(voz, 4200, 1.4 * BR, .7); voz = shelf(voz, 8000, 3.0 * BR)
    voz *= .1 / np.sqrt((voz[nivel(voz) > .02] ** 2).mean()); voz = compresor(voz, -20, 2.0, 12, 140); SALA = (.045, .022)
else:
    voz = filt(voz, 'high', 85); voz = campana(voz, 280, -2.0, .9); voz = campana(voz, 3400, 2.6, .8); voz = shelf(voz, 8500, 3.0)
    voz *= .1 / np.sqrt((voz[nivel(voz) > .02] ** 2).mean()); voz = compresor(voz, -23, 2.6, 6, 80); voz = compresor(voz, -15, 4, 2, 40)
    sib = filt(voz, 'band', [5500, 9800]); ns = 20 * np.log10(nivel(sib, 4)); voz = voz - sib * (1 - db(suaviza(np.minimum(0, (-31 - ns) * .6), 1, 25)))[:, None]
    SALA = (.075, .050)
est = np.repeat(voz, 2, 1); amb = rev(est, ir(.45, .004, 7000, 7)) * SALA[0] + rev(est, ir(2.2, .035, 6000, 8)) * SALA[1]
est = est + amb; est *= db(V.get("lufs", -15.5) - lufs(est[:N])) 

# ───── la música cede su lugar a la voz ─────
act = np.clip((20 * np.log10(nivel(voz, 40)) + 44) / 14, 0, 1)
if V.get("anticipa"):                                # abre el espacio antes de la primera sílaba, sin cerrarlo antes de la última
    n = int(V["anticipa"] * SR); act = maximum_filter1d(act, n, origin=-(n // 2 - 1))
g = suaviza(-act, 70, 420) * CEDE
g = np.concatenate([g[int(.09 * SR):], np.zeros(int(.09 * SR))])   # se anticipa 90 ms
def cede(x, graves, medios):
    lo = filt(x, 'low', 180, 2); return lo * db(g * graves)[:, None] + (x - lo) * db(g * medios)[:, None]
mus = shelf(campana(mus, 330, -2.5, .8), 75, -2.0, hi=False); mus = shelf(mus, 3000, 4.5); mus = shelf(mus, 9000, 4.0); mus *= db(-17.0 - lufs(mus[int(13.5*SR):int(21.5*SR)]))
AUTO = env([(0,0),(1.5,.5),(9.5,1.5),(11.5,2.0),(13.2,3.5),(13.5,4.5),(14.7,2.0),(19.4,1.0),(20.0,2.4),(21.3,2.6),(21.8,2.5),(25.6,2.5),(26.4,4.5),(28.5,4)], L)
fx = shelf(fx, 110, -9.0, hi=False); fx = shelf(fx, 5000, 2.0)
mez = cede(mus * db(AUTO)[:, None], 3.0, 7.5) * 1.55 + cede(fx, 2, 5) * 1.05 + est * 1.0

# ───── máster ─────
mez = filt(mez, 'high', 28); mez = compresor(mez, -13, 1.8, 25, 220)
mez *= db(np.interp(np.arange(L) / SR, [13.20, 13.30, 13.470, 13.488], [0, -15, -15, 0]))[:, None]   # el vacío antes del golpe
fin = np.ones(L); a, b = int(27.75 * SR), int(28.48 * SR); fin[a:b] = np.cos(np.linspace(0, np.pi/2, b - a)) ** 1.5; fin[b:] = 0; mez *= fin[:, None]; mez = mez[:N]
def limita(x, techo=db(-1.4)):
    k = int(.004 * SR); p = np.abs(resample(x, len(x) * 2, axis=0)).reshape(-1, 2, 2).max((1, 2)); from scipy.ndimage import maximum_filter1d, uniform_filter1d
    q = np.minimum(1, techo / np.maximum(maximum_filter1d(p, 2 * k + 1), 1e-9)); h = q.copy(); r = np.exp(-1 / (.09 * SR)); 
    from scipy.signal import lfilter
    q = np.minimum(q, 1 - lfilter([1 - r], [1, -r], 1 - q)); return x * uniform_filter1d(q, k)[:, None]
for _ in range(4): gan = db(-14.0 - lufs(limita(mez))); mez *= gan
sal = limita(np.tanh(mez * .9) / .9 if np.abs(mez).max() > 1.6 else mez)
os.makedirs(os.path.dirname(os.path.abspath(SALIDA)), exist_ok=True); sf.write(SALIDA, sal, SR, subtype="PCM_16")
sf.write(D + "/solo_voz.wav", est[:N], SR)
bg = cede(mus * db(AUTO)[:, None], 3.0, 7.5) * 1.55 + cede(fx, 2, 5) * 1.05
for f in V["frases"]:
    i, j = int(f["en"] * SR), int(f["fin"] * SR); bd = lambda x: filt(x[i:j], 'band', [300, 4000]); print(f'{f["en"]:6.2f}–{f["fin"]:5.2f}  voz/fondo 300–4000 Hz: {20*np.log10(bd(est).std()/bd(bg).std()):5.1f} dB  {f["txt"]}')
print("LUFS", round(lufs(sal), 2), " pico real", round(tpdb(sal), 2), "dB  reducción máx. limitador", round(20*np.log10(np.abs(mez).max()/db(-1.4)), 1))
