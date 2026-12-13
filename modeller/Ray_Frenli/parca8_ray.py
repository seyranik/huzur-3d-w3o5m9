# Parça 8 – Minnes 46SC x 450 frenli teleskopik ray (3 kızak + fren ünitesi + bilye kafesleri)
# Kaynak: Minnes dış/iç kızak teknik çizimleri (448 x 45.7 x 9.56 / 443.5 x 24.26 x 8.3), sac 1.5 mm (kumpas),
# orta kızak + fren mekanizması: kumpas ölçekli tepeden fotoğraflar (2.18 px/mm ve 4.55 px/mm).
# Eksen: X ray boyu (0 = ön uç, +X arkaya), Y derinlik (0 = dış kızak sırtı/dolap duvarı, +Y sepete), Z yükseklik.
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/usr/local/lib/python3.13/site-packages")
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from plaka import box, diff, MM

T_DIS, T_ORTA, T_IC = 1.2, 1.5, 1.2   # dış/iç: Minnes çizimi; orta: kumpas (teyit)
T = 1.2
L_DIS, L_ORTA, L_IC = 448.0, 424.0, 443.5   # orta: tam açıkta arka ucu yeşilin önünde kalır (kullanıcı)
L_ORTA_FR = 324.0             # frenlinin orta kızağı: frensizinkiyle aynı tip ama kısa (frenli/frensiz yan yana foto IMG_6913)
ORTA_ORAN = 164.0 / 440.0     # tam açıkta orta kızak ön ucu dıştan 162 mm çıkar, arka ucu 162 mm içeride (IMG_6913)
TRAVEL = 440.0
CL_DIS, CL_IC = 150.0, 140.0    # bilye kafes boyları (fotoğrafta uzun ve sık bilye sırası)

def sweep_x(name, poly, x0, x1):
    """(y,z) düzlemindeki shapely poligon(lar)ı X boyunca uzatır (mm)."""
    bm = bmesh.new()
    for pg in (list(poly.geoms) if hasattr(poly, "geoms") else [poly]):
        co = list(pg.simplify(0.01).exterior.coords)[:-1]
        a = [bm.verts.new((x0*MM, y*MM, z*MM)) for y, z in co]
        b = [bm.verts.new((x1*MM, y*MM, z*MM)) for y, z in co]
        bm.faces.new(a); bm.faces.new(list(reversed(b)))
        n = len(co)
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def fillet(pts, radii, n=10):
    """Orta çizgi köşelerini büküm yarıçapıyla yuvarlar (gerçek sac bükümü: iç yarıçap ~1 mm)."""
    import numpy as np
    P = [np.array(q, float) for q in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        r = radii[i - 1] if i - 1 < len(radii) else 0
        a, b, c = P[i - 1], P[i], P[i + 1]
        u = (a - b) / np.linalg.norm(a - b); v = (c - b) / np.linalg.norm(c - b)
        th = math.acos(max(-1, min(1, float(u @ v))))
        if r <= 0 or th < 1e-3 or th > math.pi - 1e-3: out.append(b); continue
        d = min(r / math.tan(th / 2), 0.49*np.linalg.norm(a - b), 0.49*np.linalg.norm(c - b))
        r = d * math.tan(th / 2)
        p1, p2 = b + u*d, b + v*d
        bis = (u + v) / np.linalg.norm(u + v); cen = b + bis * (r / math.sin(th / 2))
        a1 = math.atan2(*(p1 - cen)[::-1]); a2 = math.atan2(*(p2 - cen)[::-1])
        da = (a2 - a1 + math.pi) % (2*math.pi) - math.pi
        for k in range(n + 1):
            ang = a1 + da*k/n; out.append(cen + r*np.array([math.cos(ang), math.sin(ang)]))
    out.append(P[-1])
    return [tuple(q) for q in out]

def sac(path, t, mirror=True, radii=None):
    """Sac orta çizgisinden kalınlıklı kesit (yarım yol z>=0, z'de aynalanır); köşeler büküm yarıçaplı."""
    pts = path if not mirror else [(y, -z) for y, z in reversed(path)] + path[1:]
    if radii:
        rr = (list(reversed(radii)) + [0] + list(radii)) if mirror else radii
        pts = fillet(pts, rr)
    return LineString(pts).buffer(t/2, cap_style=2, join_style=1, resolution=8)

# büküm yarıçapları (orta çizgi): gerçek kesit fotoğrafı (892d1a32) + Accuride 3832 STEP'i: iç yarıçap ~1 mm, dudaklar kıvrık
R_DIS = [1.8, 0.9, 0.7]
R_ORTA = [1.6, 1.3, 1.1]
R_IC = [1.4]

# ---- kesitler (orta çizgi, yarım: web ortasından üst dudağa)
P_DIS = [(0.6, 0.0), (0.6, 22.25), (8.96, 22.25), (8.96, 20.25), (7.4, 20.25)]                  # 45.7 x 9.56
P_ORTA = [(2.7, 0.0), (2.7, 16.6), (10.6, 16.6), (10.6, 13.7), (7.4, 13.7)]
P_IC = [(12.1, 0.0), (12.1, 11.53), (3.8, 11.53)]                                          # 24.26 x 8.3

def capsule_y(name, x, z, length, width, vertical=False, y0=-2, y1=14):
    """Web'e dik (Y) delik kesici: x,z merkez, length uzunluk (X ya da Z yönünde), width genişlik, mm."""
    r = width/2; L = max(length - width, 0)/2
    if vertical: shp = LineString([(x, z - L), (x, z + L)]).buffer(r, 24) if L > 0 else Point(x, z).buffer(r, 24)
    else: shp = LineString([(x - L, z), (x + L, z)]).buffer(r, 24) if L > 0 else Point(x, z).buffer(r, 24)
    return prism_y(name, shp, y0, y1)

def prism_y(name, shp, y0, y1):
    bm = bmesh.new()
    for pg in (list(shp.geoms) if hasattr(shp, "geoms") else [shp]):
        co = list(pg.simplify(0.01).exterior.coords)[:-1]
        a = [bm.verts.new((x*MM, y0*MM, z*MM)) for x, z in co]; b = [bm.verts.new((x*MM, y1*MM, z*MM)) for x, z in co]
        bm.faces.new(a); bm.faces.new(list(reversed(b)))
        for i in range(len(co)): bm.faces.new((a[i], a[(i+1) % len(co)], b[(i+1) % len(co)], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def sb2(x0, z0, x1, z1): return Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])

def cap_shp(x, z, length, width, vertical=False):
    r = width/2; L = max(length - width, 0)/2
    if L <= 0: return Point(x, z).buffer(r, 32)
    return (LineString([(x, z - L), (x, z + L)]) if vertical else LineString([(x - L, z), (x + L, z)])).buffer(r, 24)

def plate_y(name, shp, y0, y1):
    """Delikli (iç halkalı) düz plaka: shapely poligon X-Z düzleminde, Y yönünde kalınlık. Blender 2D eğri dolgusu ile."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = (y1 - y0)/2*MM
    polys = list(shp.geoms) if hasattr(shp, "geoms") else [shp]
    for pg in polys:
        for ring in [pg.exterior] + list(pg.interiors):
            co = list(ring.coords)[:-1]; sp = cu.splines.new("POLY"); sp.points.add(len(co) - 1)
            for i, (x, z) in enumerate(co): sp.points[i].co = (x*MM, z*MM, 0, 1)
            sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.pi/2, 0, 0); o.location = (0, (y0 + y1)/2*MM, 0)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    mo = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(mo); mo.matrix_world = o.matrix_world.copy()
    bpy.data.objects.remove(o, do_unlink=True); mo.name = name
    return mo

def prism_z(name, shp, z0, z1):
    """X-Y (Y=derinlik) düzlemindeki poligonu Z yönünde kalınlaştırır (yan duvar kabartmaları için)."""
    co = list(shp.simplify(0.01).exterior.coords)[:-1]
    bm = bmesh.new()
    a = [bm.verts.new((x*MM, y*MM, z0*MM)) for x, y in co]; b = [bm.verts.new((x*MM, y*MM, z1*MM)) for x, y in co]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(len(co)): bm.faces.new((a[i], a[(i+1) % len(co)], b[(i+1) % len(co)], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def u_slot(name, xa, xb, zc=8.75, w=2.1, gap=3.4):
    """U dil yarığı: iki yan yarık + ön uçta geniş boşluk; dil arkadan (xb) bağlı."""
    sides = [LineString([(xa + w/2, s*zc), (xb - w/2, s*zc)]).buffer(w/2, 16) for s in (-1, 1)]
    front = sb2(xa, -(zc + w/2), xa + gap, zc + w/2).buffer(0.6, 8).buffer(-0.6, 8)
    return prism_y(name, unary_union(sides + [front]), -2, 3)

def u_tab(xa, xb, sz, zi=6.5, zo=17.0, w=1.5):
    """Arka uçtaki U dil: ağzı ray kenarına (dış z) bakar."""
    m = lambda z: sz*z
    a = LineString([(xa + w/2, m(zo)), (xa + w/2, m(zi + w/2)), (xb - w/2, m(zi + w/2)), (xb - w/2, m(zo))])
    return a.buffer(w/2, 16, join_style=2).buffer(0.3, 8).buffer(-0.3, 8)

def mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    return m

def finish(o, m, ang=35):
    o.data.materials.clear(); o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth = True
    try: o.data.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass
    return o

def spring(name, x0, x1, z, y, r=1.15, wire=0.35, pitch=1.0):
    n = int(abs(x1 - x0) / (pitch*MM if abs(x1-x0) < 1 else pitch) * 16)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = wire/2*MM; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(n)
    for i in range(n + 1):
        t = i / 16 * 2*math.pi
        sp.points[i].co = ((x0 + (x1 - x0)*i/n)*MM, (y + r*math.cos(t))*MM, (z + r*math.sin(t))*MM, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); return o

def balls(name, xs, y, z, d):
    objs = []
    for i, x in enumerate(xs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=d/2*MM, location=(x*MM, y*MM, z*MM))
        b = bpy.context.object; b.name = f"{name}{i}"; objs.append(b)
    return objs

def build(pull=0.0):
    """pull: çekilme mm (0 kapalı, 440 tam açık). Tüm parçalar listesi döner."""
    M_RAY = mat("RayGalvaniz", (0.78, 0.81, 0.86), 1.0, 0.22)
    M_MAVI = mat("PlastikMavi", (0.006, 0.022, 0.40), 0.0, 0.32)
    M_YESIL = mat("PlastikYesil", (0.13, 0.48, 0.012), 0.0, 0.38)
    M_SIYAH = mat("PlastikSiyah", (0.02, 0.02, 0.02), 0.0, 0.45)
    M_GRI = mat("DamperGri", (0.055, 0.058, 0.06), 0.0, 0.40)
    M_CELIK = mat("Celik", (0.90, 0.90, 0.92), 1.0, 0.12)
    parts = []
    xo = 0.0; xm = -max(0.0, pull - 440.0*(1 - ORTA_ORAN)) + 2.0; xi = -pull + 4.5   # sıralı: önce iç kızak, sonra orta

    # ---------- DIŞ KIZAK
    dis = sweep_x("Ray_DisKizak", sac(P_DIS, T_DIS, radii=R_DIS), xo, xo + L_DIS)
    cut = []
    F = lambda u: xo + u                     # çizim ölçüleri ön uçtan
    R = lambda u: xo + L_DIS - u             # arka uçtan
    # Minnes çizimi delikleri (ön uçtan) + dolap tarafı fotoğrafları: delikler shapely ile toplanır (diller de delinsin diye)
    H = [cap_shp(F(u), 0, 6.2, 6.2) for u in (35.0, 99.0, 227.0)]
    H += [cap_shp(F(u), 0, 4.4, 4.4) for u in (25.4, 89.4, 62.0, 251.3, 267.5)]
    H += [cap_shp(F(u), 0, 9.6, 4.5) for u in (50.8, 114.8, 239.7)]
    H += [cap_shp(F(6.0), 0, 5.0, 5.0)]
    for sz in (-1, 1):
        H.append(LineString([(R(11.0), sz*12.4), (R(11.0), sz*14.6)]).buffer(2.5, 24))
        H.append(sb2(R(22.75), sz*13 - 2.75, R(17.25), sz*13 + 2.75).buffer(-0.6, 8).buffer(0.6, 8))
        H.append(Point(R(28.4), sz*12.3).buffer(1.5, 32))
        H.append(Point(R(45.2), sz*12.0).buffer(1.75, 32))
    H.append(sb2(R(83.4), -2.5, R(76.6), 2.5).buffer(-0.5, 8).buffer(0.5, 8))
    H.append(sb2(F(276.5), -2.85, F(282.2), 2.85).buffer(-0.5, 8).buffer(0.5, 8))
    # arka uç çentikleri: mavi kapağın tırnakları sacın ucundaki bu çentiklerden geçer (foto c81e072b)
    for zc in (-15.5, -7.5, 7.5, 15.5): H.append(sb2(R(3.0), zc - 2.0, R(-1), zc + 2.0))
    HU = unary_union(H)
    cut.append(prism_y("d_delikler", HU, -2, 3))
    DIL = []   # (dil poligonu, Y kaydırma): ana U diller içe basık, arka U diller dışa yaylı
    for xa, xb in ((13.4, 58.6), (78.0, 123.0), (213.5, 248.5)):
        cut.append(u_slot(f"du{xa}", F(xa), F(xb)))
        dil = sb2(F(xa) + 3.4, -7.6, F(xb) - 0.2, 7.6).buffer(-0.5, 8).buffer(0.5, 8)
        cut.append(prism_y(f"dd{xa}", dil, -2, 3)); DIL.append((dil.difference(HU), 0.75))
    for sz in (-1, 1):
        cut.append(prism_y(f"d_ud{sz}", u_tab(R(51.5), R(39.0), sz), -2, 3))
        za, zb = sorted((sz*8.0, sz*17.4))
        dil = sb2(R(50.0), za, R(40.5), zb)
        cut.append(prism_y(f"dr{sz}", dil, -2, 3)); DIL.append((dil.difference(HU), -0.55))
    diff(dis, cut); parts.append(finish(dis, M_RAY))
    for k, (dil, dy) in enumerate(DIL):     # basık / yaylı diller (sacın parçası, ayrı nesne)
        parts.append(finish(plate_y(f"Ray_DisKizak_Dil{k}", dil, dy, dy + T_DIS), M_RAY))
    for zc in (-15.5, -7.5, 7.5, 15.5):    # mavi kapağın sac çentiklerine giren tırnakları
        parts.append(finish(box(f"Ray_Fren_KapakTirnak{zc}", R(3.0)*MM, R(-3.0)*MM, 0.0, T_DIS*MM, (zc - 1.9)*MM, (zc + 1.9)*MM), M_MAVI))
    # ön uçta yan duvarlarda baklava stop kabartmaları (kesit fotoğrafı 892d1a32)
    for sz in (-1, 1):
        dm = Polygon([(F(9.0) - 4.2, 5.2), (F(9.0), 3.4), (F(9.0) + 4.2, 5.2), (F(9.0), 7.0)])
        z0, z1 = (21.70, 20.85) if sz > 0 else (-20.85, -21.70)
        parts.append(finish(prism_z(f"Ray_DisKizak_Stop{sz}", dm, min(z0, z1), max(z0, z1)), M_RAY))
    # dış kızaktaki mavi tıpalar (kare pencerelerde)
    parts.append(finish(box("Ray_MaviTipaO80", R(83.0)*MM, R(77.0)*MM, 0.2*MM, 1.6*MM, -2.1*MM, 2.1*MM), M_MAVI))
    parts.append(finish(box("Ray_MaviTipaO279", F(276.9)*MM, F(281.8)*MM, 0.2*MM, 1.6*MM, -2.45*MM, 2.45*MM), M_MAVI))

    # ---------- ORTA KIZAK: frensizin orta kızağı (dolu web, aynı delikler), boyu fotoğraftan kısa (IMG_6913)
    LO = L_ORTA_FR
    orta = sweep_x("Ray_OrtaKizak", sac(P_ORTA, T_ORTA, radii=R_ORTA), xm, xm + LO)
    yuva_o = cap_shp(xm + 43.9, 0, 38.3, 9.0)
    oc = [prism_y("o_yuva", yuva_o, 2.85, 5.0),
          prism_y("o_onpen", sb2(xm + 1.5, -9.0, xm + 22.0, 9.0).buffer(-1.0, 8).buffer(1.0, 8), 0, 5),
          capsule_y("o_r1", xm + 44.0, 0, 6.5, 6.5, y0=0, y1=5), capsule_y("o_r2", xm + 31.0, 0, 3.5, 3.5, y0=0, y1=5)]
    oc += [prism_y(f"o_tk{s_}", sb2(xm + LO - 15.8, s_*4.3 - 1.2, xm + LO - 12.2, s_*4.3 + 1.2), 0, 5) for s_ in (-1, 1)]   # arka uca yakın iki küçük yarık
    diff(orta, oc); parts.append(finish(orta, M_RAY))
    yuva_alt = yuva_o.difference(unary_union([Point(xm + 44.0, 0).buffer(3.25, 32), Point(xm + 31.0, 0).buffer(1.75, 32)]))
    parts.append(finish(plate_y("Ray_OrtaKizak_Yuva", yuva_alt, 1.35, 1.95), M_RAY))

    # ---------- İÇ KIZAK (çizim ölçüleri arka uçtan)
    ic = sweep_x("Ray_IcKizak", sac(P_IC, T_IC, radii=R_IC), xi, xi + L_IC)
    RI = lambda u: xi + L_IC - u
    y0i, y1i = 9, 14
    icc = [capsule_y("i_d1", RI(87.6), 5.6, 4.2, 2.8, y0=y0i, y1=y1i),
           prism_y("i_d2", Polygon([(RI(80.0), -6.5), (RI(89.3), -6.5), (RI(92.0), -2.4), (RI(86.0), 1.6), (RI(80.0), 1.6)]), y0i, y1i),
           capsule_y("i_d3", RI(106.8), 0, 5.0, 5.0, y0=y0i, y1=y1i), capsule_y("i_d4", RI(118.6), 0, 9.2, 4.2, y0=y0i, y1=y1i),
           capsule_y("i_d5", RI(128.0), 0, 3.2, 3.2, y0=y0i, y1=y1i),
           capsule_y("i_a1", RI(216.5), 0, 4.4, 4.4, y0=y0i, y1=y1i), capsule_y("i_a2", RI(232.5), 0, 9.5, 4.5, vertical=True, y0=y0i, y1=y1i),
           capsule_y("i_a3", RI(246.0), 0, 9.5, 4.5, y0=y0i, y1=y1i),
           capsule_y("i_o1", RI(373.5), 0, 4.4, 4.4, y0=y0i, y1=y1i), capsule_y("i_o2", RI(389.5), 0, 9.5, 4.5, vertical=True, y0=y0i, y1=y1i),
           capsule_y("i_o3", RI(416.0), 0, 9.5, 4.5, y0=y0i, y1=y1i)]
    for s in (-1, 1): icc.append(prism_y(f"i_cent{s}", Polygon([(RI(-1), s*6.5), (RI(6), s*6.5), (RI(6), s*5.0), (RI(-1), s*5.0)]), y0i, y1i))
    icc.append(prism_y("i_on", sb2(xi - 1, -8.9, xi + 2.3, 8.9), y0i, y1i))     # ön dilin büküldüğü yer (frensizle aynı)
    diff(ic, icc); parts.append(finish(ic, M_RAY))
    # ön uç: web ortası 90° aşağı bükük durdurma dili + ortasında kabartma (frensizdeki parça, kullanıcı)
    ftab = sac([(xi + 2.35, 12.1), (xi + T_IC/2, 12.1), (xi + T_IC/2, 6.0)], T_IC, mirror=False, radii=[1.0 + T_IC/2])
    parts.append(finish(prism_z("Ray_IcKizak_OnDil", ftab, -8.5, 8.5), M_RAY))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.5*MM, location=((xi - 0.1)*MM, 8.4*MM, 0))
    o = bpy.context.object; o.scale = (0.45, 1, 1); o.name = "Ray_IcKizak_OnDilKabartma"; parts.append(finish(o, M_RAY))
    # iç kızak: mavi kilit tırnağı + siyah ayırma mandalı + perçinler
    # mavi kilit tırnağı: yuvarlak "D" (foto 84687bd0) + yanında küçük oval mavi
    dsh = unary_union([LineString([(RI(89.0), -2.4), (RI(84.0), -2.4)]).buffer(3.4, 24), sb2(RI(84.0), -5.8, RI(81.0), 1.0)])
    parts.append(finish(prism_y("Ray_IcMaviTirnak", dsh, 12.7, 13.9), M_MAVI))
    parts.append(finish(prism_y("Ray_IcMaviKucuk", cap_shp(RI(87.6), 5.6, 4.2, 2.6, vertical=True), 12.7, 13.6), M_MAVI))
    # perçinler: tırnağın arkasında yan yana iki tane + ön uca yakın bir tane (fotoğraflar 84687bd0 / 65f92402)
    for k, (u, z) in enumerate(((96.5, -3.2), (100.5, 3.2))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.7*MM, location=(RI(u)*MM, 12.7*MM, z*MM))
        o = bpy.context.object; o.scale = (1, 0.45, 1); o.name = f"Ray_Percin{k}"; parts.append(finish(o, M_CELIK))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.8*MM, location=((xi + 14.0)*MM, 12.7*MM, 0))
    o = bpy.context.object; o.scale = (1, 0.45, 1); o.name = "Ray_PercinOn"; parts.append(finish(o, M_CELIK))

    # ---------- bilye kafesleri (siyah plastik, bilyeyi üstten-alttan saran kanal; bilyeler yanlardan yataklara değer) + sık bilyeler
    def kafes_kesit(yc, zc, r):
        ring = Point(yc, zc).buffer(r + 0.75, 32).difference(Point(yc, zc).buffer(r + 0.1, 32))
        return ring.difference(sb2(yc - r*0.55, zc - r - 2, yc + r*0.55, zc + r + 2))
    cx0 = max(xo, xm) + 20
    for s in (-1, 1):
        parts.append(finish(sweep_x(f"Ray_KafesDis{s}", kafes_kesit(5.2, s*19.35, 1.95), cx0, cx0 + CL_DIS), M_SIYAH))
        for b in balls(f"Ray_BilyeDis{s}_", [cx0 + 4 + 6.4*i for i in range(int((CL_DIS - 8)/6.4) + 1)], 5.2, s*19.35, 3.9): parts.append(finish(b, M_CELIK))
        ix0 = max(xm, xi) + 25
        parts.append(finish(sweep_x(f"Ray_KafesIc{s}", kafes_kesit(4.8, s*14.0, 1.75), ix0, ix0 + CL_IC), M_SIYAH))
        for b in balls(f"Ray_BilyeIc{s}_", [ix0 + 4 + 5.8*i for i in range(int((CL_IC - 8)/5.8) + 1)], 4.8, s*14.0, 3.5): parts.append(finish(b, M_CELIK))

    # ---------- FREN ÜNİTESİ — tepeden fotoğrafın renk maskelerinden birebir (8.66 px/mm, ray eni 45.7 ölçek)
    #   mavi plastik: arka kapak + damper gövdesi (sabit) | mavi kızak dili + yeşil taşıyıcı (ray ile hareket eder)
    #   gri silindir (damper) mavi gövdenin kanalında, içinden çelik piston mili yeşile gider; iki yay maviden yeşile
    import json
    FP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fren_poly.json")))
    RB = lambda u: xo + L_DIS + 3.0 - u   # mavi kapak sac ucundan ~3 mm taşar (dolap tarafı foto)
    YW = T_DIS
    D_KAP = 0.0                                  # fotoğraftaki (kilitli) konum
    def pg(d): return Polygon(d["ext"], d["holes"]).buffer(0)
    def ext_u(name, shp, y0, y1, du=0.0):
        """Delikli 2B şekli Blender eğrisiyle doldurup Y yönünde y0..y1 kalınlığa çıkarır (delikler doğru)."""
        polys = list(shp.geoms) if hasattr(shp, "geoms") else [shp]
        objs = []
        for i, p in enumerate(polys):
            if p.is_empty or p.area < 0.5: continue
            p = p.simplify(0.04)
            cu = bpy.data.curves.new(f"{name}{i}", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
            cu.extrude = (y1 - y0)/2*MM
            for ring in [p.exterior] + list(p.interiors):
                c = list(ring.coords)[:-1]
                sp = cu.splines.new("POLY"); sp.points.add(len(c) - 1)
                for j, (u, z) in enumerate(c): sp.points[j].co = (RB(u + du)*MM, z*MM, 0, 1)
                sp.use_cyclic_u = True
            o = bpy.data.objects.new(f"{name}{i}", cu); bpy.context.collection.objects.link(o)
            # eğri düzlemi XY -> X ray boyu, Y yanal; dünyaya çevir: yanal = Z, kalınlık = Y
            o.rotation_euler = (math.pi/2, 0, 0); o.location = (0, (y0 + y1)/2*MM, 0)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            mw = o.matrix_world.copy(); bpy.data.objects.remove(o)
            me.transform(mw)
            m_ = bpy.data.objects.new(f"{name}{i}", me); bpy.context.collection.objects.link(m_)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bm.to_mesh(me); bm.free()
            objs.append(m_)
        return objs
    from shapely.geometry import box as sb
    def rr(u0, u1, z0, z1, r): return sb(u0 + r, z0 + r, u1 - r, z1 - r).buffer(r, 16)
    def slot_u(u0, u1, zc, w): return LineString([(u0 + w/2, zc), (u1 - w/2, zc)]).buffer(w/2, 24)
    # ===== MAVİ ARKA KAPAK + DAMPER GÖVDESİ (sabit) =====
    kol = rr(-1.0, 87.6, -8.7, 8.7, 1.2)
    kap = sb(0.0, -20.6, 24.0, 20.6)
    gec = sb(20.0, -14.0, 33.0, 14.0).difference(unary_union([Point(33.0, sz*16.0).buffer(7.3, 48) for sz in (-1, 1)]))
    gov = unary_union([kol, kap, gec])
    # cepler (tabansız): üstte dar boyun, ortada sola yuvarlak genişleyen gövde, altta kolona doğru yuvarlak dip
    def cep1(sz):
        m = lambda z: sz*z
        boyun = sb(1.8, min(m(8.3), m(14.9)), 9.0, max(m(8.3), m(14.9)))
        gov_ = rr(7.6, 16.5, min(m(8.3), m(18.6)) - (0 if sz > 0 else 0), max(m(8.3), m(18.6)), 3.2).union(sb(7.6, min(m(8.3), m(12.0)), 16.5, max(m(8.3), m(12.0))))
        alt = rr(12.0, 19.6, min(m(8.3), m(13.3)), max(m(8.3), m(13.3)), 2.4).union(sb(12.0, min(m(10.5), m(13.3)), 19.6, max(m(10.5), m(13.3))))
        return unary_union([boyun, gov_, alt]).union(sb(1.8, min(m(8.3), m(9.6)), 19.0, max(m(8.3), m(9.6))))
    cep = unary_union([cep1(-1), cep1(1)])
    yuva = unary_union([Point(u_, sz*12.3).buffer(4.3, 48) for u_ in (31.4, 48.0) for sz in (-1, 1)])
    gov = gov.difference(unary_union([cep, yuva]))
    for o in ext_u("Ray_Fren_KapakDamper_MAVI", gov, YW, 8.8):     # kapak + damper gövdesi TEK parça
        kes = [box(f"kk{sz}", RB(21.0)*MM, RB(18.7)*MM, 4.0*MM, 10*MM, (-18.5 if sz < 0 else 13.6)*MM, (-13.6 if sz < 0 else 18.5)*MM) for sz in (-1, 1)]   # yay kancası yatay deliği
        kes += [box("gsl", RB(84.6)*MM, RB(1.9)*MM, 3.5*MM, 10*MM, -0.75*MM, 4.85*MM),            # üstü açık silindir kanalı
                box("gst", RB(88.5)*MM, RB(26.0)*MM, 5.2*MM, 10*MM, -12*MM, -6.2*MM),               # kolon dışında alçak basamak
                box("gst2", RB(88.5)*MM, RB(26.0)*MM, 5.2*MM, 10*MM, 7.4*MM, 12*MM),
                box("gcen", RB(87.8)*MM, RB(85.6)*MM, 6.4*MM, 10*MM, 1.4*MM, 2.7*MM)]
        diff(o, kes); parts.append(finish(o, M_MAVI, 60))
    # kapak ucu düz ve rayın dudaklarıyla aynı yükseklikte (foto 57abc789): üst dilim 8.8 -> 9.6
    ust = kap.difference(unary_union([cep, yuva, sb(1.9, -0.75, 30.0, 4.85)]))
    for o in ext_u("Ray_Fren_KapakDamper_MAVI_Ust", ust, 8.8, 9.6): parts.append(finish(o, M_MAVI, 60))
    # ===== MAVİ KIZAK DİLİ (yeşille hareket eder) =====
    # sol bacakta dikdörtgen pencere + içinde ön uçtan bağlı, arkaya doğru sivrilen esnek dil (L kesik, foto 93398251)
    dl = rr(88.2, 142.8, -6.6, 7.1, 0.8).difference(unary_union([sb(88.0, 0.6, 143.0, 4.0), rr(103.5, 119.0, -4.2, -1.0, 0.3)]))
    dl = unary_union([dl, Polygon([(119.2, -2.2), (108.6, -2.2), (106.4, -1.35), (119.2, -1.35)])])   # düz dil, ucu kısa pah: açıklık L şeklinde kalır
    for o in ext_u("Ray_Fren_KizakDili_MAVI", dl, YW, 5.0, D_KAP): parts.append(finish(o, M_MAVI, 60))
    # dilin ön ucu: yeşilin altından çıkan mavi halka + içindeki çelik dil
    hal = rr(165.5, 172.4, -3.6, 3.6, 1.2).difference(rr(168.4, 171.4, -2.1, 2.1, 0.6)).union(sb(142.0, -2.6, 166.0, 2.6))
    for o in ext_u("Ray_Fren_DilHalka_MAVI", hal, YW, 3.4, D_KAP): parts.append(finish(o, M_MAVI, 60))
    for o in ext_u("Ray_Fren_DilUcu_CELIK", rr(168.6, 171.2, -1.8, 1.8, 0.3), YW, 2.2, D_KAP): parts.append(finish(o, M_CELIK, 60))
    # ===== YEŞİL TAŞIYICI =====
    taban = rr(143.0, 169.5, -20.7, 20.7, 0.8)
    for o in ext_u("Ray_Fren_TasiyiciTaban_YESIL", taban, YW, 3.2, D_KAP): parts.append(finish(o, M_YESIL, 60))
    orta = Polygon([(143.0, -10.6), (169.0, -10.6), (169.0, -3.0), (167.0, -3.0), (166.0, -2.0), (166.0, 2.0), (167.0, 3.0), (169.0, 3.0), (169.0, 10.6), (143.0, 10.6)])
    pen = unary_union([rr(146.0, 150.6, z0, z1, 0.5) for z0, z1 in ((-8.3, -5.5), (5.5, 8.3))] +
                      [rr(155.5, 166.2, z0, z1, 0.6) for z0, z1 in ((-8.1, -5.6), (5.6, 8.1))] +
                      [LineString([(162.6, -3.2), (162.6, 2.6)]).buffer(1.6, 24)])
    for o in ext_u("Ray_Fren_TasiyiciOrta_YESIL", orta.difference(pen), 3.0, 6.6, D_KAP): parts.append(finish(o, M_YESIL, 60))
    for sz in (-1, 1):   # yan yay muhafazaları: yuvarlak sırtlı, yay arkadan içine girer
        for o in ext_u(f"Ray_Fren_YayYuvasi{sz}_YESIL", sb(143.0, sz*14.0 if sz > 0 else -20.6, 169.5, sz*20.6 if sz > 0 else -14.0), 3.0, 5.6, D_KAP):
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=3.2*MM, depth=26.5*MM, location=(RB(156.25 + D_KAP)*MM, 5.4*MM, sz*17.3*MM), rotation=(0, math.pi/2, 0))
            cy = bpy.context.object; diff(o, [cy], union=True)
            diff(o, [box(f"yk{sz}", RB(152.0 + D_KAP)*MM, RB(142.0 + D_KAP)*MM, 1.4*MM, 4.5*MM, (sz*17.3 - 1.9)*MM, (sz*17.3 + 1.9)*MM),
                     box(f"yd{sz}", RB(167.4 + D_KAP)*MM, RB(165.6 + D_KAP)*MM, 7.0*MM, 10*MM, (sz*17.3 - 0.9)*MM, (sz*17.3 + 0.9)*MM)])
            parts.append(finish(o, M_YESIL, 50))
    # ağzın ortasındaki minik tırnak (mavi halkanın üstüne basar)
    tir = Polygon([(166.0, -1.5), (169.6, -1.5), (170.4, -0.9), (170.4, 0.9), (169.6, 1.5), (166.0, 1.5)])
    for o in ext_u("Ray_Fren_TasiyiciTirnak_YESIL", tir, 3.4, 4.6, D_KAP): parts.append(finish(o, M_YESIL, 60))
    bacak = unary_union([Polygon([(169.0, sz*10.6), (172.4, sz*10.8), (173.6, sz*11.8), (172.6, sz*12.6), (172.0, sz*12.0), (172.2, sz*14.4), (169.0, sz*14.4)]) for sz in (-1, 1)])
    for o in ext_u("Ray_Fren_TasiyiciBacak_YESIL", bacak, YW, 2.4, D_KAP): parts.append(finish(o, M_YESIL, 60))
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.95*MM, depth=4.0*MM, location=(RB(162.6 + D_KAP)*MM, 7.4*MM, 0.8*MM), rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.name = "Ray_Fren_TasiyiciPim_CELIK"; parts.append(finish(o, M_CELIK))
    # gri damper silindiri (mavi gövdenin kanalında, fotoğrafta z 0..5.2, u 3..88)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.55*MM, depth=81*MM, location=(RB(43.5)*MM, 5.6*MM, 2.05*MM), rotation=(0, math.pi/2, 0))
    o = bpy.context.object; o.name = "Ray_Fren_DamperSilindir_GRI"; parts.append(finish(o, M_GRI))
    # çelik piston mili: gri silindirin içinden yeşil taşıyıcıya
    u_g = 143.0 + D_KAP
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.75*MM, depth=(u_g + 4 - 70)*MM, location=(RB((u_g + 4 + 70)/2)*MM, 5.6*MM, 2.3*MM), rotation=(0, math.pi/2, 0))
    o = bpy.context.object; o.name = "Ray_Fren_PistonMili_CELIK"; parts.append(finish(o, M_CELIK))
    # iki yay: mavi kapağın kenarlarından yeşil taşıyıcıya (açınca uzar, kapanınca kısalır)
    for z in (-17.3, 17.3):       # mavi kapaktaki kare kancadan (u 23.7) yeşilin üst köşesine; sac üstüne yatık
        sp = spring(f"Ray_Fren_Yay{'Sol' if z < 0 else 'Sag'}_CELIK", RB(22.0), RB(u_g + 6.0), z, T_DIS + 1.75, r=1.75, wire=0.4, pitch=1.0)
        sp.data.materials.append(M_CELIK); parts.append(sp)

    return parts


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    pull = float(os.environ.get("PULL", "0"))
    parts = build(pull)
    if os.environ.get("GIZLE") == "1":   # fren ünitesini görmek için orta/iç kızağı ve kafesleri gizle
        for o in list(bpy.data.objects):
            if any(k in o.name for k in ("OrtaKizak", "IcKizak", "Kafes", "Bilye", "IcMavi", "Percin", "AyirmaMandali")): bpy.data.objects.remove(o)
    if os.environ.get("ARKA") == "1":    # dolap tarafını göster (ray 180° çevrilir)
        for o in parts: o.select_set(True)
    import bmesh as _b
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load("/home/claude/sise/assets/lebombo_4k.exr")
    w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    bg = bpy.data.meshes.new("bg"); bm = _b.new(); _b.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0); bm.to_mesh(bg); bm.free()
    fo = bpy.data.objects.new("Zemin", bg); sc.collection.objects.link(fo); fo.location.y = float(os.environ.get("ZY", "-0.03"))
    fo.rotation_euler = (math.pi/2, 0, 0)
    fo.data.materials.append(mat("Zemin", (0.32, 0.32, 0.33), 0, 0.7))
    if os.environ.get("ZEMIN") == "0": bpy.data.objects.remove(fo)
    for nm, loc, en in (("A", (0.1, 0.5, 0.35), 60.0), ("B", (0.5, 0.35, -0.2), 30.0)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = 0.6
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0.22, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    c = [float(v) for v in os.environ.get("CAM", "0.22,0.55,0.10").split(",")]
    t = [float(v) for v in os.environ.get("TGT", "0.22,0.005,0").split(",")]
    cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = float(os.environ.get("LENS", "50")); cd.clip_start = 0.002
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("S", "32")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("RX", "1200")); sc.render.resolution_y = int(os.environ.get("RY", "500"))
    sc.view_settings.view_transform = os.environ.get("VT", "AgX"); sc.view_settings.exposure = float(os.environ.get("EXP", "-0.8"))
    if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
    if os.environ.get("GLB"):
        bpy.ops.export_scene.gltf(filepath=os.environ["GLB"], export_format="GLB", use_selection=False); sys.exit(0)
    sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
