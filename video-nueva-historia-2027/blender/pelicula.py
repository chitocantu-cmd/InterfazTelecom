"""El corto animado. Uso: python3 pelicula.py <toma> <carpeta> [pct] [muestras] [fps] [parte/total] [t0] [t1] [detalle]
Cada toma parte del cuadro aprobado (cuadros.py): mismo escenario, mismas luces y mismos personajes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuadros as C, escenario as Es
from taller import *; from figura import *; from escenario import *; from actor import *
from cuadros import mundo, loc
_cam, _est, _caja = camara, estrella, cajaherr
R = {}


class Grupo:
    """Objetos que se mueven juntos respecto a un origen."""
    def __init__(s, obs, M0=None): bpy.context.view_layer.update(); s.M0 = M0 or Matrix.Identity(4); I = s.M0.inverted(); s.o = [(o, I @ o.matrix_world) for o in obs]
    def pon(s, M):
        for o, L in s.o: o.matrix_world = M @ L
    def ve(s, si=True):
        for o, _ in s.o: o.hide_render = not si


def nuevos(f):
    a = set(bpy.data.objects); r = f(); return [o for o in bpy.data.objects if o not in a], r
def MT(p, rz=0, k=1, rx=0, ry=0): return Matrix.Translation([float(x) for x in p]) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(k, 4)
def R4(Q): return Matrix(np.asarray(Q, float).tolist()).to_4x4()
def lerp(a, b, u): return tuple(float(x + (y - x) * u) for x, y in zip(a, b))
def clave(t, *ks):
    """Valor (número o tupla) interpolado entre claves (t, valor, curva?)."""
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]: u = EAS[b[2] if len(b) > 2 else 'suave']((t - a[0]) / (b[0] - a[0])); return a[1] + (b[1] - a[1]) * u if not hasattr(a[1], '__len__') else lerp(a[1], b[1], u)
    return ks[-1][1]


PIERNAS = ('pelvis', 'pie_i', 'pie_d', 'rodilla_i', 'rodilla_d', 'punta_i', 'punta_d', 'sentada', 'giro_cadera')
def monta(n, res, fuera=(), tope=9):
    """Arma el cuadro n con actores animables en lugar de figuras fijas."""
    R.clear(); R.update(act={}, estrella=[], perro=None, caja=[], cam=None)
    def per(q, pose, donde=(0, 0, 0), giro=0, r=1, **c):
        if q in fuera: return []
        b = {k: x for k, x in pose.items() if k in PIERNAS}; dz = b.get('pelvis', (0, 0, .8))[2] - .8; b['mano_i'], b['mano_d'] = (.47, -.10, .84 + dz), (-.47, -.10, .84 + dz); R['act'][q] = (Actor(q, b, min(r, tope), estrella=bool(pose.get('estrella')) or q == 'beto', **c), pose, donde, giro); return []
    def pe(donde, giro=0, k=1., mira=(0, -14, 0), res=1): R['perro'] = (Perro(res, mira), donde, giro, k, mira); return []
    def es(c, r, Q=None): o = _est((0, 0, 0), r); R['estrella'].append((o, c, np.eye(3) if Q is None else Q)); return o
    def ca(c, rz=0, k=1.): ob, _ = nuevos(lambda: _caja((0, 0, 0), 0, 1)); g = Grupo(ob); g.pon(MT(c, rz, k)); R['caja'].append((g, c, rz, k))
    def cm(*a, **k): R['cam'] = (_cam(*a, **k), a, k); return R['cam'][0]
    g0 = {k: getattr(C, k) for k in ('persona', 'perro', 'estrella', 'cajaherr', 'camara')}; C.persona, C.perro, C.estrella, C.cajaherr, C.camara = per, pe, es, ca, cm
    try: k = C.CUADROS[n](res)
    finally: [setattr(C, a, b) for a, b in g0.items()]
    R['viento'] = [(o, _verts(o), _uvz(o), i) for i, o in enumerate(x for x in bpy.data.objects if x.name.startswith('picado'))]; R['k'] = k; return k
def _verts(o): a = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def _uvz(o): n = len(o.data.vertices); return np.tile(np.linspace(0, 1, 10), n // 10).astype(F)
def viento(t, k=1.0):
    for o, V, w, i in R.get('viento', []): P = V.copy(); f = (.030 * math.sin(2.1 * t + i * .9) + .014 * math.sin(4.7 * t + i * 2.3)) * k; P[:, 1] += w ** 1.4 * f * (1 + .5 * np.sin(V[:, 0] * 9 + 3 * t)); P[:, 0] += w ** 1.6 * f * .25; o.data.vertices.foreach_set('co', P.ravel()); o.data.update()
def luces(tipo): return [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith(tipo)]


def llave(k=1.0):
    """Llave combinada; el mango corre sobre +X."""
    m = liso('#c9ccd0', .25, metal=1); ob, _ = nuevos(lambda: [cil((-.09 * k, 0, 0), (.09 * k, 0, 0), .009 * k, m), cil((.085 * k, 0, -.007 * k), (.085 * k, 0, .007 * k), .024 * k, m), bloque((-.105 * k, .013 * k, 0), (.04 * k, .012 * k, .014 * k), m, .003), bloque((-.105 * k, -.013 * k, 0), (.04 * k, .012 * k, .014 * k), m, .003)]); return Grupo(ob)


def caja_abre():
    """La misma caja roja, con tapa que abre. Devuelve (cuerpo, tapa)."""
    m, g = liso('#c40d14', .35, coat=.3), liso('#d8d3c8', .3, metal=.6)
    def cu():
        bloque((0, 0, .02), (.46, .22, .02), m, .008); [bloque((0, s * .105, .11), (.46, .012, .20), m, .005) for s in (-1, 1)]; [bloque((s * .224, 0, .11), (.012, .22, .20), m, .005) for s in (-1, 1)]
        [bloque((s * .13, -.118, .175), (.045, .015, .06), g, .004) for s in (-1, 1)]; bloque((0, 0, .10), (.44, .20, .02), liso('#7d0a10', .6), 0)
        for i, c in enumerate(('#e2a93b', '#33404f', '#ee8434', '#d8d3c8', '#2f5fa8')): cil((-.16 + .07 * i, -.03 + .03 * (i % 2), .11), (-.13 + .07 * i, -.05 + .035 * (i % 3), .225), .014, liso(c, .4))
    def ta():
        bloque((0, 0, .235), (.475, .235, .06), m, .02); [cil((s * .10, 0, .26), (s * .10, 0, .315), .010, g) for s in (-1, 1)]; cil((-.115, 0, .318), (.115, 0, .318), .016, liso('#2a211c', .6))
    return Grupo(nuevos(cu)[0]), Grupo(nuevos(ta)[0])
def tapa(M, ang): return M @ Matrix.Translation((0, .115, .21)) @ Matrix.Rotation(math.radians(-ang), 4, 'X') @ Matrix.Translation((0, -.115, -.21))


# ── 1 · Un día especial (0–5 s) ──────────────────────────────────────────────
def toma1(res):
    k = monta(1, res); B, pb, db, gb = R['act']['beto']; L, pl, dl, gl = R['act']['lucia']; st, E, QE = R['estrella'][0]; cam = R['cam'][0]; R['caja'][0][0].ve(False); cu, ta = caja_abre(); ll = llave(1.15)
    soles = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('luz#fff0c8')]; so = soles[0]; s0 = so.location.copy()
    cb = (-.56, -.44, 0); Mc = MT(cb, 14)
    arr = {k: x for k, x in pb.items() if k in PIERNAS}; g0 = -6
    lb = lambda p, g: loc('beto', db, g, p); gir = lambda t: clave(t, (1.35, g0), (2.05, gb))
    BP = Pista(
        (0, {**arr, 'inclina': 40, 'giro_torso': 0, 'cab': (-6, 18, 0), 'mano_d': (-.06, -.46, .62), 'codo_d': (-1, .3, .2), 'dedos_d': dict(d=(.55, -.6, -.6), n=(.6, .2, -.8), curl=.72, pulgar=.8, abre=.0), 'mano_i': (.13, -.40, .52), 'codo_i': (1, .3, .2), 'dedos_i': dict(d=(-.2, -.9, -.3), n=(-.3, 0, -1), curl=.36, pulgar=.2, abre=.15), 'cara': dict(risa=.5, mira=(0, -8), abre=.80, ceja=.4, pena=.4)}),
        (.55, {'mano_d': (-.03, -.52, .40), 'inclina': 44}),
        (.80, {'dedos_d': dict(curl=.24), 'mano_d': (-.05, -.50, .46)}),
        (1.02, {'mano_i': (.10, -.40, .56), 'mano_d': (-.16, -.38, .56), 'inclina': 38}),
        (1.32, {'mano_i': (.06, -.52, .335), 'inclina': 42, 'cara': dict(risa=.6, mira=(0, -4))}, 'entra'),
        (1.60, {'cab': (24, 0, 4), 'mano_i': (.10, -.46, .46), 'cara': dict(risa=.6, mira=(12, 4), abre=1.0, ceja=.9, pena=.5)}),
        (2.10, {**{q: pb[q] for q in ('inclina', 'giro_torso', 'cab', 'mano_d', 'codo_d', 'dedos_d', 'codo_i')}, 'mano_i': tuple(np.array(pb['mano_i']) + np.array([.02, .10, -.16])), 'dedos_i': pb['dedos_i'], 'cara': dict(risa=.7, mira=(4, 0), abre=.95, ceja=.8, pena=.6)}),
        (2.60, {'mano_i': pb['mano_i'], 'cara': pb['cara']}),
        (3.05, {'cab': (-2, 6, 6)}),
        (3.75, {'mano_i': (.115, -.33, .62), 'codo_i': (1, .5, -.4), 'dedos_i': dict(d=(-.75, .1, .5), n=(-.1, 1, .1), curl=.35, pulgar=.6, abre=.1), 'cab': (4, 20, 2), 'inclina': 3, 'cara': dict(risa=.6, mira=(4, -12), abre=.78, pena=.9)}),
        (3.93, {'mano_i': (.115, -.285, .60)}), (4.06, {'mano_i': (.115, -.31, .61)}), (4.42, {'mano_i': (.24, -.40, .56), 'codo_i': (1, .5, -.2), 'dedos_i': dict(d=(-.35, -1, -.2), n=(-.2, .1, -1), curl=.30, pulgar=.3, abre=.15), 'inclina': 1, 'cab': (-4, 2, 7), 'cara': dict(risa=.9, mira=(4, -2), abre=.84, pena=1.0, ceja=.6)}))
    fin = {**pl}; col = lambda p: loc('lucia', dl, gl, p); pecho = dict(mano_i=(.10, -.27, 1.12), mano_d=(-.10, -.27, 1.10), codo_i=(1, .4, -.6), codo_d=(-1, .4, -.6), dedos_i=dict(d=(-.5, -.6, .6), n=(-.6, .3, -.3), curl=.35, abre=.1), dedos_d=dict(d=(.5, -.6, .6), n=(.6, .3, -.3), curl=.35, abre=.1))
    LP = Pista((0, {**fin, **pecho, 'cab': (0, -4, 0), 'cara': dict(risa=.8, mira=(0, -4), abre=1.0, ceja=.7, pena=.4)}), (1.95, {}), (2.55, {**{q: pl[q] for q in ('mano_i', 'mano_d', 'codo_i', 'codo_d', 'dedos_i', 'dedos_d', 'cab')}, 'inclina': 9, 'cara': pl['cara']}), (3.05, {}), (3.55, {'mano_i': (.06, -.24, 1.06), 'mano_d': (-.06, -.24, 1.05), 'dedos_i': dict(d=(-.2, -.5, .9), n=(-1, 0, 0), curl=.15), 'dedos_d': dict(d=(.2, -.5, .9), n=(1, 0, 0), curl=.15), 'inclina': 2, 'cab': (-2, -2, 8), 'cara': dict(risa=1.0, abre=.9, pena=.8)}))
    d00 = (1.02, 1.35, .14)

    def f(T):
        t = max(0., T - .30); u = tramo(t, .95, 1.95); dL = lerp(d00, dl, suave(u)); gL = clave(t, (1.2, -20), (1.95, gl)); p = LP(t)
        if u < 1: w = camina(u * 2.0, .17, .07, .06, .08); p = {**p, **{q: w[q] for q in ('pie_i', 'pie_d', 'punta_i', 'punta_d', 'rodilla_i', 'rodilla_d', 'pelvis')}} if u > 0 else p
        h = clave(t, (3.55, 0), (3.72, .05), (3.90, 0), (4.02, 0), (4.16, .035), (4.32, 0)); p = {**p, 'pelvis': tuple(np.array(p['pelvis']) + np.array([0, 0, h - .012 * (h == 0) * (t > 3.4)]))}
        if h: p['pie_i'], p['pie_d'] = (.10, .05, .095 + h * .9), (-.10, -.05, .095 + h * .9); p['punta_i'] = p['punta_d'] = (0, 24)
        L.pon(vida(p, t, 2, (.4, 2.75, 4.2)), dL, gL)
        q = vida(BP(t), t, 0, (1.42, 3.28, 4.72)); g = gir(t)
        if t < 2.05 and t > 1.35: q['pelvis'] = (0, 0, .43 + .05 * math.sin(math.pi * tramo(t, 1.35, 2.05)))
        B.pon(q, db, g, estrella=t >= 3.80)
        # caja y llave
        an = clave(t, (1.02, 104), (1.32, 0, 'entra'), (1.39, 5), (1.46, 0)); cu.pon(Mc); ta.pon(tapa(Mc, an))
        if t < .72: ll.pon(B.en_mano(-1, .085, .0, .035, Matrix.Rotation(math.radians(75), 4, 'Z')))
        else: a = R.setdefault('ll', B.en_mano(-1, .085, .0, .035, Matrix.Rotation(math.radians(75), 4, 'Z'))); u2 = entra(tramo(t, .72, .84)); ll.pon(Mc @ MT((.03, -.02, .30 - .16 * u2), 20, 1, 0, 12) if True else a)
        ll.ve(t < 1.25)
        # estrella: de sus manos a la de él y a la bolsa del chaleco
        ml, mr = L.en_mano(1, .06, 0, .02).translation, L.en_mano(-1, .06, 0, .02).translation; me = (ml + mr) / 2 + Vector((-.03, -.045, .045)); Ev = Vector([float(x) for x in E]); mano_ = B.en_mano(1, .075, 0, .06).translation
        if t < 2.55: pos = me.lerp(Ev, suave(tramo(t, 1.95, 2.55)))
        elif t < 3.05: pos = Ev
        else: pos = Ev.lerp(mano_ + Vector((-.03, -.06, .055)) * (1 - .6 * suave(tramo(t, 3.55, 3.78))), suave(tramo(t, 3.05, 3.35)))
        gi = clave(t, (3.05, 0), (3.8, 50)); st.matrix_world = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(gi), 4, 'Z') @ R4(QE) @ Matrix.Scale(clave(t, (3.2, 1), (3.8, .62)), 4); st.hide_render = t >= 3.80
        so.location = s0 + Vector((0, 0, clave(T, (0, -20), (5.2, 5), ('recta'))))
        g_ = suave(T / 1.75) if T < 1.75 else 1; fin_ = tramo(T, 1.2, 5.2); O = lerp((-.55, -6.2, 5.1), lerp((-.15, -3.02, .80), (-.13, -2.78, .80), fin_), g_); A_ = lerp((-.65, 6.0, 5.75), lerp((-.10, .2, 1.20), (-.08, .2, 1.235), fin_), g_)
        viento(T, .8); mueve_cam(cam, O, A_, 34, (0, .1, 1))
    return f, k, 5.2


TOMAS = {1: toma1}


def ligero(_v=set()):
    """La bruma de `aire` es emisión mezclada en cada material: sin esto Cycles muestrea personajes y paredes como si fueran lámparas. Sólo quedan como fuentes las luces pequeñas de verdad."""
    w = bpy.context.scene.world; w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256
    if len(bpy.data.materials) == len(_v): return
    tri = {}
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for r in o.material_slots:
                if r.material: tri[r.material.name] = tri.get(r.material.name, 0) + len(o.data.polygons) * 2
    for m in bpy.data.materials:
        _v.add(m.name); luz = m.node_tree and any(x.type == 'BSDF_PRINCIPLED' and (x.inputs['Emission Strength'].is_linked or x.inputs['Emission Strength'].default_value > .5) for x in m.node_tree.nodes); m.cycles.emission_sampling = 'AUTO' if luz and tri.get(m.name, 0) < 3000 else 'NONE'


def nitido(rt, pct, spp, hilos):
    """Vuelve a rodar sólo el recuadro de cada logotipo de los chalecos con más muestras y lo integra al cuadro: así la marca se lee limpia aunque sea pequeña."""
    import cv2; from bpy_extras.object_utils import world_to_camera_view as wcv
    s = bpy.context.scene; W, H = int(s.render.resolution_x * pct / 100), int(s.render.resolution_y * pct / 100); cam = s.camera; im = None; bpy.context.view_layer.update(); luz = s.cycles.sample_clamp_indirect
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and any(m.material and m.material.name.startswith('logo') for m in o.material_slots)]:
        V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); P = np.array([wcv(s, cam, o.matrix_world @ Vector(v.tolist())) for v in V[::max(1, len(V) // 60)]])
        if (P[:, 2] <= 0).any(): continue
        x0, x1, y0, y1 = P[:, 0].min() * W, P[:, 0].max() * W, (1 - P[:, 1].max()) * H, (1 - P[:, 1].min()) * H
        if x1 - x0 < 9 or x1 - x0 > 190: continue
        m = 6 + .28 * (x1 - x0); x0, x1, y0, y1 = int(max(0, x0 - m)), int(min(W, x1 + m)), int(max(0, y0 - m)), int(min(H, y1 + m))
        if x1 - x0 < 16 or y1 - y0 < 16: continue
        r = s.render; r.use_border = r.use_crop_to_border = True; e = .25; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + e) / W, (x1 + e) / W, (H - y1 + e) / H, (H - y0 + e) / H; s.cycles.samples = spp; r.filepath = rt + '.g.png'; bpy.ops.render.render(write_still=True); r.use_border = r.use_crop_to_border = False
        g = cv2.imread(rt + '.g.png'); os.remove(rt + '.g.png'); im = cv2.imread(rt) if im is None else im
        if g.shape[:2] != (y1 - y0, x1 - x0): print('recuadro', g.shape, (y1 - y0, x1 - x0)); continue
        a = np.ones(g.shape[:2], np.float32); a[:2] = a[-2:] = 0; a[:, :2] = a[:, -2:] = 0; a = cv2.GaussianBlur(a, (0, 0), 1.6)[..., None]; im[y0:y1, x0:x1] = np.clip(im[y0:y1, x0:x1] * (1 - a) + g * a + .5, 0, 255).astype(np.uint8)
    if im is not None: cv2.imwrite(rt, im)


def main():
    a = sys.argv; n, dest = a[1], a[2]; pct = int(a[3]) if len(a) > 3 else 25; spp = int(a[4]) if len(a) > 4 else 4; fps = float(a[5]) if len(a) > 5 else 4; pa, to = map(int, (a[6] if len(a) > 6 else '0/1').split('/')); os.makedirs(dest, exist_ok=True)
    import tomas  # registra las demás
    t = time.time(); limpia(); f, k, dur = TOMAS[n if n in TOMAS else int(n)](float(a[9]) if len(a) > 9 else 1.6); print('escena', round(time.time() - t, 1), 's', flush=True)
    t0 = float(a[7]) if len(a) > 7 else 0.; t1 = float(a[8]) if len(a) > 8 else dur; bpy.context.scene.render.use_persistent_data = True; bpy.context.scene.cycles.seed = 7; bpy.context.scene.cycles.denoising_prefilter = 'FAST'; N = int(round(dur * 60)); paso_ = int(round(60 / fps)); fs = [i for i in range(0, N, paso_) if t0 - 1e-6 <= i / 60 < t1 - 1e-6][pa::to]
    if os.environ.get('SOLO'): fs = [int(x) for x in open(os.environ['SOLO']).read().split()][pa::to]   # lista de intermedios.py
    for i in fs:
        rt = os.path.join(dest, f'{i:05d}.png')
        if os.path.exists(rt): continue
        q = time.time(); kk = {**k, **(f(i / 60) or {})}; ligero(); qa = time.time() - q; render(rt + '.tmp.png', pct=pct, spp=spp, rebotes=4, hilos=max(1, 4 // to), **kk); nitido(rt + '.tmp.png', pct, 28, 1) if pct > 40 else None; os.replace(rt + '.tmp.png', rt); print(f'{i:05d} pose {qa:.2f} total {time.time() - q:.1f}', flush=True)


if __name__ == '__main__':
    import pelicula; pelicula.main()
