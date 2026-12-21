# Parça 2 – Kapak bağlantı braketi (döküm, U tellere oturan iki kanallı köprü)
# X: boy (70), Y: en (25), Z: kalınlık. Z=0 düz arka yüz, +Z ön yüz (pim ve kanallar).
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plaka import box, cyl, lathe, diff, MM, DUZ

L = 70.0 * MM            # boy (kumpas: 70 mm)
W = 25.0 * MM            # pabuç eni (kumpas: 25 mm)
WB = 8.7 * MM            # orta kol eni
T_KOL = 5.0 * MM         # gövde kalınlığı (kumpas: 5 mm, kol ve pabuç aynı)
H_PAB = 5.0 * MM         # pabuç toplam kalınlığı (kumpas: 5 mm)
X_PAB = 22.75 * MM       # pabuç düz başlangıcı (merkezden)
X_KOL = 16.3 * MM        # kolun bittiği yer (pah başlangıcı)
X_DEL = 19.55 * MM       # delik eksenleri (plakadaki dişli deliklerle aynı aralık: 39.1 mm)
R_KAN = 3.1 * MM         # tel yuvası yarıçapı (Ø6 U teli + boşluk)
X_KAN = 26.0 * MM        # yuva ekseni (merkezden)
Z_KAN = 5.0 * MM         # yuva merkezi ön yüzde: tam yarım daire, 3.1 derin (arkada 1.9 mm et)
Z_SEKI = 3.0 * MM        # yuvadan dudağa uzanan düz tavan (ön yüzden 2 mm derin)
Z_DUDAK = 5.0 * MM       # uçtaki ince dudak tam boy (ön yüze kadar)
T_DUDAK = 1.0 * MM       # dudak kalınlığı
X_YUV_IC = (24.8 if "B5" in DUZ else 25.3) * MM     # oluğun iç (blok tarafı) kenarı
E_YUV = (2.5 if "B5" in DUZ else 1.2) * MM         # yarım dairenin tabanda düz uzatılması (azıcık genişletilmiş)


def _yumusat(pts, rs, n=8):
    """Kapalı çokgenin köşelerini rs yarıçaplarıyla yuvarlat (her köşe n+1 nokta)."""
    out = []; N = len(pts)
    for i in range(N):
        A, P, B = Vector(pts[i-1]), Vector(pts[i]), Vector(pts[(i+1) % N]); r = rs[i]
        d1 = (P-A).normalized(); d2 = (B-P).normalized(); cr = d1.x*d2.y - d1.y*d2.x
        th = math.acos(max(-1, min(1, d1.dot(d2)))); t = r*math.tan(th/2)
        p1 = P - d1*t; nr = Vector((-d1.y, d1.x)) if cr > 0 else Vector((d1.y, -d1.x)); C = p1 + nr*r
        a1 = math.atan2((p1-C).y, (p1-C).x); da = th if cr > 0 else -th
        for k in range(n+1): out.append((C.x + r*math.cos(a1 + da*k/n), C.y + r*math.sin(a1 + da*k/n)))
    return out


def loft(name, a2, z0, b2, z1):
    bm = bmesh.new(); n = len(a2)
    a = [bm.verts.new((x, y, z0)) for x, y in a2]; b = [bm.verts.new((x, y, z1)) for x, y in b2]
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def dis_hat(hb, xk, xp):
    """Kol yarı eni hb, kolun bittiği xk, pabucun başladığı xp (mm): iç köşeler R2.5, pabuç köşeleri R1.2 (IMG_6813)."""
    hx, hy = 35.0, 12.5
    P = [(-hx, -hy), (-xp, -hy), (-xk, -hb), (xk, -hb), (xp, -hy), (hx, -hy), (hx, hy), (xp, hy), (xk, hb), (-xk, hb), (-xp, hy), (-hx, hy)]
    R = [.1, 1.2, 2.5, 2.5, 1.2, .1, .1, 1.2, 2.5, 2.5, 1.2, .1]
    return [(x*MM, y*MM) for x, y in _yumusat(P, R)]


def outline_prism(name, z0, z1):
    if "B4" in DUZ:   # döküm çıkma açısı: kol arkada 8.7, önde 9.6 mm
        return loft(name, dis_hat(4.35, 16.0, 21.9), z0, dis_hat(4.8, 15.3, 20.9), z1)
    hx, hy, hb = L/2, W/2, WB/2
    pts = [(-hx, -hy), (-X_PAB, -hy), (-X_KOL, -hb), (X_KOL, -hb), (X_PAB, -hy), (hx, -hy),
           (hx, hy), (X_PAB, hy), (X_KOL, hb), (-X_KOL, hb), (-X_PAB, hy), (-hx, hy)]
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    n = len(pts)
    for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def ycyl(name, r, y0, y1, x, z, seg=48):
    """Y eksenli silindir."""
    o = cyl(name, r, y0, y1, 0, 0, seg)
    o.rotation_euler = (-math.pi/2, 0, 0)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False); o.select_set(False)
    o.location = (x, 0, z); return o


H_KBR = (0.75 if "B5" in DUZ else 0.45) * MM   # kaburga yarı eni


def build(mat=None):
    p = outline_prism("Parca2_Braket", 0, T_KOL)
    # pabuç bölgesini çıkar, yerine yandan bakıştaki gerçek profil (basamak + yarım yuva + seki + dudak)
    diff(p, [box("kes+", X_PAB, L, -W, W, -1*MM, 1), box("kes-", -L, -X_PAB, -W, W, -1*MM, 1)])
    # tel yuvası: Ø6.2 yarım daire, tabanı 1.2 mm düz uzatılmış (hafif genişletilmiş U); iç kenarı blok duvarında
    R = R_KAN; u_in = X_YUV_IC; u_out = u_in + 2*R + E_YUV
    c_in, c_out = u_in + R, u_out - R                      # iki çeyrek yayın merkezleri (z = H_PAB)
    def u_prof(r, n=16):
        """Genişletilmiş yarım daire (dış uçtan dibe, dipten iç uca), merkezler H_PAB seviyesinde."""
        pts = [(c_out + r*math.cos(-math.pi/2*k/n), H_PAB + r*math.sin(-math.pi/2*k/n)) for k in range(n+1)]
        pts += [(c_in + r*math.cos(-math.pi/2 - math.pi/2*k/n), H_PAB + r*math.sin(-math.pi/2 - math.pi/2*k/n)) for k in range(n+1)]
        return pts
    def xz_prism(name, pts2, y0, y1, s):
        bm = bmesh.new()
        A = [bm.verts.new((s*u, y0, z)) for u, z in pts2]; B = [bm.verts.new((s*u, y1, z)) for u, z in pts2]
        bm.faces.new(A); bm.faces.new(list(reversed(B)))
        m_ = len(pts2)
        for i in range(m_): bm.faces.new((A[i], B[i], B[(i+1) % m_], A[(i+1) % m_]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
    for s in (-1, 1):
        prof = [(X_PAB - 0.01*MM, 0), (L/2, 0), (L/2, H_PAB)] + u_prof(R)[:] + [(X_PAB - 0.01*MM, H_PAB)]
        diff(p, [xz_prism(f"pab{s}", prof, -W/2, W/2, s)], union=True)
    # oluğun içindeki 3 kaburga (oluk yüzeyinden 0.35 mm kabarık, oluk boyunca uzanır)
    for s in (-1, 1):
        for j, yy in enumerate((-8.3*MM, 0.0, 8.3*MM)):
            dis = u_prof(R + 0.3*MM); ic = u_prof(R - 0.35*MM)
            rg = xz_prism(f"kb{s}{j}", dis + [(u_in - 0.3*MM, H_PAB - 0.05*MM)][:0], yy - H_KBR, yy + H_KBR, s)
            kes = xz_prism(f"ki{s}{j}", ic + [(c_in, H_PAB + 1*MM), (c_out, H_PAB + 1*MM)][::-1][:0] + [(u_in, H_PAB + 1*MM)][:0], yy - 1*MM, yy + 1*MM, s)
            diff(rg, [kes, box("kz", -1, 1, -1, 1, H_PAB - 0.02*MM, 1)])
            diff(p, [rg], union=True)
    # orta kolda ön oluk (U kanal), uçları yuvarlak
    ol = box("oluk", -(X_DEL - 3.6*MM), X_DEL - 3.6*MM, -(WB/2 - 1.4*MM), WB/2 - 1.4*MM, 2.0*MM, T_KOL + 1*MM)
    if "B3" in DUZ:   # iki ayrı cep: yanları eğimli, uçları delik ve pim göbeğini saran yay (IMG_6813/6832)
        bpy.data.objects.remove(ol, do_unlink=True)
        q = lambda x0, x1, h: [(x0*MM, -h*MM), (x1*MM, -h*MM), (x1*MM, h*MM), (x0*MM, h*MM)]
        for s in (-1, 1):
            x0, x1 = sorted((s*1.0, s*18.5))
            c = loft(f"cep{s}", q(x0, x1, 3.0), 2.0*MM, q(x0, x1, 3.75), 5.6*MM)
            g = lathe("gd", [(0, 1*MM), (6.8*MM, 1*MM), (6.3*MM, 2*MM), (4.4*MM, 5*MM), (4.1*MM, 5.7*MM), (0, 5.7*MM)], 64); g.location = (s*X_DEL, 0, 0)
            diff(c, [g, lathe("gp", [(0, 1*MM), (4.35*MM, 1*MM), (3.9*MM, 5.7*MM), (0, 5.7*MM)], 64)])
            diff(p, [c])
    else:
        diff(p, [ol])
    # delikler: Ø5.2, arka yüzde havşa
    hc = []
    if "B2" in DUZ:   # Ø6.3 delik, arkada Ø12 havşa (IMG_6811)
        for s in (-1, 1):
            hc.append(cyl(f"d{s}", 3.15*MM, -1*MM, H_PAB + 1*MM, s*X_DEL, 0, 64))
            hv = lathe(f"h{s}", [(0, -0.5*MM), (6.5*MM, -0.5*MM), (3.15*MM, 2.85*MM), (0, 2.85*MM)], 64); hv.location = (s*X_DEL, 0, 0); hc.append(hv)
    else:
      for s in (-1, 1):
        hc.append(cyl(f"d{s}", 2.6*MM, -1*MM, H_PAB + 1*MM, s*X_DEL, 0))
        hv = lathe(f"h{s}", [(0, -0.5*MM), (4.7*MM, -0.5*MM), (2.6*MM, 1.6*MM), (0, 1.6*MM)]); hv.location = (s*X_DEL, 0, 0); hc.append(hv)
    diff(p, hc)
    # merkez pim, 3 kademe: oluk tabanından ön yüze taban Ø6 → yaka Ø5 → pim Ø3.8
    pim = lathe("pim", [(0, 1.9*MM), (3.0*MM, 1.9*MM), (3.0*MM, 5.0*MM), (2.5*MM, 5.0*MM), (2.5*MM, 5.75*MM), (2.35*MM, 5.9*MM),
                        (1.9*MM, 5.9*MM), (1.9*MM, 7.65*MM), (1.7*MM, 7.9*MM), (0, 7.9*MM)], 48) if "B1" not in DUZ else \
        lathe("pim", [(0, 1.9*MM), (3.0*MM, 1.9*MM), (3.0*MM, 5.0*MM), (2.65*MM, 5.0*MM), (2.6*MM, 7.35*MM), (2.45*MM, 7.5*MM),
                      (1.95*MM, 7.5*MM), (1.9*MM, 10.75*MM), (1.7*MM, 11.0*MM), (0, 11.0*MM)], 48)   # IMG_6815: yaka Ø5.3 x 2.5, uç Ø3.9 x 3.5
    diff(p, [pim], union=True)
    # kenar yumuşatma
    bv = p.modifiers.new("bv", "BEVEL"); bv.width = 0.35*MM; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40)
    bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier="bv")
    # boolean artığı çakışık noktaları ve aynı düzlemdeki gereksiz kenarları temizle
    bm = bmesh.new(); bm.from_mesh(p.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.3), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(p.data); bm.free()
    for f in p.data.polygons: f.use_smooth = True
    try: p.data.set_sharp_from_angle(angle=math.radians(12))
    except Exception: pass
    p.data.materials.clear()
    if mat: p.data.materials.append(mat)
    return p


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Zamak"); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.80, 0.83, 0.88, 1); pb.inputs["Metallic"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.14; mr.inputs[4].default_value = 0.40
    nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], pb.inputs["Roughness"])
    p = build(m)
    yuz = os.environ.get("YUZ", "on")
    if yuz == "arka":
        p.rotation_euler = (math.pi, 0, 0); p.location.z = 7.9*MM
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
