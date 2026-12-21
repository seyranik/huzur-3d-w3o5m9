# Parça 6 – Kapak bağlantı plakası (fotoğraf ölçümlerinden)
# Koordinat: X genişlik (36), Y boy (96), Z kalınlık. Z=0 düz ön yüz (kapağa bakan), +Z flanş/tava tarafı.
import bpy, bmesh, math, os, sys
from mathutils import Vector

MM = 0.001
import os as _os
DUZ = set(_os.environ.get("DUZ", "P1,P2,P3,B1,B2,B3,B4,B5,S1,S2,V1,N1,D1,D2,D3").split(","))   # uygulanacak düzeltmeler (onaya göre)
L, W = (96 * MM, 36 * MM) if "P1" in DUZ else (100 * MM, 37 * MM)   # boy, en (P1: IMG_6805/6818 kumpas çizgilerinden, ±1 mm)
R_K = 6.0 * MM                   # köşe radüsü (üstten)
T = 1.0 * MM                     # sac kalınlığı (kumpasla ölçüldü)
H = 5.0 * MM                     # flanş yüksekliği (kumpasla ölçüldü)
R_B = 2.5 * MM                   # ön yüz kenar büküm radüsü
CX = 10.45 * MM                  # yan sütun ekseni
Y_DIS, Y_ORTA, Y_YAN, Y_KOP = 38.75 * MM, 19.55 * MM, 10.7 * MM, 24.0 * MM


def rrect(bm, w, l, r, z, seg=10):
    vs = []
    for cx, cy, a0 in ((w/2-r, l/2-r, 0), (-w/2+r, l/2-r, 90), (-w/2+r, -l/2+r, 180), (w/2-r, -l/2+r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            vs.append(bm.verts.new((cx + r*math.cos(a), cy + r*math.sin(a), z)))
    return vs


def prism(name, w, l, r, z0, z1, seg=10):
    bm = bmesh.new()
    a = rrect(bm, w, l, r, z0, seg); b = rrect(bm, w, l, r, z1, seg)
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob


def lathe(name, prof, seg=48):
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        if len(A) == 1:
            for i in range(seg): bm.faces.new((A[0], B[i], B[(i+1) % seg]))
        elif len(B) == 1:
            for i in range(seg): bm.faces.new((A[i], A[(i+1) % seg], B[0]))
        else:
            for i in range(seg): bm.faces.new((A[i], A[(i+1) % seg], B[(i+1) % seg], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob


def cyl(name, r, z0, z1, x=0, y=0, seg=40):
    o = lathe(name, [(0, z0), (r, z0), (r, z1), (0, z1)], seg); o.location = (x, y, 0); return o


def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob


def diff(target, cutters, union=False):
    for c in cutters:
        m = target.modifiers.new("b", "BOOLEAN"); m.operation = "UNION" if union else "DIFFERENCE"
        m.object = c; m.solver = "EXACT"
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c, do_unlink=True)


def stadium(name, w, l, z0, z1, x, y):
    o = prism(name, w, l, w/2 - 1e-5, z0, z1, 12); o.location = (x, y, 0); return o


def oval_koni(name, prof, dl, seg=16):
    """Kesiti değişen oval: prof = [(en mm, z m)], boy = en + dl (düz kısım dl)."""
    bm = bmesh.new(); R = []
    for w, z in prof:
        w *= MM; R.append(rrect(bm, w, w + dl, w/2 - 1e-6, z, seg))
    n = len(R[0]); bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob


# köprü (lance) ölçüleri: yarım en, yarım boy, yükseklik
HW, HL, HP = (2.95*MM, 3.4*MM, 2.2*MM) if "P2" in DUZ else (2.15*MM, 2.6*MM, 1.6*MM)


def build(col=None, mat=None):
    # 1) tava: dış katı − iç boşluk
    dis = prism("Plaka", W, L, R_K, 0, H, 12)
    bm = bmesh.new(); bm.from_mesh(dis.data)   # yalnız ön yüz (z=0) çevre kenarı büküm radüslü
    ed = [e for e in bm.edges if all(abs(v.co.z) < 1e-9 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=ed, offset=R_B, segments=14, profile=0.5, affect="EDGES")
    bm.to_mesh(dis.data); bm.free()
    ic = prism("ic", W - 2*T, L - 2*T, R_K - T, T, H + 1*MM, 12)
    diff(dis, [ic])
    p = dis
    # 2) havşalı delikler (ön yüzde konik çukur, tava tarafında konik çıkıntı)
    hav = [(-CX, Y_DIS), (CX, Y_DIS), (-CX, -Y_DIS), (CX, -Y_DIS), (CX, Y_YAN), (CX, -Y_YAN)]
    for i, (x, y) in enumerate(hav):
        b = lathe(f"hb{i}", [(0, T - 0.2*MM), (4.3*MM, T - 0.2*MM), (2.9*MM, T + 1.3*MM), (0, T + 1.3*MM)]); b.location = (x, y, 0)
        diff(p, [b], union=True)
    # 3) diş açılmış ekstrüzyonlar (M5) ve ortadaki düz yaka – tava tarafında
    disli = [(0, Y_DIS), (0, -Y_DIS), (0, Y_ORTA), (0, -Y_ORTA)]
    for i, (x, y) in enumerate(disli + [(0, 0)]):
        b = lathe(f"yk{i}", [(0, T - 0.2*MM), (3.6*MM, T - 0.2*MM), (3.4*MM, T + 0.6*MM), (3.1*MM, T + 2.4*MM), (0, T + 2.4*MM)]); b.location = (x, y, 0)
        diff(p, [b], union=True)
    # 4) oval delik (ayar) kabartmaları – tava tarafı
    for i, s in enumerate((1, -1)):
        if "P3" in DUZ:   # konik çukurun arkadaki kabartması (IMG_6818: dıştan 8.9 x 14.7, ağızda 5.9 x 11.7)
            b = oval_koni(f"ob{i}", [(8.9, T - 0.2*MM), (8.5, T + 0.05*MM), (6.0, T + 1.3*MM)], 5.8*MM)
            b.location = (-CX, s*Y_YAN, 0); diff(p, [b], union=True); continue
        b = stadium(f"ob{i}", 7.0*MM, 13.0*MM, T - 0.2*MM, T + 0.9*MM, -CX, s*Y_YAN); diff(p, [b], union=True)
    # 5) delikler
    cut = []
    for i, (x, y) in enumerate(hav):
        cut.append(cyl(f"hd{i}", 2.1*MM, -1*MM, H, x, y))
        c = lathe(f"hk{i}", [(0, -0.5*MM), (4.4*MM, -0.5*MM), (2.1*MM, 1.4*MM), (0, 1.4*MM)]); c.location = (x, y, 0); cut.append(c)   # ön yüz havşa
    for i, (x, y) in enumerate(disli):
        cut.append(cyl(f"dd{i}", 2.1*MM, -1*MM, H, x, y))          # M5 diş dibi ≈ Ø4.2
        c = lathe(f"dc{i}", [(0, -0.5*MM), (3.9*MM, -0.5*MM), (3.6*MM, 0.0), (2.3*MM, 0.55*MM), (0, 0.55*MM)]); c.location = (x, y, 0); cut.append(c)   # ön yüzde sığ çanak
    cut.append(cyl("od", 2.5*MM, -1*MM, H, 0, 0))                    # orta düz delik Ø5
    for i, s in enumerate((1, -1)):
        cut.append(stadium(f"os{i}", 4.2*MM, 10.0*MM, -1*MM, H, -CX, s*Y_YAN))
        if "P3" in DUZ:   # ön yüzde ağzı yumuşak, konik oval çukur
            c = oval_koni(f"oc{i}", [(10.4, -0.5*MM), (9.0, 0.0), (8.1, 0.12*MM), (7.4, 0.35*MM), (4.6, 1.35*MM), (4.2, 1.6*MM)], 5.8*MM)
            c.location = (-CX, s*Y_YAN, 0); cut.append(c); continue
        c = stadium(f"oc{i}", 7.0*MM, 13.0*MM, -1*MM, 0.6*MM, -CX, s*Y_YAN); cut.append(c)   # ön yüzde oval çanak
    # 6) köprü (bridge) delikleri: dikdörtgen yarık
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        cut.append(box(f"ky{i}", sx*CX - HW + 0.1*MM - (0.2*MM if "P2" in DUZ else 0), sx*CX + HW - 0.1*MM + (0.2*MM if "P2" in DUZ else 0), sy*Y_KOP - HL + 0.2*MM, sy*Y_KOP + HL - 0.2*MM, -1*MM, H))
    diff(p, cut)
    # 7) köprüler: iki uçtan bağlı, ön yüzden dışarı bombeli sac şerit (lance bridge)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        bm = bmesh.new(); n = 28; hw, hl, hp = HW, HL, HP
        top, bot = [], []
        for j in range(n + 1):
            u = -1 + 2*j/n; yy = u*hl
            e = 0.45; t = max(0.0, (1 - math.sqrt(u*u + e)) / (1 - math.sqrt(e)))
            if "P2" in DUZ:   # çan profil (IMG_6808): eteği içbükey, tepesi yuvarlak
                g = lambda q: 1/(1 + (abs(q)/0.42)**2.4)
                t = (g(u) - g(1))/(1 - g(1))
            zc = -hp*t                                  # çatı/çadır profili, tepe yuvarlak (ön yüz −Z yönünde)
            top.append([bm.verts.new((sx*CX + xx, sy*Y_KOP + yy, zc + (T if abs(u) == 1 else T*0.999))) for xx in (-hw, hw)])
            bot.append([bm.verts.new((sx*CX + xx, sy*Y_KOP + yy, zc - 0.0)) for xx in (-hw, hw)])
        for j in range(n):
            A, B, C, D = top[j], top[j+1], bot[j], bot[j+1]
            bm.faces.new((A[0], A[1], B[1], B[0])); bm.faces.new((C[0], D[0], D[1], C[1]))
            bm.faces.new((A[0], B[0], D[0], C[0])); bm.faces.new((A[1], C[1], D[1], B[1]))
        bm.faces.new((top[0][0], bot[0][0], bot[0][1], top[0][1])); bm.faces.new((top[-1][0], top[-1][1], bot[-1][1], bot[-1][0]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"kopru{i}"); bm.to_mesh(me); bm.free()
        k = bpy.data.objects.new(f"kopru{i}", me); bpy.context.collection.objects.link(k)
        diff(p, [k], union=True)
    for f in p.data.polygons: f.use_smooth = True
    try:
        p.data.set_sharp_from_angle(angle=math.radians(10))
    except Exception:
        pass
    # iç diş (M5) – yaka içinde helis sırt
    import vida
    for i, (x, y) in enumerate(disli):
        th = vida.helix_ridge(f"icdis{i}", 2.55*MM, 2.12*MM, T - 0.1*MM, T + 2.3*MM, 0.8*MM)
        th.location.x += x; th.location.y += y
        bpy.ops.object.select_all(action="DESELECT"); th.select_set(True); p.select_set(True)
        bpy.context.view_layer.objects.active = p; bpy.ops.object.join()
    bm = bmesh.new(); bm.from_mesh(p.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(p.data); bm.free()
    p.data.materials.clear()
    if mat: p.data.materials.append(mat)
    for f in p.data.polygons: f.material_index = 0
    return p


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Galvaniz"); m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.78, 0.82, 0.88, 1); pb.inputs["Metallic"].default_value = 1.0
    nt = m.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0; nz.inputs["Detail"].default_value = 4.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.12; mr.inputs[4].default_value = 0.38
    nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], pb.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], pb.inputs["Normal"])
    p = build(mat=m)
    # zemin + ışık + kamera
    if os.environ.get("VIDA") == "1":
        import vida
        v = vida.m5_yhb(mat=m)
        v.rotation_euler = (math.pi, 0, 0); v.location = (0, -Y_ORTA, -2.5*MM); v.parent = p
    if os.environ.get("SADECE_VIDA") == "1":
        p.hide_render = True
    fl = box("zemin", -0.2, 0.2, -0.2, 0.2, -0.002, -0.001 if os.environ.get("YUZ", "on") != "arka" else -0.001)
    fm = bpy.data.materials.new("Kumas"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.03, 0.04, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    fl.data.materials.append(fm)
    yuz = os.environ.get("YUZ", "on")
    if yuz == "on":   # düz ön yüz kameraya (foto 1 gibi)
        p.rotation_euler = (0, math.pi, 0); p.location.z = H + 2.3*MM
    if yuz == "yan":
        p.rotation_euler = (0, math.radians(90), 0); p.location = (0, 0, W/2)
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
    c = [float(v) for v in os.environ.get("CAM", "0,-0.0001,0.25").split(",")]
    t = [float(v) for v in os.environ.get("TGT", "0,0,0").split(",")]
    cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = float(os.environ.get("LENS", "60")); cd.clip_start = 0.005
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("S", "48")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("RX", "700")); sc.render.resolution_y = int(os.environ.get("RY", "900"))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXP", "-2.5"))
    sc.render.filepath = sys.argv[-1]
    bb = [p.matrix_world @ Vector(v) for v in p.bound_box]
    print("BBOX mm", [round((max(v[i] for v in bb) - min(v[i] for v in bb)) * 1000, 2) for i in range(3)])
    bpy.ops.render.render(write_still=True)
