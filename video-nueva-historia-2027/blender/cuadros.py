"""Los momentos del corto. Uso: python3 cuadros.py <1–6> <salida.png> [pct] [muestras] [detalle]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taller import *; from personajes import *; from figura import *; from escenario import *


def loc(quien, donde, giro, p):
    """Punto del mundo → coordenadas del personaje."""
    M = Matrix.Translation(donde) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(PERS[quien]['esc'], 4); return tuple(M.inverted() @ Vector(p))


def amanecer(res):
    calle(); cerro(-24, 420, 262, 128, -17, col=('#40506a', '#7d7f86', '#c99a80'))
    E = v(.02, .10, 1.00)
    d, g = (-.52, .12, 0), 56; l = lambda p: loc('beto', d, g, p)
    persona('beto', dict(pelvis=(0, 0, .43), inclina=9, giro_torso=0, pie_d=(-.10, .37, .09), rodilla_d=(-.1, -1, -.8), punta_d=(-4, 55), pie_i=(.12, -.34, .095), rodilla_i=(.1, -1, 1), cab=(-6, 6, 4),
        mano_d=l(E + v(-.12, -.05, -.09)), codo_d=(-.6, .3, -1), dedos_d=dict(d=(.35, -1, .1), n=(.2, 0, 1), curl=.45, abre=.3), mano_i=(.17, -.36, .56), codo_i=(.8, .2, -.2), dedos_i=dict(d=(-.2, -1, -.35), n=(0, 0, -1), curl=.35),
        cara=dict(risa=.75, boca='abierta', mira=(6, -2), abre=.86, pena=.7, ceja=.5)), d, g, res)
    d2, g2 = (.50, .44, .14), -50; l2 = lambda p: loc('lucia', d2, g2, p)
    persona('lucia', dict(pelvis=(0, 0, .80), inclina=4, pie_d=(-.10, -.05, .095), pie_i=(.10, .05, .095), cab=(2, -6, -6), mano_i=l2(E + v(.09, .05, -.06)), mano_d=l2(E + v(.09, -.07, -.05)), codo_i=(.7, .5, -.7), codo_d=(-.7, .5, -.7),
        dedos_i=dict(curl=.55, abre=.2), dedos_d=dict(curl=.55, abre=.2), cara=dict(risa=.95, mira=(-4, -4), abre=1.0, ceja=.7)), d2, g2, res)
    estrella(E, .098, rot(12, 0, 8)); cajaherr((-.60, -.62, 0), 24)
    papel_picado((-2.4, 2.4, 2.75), (.12, .80, 2.55), 6, cae=.22, semilla=2); papel_picado((-2.4, 6, 2.5), (.3, 5.2, 2.7), 7, cae=.25, semilla=4, k0=2)
    cielo([(-1, '#7a5a48'), (-.02, '#ffb56e'), (.10, '#ffc88a'), (.28, '#f2b79a'), (.55, '#7f8fc0'), (1, '#3f5a9a')], .75)
    S = Vector((-.05, 1, .205)).normalized(); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=11, location=Vector((-.15, -2.9, .75)) + S * 520); o = bpy.context.object; o.data.materials.append(luzm('#fff0c8', 9)); o.visible_diffuse = o.visible_glossy = False
    sol((.16, -1, -.30), 5.2, '#ffb673', 2.5); area((-2.0, -3.6, 2.4), (0, 0, .9), 2.6, 120, '#ffe6cc'); punto((.75, 1.35, 1.75), 26, '#ffc27a', .15); area((1.7, -1.4, 1.6), (.3, .3, .9), .8, 14, '#ffd9b0')
    bruma('#ffc890', 14, 520, .80, ('luz#fff0c89',)); camara((-.15, -2.9, .78), (-.08, .2, 1.10), 34, 4.0, (0, .1, 1))
    return dict(exp=.05)


CUADROS = {1: amanecer}
if __name__ == '__main__':
    n, sal = int(sys.argv[1]), sys.argv[2]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 12; det = float(sys.argv[5]) if len(sys.argv) > 5 else 1.6
    t = time.time(); limpia(); k = CUADROS[n](det); print('escena', round(time.time() - t), 's', flush=True); render(sal, pct=pct, spp=spp, **k)
