# Parça 10 – Blum TANDEM 30 kg KISMİ AÇILIM ray: SABİT PARÇA (dolap profili), v3
# Sadece sac gövde: içindeki mekanizma (gri damper, siyah senkron kızağı, beyaz kilit) ve açılan kızak sonraki turlarda.
# Kaynak: Seyrani'nin 13 Ara 2026 fotoğrafları (IMG_6967..6978) + v2 düzeltme fotoğrafları (iç detay x2, alttan görünüş). Kumpas ekranları kapalı olduğu için
# ölçüler kumpas cetvelinden ölçeklenerek alındı (yan görünüş 4.63 px/mm, üst görünüş 8.7 px/mm). Ayrıntı: NOTLAR.md.
# Eksen: X ray boyu (0 = ön uç, +X arkaya), Y derinlik (0 = delikli flanşın dış yüzü / dolap duvarı), Z yükseklik (0 = taban altı).
# Fotoğraftaki ray dıştan bakınca ön ucu sağda kalan eştir: gövde -Y yönüne uzanır (AYNA=1, varsayılan). AYNA=0 karşı eşi verir (+Y).
# Çalıştırma: PYTHONPATH=<shapely klasörü> Blender -b --python-use-system-env -P blum_kismi_sabit.py -- cikti.png
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # Ray_Frenli klasörüne __pycache__ yazılmasın
sys.path.insert(0, os.path.join(HERE, "..", "Ray_Frenli"))
from parca8_ray import sweep_x, sac, prism_y, prism_z, sb2, cap_shp, mat, finish
from plaka import diff, lathe, MM
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

# ---------------- ANA ÖLÇÜLER (mm) — hepsi fotoğraftan, TAHMİN (kumpas değeri gelince güncellenecek)
L = 298.0        # boy: yan görünüş 299, tepeden 297 (NL 300 ile uyumlu)
T = 1.2          # sac kalınlığı
H = 43.0         # delikli flanş yüksekliği (v1: 42)
W = 35.0         # taban genişliği, dış (v3: uç kesit fotoğrafı oranı taban/flanş ≈ 0.80; v2'deki 44 yanlıştı)
H2 = 15.0        # karşı duvar yüksekliği (kesit: duvar/flanş ≈ 0.35); tabana 90° keskin büküm
LIP = 7.7        # duvarın üstünden 90° içe (flanşa doğru) dönen düz dudak (kesit: 0.18 x flanş)
HEM = 1.6        # flanş üst kenarı: dışa doğru eğik kısa ağız (geri dönüşlü kıvrım değil)
UP = 0.0         # v3: tabanda basamak YOK (basamak flanşta, aşağıda)
STEP_Z = 11.6    # flanşın alt kısmı (tabandan bu yüksekliğe kadar) dışa doğru kaçık (kesit fotoğrafı)
STEP_S = 1.3     # kaçıklık miktarı (dışa, -Y)
YK = W / 44.0    # v2'de taban 44 kabulüyle oranlanan Y değerlerini yeni genişliğe ölçekler

AYNA = os.environ.get("AYNA", "1") == "1"   # 1: fotoğraftaki ray (gövde -Y'ye uzanır); 0: eşi (ayna)

# ---------------- KESİT (orta çizgi; Y-Z düzleminde), uçtan uca:
# flanş üst kıvrımı -> flanş (Y=0) aşağı -> flanşta dışa basamak -> taban -> 90° karşı duvar -> 90° içe düz dudak
t2 = T / 2
P = [(-HEM + t2, H - t2), (t2, H - 2.4), (t2, STEP_Z + 0.7),
     (t2 - STEP_S, STEP_Z - 0.7), (t2 - STEP_S, t2),
     (W - t2, t2), (W - t2, H2 - t2), (W - t2 - LIP, H2 - t2)]
R = [0.8, 0.8, 0.8, 1.6, 1.1, 1.1]   # büküm yarıçapları (orta çizgi), tahmin; duvar ve dudak bükümleri keskin 90°

# ---------------- DELİKLER: flanşta 2 grup, 2 sıra. v2: havşa DEĞİL, içe çekilmiş yakalı delik (foto 1-2)
HOLE_D = 7.0                                # delik çapı
COL_D, COL_H = 9.2, 1.8                     # yaka dış çapı / flanş iç yüzünden yüksekliği
ROW_Z = (H - 9.5, H - 23.0)                 # sıralar flanş üst kenarından 9.5 ve 23 mm aşağıda
COL_ON = (5.5, 15.5, 25.5, 35.5)            # ön grup: 4 sütun, 10 mm adım (ön uçtan)
COL_ARKA = (156.0, 166.0, 176.0)            # arka grup: 3 sütun

# ---------------- TABANDAKİ AÇIKLIKLAR (ön uçtan X, flanştan Y) — v2: alttan görünüş fotoğrafı.
# X: ray boyu 298 mm'ye oranlanarak (ortalama 6.74 px/mm); Y: her kesitte taban genişliğine (44) oranlanarak (perspektif düzeltmeli)
KUCUK_KARE = (26.3, 30.4, 3.0*YK, 7.3*YK)   # küçük kare x0,x1,y0,y1
KARE = (34.6, 47.0, 13.3*YK, 20.3*YK)             # dikdörtgen pencere
SENKRON = (77.8, 210.4, 6.2*YK, 18.6*YK)    # siyah senkron kızağının göründüğü uzun pencere (alttan foto)
OVAL = [(133.7, 30.5*YK), (222.7, 30.5*YK), (272.8, 30.5*YK)]   # oval yarıklar
OVAL_LW = (6.5, 3.4)

# ---------------- KÖŞE DOLGULARI (flanş-taban köşesinde içbükey, kaynak dikişi gibi; Seyrani v3 yorumu), ön uçtan x0,x1
GUSSET = [(11.5, 18.5), (38.0, 45.0)]
G_UP, G_IN = 10.0, 7.5                      # flanşa çıktığı yükseklik / tabana girdiği mesafe (iç köşeden)


def _hull(name, centers, r):
    """Verilen merkezlerdeki r yarıçaplı kürelerin dışbükey zarfı (kapalı, manifold)."""
    import bmesh
    bm = bmesh.new()
    for (x, y, z) in centers:
        tmp = bmesh.new(); bmesh.ops.create_uvsphere(tmp, u_segments=24, v_segments=12, radius=r*MM)
        for v in tmp.verts: bm.verts.new((v.co.x + x*MM, v.co.y + y*MM, v.co.z + z*MM))
        tmp.free()
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def gusset(name, xa, xb, n_arc=18, n_x=14):
    """Flanş-taban köşesinde köşe kaynağı: kesit üçgen, yüzü hafif içbükey; X uçlarına doğru yumuşakça biter."""
    import bmesh
    y0, z0 = T - STEP_S - 0.3, T - 0.3          # sacın içine biraz gömülü köşe
    xc, hw = (xa + xb) / 2, (xb - xa) / 2
    bm = bmesh.new(); rings = []
    for i in range(n_x + 1):
        u = -1 + 2 * i / n_x
        sc = max(0.10, (1 - u ** 4) ** 0.5)       # uçlara doğru yumuşak biter
        x = xc + u * hw
        A, Bz = (G_IN + 0.3) * sc, (G_UP + 0.3) * sc
        pts = [(y0, z0)]
        ln = math.hypot(A, Bz); ny, nz = -Bz / ln, -A / ln   # hipotenüse dik, köşeye doğru
        for k in range(n_arc + 1):                  # düz kaynak yüzü, hafif içbükey (sehim = boyun %10'u)
            t = k / n_arc; sag = 0.10 * ln * 4 * t * (1 - t)
            pts.append((y0 + A * (1 - t) + ny * sag, z0 + Bz * t + nz * sag))
        rings.append([bm.verts.new((x * MM, y * MM, z * MM)) for y, z in pts])
    m = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def gusset_dent(name, xa, xb):
    """Dıştan bakınca kaburganın oluğu (preste dıştan basılan iz)."""
    r = (xb - xa) / 2 - 0.9; xc = (xa + xb) / 2
    return _hull(name, [(xc, -0.6 - STEP_S, G_UP - 3.0), (xc, G_IN - 3.0 - STEP_S, -0.6), (xc, -0.6 - STEP_S, -0.6)], r)


def _cone(name, d0, d1, y0, y1, x, z):
    """Y ekseni boyunca kesik koni (y0'da d0, y1'de d1 çaplı), kapalı (manifold) kesici."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=40, radius1=d0/2*MM, radius2=d1/2*MM, depth=(y1 - y0)*MM)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.rotation_euler = (-math.pi/2, 0, 0)          # koninin -Z ucu (radius1) -> -Y tarafı
    o.location = (x*MM, (y0 + y1)/2*MM, z*MM)
    bpy.context.view_layer.update()
    o.data.transform(o.matrix_world); o.matrix_world.identity()
    return o


def _box(name, x0, x1, y0, y1, z0, z1):
    return prism_z(name, sb2(x0, y0, x1, y1), z0, z1)


def build():
    M_RAY = mat("RayGalvaniz", (0.78, 0.81, 0.86), 1.0, 0.22)
    prof = sweep_x("Blum_SabitProfil", sac(P, T, mirror=False, radii=R), 0.0, L)
    holes = [(x, z) for x in COL_ON + COL_ARKA for z in ROW_Z]

    # 1) içe çekilmiş delik yakaları + köşe kaburgaları (birleştir)
    add = [_cone(f"y{i}", COL_D, COL_D - 0.6, T - 0.2, T + COL_H, x, z) for i, (x, z) in enumerate(holes)]
    add += [gusset(f"g{k}", a, b) for k, (a, b) in enumerate(GUSSET)]
    diff(prof, add, union=True)
    # kaburga kürelerinin sacın dışına taşan kısmını kes
    xs = [a for a, b in GUSSET] + [b for a, b in GUSSET]
    diff(prof, [_box("dis_y", min(xs) - 5, max(xs) + 5, -8.0, -STEP_S, -1.0, STEP_Z - 2.0),
                _box("dis_z", min(xs) - 5, max(xs) + 5, -STEP_S - 1.0, W + 1, -6.0, 0.0)])

    # 2) delikler (dış ağzı hafif pahlı), taban açıklıkları, kaburga dış olukları
    cut = []
    for i, (x, z) in enumerate(holes):
        cut += [_cone(f"h{i}a", HOLE_D + 1.4, HOLE_D, -0.7, 0.35, x, z),
                _cone(f"h{i}b", HOLE_D, HOLE_D, -1.0, T + COL_H + 1.0, x, z)]
    floor = [sb2(KUCUK_KARE[0], KUCUK_KARE[2], KUCUK_KARE[1], KUCUK_KARE[3]),
             sb2(KARE[0], KARE[2], KARE[1], KARE[3]),
             sb2(SENKRON[0], SENKRON[2], SENKRON[1], SENKRON[3])]
    floor += [cap_shp(x, y, *OVAL_LW) for x, y in OVAL]
    fl = unary_union(floor).buffer(0.4, 8).buffer(-0.4, 8)   # köşeler hafif yuvarlak (zımba)
    for k, g in enumerate(fl.geoms if hasattr(fl, "geoms") else [fl]):
        cut.append(prism_z(f"taban_kes{k}", g, -1.0, T + UP + 1.0))
    # v3: dıştan oluk YOK (kesici sacı delip geçiyordu; köşe dolgusu kaynak gibi düz durur)
    diff(prof, cut)

    finish(prof, M_RAY)
    for f in prof.data.polygons:                     # düz yüzler düz gölgelensin (delikli flanşta leke olmasın)
        if max(abs(c) for c in f.normal) > 0.999: f.use_smooth = False
    if AYNA:                                         # fotoğraftaki ray: dıştan bakınca ön uç sağda -> Y aynası
        from mathutils import Matrix
        prof.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); prof.data.flip_normals()
    return [prof]


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    parts = build()
    import bmesh as _b
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.57, 0.6, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = float(os.environ.get("WS", "0.35"))
    bg = bpy.data.meshes.new("bg"); bm = _b.new(); _b.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0); bm.to_mesh(bg); bm.free()
    fo = bpy.data.objects.new("Zemin", bg); sc.collection.objects.link(fo); fo.location.z = float(os.environ.get("ZZ", "-0.0005"))
    fo.data.materials.append(mat("Zemin", (0.32, 0.32, 0.33), 0, 0.7))
    if os.environ.get("ZEMIN") == "0": bpy.data.objects.remove(fo)
    for nm, loc, en in (("A", (0.05, -0.35, 0.45), 70.0), ("B", (0.4, 0.4, 0.3), 35.0)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = 0.6
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0.15, 0.02, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    c = [float(v) for v in os.environ.get("CAM", "-0.10,-0.20,0.16").split(",")]
    t = [float(v) for v in os.environ.get("TGT", "0.14,-0.018,0.012").split(",")]
    up = os.environ.get("UP", "Y")
    cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", up).to_euler()
    cd.lens = float(os.environ.get("LENS", "50")); cd.clip_start = 0.002
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("S", "32")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("RX", "1200")); sc.render.resolution_y = int(os.environ.get("RY", "700"))
    sc.view_settings.view_transform = os.environ.get("VT", "AgX"); sc.view_settings.exposure = float(os.environ.get("EXP", "-1.2"))
    if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
    if os.environ.get("GLB"):
        for o in [o for o in bpy.data.objects if o.name == "Zemin"]: bpy.data.objects.remove(o)   # zemin duzlemi GLB icine girmesin
        bpy.ops.export_scene.gltf(filepath=os.environ["GLB"], export_format="GLB", use_selection=False); sys.exit(0)
    sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
