"""Preparación de escena, luz, cámara y render."""
import bpy, math, time, sys, numpy as np
from mathutils import Vector, Matrix
from figura import hx


def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True); import figura; figura._M.clear()


def render(ruta, w=1080, h=1920, pct=100, spp=64, vista='AgX', look='AgX - Medium High Contrast', exp=0.0, hilos=4, rebotes=5):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    c.max_bounces = rebotes; c.diffuse_bounces = min(3, rebotes); c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, pct; s.render.threads_mode = 'FIXED'; s.render.threads = hilos
    s.view_settings.view_transform = vista
    try: s.view_settings.look = look
    except Exception: pass
    s.view_settings.exposure = exp; s.render.image_settings.file_format = 'PNG'; s.render.filepath = ruta; t = time.time(); bpy.ops.render.render(write_still=True); print('render', ruta.split('/')[-1], round(time.time() - t), 's', flush=True)


def camara(o, a, mm=50, f=None, foco=None):
    d = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', d); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c; c.location = o
    c.rotation_euler = (Vector(a) - Vector(o)).to_track_quat('-Z', 'Y').to_euler(); d.lens = mm; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.clip_end = 5000
    if f: d.dof.use_dof = True; d.dof.aperture_fstop = f; d.dof.focus_distance = (Vector(foco or a) - Vector(o)).length
    return c


def area(o, a, tam, fuerza, color='#ffffff', forma=None, visible=False):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = fuerza; l.color = hx(color)[:3]; l.shape = 'DISK' if not forma else 'RECTANGLE'; l.size = tam
    if forma: l.size_y = forma
    b = bpy.data.objects.new('area', l); bpy.context.scene.collection.objects.link(b); b.location = o; b.rotation_euler = (Vector(a) - Vector(o)).to_track_quat('-Z', 'Y').to_euler(); b.visible_camera = visible; return b


def sol(dirc, fuerza, color='#ffffff', ang=2.0):
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = fuerza; l.color = hx(color)[:3]; l.angle = math.radians(ang); b = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(b)
    b.rotation_euler = Vector(dirc).to_track_quat('-Z', 'Y').to_euler(); return b


def punto(o, fuerza, color='#ffc070', r=.06):
    l = bpy.data.lights.new('punto', 'POINT'); l.energy = fuerza; l.color = hx(color)[:3]; l.shadow_soft_size = r; b = bpy.data.objects.new('punto', l); bpy.context.scene.collection.objects.link(b); b.location = o; return b


def cielo(paradas, fuerza=1.0, cam=1.0):
    """Gradiente vertical: [(elevación −1..1, '#hex')]. Ilumina y se ve de fondo."""
    w = bpy.data.worlds.new('cielo'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; bg.inputs['Strength'].default_value = fuerza
    t = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); m = N.new('ShaderNodeMapRange'); m.inputs['From Min'].default_value = -1; r = N.new('ShaderNodeValToRGB'); L.new(t.outputs['Generated'], s.inputs[0]); L.new(s.outputs['Z'], m.inputs['Value']); L.new(m.outputs['Result'], r.inputs['Fac']); L.new(r.outputs['Color'], bg.inputs['Color'])
    lp = N.new('ShaderNodeLightPath'); mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = fuerza; mr.inputs['To Max'].default_value = fuerza * cam; L.new(lp.outputs['Is Camera Ray'], mr.inputs['Value']); L.new(mr.outputs['Result'], bg.inputs['Strength'])
    e = r.color_ramp.elements; ps = [((a + 1) / 2, hx(c)) for a, c in paradas]; e[0].position, e[0].color = ps[0]; e[1].position, e[1].color = ps[-1]
    for a, c in ps[1:-1]: x = e.new(a); x.color = c
    return w
