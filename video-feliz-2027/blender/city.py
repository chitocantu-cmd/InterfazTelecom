"""Ciudad nocturna con guiños a Monterrey y a lo que hace Interfaz: se enciende con una ola de luz."""
import math as M
import numpy as np
import bpy
import geo
import mats
from mats import RED, GOLD, BLUE
from world import val, V

rng = np.random.default_rng(27)


def mesh(name, verts, faces, mat, uv=None, attrs=None):
    me = bpy.data.meshes.new(name)
    v, f = np.asarray(verts, float), np.asarray(faces, int)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(len(f)) * f.shape[1])
    if uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, float).ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, float)
        if a.ndim == 1:
            me.attributes.new(k, "FLOAT", "FACE").data.foreach_set("value", a)
        else:
            me.attributes.new(k, "FLOAT_COLOR", "FACE").data.foreach_set("color", np.c_[a, np.ones(len(a))].ravel())
    me.update()
    me.validate()
    return geo.link(bpy.data.objects.new(name, me), mat)


class Boxes:
    """Acumula cajas en una sola malla con UV en unidades de mundo."""

    def __init__(self):
        self.v, self.f, self.uv, self.bid, self.col = [], [], [], [], []

    def add(self, cx, cy, w, d, z0, z1, bid=0.0, col=(1, 1, 1)):
        n = len(self.v) * 8
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        self.v.append([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        h = z1 - z0
        for (a, b, c, e), L in (((0, 1, 5, 4), w), ((1, 2, 6, 5), d), ((2, 3, 7, 6), w), ((3, 0, 4, 7), d)):
            self.f.append((n + a, n + b, n + c, n + e))
            q = 1.0 / float(np.clip((cy - 40) / 120, 1.0, 3.4))   # ventanas más grandes a lo lejos: no centellean
            self.uv.append([(0, 0), (L * q, 0), (L * q, h * q), (0, h * q)])
        self.f.append((n + 4, n + 5, n + 6, n + 7))
        self.uv.append([(-9, -9)] * 4)
        self.bid += [bid] * 5
        self.col += [col] * 5

    def build(self, name, mat):
        return mesh(name, np.concatenate(self.v), self.f, mat, np.concatenate(self.uv), {"bid": self.bid, "col": np.array(self.col)})


def reveal(nt, soft=26.0):
    """0->1 cuando la ola de luz (city_wave, en y) pasa por el punto; más un destello en el frente."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], s.inputs[0])
    d = mats.math(nt, "SUBTRACT", val(nt, "city_wave", 9999.0), s.outputs[1])
    on = mats.math(nt, "DIVIDE", d, soft, clamp=True)
    fr = mats.math(nt, "POWER", 2.718, mats.math(nt, "MULTIPLY", -1.0, mats.math(nt, "POWER", mats.math(nt, "DIVIDE", mats.math(nt, "ABSOLUTE", mats.math(nt, "SUBTRACT", d, soft)), 16.0), 2.0)))
    return mats.math(nt, "ADD", on, mats.math(nt, "MULTIPLY", fr, 1.6)), s


def window_mat():
    m, nt, out = mats.new("fachada")
    b = mats.pbsdf(nt, Base_Color=(0.010, 0.006, 0.014, 1), Roughness=0.12)
    b.inputs["Specular IOR Level"].default_value = 0.8
    uv = nt.nodes.new("ShaderNodeUVMap")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], s.inputs[0])
    bid = mats.attr(nt, "bid").outputs["Fac"]
    U = mats.math(nt, "DIVIDE", s.outputs[0], 0.95)
    W = mats.math(nt, "DIVIDE", s.outputs[1], 1.35)
    cu, cv = mats.math(nt, "FLOOR", U), mats.math(nt, "FLOOR", W)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(cu, comb.inputs[0])
    nt.links.new(cv, comb.inputs[1])
    nt.links.new(mats.math(nt, "MULTIPLY", bid, 91.7), comb.inputs[2])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    nt.links.new(comb.outputs[0], wn.inputs[0])
    fu, fv = mats.math(nt, "FRACT", U), mats.math(nt, "FRACT", W)

    def band(x, a, b_):
        return mats.math(nt, "MULTIPLY", mats.math(nt, "GREATER_THAN", x, a), mats.math(nt, "LESS_THAN", x, b_))
    win = mats.math(nt, "MULTIPLY", band(fu, 0.14, 0.86), band(fv, 0.22, 0.80))
    win = mats.math(nt, "MULTIPLY", win, mats.math(nt, "GREATER_THAN", s.outputs[1], 0.0))
    r = wn.outputs[0]
    lit = mats.math(nt, "GREATER_THAN", r, mats.math(nt, "MULTIPLY_ADD", bid, 0.42, 0.34))
    lvl = mats.math(nt, "MULTIPLY_ADD", mats.math(nt, "FRACT", mats.math(nt, "MULTIPLY", r, 17.3)), 1.5, 0.35)
    rv, _ = reveal(nt)
    # unas pocas ventanas ya encendidas antes de la ola
    base = mats.math(nt, "MULTIPLY", mats.math(nt, "GREATER_THAN", r, 0.955), 0.35)
    e = mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", win, lvl), mats.math(nt, "ADD", mats.math(nt, "MULTIPLY", lit, rv), base))
    e = mats.math(nt, "MULTIPLY", e, val(nt, "city", 2.4))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (1.0, 0.42, 0.10, 1)
    el[1].position, el[1].color = 0.45, (1.0, 0.60, 0.24, 1)
    for p, c in ((0.74, (1.0, 0.25, 0.05, 1)), (0.88, (1.0, 0.03, 0.03, 1)), (0.955, (0.10, 0.35, 1.0, 1))):
        n = el.new(p)
        n.color = c
    nt.links.new(mats.math(nt, "FRACT", mats.math(nt, "MULTIPLY", r, 7.77)), ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Emission Color"])
    nt.links.new(e, b.inputs["Emission Strength"])
    nt.links.new(mats.haze(nt, b.outputs[0]), out.inputs[0])
    return m


def strip_mat():
    """Luces de remate y de calle: color por cara, encendidas por la ola y con pulsos que viajan en y."""
    m, nt, out = mats.new("tiras")
    em = nt.nodes.new("ShaderNodeEmission")
    a = mats.attr(nt, "col")
    rv, s = reveal(nt)
    p = mats.math(nt, "SINE", mats.math(nt, "SUBTRACT", mats.math(nt, "MULTIPLY", s.outputs[1], 0.16), val(nt, "pulse", 0.0)))
    p = mats.math(nt, "MULTIPLY_ADD", mats.math(nt, "POWER", mats.math(nt, "MAXIMUM", p, 0.0), 8.0), 5.0, 1.0)
    nt.links.new(a.outputs["Color"], em.inputs[0])
    nt.links.new(mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", rv, p), val(nt, "strips", 3.0)), em.inputs[1])
    nt.links.new(mats.haze(nt, em.outputs[0], 900.0), out.inputs[0])
    return m


def screen_mat(name, cols, rows, mode):
    """Videowall / pantalla LED: ecualizador en rojo y oro, como las barras del logotipo."""
    m, nt, out = mats.new(name)
    em = nt.nodes.new("ShaderNodeEmission")
    uv = nt.nodes.new("ShaderNodeUVMap")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], s.inputs[0])
    U, W = mats.math(nt, "MULTIPLY", s.outputs[0], cols), mats.math(nt, "MULTIPLY", s.outputs[1], rows)
    cu, cv = mats.math(nt, "FLOOR", U), mats.math(nt, "FLOOR", W)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mats.math(nt, "MULTIPLY", cu, 0.83), comb.inputs[0])
    nt.links.new(val(nt, "eqtime", 0.0), comb.inputs[1])
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 1.0
    no.inputs["Detail"].default_value = 1.0
    nt.links.new(comb.outputs[0], no.inputs["Vector"])
    lvl = mats.math(nt, "MULTIPLY_ADD", no.outputs[0], 2.6, -0.75, clamp=True)
    h = mats.math(nt, "DIVIDE", cv, rows)
    on = mats.math(nt, "LESS_THAN", h, lvl)
    peak = mats.math(nt, "COMPARE", h, mats.math(nt, "ADD", lvl, 1.6 / rows), 0.55 / rows)
    fu, fv = mats.math(nt, "FRACT", U), mats.math(nt, "FRACT", W)
    cell = mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", mats.math(nt, "GREATER_THAN", fu, 0.2), mats.math(nt, "GREATER_THAN", fv, 0.22)), mats.math(nt, "MAXIMUM", on, peak))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (1.0, 0.003, 0.008, 1), (1.0, 0.50, 0.08, 1)
    nt.links.new(h, ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0])
    rv, _ = reveal(nt)
    nt.links.new(mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY_ADD", cell, 1.9, 0.03), rv), em.inputs[1])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def beam_mat():
    m, nt, out = mats.new("haz")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    a, k = mats.attr(nt, "s"), mats.attr(nt, "col")
    fall = mats.math(nt, "POWER", mats.math(nt, "SUBTRACT", 1.0, a.outputs["Fac"], clamp=True), 1.6)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    edge = mats.math(nt, "POWER", mats.math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"], clamp=True), 1.5)
    rv, _ = reveal(nt)
    nt.links.new(k.outputs["Color"], em.inputs[0])
    nt.links.new(mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", fall, edge), mats.math(nt, "MULTIPLY", rv, 0.75)), em.inputs[1])
    nt.links.new(mats.add_shader(nt, tr.outputs[0], em.outputs[0]), out.inputs[0])
    return m


def beam(name, base, L, r, mat, col, tilt):
    n = 24
    a = np.arange(n) / n * 2 * M.pi
    v = np.r_[np.c_[np.cos(a) * r * 0.06, np.sin(a) * r * 0.06, np.zeros(n)], np.c_[np.cos(a) * r, np.sin(a) * r, np.full(n, L)]]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = mesh(name, v, f, mat, attrs={"col": np.tile(col, (n, 1))})
    ob.data.attributes.new("s", "FLOAT", "POINT").data.foreach_set("value", np.r_[np.zeros(n), np.ones(n)])
    ob.data.shade_smooth()
    ob.location = base
    ob.rotation_euler = tilt
    ob.visible_glossy = True
    return ob


def quad(name, c, w, h, mat, face="-y"):
    x, y, z = c
    if face == "-y":
        v = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)]
    elif face == "+x":
        v = [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)]
    else:
        v = [(x, y + w / 2, z), (x, y - w / 2, z), (x, y - w / 2, z + h), (x, y + w / 2, z + h)]
    return mesh(name, v, [(0, 1, 2, 3)], mat, [[(0, 0), (1, 0), (1, 1), (0, 1)]])


def cerro():
    """Silueta del Cerro de la Silla: Antena y Norte a la izquierda, la montura, Sur y La Virgen a la derecha."""
    n, k = 700, 34
    from scipy.interpolate import PchipInterpolator
    x = np.linspace(-1500, 1500, n)
    # perfil trazado a mano: Pico Antena, Pico Norte, la montura, Pico Sur y La Virgen
    pf = np.array([(-1500, .05), (-1150, .13), (-900, .20), (-720, .30), (-580, .42), (-480, .55), (-405, .70), (-352, .83), (-330, .845),
                   (-300, .80), (-262, .83), (-222, .955), (-196, 1.0), (-176, .985), (-140, .87), (-95, .74), (-45, .665), (5, .64), (50, .66),
                   (95, .74), (138, .87), (168, .945), (186, .935), (222, .84), (262, .79), (300, .815), (326, .80), (380, .66), (450, .52),
                   (560, .39), (700, .28), (900, .18), (1150, .11), (1500, .05)])
    prof = PchipInterpolator(pf[:, 0], pf[:, 1])(x) * 330
    r = np.random.default_rng(5)
    ph = r.random(9) * 6.28
    rough = sum(np.sin(x * 0.017 * 1.9**i + ph[i]) * 8.5 / 1.62**i for i in range(8))
    prof = prof + rough * np.clip(prof / 200, 0.1, 1)
    V_, F = [], []
    for j in range(k):
        t = j / (k - 1)
        # laderas: la cresta atrás, contrafuertes hacia la cámara
        rid = sum(np.abs(np.sin(x * 0.012 * 1.7**i + ph[-i - 1] + t * 3.2 * (i % 3 - 1))) * 74 / 1.55**i for i in range(6)) - 60
        z = prof * (1 - t) ** 1.15 + rid * t * (1 - t) * 1.3
        V_.append(np.c_[x, np.full(n, 1700 - 520 * t) + rid * 0.6 * t, z - 4])
    for j in range(k - 1):
        for i in range(n - 1):
            a = j * n + i
            F.append((a + n, a + n + 1, a + 1, a))
    m, nt, out = mats.new("cerro")
    em = nt.nodes.new("ShaderNodeEmission")
    ge = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-0.62, -0.42, 0.66)
    nt.links.new(ge.outputs["Normal"], dot.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.15, (0.010, 0.001, 0.010, 1)
    e[1].position, e[1].color = 1.0, (0.24, 0.012, 0.022, 1)
    nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(val(nt, "cerro", 1.0), em.inputs[1])
    nt.links.new(em.outputs[0], out.inputs[0])
    ob = mesh("cerro", np.concatenate(V_) * [1.45, 1, 1.9], F, m)
    ob.data.shade_smooth()
    # antenas en la cima, como en el cerro real
    red = mats.emit("faro", (1.0, 0.01, 0.01), 14)
    ia = int(np.argmin(abs(x + 335)))
    for dx, h in ((-6, 26), (4, 34), (13, 22)):
        zt = prof[ia]
        geo.tube("ant", [(x[ia] * 1.45 + dx, 1690, zt * 1.9 - 10), (x[ia] * 1.45 + dx, 1690, zt * 1.9 + h)], 0.8, m)
        s = bpy.data.meshes.new("f")
        P = np.array([(x[ia] * 1.45 + dx, 1690, zt * 1.9 + h)])
        from world import instances
        instances("faro", P, 2.4, red, {})
    return ob


def build(landmarks=True):
    wm, sm = window_mat(), strip_mat()
    B, S = Boxes(), Boxes()
    GOLDc, REDc, BLUEc, WHITEc = (1.0, 0.42, 0.09), (1.0, 0.01, 0.015), (0.03, 0.25, 1.0), (1.0, 0.72, 0.45)
    pal = [GOLDc, REDc, GOLDc, REDc, BLUEc, WHITEc]
    placed = []

    def tower(cx, cy, w, d, h, crown=None, setback=True):
        bid = float(rng.random())
        c = pal[rng.integers(len(pal))] if crown is None else crown
        if setback and h > 34 and rng.random() < 0.6:
            h1 = h * rng.uniform(0.62, 0.8)
            B.add(cx, cy, w, d, 0, h1, bid)
            B.add(cx, cy, w * 0.68, d * 0.68, h1, h, bid)
            S.add(cx, cy, w + 0.2, d + 0.2, h1, h1 + 0.28, col=c)
            tw, td = w * 0.68, d * 0.68
        else:
            B.add(cx, cy, w, d, 0, h, bid)
            tw, td = w, d
        S.add(cx, cy, tw + 0.2, td + 0.2, h, h + 0.34, col=c)
        if rng.random() < 0.35:
            for sx in (-1, 1):
                S.add(cx + sx * tw / 2, cy - td / 2, 0.22, 0.22, 0 if tw == w else h * 0.8, h, col=c)
        if h > 58:
            S.add(cx, cy, 0.3, 0.3, h, h + 13, col=REDc)
        placed.append((cx, cy, w, d, h))

    # avenida central (|x| < 13) flanqueada por torres que crecen con la distancia
    for row in range(22):
        y = 52 + row * 21 + rng.uniform(-2, 2)
        for side in (-1, 1):
            if side == -1 and 148 < y < 246:
                continue        # plaza del evento
            x = 14.5
            for lane in range(6):
                w, d = rng.uniform(9, 15), rng.uniform(11, 17)
                h = rng.uniform(11, 24) + lane * rng.uniform(2, 9) + (row / 21) * rng.uniform(10, 42)
                if lane == 0 and row < 3:
                    h = rng.uniform(9, 16)
                tower(side * (x + w / 2), y, w, d, h)
                x += w + rng.uniform(2.5, 6)
    # remate de la avenida: tres torres altas (perfil de San Pedro / centro de Monterrey)
    for cx, cy, w, h, c in ((-10, 560, 24, 150, REDc), (22, 590, 22, 190, GOLDc), (-44, 600, 26, 118, BLUEc), (58, 570, 24, 126, REDc)):
        tower(cx, cy, w, w, h, crown=c)
    B.build("edificios", wm)

    # fibra bajo la avenida: líneas de luz que alimentan cada edificio
    for x, c in ((-7.5, REDc), (-6.9, GOLDc), (0.0, WHITEc), (6.9, GOLDc), (7.5, REDc), (-0.5, BLUEc)):
        S.add(x, 330, 0.16, 640, 0.0, 0.07, col=c)
    for row in range(26):
        y = 46 + row * 21
        S.add(0, y, 26, 0.12, 0.0, 0.06, col=GOLDc if row % 3 else BLUEc)
    S.build("tiras", sm)

    if landmarks:
        props(sm, REDc, GOLDc, BLUEc, WHITEc)
    cerro()
    return placed


def props(sm, R, G, Bl, W_):
    steel = mats.simple("acero", (0.10, 0.085, 0.09), 1.0, 0.32)
    dark = mats.simple("negro", (0.012, 0.010, 0.014), 0.0, 0.25, Coat_Weight=0.6)
    white = mats.simple("lona", (0.6, 0.5, 0.45), 0.0, 0.5)
    white.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.45, 0.18, 1)
    white.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.38
    eq = screen_mat("videowall", 14, 22, "eq")
    eq2 = screen_mat("led", 26, 13, "eq")

    # 1) videowall en una torre (izquierda) y marco
    fr = Boxes()
    fr.add(-14.2, 118, 1.0, 19, 6.2, 33.8)
    fr.build("marco", dark)
    quad("videowall", (-13.65, 118, 7), 17.2, 26, eq, "+x")

    # 2) torre de telecomunicaciones con anillos de señal (derecha)
    def lattice(cx, cy, z0, h, w0, w1):
        P = [np.array([(cx + sx * w0, cy + sy * w0, z0), (cx + sx * w1, cy + sy * w1, z0 + h)]) for sx in (-1, 1) for sy in (-1, 1)]
        for p in P:
            geo.tube("mast", p, 0.16, steel, 6)
        k = 11
        for i in range(k):
            t0, t1 = i / k, (i + 1) / k
            c = [(P[a][0] * (1 - t0) + P[a][1] * t0, P[a][0] * (1 - t1) + P[a][1] * t1) for a in (0, 1, 3, 2)]
            for a in range(4):
                q = (a + 1) % 4
                geo.tube("mx", [c[a][0], c[q][1]], 0.07, steel, 5)
                geo.tube("mh", [c[a][0], c[q][0]], 0.07, steel, 5)
        return z0 + h
    zt = lattice(17.5, 150, 0, 46, 2.6, 0.7)
    s = Boxes()
    for z in (zt, zt * 0.66, zt * 0.36):
        s.add(17.5, 150, 1.0, 1.0, z, z + 0.8, col=R)
    s.add(17.5, 150, 0.35, 0.35, zt, zt + 9, col=R)
    s.build("balizas", sm)
    dish = bpy.data.meshes.new("d")
    a = np.linspace(0, 2 * M.pi, 28, endpoint=False)
    for z, yaw in ((34, 0.5), (38.5, -0.6), (29.5, 0.0)):
        rr = np.linspace(0, 1.9, 6)
        v = np.array([(17.5 - 1.9 + 0.22 * q * q - 1.0, 150 - 1.2 + q * M.cos(t) + yaw, z + q * M.sin(t)) for q in rr for t in a])
        f = [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(5) for j in range(28)]
        o = mesh("plato", v, f, white)
        o.data.shade_smooth()

    # 3) plaza: escenario con truss, pantalla LED, arreglos lineales, haces y carpas
    sx, sy = -25, 226
    b = Boxes()
    b.add(sx, sy, 27, 12, 0, 1.7)
    b.build("tarima", dark)
    quad("led", (sx, sy - 1.5, 3.0), 17, 9.6, eq2, "-y")
    quad("led2", (sx + 13.6, sy, 3.0), 10, 9.6, eq2, "+x")
    for x in (sx - 13, sx + 13):
        for y in (sy - 5.6, sy + 5.6):
            for dx, dy in ((-.35, -.35), (.35, -.35), (.35, .35), (-.35, .35)):
                geo.tube("tr", [(x + dx, y + dy, 0), (x + dx, y + dy, 17)], 0.08, steel, 5)
            for i in range(12):
                geo.tube("trx", [(x - .35, y - .35, i * 1.4), (x + .35, y - .35, (i + 1) * 1.4)], 0.045, steel, 4)
    for y in (sy - 5.6, sy + 5.6):
        for dz in (16.2, 17.0):
            geo.tube("tb", [(sx - 13, y, dz), (sx + 13, y, dz)], 0.09, steel, 5)
        for i in range(18):
            geo.tube("tz", [(sx - 13 + i * 1.44, y, 16.2 + .8 * (i % 2)), (sx - 13 + (i + 1) * 1.44, y, 17 - .8 * (i % 2))], 0.05, steel, 4)
    la = Boxes()
    for x in (sx - 10.4, sx + 10.4):
        for i in range(8):
            la.add(x, sy - 6.3 - 0.05 * i * i * 0.4, 2.3, 1.0, 14.6 - i * 1.02, 15.5 - i * 1.02)
    la.build("line_array", dark)
    bm = beam_mat()
    cols = [R, G, Bl, G, R, Bl, G, R]
    for i in range(8):
        x = sx - 11 + i * 3.15
        o = beam(f"haz{i}", (x, sy - 5.6, 16.6), 60, 5.0, bm, cols[i], (0.28, (i - 3.5) * 0.13, 0))
        o["i"] = i
    # carpas tipo árabe
    for i, (cx, cy) in enumerate(((-20, 166), (-32, 163), (-44, 166))):
        v = [(cx - 5, cy - 5, 4), (cx + 5, cy - 5, 4), (cx + 5, cy + 5, 4), (cx - 5, cy + 5, 4)]
        ring = []
        for t in np.linspace(0, 1, 9):
            r = 5 * (1 - t) ** 1.0
            z = 4 + 6.5 * t**2.1
            ring.append([(cx + r * sgx, cy + r * sgy, z) for sgx, sgy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        vv = np.array(ring).reshape(-1, 3)
        f = [(j * 4 + k, j * 4 + (k + 1) % 4, (j + 1) * 4 + (k + 1) % 4, (j + 1) * 4 + k) for j in range(8) for k in range(4)]
        mesh("carpa", vv, f, white)
        for p in v:
            geo.tube("poste", [(p[0], p[1], 0), p], 0.12, steel, 6)

    # 4) cámara de videovigilancia en primer plano (derecha de la avenida)
    cx, cy, cz = 8.6, 84, 15.5
    geo.tube("poste", [(cx + 2.6, cy, 0), (cx + 2.6, cy, cz + 1.4)], 0.22, dark, 12)
    geo.tube("brazo", [(cx + 2.6, cy, cz + 1.2), (cx + 0.4, cy, cz + 1.2)], 0.16, dark, 10)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=2.5, location=(cx, cy - 0.2, cz + 0.5), rotation=(M.pi / 2 + 0.28, 0, -0.35))
    body = bpy.context.object
    body.data.materials.append(white)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.5, depth=2.62, location=(cx, cy - 0.2, cz + 0.5), rotation=(M.pi / 2 + 0.28, 0, -0.35))
    bpy.context.object.data.materials.append(dark)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.05, location=(cx - 0.47, cy - 1.46, cz + 0.13), rotation=(M.pi / 2 + 0.28, 0, -0.35))
    bpy.context.object.data.materials.append(mats.emit("anillo", (1.0, 0.02, 0.02), 9))


def skyline():
    """Ciudad lejana y baja para el amanecer del cierre, con el Cerro de la Silla al fondo."""
    r = np.random.default_rng(81)
    wm = window_mat()
    B = Boxes()
    for i in range(330):
        x = r.normal(0, 300)
        y = r.uniform(620, 980)
        h = r.uniform(5, 20) + 34 * np.exp(-((x - 60) / 130) ** 2) * r.random() ** 2
        w = r.uniform(9, 20)
        B.add(x, y, w, w, 0, h, float(r.random()))
    for x, h in ((-150, 52), (84, 74), (118, 58), (30, 48), (190, 44)):
        B.add(x, 700, 13, 13, 0, h, float(r.random()))
    B.build("lejos", wm)
    before = set(bpy.data.objects)
    cerro()
    for o in set(bpy.data.objects) - before:
        o.scale = (0.80, 1, 0.62)
