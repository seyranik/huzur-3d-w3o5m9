# Parça 3 – Sepet-ray bağlantı plastiği (gri PP). X: boy 46, Y: en 15, Z: kalınlık 6.
# Z=0 arka yüz (sac tarafı, tel olukları), Z=6 ön yüz (çerçeveli cep, kaburgalar, somun yuvası).
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plaka import box, cyl, lathe, diff, MM
from parca2 import ycyl

L, W, T = 46.0*MM, 15.0*MM, 6.0*MM       # kumpas
R_UC = 5.0*MM                            # ön yüz uç yuvarlatması (yan fotoğraf: kalınlığın neredeyse tamamı)
# arka yüz tel olukları: Ø5 tel, oluk Ø5.2 (kumpas 5–5.5), ağzı 5.1 → tel hafif tıkla oturur
R_TEL = 2.6*MM; X_TEL = L/2 - 4.8*MM; Z_TEL = 0.4*MM
D_DEL = 4.2*MM                           # M4 vida deliği
# ön yüz: 3 çizgi = üst çerçeve + orta kaburga + alt çerçeve, hepsi 2.4 mm (kumpas)
T_CER = 2.4*MM; B_KAB = 2.4*MM; T_UCDUV = 3.0*MM; D_CEP = 2.0*MM; H_KAB = 1.3*MM
R_HALKA = 6.5*MM; D_HAVSA = 10.0*MM; HEX_UST = 7.6*MM; HEX_ALT = 6.0*MM; Z_HEX = 1.6*MM


def xcyl(name, r, x0, x1, y, z, seg=40):
    o = cyl(name, r, x0, x1, 0, 0, seg); o.rotation_euler = (0, math.pi/2, 0)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False); o.select_set(False)
    o.location = (0, y, z); return o


def build(mat=None):
    p = box("Parca3_Plastik", -L/2, L/2, -W/2, W/2, 0, T)
    # ön yüz uçlarında R5 yuvarlatma
    for s in (-1, 1):
        k = box(f"uk{s}", min(s*(L/2-R_UC), s*(L/2+1*MM)), max(s*(L/2-R_UC), s*(L/2+1*MM)), -W, W, T-R_UC, T+1*MM)
        diff(k, [ycyl(f"uc{s}", R_UC, -W, W, s*(L/2-R_UC), T-R_UC, 64)])
        diff(p, [k])
    # ön cep (çerçeve içi), orta kaburga ve somun halkası
    xi = L/2 - T_UCDUV; yi = W/2 - T_CER; zf = T - D_CEP
    diff(p, [box("cep", -xi, xi, -yi, yi, zf, T+1*MM)])
    add = [cyl("halka", R_HALKA, zf-0.1*MM, T, 0, 0, 64)]
    for sx in (-1, 1):
        x0, x1 = sorted((sx*(R_HALKA-0.3*MM), sx*(xi+0.1*MM)))
        add.append(box(f"kb{sx}", x0, x1, -B_KAB/2, B_KAB/2, zf-0.1*MM, zf+H_KAB))
    diff(p, add, union=True)
    # somun yuvası: Ø10 havşa + konik altıgen (üst 7.6 → alt 6 mm, düz kenar arası) + Ø4.2 delik
    k = 1/math.sqrt(3)
    hx = lathe("hex", [(0, Z_HEX), (HEX_ALT*k, Z_HEX), (HEX_UST*k, zf+0.01*MM), (0, zf+0.01*MM)], 6)
    hx.rotation_euler = (0, 0, math.radians(30))
    cut = [cyl("havsa", D_HAVSA/2, zf, T+1*MM, 0, 0, 64), hx, cyl("delik", D_DEL/2, -1*MM, T, 0, 0, 40)]
    # cep tabanında 4 sığ itici izi
    for sx in (-1, 1):
        for sy in (-1, 1):
            cut.append(cyl(f"iz{sx}{sy}", 1.35*MM, zf-0.15*MM, zf+0.01*MM, sx*12.0*MM, sy*(B_KAB/2 + (yi-B_KAB/2)/2), 32))
    # arka tel olukları (boydan boya)
    for s in (-1, 1):
        cut.append(ycyl(f"tel{s}", R_TEL, -W, W, s*X_TEL, Z_TEL, 48))
    diff(p, cut)
    bv = p.modifiers.new("bv", "BEVEL"); bv.width = 0.25*MM; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier="bv")
    for f in p.data.polygons: f.use_smooth = True
    try: p.data.set_sharp_from_angle(angle=math.radians(25))
    except Exception: pass
    p.data.materials.clear()
    if mat: p.data.materials.append(mat)
    return p


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Plastik_Gri"); m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.50, 0.53, 0.56, 1); pb.inputs["Roughness"].default_value = 0.42
    p = build(m)
    yuz = os.environ.get("YUZ", "on")
    if yuz == "arka":
        p.rotation_euler = (math.pi, 0, 0); p.location.z = T
    fl = box("zemin", -0.2, 0.2, -0.2, 0.2, -0.002, -0.0001)
    fm = bpy.data.materials.new("Kumas"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.03, 0.04, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    fl.data.materials.append(fm)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lebombo_4k.exr"))
    w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
    for nm, loc, en, sz in (("A", (-0.10, 0.12, 0.30), 4.0, 0.12), ("B", (0.14, -0.10, 0.26), 2.0, 0.20), ("C", (0.02, 0.30, 0.10), 1.0, 0.15)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = sz
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    c = [float(v) for v in os.environ.get("CAM", "0.05,-0.12,0.16").split(",")]
    t = [float(v) for v in os.environ.get("TGT", "0,0,0.002").split(",")]
    cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = float(os.environ.get("LENS", "70")); cd.clip_start = 0.005
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("S", "48")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("RX", "900")); sc.render.resolution_y = int(os.environ.get("RY", "700"))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXP", "-2.5"))
    sc.render.filepath = sys.argv[-1]
    bb = [p.matrix_world @ Vector(v) for v in p.bound_box]
    print("BBOX mm", [round((max(v[i] for v in bb) - min(v[i] for v in bb)) * 1000, 2) for i in range(3)])
    bpy.ops.render.render(write_still=True)
