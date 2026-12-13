import sys, os, runpy, bpy
from mathutils import Vector
os.environ.update(dict(NORENDER="1", SHOT="ray", ITEMS="0", PULL="0.0"))
sys.argv = ["h3301.py", "onizleme", "/home/claude/sise/exp_tmp"]
runpy.run_path("/home/claude/sise/h3301.py", run_name="__main__")
OPEN = 0.40
prod = [o for o in bpy.data.objects if any(c.name in ("H3301", "Raylar") for c in o.users_collection)
        and not o.name.startswith("SiseKapak") and o.type in ("MESH", "CURVE") and not o.hide_render]
for o in list(bpy.data.objects):
    if o not in prod: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
for o in prod: o.select_set(True)
bpy.context.view_layer.objects.active = prod[0]
bpy.ops.object.convert(target="MESH")
objs = [o for o in bpy.data.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
FIXED = ("_DisRay", "_Dil", "_FrenUnitesi", "_FrenPiston", "_OnTampon", "_DolapVida", "_ArkaVida")
def factor(n):
    if any(k in n for k in FIXED): return 0.0
    if "_BilyeDis" in n: return 0.25
    if "_OrtaKizak" in n: return 0.5
    if "_BilyeIc" in n: return 0.75
    return 1.0
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 49
cnt = {}
for o in objs:
    o.location -= off
    f = factor(o.name); cnt[f] = cnt.get(f, 0) + 1
    if f == 0: continue
    base = o.location.copy()
    o.location = base; o.keyframe_insert("location", frame=1)
    o.location = base + Vector((0, -OPEN * f, 0)); o.keyframe_insert("location", frame=49)
    o.location = base
for o in objs:
    ad = o.animation_data
    if ad and ad.action:
        tr = ad.nla_tracks.new(); tr.name = "Ac"
        st = tr.strips.new("Ac", 1, ad.action); ad.action = None
print("GRUPLAR", cnt, "BOYUT", [round((mx[i]-mn[i])*1000,1) for i in range(3)])
bpy.ops.export_scene.gltf(filepath="/home/claude/h3d/H3301.glb", export_format="GLB", export_apply=True,
                          export_yup=True, export_animations=True, export_animation_mode="NLA_TRACKS",
                          export_force_sampling=True, export_frame_range=True)
print("TAMAM", os.path.getsize("/home/claude/h3d/H3301.glb"))
