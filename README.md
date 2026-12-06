# ANJUNG DANGAU TERAPI — Reka Bentuk 3D (Konsep Reka Bentuk Awal)

Bangunan urut tradisional Melayu di Batu Putih, Batu Pahat, Johor. Reka bentuk berasaskan `reference/Dangau Urut.pdf` (rujukan utama) dan tiga foto suasana. Satu **model induk** Blender digunakan untuk semua pandangan.

> **Status ukuran:** Angka PDF tidak mempunyai unit. Angka ditafsir sebagai inci, jadi semua ukuran ialah **Anggaran konsep — perlu disahkan**. Lihat [`docs/02_Ukuran_dan_Andaian.md`](docs/02_Ukuran_dan_Andaian.md).

## Hasil

| Kod | Fail | Kandungan |
|---|---|---|
| — | [`blend/Anjung_Dangau_Terapi.blend`](blend/Anjung_Dangau_Terapi.blend) | Model induk boleh disunting. Tekstur dan fon dipakej, koleksi dan kamera bernama, scene `ADT_Siang` dan `ADT_Senja` |
| — | [`blend/Anjung_Dangau_Terapi_blockout.blend`](blend/Anjung_Dangau_Terapi_blockout.blend) | Versi blockout dengan satah rujukan PDF berskala |
| 00 | [`renders/00_Papan_Ringkasan.png`](renders/00_Papan_Ringkasan.png) | Papan ringkasan semua pandangan |
| A1 | [`renders/A1_Luar_Siang.png`](renders/A1_Luar_Siang.png) | Luaran ¾ hadapan, aras mata, siang |
| A2 | [`renders/A2_Luar_Senja.png`](renders/A2_Luar_Senja.png) | Komposisi dan kamera yang sama, senja |
| B1 | [`renders/B1_Dalam_Lobi.png`](renders/B1_Dalam_Lobi.png) | Lobi dari arah pintu masuk (atas tangga) |
| B2 | [`renders/B2_Dalam_Bilik_Urut_1.png`](renders/B2_Dalam_Bilik_Urut_1.png) | Bilik Urut 1: katil, ruang kerja, kasau, skrin privasi |
| C | [`renders/C_Aksonometri_Potongan_Bumbung.png`](renders/C_Aksonometri_Potongan_Bumbung.png) | Aksonometri 3D dengan bumbung dipotong, berlabel |
| D1 | [`renders/D1_Pelan_Lantai.png`](renders/D1_Pelan_Lantai.png) | Pelan lantai: ukuran, pintu, laluan pelanggan, garis keratan |
| D2 | [`renders/D2_Elevasi_Hadapan.png`](renders/D2_Elevasi_Hadapan.png) | Elevasi hadapan |
| D3 | [`renders/D3_Elevasi_Sisi.png`](renders/D3_Elevasi_Sisi.png) | Elevasi sisi (kanan) |
| D4 | [`renders/D4_Keratan_A_A.png`](renders/D4_Keratan_A_A.png) | Keratan melalui Bilik Urut 1 dan Bilik Air 1 (hadapan → belakang) |
| E | [`renders/E_Jadual_Kemasan_Keputusan.png`](renders/E_Jadual_Kemasan_Keputusan.png) | Jadual kemasan dan keputusan (juga [`docs/03_...md`](docs/03_Jadual_Kemasan_dan_Keputusan.md)) |

Pratonton (render awal untuk semakan komposisi dan cahaya) disimpan dalam `renders/pratonton/`, termasuk `BO_Semakan_Tindih_PDF.png` (blockout bertindih dengan lakaran PDF).

## Walkthrough 3D & helaian dalaman (pakej semakan)

**Status: PRATONTON UNTUK SEMAKAN Pak Su Den.** Render akhir 1080p menunggu kelulusan.

| Fail | Kandungan |
|---|---|
| [`renders/walkthrough/ADT_Walkthrough_Pratonton_720p.mp4`](renders/walkthrough/ADT_Walkthrough_Pratonton_720p.mp4) | Pratonton video 80 s, 25 fps, 1280×720 |
| [`renders/walkthrough/Storyboard_Walkthrough.pdf`](renders/walkthrough/Storyboard_Walkthrough.pdf) | Storyboard: gambar pegun bagi setiap syot, masa, kamera, lensa dan label (juga `Storyboard_Halaman_*.png`) |
| [`renders/walkthrough/Helaian_Reka_Bentuk_Dalaman.pdf`](renders/walkthrough/Helaian_Reka_Bentuk_Dalaman.pdf) | Draf 3 helaian dalaman A4 landskap: susun atur dan laluan; lobi dan bilik urut; bilik air, bahan dan pencahayaan |
| [`blend/Anjung_Dangau_Terapi_Walkthrough.blend`](blend/Anjung_Dangau_Terapi_Walkthrough.blend) | Salinan model induk dengan kamera beranimasi `CAM_WT_*` + `EMPTY_CamTarget_*`, dan penanda syot pada garis masa (1–2000) |
| [`docs/05_Walkthrough_Ringkasan_Produksi.md`](docs/05_Walkthrough_Ringkasan_Produksi.md) | Ringkasan produksi dan senarai syot (dijana daripada `scripts/wt_shots.py`) |
| `renders/walkthrough/semakan_laluan_kamera.txt` | Semakan tembus dinding (ray-cast) bagi setiap syot |

Jana semula:
```bash
cd scripts && python build_walkthrough.py && python render_walkthrough.py --check
```
```bash
cd scripts && python render_walkthrough.py --stills && python render_walkthrough.py --storyboard && python render_walkthrough.py --frames
```
```bash
cd scripts && python compose_walkthrough.py --storyboard --video && python interior_sheets.py --draf
```
Selepas kelulusan: `render_walkthrough.py --frames --q final` dan `compose_walkthrough.py --video --q final` (1920×1080, 25 fps penuh).

## Set pelan rumah (meter)
`renders/pelan_rumah/Set_Pelan_Rumah_ADT.pdf` (4 helaian A3):
- HP-01 Pelan Lantai, 1:50
- HP-02 Pelan Bumbung (genting), 1:50
- HP-03 Elevasi Hadapan & Belakang, 1:75
- HP-04 Elevasi Sisi Kiri & Kanan, 1:75

Jana semula:
```bash
cd scripts && python hp_render_elev.py && python house_plans.py
```

## Dokumen
1. [`docs/01_Ringkasan_Produksi.md`](docs/01_Ringkasan_Produksi.md): ringkasan produksi (blender-director), analisis PDF dan foto, palet, kamera, senarai hasil
2. [`docs/02_Ukuran_dan_Andaian.md`](docs/02_Ukuran_dan_Andaian.md): ukuran disahkan, anggaran konsep, tafsiran, maklumat yang diperlukan
3. [`docs/03_Jadual_Kemasan_dan_Keputusan.md`](docs/03_Jadual_Kemasan_dan_Keputusan.md): jadual E
4. [`docs/04_Semakan_QA.md`](docs/04_Semakan_QA.md) dan [`docs/04a_QA_Automatik.md`](docs/04a_QA_Automatik.md): semakan QA

## Struktur fail .blend
- **Scene:** `ADT_Siang` (langit tropika + matahari) dan `ADT_Senja` (langit senja + lampu suam). Kedua-duanya berkongsi koleksi yang sama.
- **Koleksi** (di bawah `COL_ANJUNG_DANGAU_TERAPI`):
  - `COL_00_Rujukan_PDF`, `COL_01_Blockout` (dikecualikan, boleh dihidupkan untuk semakan)
  - `COL_10_Struktur_Tiang_Rasuk`, `COL_11_Lantai`, `COL_20_Dinding`, `COL_21_Bukaan_Tingkap_Bilah_Kerawang`, `COL_22_Pintu`
  - `COL_30_Bumbung`, `COL_31_Papan_Tanda`, `COL_32_Tangga_Pagar`
  - `COL_40_Perabot_Lobi`, `COL_41_Perabot_Bilik_Urut`, `COL_42_Kelengkapan_Bilik_Air`
  - `COL_50_Landskap`
  - `COL_70_Lampu_Dalaman`, `COL_71_Lampu_Luar_Senja`, `COL_72_Matahari_Siang`
  - `COL_80_Kamera`, `COL_90_Label_Ruang`
- **Kamera:** `CAM_A_Luar_34_Hadapan`, `CAM_B1_Dalam_Lobi`, `CAM_B2_Dalam_Bilik_Urut_1`, `CAM_C_Aksonometri_Potongan`, `CAM_D1_Pelan_Lantai`, `CAM_D2_Elevasi_Hadapan`, `CAM_D3_Elevasi_Sisi`, `CAM_D4_Keratan_A_A`. Pandangan C dan D adalah ortografik.

## Aliran kerja (arjun988/blender-skills)
`blender-director` (ringkasan produksi) → `archviz` + `blender-modeler` (unit metrik, blockout daripada plan/hadapan/sisi, disimpan) → `materials` + `lookdev` (tekstur berskala sebenar) → `camera-cinematography` + `lighting` + `rendering` (kamera dikunci dahulu, pratonton, kemudian akhir) → `qa-review` (fail .blend dibuka semula, tekstur dan kamera disemak).

**Blender MCP tidak tersedia, dan Blender CLI juga tiada dalam persekitaran ini.** Oleh itu semuanya dibina dan dirender dengan **modul `bpy` 5.3.0** (Blender sebenar sebagai modul Python, dipasang dari PyPI) melalui skrip dalam `scripts/`.

## Jana semula
```bash
pip install bpy==5.3.0 pillow
```
```bash
cd scripts && python gen_textures.py ../textures
```
```bash
cd scripts && python build_blockout.py --render
```
```bash
cd scripts && python build_scene.py
```
```bash
cd scripts && python render_views.py --final && python annotate.py && python qa_check.py
```
Gunakan `render_views.py --preview` untuk render pratonton (50%, sampel rendah).

## Nota hak cipta foto rujukan
Tiga foto rujukan (tangkapan skrin daripada laman web pihak ketiga) **tidak** disertakan dalam repo. Ia hanya digunakan untuk analisis suasana. PDF lakaran pelanggan disertakan dalam `reference/`.
