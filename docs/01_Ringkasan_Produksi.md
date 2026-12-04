# Ringkasan Produksi — ANJUNG DANGAU TERAPI

**Lokasi:** Batu Putih, Batu Pahat, Johor
**Jenis:** Bangunan urut tradisional Melayu (dangau bertiang), konsep reka bentuk awal
**Sasaran:** Visual archviz + lukisan konsep (pelan, elevasi, keratan, aksonometrik)
**Gaya:** Realistik, suasana spa tropika yang tenang
**Alat:** Blender 5.3 (`bpy` tanpa antara muka), enjin Cycles CPU, OIDN denoise, AgX
**Aliran skill (arjun988/blender-skills):** blender-director → archviz + blender-modeler → materials + lookdev → camera-cinematography + lighting + rendering → qa-review

> Status sambungan: Blender MCP tiada dalam sesi ini, dan Blender biasa (CLI) juga tiada.
> Jadi model dibina dan dirender melalui skrip Python Blender (`bpy` 5.3.0 dari PyPI). Ini enjin Blender yang sama, cuma tanpa antara muka.
> Fail `.blend` yang dihasilkan boleh dibuka dan disunting dalam Blender 5.x.

---

## 1. Analisis rujukan — PDF "Dangau Urut.pdf" (rujukan utama)

PDF ialah satu halaman imbasan CamScanner yang memuatkan tiga lukisan garisan: **Pandangan Hadapan**, **Pandangan Sisi** dan **Plan**.

### 1.1 Disahkan oleh PDF (bentuk dan kedudukan)
| Perkara | Yang dilihat dalam PDF |
|---|---|
| Massa | Dua sayap kiri dan kanan, setiap satu dengan **bumbung pelana menghadap ke hadapan** (segi tiga gable di hadapan). |
| Tengah | Lobi di antara dua sayap, dengan bahagian atas rata dan rendah (bumbung penghubung). |
| Lantai | Lantai bertiang rendah. Tiang kelihatan di bawah bucu sayap dan di tepi lobi. |
| Tangga | Tangga di tengah dengan 3 anak tangga. Panel pagar dengan tiang berbola di kiri dan kanan tangga. |
| Ruang (plan) | 5 ruang: Bilik Urut 1 (kiri depan), Lobi (tengah), Bilik Urut 2 (kanan depan), Bilik Air 1 (belakang Bilik Urut 1), Bilik Air 2 (belakang Bilik Urut 2). |
| Takuk belakang | Di belakang lobi, antara dua bilik air, tiada binaan. Ini ruang terbuka yang dicadangkan dijadikan taman kecil. |
| Fasad hadapan setiap sayap | Jalur bukaan tinggi (6 panel kecil) di bawah cucur, panel berbilah setinggi dinding di kiri dan kanan, bukaan tengah dua daun di atas panel rendah berbilah mendatar. |
| Fasad sisi | Jalur bukaan tinggi (7 panel), panel berbilah di kedua-dua hujung, 4 panel tinggi di tengah (zon bilik urut), dan **dinding bertekstur bata** di zon bilik air (belakang). |

### 1.2 Angka yang dibaca pada PDF (unit tidak dinyatakan → **Perlu disahkan**)
Angka pada imbasan sangat kecil. Ia dibaca selepas imbasan dibesarkan 1200 dpi, dan disemak dengan mengukur panjang garisan:

| Label | Angka dibaca | Semakan perkadaran | Status |
|---|---|---|---|
| Lebar keseluruhan (atas plan) | **338** | Rujukan skala | Dibaca jelas |
| Lebar Bilik Air 1 / Bilik Urut 1 | **120.83** | 123 (ukur) | Dibaca jelas |
| Lebar Bilik Air 2 | **120** | 119 (ukur) | Dibaca |
| Kedalaman bilik air (kiri dan kanan) | **72** | 75 (ukur) | Dibaca |
| Kedalaman bilik urut | **144** (kabur) | 151 (ukur) | Perlu disahkan |
| Kedalaman keseluruhan | **2?8** (kabur, mungkin 216/218/238) | 226 (ukur); 144 + 72 = 216 | Perlu disahkan |
| Lebar lobi | **96** (kabur) | 338 − 2×120.83 = 96.34 ✔ | Diterbitkan |
| Lebar tangga | **48** (kabur) | 48.4 (ukur) | Perlu disahkan |
| Elevasi: tanah → lantai | **30** | 30 (ukur, skala elevasi) | Dibaca |
| Elevasi: lantai → atas dinding | **94.62** | 94 (ukur) | Dibaca |
| Elevasi: tanah → rabung | **162** | 162 (rujukan skala elevasi) | Dibaca |

**Tafsiran unit (Anggaran konsep):** Unit tidak ditulis dalam PDF. Jika angka dibaca sebagai **inci** (×25.4 mm), saiznya munasabah dari segi seni bina: dinding 2.40 m, lantai 0.76 m dari tanah, bilik urut 3.07 × 3.66 m, rabung 4.11 m. Jika dibaca sebagai cm, bangunan itu hanya 3.4 m lebar dan tidak boleh memuatkan katil urut. Model dibina mengikut tafsiran inci, dan semua ukuran dilabel **"Anggaran konsep — perlu disahkan"**.

## 2. Unsur suasana yang diambil daripada setiap foto

| Foto | Yang diambil | Yang **tidak** diambil |
|---|---|---|
| **Foto 1 – ruang urut berkasau terdedah** (pavilion kayu dalam hutan) | Ruang tinggi tanpa siling dengan kasau terdedah di bilik urut. Kayu hangat madu (#B07A45, #C89A62). **Anyaman buluh** pada skrin privasi dan lapik bumbung. Cahaya ditapis melalui bilah dan kerawang. Kain jalur krim/biru pada katil. Kipas siling. | Sisi terbuka sepenuhnya (bilik urut kita perlu privasi). Dua katil (konsep ini satu katil sebilik). |
| **Foto 2 – pavilion taman** (berbumbung atap, lantai kayu gelap) | Lampu suam (2700 K). **Langsir krim** (#EFE6D2) diikat pada tiang. Lantai kayu merah gelap (#5A2A1E). Tanaman tropika rimbun dan laluan batu langkah. Sifat terbuka ini digunakan pada **lobi dan anjung tangga**. | Bumbung atap rumbia (kita kekalkan genting). Ruang rawatan yang terbuka (kita lindungi). |
| **Foto 3 – rumah kayu berbumbung merah** | Kayu oren-coklat (#9A5A2E–#B8733C). **Genting terracotta** (#B5523B). Pagar kayu berpanel bersilang. **Lampu anak tangga** dan lampu dinding suam. Pasu batu dengan tanaman. Papan tanda di tengah hadapan. Laluan berturap batu. | Bentuk bumbung limas tunggal dengan beranda keliling. **Bumbung kembar pelana dari PDF dikekalkan.** Teks "Rumah Urut" diganti dengan **"ANJUNG DANGAU TERAPI"**. |

### Palet utama (hex)
| Peranan | Hex | Nota |
|---|---|---|
| Kayu luar (struktur, dinding) | #7A4A2A | Coklat sederhana-gelap, kemasan minyak |
| Kayu dalaman / kasau | #A8743F | Hangat madu |
| Lantai kayu | #6B3A22 | Merah-coklat gelap (Foto 2) |
| Genting terracotta | #B5523B | Variasi #A4462F–#C2603F |
| Bata terdedah | #A9563A | Mortar #CFC4B4 |
| Anyaman buluh | #C9A66B | |
| Kain / langsir krim | #EFE6D2 | |
| Lampu suam | 2700 K (#FFB46B) | |
| Langit siang | #9CC3E6 | Langit tropika berjerebu nipis |
| Langit senja | #2B3A63 → #F0A060 | |

## 3. Andaian ukuran (Anggaran konsep — semua perlu disahkan)

Lihat `docs/02_Ukuran_dan_Andaian.md` untuk jadual penuh. Ringkasan:

- Lebar keseluruhan dinding ke dinding **8.59 m** (338). Sayap **3.07 m** (120.83). Lobi **2.45 m** (96.34).
- Kedalaman bilik urut **3.66 m** (144). Bilik air **1.83 m** (72). Kedalaman keseluruhan **5.49 m** (216).
- Aras lantai **+0.76 m** (30). Tinggi dinding **2.40 m** (94.62). Rabung **+4.11 m** (162) → cerun bumbung ≈ 32°.
- Tangga **1.22 m** lebar (48): 4 aras naik × 190 mm, 3 tapak × 270 mm, terbenam ke dalam lantai lobi.
- Cucur atap 0.60 m di hadapan dan sisi luar.

## 4. Tafsiran / cadangan (konsisten dalam semua pandangan)

1. **Bumbung penghubung lobi** *(cadangan)*: Bumbung landai (≈2.5°) di antara dua sayap, pada aras atas dinding, menyorok di bawah cucur dalam bumbung pelana. Air hujan mengalir ke belakang, ke talang dan paip turun di taman belakang.
2. **Tangga tengah terbenam** *(tafsiran plan)*: Plan menunjukkan anak tangga di dalam garisan hadapan lobi. Jadi tangga dimodelkan terbenam ke dalam lantai lobi dan dikelilingi pagar bertiang bola.
3. **Pintu**: Lobi → setiap bilik urut melalui dinding sisi lobi, di bahagian **belakang** (jauh dari tangga). Bilik urut → bilik air melalui dinding belakang, di bucu luar.
4. **Bilik air** *(dikemas kini ikut Plan 2D Versi 1)*: binaan simen/bata atas tapak, lantai jubin kasar +0.30, naik 3 anak tangga ke bilik urut, dengan perangkap lantai. Siling rata dan blok roster untuk pengudaraan.
5. **Taman belakang** di takuk antara dua bilik air. Dalam Plan 2D Versi 1 ia dicapai melalui tangga belakang lobi, dan terus ke Tempat Mandi.
6. **Akses tanpa anak tangga** *(pilihan)*: Tanjakan 1:12 memerlukan ±9.2 m panjang untuk aras 0.76 m. Ia ditunjukkan sebagai pilihan bergaris putus pada pelan tapak dan bergantung pada ukuran tapak.

## 5. Kamera dan senarai hasil

| Kod | Kamera (nama dalam .blend) | Jenis | Hasil PNG |
|---|---|---|---|
| A1 | `CAM_A_Luar_34_Hadapan` | Perspektif 24 mm, aras mata 1.6 m, ¾ kiri hadapan, shift menegak | `A1_Luar_Siang.png` |
| A2 | `CAM_A_Luar_34_Hadapan` (sama) | Sama, scene `Senja` | `A2_Luar_Senja.png` |
| B1 | `CAM_B1_Dalam_Lobi` | 18 mm, dari atas tangga ke arah dalam | `B1_Dalam_Lobi.png` |
| B2 | `CAM_B2_Dalam_Bilik_Urut_1` | 16 mm, bucu hadapan-dalam Bilik Urut 1 | `B2_Dalam_Bilik_Urut_1.png` |
| C | `CAM_C_Aksonometri_Potongan` | Ortografik, aksonometri dengan bumbung dipotong | `C_Aksonometri_Potongan_Bumbung.png` |
| D1 | `CAM_D1_Pelan_Lantai` | Ortografik atas, potongan pada +1.2 m dari lantai | `D1_Pelan_Lantai.png` |
| D2 | `CAM_D2_Elevasi_Hadapan` | Ortografik | `D2_Elevasi_Hadapan.png` |
| D3 | `CAM_D3_Elevasi_Sisi` | Ortografik (sisi kanan) | `D3_Elevasi_Sisi.png` |
| D4 | `CAM_D4_Keratan_A_A` | Ortografik, keratan melalui Bilik Urut 1 dan Bilik Air 1 (hadapan → belakang) | `D4_Keratan_A_A.png` |
| E | — | Jadual | `E_Jadual_Kemasan_Keputusan.png` + `docs/03_...md` |

## 6. Pelan fasa
- [x] Rujukan dan perancangan (dokumen ini)
- [x] Blockout daripada pelan, hadapan dan sisi → `blend/Anjung_Dangau_Terapi_blockout.blend` + pratonton
- [x] Kamera dikunci sebelum perincian
- [x] Perincian: kasau, panel, bilah, genting, pintu, perabot, landskap
- [x] Bahan dengan tekstur imej berskala sebenar (dipakej dalam .blend)
- [x] Pencahayaan siang dan senja, pratonton → render akhir
- [x] QA: buka semula .blend, semak tekstur dan kamera → `docs/04_Semakan_QA.md`
