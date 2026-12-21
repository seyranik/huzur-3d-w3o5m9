# Parça 9 – Minnes 46SC x 450 FRENSİZ teleskopik ray, v5 TASLAK (22 Ara 2026 incelemesi; onay bekliyor, onaylı sürüm v4)
# DUZ ortam değişkeni: virgülle hangi düzeltmelerin açık olacağı (boş = hepsi, "0" = hiçbiri = v4). Liste: NOTLAR_v5.md
# Temel: ../Ray_Frenli/parca8_ray.py (onaylı kesitler, sac kalınlıkları, büküm yarıçapları, ön uç delikleri AYNEN içe aktarılır).
# Frenliden farklar (13 fotoğraf, IMG_6892..6904): fren ünitesi yok; dış rayın arka yarısı (diller/delikler) farklı;
# arka uçta web'den 90° kalkan dile geçirilmiş gri "8" tampon; iç kızak arka ucunda trapez çentik, ön ucunda bükük dil;
# orta kızakta uzun oval pencereler. Ölçü kaynakları ve tahminler: NOTLAR.md.
# Eksen (frenliyle aynı): X ray boyu (0 = ön uç, +X arkaya), Y derinlik (0 = dış kızak sırtı, +Y sepete), Z yükseklik.
# Çalıştırma: PYTHONPATH=<shapely+pillow klasörü> Blender -b -P parca9_ray_frensiz.py -- cikti.png
import bpy, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True   # Ray_Frenli klasörüne __pycache__ yazılmasın
sys.path.insert(0, os.path.join(HERE, "..", "Ray_Frenli"))
from parca8_ray import (sweep_x, sac, capsule_y, prism_y, sb2, cap_shp, plate_y, prism_z, u_slot, mat, finish, balls,
                        P_DIS, P_ORTA, P_IC, R_DIS, R_ORTA, R_IC, T_DIS, T_ORTA, T_IC, L_DIS, L_ORTA, L_IC, ORTA_ORAN, CL_IC)
from plaka import box, diff, MM
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from shapely.affinity import scale

DUZ = {int(k) for k in os.environ.get("DUZ", "1,2,3,4,5,6,7,8,9,10,11").split(",")}
if 10 in DUZ:
    import bmesh
    _finish = finish
    def finish(o, m, ang=35):   # aynı noktadaki çift köşeler kaynatılır (v4: plaka parçaların kenarları açıktı)
        if o.type == "MESH":
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free()
        return _finish(o, m, ang)
CL_DIS = 430.0   # dış kafes (siyah şerit) en fazla boyu: fotoğrafta boydan boya görünür (tahmin)
XI0 = 0.0        # kapalıyken uç kızak ön ucu dış kızağın ön ucuyla aynı hizada, tam kapanır (kullanıcı)
T2F = 13.5 + L_ORTA - 223.0          # orta kızak yolu: tam açıkta arka ucu 2. U'nun bittiği yerde (kullanıcı, IMG_6908)
T3F = 226.6   # uç kızak yolu: yarım açılır, tam açıkta arka ucu orta kızağın ön ucundan ~203 mm içeride (kullanıcı)
TRAVEL_F = T2F + T3F
CL_ICF = 196.0   # uç kızak bilye kafesi boyu: 196 mm (IMG_6921 / 6925 kumpaslı, IMG_6938 ile teyit)
XM0 = 13.5       # kapalıyken orta kızak arka ucu dış uçtan 10.5 mm içeride (IMG_6904 dudak uçları, tahmin)

if 2 in DUZ:   # IMG_6920 (kapalı, uç kızak çıkık): arka uç 10.4 içeride, ön uç dış kızakla hizalı -> boy 435 (v4: 424). Tam açıkta arka uç F 238 (IMG_6913/6921/6923)
    L_ORTA = 435.0; XM0 = 2.6
    T2F = XM0 + L_ORTA - 238.0
    T3F = 449.6 - T2F            # toplam yol 449.6: sitedeki onaylı tam açık konum (arka klips vidası orta pencerede)
CL_DIS5 = 217.0                  # siyah dış kafes sabit boylu (IMG_6920 217.6, 6923 219, 6913 215)
BIL_DIS5 = (11.0, 30.5, 57.0, 91.0, 125.5, 160.0, 186.5, 206.0)   # yanda 8 bilye (IMG_6913 / 6921)


def build(pull=0.0, xm=None):
    """pull: iç kızak çekilme mm (0 kapalı, 440 tam açık); xm: orta kızak ön ucu (yoksa frenlideki oran)."""
    M_RAY = mat("RayGalvaniz", (0.78, 0.81, 0.86), 1.0, 0.22)
    M_SIYAH = mat("PlastikSiyah", (0.02, 0.02, 0.02), 0.0, 0.45)
    M_TAMPON = mat("TamponGri", (0.40, 0.41, 0.42), 0.0, 0.55)    # açık gri plastik (IMG_6899/6900)
    M_CELIK = mat("Celik", (0.90, 0.90, 0.92), 1.0, 0.12)
    parts = []
    xo = 0.0; xm = -max(0.0, pull - T3F) + XM0 if xm is None else xm; xi = -pull + XI0
    F = lambda u: xo + u                     # dış kızak: ön uçtan
    R = lambda u: xo + L_DIS - u             # dış kızak: arka uçtan

    # ---------- DIŞ KIZAK (kesit frenliyle aynı)
    dis = sweep_x("Ray_DisKizak", sac(P_DIS, T_DIS, radii=R_DIS), xo, xo + L_DIS)
    # ön yarı: Minnes çizimi (frenliyle aynı)
    H = [cap_shp(F(u), 0, 6.2, 6.2) for u in (35.0, 99.0)]
    H += [cap_shp(F(u), 0, 4.4, 4.4) for u in (25.4, 89.4)]
    H += [cap_shp(F(67.0), 0, 6.2, 6.2)]          # çizimdeki Ø4.4@62 yerine: 1. dilin arkasında Ø6.2 @ 67 (IMG_6919, kumpaslı)
    H += [cap_shp(F(u), 0, 9.6, 4.5) for u in (50.8, 114.8)]
    H += [cap_shp(F(6.0), 0, 5.0, 5.0)]
    # arka yarı: IMG_6919 (kumpaslı, dış kızak tek başına; 448 mm = 2150 px, ±0.5 mm), 13 Ara 2026
    H += [cap_shp(F(u), 0, 6.2, 6.2) for u in (257.3, 386.1)]           # 3. ve 4. dilin yuvarlak delikleri
    H += [cap_shp(F(u), 0, 9.6, 4.5) for u in (270.0, 345.8, 398.8)]   # ovaller
    H += [cap_shp(F(315.0), 0, 4.8, 4.8), cap_shp(F(330.0), 0, 5.3, 5.3), cap_shp(F(428.0), 0, 4.4, 4.4)]
    H.append(Point(F(162.3), 0.0).buffer(2.3, 32))   # 2. dil ile 3. dil arasında tekil delik Ø4.6 (IMG_6919)   # dört U dilin tam ortası, rayın orta ekseninde (kullanıcı)                       # etiket kenarındaki küçük delik (IMG_6893)
    H.append(sb2(R(7.6), -11.25, R(-1), 11.25).buffer(-0.8, 8).buffer(0.8, 8))  # arka uç: tampon dili kalkınca kalan çentik
    HU = unary_union(H)
    cut = [prism_y("d_delikler", HU, -2, 3)]
    DIL = []
    for xa, xb in ((13.4, 58.6), (78.0, 123.0), (243.6, 280.0), (372.3, 407.8)):   # U diller: boşluk önde, dil arkadan bağlı
        cut.append(u_slot(f"du{xa}", F(xa), F(xb)))
        # dil sacın parçası: arka ucu bağlı, ayrı kesilmez (kullanıcı: "alt ucu da açılmış" hatası)
    diff(dis, cut); parts.append(finish(dis, M_RAY))
    for sz in (-1, 1):                       # ön uç baklava stop kabartmaları (frenliyle aynı)
        dm = Polygon([(F(9.0) - 4.2, 5.2), (F(9.0), 3.4), (F(9.0) + 4.2, 5.2), (F(9.0), 7.0)])
        z0, z1 = (20.85, 21.70) if sz > 0 else (-21.70, -20.85)
        parts.append(finish(prism_z(f"Ray_DisKizak_Stop{sz}", dm, z0, z1), M_RAY))
    # arka uç dili: web'in ortası 90° yukarı bükülür (iç büküm R1), tampon bu dile geçer (IMG_6899/6900/6904)
    xb_ = R(6.0)                             # çentik derinliği 7.6 (IMG_6919): dil çentiğin dibinden kalkar
    tab = sac([(R(7.65), T_DIS/2), (xb_, T_DIS/2), (xb_, 7.6)], T_DIS, mirror=False, radii=[1.0 + T_DIS/2])
    parts.append(finish(prism_z("Ray_DisKizak_TamponDili", tab, -7.0, 7.0), M_RAY))
    if 6 in DUZ:   # tampon üstten ÜÇ loblu, 21.5 x 9.6, ortası delik (IMG_6904 yakın, 23.5 px/mm; IMG_6899 / 6900 / 6921)
        xt = xb_ + 0.6
        uc = unary_union([scale(Point(xt, z_).buffer(1.0, 64), 4.4, 4.15) for z_ in (-6.6, 6.6)] + [scale(Point(xt, 0).buffer(1.0, 64), 4.8, 3.7)]).buffer(-0.3, 16).buffer(0.3, 16)
        uc = uc.difference(unary_union([sb2(xb_ - 0.75, -7.5, xb_ + 1.5, 7.5), Point(xt, 0).buffer(2.7, 48)]))
        parts.append(finish(plate_y("Ray_Tampon_GRI", uc, T_DIS + 0.05, 8.0), M_TAMPON))
    else:
        # gri tampon: üstten "8" (z boyunca iki lob, 21 x 6.6 mm), ortasındaki yarıktan dil geçer
        sekiz = unary_union([scale(Point(xb_ - 0.0, s*5.25).buffer(1.0, 48), 3.3, 5.3) for s in (-1, 1)]).buffer(0.6, 16).buffer(-0.6, 16)
        sekiz = sekiz.difference(sb2(xb_ - 0.75, -7.2, xb_ + 0.75, 7.2))
        parts.append(finish(plate_y("Ray_Tampon_GRI", sekiz, T_DIS + 0.05, 8.0), M_TAMPON))

    # ---------- ORTA KIZAK (kesit frenliyle aynı; delikler fotoğraftan, ön uçtan u)
    orta = sweep_x("Ray_OrtaKizak", sac(P_ORTA, T_ORTA, radii=R_ORTA), xm, xm + L_ORTA)
    # 13 Ara 2026, IMG_6919-6929 (kumpaslı): ön uçta DELİK oval (halı görünüyor), ortada ikinci pencere,
    # 223 mm civarında basık yuva + iki delik, arkada uzun pencere. Ölçek dış kızak boyuna göre (±1 mm).
    W_PEN = 10.5
    P_ON, P_ORT, P_UC, P_ARK = (43.9, 38.3), (148.85, 40.1), (218.2, 45.0), (L_ORTA - 21.0, 35.7)
    if 3 in DUZ: P_ON, P_ORT, P_ARK = (43.4, 35.2), (145.3, 45.2), (L_ORTA - 24.1, 35.3)   # IMG_6920 + 6923
    oc = [capsule_y("o_pen_on", xm + P_ON[0], 0, P_ON[1], W_PEN, y0=0, y1=5),        # u 24.7-63 (IMG_6925 / 6929)
          capsule_y("o_pen_orta", xm + P_ORT[0], 0, P_ORT[1], W_PEN, y0=0, y1=5),    # u 128.8-168.9 (IMG_6929)
          capsule_y("o_pen_arka", xm + P_ARK[0], 0, P_ARK[1], W_PEN, y0=0, y1=5)]     # arka uçtan 3.1-38.8 (IMG_6921)
    yuva_o = cap_shp(xm + 223.5, 0, 24.0, W_PEN)                                # basık yuva u 211.5-235.5 (IMG_6921)
    if 1 in DUZ: oc.append(capsule_y("o_pen_uc", xm + P_UC[0], 0, P_UC[1], W_PEN, y0=0, y1=5))   # üçüncü PENCERE (v4: basık yuva; delikler dış kızağınmış)
    else: oc.append(prism_y("o_yuva", yuva_o, 2.85, 5.0))
    oc.append(prism_y("o_onpen", sb2(xm + 14.8, -5.5, xm + 22.0, 5.5).buffer(-0.8, 8).buffer(0.8, 8), 0, 5))   # ön uç penceresi: siyah kapağın dili oturur (IMG_6936)
    if 1 not in DUZ: oc += [capsule_y("o_r1", xm + 226.1, 0, 6.5, 6.5, y0=0, y1=5), capsule_y("o_r2", xm + 216.7, 0, 3.5, 3.5, y0=0, y1=5)]
    if 3 in DUZ:   # iki küçük yarık u 349.4-355.4; dış kenarları sepete doğru kıvrık (IMG_6928 / 6923)
        U0 = L_ORTA - 85.6
        oc += [prism_y(f"o_tk{s_}", sb2(xm + U0, min(s_*3.1, s_*5.3), xm + U0 + 6.0, max(s_*3.1, s_*5.3)), 0, 5) for s_ in (-1, 1)]
        for s_ in (-1, 1):
            tk = sac([(3.0, s_*7.0), (3.3, s_*5.9), (4.9, s_*5.6)], 0.8, mirror=False, radii=[0.7])   # kıvrık dudak, yükseklik ~1.5 TAHMİN
            parts.append(finish(sweep_x(f"Ray_OrtaKizak_YarikDudak{s_}", tk, xm + U0 - 0.2, xm + U0 + 6.2), M_RAY))
    else:
        oc += [prism_y(f"o_tk{s_}", sb2(xm + 341.6, s_*4.3 - 1.2, xm + 345.2, s_*4.3 + 1.2), 0, 5) for s_ in (-1, 1)]   # iki küçük dikdörtgen yarık (IMG_6921)
    diff(orta, oc); parts.append(finish(orta, M_RAY))
    if 1 not in DUZ:
        yuva_alt = yuva_o.difference(unary_union([Point(xm + 226.1, 0).buffer(3.25, 32), Point(xm + 216.7, 0).buffer(1.75, 32)]))
        parts.append(finish(plate_y("Ray_OrtaKizak_Yuva", yuva_alt, 1.35, 1.95), M_RAY))   # yuvanın dış kızak tarafına çıkan sırtı
    if 7 in DUZ:   # arka uçta yan duvarlarda dışa basılmış durdurma çıkıntısı, uçtan 9.9 (IMG_6904 / 6923): siyah kafes buna dayanır
        for s_ in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0*MM, location=((xm + L_ORTA - 9.9)*MM, 7.0*MM, s_*17.2*MM))
            o = bpy.context.object; o.scale = (2.0, 1.8, 1.8); o.name = f"Ray_OrtaKizak_ArkaStop{s_}"
            bpy.ops.object.transform_apply(scale=True); parts.append(finish(o, M_RAY))
    # siyah ön kapak (IMG_6930-6937, kumpaslı; ölçek 6.9 px/mm, IMG_6936): ön uçta profil boyu alın (u -1.7..0),
    # önünde yarım daire yay (R 9.8, uçtan 3.6 mm önde), iç yüzde "4" yazılı D mandal (yuvarlak ucu u 6.2, kol u 11-15),
    # pencereye giren dil (u 15-21.4, en 10.4, içinde küçük kare delik), dudak uçlarını saran kulaklar.
    # İç kızak flanşları (|z| 10.9-12.1, y>=3.8) ve dış kızak için boşluk bırakılır. Kalınlıklar tahmin.
    bos = unary_union([sac(P_IC, T_IC + 0.5, radii=R_IC), sac(P_DIS, T_DIS + 0.1, radii=R_DIS)])
    alin = unary_union([sac(P_ORTA, T_ORTA + 1.6, radii=R_ORTA), sb2(1.3, -16.0, 3.45, 16.0), sb2(3.0, -10.3, 5.9 if 11 in DUZ else 6.4, 10.3)]).difference(bos)   # v5: 5.9; uç kızağın ön dili (Y 6.0) kapalıda 0.3 mm giriyordu
    parts.append(finish(sweep_x("Ray_OrtaKizak_OnKapakAlin_SIYAH", alin, xm - 1.7, xm), M_SIYAH))
    K11 = 11 in DUZ   # IMG_6936/6929 DOLAP tarafından, IMG_6923/6934 SEPET tarafından çekilmiş: "4" yazılı D mandal ve kolları sacın dolap yüzünde
    yay = Point(xm - 1.7, 0).buffer(9.8, 64).difference(Point(xm - 1.7, 0).buffer(8.6, 64)).intersection(sb2(xm - 12, -12, xm - 1.6, 12))
    if K11:   # yay basık: ucu sacdan 3.6 önde (v4: 11.5), tabanı ±7.9
        yay = Point(xm + 14.3, 0).buffer(17.9, 128).difference(Point(xm + 14.3, 0).buffer(17.0, 128)).intersection(sb2(xm - 5, -9.5, xm - 1.65, 9.5))
        # sepet yüzünde bütün eni kaplayan taban; uç kızak dudağının geçtiği oluk alçak
        parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakTaban_SIYAH", sb2(xm - 0.1, -15.6, xm + 15.2, 15.6), 3.45, 3.7), M_SIYAH))
        for s_ in (-1, 1): parts.append(finish(plate_y(f"Ray_OrtaKizak_OnKapakYan{s_}_SIYAH", sb2(xm - 0.1, min(s_*12.45, s_*15.6), xm + 15.2, max(s_*12.45, s_*15.6)), 3.6, 5.4), M_SIYAH))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakYay_SIYAH", yay, 1.6, 3.2), M_SIYAH))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakGovde_SIYAH", sb2(xm - 0.1, -10.3, xm + (15.2 if K11 else 11.0), 10.3), 3.45, 5.0), M_SIYAH))
    d_m = unary_union([Point(xm + 12.7, 0).buffer(6.5, 64).intersection(sb2(xm, -7, xm + 12.7, 7)), sb2(xm + 12.7, -6.5, xm + 15.0, 6.5),
                       sb2(xm + 11.0, -10.5, xm + 15.0, 10.5).buffer(-0.5, 8).buffer(0.5, 8)])
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakMandal_SIYAH", d_m, *((1.27, 1.95) if K11 else (3.45, 6.4))), M_SIYAH))
    dil_k = sb2(xm + 14.9, -5.2, xm + 21.4, 5.2).buffer(-0.6, 8).buffer(0.6, 8).difference(sb2(xm + 17.2, -2.2, xm + 19.8, 2.2))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakDili_SIYAH", dil_k, *((1.27, 3.4) if K11 else (2.0, 3.4 if 5 in DUZ else 5.4))), M_SIYAH))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakDis_SIYAH", sb2(xm + 0.5, 5.0, xm + 2.3, 9.8), 5.0, 7.4), M_SIYAH))   # küçük diş (tahmin)
    kulak = sac(P_ORTA, T_ORTA + 0.9, radii=R_ORTA).difference(sac(P_ORTA, T_ORTA + 0.05, radii=R_ORTA))
    kulak = kulak.intersection(unary_union([sb2(6.2, -18.5, 12.0, -12.4), sb2(6.2, 12.4, 12.0, 18.5)])).difference(bos)
    parts.append(finish(sweep_x("Ray_OrtaKizak_OnKapakKulak_SIYAH", kulak, xm - 1.7, xm + 2.4), M_SIYAH))

    # ---------- İÇ KIZAK (uç kızak) — kesit ve boy frenliyle aynı (L_IC 443.5); delikler, çentik ve mandal
    # 13 Ara 2026 kumpaslı fotoğraflardan (IMG_6914..6918) ölçüldü. Konumlar ön uçtan FI (ön uç = bükük dilin dış yüzü).
    ic = sweep_x("Ray_IcKizak", sac(P_IC, T_IC, radii=R_IC), xi, xi + L_IC)
    FI = lambda u: xi + u
    RI = lambda u: xi + L_IC - u
    y0i, y1i = 9, 14
    DY = 4.6                                  # yuvarlak delik çapı (fotoğraf; ovallerle aynı kenar payı düşüldü)
    def grup(tag, u_boy, u_en, u_yuv):         # boyuna oval (vida deliği) + enine oval + yuvarlak, 9.5 x 4.5 ovaller
        return [capsule_y(f"i_{tag}b", FI(u_boy), 0, 9.5, 4.5, y0=y0i, y1=y1i),
                capsule_y(f"i_{tag}e", FI(u_en), 0, 9.5, 4.5, vertical=True, y0=y0i, y1=y1i),
                capsule_y(f"i_{tag}y", FI(u_yuv), 0, DY, DY, y0=y0i, y1=y1i)]
    icc = grup("on", 32.7, 48.6, 64.5)                      # ön grup (IMG_6918 yakın çekim + IMG_6914 tam boy)
    icc += grup("orta", 192.1, 207.55, 223.5)               # orta grup (IMG_6916 + IMG_6914)
    icc += grup("arka", L_IC - 30.8, L_IC - 46.5, L_IC - 62.2)   # arka grup: arka uçtan 30.8 / 46.5 / 62.2 (IMG_6917)
    icc.append(capsule_y("i_y318", FI(318.1), 0, DY, DY, y0=y0i, y1=y1i))  # mandalın arkasındaki tekil yuvarlak
    PERCIN_X = FI(292.2)                                    # mandal perçini (ray ortasında)
    icc.append(capsule_y("i_percin", PERCIN_X, 0, 5.0, 5.0, y0=y0i, y1=y1i))
    # arka uç çentiği (IMG_6917): ağız 11.4, yanlar içe daralır, dipte iki yuvarlak kulak (R1.05, derinlik 6.8), arası düz (5.75)
    d2x = lambda d: RI(d)
    ch = unary_union([Polygon([(-1, -5.9), (0, -5.7), (5.75, -4.45), (5.75, 4.45), (0, 5.7), (-1, 5.9)]),
                      Point(5.75, -3.45).buffer(1.05, 32), Point(5.75, 3.45).buffer(1.05, 32)])
    ch = ch.buffer(0.3, 16).buffer(-0.3, 16).buffer(-0.25, 16).buffer(0.25, 16)
    ch = Polygon([(d2x(d), z) for d, z in ch.exterior.coords])
    icc.append(prism_y("i_centik", ch, y0i, y1i))
    icc.append(prism_y("i_on", sb2(xi - 1, -8.65, xi + 2.3, 8.65), y0i, y1i))     # ön dilin büküldüğü yer (dil ±8.25 + boşluk)
    if 8 in DUZ:   # sacın dudak yüzünde basılı yazı (IMG_6918): FI 77-103.5, ray ekseninde, ters yönde
        for tx, fnt, h_, z_, w_, xc_ in (("Minnes", "DejaVuSans-BoldOblique.ttf", 3.7, -2.5, 22.5, 91.8), ("®", "DejaVuSans.ttf", 2.3, -3.1, 2.3, 78.2), ("MADE IN TURKEY", "DejaVuSans.ttf", 2.5, 2.2, 26.5, 90.2)):
            cu = bpy.data.curves.new("yazi", "FONT"); cu.body = tx; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 1.0; cu.space_character = 1.15; cu.resolution_u = 3
            fp = os.path.join("/usr/share/fonts/truetype/dejavu", fnt)
            if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp)
            to = bpy.data.objects.new("yazi", cu); bpy.context.collection.objects.link(to); bpy.context.view_layer.update()
            sx, sy = w_/to.dimensions.x*MM, h_/to.dimensions.y*MM
            cu.extrude = 0.12
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(to.evaluated_get(dg))
            bb = [v.co.copy() for v in me.vertices]; cx = (min(q.x for q in bb) + max(q.x for q in bb))/2; cy = (min(q.y for q in bb) + max(q.y for q in bb))/2
            for v in me.vertices: v.co = Vector((FI(xc_)*MM - (v.co.x - cx)*sx, (11.5 + v.co.z)*MM, z_*MM - (v.co.y - cy)*sy))
            bpy.data.objects.remove(to, do_unlink=True)
            bm = __import__("bmesh").new(); bm.from_mesh(me); B_ = __import__("bmesh").ops
            B_.remove_doubles(bm, verts=bm.verts, dist=1e-7); B_.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
            yo = bpy.data.objects.new("yazi_k", me); bpy.context.collection.objects.link(yo); icc.append(yo)
    diff(ic, icc)
    if 9 in DUZ:   # arka uçta son ~11 mm'de yanlar içe daralır, uçta yanda 0.85 mm (IMG_6917, 29 px/mm)
        bm = __import__("bmesh").new(); bm.from_mesh(ic.data); B_ = __import__("bmesh").ops
        for k in range(1, 13):
            B_.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(RI(k*0.95)*MM, 0, 0), plane_no=(1, 0, 0))
        for v in bm.verts:
            t = max(0.0, min(1.0, 1 - (RI(0) - v.co.x/MM)/11.4)); f = t*t*(3 - 2*t); v.co.z *= 1 - 0.85/12.13*f
        bm.to_mesh(ic.data); bm.free()
    parts.append(finish(ic, M_RAY))
    # ön uç: web ortası 90° bükük durdurma dili, genişlik 16.5 (IMG_6918); yükseklik 6 tahmin
    ftab = sac([(xi + 2.35, 12.1), (xi + T_IC/2, 12.1), (xi + T_IC/2, 6.0)], T_IC, mirror=False, radii=[1.0 + T_IC/2])
    parts.append(finish(prism_z("Ray_IcKizak_OnDil", ftab, -8.25, 8.25), M_RAY))
    # büküm takviyesi: iç köşede basılı kabartma (görünen 4 x 5.7 mm, IMG_6918)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0*MM, location=((xi + T_IC)*MM, (12.1 - T_IC/2)*MM, 0))
    o = bpy.context.object; o.scale = (2.4, 2.4, 2.85); o.name = "Ray_IcKizak_OnDilKabartma"
    bpy.ops.object.transform_apply(scale=True); parts.append(finish(o, M_RAY))

    # ---------- siyah ayırma mandalı (IMG_6916 kumpaslı, IMG_6914 tam boy): web'in dudak tarafındaki yüzünde, perçinle döner
    # ölçüler fotoğraf düzleminde (r: kumpas mm, ön uca doğru artar; zc: yukarı +), sonra ray eksenine çevrilir
    from shapely.affinity import affine_transform
    R0 = 46.64; K = 1.011      # perçin merkezi (kumpas mm) ve ray düzlemi ölçek düzeltmesi (ray genişliği / uç-uç boyla doğrulandı)
    def m2r(shp):              # (r, zc) -> (x, z): x = perçin - K*(r - R0), z = -K*zc (IMG_6914 yönü: çatal üstte, kısa kol altta)
        return affine_transform(shp, [-K, 0, 0, -K, PERCIN_X + K*R0, 0])
    kol_ust = unary_union([Polygon([(R0, 3.8), (57.89, 3.8), (78.42, 6.75), (78.42, 9.25), (R0, 5.8)]), Point(78.42, 8.0).buffer(1.25, 32)])
    orta = sb2(R0, 1.5, 57.89, 3.8).difference(Point(57.89, 2.65).buffer(1.15, 32))
    kol_alt = unary_union([Polygon([(R0, -5.8), (70.42, -9.5), (70.42, -7.3), (94.4, -4.0), (98.4, -2.7), (100.84, -1.0),
                                    (100.84, 1.5), (R0, 1.5)]), Point(100.84, -0.8).buffer(2.3, 40)])
    govde = unary_union([scale(Point(R0, 0).buffer(1.0, 64), 6.75, 5.8), kol_ust, orta, kol_alt]).buffer(-0.2, 16).buffer(0.2, 16)
    man = m2r(govde).difference(Point(PERCIN_X, 0).buffer(2.5, 40))
    mo = plate_y("Ray_IcKizak_Mandal_SIYAH", man, 9.6, 11.5)       # kalınlık 1.9 tahmin
    izler = [m2r(Point(r, z).buffer(1.5, 24)) for r, z in ((53.2, 4.1), (53.4, -4.0), (71.6, 7.9), (91.0, -1.5))]   # kalıp itici izleri Ø3
    diff(mo, [prism_y(f"m_iz{k}", p, 9.45, 9.75) for k, p in enumerate(izler)])
    parts.append(finish(mo, M_SIYAH))
    gobek = Point(PERCIN_X, 0).buffer(4.3, 48).difference(Point(PERCIN_X, 0).buffer(2.5, 40))
    parts.append(finish(plate_y("Ray_IcKizak_MandalGobek_SIYAH", gobek, 9.2, 9.6), M_SIYAH))    # perçin çevresi halka (Ø8.6)
    # perçin (kuşgözü): üstte Ø6.5 flanş, Ø4.4 delik (içinden zemin görünür), arkada ezilmiş yaka (IMG_6915 arka yüz)
    flans = Point(PERCIN_X, 0).buffer(3.25, 48).difference(Point(PERCIN_X, 0).buffer(2.2, 40))
    parts.append(finish(plate_y("Ray_IcKizak_Percin_Flans", flans, 8.8, 9.2), M_CELIK))
    boru = Point(PERCIN_X, 0).buffer(2.5, 40).difference(Point(PERCIN_X, 0).buffer(2.2, 40))
    parts.append(finish(plate_y("Ray_IcKizak_Percin_Govde", boru, 8.8, 13.1), M_CELIK))
    yaka = Point(PERCIN_X, 0).buffer(3.3, 48).difference(Point(PERCIN_X, 0).buffer(2.2, 40))
    parts.append(finish(plate_y("Ray_IcKizak_Percin_Yaka", yaka, 12.7, 13.2), M_RAY))

    # ---------- bilye kafesleri (frenliyle aynı kesit) + bilyeler
    def kafes_kesit(yc, zc, r):
        ring = Point(yc, zc).buffer(r + 0.75, 32).difference(Point(yc, zc).buffer(r + 0.1, 32))
        return ring.difference(sb2(yc - r*0.55, zc - r - 2, yc + r*0.55, zc + r + 2))
    a0, a1 = max(xo, xm), min(xo + L_DIS, xm + L_ORTA)
    cl = min(CL_DIS, a1 - a0 - 4); cx0 = a0 + 2
    bx_dis = None
    if 4 in DUZ:   # sabit boy, dış ve orta kızağın yarı yolu kadar yürür: kapalı ön uçtan 106 (IMG_6920), tam açık ~6 (IMG_6921)
        cl = CL_DIS5; cx0 = xo + 106.0 + (xm - XM0)/2; bx_dis = [cx0 + b_ for b_ in BIL_DIS5]
        # şerit dış/orta örtüşmesini boydan boya doldurur
    ix0 = max(xm + 22.8, xi + 3)   # iç kafes önde siyah kapağın diline dayanır (IMG_6938)
    if 5 in DUZ: ix0 = xm + 15.3 + ((xi - xm) - (XI0 - T3F - XM0))/2   # yarı hızla yürür: tam açıkta orta kızağın ön ucunda (IMG_6913: 14), kapalıda ortada
    KP = 24.55; KWC = [ix0 + 13.57 + KP*k for k in range(8)]   # 8 pencere: ön uçtan 6.4 mm sonra başlar, aralık 24.55 (IMG_6938)
    for s in (-1, 1):
        parts.append(finish(sweep_x(f"Ray_KafesDis{s}", kafes_kesit(5.2, s*19.35, 1.95), cx0, cx0 + cl), M_SIYAH))
        for b in balls(f"Ray_BilyeDis{s}_", bx_dis or [cx0 + 4 + 6.4*i for i in range(int((cl - 8)/6.4) + 1)], 5.2, s*19.35, 3.9): parts.append(finish(b, M_CELIK))
        # iç kafes: ince sac şerit, her bilyenin üstünde pencere; bilyeler görünür (kullanıcı, IMG_6907)
        bx = [c + d for c in KWC for d in (-KP/4, KP/4)]   # her pencerenin iki yanında birer bilye, yanda 16 bilye (IMG_6938)
        # bilye kafesi: ince sac U, iç kızağın arkasından (orta kızağa bakan açık yüz) dolaşıp iki yanda bilyelerin altını sarar;
        # bilyeler ray ile sac arasında, üst yanları açık (kullanıcı, IMG_6909-6911)
        if s < 0:
            kc = sac([(6.9, -15.0), (3.62, -15.0), (3.62, 15.0), (6.9, 15.0)], 0.3, mirror=False, radii=[0.7, 0.7])   # bilyeler sacın altında (kullanıcı)
            kf = sweep_x("Ray_KafesIc", kc, ix0, ix0 + CL_ICF)
            diff(kf, [prism_z(f"kp{q}_{k}", Point(x, 4.8).buffer(1.0, 24), q*14.6, q*15.6) for q in (-1, 1) for k, x in enumerate(bx)]
                 + [prism_y(f"kb{q}_{k}", Point(x, q*14.0).buffer(1.1, 24), 3.2, 4.0) for q in (-1, 1) for k, x in enumerate(bx)]
                 # 8 dikdörtgen pencere 14.35 x 10.4, köşe R1.2 (IMG_6938)
                 + [prism_y(f"kw{k}", sb2(c - 7.18, -5.2, c + 7.18, 5.2).buffer(-1.2, 8).buffer(1.2, 8), 3.2, 4.0) for k, c in enumerate(KWC)]
                 # yan duvarlarda bilye çiftleri arasında kenardan inen yarık + Ø1.6 yuvarlak uç (IMG_6938 / 6943)
                 + [prism_z(f"ky{q}_{k}", unary_union([sb2(c + KP/2 - 0.3, 5.4, c + KP/2 + 0.3, 7.6), Point(c + KP/2, 5.4).buffer(0.8, 16)]), q*14.6, q*15.6)
                    for q in (-1, 1) for k, c in enumerate(KWC[:-1])])
            kf = finish(kf, mat("KafesSac", (0.60, 0.62, 0.65), 1.0, 0.45))   # mat galvaniz sac (fotoğrafta raydan mat)
            for f_ in kf.data.polygons: f_.use_smooth = False
            parts.append(kf)
        for b in balls(f"Ray_BilyeIc{s}_", bx, 4.8, s*14.0, 3.5): parts.append(finish(b, M_CELIK))
    return parts


def look(cam, loc, tgt, up):
    f = (Vector(tgt) - Vector(loc)).normalized(); r = f.cross(Vector(up)).normalized(); u = r.cross(f)
    cam.matrix_world = Matrix((r, u, -f)).transposed().to_4x4(); cam.location = loc


if __name__ == "__main__":
    env = os.environ.get
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    parts = build(float(env("PULL", "0")), float(env("XM")) if env("XM") else None)
    if env("ZY"):   # fotoğraftaki halı yerine düz gri zemin (Y'ye dik)
        bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.2, float(env("ZY")), 0), rotation=(math.pi/2, 0, 0))
        bpy.context.object.data.materials.append(mat("Zemin", (0.30, 0.30, 0.31), 0, 0.8))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    tex = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", env("HDR", "interior.exr")))
    w.node_tree.links.new(tex.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = float(env("HS", "0.9"))
    for nm, loc, en in (("A", (0.1, 0.5, 0.35), 60.0), ("B", (0.5, -0.35, -0.2), 30.0)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = 0.6
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0.22, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    v = lambda k, d: [float(t) for t in env(k, d).split(",")]
    look(cam, v("CAM", "0.22,0.55,0.10"), v("TGT", "0.22,0.005,0"), v("UP", "0,0,1"))
    cd.lens = float(env("LENS", "50")); cd.clip_start = 0.002
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(env("S", "32")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(env("RX", "1200")); sc.render.resolution_y = int(env("RY", "500"))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(env("EXP", "-0.8"))
    sc.render.film_transparent = env("TR", "0") == "1"
    if env("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=env("SAVE"))
    if env("GLB"):
        bpy.ops.export_scene.gltf(filepath=env("GLB"), export_format="GLB", use_selection=False); sys.exit(0)
    sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
