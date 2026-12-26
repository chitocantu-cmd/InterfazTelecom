"""2026 en fibra óptica, dígitos de la cuenta regresiva y logotipo oficial en 3D."""
import json
import math as M
import os
import numpy as np
import bpy
from shapely.geometry import Polygon
from shapely.ops import unary_union
import geo
import mats
from mats import RED, GOLD, BLUE
from world import H, Z0, V, val, setv

HERE = os.path.dirname(os.path.abspath(__file__))


def dissolve(nt, shader, out, name):
    """Desintegración: umbral de ruido con borde incandescente; de ahí nacen las partículas."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 0.85
    no.inputs["Detail"].default_value = 5
    no.inputs["Roughness"].default_value = 0.72
    nt.links.new(g.outputs["Position"], no.inputs["Vector"])
    n = mats.math(nt, "MULTIPLY_ADD", no.outputs[0], 1.7, -0.35)
    d = mats.math(nt, "SUBTRACT", n, val(nt, name, -1.0))
    solid = mats.math(nt, "GREATER_THAN", d, 0.0)
    rim = mats.math(nt, "MULTIPLY", mats.math(nt, "LESS_THAN", d, 0.028), 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.36, 0.06, 1)
    em.inputs[1].default_value = 5.0
    m1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rim, m1.inputs[0])
    nt.links.new(shader, m1.inputs[1])
    nt.links.new(em.outputs[0], m1.inputs[2])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(solid, m2.inputs[0])
    nt.links.new(tr.outputs[0], m2.inputs[1])
    nt.links.new(m1.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs[0])


def body_mat(name, base, tint, gain, dis, rough=0.1):
    m, nt, out = mats.new(name)
    b = mats.pbsdf(nt, Base_Color=(*base, 1), Roughness=rough, Coat_Weight=1.0, Coat_Roughness=0.03)
    em = mats.studio(nt, tint)
    nt.links.new(val(nt, name + "_gain", gain), em.inputs[1])
    sh = mats.add_shader(nt, b.outputs[0], em.outputs[0])
    dissolve(nt, sh, out, dis)
    return m


def gold_dis(name, dis):
    m, nt, out = mats.new(name)
    b = mats.pbsdf(nt, Base_Color=(*GOLD, 1), Metallic=1.0, Roughness=0.14)
    em = mats.studio(nt, GOLD)
    em.inputs[1].default_value = 0.9
    dissolve(nt, mats.add_shader(nt, b.outputs[0], em.outputs[0]), out, dis)
    return m


def fiber_mat(name, grow, dis, speed="fpulse", gain=1.0, base=0.55, wl=9.0):
    """Fibra: se dibuja a lo largo (grow) y la recorren pulsos de luz."""
    m, nt, out = mats.new(name)
    em = nt.nodes.new("ShaderNodeEmission")
    s, k, n = (mats.attr(nt, a).outputs["Fac"] for a in ("s", "k", "n"))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.34, 0.05, 1)
    e[1].position, e[1].color = 0.34, (1.0, 0.012, 0.018, 1)
    for p, c in ((0.60, (1.0, 0.62, 0.28, 1)), (0.80, (0.03, 0.26, 1.0, 1))):
        x = e.new(p)
        x.color = c
    nt.links.new(k, ramp.inputs[0])
    ph = mats.math(nt, "SUBTRACT", mats.math(nt, "DIVIDE", s, wl), mats.math(nt, "ADD", val(nt, speed, 0.0), mats.math(nt, "MULTIPLY", k, 7.3)))
    saw = mats.math(nt, "FRACT", ph)
    pul = mats.math(nt, "POWER", saw, 7.0)                     # cabeza brillante con cola
    draw = mats.math(nt, "SUBTRACT", val(nt, grow, 2.0), mats.math(nt, "MULTIPLY_ADD", mats.math(nt, "FRACT", mats.math(nt, "MULTIPLY", k, 13.7)), 0.45, n))
    vis = mats.math(nt, "MULTIPLY", draw, 40.0, clamp=True)
    tip = mats.math(nt, "MULTIPLY", mats.math(nt, "LESS_THAN", draw, 0.05), 6.0)
    st = mats.math(nt, "ADD", mats.math(nt, "MULTIPLY_ADD", pul, 5.0, base), tip)
    st = mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", st, vis), val(nt, name + "_gain", gain))
    # las cabezas de los pulsos tienden a blanco cálido
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(mats.math(nt, "MULTIPLY", pul, 0.45), mx.inputs[0])
    nt.links.new(ramp.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (1.0, 0.75, 0.5, 1)
    nt.links.new(mx.outputs[2], em.inputs[0])
    nt.links.new(st, em.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(vis, mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    if dis:
        dissolve(nt, mix.outputs[0], out, dis)
    else:
        nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def build2026():
    root = geo.link(bpy.data.objects.new("n2026", None))
    body = body_mat("vidrio26", (0.012, 0.0015, 0.004), (0.30, 0.02, 0.03), 0.30, "dis26")
    rim = gold_dis("oro26", "dis26")
    fm = fiber_mat("fibra26", "grow26", "dis26", gain=1.15, base=0.34)
    r = np.random.default_rng(8)
    obs = []
    outl = []
    for i, (c, p) in enumerate(geo.stacked(["20", "26"], H, z0=Z0)):
        obs.append(geo.extrude(f"c26_{i}", p.buffer(-0.05, join_style=1), -1.05, 1.05, body, bevel=0.10))
        obs.append(geo.extrude(f"r26_{i}", p.difference(p.buffer(-0.09, join_style=1)), -1.13, -0.9, rim, bevel=0.02))
        for j, d in enumerate((0.20, 0.38, 0.56, 0.74, 0.90)):
            for q in geo.rings(p.buffer(-d, join_style=1)):
                if len(q) < 8:
                    continue
                P = np.c_[q[:, 0], np.full(len(q), -1.17 - 0.03 * j), q[:, 1]]
                P = np.roll(P, -int(r.integers(len(P))), 0)
                kk = ((0.1, 0.7, 0.45, 0.1, 0.9)[j] + 0.0137 * i) % 1
                obs.append(geo.tube(f"f26_{i}_{j}", P, 0.052, fm, 8, closed=True, extra=kk))
        outl.append(p)
    for o in obs:
        o.parent = root

    # fibras que llegan de fuera de cuadro, corren sobre el agua y suben a las cifras
    cm = fiber_mat("cable26", "growc", "disc", gain=1.0, base=0.045, wl=15.0)
    croot = geo.link(bpy.data.objects.new("cables", None))
    u = unary_union(outl)
    pts = geo.sample_poly(u, 90, 4)
    for i, (x, z) in enumerate(pts):
        a = r.uniform(-M.pi, 0) if i % 5 else r.uniform(0, M.pi)
        R_ = r.uniform(34, 60)
        far = np.array([M.cos(a) * R_ * 0.9, M.sin(a) * R_, 0.06 + r.random() * 0.05])
        side = r.uniform(-1, 1)
        base = np.array([x * 1.25 + side * 2, -2.6 - r.random() * 3.5 if far[1] < 0 else 3 + r.random() * 4, 0.10])
        end = np.array([x, -1.1 if far[1] < 0 else 1.1, z])
        P = bezier(far, far * 0.55 + base * 0.45 + [r.uniform(-9, 9), r.uniform(-5, 5), 0], base + (base - end) * [0.7, 0.9, 0], base, 40)
        zt = end[2]
        Q = bezier(base, base + [0, 0, zt * 0.30], end + [r.uniform(-1.6, 1.6), -2.6 if far[1] < 0 else 2.6, r.uniform(-1, 0.6)], end, 40)
        P = np.vstack([P, Q[1:]])
        P[:, 2] = np.maximum(P[:, 2], 0.05)
        geo.tube(f"cab{i}", P, 0.026 if i % 3 else 0.042, cm, 6, extra=float(r.random())).parent = croot
    return root, croot


def bezier(a, b, c, d, n):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * np.asarray(a) + 3 * t * (1 - t) ** 2 * np.asarray(b) + 3 * t * t * (1 - t) * np.asarray(c) + t**3 * np.asarray(d)


PAL = {"3": ((0.35, 0.001, 0.004), (0.62, 0.002, 0.006), 0.4), "2": ((0.002, 0.02, 0.25), (0.004, 0.06, 0.62), 0.9), "1": ((0.35, 0.001, 0.004), (0.62, 0.002, 0.006), 0.4)}


def count_digit(ch):
    """Dígito gigante: aro de oro, esmalte de color y tubo de neón al centro."""
    hh = 19.0
    p, w = geo.glyph(ch, hh)
    x0, _, x1, _ = p.bounds
    p = geo.move(p, -(x0 + x1) / 2, 0)
    root = geo.link(bpy.data.objects.new("cd" + ch, None))
    dis = "dis" + ch
    g = gold_dis("orocd" + ch, dis)
    base, emi, e = PAL[ch]
    en, nt, out = mats.new("esm" + ch)
    b = mats.pbsdf(nt, Base_Color=(*base, 1), Roughness=0.1, Coat_Weight=1.0, Coat_Roughness=0.05)
    b.inputs["Emission Color"].default_value = (*emi, 1)
    b.inputs["Emission Strength"].default_value = e
    dissolve(nt, b.outputs[0], out, dis)
    ne, nt, out = mats.new("neon" + ch)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.62, 0.30, 1) if ch != "2" else (0.35, 0.62, 1.0, 1)
    nt.links.new(val(nt, "neon", 4.0), em.inputs[1])
    dissolve(nt, em.outputs[0], out, dis)
    obs = [geo.extrude("a", p.difference(p.buffer(-0.5, join_style=2, mitre_limit=2)), -2.0, 2.0, g, bevel=0.12),
           geo.extrude("b", p.buffer(-0.42, join_style=2, mitre_limit=2), -1.0, 1.9, en)]
    for d in (0.98, 1.42):
        for q in geo.rings(p.buffer(-d, join_style=1)):
            if Polygon(q).length > 6:
                obs.append(geo.tube("n", np.c_[q[:, 0], np.full(len(q), -1.25), q[:, 1]], 0.13, ne, 10, closed=True))
    for o in obs:
        o.parent = root
    root.location = (0, 0, Z0 + 0.4)
    return root


# ---------------------------------------------------------------- logotipo oficial
def sweep(nt, shader, out):
    """Revelado del logotipo: un frente de luz dorada recorre las letras de izquierda a derecha."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], sp.inputs[0])
    d = mats.math(nt, "SUBTRACT", val(nt, "lsweep", 99.0), mats.math(nt, "ADD", sp.outputs[0], mats.math(nt, "MULTIPLY", sp.outputs[2], -0.22)))
    solid = mats.math(nt, "GREATER_THAN", d, 0.0)
    edge = mats.math(nt, "POWER", 2.718, mats.math(nt, "MULTIPLY", d, -1.5))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.42, 0.08, 1)
    nt.links.new(mats.math(nt, "MULTIPLY", edge, 3.0), em.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(solid, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(mats.add_shader(nt, shader, em.outputs[0]), mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])


LOGO_BASE = 0.0


def logo(width=15.0):
    """Extruye los contornos del logotipo oficial. Origen: centro del logotipo."""
    L = json.load(open(os.path.join(HERE, "logo.json")))
    s = width / L["w"]
    global LOGO_BASE
    LOGO_BASE = (L["h"] / 2 - 209) * s      # base común de las barras
    T = lambda pts: [((x - L["w"] / 2) * s, (L["h"] / 2 - y) * s) for x, y in pts]
    outs = [(Polygon(T(o["e"])).buffer(0), [Polygon(T(h)).buffer(0) for h in o["h"]]) for o in L["outline"]]
    mid = {"letters": [], "bars": []}
    for ext, holes in outs:
        (mid["letters"] if holes else mid["bars"]).append((ext, holes))
    big = [o for o in mid["letters"] if o[0].area > 0.004 * width * width]
    counters = [o for o in mid["letters"] if o not in big]
    def line(name, reveal):
        m, nt, out = mats.new(name)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (1.0, 0.96, 0.92, 1)
        nt.links.new(val(nt, "logo_line", 1.0), em.inputs[1])
        if reveal:
            sweep(nt, em.outputs[0], out)
        else:
            nt.links.new(em.outputs[0], out.inputs[0])
        return m
    white, whiteb = line("trazo", True), line("trazo_barra", False)
    # letras: negro piano con reflejo de estudio en rojo
    blk, nt, out = mats.new("piano")
    b = mats.pbsdf(nt, Base_Color=(0.004, 0.003, 0.004, 1), Roughness=0.08, Coat_Weight=1.0, Coat_Roughness=0.02)
    em = mats.studio(nt, (0.10, 0.012, 0.014))
    nt.links.new(val(nt, "logo_body", 0.06), em.inputs[1])
    sweep(nt, mats.add_shader(nt, b.outputs[0], em.outputs[0]), out)
    side, nt, out = mats.new("oro_logo")
    b = mats.pbsdf(nt, Base_Color=(*GOLD, 1), Metallic=1.0, Roughness=0.16)
    em = mats.studio(nt, GOLD)
    em.inputs[1].default_value = 0.55
    sweep(nt, mats.add_shader(nt, b.outputs[0], em.outputs[0]), out)
    sideb = mats.emit("canto_barra", (0.34, 0.002, 0.003), 1.0)
    root = geo.link(bpy.data.objects.new("logo", None))
    obs = []
    D = 0.013 * width
    for ext, holes in big:
        solid = ext
        for ce, ch in counters:
            if ext.contains(ce.representative_point()):
                solid = solid.difference(ch[0])
        obs.append(geo.extrude("cuerpo", solid.buffer(-0.002 * width), -0.008 * width, D, side, bevel=0.0))
        obs.append(geo.extrude("cara", solid.buffer(-0.002 * width), -0.010 * width, -0.008 * width, blk))
        ring = ext
        for h in holes:
            ring = ring.difference(h)
        obs.append(geo.extrude("trazo", ring, -0.014 * width, -0.009 * width, white))
    for ce, ch in counters:
        obs.append(geo.extrude("trazo", ce.difference(ch[0]), -0.014 * width, -0.009 * width, white))
    # barras del ecualizador: se devuelven aparte para animarlas
    redm = mats.emit("barra", (1.0, 0.010, 0.006), 1.0)
    nt = redm.node_tree
    em = [n for n in nt.nodes if n.type == "EMISSION"][0]
    nt.links.new(val(nt, "logo_bar", 1.0), em.inputs[1])
    reds = [Polygon(T(o["e"])).buffer(0) for o in L["red"]]
    bars = []
    for ext, _ in mid["bars"]:
        r = [q for q in reds if ext.contains(q.representative_point())]
        ro = geo.link(bpy.data.objects.new("bar", None))
        x0, z0, x1, z1 = ext.bounds
        for o in (geo.extrude("bw", ext, -0.010 * width, -0.0085 * width, whiteb), geo.extrude("bs", ext, -0.0085 * width, D, sideb), *[geo.extrude("br", q, -0.016 * width, -0.0102 * width, redm) for q in r]):
            o.parent = ro
        ro.parent = root
        # la barra y su punto comparten columna (inclinada): se agrupan por su base proyectada
        base_x = (x0 + x1) / 2 + ((z0 + z1) / 2) * 0.27
        bars.append((base_x, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2, ro))
    for o in obs:
        o.parent = root
    bars.sort(key=lambda a: a[0])
    return root, bars, obs
