import sys, os, json, time, bpy
RF = "/home/user/huzur-3d-w3o5m9/modeller/Ray_Frenli"
sys.path.insert(0, RF)
import importlib.util
spec = importlib.util.spec_from_file_location("p8f", os.environ.get("SCRIPT", os.path.join(RF, "parca8_ray_frenli.py"))); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
pulls = [float(x) for x in sys.argv[sys.argv.index("--")+1].split(",")]
out = {}
for p in pulls:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.time()
    T3 = os.environ.get('T3F')
    P.build(p, (P.XM0 - max(0.0, p - float(T3))) if T3 else None)
    bpy.context.view_layer.update()
    d = {}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE"): continue
        if o.type == "MESH":
            vs = [o.matrix_world @ v.co for v in o.data.vertices]
        else:
            from mathutils import Vector
            vs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if not vs: continue
        d[o.name] = [min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs), o.type]
    out[str(p)] = d
    print("pull", p, "t", round(time.time()-t,1), "n", len(d), flush=True)
json.dump(out, open(os.environ["OUT"], "w"))
