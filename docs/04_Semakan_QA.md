# Semakan QA (qa-review): Konsep reka bentuk awal

**Keputusan: SHIP WITH NOTES (diserahkan dengan nota).** Ia sesuai sebagai konsep reka bentuk awal. Ukuran perlu disahkan sebelum lukisan kerja.

Semakan automatik selepas fail `.blend` dibuka semula ada dalam [`04a_QA_Automatik.md`](04a_QA_Automatik.md). Ia meliputi tekstur dipakej, 8 kamera, koleksi, ejaan papan tanda dan bilangan katil, pintu serta kelengkapan.

## 1. Perbandingan dengan PDF
| Perkara | PDF | Model / render | Status |
|---|---|---|---|
| Dua bumbung pelana menghadap hadapan | Ya | Ya, dalam semua pandangan (A, D2, D3, C dipotong) | ✅ |
| Lantai bertiang rendah | Ya (30) | +0.76 m, tiang di atas pelapik konkrit | ✅ |
| Lobi di tengah + tangga tengah | Ya | Tangga terbenam 3 tapak + tapak batu, pagar berjeriji, tiang berbola | ✅ |
| Bilik Urut 1 kiri / Bilik Urut 2 kanan | Ya | Ya (D1, C) | ✅ |
| Bilik Air 1 di belakang BU1 / Bilik Air 2 di belakang BU2 | Ya | Ya (D1, C, D4) | ✅ |
| Fasad hadapan: bilah, tingkap tengah di atas panel rendah, jalur atas | Ya | Ya (D2 mengikut lakaran 1:2:1) | ✅ |
| Fasad sisi: bilah, 4 panel, bilah, jalur atas, bata di zon bilik air | Ya | Ya (D3) | ✅ |
| Takuk belakang antara bilik air | Ya | Taman belakang + tangga belakang + tempayan air hujan (Plan 2D Versi 1) | ✅ |
| Aras bumbung penghubung | ±2.9 m (lakaran) | ±3.1 m (**tafsiran** untuk ruang bersih lobi) | ⚠️ Nota |
| Jalur kerawang pada elevasi sisi | Kelihatan dalam lakaran | Terlindung oleh cucur 0.75 m dalam pandangan ortografik (kelihatan dalam A1/A2) | ⚠️ Nota |

## 2. Perbandingan dengan suasana foto
- **Foto 1 (ruang urut berkasau):** kasau terdedah, lapik anyaman buluh, skrin anyaman, kain jalur, kipas siling dan cahaya ditapis bilah/kerawang semuanya ada dalam B2. ✅
- **Foto 2 (pavilion taman):** langsir krim diikat pada tiang lobi, lampu suam, lantai kayu gelap, tanaman tropika dan batu langkah ada dalam A1, A2 dan B1. ✅
- **Foto 3 (rumah kayu berbumbung merah):** kayu coklat-oren, genting terracotta, pagar kayu, lampu anak tangga (A2), pasu batu dan papan tanda tengah hadapan ada. ✅ Bentuk bumbung limas **tidak** diikut (bumbung kembar PDF dikekalkan).

## 3. Senarai semak khusus
| Semakan | Keputusan |
|---|---|
| Pintu: Lobi → BU1, Lobi → BU2 (dinding sisi lobi, bahagian belakang); BU1 → BA1, BU2 → BA2 (bucu luar) | ✅ Konsisten dalam D1 (dengan ayunan), C dan D4 |
| Tangga: tengah, 5 aras naik × 152 mm | ✅ A1, A2, B1, C, D1, D2 |
| Katil: satu sebilik, ruang terapis ≥ 0.7 m | ✅ D1, C, B2, D4 |
| Kelengkapan bilik air: tandas, besen, ruang mandi, perangkap, kipas ekzos, bilah udara | ✅ D1, C, D4 |
| Privasi: pintu → skrin anyaman + langsir → bilah/panel penuh pada fasad + langsir tingkap | ✅ B2, C, D1 |
| Label Bahasa Melayu: Lobi, Bilik Urut 1/2, Bilik Air 1/2 | ✅ C, D1 (D4: BU1, BA1) |
| Ejaan papan tanda "ANJUNG DANGAU TERAPI" | ✅ Teks 3D (QA automatik) dan kelihatan dalam A1, A2, D2 |
| Label "Konsep reka bentuk awal" pada helaian | ✅ Semua helaian C, D1–D4, E |
| Ukuran kabur ditanda "Perlu disahkan" / "Anggaran konsep" | ✅ D1, D2, D3, E, docs/02 |
| Kamera luar sama untuk siang dan senja | ✅ `CAM_A_Luar_34_Hadapan` (A1 = A2 komposisi) |
| Ortografik untuk pelan, elevasi, keratan, aksonometri | ✅ |
| Verticals lurus pada perspektif (kamera mendatar + shift) | ✅ A1, A2, B1, B2 |
| Fail .blend dibuka semula, tekstur dipakej, kamera ada | ✅ Lihat 04a |

## 4. Kecacatan dijumpai dan dibaiki semasa QA
| Tahap | Kecacatan | Tindakan |
|---|---|---|
| Major | Daun pintu teranjak 1 m ke bawah (matriks belum dikemas kini) | Dibaiki: mesh dipindah ke engsel dengan matriks translasi |
| Major | Jalur hitam di dasar dinding (muka rasuk/lantai koplanar dengan muka dinding, menyebabkan "shadow acne") | Dibaiki: rasuk dan papak dimasukkan ke dalam tebal dinding |
| Major | Potongan pelan/aksonometri tidak berkesan (ralat lekukan skrip) | Dibaiki: Boolean sementara pada model induk |
| Minor | Lampu kawasan kelihatan sebagai panel putih | Dibaiki: `visible_camera = False` |
| Minor | Pokok latar jarang, render dalaman terlalu gelap/jingga | Dibaiki: kanopi padat, lampu dan dedahan, imbangan putih |

## 5. Nota yang tinggal (tidak menghalang penyerahan konsep)
- Permukaan potongan dalam pelan dan keratan memaparkan bahan kayu/bata, bukan isian hitam penuh (dinyatakan dalam petunjuk).
- Tanaman dan pokok ialah geometri prosedur ringkas (latar sahaja). Gantikan dengan aset tumbuhan berkualiti tinggi untuk persembahan akhir.
- Genting dimodelkan sebagai tekstur dan bump (tiada geometri genting individu).
- B2 sengaja bernada hangat (lampu 2700 K, imbangan putih 4800 K). Cadar kelihatan krim-jingga, bukan putih. Imbangan putih boleh dilaras dalam `render_views.py`.
- Ukuran, aras, arah utara dan utiliti masih perlu disahkan (lihat Jadual E).
