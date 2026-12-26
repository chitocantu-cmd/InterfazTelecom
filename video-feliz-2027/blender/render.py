"""Render por cuadros. Uso: python render.py --out DIR --a 0 --b 1710 --step 1 --pct 75 --spp 12"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import world as W, city, numerals as N, timeline as TL
from mathutils import Vector, Quaternion

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--a", type=float, default=0)
ap.add_argument("--b", type=float, default=TL.N)
ap.add_argument("--step", type=float, default=1)
ap.add_argument("--frames", default="")
ap.add_argument("--pct", type=int, default=75)
ap.add_argument("--spp", type=int, default=6)
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--export", default="")
ap.add_argument("--mb", type=int, default=1)
A = ap.parse_args()

sc = W.reset(dict(pct=A.pct, spp=A.spp, thr=0.1, min=4, threads=A.threads, view="Khronos PBR Neutral", look="None"))
W.sky(); W.water()
groups = {}


def grab(name, fn):
    before = set(bpy.data.objects)
    r = fn()
    groups[name] = [o for o in bpy.data.objects if o not in before]
    return r


frames = [int(x) for x in A.frames.split(",")] if A.frames else list(np.arange(A.a, A.b, A.step).astype(int))
need = set()
for f in frames:
    need |= TL.params(f / TL.FPS)[1]
if A.export:
    need = {"n2026", "cables", "city", "cd3", "cd2", "cd1", "n2027", "logo", "skyline"}
if "city" in need:
    grab("city", lambda: city.build())
if need & {"n2026", "cables"}:
    grab("n2026", lambda: N.build2026())
    groups["cables"] = [o for o in groups["n2026"] if o.name.startswith("cab")]
    groups["n2026"] = [o for o in groups["n2026"] if not o.name.startswith("cab")]
for ch in "321":
    if "cd" + ch in need:
        grab("cd" + ch, lambda: N.count_digit(ch))
if "n2027" in need:
    root27, bulbs = grab("n2027", lambda: W.marquee(["20", "27"]))
if "logo" in need:
    LOGO, BARS, LBODY = grab("logo", lambda: N.logo(18.4))
    LOGO.location = (0, 0, 26.3)
if "skyline" in need:
    grab("skyline", city.skyline)
cam = W.camera()
P, T, L, R = TL.track()

if A.export:
    import export_scene
    export_scene.run(A.export, groups, TL, locals())
    sys.exit()

# cámara con claves por cuadro: el desenfoque de movimiento de Cycles las interpola
cam.rotation_mode = "QUATERNION"
qprev = None
lo, hi = max(0, min(frames) - 2), min(TL.N - 1, max(frames) + 2)
for i in range(lo, hi + 1):
    p, t = Vector(P[i]), Vector(T[i])
    q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), R[i])
    if qprev is not None and q.dot(qprev) < 0:
        q.negate()
    qprev = q
    cam.location, cam.rotation_quaternion, cam.data.lens = p, q, L[i]
    cam.keyframe_insert("location", frame=i)
    cam.keyframe_insert("rotation_quaternion", frame=i)
    cam.data.keyframe_insert("lens", frame=i)
sc.frame_start, sc.frame_end = 0, TL.N
os.makedirs(A.out, exist_ok=True)
CUTS = {round(s[0] * TL.FPS) for s in TL.SHOTS.values()} | {round(s[1] * TL.FPS) - 1 for s in TL.SHOTS.values()}
t00 = time.time()
done = 0
for f in frames:
    path = os.path.join(A.out, f"{f:04d}.jpg")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    t = f / TL.FPS
    v, g = TL.params(t)
    for k, x in v.items():
        W.setv(k, x)
    for name, obs in groups.items():
        for o in obs:
            o.hide_render = name not in g
    # golpes de escala
    for ch, b in zip("321", TL.BEATS):
        if "cd" + ch in g:
            d = t - b
            s = 1 + 0.10 * np.exp(-max(d, 0) * 9) * np.cos(max(d, 0) * 22) if d >= 0 else 0.9 + 0.2 * (d + 0.14) / 0.14
            r = groups["cd" + ch][0]
            r.scale = (s, s, s)
            r.rotation_euler = (0, 0, 0.10 * (d - 0.4) * (1 if ch != "2" else -1))
    if "n2027" in g:
        d = t - TL.HIT
        s = 1 + 0.07 * np.exp(-d * 5.5) * np.cos(d * 17)
        root27.scale = (s, s, s)
    if "logo" in g:
        for i, (bx, h, cx, cz, ob) in enumerate(BARS):
            d = t - (TL.BAR_T0 + i * 0.045)
            k = 0 if d < 0 else 1 - np.exp(-d * 8) * np.cos(d * 15)
            ob.scale = (1, 1, 1)
            ob.location = (0, 0, 0)
            zb = cz - h / 2
            # crece desde su base, como nivel de audio
            ob.scale = (1, 1, max(k, 1e-3))
            ob.location = (0, 0, (1 - max(k, 1e-3)) * (N.LOGO_BASE))
            for c in ob.children:
                c.hide_render = d < 0
    sc.frame_set(f)
    cam.data.shift_y = TL.shift(t)
    sc.render.use_motion_blur = bool(A.mb and f not in CUTS and np.linalg.norm(P[min(f + 1, TL.N - 1)] - P[f]) > 0.12)
    sc.render.motion_blur_shutter = 0.55
    use_dof = t < 3.3 or t >= 21.2
    cam.data.dof.use_dof = use_dof
    if use_dof:
        cam.data.dof.focus_distance = float(np.linalg.norm(T[f] - P[f])) if t < 21.2 else float(abs(P[f][1]))
        cam.data.dof.aperture_fstop = 0.12 if t < 21.2 else 0.10
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    done += 1
    print(f"cuadro {f} {time.time() - t0:.1f}s  media {(time.time() - t00) / done:.1f}s", flush=True)
