"""Modelado por campos de distancia: volúmenes suaves, como de barro, convertidos en malla para Blender."""
import numpy as np, bpy, math
from mathutils import Matrix
from skimage.measure import marching_cubes

F = np.float32


def hx(h, a=1.0):
    """#rrggbb → lineal."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


def v(*a): return np.array(a, F)
def uni(a): a = np.asarray(a, F); return a / (np.linalg.norm(a) + 1e-9)
def mix(a, b, t): return a + (b - a) * t
def paso(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ── volúmenes ────────────────────────────────────────────────────────────────
def elip(P, c, r, R=None):
    q = P - np.asarray(c, F)
    if R is not None: q = q @ np.asarray(R, F)
    r = np.asarray(r, F); k0 = np.sqrt(((q / r) ** 2).sum(1)); k1 = np.sqrt(((q / (r * r)) ** 2).sum(1))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def esf(P, c, r): return np.sqrt(((P - np.asarray(c, F)) ** 2).sum(1)) - r


def caps(P, a, b, ra, rb=None, t=False):
    rb = ra if rb is None else rb
    a = np.asarray(a, F); d = np.asarray(b, F) - a; q = P - a
    h = np.clip(q @ d / (d @ d + 1e-9), 0, 1)
    s = np.sqrt(((q - h[:, None] * d) ** 2).sum(1)) - (ra + (rb - ra) * h)
    return (s, h) if t else s


def tubo(P, pts, rs, k=0):
    D = None
    for i in range(len(pts) - 1):
        d = caps(P, pts[i], pts[i + 1], rs[i], rs[i + 1]); D = d if D is None else (smin(D, d, k) if k else np.minimum(D, d))
    return D


def caja(P, c, h, r=.0, R=None):
    q = P - np.asarray(c, F)
    if R is not None: q = q @ np.asarray(R, F)
    q = np.abs(q) - (np.asarray(h, F) - r)
    return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - r


def toro(P, c, R, r, n=(0, 0, 1)):
    q = P - np.asarray(c, F); n = uni(n); h = q @ n; p = np.sqrt(np.maximum((q ** 2).sum(1) - h * h, 0)) - R
    return np.sqrt(p * p + h * h) - r


# ── uniones ──────────────────────────────────────────────────────────────────
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k): return -smin(-a, -b, k)
def resta(a, b, k=0.): return smax(a, -b, k)


# ── malla ────────────────────────────────────────────────────────────────────
def malla(nombre, f, lo, hi, h, mat, color=None, M=None, B=14):
    """Evalúa f solo cerca de la superficie y la convierte en malla suave; color(P)->(N,3) lineal opcional."""
    lo, hi = np.asarray(lo, F), np.asarray(hi, F); nb = np.maximum(np.ceil((hi - lo) / h / B).astype(int), 1); n = nb * B + 1
    V = np.empty(tuple(n), F); ej = [np.arange(m) for m in nb]; I = np.stack(np.meshgrid(*ej, indexing='ij'), -1).reshape(-1, 3)
    C = lo + (I * B + B / 2) * h; d = f(C.astype(F)); cerca = np.abs(d) < B * h * 1.55; o = np.arange(B + 1)
    off = np.stack(np.meshgrid(o, o, o, indexing='ij'), -1).reshape(-1, 3)
    for j in np.nonzero(~cerca)[0]:
        x, y, z = I[j] * B; V[x:x + B + 1, y:y + B + 1, z:z + B + 1] = d[j]
    J = np.nonzero(cerca)[0]
    for a in range(0, len(J), 48):
        G = J[a:a + 48]; P = (lo + ((I[G] * B)[:, None] + off[None]).reshape(-1, 3) * h).astype(F); D = f(P).reshape(len(G), B + 1, B + 1, B + 1)
        for m, j in enumerate(G):
            x, y, z = I[j] * B; V[x:x + B + 1, y:y + B + 1, z:z + B + 1] = D[m]
    vs, fs, _, _ = marching_cubes(V, 0.0, gradient_direction='ascent')
    P = (lo + vs * h).astype(F)
    me = bpy.data.meshes.new(nombre); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(fs.size); me.loops.foreach_set('vertex_index', fs.astype(np.int32).ravel())
    me.polygons.add(len(fs)); me.polygons.foreach_set('loop_start', np.arange(0, fs.size, 3, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(fs), bool))
    if color is not None:
        c = np.ones((len(P), 4), F); c[:, :3] = color(P); at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', c.ravel())
    me.materials.append(mat); ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob)
    if M is not None: ob.matrix_world = M
    return ob


def rejilla(nombre, X, UV, mat, M=None, suave=True):
    """X: (m,n,3) → malla de cuadros con UV."""
    m, n = X.shape[:2]; i = np.arange(m * n).reshape(m, n); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(nombre); me.from_pydata(X.reshape(-1, 3).tolist(), [], q.tolist())
    uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.asarray(UV, F).reshape(-1, 2)[q.ravel()].ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(q), suave)); me.materials.append(mat)
    ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob)
    if M is not None: ob.matrix_world = M
    return ob


# ── materiales ───────────────────────────────────────────────────────────────
_M = {}


def mat(nombre, color=(.8, .8, .8, 1), rug=.6, attr=False, sss=0, sheen=0, coat=0, metal=0, emis=None, fuerza=1, grano=0, esc=200, var=0, escvar=6, trans=0, img=None):
    """Material con textura hecha a mano: grano (relieve fino) y var (variación de tono)."""
    if nombre in _M: return _M[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rug
    b.inputs['Metallic'].default_value = metal; col = None
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); t.extension = 'CLIP'; col = t.outputs['Color']; L.new(t.outputs['Alpha'], b.inputs['Alpha'])
    elif attr:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'; col = a.outputs['Color']
    b.inputs['Base Color'].default_value = color
    if var or grano: tc = N.new('ShaderNodeTexCoord')
    if var:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escvar; n.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n.inputs['Vector'])
        h = N.new('ShaderNodeHueSaturation'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
        mr.inputs['To Min'].default_value = 1 - var; mr.inputs['To Max'].default_value = 1 + var; L.new(n.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], h.inputs['Value'])
        if col: L.new(col, h.inputs['Color'])
        else: h.inputs['Color'].default_value = color
        col = h.outputs['Color']
    if col: L.new(col, b.inputs['Base Color'])
    if grano:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], n.inputs['Vector'])
        bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = min(grano, 1); bu.inputs['Distance'].default_value = .004; L.new(n.outputs['Fac'], bu.inputs['Height']); L.new(bu.outputs['Normal'], b.inputs['Normal'])
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .32, .16); b.inputs['Subsurface Scale'].default_value = .018
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = 1.2
    if emis: b.inputs['Emission Color'].default_value = emis; b.inputs['Emission Strength'].default_value = fuerza
    _M[nombre] = m; return m


def mat_ojo(nombre, iris):
    """Ojo: el eje +Z local mira al frente; iris con borde oscuro y pupila."""
    if nombre in _M: return _M[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Object'], s.inputs[0]); L.new(s.outputs['Z'], r.inputs['Fac'])
    e = r.color_ramp.elements; osc = tuple(c * .22 for c in iris[:3]) + (1,); cla = tuple(min(1, c * 1.9) for c in iris[:3]) + (1,)
    e[0].position = 0; e[0].color = hx('#f3ece2'); e[1].position = 1; e[1].color = (.004, .003, .003, 1)
    for p, c in ((.796, hx('#f3ece2')), (.812, osc), (.85, iris), (.925, cla), (.938, (.004, .003, .003, 1))): x = e.new(p); x.color = c
    L.new(r.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .03
    _M[nombre] = m; return m


def base(o, x=None, y=None, z=None, esc=1):
    """Matriz 4×4 a partir de origen y ejes."""
    M = Matrix.Identity(4)
    for j, e in enumerate((x, y, z)):
        for i in range(3): M[i][j] = float(e[i]) * esc
    for i in range(3): M[i][3] = float(o[i])
    return M


def rot(yaw=0, pitch=0, roll=0):
    """Grados. yaw: gira hacia la izquierda del personaje (+X); pitch: + mira abajo; roll: + ladea a su izquierda."""
    a, b, c = map(math.radians, (yaw, pitch, roll))
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Ry = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]]); return (Rz @ Rx @ Ry).astype(F)


def ik(a, c, l1, l2, polo):
    """Articulación intermedia de dos huesos entre a y c, doblando hacia polo; devuelve (medio, fin alcanzable)."""
    a, c = np.asarray(a, F), np.asarray(c, F); d = c - a; L = np.linalg.norm(d); m = (l1 + l2) * .995
    if L > m: c = a + d / L * m; d = c - a; L = m
    u = d / L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); p = np.asarray(polo, F); p = uni(p - (p @ u) * u)
    return a + u * x + p * h, c
