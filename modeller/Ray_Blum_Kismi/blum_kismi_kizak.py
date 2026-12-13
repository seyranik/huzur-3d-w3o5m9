# Parça 10 – Blum TANDEM kısmi açılım ray: HAREKETLİ (AÇILAN) KIZAK, v4 (v4: kilit/mıknatıs içe, damper hizasına)
# Sabit gövde (blum_kismi_sabit.py) ve mekanizma (blum_kismi_mekanizma.py) import edilir, dokunulmaz.
# Kaynak: Seyrani'nin 14 Ara 2026 fotoğrafları (IMG_6981–6994).
#   Uç kesit: IMG_6983 (kızağın serbest ucundan bakış), ölçek kesit genişliği = 16 mm (tahmin) -> 25.3 px/mm.
#   Boy ve konum: tepeden kumpaslı fotoğraf (IMG_6989), ölçek sabit gövde boyu 298 -> 3.27 px/mm.
#   Kızak fotoğraftaki gibi AÇIK konumda çizildi: arka ucu gövde önünden 101 mm içeride, ön ucu 311 mm dışarıda.
# v2 yerleşim (Seyrani düzeltmesi + IMG_7001 geçiş kesiti): kızak gövdeyle İÇ İÇE. Alçak duvar kızağın yarığından girer,
# içe dudağı kızağın içinde; beyaz kafes alçak duvar ile kızağın çift kat alt yüzü arasında kalır.
# Beyaz kilit kilit tarafı duvardan flanş ucuna doğru (+Z) uzanır. Tutucu çıkıntılar iki uçta, aynı duvarda.
# v3 (son detay fotoğrafları IMG_7002–7012): iç kanca boydan boya DEĞİL; yalnız iki uçta, alt yüzden (Y_ALT duvarı)
# dile kesilip içe 90° bükülmüş tutucu kanca + yanında dikdörtgen pencere. Ön dil ucunda 2 küçük yarım yuvarlak çentik.
# Kızak boyu kumpaslı kapalı fotoğrafla teyit edildi (~410, değişmedi).
# Eksen ve AYNA sabit gövdeyle aynı. HEPSİ TAHMİN (kumpas ekranı kapalı).
import bpy, math, os, sys
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blum_kismi_sabit as S
import blum_kismi_mekanizma as MK
from parca8_ray import sweep_x, sac, mat, finish
from plaka import diff
from shapely.geometry import box

KT = 1.0                         # kızak sac kalınlığı (tahmin)
X_R, X_F = 101.0, -311.0         # arka uç / ön dil ucu (açık konum, gövde önü X=0)
X_KUTU = -288.0                  # kutu profilin bittiği yer (ön dil buradan başlar)
# v2 kesit: Seyrani'nin "geçiş kesiti" fotoğrafı (IMG_7001), ölçek taban 35 mm = 615 px -> 17.6 px/mm.
# Kızak gövdenin İÇİNE geçer: alçak duvar kızağın açık yarığından girer, duvarın içe dudağı kızağın içinde kalır.
Y_UST, Y_ALT = 23.5, 42.2        # kızağın flanşa bakan üst yüzü / gövde dışında kalan çift kat alt yüzü (dış yüzler)
Z_SOL, Z_SAG = 20.8, 5.5         # kilit tarafı duvar (flanş ucuna bakar) / tabana bakan kısmi duvar (dış yüzler)
Y_YARIK = 32.3                   # kısmi duvar burada biter; Y_YARIK..Y_ALT arası açık, alçak duvar buradan girer

h = KT / 2
YT, ZL, ZR = Y_UST + h, Z_SOL - h, Z_SAG + h
YB_DIS, YB_IC = Y_ALT - h, Y_ALT - h - KT
# kesit orta çizgisi (Y,Z): kanca -> iç kat -> 180° katlama (uçta) -> dış kat -> kilit tarafı duvar -> üst yüz -> kısmi duvar
P = [(YB_IC, 15.6), (YB_IC, ZR - 0.6), (YB_DIS, ZR - 0.6), (YB_DIS, ZL), (YT, ZL), (YT, ZR), (Y_YARIK, ZR)]
R = [0.45, 0.45, 0.8, 0.8, 0.8]

DIL_DELIK = (-295.7, 17.0, 2.75)     # ön dildeki (üst yüzün devamı) yuvarlak delik (X, Z, r)
DIL_CENTIK = (X_F, X_F + 7.0, 10.0)  # dil ucundaki çentik: X aralığı, Z bu değerden tabana doğru
KARE_DELIK = (X_F + 135.0, 32.1, 3.0) # kilit tarafı duvarda küçük kare delik (X, Y, kenar)
UC_KANCA = dict(x=(1.5, 6.5), z=(16.3, 19.8), uc=37.2, kivrik=1.6)  # v3: uçtan mesafe, pencere Z, kanca ucu Y, uç kıvrımı (tahmin)
DIL_DIS = [(13.6, 0.9), (17.2, 0.9)]  # v3: ön dil uç kenarındaki (delikli geniş kısım) yarım yuvarlak çentikler (Z, r) (tahmin)
CIKINTI = 1.5                         # tutucu çıkıntıların yüksekliği
KILIT_X = (-274.6, -254.7)            # çelik dil
BEYAZ_X = (-276.8, -251.7)            # beyaz başlık
KILIT_Y_UC = 5.5                      # v4: çelik dil flanşa doğru buraya kadar uzanır (Y), ucu +Z'ye kıvrık (tahmin)
BEYAZ_Y = (6.5, 14.0)                 # v4: beyaz mıknatıs başlık Y aralığı, damper ekseni Y=10 hizasında (tahmin)
BEYAZ_H = 5.7                         # başlık kalınlığı (Z), damper ekseni Z etrafında


def bx(name, x0, x1, y0, y1, z0, z1, r=0.4):
    return MK.bx(name, x0, x1, y0, y1, z0, z1, r)


def build():
    M_RAY = mat("KizakGalvaniz", (0.78, 0.81, 0.86), 1.0, 0.22)
    beyaz = mat("PlastikBeyaz", (0.80, 0.82, 0.85), 0.0, 0.4)
    koyu = mat("PlastikKoyuGri", (0.06, 0.06, 0.065), 0.0, 0.7)
    celik = mat("Celik", (0.80, 0.81, 0.83), 1.0, 0.18)
    out = []
    k = sweep_x("Kizak_Profil", sac(P, KT, mirror=False, radii=R), X_KUTU, X_R)
    # ön dil: üst yüzün devamı, tek kat sac
    dil = bx("Kizak_OnDil", X_F, X_KUTU + 1.0, Y_UST, Y_UST + KT, Z_SAG, Z_SOL, 0.0)
    for i, (zc, rr) in enumerate(DIL_DIS):
        diff(dil, [MK.cyl(f"Dil_Dis{i}", "y", rr, Y_UST - 1, Y_UST + 2, X_F, zc, 24)])
    diff(dil, [bx("Dil_Centik", DIL_CENTIK[0] - 1, DIL_CENTIK[1], Y_UST - 1, Y_UST + 2, Z_SAG - 1, DIL_CENTIK[2], 0.0),
               MK.cyl("Dil_Delik", "y", DIL_DELIK[2], Y_UST - 1, Y_UST + 2, DIL_DELIK[0], DIL_DELIK[1], 32)])
    diff(k, [dil], union=True)
    x, y, a = KARE_DELIK
    diff(k, [bx("Kizak_Kare", x - a/2, x + a/2, y - a/2, y + a/2, Z_SOL - 2, Z_SOL + 1, 0.2)])
    # kızağı tutan iki hafif çıkıntı: kilit tarafı duvarda, iki uçta
    for nm, x0, ln in (("Arka", X_R - 16.0, 16.0), ("On", X_KUTU, 10.0)):
        diff(k, [bx(f"Cikinti_{nm}", x0, x0 + ln, Y_UST + 1.0, Y_UST + 4.0, Z_SOL - 0.6, Z_SOL + CIKINTI, 0.7)], union=True)
    # v3: iki uçta tutucu kanca: alt yüzden (Y_ALT) kesilen dil içe 90° bükülü, yerinde pencere kalır
    ux0, ux1 = UC_KANCA["x"]; uz0, uz1 = UC_KANCA["z"]
    for nm, xa, xb in (("On", X_KUTU + ux0, X_KUTU + ux1), ("Arka", X_R - ux1, X_R - ux0)):
        diff(k, [bx(f"Pencere_{nm}", xa, xb, YB_IC - 0.6, Y_ALT + 1.0, uz0 + 0.2, uz1, 0.3)])
        kc = bx(f"Kanca_{nm}", xa + 0.2, xb - 0.2, UC_KANCA["uc"], Y_ALT - 0.1, uz0 - KT / 2, uz0 + KT / 2, 0.35)
        kv = bx(f"Kanca_Kivrik_{nm}", xa + 0.2, xb - 0.2, UC_KANCA["uc"], UC_KANCA["uc"] + KT, uz0, uz0 + UC_KANCA["kivrik"], 0.35)
        diff(kc, [kv], union=True)
        diff(k, [kc], union=True)
    out.append(finish(k, M_RAY))
    # v4 kilit (Seyrani 14 Ara, IMG_7013/7014): beyaz başlık bir MIKNATIS; kızağın flanşa bakan yüzünden (Y_UST) flanşa doğru
    # uzanan çelik dilin ucunda, gri damper ekseni hizasında (Y≈10, Z≈5.2). Kapanırken damper pistonunu iter, açarken çeker.
    x0, x1 = KILIT_X
    zc = MK.D_Z
    d = bx("Kilit_Dil", x0, x1, KILIT_Y_UC, Y_UST + 0.3, zc - KT / 2, zc + KT / 2, 0.2)
    diff(d, [bx("Kilit_Agiz", x0, x1, KILIT_Y_UC, KILIT_Y_UC + KT, zc - KT / 2, zc + 3.8, 0.2),
             bx("Kilit_Kaynak", x0 + 1.0, x1 - 1.0, Y_UST - 1.3, Y_UST + 0.2, zc + KT / 2 - 0.2, zc + KT / 2 + 1.1, 0.6)], union=True)
    out.append(finish(d, celik))
    y0, y1 = BEYAZ_Y
    b = bx("Kilit_Beyaz", BEYAZ_X[0], BEYAZ_X[1], y0, y1, zc - BEYAZ_H / 2, zc + BEYAZ_H / 2, 0.8)
    cm = (BEYAZ_X[0] + BEYAZ_X[1]) / 2
    z0 = zc - BEYAZ_H / 2
    diff(b, [bx(f"Kilit_Yuva{i}", xc - 3.0, xc + 3.0, y0 + 1.5, y1 - 1.5, z0 - 1, z0 + 0.6, 0.2) for i, xc in enumerate((cm - 6.5, cm + 6.5))])
    out.append(finish(b, beyaz))
    for i, xc in enumerate((cm - 6.5, cm + 6.5)):
        out.append(finish(bx(f"Kilit_Ek{i}", xc - 2.8, xc + 2.8, y0 + 1.7, y1 - 1.7, z0 + 0.1, z0 + 0.7, 0.2), koyu))
    if S.AYNA:
        for o in out:
            o.data.transform(Matrix.Scale(-1, 4, (0, 1, 0))); o.data.flip_normals()
    return out


if __name__ == "__main__":
    src = open(os.path.join(HERE, "blum_kismi_sabit.py"), encoding="utf-8").read()
    main = src[src.index('if __name__ == "__main__":'):]
    yeni = 'KIZAK_BUILD()' if os.environ.get('KIZAK_TEK') == '1' else 'build() + MEK_BUILD() + KIZAK_BUILD()'
    main = main.replace('    parts = build()', '    parts = ' + yeni)
    g = {"__name__": "__main__", "__file__": os.path.join(HERE, "blum_kismi_sabit.py"), "MEK_BUILD": MK.build, "KIZAK_BUILD": build}
    exec(compile("from blum_kismi_sabit import *\nimport blum_kismi_sabit as _S\nAYNA=_S.AYNA\n" + main, "sahne", "exec"), g)
