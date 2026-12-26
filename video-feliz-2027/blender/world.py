"""El mundo de la campaña: explanada con agua, ciudad, Cerro de la Silla, cielo y las cifras."""
import math as M
import numpy as np
import bpy
import geo
import mats
from mats import RED, GOLD, BLUE

H = 10.0          # altura de cada cifra
Z0 = 0.35         # base de las cifras sobre el agua
V = {}            # nodos Value animables desde el render


def val(m, name, v=0.0):
    s = mats.value(m, name, v)
    V.setdefault(name, []).append(s)
    return s


def setv(name, x):
    for s in V.get(name, []):
        s.default_value = float(x)


def reset(cfg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V.clear()
    sc = bpy.context.scene
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = cfg.get("pct", 100)
    r.fps = 60
    r.use_persistent_data = True
    r.threads_mode = "FIXED"
    r.threads = cfg.get("threads", 4)
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 96
    r.dither_intensity = 1.0
    c = sc.cycles
    c.device = "CPU"
    c.samples = cfg.get("spp", 24)
    c.use_adaptive_sampling = True
    c.adaptive_threshold = cfg.get("thr", 0.06)
    c.adaptive_min_samples = cfg.get("min", 8)
    c.max_bounces = 4
    c.diffuse_bounces = 1
    c.glossy_bounces = 3
    c.transmission_bounces = 2
    c.transparent_max_bounces = 40
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    c.blur_glossy = 1.0
    c.use_denoising = cfg.get("dn", True)
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.denoising_quality = "BALANCED"
    c.seed = 7
    c.use_animated_seed = True
    c.film_exposure = 1.0
    sc.view_settings.view_transform = cfg.get("view", "AgX")
    try:
        sc.view_settings.look = cfg.get("look", "AgX - Punchy")
    except TypeError as e:
        print("look:", e)
    w = bpy.data.worlds.new("W")
    sc.world = w
    return sc


def sky(strength=1.0):
    """Noche carmesí que sube a azul profundo; 'dawn' la lleva al primer amanecer de 2027."""
    w = bpy.context.scene.world
    w.use_nodes = True
    w.cycles.sampling_method = "NONE"
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])

    def grad(stops):
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1)
        e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            n = e.new(p)
            n.color = (*c, 1)
        nt.links.new(sep.outputs[2], ramp.inputs[0])
        return ramp.outputs[0]
    night = grad([(0.0, (0.90, 0.045, 0.03)), (0.07, (0.55, 0.014, 0.03)), (0.22, (0.20, 0.005, 0.045)), (0.45, (0.035, 0.005, 0.075)), (1.0, (0.002, 0.004, 0.030))])
    dawn = grad([(0.0, (1.9, 0.72, 0.16)), (0.035, (1.5, 0.30, 0.05)), (0.085, (0.80, 0.045, 0.03)), (0.17, (0.36, 0.007, 0.030)), (0.32, (0.14, 0.004, 0.045)), (0.52, (0.035, 0.004, 0.060)), (1.0, (0.002, 0.004, 0.032))])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(val(nt, "dawn", 0.0), mx.inputs[0])
    nt.links.new(night, mx.inputs[6])
    nt.links.new(dawn, mx.inputs[7])
    # resplandor del sol detrás del cerro
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    dot.inputs[1].default_value = (0.02, 0.9965, 0.08)
    c = mats.math(nt, "MAXIMUM", dot.outputs["Value"], 0.0)
    sun = mats.math(nt, "ADD", mats.math(nt, "MULTIPLY", mats.math(nt, "POWER", c, 70.0), 0.55), mats.math(nt, "MULTIPLY", mats.math(nt, "POWER", c, 600.0), 2.4))
    sun = mats.math(nt, "MULTIPLY", sun, val(nt, "dawn", 0.0))
    cc = nt.nodes.new("ShaderNodeCombineColor")
    for k, q in enumerate((1.0, 0.36, 0.07)):
        nt.links.new(mats.math(nt, "MULTIPLY", sun, q), cc.inputs[k])
    ad = nt.nodes.new("ShaderNodeMix")
    ad.data_type = "RGBA"
    ad.blend_type = "ADD"
    ad.inputs[0].default_value = 1.0
    nt.links.new(mx.outputs[2], ad.inputs[6])
    nt.links.new(cc.outputs[0], ad.inputs[7])
    nt.links.new(ad.outputs[2], bg.inputs[0])
    nt.links.new(val(nt, "sky", strength), bg.inputs[1])
    nt.links.new(bg.outputs[0], out.inputs[0])


def water():
    me = bpy.data.meshes.new("agua")
    s = 1500
    me.from_pydata([(-s, -200, 0), (s, -200, 0), (s, 2 * s, 0), (-s, 2 * s, 0)], [], [(0, 1, 2, 3)])
    m, nt, out = mats.new("agua")
    b = mats.pbsdf(nt, Base_Color=(0.004, 0.0012, 0.004, 1), Metallic=0.0, Roughness=0.045, IOR=1.6)
    b.inputs["Specular IOR Level"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.noise_dimensions = "4D"
    no.inputs["Scale"].default_value = 0.55
    no.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs[0], no.inputs["Vector"])
    nt.links.new(val(nt, "wtime", 0), no.inputs["W"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 1.0
    nt.links.new(no.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return geo.link(bpy.data.objects.new("agua", me), m)


def area(name, loc, target, size, power, color, size_y=None, only=None):
    L = bpy.data.lights.new(name, "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = size, size_y or size
    L.energy = power
    L.color = color
    ob = geo.link(bpy.data.objects.new(name, L))
    ob.location = loc
    d = np.array(target, float) - np.array(loc, float)
    from mathutils import Vector
    ob.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    if only is not None:
        ob.light_linking.receiver_collection = only
    return ob


def collect(name, obs):
    c = bpy.data.collections.new(name)
    for o in obs:
        if o.type == "MESH":
            c.objects.link(o)
    return c


def point(name, loc, power, color, r=1.0):
    L = bpy.data.lights.new(name, "POINT")
    L.energy, L.color, L.shadow_soft_size = power, color, r
    ob = geo.link(bpy.data.objects.new(name, L))
    ob.location = loc
    ob.visible_camera = False
    return ob


def marquee(rows, y=0.0, depth=2.4, dissolve=False):
    """2027: letras de canal en oro pulido, fondo esmaltado en rojo Interfaz y cientos de focos."""
    gold = mats.gold("oro", 0.14, track=V)
    # esmalte: el rebote de los focos se integra como emisión (sin ruido) y el barniz sí refleja de verdad
    red, rnt, rout = mats.new("esmalte")
    rb = mats.pbsdf(rnt, Base_Color=(0.30, 0.001, 0.004, 1), Roughness=0.10, Coat_Weight=1.0, Coat_Roughness=0.05)
    rb.inputs["Emission Color"].default_value = (0.62, 0.002, 0.006, 1)
    rnt.links.new(val(rnt, "enamel", 0.42), rb.inputs["Emission Strength"])
    rnt.links.new(rb.outputs[0], rout.inputs[0])
    # focos: emisión por instancia, modulada por un barrido
    bm, nt, out = mats.new("foco")
    em = nt.nodes.new("ShaderNodeEmission")
    a = mats.attr(nt, "ph")
    a.attribute_type = "INSTANCER"
    # encendido en ola desde el centro + persecución
    d = mats.math(nt, "SUBTRACT", val(nt, "wave", 100.0), a.outputs["Fac"])
    on = mats.math(nt, "MULTIPLY", d, 0.5, clamp=True)
    rnd = mats.attr(nt, "rnd")
    rnd.attribute_type = "INSTANCER"
    ch = mats.math(nt, "ADD", mats.math(nt, "MULTIPLY", a.outputs["Fac"], -0.55), val(nt, "chase", 0.0))
    ch = mats.math(nt, "ADD", ch, mats.math(nt, "MULTIPLY", rnd.outputs["Fac"], 0.8))
    si = mats.math(nt, "MULTIPLY_ADD", mats.math(nt, "SINE", ch), 0.42, 0.62)
    st = mats.math(nt, "MULTIPLY", mats.math(nt, "MULTIPLY", on, si), val(nt, "bulb", 5.0))
    st = mats.math(nt, "ADD", st, 0.02)
    # foco con volumen: centro casi blanco, borde ámbar
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.45
    rp = nt.nodes.new("ShaderNodeValToRGB")
    re = rp.color_ramp.elements
    re[0].position, re[0].color = 0.05, (1.0, 0.66, 0.30, 1)
    re[1].position, re[1].color = 0.75, (1.0, 0.16, 0.012, 1)
    nt.links.new(lw.outputs["Facing"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs[0])
    nt.links.new(st, em.inputs[1])
    nt.links.new(em.outputs[0], out.inputs[0])
    bm.cycles.emission_sampling = "NONE"

    parent = bpy.data.objects.new("cifras", None)
    geo.link(parent)
    P, ph = [], []
    for i, (c, p) in enumerate(geo.stacked(rows, H, z0=Z0)):
        wall = p.difference(p.buffer(-0.30, join_style=2, mitre_limit=2))
        rim = geo.extrude(f"aro{i}", wall, y - depth / 2, y + depth / 2, gold, bevel=0.07, bres=3)
        inner = p.buffer(-0.25, join_style=2, mitre_limit=2)
        back = geo.extrude(f"fondo{i}", inner, y - depth / 2 + 0.75, y + depth / 2 - 0.05, red)
        for o in (rim, back):
            o.parent = parent
        g = geo.bulb_grid(p, 0.62, 0.64)
        P.append(np.c_[g[:, 0], np.full(len(g), y - depth / 2 + 0.52), g[:, 1]])
    P = np.vstack(P)
    ob = instances("focos", P, 0.19, bm, {"ph": np.hypot(P[:, 0], P[:, 2] - 10.5), "rnd": np.random.default_rng(3).random(len(P)) * 6.28})
    ob.parent = parent
    print("focos", len(P))
    return parent, P


def instances(name, P, radius, mat, attrs):
    """Nube de puntos con esferas instanciadas mediante Geometry Nodes."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", np.asarray(P, float).ravel())
    for k, v in attrs.items():
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(v, float))
    ob = geo.link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, o = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    ip = ng.nodes.new("GeometryNodeInstanceOnPoints")
    sp = ng.nodes.new("GeometryNodeMeshIcoSphere")
    sp.inputs["Radius"].default_value = radius
    sp.inputs["Subdivisions"].default_value = 3
    sm = ng.nodes.new("GeometryNodeSetShadeSmooth")
    mt = ng.nodes.new("GeometryNodeSetMaterial")
    mt.inputs["Material"].default_value = mat
    L = ng.links.new
    L(i.outputs[0], ip.inputs["Points"])
    L(sp.outputs[0], sm.inputs[0])
    L(sm.outputs[0], mt.inputs["Geometry"])
    L(mt.outputs[0], ip.inputs["Instance"])
    L(ip.outputs[0], o.inputs[0])
    md = ob.modifiers.new("gn", "NODES")
    md.node_group = ng
    return ob


def camera():
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.clip_end = 6000
    cam.clip_start = 0.05
    ob = geo.link(bpy.data.objects.new("cam", cam))
    bpy.context.scene.camera = ob
    return ob


def aim(ob, pos, target, roll=0.0, lens=35, focus=None, fstop=None):
    from mathutils import Vector, Quaternion
    p, t = Vector(pos), Vector(target)
    q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    ob.location = p
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = q
    ob.data.lens = lens
    ob.data.dof.use_dof = fstop is not None
    if fstop:
        ob.data.dof.focus_distance = focus or (t - p).length
        ob.data.dof.aperture_fstop = fstop
