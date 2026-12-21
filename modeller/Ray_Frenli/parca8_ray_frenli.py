# Parça 8 – Minnes 46SC x 450 FRENLİ teleskopik ray, v3 (22 Ara 2026; düzeltmeler tek tek onaylandı, dış kızak arka ucu v2 haliyle bırakıldı)
# TEMEL: ../Ray_Frensiz/parca9_ray_frensiz.py (v4, onaylı). Kesitler, sac kalınlıkları, büküm yarıçapları, delikler,
# siyah ön kapak, siyah ayırma mandalı, bilye kafesleri frensizden AYNEN alınır. Fotoğrafı gelen farklar (IMG_6949-6956):
#   1) dış kızak arka ucundaki mavi + yeşil fren (soft-close) ünitesi ve onun dış kızak delikleri (IMG_6951-6956)
#   2) uç kızakta mavi tırnak (yeşil taşıyıcının pimini yakalar), mandalın yeri, sade arka çentik (IMG_6949 / 6950)
# Orta kızak frenlide kısa (321 mm, IMG_6913 / IMG_6860). Ölçüler ve tahminler: NOTLAR.md.
# parca8_ray.py = yardımcı fonksiyon kütüphanesi + eski v1 çizimi (frensiz betik de onu kullanır, DEĞİŞTİRİLMEDİ).
# Eksen: X ray boyu (0 = ön uç, +X arkaya), Y derinlik (0 = dış kızak sırtı/dolap duvarı, +Y sepete), Z yükseklik.
# Çalıştırma: Blender -b -P parca8_ray_frenli.py -- cikti.png   (ortam: PULL, XM, CAM/TGT/UP/LENS, ORTHO, SAVE, GLB)
import bpy, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from parca8_ray import (sweep_x, sac, capsule_y, prism_y, sb2, cap_shp, plate_y, prism_z, u_slot, mat, finish, balls, spring,
                        P_DIS, P_ORTA, P_IC, R_DIS, R_ORTA, R_IC, T_DIS, T_ORTA, T_IC, L_DIS, L_IC)
from plaka import box, diff, MM
import bmesh
_finish = finish
def finish(o, m, ang=35):
    """v3: aynı noktadaki çift köşeler kaynatılır (v2'de plaka parçaların kenarları açıktı), sonra kütüphanedeki finish."""
    if o.type == "MESH":
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free()
    return _finish(o, m, ang)
from shapely.geometry import LineString, Polygon, Point, box as sb
from shapely.ops import unary_union
from shapely.affinity import scale, affine_transform

# ---- frensizle aynı sabitler
CL_DIS = 148.0        # v3: siyah dış kafes sabit boylu (IMG_6860 148.3, IMG_6913 147; v2: örtüşme boyunca 317)
CL_ICF = 150.0        # v3: frenlide iç kafes 6 pencereli, yanda 12 bilye (IMG_6860/6913; v2: frensizin 196/8 penceresi)
XI0 = 0.0
XM0 = 9.5            # v3: kapalıda orta kızak ön ucu (IMG_6860: hem arka uç, hem uç kızak deliklerinden görünen pencere kenarları; v2: 13.5)
# ---- frenliye özgü
L_ORTA_FR = 321.0     # frenli orta kızak: 321 (IMG_6913 frenli/frensiz yan yana tam açık, frensiz 424 ile oranlı; IMG_6860 kapalıda arka ucu yeşilin önünde)
T_ORTA_YOL = 166.5    # orta kızak en çok bu kadar çıkar (eski frenli çizim: 440 * 164/440)
T_IC_YOL = 440.0 - T_ORTA_YOL
# uç kızak (FI: ön uçtan) — IMG_6949 kumpaslı (7.3 px/mm ray düzleminde; ölçek frensiz orta grup deliklerinden), ±0.7 mm
FI_PERCIN = 318.1     # siyah mandal perçini: frensizdeki tekil Ø4.6 deliğin yerinde (frensizde 292.2'deydi)
FI_OVAL = 329.3       # mandal ile mavi tırnak arasında boyuna oval 9 x 4.5
FI_TIR_ON, FI_TIR_ARKA = 333.8, 363.2   # mavi tırnağın ön ve arka kenarı (boy 29.4, IMG_6949)
FI_TIR_PERCIN = 339.3
# fren ünitesi: u = mavi kapağın arka (dış) yüzünden öne doğru mm; kapak sacın ucundan 3 mm taşar
KAPAK_TASMA = 3.0
U_PIM = 161.0         # yeşil taşıyıcı pimi (kurulu konum, IMG_6951 / 6953)
Z_PIM_KURULU, Z_PIM_KANCA = -2.2, 2.6   # pim yeşildeki enine ovalde kayar: kuruluyken kanalda, yakalanınca kanca cebinde
T_CEP = 18.1          # tırnağın arka kenarından kanca cebinin ortası
U_GOV_ON = 86.3       # mavi gövdenin ön ucu (IMG_6951)


def build(pull=0.0, xm=None):
    M_RAY = mat("RayGalvaniz", (0.78, 0.81, 0.86), 1.0, 0.22)
    M_SIYAH = mat("PlastikSiyah", (0.02, 0.02, 0.02), 0.0, 0.45)
    M_CELIK = mat("Celik", (0.90, 0.90, 0.92), 1.0, 0.12)
    M_MAVI = mat("PlastikMavi", (0.006, 0.030, 0.55), 0.0, 0.32)
    M_YESIL = mat("PlastikYesil", (0.13, 0.50, 0.006), 0.0, 0.38)
    M_GRI = mat("DamperGri", (0.075, 0.078, 0.08), 0.0, 0.40)
    parts = []
    xo = 0.0
    xi = -pull + XI0
    if xm is None:
        # v3: açılışın başında yeşil taşıyıcı (~55 mm) öne gelirken önündeki orta kızağı iter; v2'de orta kızak durduğu için yeşil içinden geçiyordu
        d_ = max(0.0, (xi + FI_TIR_ARKA - T_CEP) - (L_DIS + KAPAK_TASMA - U_PIM))
        yesil_uc = L_DIS + KAPAK_TASMA - 172.35 + d_
        xm = min(XM0 - max(0.0, pull - T_IC_YOL), yesil_uc - 0.2 - L_ORTA_FR)
    F = lambda u: xo + u
    R = lambda u: xo + L_DIS - u               # dış kızak sacın arka ucundan
    RB = lambda u: xo + L_DIS + KAPAK_TASMA - u   # fren: mavi kapağın dış yüzünden

    # ================= DIŞ KIZAK — ön yarı frensizle aynı; arka yarı fren ünitesine göre (IMG_6955 / 6956 / 6951)
    dis = sweep_x("Ray_DisKizak", sac(P_DIS, T_DIS, radii=R_DIS), xo, xo + L_DIS)
    H = [cap_shp(F(u), 0, 6.2, 6.2) for u in (35.0, 99.0)]
    H += [cap_shp(F(u), 0, 4.4, 4.4) for u in (25.4, 89.4)]
    H += [cap_shp(F(67.0), 0, 6.2, 6.2)]
    H += [cap_shp(F(u), 0, 9.6, 4.5) for u in (50.8, 114.8)]
    H += [cap_shp(F(6.0), 0, 5.0, 5.0)]
    H.append(Point(F(162.3), 0.0).buffer(2.3, 32))
    # ---- arka yarı FRENLİ (eski frenli çizim = Minnes teknik çizimi; IMG_6956 ile ±2 mm tuttu): 3. U dil 213.5-248.5,
    # Ø6.2 @227, oval @239.7, Ø4.4 @251.3 / 267.5, mavi tıpalı kare pencere 276.5-282.2. Frensizdeki 3./4. U dil ve Ø4.4@428 yok.
    H += [cap_shp(F(227.0), 0, 6.2, 6.2), cap_shp(F(239.7), 0, 9.6, 4.5)]
    H += [cap_shp(F(u), 0, 4.4, 4.4) for u in (251.3, 267.5)]
    H.append(sb2(F(276.5), -2.85, F(282.2), 2.85).buffer(-0.5, 8).buffer(0.5, 8))
    # ---- arka uç (R: sacın arka ucundan; IMG_6956 dolap tarafı kumpaslı, 6.0 px/mm, üst üste kontrol K_DisKizak_Arka; ±0.7 mm)
    for sz in (-1, 1):
        H.append(cap_shp(R(8.5), sz*14.2, 8.3, 6.0, vertical=True))                                  # kapak ovalleri (dikey)
        H.append(sb2(R(20.1), sz*11.0 - 3.85, R(14.9), sz*11.0 + 3.85).buffer(-0.6, 8).buffer(0.6, 8))   # kapak tırnağı kare pencereleri
        H.append(Point(R(25.2), sz*13.3).buffer(2.25, 32))                                            # Ø4.5
    H.append(sb2(R(81.8), -6.7, R(75.0), 0.3).buffer(-0.6, 8).buffer(0.6, 8))   # orta kare pencere, eksenden 3.2 mm kaçık (içinden mavi gövde görünür)
    for zc in (-15.5, -7.5, 7.5, 15.5): H.append(sb2(R(3.0), zc - 2.0, R(-1), zc + 2.0))   # kapak tırnaklarının sac çentikleri
    HU = unary_union(H)
    cut = [prism_y("d_delikler", HU, -2, 3)]
    for xa, xb in ((13.4, 58.6), (78.0, 123.0), (213.5, 248.5)):       # ilk iki U dil frensizle aynı, 3. frenliye özgü (IMG_6956)
        cut.append(u_slot(f"du{xa}", F(xa), F(xb)))
    # arka uç U diller (dışa açık): içinde Ø3.6 delik; dil web'den hafif dışarı yaylı (IMG_6951 / 6956)
    from parca8_ray import u_tab
    DIL = []
    for sz in (-1, 1):
        cut.append(prism_y(f"d_ud{sz}", u_tab(R(49.7), R(36.5), sz, zi=5.9, zo=18.3, w=2.2), -2, 3))
        za, zb = sorted((sz*7.0, sz*18.6))
        dil = sb2(R(47.6), za, R(38.6), zb).difference(Point(R(42.25), sz*14.3).buffer(2.3, 32))
        cut.append(prism_y(f"dr{sz}", sb2(R(47.6), za, R(38.6), zb), -2, 3)); DIL.append(dil)
    diff(dis, cut); parts.append(finish(dis, M_RAY))
    for k, dil in enumerate(DIL):
        parts.append(finish(plate_y(f"Ray_DisKizak_ArkaDil{k}", dil, -0.55, -0.55 + T_DIS), M_RAY))
    for sz in (-1, 1):                       # ön uç baklava stop kabartmaları (frensizle aynı)
        dm = Polygon([(F(9.0) - 4.2, 5.2), (F(9.0), 3.4), (F(9.0) + 4.2, 5.2), (F(9.0), 7.0)])
        z0, z1 = (20.85, 21.70) if sz > 0 else (-21.70, -20.85)
        parts.append(finish(prism_z(f"Ray_DisKizak_Stop{sz}", dm, z0, z1), M_RAY))
    # kare pencereden görünen mavi tıpa (IMG_6956)
    parts.append(finish(plate_y("Ray_MaviTipa", sb2(F(276.9), -2.45, F(281.8), 2.45).buffer(-0.4, 8).buffer(0.4, 8), 0.15, 1.6), M_MAVI))

    # ================= ORTA KIZAK — frensizin orta kızağı, boyu 324 (frenli). Ön uçtan delikler frensizle aynı.
    LO = L_ORTA_FR
    orta = sweep_x("Ray_OrtaKizak", sac(P_ORTA, T_ORTA, radii=R_ORTA), xm, xm + LO)
    W_PEN = 10.5
    # v3: arka pencere YOK, basık yuva YOK. IMG_6913'te görünen "yuva delikleri" aslında pencereden görünen DIŞ kızak delikleri
    # (F 6 / 15 / 25.4 / 35 ile birebir). Pencerenin arka ucu ön uçtan 198 (6913 + 6860); ön ucu en az 154'e uzanıyor (TAHMİN).
    oc = [capsule_y("o_pen_on", xm + 43.9, 0, 38.3, W_PEN, y0=0, y1=5),
          capsule_y("o_pen_orta", xm + 176.0, 0, 44.0, W_PEN, y0=0, y1=5)]
    oc.append(prism_y("o_onpen", sb2(xm + 14.8, -5.5, xm + 22.0, 5.5).buffer(-0.8, 8).buffer(0.8, 8), 0, 5))
    oc += [prism_y(f"o_tk{s_}", sb2(xm + LO - 17.6, s_*6.6 - 1.4, xm + LO - 12.3, s_*6.6 + 1.4), 0, 5) for s_ in (-1, 1)]   # arka uçtan 12.3-17.6 (IMG_6913)
    # arka uçta gövde dudaklardan geride biter: ortada 4.3, yanlarda 2.4 mm (IMG_6913)
    XE = xm + LO
    oc.append(prism_y("o_arka", Polygon([(XE + 1, -15.0), (XE - 2.4, -15.0), (XE - 2.4, -10.0), (XE - 4.3, -8.4), (XE - 4.3, 8.4), (XE - 2.4, 10.0),
                                         (XE - 2.4, 15.0), (XE + 1, 15.0)]), 0, 4.6))
    diff(orta, oc); parts.append(finish(orta, M_RAY))
    parts.append(finish(plate_y("Ray_OrtaKizak_ArkaTampon", sb2(XE - 5.6, -4.5, XE - 1.2, 4.5).buffer(-0.5, 8).buffer(0.5, 8), 1.7, 3.7),
                        mat("TamponMavimsi", (0.35, 0.45, 0.75), 0.0, 0.25)))   # mavimsi saydam tampon (IMG_6913); kalınlık TAHMİN
    # siyah ön kapak (frensizle birebir)
    bos = unary_union([sac(P_IC, T_IC + 0.5, radii=R_IC), sac(P_DIS, T_DIS + 0.1, radii=R_DIS)])
    alin = unary_union([sac(P_ORTA, T_ORTA + 1.6, radii=R_ORTA), sb2(1.3, -16.0, 3.45, 16.0), sb2(3.0, -10.3, 6.4, 10.3)]).difference(bos)
    parts.append(finish(sweep_x("Ray_OrtaKizak_OnKapakAlin_SIYAH", alin, xm - 1.7, xm), M_SIYAH))
    yay = Point(xm - 1.7, 0).buffer(9.8, 64).difference(Point(xm - 1.7, 0).buffer(8.6, 64)).intersection(sb2(xm - 12, -12, xm - 1.6, 12))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakYay_SIYAH", yay, 1.6, 3.2), M_SIYAH))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakGovde_SIYAH", sb2(xm - 0.1, -10.3, xm + 11.0, 10.3), 3.45, 5.0), M_SIYAH))
    d_m = unary_union([Point(xm + 12.7, 0).buffer(6.5, 64).intersection(sb2(xm, -7, xm + 12.7, 7)), sb2(xm + 12.7, -6.5, xm + 15.0, 6.5),
                       sb2(xm + 11.0, -10.5, xm + 15.0, 10.5).buffer(-0.5, 8).buffer(0.5, 8)])
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakMandal_SIYAH", d_m, 3.45, 6.4), M_SIYAH))
    dil_k = sb2(xm + 14.9, -5.2, xm + 21.4, 5.2).buffer(-0.6, 8).buffer(0.6, 8).difference(sb2(xm + 17.2, -2.2, xm + 19.8, 2.2))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakDili_SIYAH", dil_k, 2.0, 5.4), M_SIYAH))
    parts.append(finish(plate_y("Ray_OrtaKizak_OnKapakDis_SIYAH", sb2(xm + 0.5, 5.0, xm + 2.3, 9.8), 5.0, 7.4), M_SIYAH))
    kulak = sac(P_ORTA, T_ORTA + 0.9, radii=R_ORTA).difference(sac(P_ORTA, T_ORTA + 0.05, radii=R_ORTA))
    kulak = kulak.intersection(unary_union([sb2(6.2, -18.5, 12.0, -12.4), sb2(6.2, 12.4, 12.0, 18.5)])).difference(bos)
    parts.append(finish(sweep_x("Ray_OrtaKizak_OnKapakKulak_SIYAH", kulak, xm - 1.7, xm + 2.4), M_SIYAH))

    # ================= UÇ KIZAK — frensiz; arka uç farklı (IMG_6949 / 6950)
    ic = sweep_x("Ray_IcKizak", sac(P_IC, T_IC, radii=R_IC), xi, xi + L_IC)
    FI = lambda u: xi + u
    RI = lambda u: xi + L_IC - u
    y0i, y1i = 9, 14
    DY = 4.6
    def grup(tag, u_boy, u_en, u_yuv):
        return [capsule_y(f"i_{tag}b", FI(u_boy), 0, 9.5, 4.5, y0=y0i, y1=y1i),
                capsule_y(f"i_{tag}e", FI(u_en), 0, 9.5, 4.5, vertical=True, y0=y0i, y1=y1i),
                capsule_y(f"i_{tag}y", FI(u_yuv), 0, DY, DY, y0=y0i, y1=y1i)]
    icc = grup("on", 32.7, 48.6, 64.5)
    icc += grup("orta", 192.1, 207.55, 223.5)      # IMG_6949'da da görünüyor (mandalın önünde)
    # frenlide arka grup (arka uçtan 30.8/46.5/62.2) YOK: o bölge düz sac (IMG_6949). Yerine mandal 318.1'de, oval 329.3, mavi tırnak
    PERCIN_X = FI(FI_PERCIN)
    icc.append(capsule_y("i_percin", PERCIN_X, 0, 5.0, 5.0, y0=y0i, y1=y1i))
    icc.append(capsule_y("i_oval", FI(FI_OVAL), 0, 9.0, 4.5, y0=y0i, y1=y1i))
    icc.append(capsule_y("i_tirpercin", FI(FI_TIR_PERCIN), -1.35, 4.0, 4.0, y0=y0i, y1=y1i))
    # v3: mavi tırnağın sacdan görünen iki penceresi (IMG_6860 / 6913; ±0.7 mm)
    PEN_B = Polygon([(3.9, -7.0), (17.0, -7.0), (17.0, 1.0), (8.0, 1.0), (3.9, -1.1)]).buffer(-1.2, 12).buffer(1.2, 12)
    PEN_K = LineString([(5.6, 5.95), (9.4, 5.95)]).buffer(1.6, 24)
    _t2x = lambda shp: affine_transform(shp, [-1, 0, 0, -1, FI(FI_TIR_ARKA), 0])
    icc += [prism_y("i_penb", _t2x(PEN_B), y0i, y1i), prism_y("i_penk", _t2x(PEN_K), y0i, y1i)]
    # arka uç çentiği: v3 yamuk: dipte 10.1, ağızda 12.7, derinlik 6.7 (IMG_6949 yakın, 7.3 px/mm; v2 düz dikdörtgendi)
    icc.append(prism_y("i_centik", Polygon([(RI(6.7), -5.05), (RI(0.0), -6.35), (RI(-1.0), -6.35), (RI(-1.0), 6.35), (RI(0.0), 6.35), (RI(6.7), 5.05)]).buffer(-0.6, 12).buffer(0.6, 12), y0i, y1i))
    icc.append(prism_y("i_on", sb2(xi - 1, -8.65, xi + 2.3, 8.65), y0i, y1i))
    diff(ic, icc); parts.append(finish(ic, M_RAY))
    ftab = sac([(xi + 2.35, 12.1), (xi + T_IC/2, 12.1), (xi + T_IC/2, 6.0)], T_IC, mirror=False, radii=[1.0 + T_IC/2])
    parts.append(finish(prism_z("Ray_IcKizak_OnDil", ftab, -8.25, 8.25), M_RAY))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0*MM, location=((xi + T_IC)*MM, (12.1 - T_IC/2)*MM, 0))
    o = bpy.context.object; o.scale = (2.4, 2.4, 2.85); o.name = "Ray_IcKizak_OnDilKabartma"
    bpy.ops.object.transform_apply(scale=True); parts.append(finish(o, M_RAY))
    # siyah ayırma mandalı: frensizle aynı parça, perçini 318.1'de (IMG_6949: kol uçları perçinden 56 / 33 mm önde, frensizle aynı)
    R0 = 46.64; K = 1.011
    def m2r(shp): return affine_transform(shp, [-K, 0, 0, -K, PERCIN_X + K*R0, 0])   # frensizle aynı yön (IMG_6949 ile üst üste tuttu)
    kol_ust = unary_union([Polygon([(R0, 3.8), (57.89, 3.8), (78.42, 6.75), (78.42, 9.25), (R0, 5.8)]), Point(78.42, 8.0).buffer(1.25, 32)])
    orta_ = sb2(R0, 1.5, 57.89, 3.8).difference(Point(57.89, 2.65).buffer(1.15, 32))
    kol_alt = unary_union([Polygon([(R0, -5.8), (70.42, -9.5), (70.42, -7.3), (94.4, -4.0), (98.4, -2.7), (100.84, -1.0),
                                    (100.84, 1.5), (R0, 1.5)]), Point(100.84, -0.8).buffer(2.3, 40)])
    govde = unary_union([scale(Point(R0, 0).buffer(1.0, 64), 6.75, 5.8), kol_ust, orta_, kol_alt]).buffer(-0.2, 16).buffer(0.2, 16)
    man = m2r(govde).difference(Point(PERCIN_X, 0).buffer(2.5, 40))
    mo = plate_y("Ray_IcKizak_Mandal_SIYAH", man, 9.6, 11.5)
    izler = [m2r(Point(r, z).buffer(1.5, 24)) for r, z in ((53.2, 4.1), (53.4, -4.0), (71.6, 7.9), (91.0, -1.5))]
    diff(mo, [prism_y(f"m_iz{k}", p, 9.45, 9.75) for k, p in enumerate(izler)])
    parts.append(finish(mo, M_SIYAH))
    gobek = Point(PERCIN_X, 0).buffer(4.3, 48).difference(Point(PERCIN_X, 0).buffer(2.5, 40))
    parts.append(finish(plate_y("Ray_IcKizak_MandalGobek_SIYAH", gobek, 9.2, 9.6), M_SIYAH))
    def kusgozu(tag, xc, zc, y_ust):
        flans = Point(xc, zc).buffer(3.25, 48).difference(Point(xc, zc).buffer(2.2, 40))
        parts.append(finish(plate_y(f"Ray_IcKizak_{tag}_Flans", flans, y_ust - 0.4, y_ust), M_CELIK))
        boru = Point(xc, zc).buffer(2.5, 40).difference(Point(xc, zc).buffer(2.2, 40))
        parts.append(finish(plate_y(f"Ray_IcKizak_{tag}_Govde", boru, y_ust - 0.4, 13.1), M_CELIK))
        yaka = Point(xc, zc).buffer(3.3, 48).difference(Point(xc, zc).buffer(2.2, 40))
        parts.append(finish(plate_y(f"Ray_IcKizak_{tag}_Yaka", yaka, 12.7, 13.2), M_RAY))
    # v3: frenlide mandal perçini kuşgözü değil, tırnaktaki gibi dolu ve kubbe başlı (IMG_6949 / 6950); arkası çukurlu yaka (IMG_6860 / 6913)
    def dolu_percin(tag, xc, zc, y_bas, r_bas):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r_bas*MM, location=(xc*MM, y_bas*MM, zc*MM))
        o = bpy.context.object; o.scale = (1, 0.42, 1); o.name = f"Ray_IcKizak_{tag}_Bas"
        bpy.ops.object.transform_apply(scale=True)
        diff(o, [box("pk", (xc - 5)*MM, (xc + 5)*MM, y_bas*MM, (y_bas + 3)*MM, (zc - 5)*MM, (zc + 5)*MM)])
        parts.append(finish(o, M_CELIK))
        parts.append(finish(plate_y(f"Ray_IcKizak_{tag}_Govde", Point(xc, zc).buffer(1.95, 32), y_bas, 12.75), M_CELIK))
        parts.append(finish(plate_y(f"Ray_IcKizak_{tag}_Yaka", Point(xc, zc).buffer(2.95, 40).difference(Point(xc, zc).buffer(1.45, 32)), 12.7, 13.3), M_RAY))
    dolu_percin("Percin", PERCIN_X, 0, 9.2, 3.4)

    # ---- MAVİ TIRNAK (IMG_6950 yakın, 10.4 px/mm; IMG_6949 kumpaslı konum). Web'in iç yüzünde, perçinle sabit.
    # Yerel koordinat: t = tırnağın arka kenarından öne mm, z (aşağı +, mandal ile aynı yön). Pim, arkadan açılan kanaldan girer,
    # öne doğru ilerleyip yukarı kıvrılan J kancaya oturur (kapanışta yeşil taşıyıcıyı yakalar, açılışta bırakır).
    XT = FI(FI_TIR_ARKA)
    def t2x(shp): return affine_transform(shp, [-1, 0, 0, -1, XT, 0])   # ölçüler fotoğrafta aşağı +; fiziksel Z = −(fotoğraf)
    ZT = 10.2
    gov = sb(0.0, -ZT, 29.4, ZT).buffer(-0.8, 8).buffer(0.8, 8)
    kanal = unary_union([
        Polygon([(-1.0, -5.25), (0.0, -5.25), (3.9, -0.9), (7.8, 0.7), (15.0, 1.35), (16.5, 0.7), (16.5, -3.0)] +
                [(18.15 + 1.65*math.cos(a), -3.0 - 1.65*math.sin(a)) for a in [math.pi - i*math.pi/12 for i in range(1, 12)]] +
                [(19.8, -3.0), (19.8, 0.5), (19.0, 2.6), (15.0, 3.6), (10.9, 4.36), (1.0, 4.36), (0.0, 4.6), (-1.0, 4.6)])])
    assert kanal.is_valid
    kanal = kanal.buffer(0.35, 8).buffer(-0.35, 8)
    tir = gov.difference(kanal)
    tir = tir.difference(Point(24.3, 1.35).buffer(2.2, 32))                # perçin deliği
    YT0, YT1 = 7.4, 11.5                                                     # kalınlık 4.1 (tahmin)
    tob = plate_y("Ray_IcKizak_FrenTirnagi_MAVI", t2x(tir), YT0, YT1)
    cep = t2x(sb(7.8, -2.85, 10.9, 0.7).buffer(0.5, 8))                     # dişteki kör cep (koyu, IMG_6950)
    kaz = t2x(Point(24.3, 1.35).buffer(3.6, 40))                             # perçin başı çukuru
    izl = [t2x(Point(t, z).buffer(1.4, 24)) for t, z in ((19.0, -7.4), (19.8, 8.0), (2.4, 7.6))]   # kalıp göz numaraları (yuvarlak izler)
    basamak = t2x(sb(-1.0, -11.0, 30.4, -6.8))                              # üst şeritte 1 mm basamak (IMG_6950'de enine çizgi)
    diff(tob, [prism_y("tc", cep, YT0 - 1, YT0 + 1.6), prism_y("tk", kaz, YT0 - 1, YT0 + 0.8), prism_y("tb", basamak, YT0 - 1, YT0 + 1.0)] +
         [prism_y(f"ti{k}", p, YT0 - 1, YT0 + 0.25) for k, p in enumerate(izl)])
    parts.append(finish(tob, M_MAVI, 60))
    # tırnak perçini: yuvarlak başlı dolu perçin (IMG_6950: Ø6.3 kubbe, ortasında nokta), arkada ezilmiş yaka
    dolu_percin("TirnakPercin", FI(FI_TIR_PERCIN), -1.35, YT0 + 0.8, 3.15)
    # v3: tırnağın sac pencerelerine oturan iki çıkıntısı (dıştan mavi görünür)
    buy = PEN_B.buffer(-0.25, 8); kuc = PEN_K.buffer(-0.25, 8)
    bo = plate_y("Ray_IcKizak_TirnakCikintiBuyuk_MAVI", t2x(buy), 11.4, 12.6)
    diff(bo, [prism_y("tcb", t2x(PEN_B.buffer(-1.5, 8)), 12.25, 13.5)]); parts.append(finish(bo, M_MAVI, 60))
    ko = plate_y("Ray_IcKizak_TirnakCikintiKucuk_MAVI", t2x(kuc), 11.4, 12.6)
    diff(ko, [prism_y("tck", t2x(LineString([(5.4, 5.95), (9.6, 5.95)]).buffer(0.4, 8)), 12.25, 13.5)]); parts.append(finish(ko, M_MAVI, 60))

    # ================= bilye kafesleri (frensizle aynı)
    def kafes_kesit(yc, zc, r):
        ring = Point(yc, zc).buffer(r + 0.75, 32).difference(Point(yc, zc).buffer(r + 0.1, 32))
        return ring.difference(sb2(yc - r*0.55, zc - r - 2, yc + r*0.55, zc + r + 2))
    # v3: kafesler sabit boylu ve taşıdıkları iki kızağın yarı hızıyla yürür (kapalı IMG_6860, açık IMG_6913 ile tuttu)
    cl = CL_DIS; cx0 = xo + 91.0 + (xm - XM0)/2
    ix0 = xm + 152.8 + ((xi - xm) - (XI0 - XM0))/2      # tam açıkta orta kızak ön ucundan 16 mm (IMG_6913: ilk bilye 19.8)
    KP = 24.55; KWC = [ix0 + 13.57 + KP*k for k in range(6)]
    for s in (-1, 1):
        parts.append(finish(sweep_x(f"Ray_KafesDis{s}", kafes_kesit(5.2, s*19.35, 1.95), cx0, cx0 + cl), M_SIYAH))
        for b in balls(f"Ray_BilyeDis{s}_", [cx0 + v_ for v_ in (10.4, 30.5, 74.5, 118.0, 137.9)], 5.2, s*19.35, 3.9): parts.append(finish(b, M_CELIK))
        bx = [c + d for c in KWC for d in (-KP/4, KP/4)]
        if s < 0:
            kc = sac([(6.9, -15.0), (3.62, -15.0), (3.62, 15.0), (6.9, 15.0)], 0.3, mirror=False, radii=[0.7, 0.7])
            kf = sweep_x("Ray_KafesIc", kc, ix0, ix0 + CL_ICF)
            diff(kf, [prism_z(f"kp{q}_{k}", Point(x, 4.8).buffer(1.0, 24), q*14.6, q*15.6) for q in (-1, 1) for k, x in enumerate(bx)]
                 + [prism_y(f"kb{q}_{k}", Point(x, q*14.0).buffer(1.1, 24), 3.2, 4.0) for q in (-1, 1) for k, x in enumerate(bx)]
                 + [prism_y(f"kw{k}", sb2(c - 7.18, -5.2, c + 7.18, 5.2).buffer(-1.2, 8).buffer(1.2, 8), 3.2, 4.0) for k, c in enumerate(KWC)]
                 + [prism_z(f"ky{q}_{k}", unary_union([sb2(c + KP/2 - 0.3, 5.4, c + KP/2 + 0.3, 7.6), Point(c + KP/2, 5.4).buffer(0.8, 16)]), q*14.6, q*15.6)
                    for q in (-1, 1) for k, c in enumerate(KWC[:-1])])
            kf = finish(kf, mat("KafesSac", (0.60, 0.62, 0.65), 1.0, 0.45))
            for f_ in kf.data.polygons: f_.use_smooth = False
            parts.append(kf)
        for b in balls(f"Ray_BilyeIc{s}_", bx, 4.8, s*14.0, 3.5): parts.append(finish(b, M_CELIK))

    # ================= FREN ÜNİTESİ (dış kızak arka ucu) — IMG_6951 üstten kumpaslı (6.9 px/mm), 6952-6954 yakın/açılı
    # SABİT: mavi kapak + damper gövdesi + mavi kılavuz dil (tek parça), gri damper silindiri, yay kancaları.
    # HAREKETLİ: yeşil taşıyıcı + pimi + piston mili ucu + yayların ön ucu. Kurulu (açık) konumda yeşil kılavuzun ön ucunda
    # bekler (IMG_6951); kapanırken uç kızaktaki mavi tırnak pimi yakalar ve yeşil, yaylar + damperle birlikte arkaya gider.
    x_pim0 = RB(U_PIM)
    xt_kanca = FI(FI_TIR_ARKA) - T_CEP          # tırnağın kanca cebi
    D = max(0.0, xt_kanca - x_pim0)   # kapalıda ~56 mm geri gider (fotoğrafta kılavuzun açık boyu 53 mm; 3 mm fark ölçü payı, NOTLAR)
    z_pim = Z_PIM_KANCA if D > 0 else Z_PIM_KURULU
    YW = T_DIS

    def ext_u(name, shp, y0, y1, du=0.0):
        """u-z düzlemindeki (u: kapaktan öne) şekli dünya X'ine çevirip Y'de y0..y1 kalınlık verir."""
        return plate_y(name, affine_transform(shp, [-1, 0, 0, 1, L_DIS + KAPAK_TASMA - du, 0]), y0, y1)
    def rr(u0, u1, z0, z1, r): return sb(u0 + r, z0 + r, u1 - r, z1 - r).buffer(r, 16)

    # ----- MAVİ KAPAK + DAMPER GÖVDESİ (sabit, tek parça) — üstten IMG_6951, kapak yakın IMG_6954
    kol = rr(-1.0, U_GOV_ON, -8.85, 8.85, 1.2)                                # damper gövdesi (kalın kol, en 17.7)
    kap = sb(0.0, -20.6, 24.0, 20.6)                                           # kapak (ray içini kapatır)
    gec = sb(20.0, -14.0, 33.0, 14.0).difference(unary_union([Point(33.0, sz*16.0).buffer(7.3, 48) for sz in (-1, 1)]))
    gov = unary_union([kol, kap, gec])
    # kapak pencereleri: altındaki dikey sac ovalleri görünür (IMG_6951 / 6954), çevresi mavi çerçeve
    # IMG_6954: kapak üstte kapalı değil, ince bir çerçeve: arka duvar (u 0-1.8), yan duvarlar, aradaki cepler açık (sac ovalleri görünür)
    pen = unary_union([rr(1.8, 17.6, -19.2, -9.6, 2.2), rr(1.8, 17.6, 9.6, 19.2, 2.2)])   # cep boyu yay kancası bloğuna kadar (u 19)
    gov = gov.difference(pen)
    gobj = ext_u("Ray_Fren_KapakGovde_MAVI", gov, YW, 8.8)
    kes = []
    for sz in (-1, 1):   # yay kancası kare delikleri (IMG_6951: u 20.3, z ±16.8; IMG_6954)
        kes.append(prism_y(f"kk{sz}", affine_transform(sb(19.0, sz*16.8 - 1.5, 21.6, sz*16.8 + 1.5), [-1, 0, 0, 1, L_DIS + KAPAK_TASMA, 0]), 3.0, 10))
    kes += [box("gsl", RB(U_GOV_ON - 1.6)*MM, RB(1.9)*MM, 3.5*MM, 10*MM, -0.75*MM, 4.85*MM),                 # damper kanalı (üstü açık)
            box("gst", RB(U_GOV_ON + 1)*MM, RB(26.0)*MM, 6.2*MM, 10*MM, -12*MM, -6.4*MM),           # kanal yanlarında alçak basamak
            box("gst2", RB(U_GOV_ON + 1)*MM, RB(26.0)*MM, 6.2*MM, 10*MM, 6.4*MM, 12*MM),
            box("gcen", RB(87.0)*MM, RB(85.6)*MM, 6.4*MM, 10*MM, 1.4*MM, 2.7*MM)]
    # v3: uç kızağın dudakları (z ±10.9-12.1) kapalıda buraya girer: gövde ile yan bloklar arasında alçak oluk (IMG_6951 / 6954)
    OLUK = [("olk%d" % sz, RB(36.0), RB(4.6), 3.4, 11.0, min(sz*10.3, sz*12.8), max(sz*10.3, sz*12.8)) for sz in (-1, 1)]
    OLUK += [("dud%d" % sz, RB(26.0), RB(3.0), 6.7, 11.0, min(sz*19.5, sz*23.0), max(sz*19.5, sz*23.0)) for sz in (-1, 1)]   # dış kızağın kıvrık dudağına pay
    kes += [box(n_, a_*MM, b_*MM, c_*MM, d_*MM, e_*MM, f_*MM) for n_, a_, b_, c_, d_, e_, f_ in OLUK]
    diff(gobj, kes); parts.append(finish(gobj, M_MAVI, 60))
    ust = kap.difference(unary_union([pen, sb(1.9, -0.75, 30.0, 4.85)]))   # kapak üstü raydan biraz yüksek (dudak hizası)
    ust = ust.difference(unary_union([sb(19.0, sz*16.8 - 1.5, 21.6, sz*16.8 + 1.5) for sz in (-1, 1)]))   # v3: yay kancası kare delikleri üst plakada da açık (v2'de kapanmıştı)
    ko_ = ext_u("Ray_Fren_KapakUst_MAVI", ust, 8.8, 9.6)
    diff(ko_, [box(n_, a_*MM, b_*MM, c_*MM, d_*MM, e_*MM, f_*MM) for n_, a_, b_, c_, d_, e_, f_ in OLUK]); parts.append(finish(ko_, M_MAVI, 60))
    # kapak ön çerçevesinde dudak altına giren alçak kulaklar (IMG_6954 köşeler)
    for sz in (-1, 1):
        parts.append(finish(ext_u(f"Ray_Fren_KapakKulak{sz}_MAVI", sb(0.0, min(sz*20.6, sz*22.4), 2.6, max(sz*20.6, sz*22.4)), YW, 9.6), M_MAVI, 60))
    # kapak alt tırnakları: sacın arka çentiklerinden (z ±7.5, ±15.5) geçer (v2 hali; Seyrani dış kızak arka ucunu eski haliyle istedi, 22 Ara 2026)
    for zc in (-15.5, -7.5, 7.5, 15.5):
        parts.append(finish(box(f"Ray_Fren_KapakTirnak{zc}", R(3.0)*MM, R(-3.0)*MM, 0.0, T_DIS*MM, (zc - 1.9)*MM, (zc + 1.9)*MM), M_MAVI))
    # sacın kare pencerelerinden dolap tarafına çıkan kapak tırnakları (IMG_6956: mavi kareler)
    for sz in (-1, 1):
        parts.append(finish(plate_y(f"Ray_Fren_KapakTipa{sz}", sb2(R(19.7), sz*11.0 - 3.45, R(15.3), sz*11.0 + 3.45).buffer(-0.5, 8).buffer(0.5, 8), 0.15, T_DIS), M_MAVI))
    # ----- KILAVUZ (gövdeyle tek parça, sabit): ortada boyuna pencere + içinde arkadan bağlı esnek dil (IMG_6951), ucu kare halka
    dl = sb(U_GOV_ON - 1.0, -7.2, 170.0, 7.2).difference(rr(168.4, 175.1, -3.35, 3.35, 0.5))
    dl = dl.difference(rr(102.5, 119.5, -4.4, -0.9, 0.3))
    dl = unary_union([dl, Polygon([(119.2, -2.4), (108.6, -2.4), (106.4, -1.5), (119.2, -1.5)])])   # esnek dil: ucu pahlı
    parts.append(finish(ext_u("Ray_Fren_Kilavuz_MAVI", dl, YW, 4.2), M_MAVI, 60))
    # v3: kılavuz ucu tam genişlikten pahla daralır (IMG_6951 / 6952 / 6953), penceresinde çelik durdurma dili
    hal_pen = rr(168.4, 175.1, -3.35, 3.35, 0.5)
    ucd = Polygon([(170.0, -7.2), (171.0, -7.2), (176.4, -4.9), (176.4, 4.9), (171.0, 7.2), (170.0, 7.2)]).difference(hal_pen)
    ucu = Polygon([(170.0, -7.2), (170.6, -7.2), (175.7, -4.3), (175.7, 4.3), (170.6, 7.2), (170.0, 7.2)]).difference(hal_pen)
    parts.append(finish(ext_u("Ray_Fren_KilavuzUc_MAVI", ucd, YW, 2.9), M_MAVI, 60))
    parts.append(finish(ext_u("Ray_Fren_KilavuzUcUst_MAVI", ucu, 2.9, 4.2), M_MAVI, 60))
    parts.append(finish(ext_u("Ray_Fren_KilavuzUcu_CELIK", rr(171.6, 174.9, -2.9, 2.9, 0.4), YW + 0.6, 2.8), M_CELIK, 60))

    # ----- YEŞİL TAŞIYICI (hareketli, du = −D) — IMG_6953 üstten (18.6 px/mm), IMG_6952 önden, IMG_6951 konum
    # u 141.5 (arka) .. 167.5 (ön gövde), öndeki pençeler 171.5'e kadar. Kılavuzun üstünden geçen orta plaka + iki yan yay tüpü.
    du = -D
    G0, G1 = 141.5, 167.5
    # v3: tek parça katlı kesit (IMG_6952 önden): ortada yüksek köprü, iki yanda ALÇAK OLUK (uç kızak dudakları buradan geçer), kenarlarda dik yay blokları
    yar = [(0, 6.8), (7.4, 6.8), (8.0, 6.5), (8.4, 6.0), (9.3, 3.7), (9.7, 3.5), (12.75, 3.5)]
    yar += [(12.75 + 2.6*(1 - math.cos(a)), 6.4 + 2.6*math.sin(a)) for a in [i*math.pi/24 for i in range(0, 13)]]
    yar += [(19.1, 9.0), (19.5, 8.6), (19.5, 2.2), (18.5, 1.25), (7.5, 1.25), (7.5, 4.4), (0, 4.4)]
    kesit = Polygon([(y, z) for z, y in yar]).union(Polygon([(y, -z) for z, y in yar])).buffer(0.001)
    tas = sweep_x("Ray_Fren_Tasiyici_YESIL", kesit, RB(G1 + du), RB(G0 + du))
    T2 = lambda shp: affine_transform(shp, [-1, 0, 0, 1, RB(du), 0])
    kt = [prism_y(f"tp{k}", T2(rr(G0 + a, G0 + b, min(s_*5.5, s_*8.2), max(s_*5.5, s_*8.2), 0.6)), 3.0, 8.0)
          for k, (a, b, s_) in enumerate([(3.6, 8.6, -1), (3.6, 8.6, 1), (14.4, 23.6, -1), (14.4, 23.6, 1)])]
    kt.append(prism_y("tpim", T2(LineString([(U_PIM, -2.7), (U_PIM, 2.7)]).buffer(1.6, 24)), 3.0, 8.0))      # pimin kaydığı oval 3.2 x 8.6
    for s_ in (-1, 1):
        kt.append(box(f"yd{s_}", RB(G1 - 2.0 + du)*MM, RB(G1 - 3.6 + du)*MM, 6.0*MM, 12*MM, (s_*17.3 - 1.4)*MM, (s_*17.3 + 1.4)*MM))   # yay ucu kare deliği
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=2.55*MM, depth=16*MM, location=(RB(G0 + 7.0 + du)*MM, 4.4*MM, s_*16.4*MM), rotation=(0, math.pi/2, 0))
        kt.append(bpy.context.object)                                                                          # yayın girdiği boşluk
    diff(tas, kt); parts.append(finish(tas, M_YESIL, 40))
    # öndeki iki kanca (köprünün ucunda) ve oluk uçlarındaki dışa dönük ayaklar (IMG_6951 / 6952 / 6953)
    dis_e = scale(Point(G1, 0).buffer(1.0, 48), 4.8, 7.3); ic_e = scale(Point(G1 + 2.2, 0).buffer(1.0, 48), 1.35, 3.5)
    kan = dis_e.difference(unary_union([ic_e, sb(G1 + 2.2, -1.5, G1 + 9, 1.5)])).intersection(sb(G1 - 0.05, -9, G1 + 9, 9))
    parts.append(finish(ext_u("Ray_Fren_TasiyiciKanca_YESIL", kan, 4.4, 6.8, du), M_YESIL, 60))
    for s_ in (-1, 1):
        ay = unary_union([Polygon([(G1 - 0.05, s_*9.6), (G1 - 0.05, s_*12.6), (G1 + 1.8, s_*12.9), (G1 + 1.8, s_*10.8)]),
                          Polygon([(G1 + 1.6, s_*10.9), (G1 + 1.6, s_*16.6), (G1 + 2.4, s_*17.4), (G1 + 4.0, s_*17.0), (G1 + 3.8, s_*11.6)])]).buffer(0.01)
        parts.append(finish(ext_u(f"Ray_Fren_TasiyiciAyak{s_}_YESIL", ay, YW + 0.05, 3.5, du), M_YESIL, 60))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.45*MM, depth=5.6*MM, location=(RB(U_PIM + du)*MM, 7.6*MM, z_pim*MM), rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.name = "Ray_Fren_TasiyiciPim_CELIK"; parts.append(finish(o, M_CELIK))   # pim plakadan ~3.6 mm çıkar (IMG_6952)
    # ----- gri damper (sabit, gövdenin üstü açık kanalında) + çelik piston mili (yeşile bağlı)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=2.55*MM, depth=81*MM, location=(RB(43.5)*MM, 5.6*MM, 2.05*MM), rotation=(0, math.pi/2, 0))
    o = bpy.context.object; o.name = "Ray_Fren_DamperSilindir_GRI"; parts.append(finish(o, M_GRI))
    u_g = G0 + 1.5 + du
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.05*MM, depth=(u_g - 70)*MM, location=(RB((u_g + 70)/2)*MM, 5.6*MM, 2.3*MM), rotation=(0, math.pi/2, 0))
    o = bpy.context.object; o.name = "Ray_Fren_PistonMili_CELIK"; parts.append(finish(o, M_CELIK))
    # ----- iki çekme yayı: kapaktaki kare kancadan (u 20.3) yeşil tüpün içine (IMG_6951)
    # v3: yay dış çapı 4.8, tel 0.4; kapak tarafında ince sıkı sarımlı kuyruk (u 21.5-31.5, Ø2.7). Sarım sayısı sabit: açıkta aralık 1.9, kapalıda ~1.0
    YB = G0 + 13.0; NS = (YB - 31.5)/1.9
    for z in (-16.4, 16.4):
        for ad, ua, ub, r_, pt in (("Yay", 31.5, YB + du, 2.2, (YB + du - 31.5)/NS), ("YayKuyruk", 20.5, 31.5, 1.15, 0.6)):
            sp = spring(f"Ray_Fren_{ad}{'Sol' if z < 0 else 'Sag'}_CELIK", RB(ua), RB(ub), z, 4.4, r=r_, wire=0.4, pitch=pt)
            sp.data.materials.append(M_CELIK); parts.append(sp)
    return parts


def look(cam, loc, tgt, up):
    f = (Vector(tgt) - Vector(loc)).normalized(); r = f.cross(Vector(up)).normalized(); u = r.cross(f)
    cam.matrix_world = Matrix((r, u, -f)).transposed().to_4x4(); cam.location = loc


if __name__ == "__main__":
    env = os.environ.get
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    parts = build(float(env("PULL", "0")), float(env("XM")) if env("XM") else None)
    if env("GIZLE"):   # virgülle ayrılmış ad parçaları: bu nesneler gizlenir (ör. OrtaKizak,IcKizak)
        keys = env("GIZLE").split(",")
        for o in list(bpy.data.objects):
            if any((o.name == k[1:]) if k.startswith("=") else (k in o.name) for k in keys): bpy.data.objects.remove(o)   # "=Ad" tam eşleşme
    if env("ZY"):
        bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.2, float(env("ZY")), 0), rotation=(math.pi/2, 0, 0))
        bpy.context.object.data.materials.append(mat("Zemin", (0.30, 0.30, 0.31), 0, 0.8))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    duz = env("ISIK") == "duz"   # düz, eşit ışık: HDR yok, metal parlaması kısık (inceleme görselleri)
    if duz:
        for m in bpy.data.materials:
            b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
            if b and b.inputs["Metallic"].default_value > 0.5:
                b.inputs["Metallic"].default_value = 0.6
                b.inputs["Roughness"].default_value = max(0.5, b.inputs["Roughness"].default_value)
    tex = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", env("HDR", "interior.exr")))
    if duz: w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.56, 0.58, 1)
    else: w.node_tree.links.new(tex.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = float(env("HS", "0.9"))
    for nm, loc, en in (("A", (0.1, 0.5, 0.35), 60.0), ("B", (0.5, -0.35, -0.2), 30.0)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en * (0.8 if duz else 1.0); ld.size = 1.5 if duz else 0.6
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0.22, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    v = lambda k, d: [float(t) for t in env(k, d).split(",")]
    look(cam, v("CAM", "0.22,0.55,0.10"), v("TGT", "0.22,0.005,0"), v("UP", "0,0,1"))
    cd.lens = float(env("LENS", "50")); cd.clip_start = 0.002
    if env("ORTHO"): cd.type = "ORTHO"; cd.ortho_scale = float(env("ORTHO"))
    sc.render.engine = env("ENG", "CYCLES"); sc.cycles.samples = int(env("S", "32")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(env("RX", "1200")); sc.render.resolution_y = int(env("RY", "500"))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(env("EXP", "-0.8"))
    sc.render.film_transparent = env("TR", "0") == "1"
    if env("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=env("SAVE"))
    if env("GLB"):
        bpy.ops.export_scene.gltf(filepath=env("GLB"), export_format="GLB", use_selection=False); sys.exit(0)
    sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
