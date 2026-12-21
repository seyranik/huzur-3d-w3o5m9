# Parça 9 – Frensiz ray – v5 (22 Ara 2026)
Durum: **onaylı, yayında** (Seyrani, 22 Ara 2026). Sac kesitleri (kıvrımlar) v4 ile aynı; burada yazmayan ölçüler `NOTLAR_v4.md`'de.
Betik `DUZ` ortam değişkeniyle düzeltmeleri tek tek açar (`DUZ=0` = v4). Çalışması için `../Ray_Frenli/parca8_ray.py` ve `plaka.py` gerekir.

| DUZ | Düzeltme | Kaynak |
|---|---|---|
| 1, 3 | Orta kızak: "basık yuva + 2 delik" yok, üçüncü pencere var (u 195.7-240.7); delikler dış kızağın. Pencereler u 25.8-61, 122.7-167.9, 393.3-428.6; yarıklar u 349.4-355.4, dudaklı | 6920, 6921, 6922, 6923, 6928 |
| 2 | Orta kızak boyu 435 (v4 424), kapalı ön ucu 2.6 (13.5). Tam açıkta arka ucu dış kızakta 238 (v4 214.5). Toplam yol 449.6 | 6920, 6913, 6921, 6923 |
| 4 | Siyah dış kafes sabit 217 mm, yanda 8 bilye; yarı yol yürür | 6920, 6923, 6913, 6921 |
| 5 | İç kafes yarı yol yürür, tam açıkta orta kızağın ön ucunda | 6913 |
| 6 | Tampon üç loblu, ortası delik, 21.5 x 9.6 | 6904, 6899, 6900 |
| 7 | Orta kızak arka ucunda durdurma çıkıntısı, uçtan 9.9 | 6904, 6923 |
| 8 | Uç kızakta "Minnes / MADE IN TURKEY" baskısı (yazı tipi benzer, birebir değil; derinlik 0.12 tahmin) | 6918 |
| 9 | Uç kızak arka ucu son 11 mm'de yanda 0.85 daralır | 6917 |
| 10 | Teknik: plaka parçaların açık kenarları kapatıldı (dış kızakta 4 kenar hâlâ açık, görünmez) | - |
| 11 | Siyah ön kapak: "4" yazılı mandal ve kollar sacın DOLAP yüzünde; sepet yüzü düz taban; yay ucu sacdan 3.6 önde (v4 11.5) | 6923, 6929, 6934, 6936 |

Ölçü güveni: orta kızak boyu 6920'de 434-435, 6923'te ~435, 6921'de ~429, 6913'te ~428. 6920 esas alındı, çünkü iki ucu da dış kızağın (448) uçlarıyla aynı karede. Kumpasla teyit iyi olur.
TAHMİN: yükseklikler (Y), yarık dudağı 1.5 mm, durdurma çıkıntısı 1.8 mm, kapak tabanı kalınlıkları.
Frenli v3 aynı siyah kapağı v4'ten kopyaladı, orta kızak boyu da (321) 424'e oranla bulunmuştu; ikisi de gözden geçirilmeli. Dokunulmadı.

Çakışma kontrolü (kapalı / 250 / 449.6 mm): kapalıda uç kızağın ön dili siyah kapağa 0.3 mm giriyordu, kapağın orta bölümü 0.5 mm alçaltıldı (Y 6.4 -> 5.9), giderildi. Kalanlar v4'te de vardı: siyah dış kafes orta kızağa ~0.4 mm (tam açıkta dış kızağın stop kabartmasına da) biner, küçük bilyeler sac kafese ve orta kızağa ~0.4 mm girer.

Site modeli: `H3301/montaj_site.py`, SRC=eski `H3301_frensiz.glb`, `PMAX=449.6 OLCEK=0`. Sepet ve diğer parçalar değişmedi, yalnız raylar yenilendi.
