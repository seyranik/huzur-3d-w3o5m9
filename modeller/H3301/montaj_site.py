# Site montajı: mevcut H3301.glb (sepet + parça 1-7 + dolap kapağı) korunur, eski raylar silinir,
# yerine frenli ray v3 (parca8_ray_frenli.py) iki kat (Alt/Ust) olarak konur. Kızak hareketleri her karede
# build(pull) ile ölçülen konumlardan (probe json) alınır.
import bpy, os, sys, json, glob, importlib.util
from mathutils import Vector, Matrix
RF = os.environ["RF"]; sys.path.insert(0, RF)
spec = importlib.util.spec_from_file_location("p8f", os.environ.get("SCRIPT", os.path.join(RF, "parca8_ray_frenli.py"))); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
FR = 48; MM = 0.001
D = {}
for f in glob.glob(os.environ["PROBE"]): D.update(json.load(open(f)))
# OLCEK=0: SRC zaten PMAX yoluna ölçekli (SRC=H3301_frensiz.glb), sepet hareketi yeniden ölçeklenmez
PMAX = float(os.environ.get('PMAX', '440'))   # frensiz: uç kızak tam açıkta 449.6 (13 Ara foto, vida orta pencerede)
pulls = [PMAX*f/FR for f in range(FR + 1)]
for p in pulls: assert str(float(p)) in D, p
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.environ["SRC"])
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 0; sc.frame_end = FR
def fcs(act):
    out = list(getattr(act, "fcurves", []) or [])
    for lay in getattr(act, "layers", []):
        for st in lay.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
for o in sc.objects:
    ad = o.animation_data
    if ad and ad.action:
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        if PMAX != 440.0 and os.environ.get("OLCEK", "1") == "1" and not o.name.startswith("Ray"):
            for fc in fcs(ad.action):
                if fc.data_path == "location":
                    for k in fc.keyframe_points:
                        k.co.y *= PMAX/440.0; k.handle_left.y *= PMAX/440.0; k.handle_right.y *= PMAX/440.0
            print("olcek", o.name)
def desc(o): 
    out = []
    for c in o.children: out += [c] + desc(c)
    return out

# Sepet klipsleri (SCRIPT=frenli ya da frensiz betik): frenli uç kızakta vidalar ön boyuna oval (önden 32.7) ve arka oval (önden 329.3, mavi tırnak-mandal arası) içinden geçer
bpy.context.scene.frame_set(0)
KLIPS = {"0": 32.7, "1": P.FI_OVAL if hasattr(P, "FI_OVAL") else P.L_IC - 30.8}   # frensiz: arka grup oval, arka uçtan 30.8
for tag in ("Alt", "Ust"):
    E = bpy.data.objects[f"Ray_{tag}"]; Ei = E.matrix_world.inverted()
    for k, u in KLIPS.items():
        grp = [bpy.data.objects[f"{tag}_{n}{k}"] for n in ("Plastik", "Sac", "M4", "Somun")]
        M = Ei @ grp[2].matrix_world
        xs = [(M @ v.co).x for v in grp[2].data.vertices]; xc = (min(xs) + max(xs)) / 2 / MM
        d = (u - xc) * MM
        T = E.matrix_world @ Matrix.Translation((d, 0, 0)) @ Ei
        for o in grp: o.matrix_world = T @ o.matrix_world
        print("klips", tag, k, round(xc, 1), "->", u)
STRETCH = ("Fren_PistonMili", "Fren_YaySag", "Fren_YaySol")
CAGE = {"BilyeDis1": "Ray_KafesDis1", "BilyeDis-1": "Ray_KafesDis-1", "BilyeIc1": "Ray_KafesIc", "BilyeIc-1": "Ray_KafesIc"}
for tag in ("Alt", "Ust"):
    E = bpy.data.objects[f"Ray_{tag}"]
    for o in desc(E): bpy.data.objects.remove(o, do_unlink=True)
    before = set(bpy.data.objects)
    P.build(0.0)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.select_all(action="DESELECT")
    cur = [o for o in new if o.type == "CURVE"]
    for o in cur: o.select_set(True)
    if cur: bpy.context.view_layer.objects.active = cur[0]; bpy.ops.object.convert(target="MESH")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in list(bpy.data.objects):
        if o not in before and o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    for o in new:
        n0 = o.name
        if tuple(o.rotation_euler) != (0.0, 0.0, 0.0):   # dönüşü mesh'e işle: aşağıdaki sx uzaması ray boyunca (X) çalışsın (piston mili)
            o.data.transform(o.rotation_euler.to_matrix().to_4x4()); o.rotation_euler = (0, 0, 0)
        for c in o.users_collection: c.objects.unlink(o)
        sc.collection.objects.link(o)
        o.name = n0.replace("Ray_", f"Ray{tag}_", 1)
        o.parent = E; o.matrix_parent_inverse = Matrix.Identity(4)
        b = Vector(o.location)
        A = D["0.0"][n0]
        anim = False
        for f, p in enumerate(pulls):
            Bd = D[str(float(p))].get(n0)
            if Bd is None:
                o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f); anim = True; continue
            L0 = A[1] - A[0]; Lp = Bd[1] - Bd[0]
            sx = Lp / L0 if (L0 > 1e-9 and abs(Lp - L0) > 1e-6) else 1.0
            dx = Bd[0] - b.x - sx*(A[0] - b.x)
            d = Vector((dx, (Bd[2]+Bd[3]-A[2]-A[3])/2, (Bd[4]+Bd[5]-A[4]-A[5])/2))
            o.location = b + d; o.scale = (sx, 1, 1)
            if d.length > 1e-7 or abs(sx - 1) > 1e-6 or anim: anim = True
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        ad = o.animation_data
        if not anim:
            o.location = b; o.scale = (1, 1, 1)
            if ad and ad.action: a = ad.action; o.animation_data_clear(); bpy.data.actions.remove(a)
    print(tag, "parca", len(new))
for o in sc.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        try:
            for lay in ad.action.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        except AttributeError: pass
        tr = ad.nla_tracks.new(); tr.name = "Ac"; tr.strips.new("Ac", 0, ad.action); ad.action = None
for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
sc.frame_set(0)
out = os.environ["GLB"]
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_yup=True, export_animations=True,
                          export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_frame_range=True)
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
print("TAMAM", os.path.getsize(out))
