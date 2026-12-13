# H3301 – sepet + parça 1-7 + iki frenli ray (alt/üst), sıralı açılış animasyonu "Ac" ile GLB
import bpy, os, sys, math, importlib.util
from mathutils import Vector, Matrix
src = open("/home/claude/sise/montaj.py").read()
exec(src[:src.index("# ---- sahne")])          # sepet + parça 1-7 (sc, LEV, x_pb ... tanımlı)
sc = bpy.context.scene
# ---- dolap kapağı (sitede "Kapağı gizle" ve renk seçimi bu malzemelere bağlı: DolapAntrasitMat / Kulp)
import bmesh as _bm
def _kutu(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    me = bpy.data.meshes.new(name); b = _bm.new(); _bm.ops.create_cube(b, size=1.0); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); o.scale = (x1-x0, y1-y0, z1-z0); o.data.materials.append(m)
    bpy.context.view_layer.update(); o.data.transform(o.matrix_basis); o.matrix_basis.identity()
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2
    return o
M_KAPAK = mat("DolapAntrasitMat", (0.20, 0.21, 0.23), 0.0, 0.55)
M_KULP = mat("Kulp", (0.03, 0.03, 0.035), 0.8, 0.3)
KX0, KX1 = 0.0065 - 0.0735, 0.0065 + 0.0735          # 150'lik dolap kapağı (147 mm), sepet+ray ortası
KY1 = -0.0025; KY0 = KY1 - 0.018                       # kapak plakasının önüne vidalı 18 mm kapak
KZ0, KZ1 = -0.030, 0.686                               # 720'lik dolap gövdesi, kapak 716 mm
_kutu("Kapak", KX0, KX1, KY0, KY1, KZ0, KZ1, M_KAPAK, bevel=0.0012)
hw = (KX1 - KX0) - 0.03; xc = (KX0 + KX1)/2; zc = KZ1 - 0.045
_kutu("Kapak_Kulp", xc - hw/2, xc + hw/2, KY0 - 0.026, KY0 - 0.014, zc - 0.006, zc + 0.006, M_KULP, bevel=0.002)
for sx in (-1, 1):
    _kutu(f"Kapak_KulpAyak{sx}", xc + sx*(hw/2 - 0.008) - 0.004, xc + sx*(hw/2 - 0.008) + 0.004, KY0 - 0.016, KY0, zc - 0.005, zc + 0.005, M_KULP)
# vida başları ray iç kızak gövdesinin içinde kalmasın: M4'leri sac yüzeyine oturt (iç kızak sac üstüne biner)
sepet_objs = [o for o in sc.objects]
sac_max_x = max((o.matrix_world @ Vector(c)).x for o in sc.objects if "_Sac" in o.name for c in o.bound_box)

spec = importlib.util.spec_from_file_location("p8", "/home/claude/sise/parca8_ray.py"); P8 = importlib.util.module_from_spec(spec); spec.loader.exec_module(P8)
MM = 0.001
T2 = 440.0 * P8.ORTA_ORAN; T3 = 440.0 - T2
def cl(v, a, b): return min(max(v, a), b)
def ofs(n, p):
    xm = 2 - max(0.0, p - T3); xi = -p + 4.5
    if "OrtaKizak" in n: return xm - 2
    if any(k in n for k in ("IcKizak", "IcMavi", "Percin")): return -p
    if "KafesDis" in n or "BilyeDis" in n: return cl(22 + (xm - 2)/2, max(0, xm) + 2, min(448, xm + 324) - 152) - 22
    if "KafesIc" in n or "BilyeIc" in n: return cl(29.5 + ((xm - 2) + (xi - 4.5))/2, max(xm, xi) + 2, min(xm + 324, xi + 443.5) - 142) - 29.5
    if "Tasiyici" in n or "YayYuvasi" in n: return max(0.0, 50 - p)
    return None

FR = 48
sc.render.fps = 24; sc.frame_start = 0; sc.frame_end = FR
sepet = bpy.data.objects.new("Sepet", None); sc.collection.objects.link(sepet)
for o in sepet_objs:
    if o.parent is None: o.parent = sepet
rails = []
for tag, L in LEV.items():
    zc = (L["zf"] + L["zm"]) / 2
    before = set(bpy.data.objects)
    parts = P8.build(0.0)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.select_all(action="DESELECT")
    cur = [o for o in new if o.type == "CURVE"]
    for o in cur: o.select_set(True)
    if cur: bpy.context.view_layer.objects.active = cur[0]; bpy.ops.object.convert(target="MESH")
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in list(bpy.data.objects):
        if o not in before and o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    ic_y = max(Vector(c).y for o in new if "IcKizak" in o.name for c in o.bound_box) + 0  # iç kızağın sepete bakan yüzü (ray Y)
    E = bpy.data.objects.new(f"Ray_{tag}", None); sc.collection.objects.link(E)
    # ray X (boy) -> sepet +y, ray Y (dolap→sepet) -> sepet -x, ray Z -> sepet z
    xr0 = sac_max_x + ic_y
    E.matrix_world = Matrix(((0, -1, 0, xr0), (1, 0, 0, 0.010), (0, 0, 1, zc), (0, 0, 0, 1)))
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        sc.collection.objects.link(o)
        o.name = o.name.replace("Ray_", f"Ray{tag}_", 1)
        o.parent = E; o.matrix_parent_inverse = Matrix.Identity(4)
    rails.append((E, new))

def key_all():
    for f in range(FR + 1):
        p = 440.0 * f / FR
        sepet.location = (0, -p*MM, 0); sepet.keyframe_insert("location", frame=f)
        for E, objs in rails:
            for o in objs:
                n = o.name
                if "base" not in o: o["base"] = list(o.location)
                b = Vector(o["base"])
                if "Fren_Yay" in n and ("Sol" in n or "Sag" in n):
                    if "a" not in o:
                        xs = [Vector(c).x for c in o.bound_box]; o["a"] = max(xs)/MM*MM; o["L"] = max(xs) - min(xs)
                    d = max(0.0, 50 - p)*MM; s = (o["L"] - d)/o["L"]
                    o.scale = (s, 1, 1); o.location = (o["a"]*(1 - s), b.y, b.z)
                    o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f); continue
                dx = ofs(n, p)
                if dx is None: continue
                o.location = (b.x + dx*MM, b.y, b.z); o.keyframe_insert("location", frame=f)
key_all()
for o in sc.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves if hasattr(ad.action, "fcurves") else []:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        tr = ad.nla_tracks.new(); tr.name = "Ac"; tr.strips.new("Ac", 0, ad.action); ad.action = None
bpy.ops.object.select_all(action="DESELECT")
cu = [o for o in sc.objects if o.type == "CURVE"]
for o in cu: o.select_set(True)
if cu: bpy.context.view_layer.objects.active = cu[0]; bpy.ops.object.convert(target="MESH")
out = os.environ.get("GLB", "/home/claude/h3d/H3301.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_yup=True, export_animations=True,
                          export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_frame_range=True)
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
print("TAMAM", os.path.getsize(out), "sac_max_x", sac_max_x)
