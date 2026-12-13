# Parça 10 – Blum TANDEM kısmi açılım ray: SABİT PARÇANIN İÇİNDEKİ MEKANİZMA, v1
# Sabit gövde blum_kismi_sabit.py'den alınır (dokunulmaz); bu betik içine mekanizmayı ekler:
#   1) gri damper (gövde + mil + koyu gri yuva + arka uçta klips başı)
#   2) siyah senkron kızağı (uzun çubuk, ön uçta makaralı klips başı, tabandaki ovallere oturan çelik makaralar)
#   3) beyaz makaralı kafes (alçak duvarın DIŞINDA, duvar ile açılan kızak arasında; 2+2 makara)
# Kaynak: Seyrani'nin 13 Ara 2026 mekanizma fotoğrafları (IMG_6990–6999 + 20261213_210325).
#   X: tepeden fotoğrafta ray boyu 298'e oranlandı (3.056 px/mm); damper ve kızak boyları buradan.
#   Beyaz kafes: alttan fotoğrafta dikdörtgen pencere (12.4 mm) ölçek alındı.
# Eksen ve AYNA sabit gövdeyle aynı. Hepsi TAHMİN (kumpas ekranı kapalı).
import bpy, math, os, sys
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blum_kismi_sabit as S
from parca8_ray import sweep_x, mat, finish
from plaka import diff, MM
from shapely.geometry import Polygon, box

T, W, H2 = S.T, S.W, S.H2

# ---------------- 1) DAMPER (ön uçtan X, flanştan Y, taban altından Z)
D_X0, D_X1 = 68.0, 208.4      # damper ünitesinin önü / arkası (klips başı dahil)
D_BODY = (68.0, 155.0)        # gri gövde (Ø9), ön uç kapaklı
D_Y, D_Z, D_R = 10.0, 5.2, 4.5
D_ROD_R = 0.8                 # çelik mil
D_CLIP = (191.0, 208.4)       # arka uçtaki koyu gri klips başı (yarıklı)
YUVA = (4.7, 15.3, 0.6, 7.2)  # koyu gri yuva (taban penceresine oturan tava): y0,y1,z0,z1

# ---------------- 2) SİYAH SENKRON KIZAĞI
K_X0, K_X1 = 110.7, 281.9
K_BAR = (15.8, 21.9, 4.5, 10.0)       # çubuk kesiti y0,y1,z0,z1
K_HEAD = (110.7, 128.0)               # ön uç makaralı klips başı
K_TAB = (21.9, 26.5, 3.6, 5.6)        # makara taşıyan yan şerit
K_MAKARA = [133.7, 222.7, 272.8]      # çelik makaralar: tabandaki oval yarıkların üstünde
K_MAKARA_Y, K_MAKARA_R = 24.2, 2.2

# ---------------- 3) BEYAZ MAKARALI KAFES (duvarın dışında)
B_X0, B_X1 = 6.3, 102.9
B_Y0, B_Y1 = W + 0.2, W + 4.2        # duvar dış yüzü ile açılan kızak arası
B_Z0, B_Z1 = 7.2, 12.7          # v2: kızağın yarığı ile dudak arasında (IMG_7001)
B_MAKARA = [21.7, 28.4, 84.1, 90.8]  # Ø5.2 makaralar (eksen Z)
B_ORTA = 3.0                          # uç blokları arasındaki ince bağlantı kolu yüksekliği


def rrect(y0, y1, z0, z1, r):
    r = min(r, (y1 - y0) / 2 - 1e-3, (z1 - z0) / 2 - 1e-3)
    return box(y0 + r, z0 + r, y1 - r, z1 - r).buffer(r, 8) if r > 0 else box(y0, z0, y1, z1)


def cyl(name, axis, r, a0, a1, c1, c2, seg=32):
    """axis='x': (c1,c2)=(y,z); 'y': (x,z); 'z': (x,y). Kapalı silindir."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r*MM, radius2=r*MM, depth=(a1 - a0)*MM)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    m = (a0 + a1) / 2
    if axis == "x":
        o.rotation_euler = (0, math.pi/2, 0); o.location = (m*MM, c1*MM, c2*MM)
    elif axis == "y":
        o.rotation_euler = (-math.pi/2, 0, 0); o.location = (c1*MM, m*MM, c2*MM)
    else:
        o.location = (c1*MM, c2*MM, m*MM)
    bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world.identity()
    return o


def bx(name, x0, x1, y0, y1, z0, z1, r=0.4):
    return sweep_x(name, rrect(y0, y1, z0, z1, r), x0, x1)


def damper(M):
    gri, koyu, celik = M["gri"], M["koyu"], M["celik"]
    out = []
    # koyu gri yuva: U tava (taban penceresinden alttan görünen parça), boydan boya
    y0, y1, z0, z1 = YUVA
    tava = sweep_x("D_Yuva", rrect(y0, y1, z0, z1, 0.8).difference(rrect(y0 + 1.0, y1 - 1.0, z0 + 1.0, z1 + 3, 0.5)), D_X0 + 1.0, D_CLIP[0])
    out.append(finish(tava, koyu))
    # gri gövde: silindir + ön uçta yuvarlak kapak (kademe)
    g = cyl("D_Govde", "x", D_R, D_BODY[0] + 2.0, D_BODY[1], D_Y, D_Z, 40)
    diff(g, [cyl("D_Kapak", "x", D_R - 0.7, D_BODY[0], D_BODY[0] + 2.2, D_Y, D_Z, 40)], union=True)
    diff(g, [cyl("D_KapakDelik", "x", 1.6, D_BODY[0] - 1, D_BODY[0] + 1.2, D_Y, D_Z, 24)])
    out.append(finish(g, gri))
    # gövde arkasındaki koyu boyun + çelik mil
    out.append(finish(cyl("D_Boyun", "x", D_R - 0.9, D_BODY[1], D_BODY[1] + 6.0, D_Y, D_Z, 32), koyu))
    out.append(finish(cyl("D_Mil", "x", D_ROD_R, D_BODY[1] - 30.0, D_CLIP[0] + 3.0, D_Y, D_Z, 16), celik))
    # arka klips başı: kutu, üstünde dikdörtgen yarık
    c = bx("D_Klips", D_CLIP[0], D_CLIP[1], y0 - 0.3, y1 + 0.3, 0.6, 10.5, 0.8)
    diff(c, [bx("D_KlipsYarik", D_CLIP[0] + 4.0, D_CLIP[1] - 3.0, D_Y - 2.6, D_Y + 2.6, 4.0, 12.0, 0.3)])
    out.append(finish(c, koyu))
    return out


def kizak(M):
    siyah, celik = M["siyah"], M["celik"]
    out = []
    y0, y1, z0, z1 = K_BAR
    bar = sweep_x("K_Cubuk", rrect(y0, y1, z0, z1, 1.2), K_HEAD[1] - 1.0, K_X1 - 1.5)
    diff(bar, [cyl("K_ArkaUc", "x", 2.6, K_X1 - 2.0, K_X1, (y0 + y1)/2, (z0 + z1)/2, 24)], union=True)
    ty0, ty1, tz0, tz1 = K_TAB
    diff(bar, [bx("K_Serit", K_HEAD[1], K_X1 - 6.0, y1 - 0.5, ty1, tz0, tz1, 0.5)], union=True)
    out.append(finish(bar, siyah))
    # ön uç klips başı: çerçeve kutu, içinde çelik makara (eksen Y)
    h = bx("K_Bas", K_HEAD[0], K_HEAD[1], 14.6, 27.0, 1.8, 11.0, 1.0)
    diff(h, [bx("K_BasBos", K_HEAD[0] + 2.0, K_HEAD[1] - 2.5, 16.6, 25.0, 0.0, 12.0, 0.5)])
    out.append(finish(h, siyah))
    out.append(finish(cyl("K_BasMakara", "y", 2.6, 16.8, 24.8, (K_HEAD[0] + K_HEAD[1]) / 2, 5.0, 32), celik))
    for i, x in enumerate(K_MAKARA):                     # tabandaki ovallerde yürüyen çelik makaralar
        out.append(finish(cyl(f"K_Makara{i}", "z", K_MAKARA_R, T + 0.2, tz0, x, K_MAKARA_Y, 28), celik))
        out.append(finish(cyl(f"K_Pim{i}", "z", 0.9, 0.2, tz1 + 0.4, x, K_MAKARA_Y, 16), celik))
    return out


def kafes(M):
    beyaz = M["beyaz"]
    out = []
    ym = (B_Y0 + B_Y1) / 2
    on = bx("B_OnBlok", B_X0, B_MAKARA[1] + 4.5, B_Y0, B_Y1, B_Z0, B_Z1, 0.8)
    arka = bx("B_ArkaBlok", B_MAKARA[2] - 4.5, B_X1, B_Y0, B_Y1, B_Z0, B_Z1, 0.8)
    kol = bx("B_Kol", B_MAKARA[1] + 3.0, B_MAKARA[2] - 3.0, B_Y0 + 0.6, B_Y1 - 0.6, B_Z1 - B_ORTA, B_Z1, 0.5)
    diff(on, [arka, kol], union=True)
    # makara yuvaları (oval cep) ve makaralar
    diff(on, [cyl(f"B_Cep{i}", "z", 3.0, B_Z0 - 1, B_Z1 + 1, x, ym, 28) for i, x in enumerate(B_MAKARA)])
    out.append(finish(on, beyaz))
    for i, x in enumerate(B_MAKARA):
        out.append(finish(cyl(f"B_Makara{i}", "z", 2.6, B_Z0 + 0.4, B_Z1 - 0.4, x, ym, 32), beyaz))
    return out


def build():
    M = {"gri": mat("DamperGri", (0.26, 0.26, 0.25), 0.0, 0.65),
         "koyu": mat("PlastikKoyuGri", (0.06, 0.06, 0.065), 0.0, 0.7),
         "siyah": mat("PlastikSiyah", (0.008, 0.008, 0.009), 0.0, 0.6),
         "celik": mat("Celik", (0.80, 0.81, 0.83), 1.0, 0.18),
         "beyaz": mat("PlastikBeyaz", (0.80, 0.82, 0.85), 0.0, 0.4)}
    parts = damper(M) + kizak(M) + kafes(M)
    if S.AYNA:
        for o in parts:
            o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
    return parts


if __name__ == "__main__":
    # sahneyi sabit gövdenin __main__ bloğuyla kur, sonra mekanizmayı ekle
    src = open(os.path.join(HERE, "blum_kismi_sabit.py"), encoding="utf-8").read()
    main = src[src.index('if __name__ == "__main__":'):]
    main = main.replace('    parts = build()', '    parts = build() + MEK_BUILD()')
    g = {"__name__": "__main__", "__file__": os.path.join(HERE, "blum_kismi_sabit.py"), "MEK_BUILD": build}
    exec(compile("from blum_kismi_sabit import *\nimport blum_kismi_sabit as _S\nAYNA=_S.AYNA\n" + main, "sahne", "exec"), g)
