"""Animación del reparto. El modelo aprobado se construye una vez y un esqueleto lo mueve; caras y manos se
intercambian por piezas, como en el stop-motion. Las poses usan el mismo lenguaje que personajes.persona()."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
import personajes as pj
from personajes import PERS, persona, cabeza, mano, L3
from figura import *
from escenario import liso

TW, HD, UL, FL, UR, FR, TL, SL, PL, TR, SR, PR = range(12)
ESTR = (-.004, -.012, .088)  # la estrella de papel, bajo el gafete, con ribete crema para que se lea sobre el rojo
SOLO_TORSO = ('chaleco', 'franja', 'parche', 'cinturon', 'bolsa', 'mango', 'broche', 'boton', 'corbata', 'solapa', 'mono', 'cuellos', 'cuelloc', 'estrella')


# ── curvas de tiempo ─────────────────────────────────────────────────────────
def suave(u): u = min(max(u, 0.), 1.); return u * u * u * (u * (u * 6 - 15) + 10)
def sale(u): u = min(max(u, 0.), 1.); return 1 - (1 - u) ** 3
def entra(u): u = min(max(u, 0.), 1.); return u * u * u
def resorte(u, c=1.4): u = min(max(u, 0.), 1.); return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def recta(u): return min(max(u, 0.), 1.)
EAS = dict(suave=suave, sale=sale, entra=entra, resorte=resorte, recta=recta)
def tramo(t, a, b): return min(max((t - a) / (b - a), 0.), 1.)
def onda(t, sem=0, f=.35):
    """Ruido lento y continuo, −1..1."""
    return .5 * math.sin(6.283 * f * t + sem * 1.7) + .3 * math.sin(6.283 * f * 1.93 * t + sem * 3.1) + .2 * math.sin(6.283 * f * 3.1 * t + sem * 5.3)


def _une(a, b, u):
    if isinstance(a, dict) or isinstance(b, dict):
        a, b = a or {}, b or {}; return {k: _une(a.get(k, b.get(k)), b.get(k, a.get(k)), u) for k in set(a) | set(b)}
    if a is None or b is None or isinstance(a, (str, bool)) or isinstance(b, (str, bool)): return a if u < .5 else b
    if hasattr(a, '__len__') or hasattr(b, '__len__'): return tuple(float(x + (y - x) * u) for x, y in zip(a, b))
    return a + (b - a) * u


class Pista:
    """Claves [(t, {cambios}, curva?)]: cada clave hereda de la anterior y solo dice lo que cambia."""
    def __init__(s, *claves):
        ac = {}; s.k = []
        for c in claves:
            t, d = c[0], c[1]; e = c[2] if len(c) > 2 else 'suave'; ac = {**ac, **{k: ({**ac.get(k, {}), **x} if isinstance(x, dict) else x) for k, x in d.items()}}; s.k.append((t, ac, e))

    def __call__(s, t):
        k = s.k
        if t <= k[0][0]: return k[0][1]
        for (t0, a, _), (t1, b, e) in zip(k, k[1:]):
            if t < t1: return _une(a, b, EAS[e]((t - t0) / (t1 - t0)))
        return k[-1][1]


def junta(*ps):
    r = {}
    for p in ps:
        for k, x in p.items(): r[k] = {**r[k], **x} if isinstance(x, dict) and isinstance(r.get(k), dict) else x
    return r


# ── esqueleto ────────────────────────────────────────────────────────────────
def esqueleto(p, pose):
    """Las mismas cuentas que persona(): posiciones y ejes de cada hueso para una pose."""
    g = pose.get; e = {}; pel = v(*g('pelvis', (0, 0, .80))); Rp = rot(g('giro_cadera', 0)); Rt = rot(g('giro_torso', 0), g('inclina', 0), g('ladeo', 0)); X, Y, U = Rt[:, 0], Rt[:, 1], Rt[:, 2]; hom = p['hom']
    cue = pel + U * .455; Rh = rot(*g('cab', (0, 0, 0))); hs = p['hs']; cz = cue + Rt @ v(0, -.02, 0) + Rh[:, 2] * hs * 1.03 + U * .035 + Rh[:, 1] * hs * -.10
    e.update(pel=pel, Rt=Rt, cue=cue, Rh=Rh, cz=cz, hombro={}, codo={}, mun={}, cad={}, rod={}, tob={}, Rf={}, E={})
    for s, n in ((1, 'i'), (-1, 'd')):
        e['hombro'][s] = pel + U * .375 + X * s * .178 * hom + U * g('alza_' + n, 0); e['codo'][s], e['mun'][s] = ik(e['hombro'][s], v(*g('mano_' + n, (s * .27, -.05, .72))), .245, .235, g('codo_' + n, (s * .5, .8, -.4)))
        e['cad'][s] = pel + Rp @ v(s * .088, 0, -.03); e['rod'][s], e['tob'][s] = ik(e['cad'][s], v(*g('pie_' + n, (s * .105, 0, .095))), .37, .37, g('rodilla_' + n, (s * .15, -1, 0)))
        e['Rf'][s] = rot(*g('punta_' + n, (s * 8, 0))); m = g('dedos_' + n, {}); d = m.get('d'); d = uni(e['mun'][s] - e['codo'][s]) if d is None else uni(v(*d)); nn = m.get('n'); nn = v(-s, 0, 0) if nn is None else v(*nn); nn = uni(nn - (nn @ d) * d); e['E'][s] = np.stack([d, np.cross(d, nn) * s, nn], 1)
    return e


def giro_min(a, b):
    """Rotación mínima que lleva a → b."""
    a, b = uni(a), uni(b); w = np.cross(a, b); c = float(a @ b)
    if c < -.9999: q = uni(np.cross(a, v(.3, .9, .2))); return (2 * np.outer(q, q) - np.eye(3)).astype(F)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]], F); return np.eye(3, dtype=F) + K + K @ K / (1 + c)


def huesos(e0, e):
    """(R, origen base, origen nuevo) por hueso."""
    B = [None] * 12; Rt = e['Rt'] @ e0['Rt'].T; B[TW] = (Rt, e0['pel'], e['pel']); B[HD] = (e['Rh'] @ e0['Rh'].T, e0['cz'], e['cz'])
    for s, (a, b) in ((1, (UL, FL)), (-1, (UR, FR))):
        d0, d1 = e0['codo'][s] - e0['hombro'][s], e['codo'][s] - e['hombro'][s]; R1 = giro_min(Rt @ d0, d1) @ Rt; B[a] = (R1, e0['hombro'][s], e['hombro'][s]); d0, d1 = e0['mun'][s] - e0['codo'][s], e['mun'][s] - e['codo'][s]; B[b] = (giro_min(R1 @ d0, d1) @ R1, e0['codo'][s], e['codo'][s])
    for s, (a, b, c) in ((1, (TL, SL, PL)), (-1, (TR, SR, PR))):
        d0, d1 = e0['rod'][s] - e0['cad'][s], e['rod'][s] - e['cad'][s]; R1 = giro_min(Rt @ d0, d1) @ Rt; B[a] = (R1, e0['cad'][s], e['cad'][s]); d0, d1 = e0['tob'][s] - e0['rod'][s], e['tob'][s] - e['rod'][s]; B[b] = (giro_min(R1 @ d0, d1) @ R1, e0['rod'][s], e['rod'][s]); B[c] = (e['Rf'][s] @ e0['Rf'][s].T, e0['tob'][s], e['tob'][s])
    return B


def pesos(nm, V, e, p, k):
    """Influencia de cada hueso sobre cada punto; k: cuántas mallas con ese nombre ya pasaron."""
    n = len(V); W = {}; U = e['Rt'][:, 2]; X = e['Rt'][:, 0]; lado = 1 if k % 2 == 0 else -1
    if nm.startswith(SOLO_TORSO) or (nm == 'camisa' and p['ropa'] == 'saco'): return {TW: np.ones(n, F)}
    if nm == 'cuello': h = paso(-.02, .07, (V - e['cue']) @ uni(e['cz'] - e['cue'])); return {TW: 1 - h, HD: h}
    if nm.startswith('puno'): return {FL if lado > 0 else FR: np.ones(n, F)}
    if nm in ('zapato', 'suela'): return {PL if lado > 0 else PR: np.ones(n, F)}
    if nm == 'cinta': return {SL if lado > 0 else SR: np.ones(n, F)}

    def bisel(a, b, c, w): return paso(-w, w, (V - b) @ uni(uni(b - a) + uni(c - b)))
    if nm in ('pantalon', 'pijp', 'mallas'):
        izq = paso(-.03, .03, (V - e['pel']) @ X) if np.linalg.norm(e['rod'][1] - e['rod'][-1]) < .5 else None
        D = {s: np.minimum(caps(V, e['cad'][s], e['rod'][s], .09, .07), caps(V, e['rod'][s], e['tob'][s], .07, .06)) for s in (1, -1)}; q = paso(-.035, .035, D[-1] - D[1]); q = q if izq is None else np.where((V - e['pel']) @ U > -.14, izq, q); T = np.ones(n, F)
        for s, a, b in ((1, TL, SL), (-1, TR, SR)): w = q if s > 0 else 1 - q; m = paso(-.045, .075, (V - e['cad'][s]) @ uni(e['rod'][s] - e['cad'][s])) * w; r = bisel(e['cad'][s], e['rod'][s], e['tob'][s], .055); W[a] = m * (1 - r); W[b] = m * r; T = T - m
        W[TW] = T; return W
    if nm == 'falda':
        z = paso(-.04, -.40, (V - e['pel']) @ U); q = paso(-.16, .16, (V - e['pel']) @ X); W = {TL: z * q * .8, TR: z * (1 - q) * .8}; W[TW] = 1 - W[TL] - W[TR]; return W
    # prendas con mangas
    q = (V - e['pel']) @ e['Rt']; hom, pz = p['hom'], p['pz']; dt = np.minimum(np.minimum(elip(q, (0, -.035 * pz, .135), (.142 * hom + .028 * pz, .108 + .062 * pz, .155)), elip(q, (0, .005, .295), (.172 * hom, .118 + .01 * pz, .145))), np.minimum(caps(q, (-.142 * hom, .008, .375), (.142 * hom, .008, .375), .066), elip(q, (0, 0, 0), (.17 * hom, .14, .16)))); T = np.ones(n, F)
    if nm == 'vest': dt = np.minimum(dt, np.minimum(*(caps(V, e['cad'][s], e['rod'][s], .13, .12) for s in (1, -1))))  # la falda no sigue a la manga
    for s, a, b in ((1, UL, FL), (-1, UR, FR)):
        da = np.minimum(caps(V, e['hombro'][s], e['codo'][s], .066, .056), caps(V, e['codo'][s], e['mun'][s], .056, .048)); m = paso(-.030, .050, dt - da); r = bisel(e['hombro'][s], e['codo'][s], e['mun'][s], .05); W[a] = m * (1 - r); W[b] = m * r; T = T - m
    if nm == 'vest':
        z = paso(-.02, -.30, (V - e['pel']) @ U) * T; k_ = paso(-.14, .14, (V - e['pel']) @ X); W[TL] = z * k_ * .75; W[TR] = z * (1 - k_) * .75; T = T - W[TL] - W[TR]
    W[TW] = T; return W


def _ref(o):
    """Guarda la posición original de cada punto: el tejido se mueve con la tela y no «nada» sobre ella."""
    me = o.data; n = len(me.vertices); V = np.empty(n * 3, F); me.vertices.foreach_get('co', V); a = me.attributes.get('ref') or me.attributes.new('ref', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', V); return V.reshape(-1, 3)


def _tela_fija(m):
    """Cambia las coordenadas de objeto del material por el atributo «ref»."""
    if m is None or m.get('fija') or not m.use_nodes or m.name.startswith('ojo'): return
    m['fija'] = 1; N, L = m.node_tree.nodes, m.node_tree.links
    for t in [x for x in N if x.type == 'TEX_COORD']:
        ls = [l.to_socket for l in t.outputs['Object'].links]
        if ls:
            a = N.new('ShaderNodeAttribute'); a.attribute_name = 'ref'
            for q in ls: L.new(a.outputs['Vector'], q)


def _nuevos(f):
    antes = set(bpy.data.objects); r = f(); return [o for o in bpy.data.objects if o not in antes], r


NEUTRA = dict(pelvis=(0, 0, .80), mano_i=(.47, -.10, .84), mano_d=(-.47, -.10, .84), codo_i=(.4, .9, -.1), codo_d=(-.4, .9, -.1), pie_i=(.13, 0, .095), pie_d=(-.13, 0, .095))


class Actor:
    def __init__(s, quien, base=None, res=1.25, estrella=False, **cambios):
        s.q = quien; s.p = {**PERS[quien], **cambios}; s.res = res; s.base = {**NEUTRA, **(base or {})}; s.esc = s.p['esc']
        if estrella: s.base['estrella'] = 1
        s.caras, s.manos, s.act = {}, {1: {}, -1: {}}, {}; s.seg = []
        # cuerpo sin cabeza ni manos
        co, cm = pj.cabeza, pj.mano; pj.cabeza = lambda *a, **k: []; s.e0 = esqueleto(s.p, s.base)
        try: _, obs = _nuevos(lambda: persona(quien, s.base, (0, 0, 0), 0, res, **cambios))
        finally: pj.cabeza = co
        cuenta = {}; s.estr = None
        for o in obs:
            nm = o.name.split('.')[0]; k = cuenta.get(nm, 0); cuenta[nm] = k + 1
            if nm == 'mano': bpy.data.objects.remove(o); continue
            if nm == 'estrella':
                Q3 = Matrix.Scale(1 / s.esc, 4) @ o.matrix_world.copy(); Q3 = Matrix.Translation(ESTR) @ Q3; s.estr = (o, Q3); _ref(o); [_tela_fija(m) for m in o.data.materials]
                b_ = o.copy(); b_.data = o.data.copy(); bpy.context.scene.collection.objects.link(b_); b_.name = 'ribete'; b_.data.materials.clear(); b_.data.materials.append(liso('#fff3dc', .7)); s.ribete = (b_, Q3 @ Matrix.Translation((0, .008, 0)) @ Matrix.Diagonal((1.42, .45, 1.42, 1))); continue
            V = _ref(o); [_tela_fija(m) for m in o.data.materials]; W = pesos(nm, V, s.e0, s.p, k); W = {b: w for b, w in W.items() if w.max() > 1e-3}; s.seg.append((o, V, [(b, w[:, None], None if len(W) > 1 else 1) for b, w in W.items()]))
        # pelo, gorra, lentes: una sola vez
        s.pelo = s._cabeza(s.base.get('cara', {}), True); s.ojos = []
        eo = .262 * s.p.get('ojos', 1); s.eo = eo
        for k in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32); o = bpy.context.object; o.name = 'ojo'; bpy.ops.object.shade_smooth(); o.data.materials.append(mat_ojo('ojo' + s.p['ojo'], hx(s.p['ojo']))); bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12); b = bpy.context.object; b.name = 'chispa'; b.data.materials.append(mat('brillo', emis=(1, 1, 1, 1), fuerza=2.2)); s.ojos.append((o, b, v(k * .37, -.70, .10)))
        s.visible = True

    def _cabeza(s, cara, pelo):
        co = pj.cabello; hecho = []
        if pelo: pj.cabello = lambda *a, **k: hecho.extend(co(*a, **k)) or []
        else: pj.cabello = lambda *a, **k: []
        try: _, obs = _nuevos(lambda: 0); obs, _ = _nuevos(lambda: cabeza(s.p, cara, Matrix.Identity(4), .030 * s.res))
        finally: pj.cabello = co
        out = []; hn = {o.name for o in hecho}
        for o in obs:
            nm = o.name.split('.')[0]; es_pelo = o.name in hn
            if es_pelo != pelo or nm in ('ojo', 'Sphere', 'Esfera'): bpy.data.objects.remove(o); continue
            _ref(o); [_tela_fija(m) for m in o.data.materials]; out.append((o, o.matrix_world.copy()))
        return out

    def _cara(s, c):
        r = lambda x, q: round(round(x / q) * q, 3); mi = c.get('mira', (0, 0)); k = (r(c.get('risa', .6), .1), c.get('boca', 'abierta'), r(max(c.get('abre', .92), .08), .13), r(c.get('ceja', .3), .25), r(c.get('pena', .3), .25), r(mi[1], 5))
        if k not in s.caras: s.caras[k] = s._cabeza(dict(risa=k[0], boca=k[1], abre=k[2], ceja=k[3], pena=k[4], mira=(0, k[5])), False)
        return s.caras[k]

    def _mano(s, l, m):
        r = lambda x, q: round(round(x / q) * q, 3); cu = m.get('curl', .35); cu = tuple(r(x, .12) for x in (cu if hasattr(cu, '__len__') else (cu,) * 4)); k = (cu, r(m.get('pulgar', .4), .2), r(m.get('abre', .25), .15))
        if k not in s.manos[l]:
            km = 1.06 * (1.22 if s.esc < .8 else 1) * (.92 if s.p.get('labio') else 1.04); f, c = mano(v(0, 0, 0), v(1, 0, 0), v(0, 0, 1), l, k=km, curl=k[0], pulgar=k[1], abre=k[2]); piel = L3(s.p['piel'])
            o = malla('mano', f, c - .16 * km, c + .16 * km, .0052 * s.res * .62, mat('piel', attr=True, rug=.52, sss=.22, grano=.12, esc=60), lambda P: np.repeat(piel[None], len(P), 0) * np.array([1.03, .95, .93], F)); _ref(o); s.manos[l][k] = o
        return s.manos[l][k]

    # ── por cuadro ───────────────────────────────────────────────────────────
    def pon(s, pose, donde=(0, 0, 0), giro=0, estrella=None):
        p = s.p; e = s.e = esqueleto(p, pose); s.pose = pose; M = s.M = Matrix.Translation([float(x) for x in donde]) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(s.esc, 4); B = huesos(s.e0, e)
        for o, V, W in s.seg:
            R = None
            for b, w, uno in W: Rb, o0, o1 = B[b]; q = (V - o0) @ Rb.T + o1; R = q if uno else (q * w if R is None else R + q * w)
            o.data.vertices.foreach_set('co', R.astype(F).ravel()); o.data.update(); o.matrix_world = M
        if s.estr:
            o, L = s.estr; Rb, o0, o1 = B[TW]; o.matrix_world = M @ base(o1 - Rb @ o0, Rb[:, 0], Rb[:, 1], Rb[:, 2]) @ L; o.hide_render = estrella is False; b_, Lb = s.ribete; b_.matrix_world = M @ base(o1 - Rb @ o0, Rb[:, 0], Rb[:, 1], Rb[:, 2]) @ Lb; b_.hide_render = o.hide_render
        Mh = s.Mh = M @ base(e['cz'], e['Rh'][:, 0], e['Rh'][:, 1], e['Rh'][:, 2]); c = pose.get('cara', {}); ca = s._cara(c)
        for k, x in s.caras.items():
            for o, _ in x: o.hide_render = x is not ca
        for o, L in s.pelo + ca: o.matrix_world = Mh @ L
        S = Mh @ Matrix.Scale(p['hs'], 4); lat, ver = c.get('mira', (0, 0)); g = rot(lat, -ver) @ v(0, -1, 0); x = uni(np.cross(g, v(0, 0, 1))); y = np.cross(g, x)
        for o, b, q in s.ojos:
            o.matrix_world = S @ base(q, x, y, g, s.eo); w = q + uni(g + v(.20, 0, .30)) * s.eo; n = uni(w - q); x2 = uni(np.cross(n, v(0, 0, 1))); b.matrix_world = S @ base(w, x2 * .15, np.cross(n, x2) * .17, n * .03, s.eo); b.hide_render = c.get('abre', .9) < .35
        for l, n in ((1, 'i'), (-1, 'd')):
            h = s._mano(l, pose.get('dedos_' + n, {}))
            for o in s.manos[l].values(): o.hide_render = o is not h
            E = e['E'][l] @ np.diag([1, 1 * l * l, 1]).astype(F); E0 = np.stack([v(1, 0, 0), np.cross(v(1, 0, 0), v(0, 0, 1)) * l, v(0, 0, 1)], 1); R = E @ E0.T; h.matrix_world = M @ base(e['mun'][l], R[:, 0], R[:, 1], R[:, 2])
        return s

    def oculta(s, si=True):
        for o in [x[0] for x in s.seg] + [x[0] for x in s.pelo] + [y[0] for x in s.caras.values() for y in x] + [y for x in s.ojos for y in x[:2]] + [o for m in s.manos.values() for o in m.values()] + ([s.estr[0]] if s.estr else []): o.hide_render = si

    def en_mano(s, l, d=0., p=0., n=0., Q=None):
        """Matriz del mundo sujeta a la mano l (+1 izquierda): d hacia los dedos, p hacia el pulgar, n hacia la palma."""
        E = s.e['E'][l]; o = s.e['mun'][l] + E @ v(d, p, n); Rm = s.M.to_3x3().normalized(); c = s.M @ Vector([float(x) for x in o]); R = Matrix(np.asarray(E, float).tolist()); R = Rm @ R; m = R.to_4x4(); m.translation = c; return m if Q is None else m @ Q

    def local(s, pto, donde, giro):
        M = Matrix.Translation([float(x) for x in donde]) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(s.esc, 4); q = M.inverted() @ Vector([float(x) for x in pto]); return (q.x, q.y, q.z)


def vida(pose, t, sem=0, parp=(), fza=1.0):
    """Respiración, peso que cambia de pie y parpadeos."""
    q = dict(pose); r = math.sin(6.283 * .27 * t + sem); q['inclina'] = q.get('inclina', 0) + .7 * r * fza; a = q.get('cab', (0, 0, 0)); q['cab'] = (a[0] + 1.6 * onda(t, sem) * fza, a[1] + 1.1 * onda(t, sem + 2) * fza - .3 * r, a[2] + 1.2 * onda(t, sem + 4) * fza)
    q['pelvis'] = tuple(np.array(q.get('pelvis', (0, 0, .8))) + np.array([.004 * onda(t, sem + 6, .22) * fza, 0, .0015 * r])); c = dict(q.get('cara', {})); ab = c.get('abre', .92)
    for b in parp:
        d = (t - b) / .075
        if -1 < d < 1.6: ab *= max(.0, abs(d) if d < 0 else d / 1.6) ** .7
    c['abre'] = ab; q['cara'] = c; return q


def camina(f, zanc=.30, alto=.06, brazo=.20, ancho=.10):
    """Ciclo de paso. f: fase (1 = dos pasos). Devuelve pose de piernas, cadera y brazos."""
    q = {};
    for s, n, d in ((1, 'i', 0), (-1, 'd', .5)):
        u = (f + d) % 1
        if u < .5: k = u / .5; y = -zanc + 2 * zanc * k; z = .095 + max(0, k - .72) / .28 * .045; r = -14 * max(0, 1 - k / .18) + 30 * max(0, (k - .72) / .28)
        else: k = (u - .5) / .5; m = suave(k); y = zanc - 2 * zanc * m; z = .095 + alto * math.sin(math.pi * min(1, k * 1.05)) + .045 * max(0, 1 - k * 3); r = 30 * max(0, 1 - k * 1.8) - 14 * max(0, (k - .55) / .45)
        q['pie_' + n] = (s * ancho, y, z); q['punta_' + n] = (s * 5, r); q['rodilla_' + n] = (s * .08, -1, .15)
        b = math.cos(6.283 * (f + d) + .3); q['mano_' + n] = (s * .27, -.06 + brazo * b, .74 + .04 * abs(b)); q['codo_' + n] = (s * .35, 1, -.3)
    q['pelvis'] = (.012 * math.sin(6.283 * f), 0, .785 + .014 * math.cos(12.566 * f + .4)); q['giro_torso'] = 5 * math.sin(6.283 * f + 1.2); q['ladeo'] = 1.5 * math.sin(6.283 * f); return q


class Perro:
    """Canelo: cabeza y cola con movimiento propio."""
    def __init__(s, res=1.25, mira=(0, -14, 0)):
        import escenario; obs, _ = _nuevos(lambda: escenario.perro((0, 0, 0), 0, 1.0, mira, res=res)); s.R0 = rot(*mira); s.ch = v(0, -.10, .50); s.cab, s.fijo = [], []
        for o in obs:
            nm = o.name.split('.')[0]
            if nm in ('perro', 'collar'):
                V = _ref(o); [_tela_fija(m) for m in o.data.materials]; s.fijo.append((o, V, paso(.17, .25, V[:, 1]) * paso(.30, .2, V[:, 2]) if nm == 'perro' else None))
            else:
                if len(o.data.vertices) > 700: _ref(o); [_tela_fija(m) for m in o.data.materials]
                s.cab.append((o, o.matrix_world.copy()))

    def pon(s, donde, giro=0, k=1.0, mira=(0, -14, 0), cola=0., estira=0.):
        M = Matrix.Translation([float(x) for x in donde]) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(k, 4); s.M = M
        for o, V, w in s.fijo:
            P = V.copy()
            if w is not None: R = rot(cola); q = V - v(0, .18, .07); P = V + w[:, None] * (q @ R.T - q)
            if estira: P[:, 2] += estira * paso(.05, .4, V[:, 2]) * .06
            o.data.vertices.foreach_set('co', P.astype(F).ravel()); o.data.update(); o.matrix_world = M
        R = rot(*mira) @ s.R0.T; c = s.ch + v(0, 0, .06 * estira); T = M @ base(c - R @ s.ch, R[:, 0], R[:, 1], R[:, 2])
        for o, L in s.cab: o.matrix_world = T @ L
        return s


def mueve_cam(c, o, a, mm=None, foco=None):
    c.location = o; c.rotation_euler = (Vector(a) - Vector(o)).to_track_quat('-Z', 'Y').to_euler()
    if mm: c.data.lens = mm
    if foco is not None: c.data.dof.focus_distance = (Vector(foco) - Vector(o)).length
