"""Geometría: contornos de la tipografía de marca -> sólidos, tubos de fibra y focos."""
import os
import math
import numpy as np
import bpy
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "BebasNeue.ttf")


class _Flat(BasePen):
    def __init__(self, gs, n=14):
        super().__init__(gs)
        self.rings, self.n = [], n

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _qCurveToOne(self, c, p):
        a = self.cur[-1]
        for i in range(1, self.n + 1):
            t = i / self.n
            self.cur.append(tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * c[k] + t * t * p[k] for k in (0, 1)))

    def _curveToOne(self, c1, c2, p):
        a = self.cur[-1]
        for i in range(1, self.n + 1):
            t = i / self.n
            u = 1 - t
            self.cur.append(tuple(u**3 * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t**3 * p[k] for k in (0, 1)))

    def _closePath(self):
        self.rings.append(self.cur)

    _endPath = _closePath


_font = None


def glyph(ch, height=10.0, font=FONT):
    """Polígono shapely del carácter, con la altura dada, y su avance."""
    global _font
    if _font is None:
        _font = TTFont(font)
    gs = _font.getGlyphSet()
    name = _font.getBestCmap()[ord(ch)]
    pen = _Flat(gs)
    gs[name].draw(pen)
    capH = _font["OS/2"].sCapHeight or 1400
    s = height / capH
    out = Polygon()
    for r in sorted((Polygon([(x * s, y * s) for x, y in r]).buffer(0) for r in pen.rings), key=lambda p: -p.area):
        out = out.difference(r) if out.contains(r.representative_point()) else out.union(r)
    return out, gs[name].width * s


def move(poly, dx, dy):
    from shapely.affinity import translate
    return translate(poly, dx, dy)


def stacked(rows, height=10.0, gap=0.55, track=0.0, z0=0.0):
    """Cifras apiladas en dos renglones, centradas en x. Regresa [(char, polígono en (x,z))]."""
    res = []
    n = len(rows)
    for i, row in enumerate(rows):
        gl = [glyph(c, height) for c in row]
        w = sum(a for _, a in gl) + track * (len(row) - 1)
        x = -w / 2
        z = z0 + (n - 1 - i) * (height + gap)
        for c, (p, a) in zip(row, gl):
            res.append((c, move(p, x, z)))
            x += a + track
    return res


def polys(p):
    if p.is_empty:
        return []
    return [p] if p.geom_type == "Polygon" else [g for g in p.geoms if g.geom_type == "Polygon"]


def rings(p):
    out = []
    for q in polys(p):
        out.append(np.array(q.exterior.coords)[:-1])
        out += [np.array(i.coords)[:-1] for i in q.interiors]
    return out


def link(ob, mat=None):
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    return ob


def extrude(name, poly, y0, y1, mat, bevel=0.0, bres=3, smooth=35):
    """Extruye un polígono del plano (x,z) entre y0 (frente) y y1 (fondo), con bisel."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    d = abs(y1 - y0)
    cu.extrude = max(d / 2 - bevel, 0.0)
    cu.bevel_depth = bevel
    cu.bevel_resolution = bres
    if bevel:
        poly = poly.buffer(-bevel, join_style=2, mitre_limit=2)
    for r in rings(poly.simplify(0.012)):
        sp = cu.splines.new("POLY")
        sp.points.add(len(r) - 1)
        sp.points.foreach_set("co", np.c_[r[:, 0], r[:, 1], np.zeros(len(r)), np.ones(len(r))].ravel())
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name + "_c", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(smooth))
    ob = bpy.data.objects.new(name, me)
    link(ob, mat)
    # plano local XY -> mundo XZ; el frente mira a -Y (hacia la cámara)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.location = (0, (y0 + y1) / 2, 0)
    return ob


def tube(name, pts, r, mat, seg=8, closed=False, s0=0.0, extra=0.0):
    """Tubo alrededor de una polilínea 3D con atributo 's' (longitud de arco) para los pulsos de luz."""
    P = np.asarray(pts, float)
    n = len(P)
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ref = np.where(np.abs(T[:, 2:3]) > 0.9, [[0, 1.0, 0]], [[0, 0, 1.0]])
    B = np.cross(T, ref)
    B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9
    N = np.cross(B, T)
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(d)] + s0
    a = np.arange(seg) / seg * 2 * math.pi
    V = P[:, None] + r * (np.cos(a)[None, :, None] * B[:, None] + np.sin(a)[None, :, None] * N[:, None])
    V = V.reshape(-1, 3)
    m = n if closed else n - 1
    i = np.arange(m)[:, None]
    j = np.arange(seg)[None]
    i2, j2 = (i + 1) % n, (j + 1) % seg
    F = np.stack([i * seg + j, i2 * seg + j, i2 * seg + j2, i * seg + j2], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F)) * 4)
    at = me.attributes.new("s", "FLOAT", "POINT")
    at.data.foreach_set("value", np.repeat(s, seg))
    at = me.attributes.new("n", "FLOAT", "POINT")
    at.data.foreach_set("value", np.repeat((s - s0) / max(s[-1] - s0, 1e-6), seg))
    at = me.attributes.new("k", "FLOAT", "POINT")
    at.data.foreach_set("value", np.full(len(V), extra))
    me.update()
    me.validate()
    me.shade_smooth()
    return link(bpy.data.objects.new(name, me), mat)


def bulb_grid(poly, step, margin):
    """Retícula de focos dentro de la cifra: filas paralelas al contorno, como un letrero de marquesina."""
    out = []
    d = margin
    while True:
        q = poly.buffer(-d, join_style=1)
        rs = [r for r in rings(q)]
        if not rs:
            break
        for r in rs:
            ls = LineString(np.vstack([r, r[:1]]))
            if ls.length < step * 1.5:
                continue
            n = max(3, round(ls.length / step))
            for i in range(n):
                c = ls.interpolate(i / n, normalized=True)
                if all((c.x - x) ** 2 + (c.y - y) ** 2 > (step * 0.72) ** 2 for x, y in out[-400:]):
                    out.append((c.x, c.y))
        d += step
    return np.array(out)


def sample_poly(poly, n, seed=1):
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = poly.bounds
    from shapely import contains_xy
    out = np.zeros((0, 2))
    while len(out) < n:
        c = rng.uniform((x0, y0), (x1, y1), (n * 3, 2))
        out = np.vstack([out, c[contains_xy(poly, c[:, 0], c[:, 1])]])
    return out[:n]
