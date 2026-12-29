"""Los momentos del corto. Uso: python3 cuadros.py <1–6> <salida.png> [pct] [muestras] [detalle]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taller import *; from personajes import *; from figura import *; from escenario import *


def loc(quien, donde, giro, p):
    """Punto del mundo → coordenadas del personaje."""
    M = Matrix.Translation(donde) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(PERS[quien]['esc'], 4); return np.array(M.inverted() @ Vector([float(x) for x in p]), F)


def mundo(quien, donde, giro, p):
    """Punto del personaje → mundo."""
    M = Matrix.Translation([float(x) for x in donde]) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(PERS[quien]['esc'], 4); return np.array(M @ Vector([float(x) for x in p]), F)


def amanecer(res):
    """Lucía le da a Beto la estrella de papel antes de que salga a su último proyecto del año."""
    calle(); cerro(-34, 420, 300, 148, -17, col=('#2c3a68', '#55598a', '#a8708a'))
    E = v(.07, .10, 1.08)
    d, g = (-.47, .14, 0), 52; l = lambda p: loc('beto', d, g, p)
    persona('beto', dict(pelvis=(0, 0, .43), inclina=9, giro_torso=-6, pie_i=(.10, .37, .09), rodilla_i=(.1, -1, -.8), punta_i=(4, 55), pie_d=(-.13, -.33, .095), rodilla_d=(-.1, -1, 1), cab=(-4, 4, 5),
        mano_i=l(E + v(-.15, .02, -.17)), codo_i=(.7, .3, -1), dedos_i=dict(d=l(E + v(-.03, 0, -.12)) - l(E + v(-.15, .02, -.17)), n=(0, -.25, 1), curl=.28, abre=.4, pulgar=.1), mano_d=(-.135, -.20, .585), codo_d=(-1, .3, .25), dedos_d=dict(d=(.05, -1, -.12), n=(0, -.1, -1), curl=.42),
        cara=dict(risa=.75, mira=(4, -2), abre=.88, pena=.8, ceja=.5)), d, g, res)
    d2, g2 = (.50, .42, .14), -46; l2 = lambda p: loc('lucia', d2, g2, p)
    persona('lucia', dict(pelvis=(0, 0, .80), inclina=5, pie_d=(-.10, -.05, .095), pie_i=(.10, .05, .095), cab=(-2, -4, -7), mano_i=l2(E + v(.15, .10, -.10)), mano_d=l2(E + v(.17, -.10, -.16)), codo_i=(.7, .5, -.9), codo_d=(-.7, .5, -.9),
        dedos_i=dict(d=(-.35, -1, .35), curl=.30, abre=.1), dedos_d=dict(d=(.35, -1, .35), curl=.30, abre=.1), cara=dict(risa=.95, mira=(-2, -2), abre=1.0, ceja=.7, pena=.5)), d2, g2, res)
    estrella(E, .100, rot(8, 0, 8)); cajaherr((-.62, -.66, 0), 24)
    papel_picado((-2.6, 2.2, 3.35), (.10, .80, 2.42), 6, cae=.16, semilla=2)
    cielo([(-1, '#7a5a48'), (-.02, '#ffb56e'), (.10, '#ffcb8e'), (.30, '#f5b795'), (.52, '#8a93c4'), (1, '#3b5699')], .95)
    S = Vector((-.098, 1, .262)).normalized(); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=12, location=Vector((-.15, -2.9, .75)) + S * 520); o = bpy.context.object; o.data.materials.append(luzm('#fff0c8', 9)); o.visible_diffuse = o.visible_glossy = False
    sol((.20, -1, -.32), 6.0, '#ffb673', 2.5); area((-1.6, -3.6, 2.2), (0, 0, .9), 2.6, 230, '#ffeedd'); punto((.72, 1.45, 1.75), 24, '#ffd09a', .15); area((1.7, -1.4, 1.6), (.3, .3, .9), .8, 16, '#ffd9b0')
    bruma('#ffb98c', 14, 640, .42, ('luz#fff0c89',)); camara((-.15, -2.9, .78), (-.09, .2, 1.24), 34, 4.0, (0, .1, 1)); return dict(exp=.1)


def azotea(res):
    """Media mañana: Beto ajusta la antena; Memo le cuida la escalera y Canelo supervisa."""
    pis = muro('#b5623f', esc=20); bloque((0, 1.2, -.1), (9, 7.6, .2), pis, .01)
    for i in range(-6, 7): bloque((i * .62, 1.2, .001), (.018, 7.6, .006), muro('#8f4a30'), 0); bloque((0, 1.2 + i * .62, .001), (9, .018, .0075), muro('#8f4a30'), 0)
    pr = muro('#f0b64e'); bloque((0, 3.3, .32), (9, .24, .66), pr, .03); bloque((0, 3.3, .69), (9.1, .34, .09), muro('#f6e8cc'), .02)
    ct = muro('#3f8d92'); bloque((1.62, 1.0, 1.0), (2.0, 1.9, 2.0), ct, .03); bloque((1.62, 1.0, 2.05), (2.14, 2.04, .12), muro('#f6e8cc'), .03); bloque((1.62, .02, .25), (2.03, .06, .5), muro('#2c6a70'), .02); ventana((1.45, .04, 1.22), (1, 0, 0), (0, 0, 1), .62, .70, liso('#54708a', .12, coat=.5), ny=(0, -1, 0))
    maceta((.86, -.18, 0), .13, alto=1.8, flor=('#e23c50', '#f07a86'), s=4); maceta((1.22, -.26, 0), .10, alto=1.0, s=6)
    # ropa tendida y tinaco
    tinaco((-1.35, 2.35, 0), '#2a2a2e', .95); cil((-2.6, 1.9, 0), (-2.6, 1.9, 2.2), .025, liso('#8a8f93', .4)); hilo([(-2.6 + 3.3 * t, 1.9, 2.15 - .22 * 4 * t * (1 - t) * .5) for t in np.linspace(0, 1, 20)], .006, liso('#eeeeee', .6))
    # brazo y antena
    ac = liso('#cfd2d4', .3, metal=.8); cil((.66, .12, 2.0), (.27, .12, 2.0), .024, ac); cil((.27, .12, 1.98), (.27, .12, 3.05), .024, ac); D = v(.27, .02, 2.86); nd = Vector((.50, -1, .22)).normalized(); X, Y, Zp = [], [], []
    bz = nd.to_track_quat('Z', 'Y').to_matrix(); A = np.zeros((14, 41, 3)); UV = np.zeros((14, 41, 2))
    for i in range(14):
        for k in range(41): rr = .40 * i / 13; a = k / 40 * 2 * math.pi; A[i, k] = Vector(D) + bz @ Vector((rr * math.cos(a), rr * math.sin(a), rr * rr * .62))
    pl = rejilla('plato', A.astype(np.float32), UV, liso('#f6ead2', .4, coat=.3)); so = pl.modifiers.new('s', 'SOLIDIFY'); so.thickness = .016
    foc = Vector(D) + nd * .36
    for a in (.5, 2.6, 4.7): cil(Vector(D) + bz @ Vector((.36 * math.cos(a), .36 * math.sin(a), .09)), foc, .007, ac)
    cil(foc - nd * .05, foc + nd * .05, .035, liso('#d10a14', .4)); bloque((.27, .13, 2.45), (.10, .11, .12), liso('#5b6167', .4, metal=.6), .012); bloque((.27, .06, 2.62), (.13, .10, .16), liso('#f6ead2', .5), .02)
    # escalera y equipo
    B, rz = (.0, .10, 0), -118; h, t, n = escalera(B, 2.3, 14, rz); R = Matrix.Rotation(math.radians(rz), 3, 'Z'); W = lambda x, y, z: Vector(B) + R @ Vector((x, y, z)); riel = lambda s, f: W(s * (.30 - .11 * f), -h * t * (1 - f), h * f); pie = W(0, -h * t * .5 + .02, h * .5)
    d, g = (pie.x - .03, pie.y, pie.z + .012), 60; l = lambda p: loc('beto', d, g, p)
    persona('beto', dict(pelvis=(0, -.03, .795), inclina=8, pie_d=(-.085, .02, .095), pie_i=(.085, .02, .095), mano_d=l((.20, .05, 2.37)), codo_d=(-1, .3, -.6), dedos_d=dict(n=(1, 0, 0), curl=.85, pulgar=.9), mano_i=l((.25, .20, 2.66)), codo_i=(1, .2, -.6), dedos_i=dict(d=(.1, -.5, .9), n=(-1, -.3, 0), curl=.7), cab=(-14, -8, 4), estrella=1, cara=dict(risa=.6, mira=(0, 4), ceja=.9, abre=.98, pena=.7)), d, g, res)
    cil((.17, .01, 2.39), (.02, -.14, 2.30), .011, liso('#c9ccd0', .25, metal=1)); cil((.17, .01, 2.39), (.205, .045, 2.41), .024, liso('#c9ccd0', .25, metal=1))
    d2, g2 = (-.74, -.14, 0), 62; l2 = lambda p: loc('memo', d2, g2, p); a, b = riel(1, .50), riel(-1, .56)
    persona('memo', dict(pelvis=(0, 0, .79), inclina=3, pie_d=(-.13, .10, .095), pie_i=(.13, -.10, .095), mano_d=l2(a + Vector((-.05, -.02, -.04))), mano_i=l2(b + Vector((-.06, .02, -.04))), codo_d=(-.7, .4, -.8), codo_i=(.7, .4, -.8), dedos_d=dict(d=(.2, -.9, .5), curl=.8, pulgar=.8), dedos_i=dict(d=(-.2, -.9, .5), curl=.8, pulgar=.8), cab=(-20, -26, 4), cara=dict(risa=.9, mira=(4, 14), ceja=.7)), d2, g2, res)
    perro((.40, -.62, 0), 28, .92, (-20, -30, 6), res=res); cajaherr((-.42, -.86, 0), -14, .92)
    # vista: barrio abajo, Sierra Madre
    ciudad(-110, 110, 26, 250, 1700, 20, z=-15, base=2.0, semilla=12); bloque((0, 300, -16.5), (1400, 560, 3), liso('#8fa070', .95), 0); cerro(10, 470, 620, 165, -16, col=('#2f5262', '#5f8a72', '#c79a74'), perfil=SIERRA, semilla=9)
    cielo([(-1, '#a08a72'), (-.02, '#ffeccb'), (.12, '#d9e8ee'), (.40, '#8fbbe0'), (1, '#3f78bd')], .95); sol((.62, .75, -.62), 4.6, '#ffe3b4', 2); area((1.8, -3.8, 2.6), (0, 0, 1.4), 2.4, 130, '#fff0e0'); bruma('#dfe6e6', 24, 640, .50); camara((-.18, -4.15, 1.45), (-.05, .2, 1.80), 34, 5.6, (-.1, .1, 1.7)); return dict(exp=.0)


def pantalla():
    """Imagen de la pantalla: amanecer con el cerro."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 960, 540; yy = np.linspace(0, 1, H)[:, None]; c0, c1, c2 = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in ('#f7c873', '#f08a3c', '#c22b2b')); g = np.where(yy[..., None] < .55, c0 + (c1 - c0) * (yy[..., None] / .55), c1 + (c2 - c1) * ((yy[..., None] - .55) / .45)); im = Image.fromarray(np.repeat(g, W, 1).astype('uint8')); dr = ImageDraw.Draw(im); dr.ellipse((400, 130, 560, 290), fill='#fff0cf')
    for k, (col, dy, am) in enumerate((('#d9573a', 0, 210), ('#9c2a30', 90, 150))): dr.polygon([(0, H)] + [(480 + x * 480, 470 + dy - am * y) for x, y in SILLA] + [(W, H)], fill=col)
    os.makedirs(os.path.join(AQUI, '..', 'estilo', 'picado'), exist_ok=True); rt = os.path.join(AQUI, '..', 'estilo', 'picado', 'pantalla.png'); im.save(rt); return rt


def escenario_(res):
    """Atardecer: el foro quedó listo. El cliente le da la mano a Karla; al fondo, el equipo termina de montar."""
    bloque((0, 4, -.1), (40, 40, .2), muro('#b98a62', esc=14), 0); my = 5.2
    bloque((0, my + 1.6, .42), (6.6, 3.6, .84), muro('#5a3324', grano=.3), .03); bloque((0, my + 1.6, .87), (6.7, 3.7, .07), liso('#8a5636', .45, var=.15), .01)
    for i in range(12): bloque((-3.02 + .55 * i, my - .22, .42), (.50, .03, .74), liso('#b3131b', .8, sheen=.3), .02)
    tr = liso('#d9d4c8', .35, metal=.5)
    for s in (-1, 1): torre((s * 2.9, my + .3, .9), (s * 2.9, my + .3, 4.25), .32, .026, tr); torre((s * 2.9, my + 3.0, .9), (s * 2.9, my + 3.0, 4.25), .32, .026, tr); torre((s * 2.9, my + .3, 4.25), (s * 2.9, my + 3.0, 4.25), .32, .026, tr)
    torre((-3.06, my + .3, 4.25), (3.06, my + .3, 4.25), .32, .026, tr); torre((-3.06, my + 3.0, 4.25), (3.06, my + 3.0, 4.25), .32, .026, tr)
    rt = pantalla(); sc = mat('pantalla', img=rt, rug=.6); nt = sc.node_tree; nt.links.new(next(x for x in nt.nodes if x.type == 'TEX_IMAGE').outputs['Color'], nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.1
    rejilla('pantalla', np.array([[[x, my + 2.6, z] for z in (1.35, 3.75)] for x in (-2.15, 2.15)], np.float32), np.array([[[0, 0], [0, 1]], [[1, 0], [1, 1]]]), sc); bloque((0, my + 2.68, 2.55), (4.5, .10, 2.6), liso('#2a2320', .5), .03)
    for s in (-1, 1):
        for k in range(5): bloque((s * 2.45, my + .15, 3.75 - .30 * k), (.52, .34, .27), liso('#2b2624', .6), .03, 0, rx=4 * k); bloque((s * 2.45, my - .035 + .008 * k, 3.75 - .30 * k), (.44, .02, .19), liso('#4a4340', .8, grano=.8, esc=400), .01, 0, rx=4 * k)
        for k in range(3): x = s * (.55 + .75 * k); cil((x, my + .3, 4.05), (x, my + .22, 3.80), .09, liso('#2b2624', .5), .12); cil((x, my + .217, 3.79), (x, my + .213, 3.775), .10, luzm('#ffd28a', 14), .10)
    # equipo al fondo: Memo empuja un estuche y Beto recibe la pantalla
    d, g = (-.10, my + .45, .905), 6; persona('beto', dict(pelvis=(0, 0, .79), inclina=-2, mano_d=(-.34, -.10, 1.52), codo_d=(-1, .2, -.2), dedos_d=dict(d=(-.2, -.1, 1), n=(0, -1, 0), curl=.1, abre=.5), mano_i=(.22, -.16, .86), codo_i=(1, .5, 0), dedos_i=dict(curl=.6), cab=(10, -6, 4), estrella=1, cara=dict(risa=.9)), d, g, res * 1.7)
    ce = (1.10, 3.35, 0); bloque((ce[0], ce[1], .50), (.80, .58, .78), liso('#2f3f63', .5), .03); [bloque((ce[0] + sx * .39, ce[1] - .28, .50), (.05, .05, .80), tr, .01) for sx in (-1, 1)]; [bloque((ce[0], ce[1] - .285, z), (.80, .04, .05), tr, .01) for z in (.13, .60, .87)]; [cil((ce[0] + sx * .3, ce[1] - .27, .055), (ce[0] + sx * .3, ce[1] - .21, .055), .055, liso('#1d1a19', .7)) for sx in (-1, 1)]
    d, g = (1.78, 3.42, 0), -84; persona('memo', dict(pelvis=(0, .06, .76), inclina=20, pie_d=(-.1, -.12, .095), pie_i=(.1, .32, .12), punta_i=(6, 25), mano_d=(-.17, -.40, .88), mano_i=(.17, -.40, .88), dedos_d=dict(d=(0, -.6, 1), n=(0, -1, 0), curl=.1), dedos_i=dict(d=(0, -.6, 1), n=(0, -1, 0), curl=.1), cab=(24, -8, 0), cara=dict(risa=.8)), d, g, res * 1.5)
    # apretón de manos
    C = v(-.01, -.10, .97); d1, g1 = (-.45, .06, 0), 48; l = lambda p: loc('karla', d1, g1, p); d2, g2 = (.43, .10, 0), -50; l2 = lambda p: loc('cliente', d2, g2, p)
    persona('karla', dict(pelvis=(0, 0, .80), inclina=4, mano_d=l(C + v(-.085, -.015, 0)), codo_d=(-.8, .5, -.7), dedos_d=dict(d=l(C + v(.1, 0, .0)) - l(C + v(-.1, 0, 0)), n=l(C + v(0, .1, 0)) - l(C), curl=.42, abre=.1, pulgar=.35), mano_i=(.10, -.20, .88), codo_i=(1, .3, -.6), dedos_i=dict(d=(-1, -.15, .1), n=(0, -.2, 1), curl=.25), cab=(-6, -5, 5), cara=dict(risa=.95, mira=(3, -4), ceja=.6, abre=.9)), d1, g1, res)
    Rk = Matrix.Translation(d1) @ Matrix.Rotation(math.radians(g1), 4, 'Z'); tb = bloque((0, 0, 0), (.26, .018, .19), liso('#2a2f38', .3, coat=.5), .012); tb.matrix_world = Rk @ Matrix.Translation((.045, -.205, .965)) @ Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(math.radians(6), 4, 'Y')
    persona('cliente', dict(pelvis=(0, 0, .80), inclina=6, mano_d=l2(C + v(.085, .02, .0)), codo_d=(-.8, .5, -.7), dedos_d=dict(d=l2(C + v(-.1, 0, 0)) - l2(C + v(.1, 0, 0)), n=l2(C + v(0, -.1, 0)) - l2(C), curl=.42, abre=.1, pulgar=.35), mano_i=(.27, -.08, .76), cab=(4, 0, -6), cara=dict(risa=1.0, mira=(-2, -2), ceja=.7, abre=.82)), d2, g2, res)
    ciudad(-60, 60, 34, 130, 500, 14, z=-3, base=1.6, semilla=21); cerro(-6, 300, 280, 76, -4, col=('#3a3f6a', '#6a5f8a', '#c07f7a'), semilla=5)
    cielo([(-1, '#6e4a3c'), (-.02, '#ffb067'), (.12, '#ffc58b'), (.32, '#f0a59a'), (.60, '#7a78b4'), (1, '#36488a')], .85); sol((-.75, .55, -.38), 4.2, '#ffb978', 3); area((1.6, -3.2, 2.5), (0, 0, 1.2), 2.2, 120, '#ffe9d6'); area((0, my - 2.4, 3.4), (0, my + 2, 1.4), 2.5, 160, '#ffd9a0'); bruma('#ffbe92', 14, 420, .55); camara((0, -3.38, 1.28), (0, .4, 1.42), 38, 3.6, (0, 0, 1.3)); return dict(exp=.0)


def regreso(res):
    """Noche de Año Nuevo: la misma puerta. Lucía corre a los brazos de Beto."""
    calle(True); cerro(-34, 420, 300, 148, -17, col=('#141f45', '#25356a', '#3d4c85'))
    d, g = (-.68, .02, 0), 56
    persona('beto', dict(pelvis=(0, 0, .43), inclina=4, pie_i=(.10, .37, .09), rodilla_i=(.1, -1, -.8), punta_i=(4, 55), pie_d=(-.14, -.33, .095), rodilla_d=(-.25, -1, 1), cab=(-8, 0, 6), mano_d=(-.42, -.32, .84), codo_d=(-1, .4, -.5), dedos_d=dict(d=(-.35, -1, .25), n=(1, -.2, .2), curl=.12, abre=.6), mano_i=(.42, -.26, .78), codo_i=(1, .4, -.5), dedos_i=dict(d=(.35, -1, .3), n=(-1, -.2, .2), curl=.12, abre=.6), estrella=1, cara=dict(risa=1.0, mira=(2, 0), abre=.80, pena=1, ceja=.8)), d, g, res)
    d2, g2 = (.20, .22, .10), -58
    persona('lucia', dict(pelvis=(0, 0, .84), inclina=16, pie_d=(-.09, -.24, .30), rodilla_d=(-.1, -1, .2), punta_d=(0, -15), pie_i=(.09, .34, .34), rodilla_i=(.1, -1, -.3), punta_i=(0, 55), cab=(2, -14, -4), mano_i=(.40, -.24, 1.22), mano_d=(-.40, -.26, 1.16), codo_i=(.9, .3, -.6), codo_d=(-.9, .3, -.6), dedos_i=dict(d=(.4, -1, .5), n=(-.6, -.8, 0), curl=.10, abre=.7), dedos_d=dict(d=(-.4, -1, .5), n=(.6, -.8, 0), curl=.10, abre=.7), cara=dict(risa=1.0, mira=(0, 0), abre=1.0, ceja=.9, pena=.4)), d2, g2, res, ropa='vestido')
    persona('ana', dict(pelvis=(0, 0, .80), inclina=2, ladeo=-3, mano_d=(-.05, -.17, 1.07), codo_d=(-1, .1, -.5), dedos_d=dict(d=(1, -.1, .4), n=(0, 1, 0), curl=.2), mano_i=(.06, -.19, .98), codo_i=(1, .1, -.5), dedos_i=dict(d=(-1, -.1, .3), n=(0, 1, 0), curl=.25), cab=(-14, 6, -9), cara=dict(risa=.8, mira=(-6, -8), ceja=.6, pena=1, abre=.85)), (.60, .82, .14), -14, res)
    persona('meche', dict(pelvis=(0, 0, .80), inclina=5, mano_d=(-.05, -.24, .90), codo_d=(-1, .1, -.4), dedos_d=dict(d=(1, -.2, .3), n=(0, .6, -.6), curl=.35), mano_i=(.05, -.24, .92), codo_i=(1, .1, -.4), dedos_i=dict(d=(-1, -.2, .3), n=(0, .6, -.6), curl=.35), cab=(-10, 6, 6), cara=dict(risa=.75, boca='cerrada', mira=(-8, -6), ceja=.6, pena=.9, abre=.8)), (.99, .44, .14), -34, res)
    cajaherr((-.90, -.66, 0), 30); perro((.52, -.34, 0), -46, .85, (-6, -12, 5), res=res)
    papel_picado((-2.6, 2.2, 3.35), (.10, .80, 2.42), 6, cae=.16, semilla=2)
    cielo([(-1, '#0a1026'), (-.02, '#4a3f72'), (.10, '#3a3c78'), (.30, '#212c62'), (1, '#0c1538')], .75); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=9, location=Vector((-.15, -3.3, .75)) + Vector((-.215, 1, .52)).normalized() * 520); o = bpy.context.object; o.data.materials.append(luzm('#fff2d2', 3.2)); o.visible_diffuse = False
    area((.70, 2.1, 1.5), (.0, -.6, .6), .9, 105, '#ffb45e', 1.5); punto((.72, 1.45, 1.75), 34, '#ffc27a', .15); punto((1.41, .63, 1.55), 13, '#ffb45e', .07); area((-2.4, -2.6, 2.8), (0, .2, .8), 2.2, 52, '#9db4ff'); area((1.0, -3.0, 1.5), (-.4, .1, .9), 1.2, 62, '#ffcf9a'); sol((.4, -1, -.7), .35, '#8fa6ff', 3)
    bruma('#3b3a72', 20, 640, .50, ('luz#fff2d23.2', 'ventc1')); camara((-.13, -3.30, .84), (.01, .2, 1.14), 32, 4.5, (0, .15, 1)); return dict(exp=.25)


def terraza(res):
    """Medianoche: la familia en la azotea; Lucía levanta la estrella hacia los fuegos."""
    bloque((0, 0, -.1), (9, 6, .2), muro('#7d4a36', esc=16), .01); bloque((0, 1.02, .42), (9, .22, .86), muro('#e58b3f'), .03); bloque((0, 1.02, .89), (9.1, .34, .09), muro('#f6e8cc'), .02)
    d, g = (-.02, .16, 0), 214
    persona('beto', dict(pelvis=(0, 0, .80), inclina=-2, pie_d=(-.12, 0, .095), pie_i=(.12, 0, .095), mano_d=(-.17, -.19, 1.12), codo_d=(-1, .1, -.6), dedos_d=dict(d=(.5, -.3, .8), n=(.4, 1, 0), curl=.6), mano_i=(.17, -.19, 1.12), codo_i=(1, .1, -.6), dedos_i=dict(d=(-.5, -.3, .8), n=(-.4, 1, 0), curl=.6), cab=(40, -10, 0), cara=dict(risa=.9, mira=(4, 6), abre=.88, pena=.6)), d, g, res)
    fx, fy = math.sin(math.radians(g)), -math.cos(math.radians(g)); d2 = (d[0] - fx * .205, d[1] - fy * .205, .845); E = mundo('lucia', d2, 216, (.40, -.24, 1.735))
    persona('lucia', dict(sentada=1, pelvis=(0, 0, .80), inclina=0, pie_d=(-.20, -.40, .36), rodilla_d=(-.35, -1, .2), pie_i=(.20, -.40, .36), rodilla_i=(.35, -1, .2), cab=(38, -14, -4), mano_i=(.38, -.20, 1.53), codo_i=(1, .2, -.4), dedos_i=dict(d=(.1, -.15, 1), n=(-.3, -1, 0), curl=.35, pulgar=.5, abre=.2), mano_d=(-.42, -.14, 1.40), codo_d=(-1, .2, -.4), dedos_d=dict(d=(-.4, 0, 1), n=(0, -1, 0), curl=.1, abre=.7), cara=dict(risa=1, mira=(4, 8), ceja=.9)), d2, 216, res, ropa='vestido'); estrella(E, .125, rot(-8, 0, 6)); punto(E + v(-.10, -.42, .14), 7, '#ffd9a8', .08)
    persona('ana', dict(pelvis=(0, 0, .80), ladeo=9, inclina=0, mano_d=(-.05, -.18, 1.05), codo_d=(-1, .1, -.5), dedos_d=dict(d=(1, -.1, .4), n=(0, 1, 0), curl=.2), mano_i=(.08, -.22, .98), codo_i=(1, 0, -.4), dedos_i=dict(d=(-1, -.2, .2), n=(0, 1, 0), curl=.3), cab=(44, -10, 4), cara=dict(risa=.9, mira=(4, 6), abre=.88, pena=.5)), (.60, .24, 0), 222, res)
    persona('meche', dict(pelvis=(0, 0, .80), mano_d=(-.05, -.24, .92), codo_d=(-1, .1, -.4), dedos_d=dict(d=(1, -.2, .3), n=(0, .6, -.6), curl=.35), mano_i=(.05, -.24, .94), codo_i=(1, .1, -.4), dedos_i=dict(d=(-1, -.2, .3), n=(0, .6, -.6), curl=.35), cab=(46, -10, 3), cara=dict(risa=.8, mira=(4, 6), abre=.88, pena=.6)), (-.70, .22, 0), 212, res)
    # doce uvas, sidra y flores sobre el pretil
    for x in (-.45, .22, .34): cil((x, .98, .935), (x, .98, 1.05), .030, mat('vidrio', hx('#fff4dd'), .05, trans=.9), .042); mata([((x, .98, 1.04), (.028, .028, .02))], 26, .02, ('#7fa83c', '#9cc24e'), 5)
    maceta((1.02, 1.0, .93), .13, alto=1.2, flor=('#d6246e', '#e84a8a'), s=3); maceta((-1.16, 1.0, .93), .12, alto=1.4, flor=('#f4b23c', '#ee8434'), s=8)
    for x in (-.98, .82): cil((x, .98, .935), (x, .98, 1.10), .055, mat('farol', hx('#ffcf8a'), .5, emis=hx('#ffb45e'), fuerza=5), .05); punto((x, .80, 1.10), 5, '#ffb45e', .06)
    ciudad(-130, 130, 40, 300, 3600, 14, z=-24, noche=True, base=1.7, semilla=8, prende=.34); bloque((0, 300, -25.5), (1400, 620, 3), liso('#121a38', .95), 0); cerro(6, 470, 470, 146, -24, col=('#0f1a44', '#26346a', '#5a4a80'))
    fuego((-42, 330, 112), 34, ('#ffb52e', '#ff8a1c', '#ffd878'), 110, 1); fuego((54, 350, 104), 25, ('#f0202a', '#ff5a2a', '#e01020'), 90, 2); fuego((8, 380, 152), 20, ('#ff7a1c', '#ffb040'), 80, 3); fuego((-90, 380, 66), 16, ('#ffc860', '#ffe0a0'), 60, 4); fuego((92, 390, 146), 14, ('#ffa040', '#f0303a'), 60, 5)
    cielo([(-1, '#0a1026'), (-.02, '#c0708a'), (.12, '#7a568e'), (.30, '#34387a'), (.55, '#18245a'), (1, '#0b1436')], .60); area((-3.0, 2.6, 3.8), (0, 0, 1.5), 2.0, 300, '#ffc27a'); area((2.4, 4.2, 3.4), (.2, 0, 1.3), 1.8, 170, '#ff7a5c'); area((-.8, -3.4, 2.6), (0, .2, 1.3), 2.4, 40, '#a9b8ff'); area((1.8, -1.6, 1.5), (0, .2, 1.4), 1.2, 22, '#ffc890')
    bruma('#5a4a82', 30, 640, .34, ('fuego', 'ventc1')); camara((.0, -3.55, 1.62), (0, .3, 1.93), 34, 5.6, (0, .3, 1.6)); return dict(exp=.15)


def felicitacion(res):
    """Primer amanecer de 2027: todas las personas de la historia, juntas."""
    bloque((0, 3, -.1), (30, 14, .2), muro('#d9a878', esc=12), 0); bloque((0, 2.6, .30), (14, .24, .62), muro('#e58b3f'), .03); bloque((0, 2.6, .65), (14, .34, .09), muro('#f6e8cc'), .02)
    sal = lambda s: dict([('mano_' + s, ((.36 if s == 'i' else -.36), -.10, 1.50)), ('codo_' + s, ((1 if s == 'i' else -1), .1, -.5)), ('dedos_' + s, dict(d=((.12 if s == 'i' else -.12), 0, 1), n=(0, -1, 0), curl=.06, abre=.7))])
    fila = [('memo', -1.0, .92, 14, {**sal('d'), 'mano_i': (.24, -.1, .75), 'cab': (-4, -2, 4)}, dict(risa=1)), ('cliente', .96, .95, -14, {**sal('i'), 'mano_d': (-.24, -.1, .75), 'cab': (4, 0, -5)}, dict(risa=.9)),
            ('ana', -.30, .72, 8, dict(mano_d=(-.24, -.1, .75), mano_i=(.26, -.06, .84), cab=(6, 2, 7)), dict(risa=.85, abre=.9)), ('karla', .36, .78, -8, {'mano_i': (.25, -.08, .76), 'mano_d': (-.25, -.08, .76), 'cab': (-2, 0, -6)}, dict(risa=1))]
    for q, x, y, g, po, ca in fila: persona(q, dict(pelvis=(0, 0, .80), cara=ca, **po), (x, y, 0), g, res)
    persona('meche', dict(pelvis=(0, 0, .80), mano_d=(-.05, -.24, .90), codo_d=(-1, .1, -.4), dedos_d=dict(d=(1, -.2, .3), n=(0, .6, -.6), curl=.35), mano_i=(.05, -.24, .92), codo_i=(1, .1, -.4), dedos_i=dict(d=(-1, -.2, .3), n=(0, .6, -.6), curl=.35), cab=(6, 2, 7), cara=dict(risa=.9, abre=.85)), (-.68, .18, 0), 14, res)
    d, g = (.10, -.02, 0), -4; persona('beto', dict(pelvis=(0, 0, .43), inclina=3, pie_i=(.12, .37, .09), rodilla_i=(.2, -1, -.8), punta_i=(4, 55), pie_d=(-.15, -.33, .095), rodilla_d=(-.2, -1, 1), cab=(6, 2, 6), mano_d=(-.15, -.22, .59), codo_d=(-1, .3, .25), dedos_d=dict(d=(.05, -1, -.12), n=(0, -.1, -1), curl=.42), mano_i=(.36, .20, .70), codo_i=(1, .1, -.5), dedos_i=dict(d=(1, .1, .1), n=(0, -1, 0), curl=.2), estrella=1, cara=dict(risa=.95, abre=.88, pena=.6)), d, g, res)
    persona('lucia', dict(pelvis=(0, 0, .80), cab=(-4, -4, -6), ladeo=-4, **{**sal('i'), 'mano_i': (.40, -.10, 1.62)}, mano_d=(-.30, .02, .98), cara=dict(risa=1, ceja=.8)), (.64, -.06, 0), -10, res, ropa='vestido')
    perro((-.36, -.34, 0), 10, .9, (4, -4, 8), res=res)
    ciudad(-95, 95, 30, 260, 2200, 9, z=-15, base=1.6, semilla=8); bloque((0, 300, -16.5), (1400, 560, 3), liso('#a99a78', .95), 0); cerro(-6, 420, 300, 104, -15, col=('#4c4c8c', '#8a6c98', '#e0a28c'))
    papel_picado((-2.1, 1.2, 6.14), (2.1, 1.2, 6.14), 7, cae=.12, semilla=6, k0=1, colores=('#d10a14', '#ee8434', '#2f5fa8', '#e2a93b')); S = Vector((-.012, 1, .176)).normalized(); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=15, location=Vector((0, -5.0, 1.45)) + S * 520); o = bpy.context.object; o.data.materials.append(luzm('#fff6dd', 7)); o.visible_diffuse = o.visible_glossy = False
    cielo([(-1, '#b08a68'), (-.02, '#ffc98a'), (.12, '#ffdca6'), (.32, '#ffeccb'), (1, '#ffe2b8')], 1.0, 2.6); sol((.14, -1, -.45), 3.2, '#ffcf96', 3); area((-1.8, -4.6, 3.0), (0, 0, 1), 3.0, 290, '#fff1e2'); bruma('#ffdcae', 24, 640, .36, ('luz#fff6dd7',), 1.5); camara((0, -5.2, 1.45), (0, .4, 2.27), 34, 6, (0, .3, 1)); return dict(exp=.0)


CUADROS = {1: amanecer, 2: azotea, 3: escenario_, 4: regreso, 5: terraza, 6: felicitacion}
if __name__ == '__main__':
    n, sal = int(sys.argv[1]), sys.argv[2]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 12; det = float(sys.argv[5]) if len(sys.argv) > 5 else 1.6
    t = time.time(); limpia(); k = CUADROS[n](det); print('escena', round(time.time() - t), 's', flush=True); render(sal, pct=pct, spp=spp, **k)
