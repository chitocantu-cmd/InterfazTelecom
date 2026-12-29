"""Escenarios hechos a mano: barrio, Cerro de la Silla, ciudad, terraza, foro. Medidas en metros."""
import bpy, bmesh, math, random, os, numpy as np
from mathutils import Vector, Matrix
from figura import *
from figura import _M
AQUI = os.path.dirname(os.path.abspath(__file__))


def muro(c, **k): return mat('muro' + c + str(k), hx(c), k.pop('rug', .92), grano=k.pop('grano', .7), esc=k.pop('esc', 28), var=.07, escvar=1.7, **k)
def liso(c, rug=.55, **k): return mat('liso' + c + str(rug) + str(k), hx(c), rug, **k)
def luzm(c, f): return mat('luz' + c + str(f), hx(c), emis=hx(c), fuerza=f)


def bloque(c, d, m, bev=.02, rz=0, seg=3, rx=0, ry=0):
    """Caja de centro c y medidas totales d, con cantos suaves."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts); b = min(bev, min(d) * .45)
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect='EDGES')
    me = bpy.data.meshes.new('bloque'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(m)
    o = bpy.data.objects.new('bloque', me); bpy.context.scene.collection.objects.link(o); o.location = c; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); return o


def cil(a, b, r, m, r2=None, n=28):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    e = [x for x in bm.edges if len(x.link_faces) == 2 and any(len(f.verts) > 4 for f in x.link_faces)]; bmesh.ops.bevel(bm, geom=e, offset=min(r, (b - a).length) * .12, segments=2, affect='EDGES')
    me = bpy.data.meshes.new('cil'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(m); o = bpy.data.objects.new('cil', me); bpy.context.scene.collection.objects.link(o)
    o.location = (a + b) / 2; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); return o


def hilo(pts, r, m):
    cu = bpy.data.curves.new('hilo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*map(float, q), 1)
    cu.materials.append(m); o = bpy.data.objects.new('hilo', cu); bpy.context.scene.collection.objects.link(o); return o


def petalos(C, N, tam, colores, nombre='petalos', rng=None, trans=.25, largo=1.35):
    """Miles de hojitas dobladas en una sola malla. C centros, N normales."""
    rng = rng or np.random.default_rng(1); n = len(C); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); N = N + rng.normal(0, .45, N.shape); N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = np.cross(N, rng.normal(size=N.shape)); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.cross(N, T); s = tam * rng.uniform(.65, 1.25, (n, 1)); L = s * largo
    # pétalo: base angosta, panza redonda y punta; doblado por la nervadura
    forma = [(-.52, 0, 0), (-.28, .27, .10), (.06, .40, .17), (.34, .25, .15), (.58, 0, .12), (.34, -.25, .15), (.06, -.40, .17), (-.28, -.27, .10), (.05, 0, -.02)]; q = len(forma)
    V = np.stack([C + T * L * a + B * s * b + N * s * h for a, b, h in forma], 1).reshape(-1, 3); i = np.arange(n)[:, None] * q; F3 = np.concatenate([i + [k, (k + 1) % (q - 1), q - 1] for k in range(q - 1)]).astype(np.int32)
    me = bpy.data.meshes.new(nombre); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F3.size); me.loops.foreach_set('vertex_index', F3.ravel()); me.polygons.add(len(F3)); me.polygons.foreach_set('loop_start', np.arange(0, F3.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    k = np.array([hx(c)[:3] for c in colores])[rng.integers(0, len(colores), n)] * rng.uniform(.75, 1.2, (n, 1)); col = np.ones((n * q, 4), np.float32); col[:, :3] = np.repeat(k, q, 0); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel())
    me.materials.append(mat('petalo', attr=True, rug=.65, sss=0)); _M['petalo'].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o


def mata(blobs, n, tam, colores, semilla=0):
    """Follaje: puntos sobre la superficie de varios elipsoides [(c, r)]."""
    g = np.random.default_rng(semilla); w = np.array([np.prod(r) ** (2 / 3) for _, r in blobs]); j = g.choice(len(blobs), n, p=w / w.sum()); u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); c = np.array([b[0] for b in blobs])[j]; r = np.array([b[1] for b in blobs])[j]
    return petalos(c + u * r * g.uniform(.72, 1.08, (n, 1)), u / r, tam, colores, 'mata', g)


def maceta(c, r, colores=('#4f7a3a', '#6a9446', '#3d6632'), barro='#b9603a', alto=1.0, flor=None, s=0):
    x, y, z = c; cil((x, y, z), (x, y, z + r * 1.5), r * .72, liso(barro, .85, grano=.4, esc=60, var=.12), r); cil((x, y, z + r * 1.35), (x, y, z + r * 1.65), r * 1.1, liso(barro, .85, grano=.4, esc=60, var=.12))
    mata([((x, y, z + r * (1.9 + alto * .7)), (r * 1.15, r * 1.15, r * (1 + alto * .8)))], 420, r * .42, colores, s)
    if flor: mata([((x, y, z + r * (2.1 + alto * .8)), (r * 1.2, r * 1.2, r * (1 + alto * .7)))], 110, r * .30, flor, s + 9)


def ventana(o, ex, ez, w, h, m_vidrio, marco='#f5ead4', reja=None, ny=None, repisa=True):
    """o: centro; ex: eje horizontal unitario; la normal hacia fuera es ny."""
    ex, ez, ny = Vector(ex), Vector(ez), Vector(ny); o = Vector(o); rz = math.degrees(math.atan2(ex.y, ex.x)); mm = liso(marco, .7, grano=.3, esc=40)
    bloque(o - ny * .01, (w, .03, h), m_vidrio, .004, rz)
    for s in (-1, 1): bloque(o + ex * s * w / 2 + ny * .03, (.07, .09, h + .14), mm, .012, rz); bloque(o + ez * s * h / 2 + ny * .03, (w + .152, .104, .076), mm, .012, rz)
    bloque(o + ny * .025, (.035, .05, h), mm, .008, rz); bloque(o + ny * .025, (w, .056, .035), mm, .008, rz)
    if repisa: bloque(o - ez * (h / 2 + .07) + ny * .08, (w + .26, .2, .06), mm, .015, rz)
    if reja:
        for i in range(6): p = o + ex * ((i / 5 - .5) * w * .94) + ny * .10; cil(p - ez * h * .5, p + ez * h * .5, .009, liso(reja, .5))
        for f in (-.3, .3): cil(o + ez * h * f - ex * w * .5 + ny * .10, o + ez * h * f + ex * w * .5 + ny * .10, .009, liso(reja, .5))


def casita(x, y, w, d, h, c, lado=0, noche=False, s=0, z=0, zoc=True):
    """Casa de fondo. lado: +1 la fachada mira a +X, −1 a −X, 0 mira a −Y."""
    g = random.Random(s); bloque((x, y, z + h / 2), (w, d, h), muro(c), .05); cla = '#f3e4c8'; bloque((x, y, z + h + .06), (w + .16, d + .16, .16), muro(cla), .04)
    if zoc: bloque((x, y, z + .28), (w + .07, d + .07, .62), muro(g.choice(['#8a4b36', '#5a6a7a', '#7d3a34', '#9a7a55'])), .03)
    n = Vector((lado, 0, 0)) if lado else Vector((0, -1, 0)); ex = Vector((0, 1 if lado < 0 else -1, 0)) if lado else Vector((1, 0, 0)); L = d if lado else w; cen = Vector((x, y, z)) + n * ((w if lado else d) / 2); pisos = max(1, int(h // 2.7)); nv = max(1, int(L // 1.7))
    for p in range(pisos):
        for i in range(nv):
            q = cen + ex * ((i + .5) / nv - .5) * L + Vector((0, 0, 1.55 + p * 2.65)); enc = g.random() < (.8 if noche else .12)
            if p == 0 and i == nv // 2 and nv > 1: bloque(q - Vector((0, 0, .5)), (.09 if lado else .95, .95 if lado else .09, 2.05), liso(g.choice(['#7a3b22', '#2f5d62', '#8e1b1b', '#c98a2e']), .6, var=.1), .02); continue
            ventana(q, ex, (0, 0, 1), .85, 1.05, luzm(g.choice(['#ffb659', '#ffc878', '#ff9e4a']), 5.5) if enc and noche else (liso('#ffd9a0', .2) if enc else liso('#54708a', .12, coat=.5)), ny=n)
            if g.random() < .45: maceta(tuple(q + n * .13 - Vector((0, 0, .53))), .09, flor=g.choice([('#d6246e', '#e84a8a'), ('#f08a3c', '#ffc25a'), None]), s=s + i)
    if g.random() < .75: a = (x + g.uniform(-.25, .25) * w, y + g.uniform(-.2, .2) * d, z + h + .1); tinaco(a, g.choice(['#2a2a2e', '#e8dcc6']))
    if g.random() < .5: b = (x + g.uniform(-.3, .3) * w, y, z + h + .1); cil(b, (b[0], b[1], b[2] + 1.3), .02, liso('#5a5a5a', .4)); [cil((b[0] - .3 + .05 * k, b[1], b[2] + 1.2 - .14 * k), (b[0] + .3 - .05 * k, b[1], b[2] + 1.2 - .14 * k), .012, liso('#5a5a5a', .4)) for k in range(4)]


def tinaco(a, c='#2a2a2e', k=1.0):
    x, y, z = a; m = liso(c, .45, grano=.15, esc=20); bloque((x, y, z + .12 * k), (1.0 * k, 1.0 * k, .24 * k), muro('#c9b08a'), .02); cil((x, y, z + .24 * k), (x, y, z + 1.15 * k), .45 * k, m)
    for i in range(4): cil((x, y, z + (.34 + .2 * i) * k), (x, y, z + (.40 + .2 * i) * k), .475 * k, m)
    cil((x, y, z + 1.13 * k), (x, y, z + 1.36 * k), .44 * k, m, .16 * k); cil((x, y, z + 1.33 * k), (x, y, z + 1.44 * k), .17 * k, m)


# Perfil del Cerro de la Silla visto desde la ciudad: pico Norte y Antena, la silla, pico Sur y La Virgen
SILLA = np.array([(-1.25, .03), (-1.05, .12), (-.86, .24), (-.70, .37), (-.57, .50), (-.47, .61), (-.40, .72), (-.345, .81), (-.305, .90), (-.28, .885), (-.245, .965), (-.215, .945), (-.18, 1.0), (-.15, .965), (-.115, .90), (-.07, .84), (-.02, .80), (.035, .785), (.09, .80), (.135, .845), (.17, .905), (.20, .945), (.235, .93), (.275, .87), (.33, .77), (.40, .68), (.465, .655), (.51, .675), (.55, .64), (.64, .51), (.76, .37), (.92, .22), (1.1, .10), (1.3, .03)])


def cerro(cx, cy, ancho, alto, z=0, col=('#2f4a3c', '#6d7f63', '#8b7f78'), perfil=SILLA, semilla=3, ny=130, nx=420, prof=.55, rug=1.0):
    g = np.random.default_rng(semilla); X = np.linspace(-1.25, 1.3, nx); Y = np.linspace(0, 1, ny); xx, yy = np.meshgrid(X, Y, indexing='ij'); H = np.interp(xx, perfil[:, 0], perfil[:, 1])

    def ruido(fx, fy, oct=5):
        r = np.zeros_like(xx); a = 1.
        for o in range(oct):
            A = g.uniform(0, 6.28, (6, 2)); k = g.normal(0, 1, (6, 2)); n = sum(np.sin((xx * fx * k[i, 0] + yy * fy * k[i, 1]) * 2 ** o + A[i, 0]) for i in range(6)) / 3; r += a * (1 - np.abs(n)); a *= .5
        return r / 1.9
    # contrafuertes: bajan de la cresta hacia el frente, con cañadas entre ellos
    cre = 1 - yy; base = H * cre ** (1.15 + .35 * np.sin(xx * 9)); con = ruido(26, 5) * .16 + ruido(60, 14, 4) * .06; Z = base + (con - .1) * rug * np.minimum(1, yy * 5) * (H * cre) ** .5 * .9; Z = np.maximum(Z, -.02)
    P = np.stack([cx + xx * ancho / 2, cy - yy * ancho * prof * .5, z + Z * alto], -1); c0, c1, c2 = (np.array(hx(c)[:3]) for c in col); hZ = np.clip(Z, 0, 1)[..., None]; t = np.clip(con / .22, 0, 1)[..., None]
    C = c0 * (.55 + .75 * t); C = C + (c1 - C) * np.clip(hZ * 1.0 - .15, 0, 1) * t; C = C + (c2 - C) * np.clip((hZ - .55) * 2.0, 0, .75) * t
    o = rejilla('cerro', P.astype(np.float32), np.zeros((nx, ny, 2)), mat('cerro' + str(col), attr=True, rug=.95)); cc = np.ones((nx * ny, 4), np.float32); cc[:, :3] = C.reshape(-1, 3); a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', cc.ravel()); return o


def ciudad(x0, x1, y0, y1, n, hmax, z=0, noche=False, semilla=5, colores=('#e9d5b0', '#d98b5f', '#c96f5a', '#e6b76a', '#a9b7bd', '#f0e4cf', '#b98d78'), hueco=None, base=1.6, prende=.55):
    """Mancha urbana: cajitas con ventanas; altura mayor hacia el centro."""
    g = np.random.default_rng(semilla); V, F4, C, W, WC = [], [], [], [], []; k = np.array([hx(c)[:3] for c in colores]); kw = np.array([hx(c)[:3] for c in ('#ffb45a', '#ffd08a', '#ff9440', '#ffe2b0')])
    for _ in range(n):
        x, y = g.uniform(x0, x1), y0 + (y1 - y0) * g.random() ** .8
        if hueco and hueco(x, y): continue
        w, d = g.uniform(2.4, 5.5, 2) * base / 1.6; h = base * g.uniform(1.4, 2.8) + hmax * g.random() ** 7 * math.exp(-((x - (x0 + x1) / 2) / ((x1 - x0) * .28)) ** 2); q = np.array([[x + sx * w / 2, y + sy * d / 2, z + sz * h] for sz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); b = len(V) * 8; V.append(q); F4 += [[b + i for i in f] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))]; C.append(np.repeat((k[g.integers(len(k))] * g.uniform(.8, 1.1))[None], 8, 0))
        pw = base * .75; nf, nc = int(h // pw), max(1, int(w // pw))
        for f in range(nf):
            for c in range(nc):
                if g.random() < (prende if noche else .8): cx, cz = x + ((c + .5) / nc - .5) * w, z + (f + .55) * pw; a, b_ = pw * .23, pw * .27; W.append([[cx - a, y - d / 2 - .03, cz - b_], [cx + a, y - d / 2 - .03, cz - b_], [cx + a, y - d / 2 - .03, cz + b_], [cx - a, y - d / 2 - .03, cz + b_]]); WC.append(np.repeat((kw[g.integers(4)] * g.uniform(.4, 1.2))[None], 4, 0))
    def m(nm, V, F4, C, mt):
        me = bpy.data.meshes.new(nm); me.from_pydata(V.reshape(-1, 3).tolist(), [], F4); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V.reshape(-1, 3)), 4), np.float32); c[:, :3] = C.reshape(-1, 3); a.data.foreach_set('color', c.ravel()); me.materials.append(mt); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); return o
    m('ciudad', np.array(V), F4, np.array(C), mat('ciudad', attr=True, rug=.9))
    if W:
        W = np.array(W); f = np.arange(len(W) * 4).reshape(-1, 4).tolist(); mv = mat('ventc%d' % noche, attr=noche, color=hx('#4d6478'), rug=.2)
        if noche: nt = mv.node_tree; b = nt.nodes['Principled BSDF']; nt.links.new(next(x for x in nt.nodes if x.type == 'ATTRIBUTE').outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5
        m('ventanas', W, f, np.array(WC), mv)


def estrella(c, r, R=None, color='#d10a14', punta=.42, grueso=.30, esc3=1):
    """La estrella de papel de Lucía: cinco picos con doblez al centro."""
    R = np.eye(3) if R is None else np.asarray(R); V = []; 
    for i in range(10): a = math.pi / 2 + i * math.pi / 5; q = r * (1 if i % 2 == 0 else punta); V.append([q * math.cos(a), 0, q * math.sin(a)])
    V += [[0, -r * grueso, 0], [0, r * grueso, 0]]; V = np.array(V) @ R.T + np.asarray(c); f = [(10, (i + 1) % 10, i) for i in range(10)] + [(11, i, (i + 1) % 10) for i in range(10)]
    me = bpy.data.meshes.new('estrella'); me.from_pydata(V.tolist(), [], f); me.materials.append(mat('papel' + color, hx(color), .7, grano=.25, esc=180, var=.05, escvar=30)); o = bpy.data.objects.new('estrella', me); bpy.context.scene.collection.objects.link(o)
    b = o.modifiers.new('b', 'BEVEL'); b.width = r * .018; b.segments = 2; return o


def picado_png(i, ruta, color):
    """Diseños propios de papel picado: estrella, casa con corazón, cerro con sol y herramientas."""
    from PIL import Image, ImageDraw
    K = 3; W, H = 300 * K, 360 * K; a = Image.new('L', (W, H), 255); d = ImageDraw.Draw(a); s = lambda *p: [q * K for q in p]
    def est(cx, cy, r, f=0, k=.42): d.polygon([(K * (cx + (r if j % 2 == 0 else r * k) * math.sin(j * math.pi / 5)), K * (cy - (r if j % 2 == 0 else r * k) * math.cos(j * math.pi / 5))) for j in range(10)], fill=f)
    for x in range(12, 300, 23): d.ellipse(s(x - 6, 338, x + 6, 366), fill=0)       # fleco ondulado
    for x in range(0, 310, 23): d.polygon(s(x - 11, 361, x, 340, x + 12, 361), fill=0)
    for x in range(22, 290, 32): d.ellipse(s(x - 5, 20, x + 5, 30), fill=0); d.polygon(s(x + 16, 18, x + 21, 25, x + 16, 32, x + 11, 25), fill=0); d.ellipse(s(x - 5, 305, x + 5, 315), fill=0)
    for y in range(52, 300, 26): [d.polygon(s(x, y - 9, x + 6, y, x, y + 9, x - 6, y), fill=0) for x in (20, 280)]
    if i % 4 == 0:
        est(150, 160, 78); est(150, 160, 50, 255); est(150, 160, 30)
        for t in range(10): x, y = 150 + 104 * math.sin(t * math.pi / 5), 162 - 108 * math.cos(t * math.pi / 5); d.ellipse(s(x - 9, y - 9, x + 9, y + 9), fill=0)
    if i % 4 == 1:
        d.polygon(s(150, 62, 232, 132, 214, 132, 214, 262, 86, 262, 86, 132, 68, 132), fill=0); d.ellipse(s(112, 140, 152, 180), fill=255); d.ellipse(s(148, 140, 188, 180), fill=255); d.polygon(s(115, 170, 185, 170, 150, 222), fill=255); [d.ellipse(s(x - 7, 278, x + 7, 292), fill=0) for x in (70, 110, 150, 190, 230)]; [d.ellipse(s(x - 9, y - 9, x + 9, y + 9), fill=0) for x, y in ((62, 82), (238, 82), (58, 200), (242, 200))]
    if i % 4 == 2:
        pts = [(150 + 105 * x, 262 - 105 * y) for x, y in SILLA if abs(x) < .95]; d.polygon([(p[0] * K, p[1] * K) for p in [(50, 262)] + pts + [(250, 262)]], fill=0); d.ellipse(s(128, 74, 172, 118), fill=0)
        for t in range(12): q = t * math.pi / 6; d.line(s(150 + 30 * math.sin(q), 96 - 30 * math.cos(q), 150 + 44 * math.sin(q), 96 - 44 * math.cos(q)), fill=0, width=6 * K)
        [d.ellipse(s(x - 7, 276, x + 7, 290), fill=0) for x in range(60, 250, 30)]
    if i % 4 == 3:
        for t in range(8): q = t * math.pi / 4; x, y = 150 + 58 * math.sin(q), 165 - 58 * math.cos(q); d.ellipse(s(x - 24, y - 24, x + 24, y + 24), fill=0); d.ellipse(s(x - 9, y - 9, x + 9, y + 9), fill=255)
        d.ellipse(s(128, 143, 172, 187), fill=0); [est(x, y, 17) for x, y in ((62, 75), (238, 75), (62, 262), (238, 262))]
    im = Image.new('RGB', (W, H), color); im.putalpha(a.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(K * .5))); im.save(ruta)


def papel_picado(a, b, n, tam=.42, cae=.35, colores=('#d10a14', '#f1e0c2', '#ee8434', '#e2a93b', '#2f5fa8'), semilla=0, viento=.12, k0=0, dir_=None):
    g = random.Random(semilla); a, b = Vector(a), Vector(b); L = lambda t: a.lerp(b, t) - Vector((0, 0, cae * 4 * t * (1 - t))); hilo([L(i / 40) for i in range(41)], .006, liso('#f1e0c2', .8)); ex = (b - a).normalized(); N = ex.cross(Vector((0, 0, 1)))
    d0 = os.path.join(AQUI, '..', 'estilo', 'picado'); os.makedirs(d0, exist_ok=True)
    for i in range(n):
        c = colores[(i + k0) % len(colores)]; rt = os.path.join(d0, f'p{(i + k0) % 4}_{c[1:]}.png')
        if not os.path.exists(rt): picado_png((i + k0) % 4, rt, c)
        t0, t1 = (i + .08) / n, (i + .92) / n; ph = g.uniform(0, 6); w = (L(t1) - L(t0)).length; h = w * 1.2; X = np.zeros((9, 10, 3), np.float32); UV = np.zeros((9, 10, 2))
        for j in range(9):
            for l in range(10): u, z = j / 8, l / 9; p = L(t0 + (t1 - t0) * u) - Vector((0, 0, h * z)) + N * (viento * z ** 1.3 * (1 + .5 * math.sin(ph + u * 4 + z * 3)) * w * 1.6); X[j, l] = p; UV[j, l] = (u, 1 - z)
        m = mat('pic' + os.path.basename(rt), img=rt, rug=.8); b_ = m.node_tree.nodes['Principled BSDF']; b_.inputs['Subsurface Weight'].default_value = 0; rejilla('picado', X, UV, m)


def escalera(c, h=2.2, ang=14, rz=0, col='#e8661b'):
    """Escalera de tijera naranja, como la que usa el equipo."""
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z'); m, g = liso(col, .4), liso('#c9ccd0', .3, metal=.7); t = math.tan(math.radians(ang)); T = lambda x, y, z: tuple(M @ Vector((x, y, z))); ob = []
    for s in (-1, 1):
        ob += [cil(T(s * (.30 - .07 * 0), -h * t, 0), T(s * .19, 0, h), .024, m), cil(T(s * .30, h * t, 0), T(s * .19, .04, h), .02, m)]
        for y in (-1, 1): bloque(T(s * .30, y * h * t, .025), (.07, .09, .05), liso('#222222', .8), .01, rz)
    n = int(h / .28)
    for i in range(1, n): f = i / n; y = -h * t * (1 - f); bloque(T(0, y, h * f), (2 * (.30 - .11 * f), .085, .022), g, .006, rz)
    for i in (1, 3, 5): f = i / n; cil(T(-(.30 - .11 * f), h * t * (1 - f), h * f), T(.30 - .11 * f, h * t * (1 - f), h * f), .011, g)
    bloque(T(0, .02, h + .01), (.46, .20, .05), m, .015, rz); return h, t, n


def cajaherr(c, rz=0, k=1.0):
    """Caja de herramientas roja."""
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(k, 4); T = lambda *p: tuple(M @ Vector(p)); m = liso('#c40d14', .35, coat=.3); g = liso('#d8d3c8', .3, metal=.6)
    bloque(T(0, 0, .11), (.46 * k, .22 * k, .20 * k), m, .02 * k, rz); bloque(T(0, 0, .235), (.475 * k, .235 * k, .06 * k), m, .02 * k, rz)
    for s in (-1, 1): bloque(T(s * .13, -.118, .205), (.045 * k, .015 * k, .06 * k), g, .004 * k, rz); cil(T(s * .10, 0, .26), T(s * .10, 0, .315), .010 * k, g)
    cil(T(-.115, 0, .318), T(.115, 0, .318), .016 * k, liso('#2a211c', .6))


def bruma(color, d0, d1, maxi=.85, excepto=(), fza=1.0):
    """Aire: todo lo lejano se mezcla con el color del cielo."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name in excepto: continue
        N, L = m.node_tree.nodes, m.node_tree.links; o = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None); b = o and o.inputs['Surface'].links
        if not b: continue
        sh = b[0].from_socket; c = N.new('ShaderNodeCameraData'); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = d0; r.inputs['From Max'].default_value = d1; r.inputs['To Max'].default_value = maxi; r.interpolation_type = 'SMOOTHSTEP'; L.new(c.outputs['View Distance'], r.inputs['Value'])
        e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = hx(color); e.inputs['Strength'].default_value = fza; lp = N.new('ShaderNodeLightPath'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(r.outputs['Result'], mu.inputs[0]); L.new(lp.outputs['Is Camera Ray'], mu.inputs[1]); x = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], x.inputs[0]); L.new(sh, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs['Surface'])


def calle(noche=False):
    """La casa del protagonista y su calle, con el cerro al fondo. La misma puerta abre y cierra la historia."""
    # calle de adoquín que baja hacia la ciudad
    m = muro('#a58d78', esc=9, grano=1.0); nt = m.node_tree; vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5.5; vo.feature = 'DISTANCE_TO_EDGE'; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = .07; nt.links.new(vo.outputs['Distance'], r.inputs['Value']); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .03; bu.inputs['Strength'].default_value = .9; nt.links.new(r.outputs['Result'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    X = np.linspace(-14, 14, 40); Y = np.linspace(-6, 60, 120); P = np.stack(np.meshgrid(X, Y, indexing='ij'), -1); z = -np.maximum(P[..., 1] - 3.2, 0) ** 1.25 * .085; rejilla('calle', np.concatenate([P, z[..., None]], -1).astype(np.float32), P * .1, m); baja = lambda y: -max(y - 3.2, 0) ** 1.25 * .085
    # casa principal: se arma mirando a −X y luego se gira para que la puerta mire a la cámara
    antes = set(bpy.data.objects); x0 = 1.18; w = muro('#e58b3f'); y0, y1, dz = 0, .94, 1.90; izq, alt = .24, 2.42
    bloque((x0 + 1.7, y0 - 1.6, alt / 2), (3.4, 3.2, alt), w, .04); bloque((x0 + 1.7, y1 + izq / 2, alt / 2), (3.4, izq, alt), w, .04); bloque((x0 + .16, (y0 + y1) / 2, (dz + alt) / 2), (.32, y1 - y0 + .1, alt - dz), w, .02); bloque((x0 + 1.7, (y1 + izq - 3.2) / 2, alt + .07), (3.56, 3.2 + y1 + izq + .16, .16), muro('#f3e4c8'), .05)
    for y, L in ((y0 - 1.6, 3.2), (y1 + izq / 2, izq)): bloque((x0 - .015, y, .34), (.08, L + .03, .68), muro('#a83a2c'), .02)
    mc = muro('#f6e8cc', grano=.4)
    for y in (y0 - .02, y1 + .02): bloque((x0 - .03, y, dz / 2 + .05), (.16, .12, dz + .1), mc, .02)
    bloque((x0 - .03, (y0 + y1) / 2, dz + .07), (.18, y1 - y0 + .30, .15), mc, .025)
    bloque((x0 + 2.2, .30, 1.2), (.1, 1.6, 2.2), muro('#f0c98a'), 0); bloque((x0 + 1.1, .5, .07), (2.4, 1.1, .14), liso('#8a4f2c', .5, var=.12), 0); bloque((x0 + 1.1, .5, 2.3), (2.3, 1.2, .08), muro('#f6dfb2'), 0)
    for yy, cc in ((.30, '#e9b45c'), (.62, '#d9574a')): bloque((x0 + 2.12, yy, 1.50), (.03, .24, .32), liso('#7a3b22', .5), .01); bloque((x0 + 2.10, yy, 1.50), (.03, .19, .27), liso(cc, .6), .005)
    for xx, zz, a, b, cc in ((.62, 1.42, .26, .34, '#2f5fa8'), (.98, 1.52, .20, .20, '#d9574a'), (1.38, 1.40, .30, .24, '#e2a93b')): bloque((x0 + xx, .012, zz), (a, .03, b), liso('#6b3a20', .5), .01); bloque((x0 + xx, .028, zz), (a - .07, .02, b - .07), liso('#f3e4c8', .7), .004); bloque((x0 + xx, .040, zz), (a - .13, .012, b - .13), liso(cc, .7), .003)
    bloque((x0 + 1.75, .12, .50), (.55, .24, .72), liso('#7a4a2a', .5, var=.12, grano=.2, esc=30), .02); maceta((x0 + 1.72, .12, .86), .08, alto=1.4, flor=('#f4b23c', '#ee8434'), s=77)
    pt = liso('#2f6f73', .5, var=.08, grano=.3, esc=40); bloque((x0 + .05 + .44, y1 - .05, dz / 2 + .10), (.90, .06, dz - .06), pt, .012)
    for zz in (.62, 1.44): bloque((x0 + .49, y1 - .09, zz + .06), (.60, .03, .58), liso('#276063', .5), .012)
    cil((x0 + .86, y1 - .08, 1.04), (x0 + .86, y1 - .15, 1.04), .028, liso('#e2a93b', .25, metal=1))
    bloque((x0 - .28, (y0 + y1) / 2, .07), (.62, 1.36, .14), muro('#d9c3a0', grano=.6), .025)
    maceta((x0 - .20, y1 + .16, .13), .115, alto=1.5, flor=('#f4b23c', '#ee8434'), s=2); maceta((x0 - .24, -.30, .0), .15, alto=2.0, s=3)
    bl = [((x0 - .10, y1 + .22 - .19 * i, dz + .30 + .07 * math.sin(i * 1.7)), (.15, .20, .15)) for i in range(8)] + [((x0 - .08, y1 + .20, dz + .10 - .2 * i), (.09, .10, .14)) for i in range(4)] + [((x0 - .05, y1 + .25 - .3 * i, dz + .52 + .06 * math.cos(i * 2)), (.14, .22, .13)) for i in range(6)]
    mata(bl, 2200, .058, ('#3f6b34', '#567f3d', '#2f5529'), 5); mata(bl, 4600, .050, ('#c2185b', '#d93a7c', '#e85c98', '#b01050'), 6); cil((x0 - .02, y1 + .19, 0), (x0 - .06, y1 + .17, dz + .1), .018, liso('#5b3d28', .9), .012)
    cil((x0 - .02, -.20, 1.70), (x0 - .16, -.20, 1.72), .010, liso('#2a211c', .5)); cil((x0 - .16, -.20, 1.50), (x0 - .16, -.20, 1.69), .045, luzm('#ffc068', 30 if noche else 1.2), .062); cil((x0 - .16, -.20, 1.69), (x0 - .16, -.20, 1.76), .080, liso('#2a211c', .5), .02)
    G = Matrix.Translation((1.21, -.33, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z'); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - antes: o.matrix_world = G @ o.matrix_world
    # barrio en bajada
    cs = ['#d9574a', '#f0b64e', '#4f8f93', '#f2dcb4', '#c9784f', '#7e97b8', '#e79a5e', '#b84a55', '#e8c99a']
    for i, (x, y, w_, d, h) in enumerate([(3.2, 4.9, 3.6, 3.4, 4.6), (3.6, 8.6, 4, 3.6, 3.6), (3.3, 12.6, 3.6, 4, 5.6), (3.9, 17, 4, 4.2, 4.2), (4.2, 22, 4, 5, 6)]): casita(x - .1, y, w_, d, 3.2 + .3 * (i % 3) + .4, cs[(i * 2 + 1) % 9], -1, noche, 10 + i, baja(y) - .4)
    for i, (x, y, w_, d, h) in enumerate([(-3.7, 2.6, 3.4, 3.4, 3.5), (-3.9, 6.4, 3.6, 3.6, 5.4), (-3.6, 10.4, 3.4, 3.8, 3.4), (-3.9, 14.6, 4, 4, 5.8), (-4.1, 19.5, 4, 5, 4)]): casita(x + .1, y, w_, d, 3.0 + .35 * (i % 3) + .4, cs[(i * 2) % 9], 1, noche, 30 + i, baja(y) - .4)
    for i in range(9): maceta((-1.7 if i % 2 else .28, 2.6 + 1.7 * i, baja(2.6 + 1.7 * i)), .15, alto=1 + (i % 3) * .5, flor=(('#e23c50', '#f07a86'), ('#f4b23c', '#ee8434'), None)[i % 3], s=50 + i)
    # ciudad en el valle y cerro
    ciudad(-95, 95, 48, 260, 1500, 24, z=-17, noche=noche, base=1.9, semilla=8); bloque((0, 300, -18.5), (1200, 560, 3), liso('#7f8a6a' if not noche else '#1d2740', .95), 0)


SIERRA = np.array([(-1.25, .30), (-1.05, .42), (-.92, .55), (-.80, .62), (-.70, .57), (-.60, .74), (-.52, .86), (-.46, .80), (-.38, .70), (-.30, .82), (-.22, .97), (-.16, 1.0), (-.08, .86), (0, .74), (.10, .80), (.18, .93), (.25, .90), (.34, .72), (.46, .64), (.58, .70), (.68, .60), (.82, .46), (1, .36), (1.3, .25)])


def fuego(c, r, colores, n=70, semilla=0, cae=.16, grueso=.012, dentro=.26, fza=2.6):
    """Fuego artificial como flor de papel: trazos curvos que nacen del centro y se vencen con la gravedad."""
    g = np.random.default_rng(semilla); V, F4, C = [], [], []; phi = math.pi * (3 - math.sqrt(5)); k = [np.array(hx(x)[:3]) for x in colores]; ns = 9
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - z * z); d = np.array([q * math.cos(phi * i), q * math.sin(phi * i), z]) + g.normal(0, .05, 3); L = r * g.uniform(.86, 1.06); col = k[int(g.integers(len(k)))]
        T = np.linspace(dentro, 1, ns); P = np.array([d * L * t + np.array([0, 0, -cae * r * t ** 2.4]) for t in T]) + np.asarray(c); w = r * grueso * np.sin(np.pi * np.clip((T - dentro) / (1 - dentro), 0, 1) ** .6 * .94 + .08); w[-2:] = r * grueso * 1.5, r * grueso * .3
        b = len(V)
        for j in range(ns):
            for a in range(4): V.append(P[j] + w[j] * np.array([math.cos(a * math.pi / 2), 0, math.sin(a * math.pi / 2)])); C.append(col * (.35 + .95 * T[j] ** 1.5))
        F4 += [[b + j * 4 + a, b + j * 4 + (a + 1) % 4, b + j * 4 + 4 + (a + 1) % 4, b + j * 4 + 4 + a] for j in range(ns - 1) for a in range(4)]
    me = bpy.data.meshes.new('fuego'); me.from_pydata(np.array(V).tolist(), [], F4); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); cc = np.ones((len(V), 4), np.float32); cc[:, :3] = C; at.data.foreach_set('color', cc.ravel()); m = mat('fuego', attr=True); nt = m.node_tree; b = nt.nodes['Principled BSDF']; nt.links.new(next(x for x in nt.nodes if x.type == 'ATTRIBUTE').outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = fza; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    me.materials.append(m); o = bpy.data.objects.new('fuego', me); bpy.context.scene.collection.objects.link(o); return o


def perro(donde, giro=0, k=1.0, mira=(0, -14, 0), col='#c98a52', res=1.0):
    """Canelo, el perro de la casa: sentado, orejas caídas, collar rojo."""
    M = Matrix.Translation(donde) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(k, 4); H = .0055 * res; base_, cla, osc = (np.array(hx(c)[:3], F) for c in (col, '#f4e6cf', '#6b4024')); Rh = rot(*mira); ch = v(0, -.10, .50); q_ = lambda P: (P - ch) @ Rh
    def cu(P):
        d = elip(P, (0, .07, .14), (.115, .14, .13)); d = smin(d, caps(P, (0, .02, .20), (0, -.07, .36), .092, .072), .06); d = smin(d, caps(P, (0, -.07, .36), ch, .062, .06), .04)
        for s in (-1, 1): d = smin(d, caps(P, (s * .055, -.10, .26), (s * .055, -.125, .045), .036, .028), .03); d = smin(d, elip(P, (s * .055, -.148, .026), (.032, .046, .026)), .02); d = smin(d, elip(P, (s * .115, .03, .09), (.050, .10, .085)), .03); d = smin(d, elip(P, (s * .13, -.07, .026), (.034, .058, .026)), .02)
        return smin(d, tubo(P, [v(0, .19, .06), v(.05, .27, .08), v(.12, .28, .16)], [.030, .024, .012], .02), .03)
    out = [malla('perro', cu, (-.3, -.3, -.02), (.3, .4, .55), H, mat('perro', attr=True, rug=.85, sheen=.3, grano=.5, esc=70), lambda P: mix(np.repeat(base_[None], len(P), 0), cla, (paso(.05, .10, np.sqrt(P[:, 0] ** 2 + (P[:, 1] + .16) ** 2 + (P[:, 2] - .27) ** 2) * -1 + .17) + paso(.07, .03, P[:, 2]))[:, None].clip(0, 1)), M)]
    def ca(P):
        q = q_(P); d = elip(q, (0, .01, .03), (.108, .105, .10)); d = smin(d, elip(q, (0, -.105, -.015), (.058, .072, .046)), .04); d = resta(d, tubo(q, [v(-.045, -.120, -.036), v(0, -.165, -.050), v(.045, -.120, -.036)], [.004, .006, .004]), .008); return d
    out.append(malla('perroc', ca, ch - .24, ch + .24, H * .8, mat('perro', attr=True), lambda P: mix(np.repeat(base_[None], len(P), 0), cla, paso(.02, -.03, np.minimum(elip(q_(P), (0, -.12, -.015), (.055, .07, .05)), np.sqrt((q_(P)[:, 0] / .7) ** 2 + (q_(P)[:, 1] + .09) ** 2 + ((q_(P)[:, 2] - .08) * .6) ** 2) - .03))[:, None]), M))
    for s in (-1, 1): out.append(malla('oreja', lambda P: elip(q_(P), (s * .108, .012, .02), (.020, .045, .075), rot(0, 0, s * 14)), ch - .24, ch + .24, H * .8, mat('oreja', hx('#7a4826'), .85, sheen=.3), None, M))
    for s in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('ojop', hx('#1a0f0a'), .08, coat=1)); c = ch + Rh @ v(s * .042, -.083, .045); o.matrix_world = M @ base(c, Rh[:, 0], Rh[:, 1], Rh[:, 2], .019); b = c + Rh @ v(.006, -.017, .008); bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8); o = bpy.context.object; o.data.materials.append(mat('brillo', emis=(1, 1, 1, 1), fuerza=2.2)); o.matrix_world = M @ base(b, Rh[:, 0], Rh[:, 1], Rh[:, 2], .0045)
    out.append(malla('nariz', lambda P: elip(q_(P), (0, -.176, .008), (.022, .016, .016)), ch - .25, ch + .2, H * .6, mat('ojop'), None, M)); out.append(malla('collar', lambda P: toro(P, (0, -.075, .385), .070, .013, (0, -.35, 1)), v(-.12, -.2, .3), v(.12, .06, .46), H * .7, mat('liga', hx('#d10a14'), .5), None, M)); return out


def torre(a, b, lado=.30, r=.022, m=None, paso_=.45):
    """Estructura de escenario (truss) de sección cuadrada entre a y b."""
    a, b = Vector(a), Vector(b); m = m or liso('#d5d2ca', .35, metal=.55); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); L = (b - a).length; n = max(2, round(L / paso_)); K = [(u * i + w * j) * lado / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in K: cil(a + k, b + k, r, m, n=10)
    for i in range(n):
        for q in range(4): cil(a + d * L * i / n + K[q], a + d * L * (i + 1) / n + K[(q + 1) % 4] if i % 2 == 0 else a + d * L * (i + 1) / n + K[q - 1], r * .5, m, n=6)
