"""Tomas 2 a 9 del corto (la 1 vive en pelicula.py)."""
import pelicula as P
from pelicula import *


def act(q): return R['act'][q]
def piernas(p): return {k: x for k, x in p.items() if k in PIERNAS}
def mas(a, b): return tuple(float(x + y) for x, y in zip(a, b))
def malla_de(pref): return [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(pref)]


def aire(color, fza=None):
    """Cambia el color de la bruma ya puesta en los materiales."""
    for m in bpy.data.materials:
        if m.use_nodes and any(n.type == 'CAMERA' for n in m.node_tree.nodes):
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION': n.inputs['Color'].default_value = hx(color); n.inputs['Strength'].default_value = fza if fza is not None else n.inputs['Strength'].default_value


class Cielo:
    """Cielo que cambia de hora mezclando paletas."""
    def __init__(s, *pal): s.p = pal; cielo(pal[0], 1., 1.); s.w = bpy.context.scene.world; N = s.w.node_tree.nodes; s.r = next(n for n in N if n.type == 'VALTORGB'); s.m = [n for n in N if n.type == 'MAP_RANGE'][-1]
    def pon(s, a, b, u, fza=1., cam=1.):
        e = s.r.color_ramp.elements
        for i, x in enumerate(e): ca, cb = hx(s.p[a][i][1]), hx(s.p[b][i][1]); x.color = tuple(p + (q - p) * u for p, q in zip(ca, cb))
        s.m.inputs['To Min'].default_value = fza; s.m.inputs['To Max'].default_value = fza * cam


def propio(o):
    """Copia del material solo para este objeto; devuelve su Principled."""
    m = o.data.materials[0].copy(); o.data.materials[0] = m; return m.node_tree.nodes['Principled BSDF']


# ── 2 · Azotea (2.0 s) ───────────────────────────────────────────────────────
def toma2(res):
    k = monta(2, res); B, pb, db, gb = act('beto'); M, pm, dm, gm = act('memo'); W, dw, gw, kw, mw = R['perro']; cam = R['cam'][0]; D = Vector((.27, .02, 2.86)); bpy.context.view_layer.update()
    cen = lambda o: o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
    pl = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('plato') or (o.name.startswith(('cil',)) and (cen(o) - D).length < .42 and max(o.dimensions) < .62 and cen(o).z > 2.62))]; ant = Grupo(pl, Matrix.Translation(D))
    met = [o for o in malla_de('liso#c9ccd00.25') if (cen(o) - Vector((.1, -.06, 2.36))).length < .2]; pv = Vector((.205, .045, 2.41)); lla = Grupo(met, Matrix.Translation(pv)); eje = Vector((-.15, -.15, -.09)).normalized().cross(Vector((0, 0, 1))).normalized()
    l = lambda p: loc('beto', db, gb, p); lm = lambda p: loc('memo', dm, gm, p)
    BP = Pista((0, {**pb, 'cab': (-6, -4, 2), 'cara': dict(risa=.35, mira=(0, 4), ceja=.5, abre=.80, pena=.4)}), (.70, {}), (1.05, {'cab': (-14, -14, 4), 'cara': dict(risa=.8, abre=1.0, ceja=.9)}), (1.45, {'cab': (-46, 4, 6), 'cara': dict(risa=1.0, mira=(-10, -6), abre=.85, pena=.7)}))
    MP = Pista((0, {**pm, 'cara': dict(risa=.5, mira=(4, 14), ceja=.8, abre=.95)}), (1.05, {}), (1.42, {'mano_i': (.34, -.40, 1.22), 'codo_i': (1, .2, -.8), 'dedos_i': dict(d=(-.6, -.8, .1), n=(-.75, .6, .15), curl=1.0, pulgar=.0, abre=0), 'cab': (-10, -20, 7), 'cara': dict(risa=1.0, abre=.88, ceja=.9)}, 'resorte'))

    def f(t):
        g = 15 * math.sin(6.283 * 1.9 * t) * (1 - suave(tramo(t, .55, .85))); q = vida(BP(t), t, 1, (.30, 1.72)); h = Vector(l((.20, .05, 2.37))); q['mano_d'] = tuple(h + Vector((0, 0, .018 * g / 15))); B.pon(q, db, gb)
        lla.pon(Matrix.Translation(pv) @ Matrix.Rotation(math.radians(g), 4, eje)); a = clave(t, (.55, 1.), (1.18, 0., 'resorte')); an = Matrix.Translation(D) @ Matrix.Rotation(math.radians(-16 * a), 4, 'Z') @ Matrix.Rotation(math.radians(26 * a + 1.0 * g / 15 * (t < .8)), 4, 'X'); ant.pon(an)
        M.pon(vida(MP(t), t, 3, (.62, 1.95)), dm, gm); W.pon(dw, gw, kw, (-20 + 8 * onda(t, 1), -30 + 5 * onda(t, 3), 6 + clave(t, (.8, 0), (1.1, 12), (1.6, 4))), 32 * math.sin(6.283 * 3.1 * t))
        u = sale(t / 2.4); mueve_cam(cam, lerp((-.42, -4.35, 1.15), (.00, -3.85, 1.70), u), lerp((-.18, .2, 1.62), (.02, .2, 1.98), u), 34, (-.1, .1, 1.7))
    return f, k, 2.3


# ── 3 · Sala de juntas (2.1 s) ───────────────────────────────────────────────
def silla(x, y, rz, c):
    M = MT((x, y, 0), rz); T = lambda *p: tuple(M @ Vector(p)); t, m = liso(c, .75, sheen=.4, grano=.3, esc=160), liso('#b98a55', .45, var=.1)
    bloque(T(0, 0, .46), (.50, .48, .09), t, .04, rz); bloque(T(0, .24, .74), (.50, .09, .48), t, .04, rz, rx=-8 if abs(rz) < 1 or abs(abs(rz) - 180) < 1 else 0)
    for a in (-1, 1):
        for b in (-1, 1): cil(T(a * .19, b * .18, .43), T(a * .23, b * .23, 0), .018, m, .013)


def sala(res):
    """Sala de juntas lista para recibir gente: madera, luz de día y una pantalla por encender."""
    bloque((0, 0, -.05), (7, 9, .1), liso('#c99a66', .5, var=.12, grano=.2, esc=12), 0)
    for i in range(9): bloque((-2.7 + .68 * i, 0, .001), (.008, 9, .004), liso('#9a7048', .7), 0)
    mu = muro('#f0dfc0', grano=.35); yb = 2.9; bloque((0, yb + .1, 1.55), (7, .2, 3.1), mu, 0); bloque((2.25, 0, 1.55), (.2, 9, 3.1), muro('#d9674a', grano=.35), 0); bloque((0, 0, 3.05), (7, 9, .1), muro('#f8ecd6', grano=.3), 0)
    for i in range(30): bloque((-1.86 + .128 * i, yb - .02, 1.72), (.070, .06, 2.05), liso('#a8693a', .5, var=.16, grano=.25, esc=30), .012)
    bloque((0, yb + .01, .34), (7, .06, .68), muro('#c8553d', grano=.3), .01)
    # pantalla, barra con cámara y mueble
    bloque((0, yb - .10, 1.80), (2.72, .06, 1.60), liso('#241e1c', .4), .02); rt = C.pantalla(); sc = mat('pantalla', img=rt, rug=.6); nt = sc.node_tree; nt.links.new(next(x for x in nt.nodes if x.type == 'TEX_IMAGE').outputs['Color'], nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.1
    pa = rejilla('pantalla', np.array([[[x, yb - .135, z] for z in (1.065, 2.535)] for x in (-1.307, 1.307)], np.float32), np.array([[[0, 0], [0, 1]], [[1, 0], [1, 1]]]), sc); tapa_ = bloque((0, yb - .142, 1.80), (2.614, .004, 1.47), mat('apagada', hx('#1b2130'), .12, coat=.8), 0)
    bloque((0, yb - .16, .93), (.92, .08, .09), liso('#2b2624', .5), .03); cil((0, yb - .20, .93), (0, yb - .215, .93), .028, liso('#0e0d10', .1, coat=1)); led = bloque((.14, yb - .203, .93), (.05, .006, .012), luzm('#7be08a', 6), .002)
    bloque((0, yb - .26, .42), (2.4, .44, .52), liso('#8a4f2c', .5, var=.14, grano=.2, esc=30), .03); [bloque((x, yb - .485, .42), (.74, .02, .42), liso('#9c5c34', .5, var=.1), .01) for x in (-.78, 0, .78)]; maceta((-1.02, yb - .28, .68), .10, alto=1.5, s=4); maceta((1.02, yb - .28, .68), .08, alto=1.2, flor=('#f4b23c', '#ee8434'), s=6)
    # mesa, sillas y equipo sobre la mesa
    mm = liso('#b8753f', .32, coat=.35, var=.12, grano=.12, esc=24); bloque((-.12, .30, .735), (1.16, 2.9, .06), mm, .028); [bloque((-.12, y, .36), (.62, .10, .70), liso('#6b3f26', .5), .03) for y in (-.55, 1.15)]
    for i, (y, c) in enumerate(((-.62, '#e9b45c'), (.30, '#2f5fa8'), (1.18, '#e9b45c'))): silla(-1.02, y, 90, c); silla(.80, y, -90, ('#d9574a', '#e9d5b0', '#d9574a')[i]) if i < 2 else None
    for y in (-.30, .78): cil((-.12, y, .766), (-.12, y, .790), .075, liso('#f3ece0', .4), .068); cil((-.12, y, .790), (-.12, y, .794), .05, liso('#3a3532', .7))
    for x, y in ((-.52, -.10), (.28, .10), (-.50, .82)): bloque((x, y, .769), (.20, .28, .006), liso('#fbf4e6', .8), .002, 8); cil((x + .02, y + .20, .765), (x + .02, y + .20, .835), .034, liso('#c40d14', .4, coat=.4), .040)
    # ventana a la ciudad (izquierda), lámpara y micrófono de techo
    for a, b in ((-4.5, -.9), (2.3, 4.5)): bloque((-2.2, (a + b) / 2, 1.55), (.2, b - a, 3.1), mu, 0)
    bloque((-2.2, .7, .35), (.2, 3.2, .7), mu, 0); bloque((-2.2, .7, 2.88), (.2, 3.2, .44), mu, 0); mv = liso('#f6e8cc', .6); [bloque((-2.12, y, 1.68), (.07, .06, 2.0), mv, .01) for y in (-.88, .17, 1.23, 2.28)]; bloque((-2.10, .7, .72), (.26, 3.3, .05), mv, .015)
    bloque((-.12, .35, 2.45), (.10, 2.0, .07), liso('#2b2624', .5), .02); lam = bloque((-.12, .35, 2.408), (.07, 1.9, .02), luzm('#ffd9a0', 5), .005); [cil((-.12, y, 2.48), (-.12, y, 3.0), .006, liso('#2b2624', .5)) for y in (-.4, 1.1)]; bloque((1.05, .9, 2.975), (.60, .60, .05), liso('#fbf6ec', .7), .02)
    return pa, tapa_, led, lam


def toma3(res):
    R.clear(); R.update(act={}); pa, tp, led, lam = sala(res); K = Actor('karla', None, res); d, g = (1.02, 1.62, 0), -34; tb, _ = nuevos(lambda: bloque((0, 0, 0), (.26, .018, .19), liso('#2a2f38', .3, coat=.5), .012)); tb = tb[0]; br = nuevos(lambda: bloque((0, 0, 0), (.235, .003, .165), luzm('#ffd9b0', 1.1), 0))[0][0]
    ciudad(-160, -20, -60, 200, 900, 20, z=-22, base=2.0, semilla=3); bloque((-300, 60, -24), (500, 900, 3), liso('#8fa070', .95), 0)
    cielo([(-1, '#a08a72'), (-.02, '#fff0d8'), (.12, '#e4ecee'), (.40, '#a9cbe6'), (1, '#5b93cf')], 1.0); sol((1, .25, -.52), 4.2, '#ffe0b0', 2); area((-1.95, .7, 1.7), (0, .7, 1.2), 1.9, 95, '#eaf2ff', 3.0); area((.2, -3.6, 2.5), (0, 1.2, 1.2), 2.4, 85, '#ffeedd'); lz = area((-.12, .35, 2.38), (-.12, .35, 0), .2, 30, '#ffd9a0', 1.9); lp = area((0, 2.70, 1.8), (0, 0, 1.2), 2.4, 10, '#ffb27a', 1.4); bruma('#e8e6dc', 30, 500, .5)
    cam = camara((.30, -3.2, 1.55), (0, 1.6, 1.42), 34, 5.0, (1, 1.6, 1.3))
    KP = Pista((0, dict(mano_i=(.13, -.27, 1.00), codo_i=(1, .3, -.7), dedos_i=dict(d=(-.75, -.6, .1), n=(0, -.1, 1), curl=.25, pulgar=.5), mano_d=(.02, -.32, 1.12), codo_d=(-1, .2, -.5), dedos_d=dict(d=(.45, -.6, -.35), n=(.3, .2, -.9), curl=(.1, .8, .9, .9), pulgar=.5, abre=0), cab=(6, 16, 0), inclina=4, cara=dict(risa=.45, mira=(0, -8), abre=.78, ceja=.4))), (.36, dict(mano_d=(.03, -.33, 1.12))), (.46, dict(mano_d=(.04, -.315, 1.065)), 'entra'), (.60, dict(mano_d=(-.02, -.33, 1.14))),
               (1.10, dict(mano_d=(-.42, -.22, 1.22), codo_d=(-1, .2, -.6), dedos_d=dict(d=(-.75, -.2, .6), n=(.2, -1, .2), curl=(.1, .1, .1, .1), abre=.4), cab=(-34, -6, -4), inclina=0, giro_torso=-10, cara=dict(risa=.95, mira=(-10, 4), abre=.95, ceja=.9))), (1.9, dict(cab=(-28, -4, -6), cara=dict(abre=.88))))
    b = tp.data.materials[0].node_tree.nodes['Principled BSDF']; bl, bm_ = propio(led), propio(lam)

    def f(t):
        K.pon(vida(KP(t), t, 5, (.22, 1.45)), d, g); M = K.en_mano(1, .10, 0, .045); X = (K.en_mano(1).to_3x3() @ Vector((1, 0, 0))).normalized(); Z = (M.translation - (K.M @ Vector((0, 0, 1.55)))).normalized(); Mt = K.M.to_3x3().normalized().to_4x4(); Mt.translation = K.M @ Vector((.035, -.36, 1.045)); Mt = Mt @ Matrix.Rotation(math.radians(-58), 4, 'X') @ Matrix.Rotation(math.radians(4), 4, 'Y'); tb.matrix_world = Mt; br.matrix_world = Mt @ Matrix.Translation((0, .011, 0))
        on = t >= .62 and not (.68 <= t < .73); tp.hide_render = on; e = 1. if on else 0.; lp.data.energy = 26 * e * sale(tramo(t, .6, .9)); bl.inputs['Emission Strength'].default_value = 6 if t > .5 else .3; w = suave(tramo(t, .50, .80)); bm_.inputs['Emission Strength'].default_value = .4 + 5 * w; lz.data.energy = 2 + 30 * w
        u = tramo(t, 1.02, 2.1); a = u * u * (3 - 2 * u); s = sale(tramo(t, 0, 1.2)); O = lerp((.62, -2.95, 1.60), (.50, -2.55, 1.52), s); A = lerp((.44, 1.6, 1.26), (.42, 1.6, 1.32), s); mueve_cam(cam, lerp(O, (0, 1.30, 1.80), a), lerp(A, (0, 2.9, 1.80), min(1, a * 1.5)), 34, lerp((.9, 1.6, 1.3), (0, 2.765, 1.8), a))
    return f, dict(exp=.05), 2.1


# ── 4 · El escenario y el saludo (2.7 s) ─────────────────────────────────────
def focos():
    """Discos encendidos de los seis reflectores, de izquierda a derecha."""
    bpy.context.view_layer.update(); o = sorted(malla_de('luz#ffd28a'), key=lambda o: o.location.x); return [propio(x) for x in o]


def toma4(res):
    k = monta(3, res); my = 5.2; B, pb, db, gb = act('beto'); K, pk, dk, gk = act('karla'); Q, pq, dq, gq = act('cliente'); M, pm, dm, gm = act('memo'); cam = R['cam'][0]; fo = focos()
    tab = [o for o in malla_de('liso#2a2f38') if max(o.dimensions) < .5]; Ke = MT(dk, gk); tg = Grupo(tab, Ke); est = next(l for l in luces('area') if abs(l.location.y - (my - 2.4)) < .01); C0 = v(-.01, -.10, .97); lk = lambda p: loc('karla', dk, gk, p); lq = lambda p: loc('cliente', dq, gq, p)
    caja_ = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('bloque', 'cil')) and .55 < o.location.x < 1.6 and 2.9 < o.location.y < 3.75 and o.location.z < 1.1]; cs = Grupo(caja_)
    KP = Pista((0, {**pk, 'mano_d': (-.20, -.24, .90), 'cab': (-4, -4, 2), 'cara': dict(risa=.75, mira=(3, -2), abre=.95, ceja=.8)}), (.85, {}), (1.22, {'mano_d': pk['mano_d'], 'cara': pk['cara'], 'cab': pk['cab']}), (1.7, {'cab': (-6, 3, 7)}), (2.2, {'cab': (-8, -4, 4)}))
    QP = Pista((0, {**pq, 'mano_d': (-.22, -.20, .88), 'cara': dict(risa=.8, abre=.95, mira=(-2, 2), ceja=.8)}), (.80, {}), (1.18, {'mano_d': pq['mano_d'], 'cara': pq['cara']}), (1.6, {'cab': (6, 8, -7), 'inclina': 11}), (2.1, {'cab': (4, 0, -6), 'inclina': 5}))
    BP = Pista((0, {**pb, 'cab': (20, -4, 0), 'cara': dict(risa=.8)}), (1.1, {}), (1.4, {'cab': pb['cab'], 'cara': pb['cara']}))

    def f(t):
        i = tramo(t, 1.22, 1.9); z = .034 * math.sin(6.283 * 2.7 * (t - 1.22)) * math.exp(-1.5 * (t - 1.22)) if t > 1.22 else 0; ck = tuple(C0 + v(-.085, -.015, z)); cq = tuple(C0 + v(.085, .02, z)); a, b = KP(t), QP(t); m = suave(tramo(t, .85, 1.22)); mq = suave(tramo(t, .80, 1.18)); a = dict(a); b = dict(b); a['mano_d'] = lerp((-.20, -.24, .90), lk(ck), m); b['mano_d'] = lerp((-.22, -.20, .88), lq(cq), mq)
        K.pon(vida(a, t, 4, (.55, 2.35)), dk, gk); tg.pon(K.M @ Matrix.Scale(1 / K.esc, 4)); Q.pon(vida(b, t, 7, (.9, 1.95)), dq, gq)
        # Beto entra saludando; Memo empuja el estuche
        u = tramo(t, .0, 1.15); x = -1.75 + 1.65 * u; q = BP(t)
        if u < 1: w = camina(u * 1.75 + .1, .24, .05, .1, .09); q = {**q, **{c: w[c] for c in ('pie_i', 'pie_d', 'punta_i', 'punta_d', 'rodilla_i', 'rodilla_d', 'pelvis')}}
        s = math.sin(6.283 * 1.9 * t); q = {**q, 'mano_d': (-.38 + .055 * s, -.12, 1.50 - .02 * abs(s)), 'dedos_d': dict(d=(-.15 + .35 * s, -.1, 1), n=(0, -1, 0), curl=.1, abre=.5)}; B.pon(vida(q, t, 6, (1.6,)), (x, db[1], db[2]), clave(t, (.85, 78), (1.25, gb)))
        e = .62 * (1 - sale(t / 2.7)); w = camina(.15 + (2.7 - 1.3 * e) * .55, .24, .05, 0, .1); q = {**pm, **{c: w[c] for c in ('pie_i', 'pie_d', 'punta_i', 'punta_d', 'rodilla_i', 'rodilla_d')}} if t < 2.0 else pm; M.pon(vida(q, t, 8, (1.3,)), mas(dm, (e, 0, 0)), gm); cs.pon(Matrix.Translation((e, 0, 0)))
        on = [suave(tramo(t, .42 + .13 * j, .50 + .13 * j)) for j in range(6)]; [setattr(b_.inputs['Emission Strength'], 'default_value', .25 + 13.75 * o) for b_, o in zip(fo, on)]; est.data.energy = 25 + 135 * sum(on) / 6
        # de la pantalla hacia atrás, por encima del saludo
        u = tramo(t, 0, 1.45); a = 1 - (1 - u) ** 2.6 if u < 1 else 1; a = suave(u) * .35 + a * .65; y = 5.36 + (-3.52 - 5.36) * a; zc = clave(a, (0, 2.55), (.55, 2.62), (1.0, 1.28)); xc = .62 * math.sin(math.pi * min(1, a * 1.0)) * (1 - a) * 1.6; za = clave(a, (0, 2.55), (.35, 2.5), (1, 1.42)); ya = 7.8 + (.4 - 7.8) * suave(a)
        f2 = tramo(t, 1.45, 2.7); mueve_cam(cam, (xc, y + .16 * f2, zc), (0, max(ya, y + 1.5), za), 38, (0, max(y + 2.3, 0), 1.3) if a < .8 else lerp((0, 1.2, 1.3), (0, 0, 1.3), tramo(a, .8, 1)))
        return dict(exp=.0)
    return f, k, 2.75


# ── 5 · Guarda, apaga y sale (2.2 s) ─────────────────────────────────────────
def toma5(res):
    k = monta(3, res, fuera=('karla', 'cliente', 'memo'), tope=res); B, pb, db, gb = act('beto'); cam = R['cam'][0]; fo = focos(); my = 5.2; [setattr(o, 'hide_render', True) for o in malla_de('liso#2a2f38') if max(o.dimensions) < .5]
    for o in luces('sol'): o.data.energy = 1.1; o.data.color = hx('#ff8f6a')[:3]
    est = next(l for l in luces('area') if abs(l.location.y - (my - 2.4)) < .01); rel = next(l for l in luces('area') if l is not est); rel.data.energy = 34; rel.data.color = hx('#ffd0a4')[:3]; frio = area((-2.2, -1.6, 3.0), (0, .8, 1.1), 2.4, 42, '#8fa8ff'); contra = area((1.6, 3.6, 2.6), (0, .8, 1.3), 1.2, 70, '#ffb46e')
    ci = Cielo([(-1, '#4a3440'), (-.02, '#ff9a5a'), (.12, '#e07a72'), (.32, '#8a5f9a'), (.60, '#41458c'), (1, '#1c2658')], [(-1, '#2a2338'), (-.02, '#d9705e'), (.12, '#a05a7e'), (.32, '#4f4688'), (.60, '#283070'), (1, '#121a44')]); aire('#a86a82', .7); pn = [o for o in bpy.data.objects if o.name.startswith('pantalla')]; ps = [propio(o) for o in pn]; neg = pn[0].copy(); neg.data = pn[0].data.copy(); bpy.context.scene.collection.objects.link(neg); neg.location = Vector(neg.location) + Vector((0, -.012, 0)); neg.data.materials.clear(); neg.data.materials.append(mat('negra', hx('#161a28'), .22, coat=.6))
    # estuche con la caja de herramientas y tablero con palanca
    ce = (-.62, .52, 0); az, tr = liso('#2f3f63', .5), liso('#d9d4c8', .35, metal=.5); bloque(mas(ce, (0, 0, .42)), (.62, .46, .72), az, .03); [bloque(mas(ce, (sx * .30, -.22, .42)), (.045, .045, .74), tr, .01) for sx in (-1, 1)]; [bloque(mas(ce, (0, -.225, z)), (.62, .035, .045), tr, .01) for z in (.08, .56, .76)]; [cil(mas(ce, (sx * .23, -.2, .04)), mas(ce, (sx * .23, -.15, .04)), .04, liso('#1d1a19', .7)) for sx in (-1, 1)]
    cu, ta = caja_abre(); Mc = MT((-.62, .50, .785), 8)
    tx = (.66, .78); bloque((tx[0], tx[1], .60), (.09, .09, 1.2), tr, .01); bloque((tx[0], tx[1], .03), (.42, .36, .06), az, .015); bloque((tx[0], tx[1] - .02, 1.27), (.40, .16, .46), liso('#c9452f', .45, coat=.2), .025); bloque((tx[0], tx[1] - .105, 1.27), (.33, .012, .39), liso('#f1e0c2', .6), .006)
    pil = [propio(cil((tx[0] - .10 + .10 * i, tx[1] - .11, 1.405), (tx[0] - .10 + .10 * i, tx[1] - .125, 1.405), .016, luzm('#ffb84a', 7))) for i in range(3)]; pvt = Vector((tx[0], tx[1] - .125, 1.25)); pal = Grupo(nuevos(lambda: [cil((0, 0, 0), (0, -.02, .15), .012, liso('#2b2624', .4)), cil((-.05, -.022, .155), (.05, -.022, .155), .018, liso('#d10a14', .4))])[0]); bloque(pvt, (.05, .04, .20), liso('#2b2624', .5), .01)
    d, g = (.05, .98, 0), 6; l = lambda p: loc('beto', d, g, p); pm = lambda a: pvt + Matrix.Rotation(math.radians(a), 3, 'X') @ Vector((0, -.05, .155)); tapm = lambda an: tapa(Mc, an) @ Vector((0, -.10, .27)); G = 1.30

    def f(t):
        an = clave(t, (.02, 78), (.30, 0, 'entra'), (.36, 4), (.42, 0)); a = clave(t, (.50, 0), (.66, 138, 'entra')); dd, gg, w = d, g, None
        # manos: la derecha (lado de la caja) cierra la tapa y luego toma el asa; la izquierda baja la palanca
        md = clave(t, (.0, l(tapm(78))), (.30, l(tapm(0)), 'entra'), (.55, l(tapm(0))), (.85, (-.24, -.22, .98)), (1.02, (-.24, -.22, .98)), (G, l(Mc @ Vector((0, 0, .345)))))
        if t < .30: md = l(tapm(an))
        mi = clave(t, (0, (.30, -.22, 1.02)), (.42, l(pm(0))), (.50, l(pm(0)))); mi = l(pm(a)) if .42 <= t < .80 else clave(t, (.80, l(pm(138))), (1.12, (.115, -.30, .99))) if t >= .80 else mi
        q = dict(pelvis=(0, 0, .79), inclina=clave(t, (0, 9), (.35, 7), (.66, 5), (.9, 0), (1.1, 1), (G, 7), (1.5, 0)), giro_torso=clave(t, (0, -16), (.3, -10), (.55, 16), (.95, 0)), mano_d=md, codo_d=(-1, .4, -.3), dedos_d=dict(curl=clave(t, (.85, .3), (G, .85)), abre=.1, pulgar=.5), mano_i=mi, codo_i=(1, .3, -.5), dedos_i=dict(curl=clave(t, (.3, .35), (.45, .85), (.78, .85), (.95, .3)), abre=.1, pulgar=.7),
                 cab=clave(t, (0, (-34, 16, 0)), (.30, (-28, 14, 0)), (.52, (26, 8, 0)), (.70, (24, 6, 0)), (.95, (-16, -14, -4)), (1.12, (-14, -10, -4)), (1.30, (6, 22, 4)), (1.55, (-8, 2, 4))), cara=dict(risa=clave(t, (0, .4), (1.1, .5), (1.4, .85)), mira=(0, clave(t, (.7, -4), (.95, 6), (1.2, 4), (1.35, -10), (1.6, 0))), abre=clave(t, (0, .8), (.95, 1.0), (1.3, .72), (1.6, .88)), ceja=.6, pena=clave(t, (0, .4), (1.3, 1.))))
        u = tramo(t, 1.46, 2.5)
        if t > 1.46:
            gg = clave(t, (1.46, g), (1.85, -62)); s = u * 1.04; ph = (t - 1.46) * 1.55; w = camina(ph + .30, .27, .06, .16, .09); m = suave(tramo(t, 1.46, 1.70)); c = _mezcla_piernas(q, w, m); q = {**q, **c, 'mano_d': (-.30, -.08 + .05 * math.sin(6.283 * ph), .70), 'codo_d': (-.4, 1, -.3), 'giro_torso': w['giro_torso'] * m}; gr = math.radians(gg); dist = clave(t, (1.46, 0), (1.75, .16, 'entra'), (2.5, 1.10, 'recta')); dd = (d[0] - dist * .90, d[1] - dist * .46, 0)
        elif t > G: q['mano_d'] = clave(t, (G, l(Mc @ Vector((0, 0, .345)))), (1.50, (-.30, -.12, .70))); q['codo_d'] = (-.6, .8, -.3)
        q['mano_i'] = clave(t, (1.60, q['mano_i']), (1.95, (.25, -.18, .78))) if t > 1.6 else q['mano_i']; B.pon(vida(q, t, 2, (.86, 1.78)), dd, gg)
        if t < G: cu.pon(Mc); ta.pon(tapa(Mc, an))
        else:
            h = B.en_mano(-1, .06, 0, .03).translation; M_ = Matrix.Translation(h) @ Matrix.Rotation(math.radians(clave(t, (G, 8), (1.75, gg + 90))), 4, 'Z') @ Matrix.Translation((0, 0, -.318)); cu.pon(M_); ta.pon(M_)
        pal.pon(Matrix.Translation(pvt) @ Matrix.Rotation(math.radians(a), 4, 'X') @ Matrix.Translation((0, -.02, 0)))
        off = [1 - tramo(t, .72 + .17 * j, .76 + .17 * j) for j in range(3)]
        for j, b_ in enumerate(fo): b_.inputs['Emission Strength'].default_value = .12 + 13.9 * off[j // 2]
        for j, b_ in enumerate(pil): b_.inputs['Emission Strength'].default_value = .15 + 7 * off[j]
        p_ = 1 - tramo(t, 1.24, 1.32); neg.hide_render = p_ > .02; [setattr(b_.inputs['Emission Strength'], 'default_value', .02 + 1.08 * p_) for b_ in ps]; est.data.energy = 4 + 150 * sum(off) / 3; contra.data.energy = 18 + 60 * sum(off) / 3; n = suave(tramo(t, .7, 2.2)); ci.pon(0, 1, n, .62 - .16 * n)
        mueve_cam(cam, lerp((.10, -2.55, 1.32), (.02, -2.80, 1.30), t / 2.2), lerp((.02, .9, 1.36), (-.08, .9, 1.42), t / 2.2), 34, (0, .8, 1.3)); return dict(exp=.10)
    return f, k, 2.2


def _mezcla_piernas(q, w, m):
    b = dict(pie_i=(.105, 0, .095), pie_d=(-.105, 0, .095), punta_i=(8, 0), punta_d=(-8, 0), rodilla_i=(.15, -1, 0), rodilla_d=(-.15, -1, 0), pelvis=(0, 0, .79)); return {c: lerp(q.get(c, b[c]), w[c], m) for c in b}


# ── 6 · La ciudad se ilumina (1.3 s) ─────────────────────────────────────────
def toma6(res):
    R.clear(); g = np.random.default_rng(4); cs = ['#d9574a', '#f0b64e', '#4f8f93', '#f2dcb4', '#c9784f', '#7e97b8', '#e79a5e', '#b84a55']
    for i, (x, y, w, d, h) in enumerate([(-5.2, 13, 4.4, 4, 5.6), (-.6, 15.5, 4.2, 4, 3.6), (4.6, 13.6, 4.6, 4, 5.0), (-9, 21, 5, 5, 6), (-3.4, 23, 5, 5, 5.6), (2.6, 24, 5, 5, 6.4), (8.4, 22, 5, 5, 5.2), (-6.4, 32, 6, 5, 6), (.4, 34, 6, 5, 5), (6.8, 33, 6, 5, 7)]): casita(x, y, w, d, h, cs[i % 8], 0, True, 60 + i, -5.2 - .16 * (y - 13))
    ciudad(-130, 130, 44, 300, 3400, 20, z=-17, noche=True, base=1.9, semilla=8, prende=.42); bloque((0, 300, -18.5), (1400, 620, 3), liso('#2a2f4a', .95), 0); cerro(6, 470, 430, 150, -18, col=('#1c2452', '#3c4176', '#8a5f82'))
    lu = []
    for o in malla_de('luz#ff'): b = propio(o); lu.append((b, float(.08 + 1.0 * g.random())))
    vo = next(o for o in bpy.data.objects if o.name.startswith('ventanas')); n = len(vo.data.vertices); c0 = np.empty(n * 4, F); at = vo.data.color_attributes['col']; at.data.foreach_get('color', c0); c0 = c0.reshape(-1, 4); y = _verts_y(vo)[::4]; ti = np.repeat((.10 + .80 * (y - 44) / 256 + .32 * g.random(n // 4)).astype(F), 4)
    papel_picado((-1.9, 1.2, 7.06), (1.9, 1.2, 6.84), 7, cae=.14, semilla=3); R['viento'] = [(o, P._verts(o), P._uvz(o), i) for i, o in enumerate(x for x in bpy.data.objects if x.name.startswith('picado'))]
    ci = Cielo([(-1, '#3a2a48'), (-.02, '#ff9c62'), (.10, '#e8807a'), (.28, '#8f66a4'), (.55, '#454c98'), (1, '#1f2b66')], [(-1, '#0a1026'), (-.02, '#a0607e'), (.10, '#6a4f8c'), (.28, '#313a80'), (.55, '#18245a'), (1, '#0b1436')]); s_ = sol((.7, .5, -.35), 1.6, '#ff9a70', 3); fr = sol((-.3, .6, -.8), .5, '#8fa6ff', 4); bruma('#8a5c86', 24, 640, .52, ('ventc1',), .62)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=5.0, location=(54, 520, 166)); lv = bpy.context.object; lv.data.materials.append(luzm('#fff6de', 9)); bl = propio(lv); cam = camara((0, -4.5, 4.4), (0, 60, 6.5), 34, 8, (0, 24, 0))

    def f(t):
        for b, q in lu: b.inputs['Emission Strength'].default_value = .02 + 4.6 * tramo(t, q, q + .05)
        w = np.clip((t - ti) / .05, 0, 1)[:, None]; c = c0.copy(); c[:, :3] *= .02 + .98 * w; at.data.foreach_set('color', c.ravel()); vo.data.update()
        u = suave(tramo(t, 0, 1.6)); ci.pon(0, 1, u, .85 - .28 * u); s_.data.energy = 1.6 * (1 - u); fr.data.energy = .35 + .3 * u; aire(('#8a5c86', '#7d5684', '#6c5082', '#5a4a80')[min(3, int(u * 4))], .62 - .22 * u); bl.inputs['Emission Strength'].default_value = 12 * suave(tramo(t, .5, 1.0)); viento(t, .8)
        q = sale(t / 1.8); mueve_cam(cam, lerp((-.30, -4.9, 3.6), (0, -4.3, 4.6), q), lerp((-.3, 60, 7.0), (0, 60, 7.2), q), 34, (0, 30, 0)); return dict(exp=.12)
    return f, dict(exp=.12), 1.6


def _verts_y(o): a = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)[:, 1]


# ── 7 · El regreso a casa (3.0 s) ────────────────────────────────────────────
def toma7(res):
    k = monta(4, res); B, pb, db, gb = act('beto'); L, pl, dl, gl = act('lucia'); An, pa, da, ga = act('ana'); Me, pm, dm, gm = act('meche'); W, dw, gw, kw, mw = R['perro']; cam = R['cam'][0]; cj, cc, crz, ck = R['caja'][0]
    T = 1.22; ab = dict(mano_d=(-.02, -.47, .50), codo_d=(-1, .3, -1.5), dedos_d=dict(d=(.75, -.15, .35), n=(.2, 1, 0), curl=.32, abre=.25, pulgar=.3), mano_i=(-.06, -.45, .70), codo_i=(1, -.2, -.6), dedos_i=dict(d=(-.85, -.35, .1), n=(-.2, 1, 0), curl=.30, abre=.3, pulgar=.3))
    pb = {**pb, 'pie_d': (-.10, .37, .09), 'rodilla_d': (-.1, -1, -.8), 'punta_d': (-4, 55), 'pie_i': (.17, -.35, .095), 'rodilla_i': (.35, -1, 1), 'punta_i': (10, 0), 'pelvis': (0, 0, .47)}  # la rodilla cercana al piso: deja libre el abrazo
    BP = Pista((0, {**{q: x for q, x in pb.items() if q not in PIERNAS}, 'inclina': 9, 'cab': (4, 0, 0), 'mano_d': (-.32, -.16, .70), 'mano_i': (.32, -.22, .78), 'cara': dict(risa=.85, mira=(2, 0), abre=1.0, ceja=1., pena=.7)}), (.30, {}), (.80, {q: pb[q] for q in ('mano_d', 'mano_i', 'codo_d', 'codo_i', 'dedos_d', 'dedos_i', 'cab', 'inclina', 'cara')}), (1.05, {}), (1.36, {**ab, 'inclina': -4, 'cab': (-24, 18, 10), 'cara': dict(risa=1.0, abre=.10, pena=1., ceja=.7, mira=(0, -6))}), (2.1, {'cab': (-27, 20, 13), 'inclina': -3}), (3.0, {'cab': (-24, 17, 10), 'inclina': -5}))
    LP = Pista((0, {**{q: x for q, x in pl.items() if q not in PIERNAS}, 'inclina': 6, 'mano_i': (.30, -.20, 1.15), 'mano_d': (-.30, -.20, 1.15), 'cara': dict(risa=1.0, abre=1.0, ceja=1., pena=.4)}), (.45, {}), (.95, {q: pl[q] for q in ('mano_i', 'mano_d', 'codo_i', 'codo_d', 'dedos_i', 'dedos_d', 'cab', 'inclina')}), (1.10, {}), (1.36, {'mano_i': (.20, -.42, 1.22), 'mano_d': (-.20, -.42, 1.20), 'codo_i': (1, -.3, -.4), 'codo_d': (-1, -.3, -.4), 'dedos_i': dict(d=(-.7, -.7, .1), n=(-.5, .8, 0), curl=.3, abre=.2), 'dedos_d': dict(d=(.7, -.7, .1), n=(.5, .8, 0), curl=.3, abre=.2), 'cab': (66, -4, -4), 'inclina': 13, 'cara': dict(risa=.95, abre=.10, pena=.9, ceja=.8)}))
    AP = Pista((0, {**pa, 'mano_d': (-.12, -.26, 1.12), 'mano_i': (.16, -.27, 1.00), 'cab': (-8, 0, 0), 'cara': dict(risa=.7, abre=1., mira=(-6, -4), ceja=.9, pena=.6)}), (.7, {}), (1.4, {**{q: pa[q] for q in ('mano_d', 'mano_i', 'cab', 'cara')}}), (2.4, {'cab': (-18, 8, -13), 'ladeo': -6})); MP = Pista((0, {**pm, 'cab': (-6, 2, 0)}), (1.2, {}), (1.6, {'cab': pm['cab'], 'cara': dict(risa=.95, abre=.7, pena=1.)}), (2.4, {'cab': (-14, 9, 9)}))
    hb = (-.52, .06, 0); pb0 = (-1.42, -.06, 0); lh = (-.258, -.141, 0); pie = piernas(pb)

    def f(t):
        # Beto llega, baja la caja y se hinca
        u = tramo(t, 0, .62); q = BP(t); m = suave(tramo(t, .22, .74)); db_ = lerp(pb0, db, sale(u)); g = clave(t, (0, 74), (.75, gb)); w = camina(.10 + .95 * u, .24, .05, 0, .10); st = _mezcla_piernas({}, w, 1 - suave(tramo(t, .30, .62)) * .3); leg = {c: lerp(st.get(c, pie.get(c, (0, 0, 0))), pie.get(c, st.get(c, (0, 0, 0))), m) for c in set(st) | set(c for c in pie if c != 'sentada')}
        if t > 1.05: v_ = suave(tramo(t, 1.05, 1.42)); db_ = lerp(db, hb, v_); q = {**q, 'pelvis': (0, 0, .47 + .07 * v_)}
        o = 2.2 * math.sin(6.283 * .62 * (t - T)) * suave(tramo(t, 1.4, 1.9)); golpe = clave(t, (T - .02, 0), (T + .10, 1), (T + .5, 0)); q = {**q, **leg, **({'pelvis': q['pelvis']} if t > 1.05 else {})}; q['pelvis'] = mas(q['pelvis'], (0, .035 * golpe, -.012 * golpe)); q['inclina'] = q['inclina'] - 5 * golpe; q['ladeo'] = o; B.pon(vida(q, t, 1, (.35,) if t < 1 else ()), db_, g + o * .8)
        # Lucía sale corriendo y salta a sus brazos
        a = tramo(t, .12, .88); s = tramo(t, .88, T + .05); sal, imp = (.86, 1.42, .14), (.26, .36, .10); p = LP(t)
        if t < .88: dL = lerp(sal, imp, a ** 1.15); w = camina(a * 2.35 + .1, .26, .12, .0, .07); p = {**p, **_mezcla_piernas(p, w, 1.)}; gL = clave(t, (.12, -14), (.6, -40), (.88, gl)); dL = (dL[0], dL[1], .14 if a < .80 else .14 - .14 * tramo(a, .8, 1)); p['pelvis'] = (0, 0, .80)
        else:
            w_ = suave(s) * .55 + s * .45; ctl = (.16, -.10); dL = tuple((1 - w_) ** 2 * imp[c] + 2 * w_ * (1 - w_) * ctl[c] + w_ ** 2 * lh[c] for c in (0, 1)); z = .15 * math.sin(math.pi * min(1, s)) if s < 1 else 0; dL = (*dL, z); gL = clave(t, (.88, gl), (T + .1, -124)); v_ = suave(tramo(t, T - .10, 1.50)); fin = dict(pelvis=(0, 0, .62), pie_i=(.09, .02, .095), punta_i=(4, 0), rodilla_i=(.1, -1, 0), pie_d=(-.09, .10, .13), punta_d=(-4, 30), rodilla_d=(-.1, -1, 0)); vu = piernas(pl); p = {**p, **{c: lerp(vu.get(c, fin[c]), fin[c], v_) for c in fin}}; p['ladeo'] = -o * 1.2; dL = mas(dL, (.004 * o, 0, 0))
        L.pon(vida(p, t, 3, (.5,) if t < 1 else ()), dL, gL + (o if t > T else 0))
        An.pon(vida(AP(t), t, 5, (.5, 1.9)), lerp(mas(da, (.10, .30, 0)), da, suave(tramo(t, .25, .95))), ga); Me.pon(vida(MP(t), t, 6, (.8, 2.2)), dm, gm)
        sa = max(0, math.sin(6.283 * 2.2 * t)) * .05 * (1 - .6 * tramo(t, 1.5, 2.2)); W.pon(mas(dw, (.06, .0, sa)), gw + clave(t, (0, 60), (.9, 0), (1.4, -8)), kw, (clave(t, (0, 20), (1.2, -10)), -10 + 6 * onda(t, 2), 6 + 6 * onda(t, 4)), 38 * math.sin(6.283 * 3.6 * t))
        # la caja de herramientas viaja en la mano y queda en el piso
        if t < .42: h = B.en_mano(-1, .06, 0, .03).translation; cj.pon(Matrix.Translation(h) @ Matrix.Rotation(math.radians(20), 4, 'Z') @ Matrix.Translation((0, 0, -.318))); R['cj'] = None
        else:
            u2 = tramo(t, .42, .62); h = (-1.02, -.36, .26); cj.pon(MT(lerp(h, (cc[0] + .02, cc[1] + .14, 0), entra(u2) * .5 + u2 * .5), 20 + (crz - 20) * u2, ck))
        viento(t, .7); a = suave(tramo(t, .5, 2.9)); mueve_cam(cam, lerp((-.14, -3.42, .92), (-.20, -2.56, .94), a), lerp((-.02, .2, 1.13), (-.17, .2, 1.03), a), 32, lerp((0, .15, 1), (-.35, 0, 1), a)); return k
    return f, k, 3.0


# ── 8 · Un nuevo comienzo (6.1 s) ────────────────────────────────────────────
class Cohete:
    """Fuego artificial de papel que sube, florece y se deshace."""
    def __init__(s, t0, c, r, col, n=90, sem=0, vida_=2.3):
        s.t0, s.c, s.r, s.vida = t0, np.asarray(c, float), r, vida_; s.o = fuego((0, 0, 0), r, col, n, sem); s.n = n; g = np.random.default_rng(sem); phi = math.pi * (3 - math.sqrt(5)); z = 1 - 2 * (np.arange(n) + .5) / n; q = np.sqrt(1 - z * z); d = np.stack([q * np.cos(phi * np.arange(n)), q * np.sin(phi * np.arange(n)), z], 1) + g.normal(0, .05, (n, 3)); s.d = d * (r * g.uniform(.84, 1.08, n))[:, None]; a = np.empty(n * 36 * 4, F); s.at = s.o.data.color_attributes['col']; s.at.data.foreach_get('color', a); s.c0 = a.reshape(-1, 4); s.f = g.uniform(0, 6.28, n)
        s.e = cil((0, 0, -.5), (0, 0, .5), .55, luzm('#ffd9a0', 6), .1)
    def pon(s, t):
        x = t - s.t0; sube = .75; s.o.hide_render = not (0 <= x < s.vida); s.e.hide_render = not (-sube < x < 0)
        if -sube < x < 0: h = 1 - (x / -sube) ** 2; s.e.matrix_world = Matrix.Translation(s.c + np.array([0, 0, -s.c[2] * 1.05 * (1 - h) - 2])) @ Matrix.Diagonal((.8, .8, 9 * (1 - h) + 2, 1))
        if not 0 <= x < s.vida: return 0.
        T = np.linspace(0, 1, 9); a = 1 - math.exp(-4.2 * x); b = 1 - math.exp(-4.2 * max(0, x - .16 - .16 * x)); r = b * .9 + (a - b * .9) * T; g = -.16 * s.r * (r ** 2.4) - .10 * s.r * max(0, x - .5) ** 1.6; Q = s.c + s.d[:, None] * r[None, :, None]; Q[..., 2] += g[None]; m = max(0., 1 - x / s.vida); w = s.r * .0125 * np.sin(np.pi * T ** .6 * .94 + .08); w[-2:] = s.r * .0185, s.r * .004; w = w[None] * (m ** .55) * np.where(x > .9, .65 + .35 * np.sin(s.f[:, None] + x * 24), 1.); k = np.array([[math.cos(q * math.pi / 2), 0, math.sin(q * math.pi / 2)] for q in range(4)]); V = Q[:, :, None] + w[..., None, None] * k[None, None]; s.o.data.vertices.foreach_set('co', V.astype(F).ravel()); br = (1.25 if x < .1 else 1.) * (.35 + .65 * m); c = s.c0.copy(); c[:, :3] *= br * 1.1; s.at.data.foreach_set('color', c.ravel()); s.o.data.update(); return math.exp(-2.2 * x) * min(1, x / .05 + .3) * s.r / 30


ORO_, ROJ, NAR, CRE = ('#ffb52e', '#ff8a1c', '#ffd878'), ('#f0202a', '#ff5a2a', '#e01020'), ('#ff7a1c', '#ffb040'), ('#ffc860', '#ffe0a0')
def toma8(res):
    k = monta(5, res); B, pb, db, gb = act('beto'); L, pl, dl, gl = act('lucia'); An, pa, da, ga = act('ana'); Me, pm, dm, gm = act('meche'); cam = R['cam'][0]; st, E, QE = R['estrella'][0]
    for o in list(bpy.data.objects):
        if o.name.startswith('fuego'): bpy.data.objects.remove(o)
    ls = [l for l in luces('area') if l.location.y > 2]; le = sorted(ls, key=lambda l: l.location.x); dor, roj = le[0], le[-1]; luz_e = next(l for l in luces('punto') if l.data.energy < 7.5 and l.location.z > 1.3)
    co = [Cohete(-.9, (40, 345, 96), 22, ROJ, 90, 2), Cohete(.25, (-42, 330, 104), 32, ORO_, 120, 1), Cohete(.95, (58, 350, 98), 25, ROJ, 95, 12), Cohete(1.45, (4, 380, 134), 21, NAR, 85, 3), Cohete(1.95, (-94, 380, 72), 19, CRE, 70, 4), Cohete(2.35, (90, 390, 118), 20, ORO_, 75, 5), Cohete(2.85, (-34, 340, 116), 33, ROJ, 120, 6), Cohete(3.25, (46, 350, 112), 28, ORO_, 105, 7), Cohete(3.75, (-82, 370, 96), 22, NAR, 80, 8), Cohete(4.05, (4, 360, 138), 26, CRE, 95, 9), Cohete(4.45, (70, 350, 84), 26, ROJ, 95, 10), Cohete(4.75, (-44, 335, 108), 36, ORO_, 130, 11), Cohete(5.05, (20, 350, 122), 34, CRE, 120, 13), Cohete(5.35, (-90, 370, 70), 24, ROJ, 80, 14)]
    LP = Pista((0, {**pl, 'mano_i': (.24, -.34, 1.10), 'dedos_i': dict(d=(-.2, -.7, .7), n=(-.7, -.5, 0), curl=.35, pulgar=.5, abre=.2), 'mano_d': (-.22, -.24, .98), 'dedos_d': dict(curl=.5), 'cab': (30, -4, 0), 'cara': dict(risa=.8, abre=1., mira=(4, 4))}), (.55, {}), (1.25, {q: pl[q] for q in ('mano_i', 'dedos_i', 'cab', 'cara')}, 'resorte'), (1.7, {}), (2.2, {q: pl[q] for q in ('mano_d', 'codo_d', 'dedos_d')}))
    AP = Pista((0, {**pa}), (2.2, {}), (3.0, {'cab': (24, 2, 16), 'ladeo': 13}), (4.2, {}), (4.8, {'cab': (40, -12, 10), 'ladeo': 11})); BP = Pista((0, {**pb}), (2.4, {}), (3.0, {'cab': (4, -2, -9)}), (3.9, {}), (4.5, {'cab': (34, -14, -3)})); MP = Pista((0, {**pm}), (1.4, {}), (1.9, {'mano_d': (-.10, -.26, 1.12), 'mano_i': (.08, -.27, 1.08), 'cab': (40, -14, -4)}), (3.6, {'cab': (52, -8, 4)}))

    def f(t):
        q = vida(LP(t), t, 2, (2.1, 4.4)); s = suave(tramo(t, 1.3, 1.8)); q['mano_i'] = mas(q['mano_i'], (.045 * s * math.sin(6.283 * .62 * t), 0, .012 * s * math.sin(6.283 * 1.24 * t))); q['ladeo'] = 2.5 * s * math.sin(6.283 * .62 * t)
        if t > 2.0: q['mano_d'] = mas(q['mano_d'], (.03 * math.sin(6.283 * 1.5 * t) * tramo(t, 2, 2.4), 0, 0))
        L.pon(q, dl, gl); B.pon(vida(BP(t), t, 1, (1.1, 3.6, 5.2)), db, gb); An.pon(vida(AP(t), t, 4, (.8, 3.3)), da, ga); Me.pon(vida(MP(t), t, 6, (1.6, 4.9)), dm, gm)
        M0 = L.en_mano(1, .085, .0, .035); st.matrix_world = Matrix.Translation(M0.translation + Vector((-.012, -.01, .055))) @ Matrix.Rotation(math.radians(6 * math.sin(6.283 * .62 * t)), 4, 'Y') @ R4(QE); luz_e.location = M0.translation + Vector((-.10, -.42, .14))
        fl = [c.pon(t) for c in co]; od = sum(x for x, c in zip(fl, co) if c.c[0] < 0); ro = sum(x for x, c in zip(fl, co) if c.c[0] >= 0); dor.data.energy = 170 + 420 * min(od, 1.4); roj.data.energy = 80 + 330 * min(ro, 1.4)
        u = suave(tramo(t, 1.1, 6.6)); mueve_cam(cam, lerp((0, -3.42, 1.60), (0, -4.15, 3.18), u), lerp((0, .3, 1.90), (0, .3, 3.28), u), 34, (0, .3, 1.6)); return k
    return f, k, 6.3


# ── 9 · Felicitación (6.2 s) ─────────────────────────────────────────────────
def toma9(res):
    k = monta(6, res); W, dw, gw, kw, mw = R['perro']; cam, ca, ck = R['cam']; so = malla_de('luz#fff6dd')[0]; s0 = so.location.copy(); R['caja'] = []; N = {'memo': (1, 'd', 1.9, 0.), 'cliente': (2, 'i', 1.75, .3), 'lucia': (3, 'i', 2.3, .15)}; sl = luces('sol')[0]; e0 = sl.data.energy
    ci = Cielo([(-1, '#8a6a66'), (-.02, '#ff9a5c'), (.12, '#ffb07c'), (.32, '#f4aaa0'), (1, '#b99cc4')], [(-1, '#b08a68'), (-.02, '#ffc98a'), (.12, '#ffdca6'), (.32, '#ffeccb'), (1, '#ffe2b8')])

    def f(t):
        for j, (q, (A, p, d, g)) in enumerate(R['act'].items()):
            w = dict(p); z = 0
            if q in N:
                i, l, fr, t0 = N[q]; s = -1 if l == 'd' else 1; a = suave(tramo(t, .25 + t0, .75 + t0)); o = math.sin(6.283 * fr * (t + t0)); alto = p['mano_' + l]; baja = (s * .25, -.10, .78 if q != 'lucia' else .98); on = mas(alto, (.055 * o, 0, -.02 * abs(o))); w['mano_' + l] = lerp(baja, on, a); D = p['dedos_' + l]; w['dedos_' + l] = dict(d=lerp((s * .1, -.1, -1), (s * .12 + .38 * o, 0, 1), a), n=lerp((-s, 0, 0), (0, -1, 0), a), curl=.06 + .3 * (1 - a), abre=.7 * a + .1); w['codo_' + l] = p.get('codo_' + l, (s, .1, -.5)); w['ladeo'] = p.get('ladeo', 0) + 1.2 * o * a
                if q == 'lucia': z = max(0, math.sin(6.283 * 1.15 * t)) * .045 * suave(tramo(t, .8, 1.2)) * (1 - tramo(t, 4.6, 5.2)); w['pie_i'], w['pie_d'] = (.105, 0, .095), (-.105, 0, .095); w['punta_i'], w['punta_d'] = (8, 40 * min(1, z / .03)), (-8, 40 * min(1, z / .03))
            else:
                a = p.get('cab', (0, 0, 0)); w['cab'] = (a[0] + 5 * onda(t, j * 2, .16), a[1] + 2.5 * onda(t, j * 3, .3), a[2] + 3 * onda(t, j, .2))
            if q == 'meche': a = suave(tramo(t, 1.5, 2.0)); o = math.sin(6.283 * 2.0 * t); w['mano_d'] = lerp(p['mano_d'], (-.27 + .03 * o, -.24, 1.20), a); w['dedos_d'] = dict(d=lerp((1, -.2, .3), (-.1 + .3 * o, -.1, 1), a), n=lerp((0, .6, -.6), (0, -1, 0), a), curl=.35 - .25 * a, abre=.25 + .3 * a)
            pa = [x + .37 * j for x in (.3 + .2 * (j % 3), 2.4 + .23 * (j % 4), 4.6 - .3 * (j % 2))]; A.pon(vida(w, t, j * 1.3, pa), mas(d, (0, 0, z)), g)
        W.pon(dw, gw, kw, (4 + 14 * onda(t, 3, .25), -4 + 4 * onda(t, 5), 8 + 10 * onda(t, 1, .3)), 30 * math.sin(6.283 * 3 * t)); u = sale(tramo(t, 0, 3.2)); so.location = s0 + Vector((0, 0, -30 * (1 - u) + 3 * tramo(t, 2, 6))); sl.data.energy = e0 * (.45 + .55 * u); c_ = suave(tramo(t, 0, 2.8)); ci.pon(0, 1, c_, .72 + .28 * c_, 1.5 + 1.1 * c_)
        viento(t, .9); s = t / 6.2; mueve_cam(cam, lerp((0, -5.32, 1.45), (0, -5.14, 1.45), s), (0, .4, 2.27), 34, (0, .3, 1)); return dict(exp=-.10 + .10 * u)
    return f, k, 6.3


P.TOMAS.update({2: toma2, 3: toma3, 4: toma4, 5: toma5, 6: toma6, 7: toma7, 8: toma8, 9: toma9})
