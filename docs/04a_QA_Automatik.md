# QA Automatik — fail .blend dibuka semula

Fail: `blend/Anjung_Dangau_Terapi.blend` (11.2 MB), Blender 5.3.0

## Unit & scene
- ✅ Unit metrik, skala 1.0 (meter)
- ✅ Scene: ADT_Senja, ADT_Siang
- ✅ Kamera luar sama untuk siang & senja (CAM_A_Luar_34_Hadapan)

## Tekstur (imej)
- ✅ `lakaran_hadapan_crop.png` dipakej=True, saiz=(1871, 760)
- ✅ `lakaran_pelan_crop.png` dipakej=True, saiz=(1544, 1256)
- ✅ `lakaran_sisi_crop.png` dipakej=True, saiz=(1263, 661)
- ✅ `T_Anyaman_Buluh_BC.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Anyaman_Buluh_H.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Bata_BC.png` dipakej=True, saiz=(1536, 1024)
- ✅ `T_Bata_H.png` dipakej=True, saiz=(1536, 1024)
- ✅ `T_Genting_BC.png` dipakej=True, saiz=(1024, 1228)
- ✅ `T_Genting_H.png` dipakej=True, saiz=(1024, 1228)
- ✅ `T_Jubin_Kasar_BC.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Jubin_Kasar_H.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Kain_Linen_BC.png` dipakej=True, saiz=(512, 512)
- ✅ `T_Kayu_Ira_BC.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Kayu_Ira_H.png` dipakej=True, saiz=(1024, 1024)
- ✅ `T_Kayu_Papan_BC.png` dipakej=True, saiz=(2048, 2048)
- ✅ `T_Kayu_Papan_H.png` dipakej=True, saiz=(2048, 2048)
- ✅ `T_Kerawang_A.png` dipakej=True, saiz=(1024, 720)

## Kamera
| Kamera | Jenis | Lensa / skala orto | Resolusi |
|---|---|---|---|
| `CAM_A_Luar_34_Hadapan` | PERSP | 28 mm | (1920, 1280) |
| `CAM_B1_Dalam_Lobi` | PERSP | 16 mm | (1600, 1200) |
| `CAM_B2_Dalam_Bilik_Urut_1` | PERSP | 14 mm | (1600, 1200) |
| `CAM_C_Aksonometri_Potongan` | ORTHO | orto 16.5 m | (2400, 1800) |
| `CAM_D1_Pelan_Lantai` | ORTHO | orto 16.2 m | (2400, 1800) |
| `CAM_D2_Elevasi_Hadapan` | ORTHO | orto 16.4 m | (2400, 1200) |
| `CAM_D3_Elevasi_Sisi` | ORTHO | orto 12.8 m | (2400, 1200) |
| `CAM_D4_Keratan_A_A` | ORTHO | orto 10.4 m | (2400, 1200) |
- ✅ Semua 8 kamera wujud dan bernama jelas
- ✅ Pelan, elevasi, keratan & aksonometri = ortografik

## Koleksi
- `COL_00_Rujukan_PDF` — 3 objek
- `COL_01_Blockout` — 29 objek
- `COL_10_Struktur_Tiang_Rasuk` — 4 objek
- `COL_11_Lantai` — 7 objek
- `COL_20_Dinding` — 29 objek
- `COL_21_Bukaan_Tingkap_Bilah_Kerawang` — 68 objek
- `COL_22_Pintu` — 17 objek
- `COL_30_Bumbung` — 63 objek
- `COL_31_Papan_Tanda` — 15 objek
- `COL_32_Tangga_Pagar` — 24 objek
- `COL_33_Tempat_Mandi` — 29 objek
- `COL_40_Perabot_Lobi` — 40 objek
- `COL_41_Perabot_Bilik_Urut` — 132 objek
- `COL_42_Kelengkapan_Bilik_Air` — 60 objek
- `COL_50_Landskap` — 259 objek
- `COL_70_Lampu_Dalaman` — 19 objek
- `COL_71_Lampu_Luar_Senja` — 22 objek
- `COL_72_Matahari_Siang` — 1 objek
- `COL_80_Kamera` — 8 objek
- `COL_90_Label_Ruang` — 5 objek
- ✅ Koleksi COL_30_Bumbung wujud & berisi
- ✅ Koleksi COL_20_Dinding wujud & berisi
- ✅ Koleksi COL_11_Lantai wujud & berisi
- ✅ Koleksi COL_22_Pintu wujud & berisi
- ✅ Koleksi COL_40_Perabot_Lobi wujud & berisi
- ✅ Koleksi COL_41_Perabot_Bilik_Urut wujud & berisi
- ✅ Koleksi COL_42_Kelengkapan_Bilik_Air wujud & berisi
- ✅ Koleksi COL_50_Landskap wujud & berisi

## Kandungan reka bentuk
- ✅ Ejaan papan tanda tepat: "ANJUNG DANGAU / TERAPI"
- ✅ Dua bumbung pelana (2 perabung)
- ✅ Satu katil setiap bilik urut (2 katil)
- ✅ 4 pintu: Lobi→BU1, Lobi→BU2, BU1→BA1, BU2→BA2
- ✅ Setiap bilik air: tandas, besen, ruang mandi
- ✅ Label 5 ruang (Lobi, Bilik Urut 1/2, Bilik Air 1/2) dalam COL_90_Label_Ruang
- ✅ Tangga tengah + tapak batu
- ✅ Semua nod tekstur imej merujuk imej yang dipakej
- Jumlah objek: 834, poligon mesh: 105,620, bahan: 68

**Keputusan automatik: LULUS**
