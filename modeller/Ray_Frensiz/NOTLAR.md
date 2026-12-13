# Parça 9 – Minnes Teleskopik Ray (Frensiz) – Notlar

Durum: **v4, onaylandı** (Seyrani, 13 Ara 2026). GitHub'a gönderildi.

## Dosyalar
| Dosya | İçerik |
|---|---|
| `parca9_ray_frensiz.py` | Blender betiği (frenli betiğin kesit/yardımcı fonksiyonlarını içe aktarır) |
| `Parca9_Ray_Frensiz.blend` / `.glb` | Kapalı konumda model |
| `Parca9_Ray_Frensiz_FINAL.jpg` | Kısa render (32 örnek): kapalı + tam açık |
| `Kontrol_Renderlari/K1..K6_*.jpg` | Fotoğraf (üst/sol) – model (alt/sağ) aynı açıdan karşılaştırma |

Eski sürümler: `Eski_Surumler/*_v1` (ilk model), `*_v2` (iç kızak turu).

Çalıştırma (shapely gerekiyor, Blender'ın Python'una ayrı klasöre kurulur):
```
/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 -m pip install --target /tmp/bpylib shapely
PYTHONPATH=/tmp/bpylib /Applications/Blender.app/Contents/MacOS/Blender -b --python-use-system-env -P parca9_ray_frensiz.py -- cikti.png
```
Ortam değişkenleri: `PULL` (0 kapalı, 440 tam açık), `XM` (orta kızak konumu), `CAM/TGT/UP/LENS`, `ZY` (gri zemin), `SAVE`, `GLB`.
Betik `../Ray_Frenli/parca8_ray.py` ve `plaka.py`'yi **sadece okur**; frenli dosyalarına hiçbir şey yazılmadı.

## Frenliden birebir alınanlar (değiştirilmedi)
- Üç kızağın kesitleri, sac kalınlıkları (1.2 / 1.5 / 1.2), büküm yarıçapları (iç ~1 mm), kıvrık dudaklar.
- Boylar: dış 448, orta 424, iç 443.5.
- Dış kızak ön yarısı: Minnes çizimi delikleri (25.4, 35, 50.8, 62, 89.4, 99, 114.8, ön uç 6), ilk iki U dil (13.4–58.6, 78–123), ön uç baklava stoplar, dillerin 0.75 mm içe basıklığı.
- Bilye kafesi kesitleri, bilye çapları/aralıkları, iç kafes boyu 140, malzemeler/renkler.
- (İç kızak delikleri artık frenli çizimden değil, kumpaslı fotoğraflardan; aşağıya bkz.)

## Kaldırılanlar (fren mekanizması ve frenliye özgü olanlar)
- Mavi kapak + damper gövdesi, gri damper, piston mili, yaylar, yeşil taşıyıcı, mavi kızak dili, kapak tırnakları.
- Dış kızak arka ucundaki fren delikleri/kare pencereler, mavi tıpalar, arka kenar U dilleri, kapak çentikleri.
- Orta kızağın arka 150 mm açık web'i ve frenli delikleri; orta kızağın ön uç tırnakları (yerinde mandal penceresi var).
- İç kızaktaki mavi "D" kilit tırnağı, küçük mavi parça, perçinler ve onlara ait delikler (fotoğrafta yok).

## Fotoğraftan eklenen/değiştirilenler
Ölçek: IMG_6893 dış kızak 448 mm = 2450 px (5.47 px/mm); kontrol olarak ön delikler frenli çizimle ±1.5 mm tuttu.

## TAHMİN olan ölçüler (çizimde/fotoğraf notunda yok, fotoğraftan oranlandı)
Konumlar dış kızakta **ön uçtan (F)**, iç kızakta **arka uçtan (RI)**, orta kızakta **ön uçtan (u)**.

**Dış kızak — 13 Ara 2026 detay turu (IMG_6919 tek başına, kumpaslı; 448 mm = 2150 px, ±0.5 mm)**
Konumlar ön uçtan (F). Ön yarı çizimle ±0.7 mm tuttu, çizim değerleri korundu; farklı çıkanlar fotoğraftan:
- 1. dilin arkasındaki delik: çizimdeki Ø4.4 @ 62 fotoğrafta yok; yerine **Ø6.2 @ 67.0** var (değiştirildi)
- Tekil delik Ø4.6 @ 162.3 (eski Ø3.5 @ 163)
- 3. U dil: 243.6–280.0; delikleri Ø6.2 @ 257.3, oval 9.6×4.5 @ 270.0
- Diller arası 3'lü dizi: Ø4.8 @ 315.0, Ø5.3 @ 330.0, oval @ 345.8
- 4. U dil: 372.3–407.8; delikleri Ø6.2 @ 386.1, oval @ 398.8
- Arka delik Ø4.4 @ 428.0; arka uç çentiği derinlik 7.6, genişlik 22.5 (tampon dili çentiğin dibinden kalkar)
- U yarık ölçüleri (2.1 genişlik, eksenden ±8.75) fotoğrafla tuttu
- Hepsi ray ekseninde. Delik çapları fotoğraftan (kenar parlaması düşüldü, ±0.3)

**Gri tampon (IMG_6899/6900/6904)**
- Üstten "8": z boyunca iki lob, toplam 21 × 6.6 mm, yükseklik web üstünden ~6.8 mm (Y 1.25–8.0) — tahmin
- Renk açık gri (0.40) — fotoğraftan
- Ortasındaki yarıktan dil geçer; dilin yan taraftan çıkan kıvrık ucu (IMG_6900'deki "firkete") modellenmedi.

**Orta kızak — 13 Ara 2026 (IMG_6921 / 6925 / 6926 / 6929; ölçek dış kızak boyundan, ±1 mm)**
Konumlar ön uçtan (u). Boy 424 fotoğrafla tuttu (eski çelişki 3 kapandı).
- Ön pencere (DELİK, içinden halı görünüyor): u 24.7–63, en 10.5. Önceki sürümde burası basık yuva sanılmıştı; düzeltildi.
- Orta pencere: u 128.8–168.9, en 10.5 (önceki betikte eksikti, eklendi)
- Basık oval yuva (delik değil): u 211.5–235.5, en 10.5; içinde Ø3.5 @ 216.7 ve Ø6.5 @ 226.1
- İki küçük yarık u 341.6–345.2 (z ±4.3), arka pencere u 385.2–420.9 (arka uçtan 3.1), en 10.5
- Siyah ön kapak: web üstünde gövde u 0–16.4, pencereye giren dil u 16.4–22 (en 8.8), dudak uçlarını saran kulaklar. Gövde kalınlığı (~3 mm) ve kulak biçimi tahmin
- Uç kızak bilye kafesi (çelik sac): boy 196, 8 dikdörtgen pencere 14.8×10.4 aralık 24.9, bilye aralığı 12.6. Pencerelerdeki küçük dil/delik detayları modellenmedi.
- Kontrol: `K_DisKizak.jpg` (render ön ucu solda, fotoğraf sağda), `K_OrtaKizak.jpg`, `K_OrtaKizak_OnKapak.jpg`

**İç kızak (uç kızak) — 13 Ara 2026 detay turu, kumpaslı fotoğraflar IMG_6914..6918**
Ana ölçüler değişmedi (kesit, sac 1.2, boy 443.5). Konumlar **ön uçtan (FI)**; ön uç = bükük ön dilin dış yüzü. Ölçek: kumpas çizgileri (10.9 / 12.3 / 11.8 px/mm), ray düzlemi için %1.1 düzeltme; uçtan uca boy 443.5 ile IMG_6914'te doğrulandı. Hassasiyet ±0.5 mm.
- Ön grup: boyuna oval 9.5×4.5 @ 32.7, enine oval @ 48.6, yuvarlak @ 64.5
- Orta grup: boyuna oval @ 192.1, enine oval @ 207.55, yuvarlak @ 223.5
- Mandal perçini @ 292.2 (web deliği Ø5.0), tekil yuvarlak @ 318.1
- Arka grup (arka uçtan): boyuna oval 30.8, enine oval 46.5, yuvarlak 62.2 (FI 412.7 / 397.0 / 381.3)
- Bütün delikler ray ekseninde (z = 0). Oval boyutları çizimdeki 9.5×4.5 (fotoğraf 9.5×4.6 tuttu); yuvarlak delik Ø4.6 — fotoğraf (kenar payı düşüldü, ±0.15)
- Çizimdeki (frenli) iç kızak delik yerleri bu rayda geçerli değil; eski çelişki 1 böylece kapandı.
- Arka uç çentiği: ağız 11.4, yanlar içe daralır, dipte iki yuvarlak kulak (R1.05, merkezleri z ±3.45, derinlik 6.8), kulaklar arası düz dip 5.75 derinlikte; köşeler R0.3
- Ön dil: genişlik 16.5 (IMG_6918, ölçüldü); yükseklik ~6 mm ve 90° büküm — tahmin (yan fotoğraf yok). Büküm iç köşesinde takviye kabartması (görünen 4 × 5.7 mm)
- Siyah ayırma mandalı (IMG_6916 + 6914): perçin ray ortasında, arkası perçin merkezli R6.75 × 5.8 yay (arka uç FI 299.0). Uzun kol ucu (yuvarlak topuz R2.3 + alt çentik) FI 235.1; kısa kol ucu (R1.25) FI 258.8; diğer kenardaki tırnak ucu FI 268.3, dudağa kadar iner. Kollar arası yarık perçinden 10 mm önde başlar (R1.15 dip). Ø3 kalıp itici izleri 4 adet. Kalınlık 1.9 ve perçin çevresi Ø8.6 halka — tahmin
- Mandalın yönü IMG_6914'teki gibi (dudak tarafından bakınca ön uç solda, tırnak üstte). Karşı taraftaki ray bunun 180° çevrilmişidir.
- Perçin: kuşgözü, üstte Ø6.5 flanş, Ø4.4 delik, arka yüzde ezilmiş yaka Ø6.6 (IMG_6915)
- Sepet bağlantı vidası (M4): montaj şemasına göre boyuna ovallerden geçer. Vida Ø4, oval 4.5 genişlikte, ortalanmış (z = 0).
- Kontrol: `K_IcKizak_dudak.jpg`, `K_IcKizak_mandal.jpg`, `K_IcKizak_arka.jpg` (fotoğraf üstte, model altta)

**Konumlar / kafesler**
- Kapalıyken orta kızak arka ucu dış uçtan 10.5 mm, iç kızak arka ucu 7.9 mm içeride (IMG_6904) → iç kızak ön ucu 3.4 mm önde — tahmin
- Siyah dış kafes şeridi: dış/orta kızak örtüşmesini boydan boya doldurur (en çok 430 mm) — tahmin; gerçek kafes sabit boyludur, açık konumda boyu kısaltılıyor (sadece görsel amaçlı).
- İç kafes ön uca 3 mm yakın başlar (frenlide 25 mm; IMG_6901'de siyah uçlar ön uçta görünüyor) — tahmin


## v4 – 13 Ara 2026: orta kızak siyah ön kapağı + bilye grupları (IMG_6930-6947)
Eski sürüm: `Eski_Surumler/*_v3`. Ana ölçüler değişmedi. Konumlar orta kızak ön ucundan (u).

**Siyah ön kapak** (IMG_6930-6937; IMG_6936 kumpaslı, 6.9 px/mm, ±0.5 mm)
- Alın: profil boyu, u -1.7..0 (kalınlık 1.7). Dudakları saran kulaklar u -1.7..2.4
- Önde yarım daire yay: R 9.8 dış / 8.6 iç, ucu raydan 3.6 mm önde; kalınlık (y 1.6-3.2) tahmin
- İç yüzde "4" yazılı D mandal: yuvarlak ucu u 6.2 (R 6.5), enine kol u 11-15 (fotoğrafta ±11.4, iç kızak flanşına çarpmasın diye ±10.5 çizildi — tahmin), dil u 14.9-21.4, en 10.4, içinde 2.6 × 4.4 kare delik
- Ray penceresi o_onpen: u 14.8-22.0, en 11 (eskisi u 1.5-22, en 18)
- Alın kesitinde kulak olukları denendi (K_OrtaKizak_OnKapak_Kesit.jpg); Seyrani'nin isteğiyle siyah kapak önceki haline (profil kalınlaştırılmış alın + dudak kulakları) döndürüldü, 13 Ara 2026.
- Gövde kalınlığı (y 3.45-5.0 / 6.4), küçük diş (u 0.5-2.3) tahmin. "4" yazısı çizilmedi.

**Uç kızağı taşıyan bilye kafesi (orta kızak içinde, saç)** (IMG_6938 kumpaslı, 6.27 px/mm; 6939-6947 açılı)
- Boy 196 (önceki ölçüm teyit). Kafes önde siyah kapağın diline dayanır (u 22.8)
- 8 pencere 14.35 × 10.4, köşe R1.2; ilki kafes ön ucundan 6.4 mm sonra başlar, aralık 24.55 (eskisi 24.9, ortalı)
- Her pencerenin iki yanında birer bilye (pencere merkezi ± 6.14): her yanda 16 bilye
- Bilye çiftleri arasında yan duvarda kenardan inen yarık + Ø1.6 yuvarlak uç (7 adet/yan) — genişlik tahmin
- Fotoğraftaki D biçimli pencereler kafesin değil, arkadaki orta kızak ovallerinin uçlarıdır.

**Dış kızaktaki bilye grubu (orta kızağı taşır):** siyah plastik kafes, bilyeler içinde; mevcut model (Ray_KafesDis, bilye aralığı 6.4) korundu, kafes boyu hâlâ tahmin.

- Düzeltme: v3 betiğinde uç kızak bloğu (delikler, ön dil, siyah ayırma mandalı, perçin) yanlışlıkla düşmüştü; v4'te v2'deki haliyle geri eklendi. `Eski_Surumler/*_v3` dosyalarında uç kızak yoktur.
- Kontrol: `K_OrtaKizak_IcKafes.jpg`, `K_OrtaKizak_OnKapak.jpg` (fotoğraf üstte, model altta)

## Seyrani'nin bakması gerekenler (çelişkiler)
1. ~~İç kızak ön grubu~~ — kapandı (13 Ara 2026, yukarıdaki ölçüler).
2. **Orta kızak kapalı konumu:** IMG_6904'e göre arka ucu dış uçtan ~10.5 mm içeride (ön ucu ~13.5 mm geride). IMG_6901'de ön uçla aynı hizada gibi duruyor. 6904 alındı.
3. ~~Orta kızak boyu~~ — kapandı (424 tuttu, 13 Ara 2026). Eski not: frenlideki 424 korundu (frenlide fren için kısaltılmıştı); IMG_6892'de görünen boy ~418 mm.
4. Kontrol render'ları ortografiğe yakın, fotoğraflar perspektif; K3/K5 açıları yaklaşık.
