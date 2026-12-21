# Parça 8 – Frenli ray – v3 (22 Ara 2026)

Durum: Düzeltmeler Seyrani tarafından tek tek karara bağlandı (22 Ara 2026). Dış kızağın arka ucu ONAYLANMADI, v2'deki haliyle duruyor.
Temel ölçüler ve kaynak fotoğraflar için `NOTLAR_v2.md` dosyasına bakın (düzeltilen maddelerde bu dosya geçerli). Ölçüler fotoğraftan, aksi yazılmadıkça ±1 mm.

## Düzeltilenler (v2 -> v3)
1. Uç kızak dış yüzü: mavi tırnağın görünen iki penceresi eksikti. Büyük FI 346.2-359.3 × 8.0 (arka alt köşe pahlı), küçük FI 352.2-359.2 × 3.2 (IMG_6860, 6913).
2. Mandal perçini: v2 ortası delik kuşgözü (frensizden kopya). Frenlide dolu, kubbe başlı; dıştan iki perçin de çukurlu yaka (IMG_6949, 6950, 6860).
3. Uç kızak arka çentiği: dikdörtgen değil yamuk, dipte 10.1, ağızda 12.7 (IMG_6949).
4. Orta kızak: arka pencere yok; iki küçük yarık arka uçtan 12.3-17.6, z ±6.6 (v2: 78.8-82.4, z ±4.3); arka uç ortada 4.3 mm geride; mavimsi tampon eklendi; "delikli basık yuva" yok, yerinde pencere var (arka ucu ön uçtan 198) (IMG_6913).
5. Orta kızak kapalı konumu 9.5 (v2 13.5); tam açıkta yol 166.5 (v2 164).
6. Siyah dış bilye kafesi sabit 148 mm, yanda 5 bilye (v2 317 mm, 6.4 aralıklı). İç kafes 150 mm, 6 pencere, yanda 12 bilye (v2 196 mm, 8 pencere, 16 bilye). İkisi de taşıdıkları kızakların yarı yolu kadar yürür.
7. Yeşil taşıyıcı: katlı kesit. Kenarlarda dik bloklar, arada alçak oluk, ortada köprü; öndeki kancalar ve ayaklar (IMG_6951-6953).
8. Kılavuz ucu tam genişlikten pahla daralır (v2: dar halka).
9. Yaylar Ø4.8, seyrek sarım, kapak tarafında ince sıkı kuyruk (v2 Ø3.6). Piston mili Ø2.1 (v2 1.5). Yeşilin pimi Ø2.9 (v2 2.1).
10. Mavi kapak: yay kancası delikleri açık (v2'de üst plaka kapatıyordu), uç kızak dudağı için oluk, tam en arka duvar.
11. Dış kızak arka ucu: **değişmedi** (Seyrani kararı). Çentikler 4 × 3, sac dil yok, U dil yarığı 2.2.
12. Hareket: v2'de açılışın ilk ~55 mm'sinde orta kızak duruyor, yeşil içinden geçiyordu. v3'te yeşil orta kızağı iter.
13. Plaka parçalarının açık (kaynaksız) kenarları kapatıldı.

## Çarpışma kontrolü (0 / 30 / 200 / 440 mm)
Uç kızak ve orta kızak ile yeşil: v2'de çakışıyordu, v3'te yok. Uç kızak ile mavi kapak: v2'de vardı, v3'te yok.

## Bilerek bırakılanlar / açık noktalar
- Orta kızak ve iç kafes, mavi kılavuzla hâlâ üst üste biniyor. Gerçekte orta gövdede yükseltilmiş kanal var; sac kıvrımları v4 kararıyla sabit olduğu için dokunulmadı.
- Tam açıkta iç kafesin önü siyah ön kapağın diliyle çakışıyor: kafes yeri fotoğrafa göre (IMG_6913), siyah kapak onaylı haliyle bırakıldı.
- Tam açıkta dış kafesin önü baklava stopun üstüne ~5 mm biniyor (ölçü payı).
- TAHMİN: orta pencerenin ön ucu (en az 154'e uzanıyor), yükseklikler (Y), tampon kalınlığı, yeşilin kesit yükseklikleri.
- **Frensiz v4 için gözlem (dokunulmadı):** oradaki "basık yuva + Ø6.5/Ø3.5 delik" de büyük olasılıkla pencere; delikler dış kızağın delikleri (IMG_6926, 6929, 6938).

Çalıştırma: `Blender -b -P parca8_ray_frenli.py -- cikti.png` (yanındaki parca8_ray.py ve plaka.py değişmedi).
