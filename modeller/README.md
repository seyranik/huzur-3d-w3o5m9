# Huzur Aksesuar – 3B modeller

Blender (bpy) betikleriyle 1:1 modellenmiş parçalar. Her klasörde betik (.py), .blend, .glb ve FINAL render bulunur.

| Klasör | İçerik | Durum |
|---|---|---|
| `Ray_Frenli/` | Parça 8, Minnes frenli teleskopik ray (v2). `parca8_ray_frenli.py` ana betik; `parca8_ray.py`, `plaka.py`, `fren_poly.json` yardımcı dosyalar | Onaylı, 13 Ara 2026 |
| `Ray_Frensiz/` | Parça 9, frensiz teleskopik ray (v4). `parca9_ray_frensiz.py`, yardımcıları `../Ray_Frenli/` altından alır | Onaylı, 13 Ara 2026 |
| `Ray_Blum_Kismi/` | Parça 10, Blum TANDEM kısmi açılım ray (550H, 450): `blum_kismi_sabit.py` (sabit gövde), `blum_kismi_mekanizma.py` (damper, senkron, makaralı kafes), `blum_kismi_kizak.py` (açılan kızak v4 + mıknatıslı kilit; tam montaj). Yardımcıları `../Ray_Frenli/` altından alır. `Goruntuleyici_3B.html`: aç/kapa animasyonlu 3B görüntüleyici | Onaylı, 14 Ara 2026 |
| `H3301/` | Sepet (yandan raylı şişelik) montaj betikleri: `h3301.py`, `ray.py`, `parcalar.py`, `siseler.py`, `export_anim.py`, site GLB'si için `montaj_ray.py` | |
| `H3301/Parcalar/` | 01 Kapak plakası (sac 1.0 mm), 02 Kapak braketi, 03 Bağlantı plastiği, 04 Sac kelepçe, 05 Vida M4x12, 06 Somun M4, 07 Şişe bölmesi | |

Ölçü notları ve tahmini değerler her klasörün `NOTLAR.md` dosyasında. Kaynak fotoğraflar ve eski sürümler depoda tutulmuyor.

Çalıştırma: `blender -b -P <betik>.py` (Blender 5.3) ya da `pip install bpy shapely` ile Python'dan.
