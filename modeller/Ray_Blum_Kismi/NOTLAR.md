# Parça 10 – Blum TANDEM 30 kg Kısmi Açılım Ray – Notlar

Durum: **v3, sadece SABİT parça (sac gövde)**, onay bekliyor (13 Ara 2026). Eski sürümler `Eski_Surumler/*_v1`, `*_v2`.

## v3'te değişenler (Seyrani: "sağdaki büyük 90 derece, sen U yapmışsın")
Kesit, ilk setteki uç kesit fotoğrafına göre yeniden çizildi (`Kontrol_Renderlari/K5_kesit_foto_model.jpg`):
- Karşı duvar tabana **keskin 90°**, üstünde **90° içe dönen düz dudak** (v2'deki yuvarlak U kaldırıldı). Duvar 15, dudak 7.7.
- Taban 44 → **35** (kesitte taban/flanş ≈ 0.80; alttan fotoğraftan çıkan 44 yanlıştı). Taban açıklıklarının Y değerleri ×35/44 ölçeklendi.
- Basamak tabanda değil **flanşta**: flanşın tabandan 11.6 mm'ye kadarki kısmı 1.3 mm dışa kaçık. Tabanda basamak yok.
- Flanş üst ucu: geri dönüşlü kıvrım değil, dışa doğru eğik kısa ağız.
Sıra (Seyrani): 1) sabit gövde → onay → 2) içindeki mekanizma (gri damper, siyah senkron kızağı, beyaz kilit) → onay → 3) açılan kızak.

## v2'de değişenler (bir kısmı v3'te düzeltildi) (Seyrani'nin 3 düzeltme fotoğrafı: iç detay x2 + alttan görünüş)
- Flanş delikleri havşa değil: **içe çekilmiş yakalı delik** (Ø7, yaka dış Ø9.2, 1.8 mm içe).
- Köşe takviyeleri: flanşla tabanı bağlayan **dolgun yuvarlak kaburga** (flanşa 10 mm çıkar, tabana 7.5 mm girer), dıştan oluklu.
- Taban 37 → **44**, flanş 42 → **43**.
- Flanş dibinde boyuna **basamak**: taban flanştan 8.5 mm'ye kadar 1.2 mm yüksek.
- Alçak duvarın üstü **yuvarlak**, dudak içe dönüp aşağı iner.
- Taban açıklıkları alttan fotoğrafa göre yeniden yerleştirildi; v1'deki yuvarlak küçük delik kaldırıldı (fotoğrafta yok).

## Dosyalar
| Dosya | İçerik |
|---|---|
| `blum_kismi_sabit.py` | Blender betiği (`../Ray_Frenli/parca8_ray.py` ve `plaka.py` yardımcılarını sadece okur) |
| `Parca10_Blum_Kismi_Sabit.blend` / `.glb` | Model |
| `Parca10_Blum_Kismi_Sabit_FINAL.jpg` | Kısa render (64 örnek) |
| `Kontrol_Renderlari/K3_alt_foto_model.jpg` | Alttan: fotoğraf (üst) – model (alt) |
| `Kontrol_Renderlari/K4_ic_detay_foto_model.jpg` | İç detay: fotoğraf (sol) – model (sağ) |
| `Kontrol_Renderlari/K5_kesit_foto_model.jpg` | Uç kesit: fotoğraf (sol) – model kesiti (sağ) |

Çalıştırma: `PYTHONPATH=/tmp/bpylib Blender -b --python-use-system-env -P blum_kismi_sabit.py -- cikti.png`
Ortam değişkenleri: `AYNA` (1 fotoğraftaki ray, 0 karşı eşi), `CAM/TGT/UP/LENS`, `S`, `RX/RY`, `EXP`, `ZEMIN=0`, `ZZ`, `WS`, `SAVE`, `GLB`.

## Eksen
X boy (0 = ön uç, +X arkaya), Y derinlik (0 = delikli flanşın dış yüzü / dolap duvarı), Z yükseklik (0 = taban altı).
Fotoğraftaki ray dıştan bakınca ön ucu sağda kalan eş: gövde −Y yönüne uzanır (AYNA=1).

## Ölçü kaynağı
Fotoğraflar IMG_6967–6978 + v2 düzeltme fotoğrafları. **Kumpas ekranları kapalı**, sayı okunmadı.
v1: kumpas cetveli ölçek (yan 4.63 px/mm, tepeden 3.39 ve 8.7 px/mm).
v2 alttan görünüş: X ray boyu 298'e oranlandı (ortalama 6.74 px/mm); Y her kesitte taban genişliğine oranlandı (perspektif düzeltmeli).

## TAHMİN olan ölçüler (hepsi; kumpas değeri gelince güncellenecek)
- Boy **298**, sac **1.2**
- Delikli flanş **43**, üst uçta dışa eğik ağız 1.6
- Taban **35**, karşı duvar **15**, düz dudak **7.7** (hepsi flanş 43'e oranla)
- Flanş basamağı: tabandan 11.6 mm'ye kadar 1.3 mm dışa
- Flanş delikleri Ø7, yaka Ø9.2 × 1.8; sıralar üst kenardan 9.5 ve 23 mm aşağıda
  - ön grup 4 sütun: ön uçtan 5.5 / 15.5 / 25.5 / 35.5
  - arka grup 3 sütun: 156 / 166 / 176
- Taban açıklıkları (ön uçtan X × flanştan Y):
  - Y değerleri v2 listesinin ×35/44 ölçeklenmişi (betikte `YK`)
  - küçük kare 26.3–30.4 X; dikdörtgen 34.6–47.0; senkron penceresi 77.8–210.4; ovaller @ 133.7 / 222.7 / 272.8
- Köşe dolguları X 11.5–18.5 ve 38.0–45.0; flanşa 10, tabana 7.5 mm (köşe kaynağı)

## Açık sorular / eksikler
- Flanş üst kenarına yakın ince nervür eklenmedi.
- Ön uçta taban köşesindeki pah/çentik ve arka uç detayları (kanca, tırnak) düz kesildi.
- Kumpas değerleri gelirse: flanş yüksekliği, taban genişliği, alçak duvar yüksekliği, sac kalınlığı.
- Mekanizma ve açılan kızak bu turda yok (Seyrani'nin sırası).

---
# MEKANİZMA v1 (13 Ara 2026, onay bekliyor)
Betik `blum_kismi_mekanizma.py`: sabit gövdeyi `blum_kismi_sabit.py`'den alır (o dosyaya dokunmaz), içine mekanizmayı ekler.
Çıktılar: `Parca10_Blum_Kismi_Mekanizma.blend` / `.glb` (gövde + mekanizma), `Kontrol_Renderlari/M1_ust_foto_model.jpg`.
Kaynak: mekanizma fotoğrafları IMG_6990–6999 + 20261213_210325. X değerleri tepeden fotoğrafta ray boyu 298'e oranlandı (3.056 px/mm).

## Parçalar (ön uçtan X, flanştan Y, taban altından Z) – hepsi TAHMİN
- **Gri damper** (yazı: 2635-5 AAN-11): ünite X 68–208.4, Y merkez 10, gövde Ø9 X 68–155, çelik mil Ø1.6,
  arkada koyu gri yarıklı klips başı X 191–208.4. Altında koyu gri tava (Y 4.7–15.3) tabandaki uzun pencereye oturur
  (alttan fotoğraftaki gri parça budur).
- **Siyah senkron kızağı**: X 110.7–281.9, çubuk Y 15.8–21.9, Z 4.5–10. Ön uçta içinde çelik makara olan çerçeve baş (X 110.7–128).
  Yan şeritte 3 çelik makara, tabandaki oval yarıkların üstünde (X 133.7 / 222.7 / 272.8, Y 24.2).
- **Beyaz makaralı kafes**: alçak duvarın DIŞINDA (duvar ile açılan kızak arası), X 6.3–102.9, Y W+0.2…W+4.2, Z 2.2–7.7;
  2+2 makara Ø5.2 (X 21.7 / 28.4 / 84.1 / 90.8), uç blokları ince kolla bağlı. Kapalı konumdaki yeri.

## Açık sorular
- Kızağın ve damperin yükseklikleri (Z) uç fotoğraflarından kabaca alındı.
- Beyaz kafesteki küçük tel kanca ve kızaktaki küçük tırnaklar modellenmedi.
- Açılan kızaktaki beyaz kilit ve tırnak, açılan parça turunda yapılacak.

## AÇILAN KIZAK v1 (14 Ara 2026) — blum_kismi_kizak.py
Kaynak: IMG_6981–6994. Sabit ve mekanizma betiklerine dokunulmadı; bu betik onları import eder.
Çıktı: Parca10_Blum_Kismi_Kizak.blend / .glb (sabit + mekanizma + kızak), Kontrol_Renderlari/K6, K7.
Hepsi TAHMİN:
- Kesit: kutu ~16 (Z) x 13.5 (Y), sac 1.0. Alçak duvarın DIŞINDA (Y 39.4–52.9), beyaz kafes duvar ile kızak arasında.
- Taban tarafındaki duvar çift kat (180° katlama), iç katın ucunda kanca; dış yüzde kısmi dudak (Z 16.5→9.4), arası açık yarık.
- Boy ~412 (arka uç–ön dil ucu). Fotoğraftaki gibi AÇIK konumda: arka uç gövde önünden 101 içeride, ön uç 311 dışarıda.
- Ön uçta 23 mm tek kat dil: Ø5.5 delik (uçtan 15.3), uçta 7 x 4.3 çentik.
- Beyaz kilit: ön uçtan 34.5–59.6 arası; çelik dil (1 mm, kaynaklı) gövdeye doğru 17 mm uzanır, ucu kıvrık; beyaz başlık 25 x 8 x 5, üstünde 2 koyu ek.
- Kızağı tutan 2 hafif çıkıntı: arka uçta ve profilin ön ucunda, duvara bakan yüzde, 16 uzun, 1.5 yüksek.
- Duvara bakan yüzde ön uçtan 135'te 3x3 kare delik.

## AÇILAN KIZAK v2 (14 Ara 2026) — Seyrani düzeltmesi: "kızak sabitin dışında kalmış, iç içe geçiyor"
Kaynak: IMG_7001 (geçiş kesiti), ölçek taban 35 mm. Kontrol: Kontrol_Renderlari/K8_gecis_kesiti_foto_model.jpg. v1 kesiti GEÇERSİZ (betik yedeği Eski_Surumler/blum_kismi_kizak_v1.py).
Hepsi TAHMİN:
- Kızak kutusu Y 23.5–42.2, Z 5.5–20.8 (dış). Alçak duvar kızağın tabana bakan yüzündeki yarıktan (Y 32.3–42.2) girer; duvarın içe dudağı kızağın içinde kalır.
- Gövde dışında kalan alt yüz çift kat (uçta 180° katlama), iç katın ucunda kanca.
- Beyaz kilit flanş ucuna bakan duvardan +Z yönünde ~11.6 mm uzanır (çelik dil Y 26.9–27.9, ucu kıvrık; beyaz başlık Y 24.6–30.3).
- Beyaz makaralı kafes alçak duvar ile kızağın alt yüzü arasında: mekanizmada kafes Z 2.2–7.7'den 7.2–12.7'ye alındı (mekanizma betiği güncellendi).
- Ön dil üst yüzün (flanşa bakan) devamı; Ø5.5 delik ve uç çentiği. Tutucu çıkıntılar iki uçta, kilit tarafı duvarda.

## AÇILAN KIZAK v3 (14 Ara 2026, son detay fotoğrafları IMG_7002–7012)
- İç kanca boydan boya DEĞİL: yalnız iki uçta, alt yüzden (Y≈42 duvarı) kesilip içe 90° bükülmüş dil; Z≈16.3, ucu Y≈37.2, ucu kilit tarafına ~1.6 kıvrık (tahmin). Kesildiği yerde dış yüzde dikdörtgen pencere: uçtan 1.5–6.5, Z 16.3–19.8 (tahmin). Arka uç ön uçla aynı kabul edildi (tahmin).
- Ön dil uç kenarında 2 küçük yarım yuvarlak çentik (Z 13.6 ve 17.2, r 0.9, tahmin); yuvarlak delik aynı.
- Boy kumpaslı kapalı fotoğrafla kontrol edildi: kapalıda kızak gövdenin önünden ~54, arkasından ~58 taşar, toplam ~410 (model 412, değişmedi).
- Uç kesit, kilit dili + Γ ucu ve beyaz başlık fotoğraflarla uyumlu, değişmedi.
- Kontrol: Kontrol_Renderlari/K9_kizak_v3_uc_detaylari.jpg. v2 betiği Eski_Surumler/blum_kismi_kizak_v2.py.

## AÇILAN KIZAK v4 (14 Ara 2026, IMG_7013/7014 + Seyrani anlatımı)
- Beyaz başlık bir mıknatıs. Kilit üstte (flanş ucuna doğru) değil, İÇTE: çelik dil kızağın flanşa bakan yüzünden (Y 23.5) flanşa doğru Y 5.5'e uzanır, ucu +Z kıvrık; beyaz başlık Y 6.5–14, Z 2.35–8.05, gri damper ekseni (Y10, Z5.2) hizasında (tahmin).
- Çalışma: kapanırken mıknatıs damper pistonunu içeri iter; açarken pistonu ~20 mm çeker (tahmin), piston orada kalır, ray serbest açılır.
- Kapalı konumda mıknatısın arka yüzü damper önüne (X 68) dayanır -> kızak yolu ~320 mm (tahmin; kumpaslı "kapalı" fotoğraftaki 255 ile çelişiyor, o fotoğraf tam kapalı olmayabilir).
- Mekanizma: damper mili öne uzatıldı (piston öne çıkınca boşluk kalmasın). Eski betikler Eski_Surumler/*_v3 (kızak), *_v2 (mekanizma).
- 14 Ara düzeltme (Seyrani): piston açıkta en fazla koyu gri yuvanın ön ucuna kadar çıkar (= modeldeki damper konumu, ön X≈68). Kapalıda mıknatıs pistonu ~22 mm içeri iter (tahmin), kızak yolu buna göre ~342 mm (tahmin). Görüntüleyici animasyonu buna göre.
