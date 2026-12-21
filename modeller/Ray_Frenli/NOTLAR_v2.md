# Parça 8 – Minnes Teleskopik Ray (Frenli) – Notlar

Durum: **v2, onaylandı** (Seyrani, 13 Ara 2026). GitHub'a gönderildi.

## Yaklaşım
Asıl referans **frensiz ray v4** (`../Ray_Frensiz/parca9_ray_frensiz.py`, onaylı). Frenli betik onun kızaklarını, deliklerini,
siyah ön kapağını, siyah mandalını ve bilye kafeslerini birebir alır; üstüne fren mekanizması eklenir.
Kural (Seyrani): fotoğrafı gelmeyen her yer frensizle aynı. Fotoğrafı gelen farklar: fren ünitesi ve uç kızaktaki tırnak.

## Dosyalar
| Dosya | İçerik |
|---|---|
| `parca8_ray_frenli.py` | **Güncel frenli betik (v2)** |
| `Parca8_Ray_Frenli.blend` / `.glb` | Kapalı konumda model |
| `Parca8_Ray_Frenli_FINAL.jpg` | Kapalı, tam açık, fren yakın, tırnağın pimi yakalaması |
| `Kontrol_Renderlari/K_*.jpg` | Fotoğraf – model karşılaştırmaları (üst üste ya da yan yana) |
| `Fotograflar/IMG_6949-6956.jpg` | Bu turun fotoğrafları |
| `parca8_ray.py` | Yardımcı fonksiyon kütüphanesi + eski v1 çizimi. Frensiz betik bunu içe aktarır, **değiştirilmedi**. Güncel model için çalıştırmayın. |
| `Eski_Surumler/*_v1` | Bu turdan önceki frenli (betik, .blend, .glb, fren_poly.json) |

Çalıştırma: `Blender -b -P parca8_ray_frenli.py -- cikti.png` (shapely gerekli, frensizdeki gibi).
Ortam değişkenleri: `PULL` (0 kapalı, 440 tam açık), `CAM/TGT/UP/LENS`, `ORTHO`, `GIZLE` (virgüllü ad parçaları, `=Ad` tam ad), `SAVE`, `GLB`.

## Frensizden birebir alınanlar
Kesitler, sac kalınlıkları, büküm yarıçapları, dış kızağın ön yarısı (ilk iki U dil, Minnes delikleri, Ø6.2 @67, Ø4.6 @162.3, baklava stoplar),
orta kızağın ön uçtan delikleri ve siyah ön kapağı, uç kızağın ön/orta delik grupları, ön dili, siyah mandal (şekli aynı), bilye kafesleri.

## Frenliye özgü olanlar
**Dış kızak arka yarısı** (Minnes çizimi, eski frenli çizimden; IMG_6956 ile ±2 mm tuttu): 3. U dil F 213.5–248.5, Ø6.2 @227, oval @239.7,
Ø4.4 @251.3 / 267.5, mavi tıpalı kare pencere 276.5–282.2. Frensizdeki 3./4. U dil, Ø4.4 @428, arka tampon dili ve gri tampon yok.

**Dış kızak arka ucu** (IMG_6956 dolap tarafı kumpaslı, 6.0 px/mm, üst üste kontrol `K_DisKizak_Arka.jpg`; R = sacın arka ucundan, ±0.7 mm):
dikey kapak ovalleri 6.0 × 8.3 @R 8.5 (z ±14.2), mavi kapak tırnaklı kare pencereler 5.2 × 7.7 @R 14.9–20.1 (z ±11.0), Ø4.5 @R 25.2 (z ±13.3),
dışa açık U diller R 36.5–49.7 (içinde Ø4.6 @R 42.25), eksenden 3.2 mm kaçık kare pencere R 75.0–81.8, sac ucunda kapak tırnağı çentikleri.

**Orta kızak**: boy 321 (IMG_6913: frenli/frensiz yan yana tam açık, frensiz 424 ile oranlandı, 4.27 px/mm; IMG_6860 (kumpaslı, kapalı) arka ucu kapak yüzünden ~117–121 mm, yeşilin hemen önünde), ön uçtan delikler ve siyah kapak frensizle aynı.
Arka pencere ve iki küçük yarık frensizdeki gibi arka uca göre konumlandı — **tahmin**.

**Uç kızak arka ucu** (IMG_6949 kumpaslı, ray düzleminde 7.3 px/mm; IMG_6950 yakın; üst üste kontrol `K_UcKizak_Tirnak_Mandal.jpg`). FI = ön uçtan:
- Frensizdeki arka delik grubu (arka uçtan 30.8 / 46.5 / 62.2) frenlide YOK, o bölge düz sac.
- Siyah mandal frensizdekiyle aynı parça, perçini **FI 318.1**'de (frensizde 292.2; frensizdeki tekil Ø4.6 deliğin yeri). 292.2'de delik yok.
- Mandal ile mavi tırnak arasında boyuna oval 9 × 4.5 @FI 329.3.
- Arka çentik: düz dikdörtgen, en 10.0, derinlik 6.7, iç köşeler R1 (frensizdeki kulaklı çentik değil).
- **Mavi fren tırnağı**: FI 333.8–363.2 (boy 29.4), en 20.4 (web iç genişliği), yuvarlak başlı perçin Ø6.3 @FI 339.3.
  Arka kenardan açılan kanal; girişte üstte rampa, kanal öne doğru ilerleyip **J kancaya** kıvrılır (cep t 16.5–19.8, üstü yarım daire).
  Dişte kör cep, üst şeritte 1 mm basamak, 3 kalıp izi. Kalınlık 4.1 (Y 7.4–11.5) **tahmin** (yan fotoğraf yok).

**Fren ünitesi** (IMG_6951 üstten kumpaslı 6.9 px/mm, üst üste kontrol `K_Fren_Ustten.jpg`; IMG_6952-6954 yakın). u = mavi kapağın dış yüzünden öne:
- SABİT tek parça mavi: kapak (u 0–24, ince çerçeve; iki açık cep, içinde sacın dikey ovalleri görünür; yay kancası kare delikleri u 20.3, z ±16.8),
  damper gövdesi (u −1…88, en 17.7, üstü açık kanalda gri damper Ø5.1 × 81), kılavuz (u 87–171, en 14.4; ortada boyuna pencere + içinde
  arkadan bağlı esnek dil), kılavuz ucunda alçak kare halka + çelik durdurma dili (u 167.5–175.6).
- HAREKETLİ yeşil taşıyıcı (IMG_6953 üstten 18.6 px/mm): gövde u 141.5–167.5, pençeler 171.5'e kadar; orta plakada 2 küçük + 2 uzun pencere,
  pimin kaydığı enine oval; iki yanda yuvarlak sırtlı yay tüpleri (ön uçta kare delik), ön köşelerde küçük ayaklar. Çelik pim Ø2.1 @u 161.7.
- Çelik piston mili damperden yeşile; iki çekme yayı kapak kancasından yeşil tüplerin içine.
- **Çalışma**: açıkken yeşil kılavuzun ön ucunda kurulu bekler (pim z −2.2, kanal hizasında). Çekmece kapanırken uç kızaktaki mavi tırnak pimi
  kanalına alır, pim J kancanın cebine kayar (z +2.6), yeşil yaylar ve damperle birlikte ~56 mm arkaya gider. Betikte `PULL` ile otomatik.
  Kontrol: `K_Kanca_Pim.jpg` (kapalı ve 30 mm açık).

## TAHMİN / ölçü payı
- Yükseklikler (Y): kapak 9.6, gövde 8.8, kılavuz 4.2, yeşil plaka 4.4–6.8, yay tüpü üstü ~8.6, pim ucu 10.4 — IMG_6952 / 6954 açılı fotoğraflardan oranlandı.
- Yeşilin kapalı konumdaki yolu: tırnak ölçüsüne göre 56 mm; IMG_6951'de kılavuzun yeşil ile gövde arasındaki açık boyu 53 mm. 3 mm fark ölçü payı;
  kapalıda yeşilin arka kenarı gövdeye ~2.5 mm giriyor (uç kızağın altında, görünmez).
- Kapalı konumda uç kızak flanşları ile mavi kapak/yeşil tüpler birkaç mm çakışıyor (eski frenli çizimde de vardı). Gerçekte nasıl geçtiği görünmüyor.
- Kılavuzun gövdeyle tek parça olduğu IMG_6951'den çıkarıldı (yeşilin yolu = kılavuzun açık boyu).

## Seyrani'nin bakması gerekenler
1. ~~Orta kızak boyu~~ CEVAPLANDI (13 Ara): 321 mm. Kapalıda arka ucu yeşil taşıyıcının hemen önünde duruyor (model: orta 334.5, yeşil 334.7).
   Kalan: orta kızağın düz gövdesi kapalıda kılavuzla (Y 1.2–4.2) üst üste biniyor. Gerçekte orta kızağın gövdesinde ~18 mm enli kanal var
   (IMG_6913 arka uç profili, şeffaf tampon), kılavuz bunun altından geçiyor. v4 kesit kararı gereği kesit değiştirilmedi.
2. ~~Klips vidası~~ CEVAPLANDI (13 Ara, montaj fotoğrafı): ön klips frensizle aynı (ön boyuna oval). Arka klips, mavi tırnak ile mandal
   arasındaki boyuna ovalden (uç kızak önünden 329.3, iki perçin arası) bağlanıyor. Ray modelinde değişiklik gerekmedi; H3301 sahnesinde
   frenli ray kullanılırsa arka klips buraya konmalı.
