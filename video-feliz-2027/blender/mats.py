"""Materiales Cycles."""
import bpy

RED = (0.78, 0.004, 0.012)       # #E50914 en lineal
GOLD = (1.0, 0.52, 0.125)
BLUE = (0.02, 0.22, 1.0)


def new(name):
    m = bpy.data.materials.new(name)
    m.cycles.emission_sampling = "NONE"   # luz sólo por reflexión directa: rápido y sin ruido
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def pbsdf(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return b


def simple(name, color, metallic=0.0, rough=0.3, **kw):
    m, nt, out = new(name)
    b = pbsdf(nt, Base_Color=(*color, 1), Metallic=metallic, Roughness=rough, **kw)
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def math(nt, op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def attr(nt, name):
    n = nt.nodes.new("ShaderNodeAttribute")
    n.attribute_name = name
    return n


def value(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue")
    n.name = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def studio(nt, tint, gain=1.0):
    """Estudio procedural sobre el vector de reflexión: tiras de luz nítidas, sin ruido de muestreo.
    Es lo que hace que el metal se lea como oro pulido y no como plástico oscuro."""
    # metal vivo: la normal ondula apenas, para que las caras planas también tengan reflejo que corre
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 0.55
    no.inputs["Detail"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.32
    bp.inputs["Distance"].default_value = 1.0
    nt.links.new(no.outputs[0], bp.inputs["Height"])
    geo_ = nt.nodes.new("ShaderNodeNewGeometry")
    neg = nt.nodes.new("ShaderNodeVectorMath")
    neg.operation = "SCALE"
    neg.inputs["Scale"].default_value = -1.0
    nt.links.new(geo_.outputs["Incoming"], neg.inputs[0])
    rf = nt.nodes.new("ShaderNodeVectorMath")
    rf.operation = "REFLECT"
    nt.links.new(neg.outputs[0], rf.inputs[0])
    nt.links.new(bp.outputs[0], rf.inputs[1])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(rf.outputs[0], sep.inputs[0])
    x, y, z = sep.outputs
    # cielo/piso: degradado vertical cálido
    zr = nt.nodes.new("ShaderNodeValToRGB")
    e = zr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.10, 0.004, 0.004, 1)
    e[1].position, e[1].color = 1.0, (0.35, 0.30, 0.26, 1)
    for p, c in ((0.44, (0.16, 0.008, 0.006, 1)), (0.50, (1.0, 0.22, 0.05, 1)), (0.56, (0.45, 0.12, 0.05, 1)),
                 (0.70, (0.10, 0.05, 0.05, 1)), (0.80, (1.05, 0.86, 0.62, 1)), (0.90, (0.85, 0.72, 0.55, 1))):
        n = e.new(p)
        n.color = c
    nt.links.new(math(nt, "MULTIPLY_ADD", z, 0.5, 0.5), zr.inputs[0])
    # dos tiras verticales (ventanas de estudio) a izquierda y derecha
    ang = math(nt, "ARCTAN2", x, y)
    import world as _w
    ang = math(nt, "ADD", ang, _w.val(nt, "studio_rot", 0.0))

    def strip(c0, w):
        d = math(nt, "PINGPONG", math(nt, "SUBTRACT", ang, c0), 3.14159265)
        return math(nt, "SMOOTH_MIN", 1.0, math(nt, "MULTIPLY", math(nt, "SUBTRACT", w, d, clamp=True), 9.0), 0.2)
    st = math(nt, "ADD", math(nt, "MULTIPLY", strip(-1.9, 0.30), 1.25), math(nt, "MULTIPLY", strip(2.25, 0.18), 1.7))
    st = math(nt, "ADD", st, math(nt, "MULTIPLY", strip(-0.7, 0.12), 1.2))
    import world
    up = math(nt, "MULTIPLY", math(nt, "SUBTRACT", z, 0.05, clamp=True), 1.1)
    st = math(nt, "ADD", st, math(nt, "MULTIPLY", up, world.val(nt, "flash", 0.0)))
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs[0].default_value = 1.0
    nt.links.new(zr.outputs[0], add.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i, k in enumerate((1.0, 0.88, 0.70)):
        nt.links.new(math(nt, "MULTIPLY", st, k), comb.inputs[i])
    nt.links.new(comb.outputs[0], add.inputs[7])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(add.outputs[2], mul.inputs[6])
    mul.inputs[7].default_value = (*tint, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[2], em.inputs[0])
    return em


def add_shader(nt, a, b):
    n = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(a, n.inputs[0])
    nt.links.new(b, n.inputs[1])
    return n.outputs[0]


def gold(name="gold", rough=0.16, gain=0.9, tint=GOLD, track=None):
    m, nt, out = new(name)
    b = pbsdf(nt, Base_Color=(*tint, 1), Metallic=1.0, Roughness=rough)
    em = studio(nt, tint)
    g = value(nt, "gold_gain", gain)
    if track is not None:
        track.setdefault("gold_gain", []).append(g)
    nt.links.new(g, em.inputs[1])
    nt.links.new(add_shader(nt, b.outputs[0], em.outputs[0]), out.inputs[0])
    return m


def emit(name, color, strength):
    m, nt, out = new(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def haze(nt, shader, scale=520.0, color=(0.42, 0.014, 0.035)):
    """Bruma carmesí con la distancia: da profundidad y separa planos."""
    import world
    cd = nt.nodes.new("ShaderNodeCameraData")
    f = math(nt, "SUBTRACT", 1.0, math(nt, "POWER", 2.718, math(nt, "DIVIDE", cd.outputs["View Distance"], -scale)))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    nt.links.new(world.val(nt, "sky", 1.0), em.inputs[1])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f, mx.inputs[0])
    nt.links.new(shader, mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]
