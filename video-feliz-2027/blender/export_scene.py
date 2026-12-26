"""Exporta a Remotion: cámara, fuegos, oclusores (sólo profundidad) y blancos de partículas sobre cada cifra."""
import json
import os
import numpy as np
import bpy
import geo
import world as W


def tri(objs, names=None):
    V, F, n = [], [], 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != "MESH" or (names and not o.name.startswith(names)):
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))] @ np.array(o.matrix_world).T
        f = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", f)
        V.append(v[:, :3])
        F.append(f + n)
        n += len(v)
    return np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.uint32)


def run(out, groups, TL, env):
    os.makedirs(out, exist_ok=True)
    bpy.context.view_layer.update()
    TL.export(os.path.join(out, "cam.json"))
    meta, blob, off = {}, [], 0

    def put(name, arr):
        nonlocal off
        b = arr.tobytes()
        meta[name] = {"o": off, "n": int(arr.size), "t": "f" if arr.dtype == np.float32 else "u"}
        blob.append(b)
        off += len(b)
    for name, pre in (("n2026", ("c26",)), ("cd3", ("a", "b")), ("cd2", ("a", "b")), ("cd1", ("a", "b")), ("n2027", ("aro", "fondo")), ("city", ("edificios", "marco", "tarima", "led", "cerro")),
                      ("logo", ("cuerpo", "bw")), ("skyline", ("lejos", "cerro"))):
        v, f = tri(groups[name], pre)
        put(name + "_v", v)
        put(name + "_f", f)
        print(name, len(v), len(f) // 3)
    # blancos de partículas: superficie frontal + canto de cada cifra
    n = 26000
    r = np.random.default_rng(11)

    def surf(rows, depth, seed, single=None):
        if single:
            p, w = geo.glyph(single, 19.0)
            x0, _, x1, _ = p.bounds
            ps = [geo.move(p, -(x0 + x1) / 2, W.Z0 + 0.4)]
        else:
            ps = [p for _, p in geo.stacked(rows, W.H, z0=W.Z0)]
        from shapely.ops import unary_union
        u = unary_union(ps)
        a = geo.sample_poly(u, int(n * 0.62), seed)
        front = np.c_[a[:, 0], np.full(len(a), -depth / 2 - 0.12) - r.random(len(a)) * 0.25, a[:, 1]]
        rs = [np.vstack([q, q[:1]]) for q in geo.rings(u)]
        seg = np.vstack([np.c_[q[:-1], q[1:]] for q in rs])
        L = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
        k = r.choice(len(seg), n - len(a), p=L / L.sum())
        t = r.random(len(k))[:, None]
        e = seg[k, :2] * (1 - t) + seg[k, 2:] * t
        edge = np.c_[e[:, 0], r.uniform(-depth / 2, depth / 2, len(k)), e[:, 1]]
        P = np.vstack([front, edge])
        # orden espacial barajado por franjas: el enjambre viaja en cintas, no como ruido
        ang = np.arctan2(P[:, 2] - 10.5, P[:, 0]) + r.normal(0, 0.35, n)
        return P[np.argsort(ang)].astype(np.float32)
    put("t2026", surf(["20", "26"], 2.2, 1))
    for i, ch in enumerate("321"):
        put("t" + ch, surf(None, 4.0, 2 + i, ch))
    put("t2027", surf(["20", "27"], 2.4, 6))
    bars = env["BARS"]
    base = env["LOGO"].location.z + env["N"].LOGO_BASE
    meta["bars"] = [dict(x=float(b[2]), z0=float(b[3] - b[1] / 2 + env["LOGO"].location.z), z1=float(b[3] + b[1] / 2 + env["LOGO"].location.z)) for b in bars]
    json.dump(meta, open(os.path.join(out, "geo.json"), "w"))
    open(os.path.join(out, "geo.bin"), "wb").write(b"".join(blob))
    print("bytes", off)
