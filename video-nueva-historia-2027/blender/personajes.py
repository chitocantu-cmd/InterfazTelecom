"""Reparto de «Una nueva historia». Cada personaje se define una sola vez aquí: así es idéntico en todas las escenas."""
import os, math, numpy as np, bpy
from mathutils import Matrix, Vector
from figura import *

AQUI = os.path.dirname(os.path.abspath(__file__)); LOGO = os.path.join(AQUI, '..', 'marca', 'interfaz-logo.png')
ROJO, CREMA, NARANJA, NOCHE, ORO = '#d10a14', '#f1e0c2', '#ee8434', '#1d2d52', '#e2a93b'

PERS = {
    # hs: tamaño de cabeza · esc: estatura · hom: hombros · pz: panza
    'beto': dict(esc=1, hs=.182, hom=1.06, pz=.55, piel='#d3a07a', pelo='#33241c', cana=1, ojo='#6b3f1f', peinado='corto', bigote=1, ceja=1.25, nariz=1.22, oreja=1.2, sombra=.5,
                 ropa='uniforme', gorra=NOCHE, mandibula=1.05),
    'lucia': dict(esc=.63, hs=.262, hom=.78, pz=.35, piel='#e0ae88', pelo='#3b2418', ojo='#6a3b1c', peinado='coletas', ceja=.7, nariz=.72, oreja=.95, ropa='pijama', mandibula=.94, ojos=1.16, pest=1),
    'ana': dict(esc=.95, hs=.182, hom=.88, pz=.25, piel='#deaa82', pelo='#4a2a1a', ojo='#5e381c', peinado='largo', ceja=.75, nariz=.82, oreja=.9, ropa='sueter', mandibula=.94, ojos=1.08, pest=1.2, labio='#b5483f', arete=1),
    'meche': dict(esc=.86, hs=.196, hom=.86, pz=.6, piel='#cf9d7a', pelo='#d9d3ca', ojo='#54331d', peinado='chongo', ceja=.7, nariz=1.0, oreja=1.05, ropa='rebozo', mandibula=1.0, ojos=.95, pest=.6, labio='#a8534a', lentes='#7a2f22', arete=1),
    'karla': dict(esc=.97, hs=.18, hom=.9, pz=.2, piel='#c48c66', pelo='#1f1613', ojo='#4a2c18', peinado='bob', ceja=.85, nariz=.86, oreja=.9, ropa='uniforme', mandibula=.95, ojos=1.06, pest=1, labio='#a1483f', arete=1),
    'memo': dict(esc=1.07, hs=.18, hom=1.2, pz=.9, piel='#bd8560', pelo='#231813', ojo='#4d2f1a', peinado='corto', barba=1, ceja=1.35, nariz=1.1, oreja=1.05, ropa='uniforme', casco=CREMA, mandibula=1.12),
    'cliente': dict(esc=1.02, hs=.178, hom=1.02, pz=.35, piel='#e4b795', pelo='#5a3b27', ojo='#5a3d22', peinado='raya', ceja=1.0, nariz=1.05, oreja=1.05, ropa='saco', mandibula=1.02, lentes='#2a2320', sombra=.25),
}


def L3(h): return np.array(hx(h)[:3], F)


INCL = .15   # caída del párpado hacia fuera: mirada amable


# ── cabeza (unidad: radio del cráneo ≈ 1; mira hacia −Y) ─────────────────────
def cabeza(p, e, M, res=.03):
    """e: abre (0–1 párpado), mira (grados lateral, vertical), boca 'abierta'|'cerrada', risa 0–1, ceja (−1–1), ladeo de ceja."""
    out = []; hs = p['hs']; S = M @ Matrix.Scale(hs, 4); piel = L3(p['piel']); mj = p.get('mandibula', 1); eo = .262 * p.get('ojos', 1); risa = e.get('risa', .6); nz = p.get('nariz', 1)
    ojo = [v(s * .37, -.70, .10) for s in (-1, 1)]; abre = e.get('abre', .92); lat, ver = e.get('mira', (0, 0)); sup = math.radians(-22 + 66 * abre + ver * .55); inf = math.radians(34 - 12 * risa + min(ver, 0) * .3)
    chico = p['esc'] < .8; cerrado = abre < .3; feliz = cerrado and risa > .7   # cerrado de gusto: pestañas en arco (∩); parpadeo: arco suave (∪)

    def bruto(P):
        d = elip(P, (0, .06, .16), (.93, 1.0, .98))
        d = smin(d, elip(P, (0, -.14, -.40), (.80 * mj, .78, .64 * (.93 if chico else 1))), .38)
        for s in (-1, 1): d = smin(d, esf(P, (s * .47, -.52, -.26 + .07 * risa), .30 + .03 * risa), .26)
        d = smin(d, esf(P, (0, -.60, -.86 if not chico else -.80), .17 * mj), .30)
        d = smin(d, caps(P, (-.42, -.74, .44), (.42, -.74, .44), .12), .30)
        return d

    def cara_y(x, z, off=0.):
        P = np.array([[x, -1.7, z]], F)
        for _ in range(40):
            d = bruto(P)[0] - off
            if d < .001: break
            P[0, 1] += d * .8
        return P[0, 1]
    w, zc = (.40, -.50) if e.get('boca', 'abierta') == 'abierta' else (.33, -.50); w *= (.82 if chico else 1) * (.75 + .35 * risa); hb = (.12 + .15 * risa) * (1.1 if chico else 1)

    def reg(P, m=0.):
        u = P[:, 0] / w; b = zc + .15 * risa * u * u; alto = hb * np.maximum(1 - u * u, -.6); return np.maximum(P[:, 2] - b - .012, b - alto - P[:, 2]) * .82 + m
    abierta = e.get('boca', 'abierta') == 'abierta'
    xs = np.linspace(-1, 1, 11) * w; labio = lambda k, m: [v(x, cara_y(x, z) + m, z) for x in xs for z in [zc + .15 * risa * (x / w) ** 2 - k * hb * (1 - (x / w) ** 2)]]
    li, ls = labio(1.0 if abierta else .0, .02), labio(-.05, .02)
    NAR = v(0, cara_y(0, -.17) - .05, -.17)
    parp = [(uni((s * INCL * min(1, max(0, abre) * 1.6), math.sin(sup), math.cos(sup))), uni((0, math.sin(inf), -math.cos(inf)))) for s in (-1, 1)]

    def f(P):
        d = bruto(P)
        d = smin(d, caps(P, (0, -.86, .16), NAR, .07 * nz, .13 * nz), .18); d = smin(d, elip(P, NAR + v(0, -.02, 0), (.185 * nz, .17 * nz, .15 * nz)), .08)
        for s in (-1, 1):
            d = smin(d, esf(P, NAR + v(s * .15 * nz, .05, -.03), .10 * nz), .06)
            d = resta(d, esf(P, NAR + v(s * .075 * nz, -.03, -.145 * nz), .042 * nz), .03)
            o = elip(P, (s * .97, .10, -.06), np.array([.11, .22, .29]) * p.get('oreja', 1), rot(-s * 28, 0, s * 8)); o = resta(o, elip(P, (s * 1.05, .02, -.04), np.array([.09, .13, .18]) * p.get('oreja', 1), rot(-s * 28)), .05); d = smin(d, o, .06)
        for c, (nu, nd) in zip(ojo, parp):
            q = P - c; r = np.sqrt((q * q).sum(1)); d = resta(d, r - eo * 1.03, .05)
            cas = np.maximum(r - eo * 1.15, eo * .99 - r); lid = cas if cerrado else np.minimum(smax(cas, -(q @ nu), .02), smax(cas, -(q @ nd), .02)); d = smin(d, lid, .05)
        if abierta:
            d = smin(d, tubo(P, li, [.02] + [.05] * 9 + [.02]), .07); d = smin(d, tubo(P, ls, [.015] + [.035] * 9 + [.015]), .06)
            d = resta(d, np.maximum(reg(P), P[:, 1] + .30), .03)
        else:
            d = smin(d, tubo(P, [q + v(0, .035, -.075) for q in li[2:-2]], [.02] + [.055] * 5 + [.02]), .10); d = resta(d, tubo(P, [q + v(0, -.028, 0) for q in li], [.010, .022] + [.028] * 7 + [.022, .010]), .012)
        for s in (-1, 1): d = resta(d, caps(P, (s * (w + .05), cara_y(s * (w + .05), zc + .16 * risa) - .0, zc + .19 * risa), (s * (w + .075), cara_y(s * (w + .075), zc + .06 * risa), zc + .08 * risa), .010), .10)
        if p is PERS['meche']:
            for s in (-1, 1):
                for k in (0, 1): d = resta(d, caps(P, (s * (.66 + .03 * k), cara_y(s * .67, .08 - .09 * k) + .01, .08 - .09 * k), (s * (.78 + .02 * k), cara_y(s * .79, .12 - .13 * k) + .01, .12 - .13 * k), .008), .03)
            d = resta(d, caps(P, (-.3, cara_y(-.3, .66), .66), (.3, cara_y(.3, .66), .66), .006), .04)
        return d

    def color(P):
        c = np.repeat(piel[None], len(P), 0); rub = piel * np.array([1.12, .62, .55], F)
        g = lambda q, s: np.exp(-((P - np.asarray(q, F)) ** 2).sum(1) / (s * s))[:, None]
        for s in (-1, 1): c = mix(c, rub, g((s * .52, -.76, -.24), .26) * .75); c = mix(c, rub, g((s * 1.0, .05, -.05), .3) * .6)
        c = mix(c, rub, g(NAR + v(0, -.1, 0), .2) * .6)
        if p.get('sombra') or p.get('barba'):
            s = paso(-.20, -.42, P[:, 2]) * paso(.35, -.1, P[:, 1]) * (1 - np.exp(-((P[:, 0] / .3) ** 2 + ((P[:, 2] + .47) / .16) ** 2))); c = mix(c, piel * np.array([.66, .66, .72], F), (s * p.get('sombra', .5) * .6)[:, None])
        if abierta:
            m = paso(.045, .0, np.abs(reg(P)) - .02) * (P[:, 1] < -.3) * paso(1.04, .94, np.abs(P[:, 0]) / w); lc = L3(p['labio']) if p.get('labio') else rub * .82; c = mix(c, lc, (m * (.85 if p.get('labio') else .5))[:, None])
            dentro = (reg(P) < .012) & (bruto(P) < -.035) & (P[:, 1] > -1.2); c[dentro] = L3('#4a0f10')
        else: c = mix(c, piel * np.array([.42, .24, .22], F), (paso(.050, .032, tubo(P, [q + v(0, -.02, 0) for q in li], [.0] * 11)) * .9)[:, None])
        if not abierta and p.get('labio'): c = mix(c, L3(p['labio']), (paso(.085, .04, tubo(P, [q + v(0, 0, -.035) for q in li[1:-1]], [.0] * 9)) * .45)[:, None])
        return c
    out.append(malla('cabeza', f, (-1.35, -1.55, -1.25), (1.35, 1.25, 1.35), res, mat('piel', attr=True, rug=.52, sss=.22, grano=.12, esc=60), color, S))
    if abierta:
        R0 = lambda P: reg(P, .012)
        out.append(malla('dientes', lambda P: smax(smax(R0(P), zc + .15 * risa * (P[:, 0] / w) ** 2 - .125 - P[:, 2], .03), np.maximum(bruto(P) + .05, -(bruto(P) + .15)), .02), (-.55, -1.2, -1), (.55, -.3, -.2), res * .55, mat('diente', hx('#f6efe2'), .25, coat=.4), None, S))
        out.append(malla('lengua', lambda P: np.maximum(elip(P, (0, -.56, zc - hb * 1.02), (.24, .30, .12)), R0(P)), (-.5, -1.1, -1.2), (.5, -.1, -.3), res * .8, mat('lengua', hx('#b8463f'), .4), None, S))
    for c, (nu, nd) in zip(ojo, parp):
        g = rot(lat, -ver) @ v(0, -1, 0); x = uni(np.cross(g, v(0, 0, 1))); y = np.cross(g, x)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32); o = bpy.context.object; o.name = 'ojo'; bpy.ops.object.shade_smooth(); o.data.materials.append(mat_ojo('ojo' + p['ojo'], hx(p['ojo']))); o.matrix_world = S @ base(c, x, y, g, eo); out.append(o)
        # brillo de vida, siempre arriba a la izquierda de la mirada
        if abre > .3:
            b = c + uni(g * 1.0 + v(.20, 0, .30)) * eo * 1.0; bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12); o = bpy.context.object; o.data.materials.append(mat('brillo', emis=(1, 1, 1, 1), fuerza=2.2)); n = uni(b - c); x2 = uni(np.cross(n, v(0, 0, 1)))
            o.matrix_world = S @ base(b, x2 * .15, np.cross(n, x2) * .17, n * .03, eo); out.append(o)
        # pestañas: línea oscura sobre el filo del párpado
        fr = uni(np.cross(v(1, 0, 0), nu)); fr = fr if fr[1] < 0 else -fr; la = uni(np.cross(nu, fr)); pe = p.get('pest', 0); T = np.linspace(-1.12, 1.12, 13); R = eo * 1.15
        pts = [c + (la * math.sin(t) + fr * math.cos(t)) * R + nu * .004 for t in T]; rr = [.009 + (.012 + .010 * pe) * math.cos(t * 1.25) ** 1 for t in T]
        if cerrado:
            T = np.linspace(-.98, .98, 13); el = [(.16 - .50 * (t / .98) ** 2) if feliz else (-.36 + .24 * (t / .98) ** 2) for t in T]; pts = [c + v(math.sin(t) * math.cos(h), -math.cos(t) * math.cos(h), math.sin(h)) * R for t, h in zip(T, el)]; rr = [.010 + .019 * math.cos(t * 1.35) for t in T]
        if pe:
            for ext in ((0, 1) if pts[0][0] * c[0] > 0 and abs(pts[0][0]) > abs(pts[-1][0]) else (1, 0),):
                k = 0 if ext[0] == 0 else -1; q = pts[k] + v(np.sign(c[0]) * .10 * pe, .02, .05 * pe); pts, rr = ([q] + pts, [.006] + rr) if k == 0 else (pts + [q], rr + [.006])
        out.append(malla('pest', lambda P: tubo(P, pts, rr, .01), c - .5, c + .5, res * .6, mat('pestana', hx('#1c100b'), .5), None, S))
    pelo = L3(p['pelo']); cana = L3('#b9b2a8'); mp = mat('pelo', attr=True, rug=.58, sheen=.12, grano=.10, esc=22)
    for s in (-1, 1):
        # arco amable: el extremo interior queda alto y la cola baja; 'pena' sube el interior (ternura)
        cj = e.get('ceja', .3); tr = e.get('pena', .3); g = p['ceja']; pts, rr = [], []
        for t in np.linspace(0, 1, 9):
            x = .13 + .50 * t; z = .47 + .075 * math.sin(math.pi * (t * .9 + .05)) - .10 * t ** 2.2 + .07 * tr * (1 - t) ** 1.5 + .07 * cj - (.035 if p.get('gorra') or p.get('casco') else 0)
            pts.append(v(s * x, cara_y(s * x, z) - .012, z)); rr.append(g * (.034 + .020 * math.sin(math.pi * min(1, t * .8 + .22)) - .020 * t ** 3))
        out.append(malla('ceja', lambda P: tubo(P, pts, rr, .02), (min(q[0] for q in pts) - .12, -1.5, .2), (max(q[0] for q in pts) + .12, -.3, .95), res * .6, mp, lambda P: np.repeat((mix(pelo, cana, .15 * p.get('cana', 0)) if p['pelo'] != '#d9d3ca' else pelo * .8)[None], len(P), 0), S))
    out += cabello(p, S, bruto, cara_y, res, mp, pelo, cana, zc)
    return out


def cabello(p, S, bruto, cara_y, res, mp, pelo, cana, zc):
    out = []; t = p['peinado']; lo, hi = (-1.75, -1.6, -2.6), (1.75, 1.75, 1.75); gorro = p.get('gorra') or p.get('casco')
    craneo = lambda P: elip(P, (0, .10, .17), (.95, 1.0, .99))

    def col(P):
        n = .5 + .5 * np.sin(np.arctan2(P[:, 0], P[:, 1] + .1) * 23 + P[:, 2] * 5); c = pelo * (0.82 + .42 * n[:, None])
        if p.get('cana'): c = mix(c, cana, (paso(.55, .02, P[:, 2]) * paso(-.75, -.2, P[:, 1]) * .75)[:, None])
        return c.astype(F)
    gajo = lambda P, fr, a: a * paso(1.3, .7, P[:, 2]) * np.sin(np.arctan2(P[:, 0], P[:, 1] + .15) * fr + P[:, 2] * 2)
    # línea del pelo: altura mínima según qué tan al frente está el punto
    linea = {'corto': ([-1.1, -.55, -.32, -.18, -.05, .15, .5, 1.1], [.82, .62, .42, -.22, -.24, .10, -.42, -.55]),
             'raya': ([-1.1, -.6, -.34, -.18, -.05, .15, .5, 1.1], [.78, .64, .44, -.10, -.12, .12, -.42, -.55]),
             'coletas': ([-1.1, -.6, -.35, -.1, .15, .5, 1.1], [.74, .60, .32, .02, .10, -.35, -.55]),
             'largo': ([-1.1, -.6, -.4, -.15, .2, 1.1], [.76, .58, .22, -.35, -.55, -.55]),
             'bob': ([-1.1, -.6, -.45, -.2, .2, 1.1], [.72, .54, .16, -.60, -.72, -.80]),
             'chongo': ([-1.1, -.6, -.35, -.1, .15, .5, 1.1], [.80, .64, .36, .06, .14, -.35, -.5])}[t]
    gros = {'corto': .085, 'raya': .13, 'coletas': .10, 'largo': .15, 'bob': .17, 'chongo': .10}[t]; techo = .62 if gorro else 9

    def f(P):
        base_ = craneo(P)
        if t in ('largo', 'bob'):   # cae recto a los lados del cráneo
            q = P.copy(); q[:, 2] = np.maximum(q[:, 2], .02); base_ = elip(q, (0, .10, .17), (.95, 1.0, .99))
        d = base_ - gros - gajo(P, 26, .016); d = np.maximum(d, -(base_ + .03)); z = np.interp(P[:, 1] + .05 * np.abs(P[:, 0]), linea[0], linea[1]).astype(F); d = smax(d, (z - P[:, 2]) * .7, .05)
        if gorro: d = np.maximum(d, P[:, 2] - techo)
        if t == 'raya':
            for k in range(4): d = smin(d, tubo(P, [v(.42, -.74 + .16 * k, .98), v(.0, -1.0 + .2 * k, 1.13), v(-.52, -.86 + .2 * k, .86), v(-.84, -.42 + .2 * k, .52)], [.06, .15, .14, .05], .05), .07)
        if t == 'coletas':
            for k in range(-2, 3): x = k * .17; d = smin(d, tubo(P, [v(x * .5, -.52, .97), v(x * 1.1, cara_y(x, .88) - .07, .88), v(x * 1.5, cara_y(x * 1.4, .68) - .05, .68 + .02 * abs(k))], [.08, .10, .03], .05), .045)
            for s in (-1, 1):
                for k in range(5):
                    a = k * 1.256; o = v(s * .06 * math.cos(a), .10 * math.sin(a), 0); d = smin(d, tubo(P, [v(s * 1.06, .22, .30) + o * .5, v(s * 1.36, .18, .12) + o * 1.5, v(s * 1.42, .12, -.30) + o * 1.5, v(s * 1.30, .06, -.68) + o * .3], [.09, .17, .16, .03], .06), .05)
        if t == 'largo':
            for s in (-1, 1):
                for k in range(6):
                    y = -.42 + .24 * k; d = smin(d, tubo(P, [v(s * (.86 + .05 * min(k, 3)), y * .8, .1), v(s * (1.0 - .02 * k), y * .85, -.55), v(s * (.92 - .10 * k), y * .8 + .06, -1.05), v(s * (.86 - .13 * k), y * .7 + .04, -1.42 - .04 * k)], [.13, .18, .19, .06], .08), .09)
                d = smin(d, tubo(P, [v(s * .06, -.56, .97), v(s * .54, cara_y(s * .52, .80) - .06, .82), v(s * .86, -.50, .28), v(s * .95, -.36, -.3)], [.07, .13, .11, .06], .06), .07)
        if t == 'bob':
            for k in range(6): d = smin(d, tubo(P, [v(.36, -.50, .97), v(.27 - .17 * k, cara_y(.2 - .16 * k, .88) - .07, .90), v(.14 - .21 * k, cara_y(max(.12 - .19 * k, -.8), .66) - .05, .68 - .03 * k)], [.12, .10, .03], .05), .045)
        if t == 'chongo':
            q = (P - v(0, .74, 1.00)) @ rot(0, -48, 0); an = np.arctan2(q[:, 0], q[:, 1]); d = smin(d, elip(q, (0, 0, 0), (.40, .40, .30)) - .016 * np.sin(an * 2 + np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) * 30), .05)
            for s in (-1, 1): d = smin(d, tubo(P, [v(0, -.55, .97), v(s * .45, -.62, .86), v(s * .84, -.28, .46), v(s * .86, .25, .30)], [.07, .13, .11, .06], .05), .06)
        return d
    out.append(malla('pelo', f, lo, hi, res * 1.15, mp, col, S))
    if t == 'coletas':
        for s in (-1, 1): out.append(malla('liga', lambda P: toro(P, (s * 1.13, .21, .27), .13, .055, (s * .8, 0, -.45)), (s * 1.13 - .3, -.1, 0), (s * 1.13 + .3, .5, .55), res * .8, mat('liga', hx(ROJO), .5), None, S))
    ny = cara_y(0, -.17)
    if p.get('bigote'):
        zb = zc + .115
        def b(P):
            d = None
            for s in (-1, 1):
                for k in (0, 1):
                    q = tubo(P, [v(s * .03, cara_y(0, zb) - .07, zb + .06 - .05 * k), v(s * .22, cara_y(.22, zb) - .075, zb + .04 - .06 * k), v(s * .43, cara_y(.43, zb - .06) - .035, zb - .09 - .05 * k)], [.075, .085, .018], .05); d = q if d is None else smin(d, q, .03)
            return d + .011 * np.sin(P[:, 0] * 42 + np.sign(P[:, 0]) * P[:, 2] * 26)
        out.append(malla('bigote', b, (-.65, -1.4, zb - .35), (.65, -.4, zb + .25), res * .55, mp, lambda P: np.repeat(mix(pelo, cana, .10)[None], len(P), 0) * (.85 + .3 * (.5 + .5 * np.sin(P[:, 0] * 42 + np.sign(P[:, 0]) * P[:, 2] * 26)))[:, None], S))
    if p.get('barba'):
        def bb(P):
            d = bruto(P) - .075 - .014 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 34 + P[:, 2] * 6); d = np.maximum(d, -(bruto(P) + .03)); lim = np.interp(np.abs(P[:, 0]), [0, .34, .5, .75, .95], [-.33, -.35, -.40, -.18, .22]); d = smax(d, (P[:, 2] - lim) * .7, .05); d = smax(d, P[:, 1] - .02, .06)
            u = P[:, 0] / .40; return resta(d, np.sqrt((u * .40) ** 2 + ((P[:, 2] - zc + .10) * 1.35) ** 2) - .335, .05)
        out.append(malla('barba', bb, (-1.2, -1.4, -1.35), (1.2, .3, .4), res, mp, col, S))
        out.append(malla('bigote', lambda P: np.minimum(*[tubo(P, [v(s * .02, cara_y(0, zc + .13) - .045, zc + .14), v(s * .22, cara_y(.22, zc + .1) - .045, zc + .12), v(s * .40, cara_y(.4, zc) - .03, zc - .0)], [.05, .06, .05], .03) for s in (-1, 1)]) + .008 * np.sin(P[:, 0] * 50), (-.6, -1.3, -.8), (.6, -.4, -.2), res * .7, mp, col, S))
    if p.get('gorra'):
        gc = lambda P: elip(P, (0, .10, .20), (1.03, 1.09, 1.07)); lim = lambda P: (.46 - .16 * P[:, 1] - P[:, 2])
        def g(P):
            d = gc(P) - .055 + .012 * np.exp(-(np.minimum(np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1] - .1) * 3)), 1) * 14) ** 2); d = np.maximum(d, -(gc(P) + .0)); return smin(smax(d, lim(P) * .9, .04), esf(P, (0, .10, 1.33), .06), .02)
        def vis(P):
            z0 = .60 - .30 * (P[:, 0]) ** 2 - .17 * (-P[:, 1] - 1.0); d = np.maximum(np.abs(P[:, 2] - z0) - .022, np.sqrt((P[:, 0] / .92) ** 2 + ((P[:, 1] + .88) / .82) ** 2) * .85 - .85); return smax(d, P[:, 1] + .80, .03) - .012
        mg = mat('gorra', hx(p['gorra']), .85, sheen=.3, grano=.5, esc=130, var=.08)
        out.append(malla('gorra', g, (-1.4, -1.4, .0), (1.4, 1.5, 1.6), res, mg, None, S)); out.append(malla('visera', vis, (-1.2, -2.0, .1), (1.2, -.5, .95), res * .8, mg, None, S))
    if p.get('casco'):
        gc = lambda P: elip(P, (0, .08, .24), (1.10, 1.18, 1.10)); lim = lambda P: (.44 - .08 * P[:, 1] - P[:, 2])
        def g(P):
            d = gc(P) - .06; k = np.abs(P[:, 0]); d = smin(d, np.maximum(gc(P) - .11, k - .13), .06); d = np.maximum(d, -(gc(P) - .01)); d = smax(d, lim(P), .03)
            z0 = .46 - .08 * P[:, 1]; r = np.sqrt((P[:, 0] / 1.22) ** 2 + ((P[:, 1] - .0) / np.where(P[:, 1] < 0, 1.52, 1.34)) ** 2); a = np.maximum(np.maximum(np.abs(P[:, 2] - z0) - .022, (r - 1) * 1.1), -(gc(P) - .02)) - .012; return smin(d, a, .05)
        out.append(malla('casco', g, (-1.5, -1.8, .1), (1.5, 1.6, 1.7), res, mat('casco', hx(p['casco']), .35, coat=.5), None, S))
    if p.get('lentes'):
        R = .32; yy = [min(cara_y(s * .39, .10), cara_y(s * .30, -.20)) - .10 for s in (-1, 1)]
        def g(P):
            d = None
            for s, y in zip((-1, 1), yy):
                q = toro(P * v(1, 1, 1.04), (s * .40, y, .11), R, .028, (0, 1, 0)); q = np.minimum(q, caps(P, (s * .73, y, .14), (s * 1.03, .08, .10), .024)); d = q if d is None else np.minimum(d, q)
            return smin(d, tubo(P, [v(-.09, yy[0], .13), v(0, yy[0] - .03, .17), v(.09, yy[0], .13)], [.024] * 3), .02)
        out.append(malla('lentes', g, (-1.2, -1.5, -.4), (1.2, .25, .6), res * .6, mat('armazon' + p['lentes'], hx(p['lentes']), .25, coat=.6), None, S))
    if p.get('arete'):
        for s in (-1, 1): out.append(malla('arete', lambda P: esf(P, (s * 1.0, .06, -.38), .055), (s * 1.0 - .12, -.1, -.5), (s * 1.0 + .12, .2, -.26), res * .6, mat('oro', hx(ORO), .25, metal=1), None, S))
    return out


# ── manos ────────────────────────────────────────────────────────────────────
def mano(o, d, n, lado, curl=.35, pulgar=.4, abre=.25, k=1.0):
    """Volumen de una mano. d: hacia los dedos; n: hacia donde mira la palma; lado: +1 si el pulgar queda en d×n."""
    d = uni(d); n = np.asarray(n, F); n = uni(n - (n @ d) * d); s = np.cross(d, n) * lado; k = k * 1.12
    E = np.stack([d, s, n], 1); o = np.asarray(o, F); ps = []
    cs = curl if hasattr(curl, '__len__') else (curl,) * 4
    for i, c in enumerate(cs):
        a = o + (d * .088 + s * (.0315 - .021 * i)) * k; g = uni(d + s * abre * (.36 - .24 * i)); L = (.034, .037, .034, .028)[i]; ang = 0; q = [a]
        for m, (l, r) in enumerate(((L, 1.0), (L * .78, 1.15), (L * .62, .8))): ang += c * 1.45 * r; q.append(q[-1] + (g * math.cos(ang) + n * math.sin(ang)) * l * k)
        ps.append((q, [.0125 * k, .0118 * k, .0108 * k, .0090 * k]))
    t0 = o + (d * .026 + s * .030) * k; t = uni(s * (1 - pulgar * .55) + d * .75 + n * (.25 + pulgar * .9)); t1 = t0 + t * .038 * k; t2 = t1 + uni(t + d * .35 + n * pulgar * .4) * .032 * k
    def f(P):
        x = elip(P, o + d * .050 * k, np.array([.056, .046, .023]) * k, E); x = smin(x, caps(P, o - d * .02 * k, o + d * .03 * k, .024 * k, .03 * k), .03)
        for q, r in ps: x = smin(x, tubo(P, q, r, .004), .010 * k)
        return smin(x, tubo(P, [t0, t1, t2], [.019 * k, .0145 * k, .0105 * k], .006), .016 * k)
    return f, o + d * .06 * k


# ── cuerpo ───────────────────────────────────────────────────────────────────
def lunares(m, c, esc, r):
    if 'lun' in m: return
    m['lun'] = 1; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; de = b.inputs['Base Color'].links[0].from_socket; t = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = esc; vo.inputs['Randomness'].default_value = .35; L.new(t.outputs['Object'], vo.inputs['Vector'])
    k = N.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value = r; k.inputs['From Max'].default_value = r + .03; k.inputs['To Min'].default_value = 1; k.inputs['To Max'].default_value = 0; L.new(vo.outputs['Distance'], k.inputs['Value']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(k.outputs['Result'], x.inputs[0]); L.new(de, x.inputs[6]); x.inputs[7].default_value = hx(c); L.new(x.outputs[2], b.inputs['Base Color'])


def persona(quien, pose, donde=(0, 0, 0), giro=0, res=1.0, **cambios):
    """pose en coordenadas del personaje (mira a −Y, +X es su izquierda), en medidas de adulto; giro en grados."""
    p = PERS[quien]; p = p if not cambios else {**p, **cambios}; esc = p['esc']; g = pose.get; H = .0052 * res; out = []
    M = Matrix.Translation(donde) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(esc, 4)
    pel = v(*g('pelvis', (0, 0, .80))); Rp = rot(g('giro_cadera', 0)); Rt = rot(g('giro_torso', 0), g('inclina', 0), g('ladeo', 0)); X, Y, U = Rt[:, 0], Rt[:, 1], Rt[:, 2]; hom = p['hom']; pz = p['pz']
    cue = pel + U * .455; hd = Rt @ v(0, -.02, 0); loc = lambda P: (P - pel) @ Rt
    al, ap, ar = g('cab', (0, 0, 0)); Rh = rot(al, ap, ar); hs = p['hs']; cz = cue + hd + Rh[:, 2] * hs * 1.03 + U * .035 + Rh[:, 1] * hs * -.10
    Mh = M @ base(cz, Rh[:, 0], Rh[:, 1], Rh[:, 2]); PP = dict(p); out += cabeza(p if not cambios else p, pose.get('cara', {}), Mh, .030 * res)
    lb, la = .245, .235; hombro, codo, mun = {}, {}, {}
    for s, n in ((1, 'i'), (-1, 'd')):
        hombro[s] = pel + U * .375 + X * s * .178 * hom + U * g('alza_' + n, 0); t = v(*g('mano_' + n, (s * .27, -.05, .72))); codo[s], mun[s] = ik(hombro[s], t, lb, la, g('codo_' + n, (s * .5, .8, -.4)))
    lm, lp = .37, .37; cad, rod, tob = {}, {}, {}
    for s, n in ((1, 'i'), (-1, 'd')):
        cad[s] = pel + Rp @ v(s * .088, 0, -.03); rod[s], tob[s] = ik(cad[s], v(*g('pie_' + n, (s * .105, 0, .095))), lm, lp, g('rodilla_' + n, (s * .15, -1, 0)))
    ropa = p['ropa']

    def torso(P, o=0.):
        q = loc(P); d = elip(q, (0, 0, .0), (.158 * hom + .012 * pz, .118 + .02 * pz, .13)); d = smin(d, elip(q, (0, -.035 * pz, .135), (.142 * hom + .028 * pz, .108 + .062 * pz, .155)), .10)
        d = smin(d, elip(q, (0, .005, .295), (.172 * hom, .118 + .01 * pz, .145)), .09); return smin(d, caps(q, (-.142 * hom, .008, .375), (.142 * hom, .008, .375), .066), .07) - o

    def brazo(P, s, r0, r1, r2, plie=.0045):
        a, h = caps(P, hombro[s], codo[s], r0, r1, True); b, h2 = caps(P, codo[s], mun[s], r1, r2, True)
        if plie: a = a + plie * np.sin(h * 26 + P[:, 0] * 30) * paso(.35, 1, h); b = b + plie * np.sin(h2 * 30 + P[:, 2] * 25) * (paso(.5, 0, h2) + .5 * paso(.7, 1, h2))
        return smin(a, b, .025)

    def pierna(P, s, r0, r1, r2, plie=.005):
        a, h = caps(P, cad[s], rod[s], r0, r1, True); b, h2 = caps(P, rod[s], tob[s], r1, r2, True)
        if plie: a = a + plie * np.sin(h * 24 + P[:, 0] * 22) * (paso(.6, 1, h) + .4 * paso(.3, 0, h)); b = b + plie * np.sin(h2 * 34 + P[:, 1] * 20) * (paso(.3, 0, h2) + paso(.65, 1, h2))
        return smin(a, b, .03)
    todo = np.stack([pel, cue] + [d[s] for d in (hombro, codo, mun, rod, tob) for s in (1, -1)]); lo, hi = todo.min(0) - .24, todo.max(0) + .24
    ts = np.stack([pel - U * .16, cue + U * .06] + [hombro[s] for s in (1, -1)]); tl, th = ts.min(0) - .25, ts.max(0) + .25
    ml, mh = np.stack([hombro[s] for s in (1, -1)] + [codo[s] for s in (1, -1)] + [mun[s] for s in (1, -1)] + [pel]).min(0) - .22, np.stack([hombro[s] for s in (1, -1)] + [codo[s] for s in (1, -1)] + [mun[s] for s in (1, -1)] + [cue]).max(0) + .22
    pl_, ph_ = np.stack([pel] + [rod[s] for s in (1, -1)] + [tob[s] for s in (1, -1)]).min(0) - .24, np.stack([pel + v(0, 0, .02)] + [rod[s] for s in (1, -1)] + [tob[s] for s in (1, -1)]).max(0) + .22
    piel = L3(p['piel']); mp = mat('piel', attr=True, rug=.52, sss=.22, grano=.12, esc=60)
    # cuello
    out.append(malla('cuello', lambda P: smin(caps(P, cue - U * .05, cz - Rh[:, 2] * hs * .45, .056 + .006 * (hom - 1), .052), caps(P, cue - U * .05 - X * .06, cue - U * .05 + X * .06, .035), .05), cue - .2, cue + .22, H, mp, lambda P: np.repeat((piel * .93)[None], len(P), 0), M))
    # manos
    km = 1.06 * (1.22 if esc < .8 else 1) * (.92 if p.get('labio') else 1.04)
    for s, n in ((1, 'i'), (-1, 'd')):
        m = dict(g('dedos_' + n, {})); d = m.pop('d', None); d = uni(mun[s] - codo[s]) if d is None else v(*d); nn = m.pop('n', None); nn = v(-s, 0, 0) if nn is None else v(*nn); f, c = mano(mun[s], d, nn, s, k=km, **m)
        out.append(malla('mano', f, c - .15 * km, c + .15 * km, H * .62, mp, lambda P: np.repeat(piel[None], len(P), 0) * np.array([1.03, .95, .93], F), M))

    def tela(n, c, **k): return mat(n, hx(c), k.pop('rug', .88), sheen=.35, grano=k.pop('grano', .55), esc=k.pop('esc', 260), var=.07, escvar=9, **k)
    ab = lambda P, a: (loc(P)[:, 2] - a)
    escote = lambda P, z, a: caps(loc(P), (0, -.02, .46), (0, -.24, z), a, a * .35)

    def cuello_camisa(nm, m, r=.072):
        def f(P):
            q = loc(P); r_ = np.sqrt(q[:, 0] ** 2 + (q[:, 1] + .008) ** 2); z = .435 + .22 * (q[:, 1] + .03); d = np.maximum(np.abs(r_ - r - .30 * (z + .02 - q[:, 2])) - .0055, np.abs(q[:, 2] - z) - .027); return smax(d, .020 - np.abs(q[:, 0]) - .55 * np.maximum(z + .01 - q[:, 2], 0) - (q[:, 1] > 0), .008) - .003
        out.append(malla(nm, f, cue - .19, cue + .19, H * .7, m, None, M))

    def parche(z0=.315, x0=.088, an=.098, atras=False):
        """Logotipo oficial sobre un parche crema bordado, siguiendo la curva del pecho."""
        al_ = an * 247 / 800; f = lambda P: torso(P, .0245)
        for off, w, h_, m, uvm in ((0, an * 1.22, al_ * 1.75, tela('parche', CREMA), False), (.0022, an, al_, mat('logo', img=LOGO, rug=.6), True)):
            nx, nz_ = 25, 13; A = np.linspace(-.5, .5, nx); B = np.linspace(-.5, .5, nz_); X0 = np.zeros((nx, nz_, 3), F); UV = np.zeros((nx, nz_, 2), F)
            for i, a in enumerate(A):
                for j, b in enumerate(B):
                    if not uvm: b_ = b; esq = max(0, abs(a) - .44) / .06; b_ = np.clip(b, -.5 + .10 * esq ** 2, .5 - .10 * esq ** 2)
                    else: b_ = b
                    sg = -1 if atras else 1; q = np.array([x0 + sg * a * w, -.45 * sg, z0 + b_ * h_], F)
                    for _ in range(30):
                        dd = f((pel + Rt @ q)[None])[0]
                        if dd < .0004: break
                        q[1] += sg * dd * .8
                    X0[i, j] = pel + Rt @ (q + v(0, -(.0012 + off) * sg, 0)); UV[i, j] = (a + .5, b + .5)
            out.append(rejilla('parche', X0, UV, m, M))
    if ropa == 'uniforme':
        mc = tela('camisola', '#ead9bb'); mch = tela('chaleco', ROJO, grano=.35); mpn = tela('pantalon', '#233356', esc=340)
        out.append(malla('camisa', lambda P: smax(smin(torso(P, .008), np.minimum(brazo(P, 1, .066, .056, .046), brazo(P, -1, .066, .056, .046)), .035), -ab(P, -.05), .01), ml, mh, H, mc, None, M))
        for s in (1, -1): u = uni(mun[s] - codo[s]); out.append(malla('puno', lambda P: np.maximum(caps(P, mun[s] - u * .055, mun[s] - u * .008, .0485) - .0, np.abs((P - mun[s] + u * .03) @ u) - .026) - .004, mun[s] - .13, mun[s] + .1, H * .8, mc, None, M))
        cuello_camisa('cuelloc', mc)
        def ch(P):
            q = loc(P); d = torso(P, .0245); d = smax(d, -torso(P, .006), .006)
            for s in (1, -1): d = resta(d, smin(caps(P, hombro[s] + U * .0, codo[s], .083, .072), caps(P, hombro[s], hombro[s] + X * s * .2, .083), .02), .012)
            d = resta(d, escote(P, .30, .085), .012); d = smax(d, -.075 - q[:, 2], .01); d = resta(d, np.where(q[:, 1] < 0, np.abs(q[:, 0]) - .0022, 1.), .006)
            for s in (1, -1): d = np.where((np.abs(q[:, 0] - s * .092) < .050) & (np.abs(q[:, 2] - .062) < .046) & (q[:, 1] < 0), d - .0055, d)
            return d
        out.append(malla('chaleco', ch, tl, th, H * .72, mch, None, M))
        def franja(P):
            q = loc(P); d = np.maximum(torso(P, .0285), -torso(P, .02)); d = np.maximum(d, np.abs(q[:, 2] - .165) - .015)
            for s in (1, -1): d = resta(d, caps(P, hombro[s], codo[s], .086, .075), .004)
            return resta(d, np.where(q[:, 1] < 0, np.abs(q[:, 0]) - .006, 1.), .002)
        out.append(malla('franja', franja, tl, th, H * .72, mat('reflejo', hx('#e9e4d6'), .32, metal=.25, grano=.3, esc=500), None, M)); parche(); parche(.30, 0, .20, True)
        if g('estrella'):
            import escenario; Q = Rt @ rot(0, -8, 10); o = escenario.estrella((0, 0, 0), .058, Q); c = pel + Rt @ v(.092, -.170 - .045 * pz, .118); o.matrix_world = M @ Matrix.Translation([float(x) for x in c]); out.append(o)
        if p.get('barba') is None or True: out.append(malla('cinturon', lambda P: np.maximum(np.maximum(torso(P, .0215), -torso(P, .004)), np.abs(ab(P, -.092)) - .018), tl, th, H * .8, mat('cuero', hx('#5a321c'), .5, grano=.4, esc=120, var=.15), None, M))
        s = -1; b0 = pel + X * s * .185 * (.95 + .1 * pz) - U * .15; out.append(malla('bolsa', lambda P: caja(P, b0, (.036, .062, .065), .022, Rt), b0 - .14, b0 + .14, H, mat('cuero', hx('#5a321c'), .5), None, M))
        for k, c in ((-.03, ROJO), (.005, ORO), (.035, '#33404f')): out.append(malla('mango', lambda P: caps(P, b0 + U * .05 + Y * k, b0 + U * .118 + Y * k * 1.15, .0105, .0125), b0 - .2, b0 + .2, H * .7, mat('mango' + c, hx(c), .4), None, M))
    if ropa == 'saco':
        mt = tela('saco', '#2b4478', esc=320, grano=.3); mc = tela('camisab', '#f4eee1', grano=.2); mpn = tela('pantalong', '#3d3a3f', esc=320, grano=.3)
        out.append(malla('camisa', lambda P: smax(torso(P, .006), -ab(P, -.05), .01), tl, th, H, mc, None, M)); cuello_camisa('cuelloc', mc)
        def sc(P):
            q = loc(P); br = np.minimum(*[np.maximum(brazo(P, s, .070, .060, .054, .003), (P - mun[s]) @ uni(mun[s] - codo[s]) + .034) for s in (1, -1)]); d = smin(smin(torso(P, .022), elip(q, (0, .004, -.10), (.186 * hom, .150 + .02 * pz, .20)), .07), br, .03); d = resta(d, np.where(q[:, 1] < .02, caps(q, (0, -.15, .48), (0, -.22, .11), .100, .010), 1.), .008); d = resta(d, np.where((q[:, 1] < 0) & (q[:, 2] < .10), np.abs(q[:, 0] + .006) - .0025 - .10 * np.maximum(-.02 - q[:, 2], 0), 1.), .006); return smax(d, -.17 - q[:, 2], .006)
        for s in (1, -1): u = uni(mun[s] - codo[s]); out.append(malla('punoc', lambda P: np.maximum(caps(P, mun[s] - u * .07, mun[s] - u * .006, .046), (P - mun[s]) @ u + .012) - .002, mun[s] - .15, mun[s] + .1, H * .8, mc, None, M))
        out.append(malla('corbata', lambda P: np.maximum(np.maximum(torso(P, .017), -torso(P, .004)), np.maximum(np.abs(loc(P)[:, 0]) - np.interp(loc(P)[:, 2], [.10, .36, .395, .425], [.034, .020, .014, .024]), np.maximum(loc(P)[:, 1], np.abs(loc(P)[:, 2] - .26) - .165))) - .002, tl, th, H * .7, tela('corbata', NARANJA, grano=.2), None, M))
        for z in (.045, -.03): q0 = v(.016, -.40, z); d0 = torso((pel + Rt @ q0)[None], .026)[0]; b0 = pel + Rt @ (q0 + v(0, d0, 0)); out.append(malla('botons', lambda P: elip(P, b0, (.011, .007, .011), Rt), b0 - .03, b0 + .03, H * .5, mat('botons', hx('#16233f'), .4), None, M))
        out.append(malla('saco', sc, ml - v(0, 0, .05), mh, H * .85, mt, None, M))
        mt = tela('solapa', '#22365f', esc=320, grano=.3)
        def solapa(P):
            q = loc(P); e_ = caps(q, (0, -.15, .48), (0, -.22, .11), .100, .010); return smax(smax(np.abs(torso(P, .030)) - .007, np.abs(e_ - .022) - .024 * paso(.05, .25, q[:, 2]) - .003, .004), np.where(q[:, 1] < .02, .08 - q[:, 2], 1.), .004)
        out.append(malla('solapa', solapa, tl, th, H * .7, mt, None, M))
    if ropa in ('uniforme', 'saco'):
        out.append(malla('pantalon', lambda P: smin(smin(smax(elip(loc(P), (0, 0, -.02), (.165 * hom, .128 + .02 * pz, .13)), loc(P)[:, 2] + .06, .01), pierna(P, 1, .096, .070, .066), .05), pierna(P, -1, .096, .070, .066), .03), pl_, ph_, H, mpn, None, M))
        if ropa == 'uniforme':
            for s in (1, -1): out.append(malla('cinta', lambda P: np.maximum(pierna(P, s, .096, .070, .066) - .003, np.abs(caps(P, rod[s], tob[s], .07, .06, True)[1] - .52) * lp - .014), np.minimum(rod[s], tob[s]) - .12, np.maximum(rod[s], tob[s]) + .12, H * .75, mat('reflejo', hx('#e9e4d6'), .32), None, M))
    if ropa in ('pijama', 'vestido'):
        c = p.get('color', CREMA if ropa == 'pijama' else NARANJA); mt = tela('ropa' + c, c, esc=150); lunares(mt, ROJO, 15, .20) if ropa == 'pijama' else None
        if ropa == 'pijama':
            out.append(malla('pij', lambda P: smax(smin(torso(P, .016), np.minimum(brazo(P, 1, .072, .060, .055, .006), brazo(P, -1, .072, .060, .055, .006)), .04), -ab(P, -.17), .012) if False else smax(smin(smin(torso(P, .020), elip(loc(P), (0, 0, -.07), (.168, .142, .17)), .05), np.minimum(brazo(P, 1, .072, .060, .055, .006), brazo(P, -1, .072, .060, .055, .006)), .04), -ab(P, -.15), .010), ml - v(0, 0, .08), mh, H, mt, None, M))
            out.append(malla('pijp', lambda P: smin(smin(elip(loc(P), (0, 0, -.03), (.150, .125, .12)), pierna(P, 1, .092, .074, .072, .007), .05), pierna(P, -1, .092, .074, .072, .007), .03), pl_, ph_, H, mt, None, M)); cuello_camisa('cuelloc', tela('vivo', ROJO), .066)
            for k in range(3): z = .30 - .10 * k; q = v(0, -.4, z); P0 = pel + Rt @ q; dd = torso(P0[None], .016)[0]; c0 = pel + Rt @ (q + v(0, dd, 0)); out.append(malla('boton', lambda P: elip(P, c0, (.013, .008, .013), Rt), c0 - .03, c0 + .03, H * .5, mat('botonr', hx(ROJO), .4), None, M))
        else:
            faldac = pel + v(0, 0, -.27); out.append(malla('vest', lambda P: smin(smin(torso(P, .012), np.minimum(brazo(P, 1, .078, .066, .05, .005), brazo(P, -1, .078, .066, .05, .005)), .04), smax((smin(caps(P, cad[1], mix(cad[1], rod[1], .85), .125, .115), caps(P, cad[-1], mix(cad[-1], rod[-1], .85), .125, .115), .05) if g('sentada') else caps(P, pel + U * .12, faldac, .13, .27)) + .010 * np.sin(np.arctan2(P[:, 0] - pel[0], P[:, 1] - pel[1]) * 13) * paso(pel[2] + .05, pel[2] - .25, P[:, 2]), faldac[2] - .02 - P[:, 2], .02), .05), np.minimum(ml, faldac - .33), np.maximum(mh, faldac + .33), H, mt, None, M)); cuello_camisa('cuelloc', tela('cuelloblanco', '#fbf3e2'), .070)
            out.append(malla('mono', lambda P: np.maximum(torso(P, .024), np.abs(ab(P, .10)) - .017), tl, th, H, tela('faja', ROJO), None, M))
            out.append(malla('mallas', lambda P: np.minimum(pierna(P, 1, .07, .055, .046, 0), pierna(P, -1, .07, .055, .046, 0)), pl_, ph_, H, tela('mallas', '#fbf0dc'), None, M))
    if ropa in ('sueter', 'rebozo'):
        c = p.get('color', '#d9952b' if ropa == 'sueter' else '#5b6fa0'); mt = tela('sueter' + c, c, esc=120, grano=.9); fal = p.get('falda', '#2a3a66' if ropa == 'sueter' else '#3a2f45'); lf = .52
        punto = (lambda P: .0022 * np.sin(np.arctan2(loc(P)[:, 0], loc(P)[:, 1]) * 60)) if ropa == 'sueter' else (lambda P: 0)
        out.append(malla('sueter', lambda P: smax(smin(torso(P, .017) + punto(P), np.minimum(brazo(P, 1, .070, .060, .052, .006), brazo(P, -1, .070, .060, .052, .006)), .04), -ab(P, -.09), .015), ml, mh, H, mt, None, M))
        out.append(malla('cuellos', lambda P: toro(P, cue - U * .022 + Y * .0, .070, .021, U + Y * -.25) + .003 * np.sin(np.arctan2(loc(P)[:, 0], loc(P)[:, 1]) * 26), cue - .16, cue + .16, H * .8, mt, None, M))
        fc = pel + v(0, 0, -lf); mv = np.stack([pel, rod[1], rod[-1], fc])
        out.append(malla('falda', lambda P: smax(smin(elip(loc(P), (0, 0, -.02), (.170, .14 + .02 * pz, .13)), smin(caps(P, pel - v(0, 0, .02), fc - v(0, 0, .22), .155, .235), np.minimum(caps(P, cad[1], rod[1], .115, .11), caps(P, cad[-1], rod[-1], .115, .11)), .06), .05) + .012 * np.sin(np.arctan2(P[:, 0] - pel[0], P[:, 1] - pel[1]) * 11) * paso(pel[2], pel[2] - .45, P[:, 2]), fc[2] - .02 - P[:, 2], .015), mv.min(0) - .3, mv.max(0) + .3, H * 1.1, tela('falda' + fal, fal), None, M))
        out.append(malla('mallas', lambda P: np.minimum(pierna(P, 1, .06, .05, .042, 0), pierna(P, -1, .06, .05, .042, 0)), pl_, ph_, H, mat('piel', attr=True), lambda P: np.repeat(piel[None], len(P), 0), M))
        if ropa == 'rebozo':
            mr = tela('rebozo', '#b3131b', esc=90, grano=1.0)
            def rb(P):
                q = loc(P); cu = smin(torso(P, .034), np.minimum(caps(P, hombro[1], mix(hombro[1], codo[1], .85), .092, .086), caps(P, hombro[-1], mix(hombro[-1], codo[-1], .85), .092, .086)), .05); d = np.abs(cu + .0055 * np.sin(q[:, 2] * 95 + q[:, 0] * 40 * np.sign(q[:, 0]))) - .0065
                fl = .010 * np.abs(np.sin(q[:, 0] * 130)); baja = np.where(q[:, 1] < 0, .055 + .62 * np.abs(q[:, 0]), .04) + fl; d = smax(d, baja - q[:, 2], .006); return resta(d, caps(q, (0, .02, .44), (0, -.25, .33), .076, .03), .01)
            out.append(malla('rebozo', rb, ml, mh, H * .8, mr, None, M))
            c0 = pel + Rt @ v(0, -.40, .27); dd = torso((c0)[None], .045)[0]; c0 = c0 + Y * dd; out.append(malla('broche', lambda P: elip(P, c0, (.020, .010, .020), Rt), c0 - .04, c0 + .04, H * .5, mat('oro', hx(ORO), .25, metal=1), None, M))
    zap = {'uniforme': '#7a4a28', 'saco': '#4a2b1a', 'pijama': ROJO, 'vestido': '#a81720', 'sueter': '#7a3a24', 'rebozo': '#40302a'}[ropa]; mz = mat('zap' + zap, hx(zap), .55, grano=.3, esc=90, var=.12); bota = ropa == 'uniforme'
    for s, n in ((1, 'i'), (-1, 'd')):
        ry, rx = g('punta_' + n, (s * 8, 0)); Rf = rot(ry, rx); c = tob[s]; k = 1.0 if bota else .86
        def z(P):
            q = (P - c) @ Rf; d = smin(elip(q, (0, -.085 * k, -.040), (.056 * k, .098 * k, .050)), elip(q, (0, .012, -.030), (.047 * k, .062 * k, .060)), .04)
            if bota: d = smin(d, caps(P, c, c + uni(rod[s] - c) * .075, .056, .062), .03)
            return smax(d, -.074 - q[:, 2], .008)
        def su(P): q = (P - c) @ Rf; r = np.minimum(np.sqrt((q[:, 0] / (.063 * k)) ** 2 + ((q[:, 1] + .075 * k) / (.112 * k)) ** 2), np.sqrt((q[:, 0] / (.053 * k)) ** 2 + ((q[:, 1] - .012) / (.066 * k)) ** 2)); return np.maximum((r - 1) * .05, np.abs(q[:, 2] + .080) - .010) - .003
        out.append(malla('zapato', z, c - .25, c + .25, H, mz, None, M)); out.append(malla('suela', su, c - .25, c + .25, H, mat('suela%d' % bota, hx('#2a1c14' if bota else '#e8d9bd'), .8), None, M))
    return out
