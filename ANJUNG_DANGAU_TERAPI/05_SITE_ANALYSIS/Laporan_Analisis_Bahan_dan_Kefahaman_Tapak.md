# ANJUNG DANGAU TERAPI — Laporan Analisis Bahan Mentah & Kefahaman Tapak (Stage 1–3)

**Status:** Draf untuk pengesahan pemilik · Rev 0 · 05.12.2026
**Skop tugasan ini:** Tugasan Pertama sahaja (Bahagian 33 Master Prompt). **Tiada reka bentuk, master plan atau render baharu dibuat.**
**Approval Gate 1:** Kerja seterusnya (pelan tapak sedia ada, master plan, model 3D tapak) **menunggu jawapan soalan di Bahagian 8.**

Fail berkaitan:
- Lakaran kefahaman: `05_SITE_ANALYSIS/Lakaran_Kefahaman_Tapak_v0.png`
- Tangkapan skrin beranotasi: `04_SITE_SCREENSHOTS/SS01–SS10`
- Bingkai video setiap 0.5 s: `02_VIDEO_ANALYSIS/keyframes_*`
- Helaian kenalan video: `02_VIDEO_ANALYSIS/sheet_*.png`
- Transkripsi: `03_VIDEO_TRANSCRIPT/Transkripsi_Video.md`
- Pakej PDF (lakaran + tangkapan skrin + soalan): `05_SITE_ANALYSIS/Pakej_Kefahaman_Tapak_v0.pdf`

---

## 1. Senarai bahan dalam folder Google Drive

Folder: `1icuz-82nAeYDg68Pe0S65HPb-3PcZB7q`. Semua fail boleh dimuat turun. Tiada subfolder.

| # | Fail | Jenis | Saiz | Status / catatan |
|---|---|---|---|---|
| 1 | WhatsApp Video 2026-12-04 at 3.52.07 PM.mp4 | Video tapak **V1** | 4.3 s, 640×368 | ✅ Dianalisis |
| 2 | WhatsApp Video 2026-12-04 at 3.52.15 PM.mp4 | Video tapak **V2** | 12.9 s, 640×368 | ✅ Dianalisis |
| 3 | WhatsApp Video 2026-12-04 at 3.52.21 PM.mp4 | Video tapak **V3** | 9.9 s, 640×368 | ✅ Dianalisis |
| 4–15 | WhatsApp Image 2026-12-04 at 3.52.02 … 3.52.23 PM (2).jpeg | 12 foto tapak (G01–G12) | 1280×576 | ✅ Dianalisis |
| 16–19 | 4 fail "… - Copy.jpeg" | Salinan | — | Kandungan **sama tepat** (MD5) dengan G09–G12; tidak dikira dua kali |
| 20 | Dangau Urut.pdf (salinan "Copy of …") | Lakaran bangunan (elevasi + pelan) | 1 halaman | ✅ Sama tepat dengan fail asal yang sudah digunakan |
| 21 | Plan 2D Versi 1.pdf | Pelan bangunan v1 + parkir + tempat mandi | 1 halaman | ✅ Sudah dianalisis (docs/06) |
| 22–24 | WhatsApp Image 2026-11-30 at 15.04.11 / .12 / .12 (1) | Foto inspirasi suasana | — | ✅ Digunakan sebelum ini |
| 25 | ADT_Walkthrough_Pratonton_720p.mp4 | Hasil kerja kami sebelum ini | 80 s | Bukan bahan mentah |
| 26 | C_Aksonometri_Potongan_Bumbung.png, D1_Pelan_Lantai (1).png | Hasil kerja kami sebelum ini | — | Bukan bahan mentah |

**Bahan yang disebut dalam Master Prompt tetapi TIDAK ditemui dalam folder:**
- Video penerangan pemilik / rakaman suara. Tiada fail audio. Ketiga-tiga video juga **tidak mengandungi percakapan yang boleh difahami** (lihat Bahagian 3).
- Pelan tanah / pelan ukur rasmi, geran atau pelan akui (PA).
- Fail logo rasmi.
- Dokumen projek atau nota tambahan.
- Foto atau video bahagian **tengah dan belakang** tanah.
- Gambar tiang elektrik atau utiliti secara khusus.
- Rakaman dron.
- Metadata lokasi (GPS) atau arah. WhatsApp membuang EXIF, jadi **arah utara tidak dapat ditentukan**.

Bahan mentah unik disalin ke `01_RAW_MATERIALS/site_2026-12-04/` (3 video + 12 foto).

---

## 2. Kaedah analisis
- **Video:** `ffprobe` untuk maklumat teknikal. Bingkai diekstrak setiap 0.5 s (dan 0.25 s untuk menentukan arah pusingan kamera). Setiap bingkai disemak secara visual, kemudian dipadankan dengan foto melalui objek rujukan yang sama: tiang pintu, baldi hijau, daun pagar lama, panel kayu, pokok besar dan paip pembetung.
- **Audio:** Whisper (`faster-whisper`, model *small*, CPU). Hasilnya dilaporkan seadanya di Bahagian 3.
- **Kiri/kanan:** sentiasa **dari jalan utama menghadap ke dalam tanah**. Untuk foto yang diambil menghadap jalan (SS05), sisi kiri dan kanan diterbalikkan dan disemak silang dengan pergerakan kamera V2 dan V3.
- **Ukuran:** tiada ukuran yang diambil daripada foto. Semua anggaran saiz visual ditanda **TBC**.

---

## 3. Transkripsi
Ketiga-tiga video mempunyai trek audio (AAC, stereo), tetapi **tiada percakapan yang dapat dikenal pasti**:
- Dengan bahasa ditetapkan kepada Melayu, Whisper menghasilkan satu ayat sahaja bagi setiap video: "Terima kasih kerana menonton." Ini **halusinasi lazim** Whisper pada rakaman tanpa ucapan (kebarangkalian tiada-ucapan 0.48–0.59, dan ayat itu meliputi seluruh tempoh klip).
- Dengan pengesanan bahasa automatik, output ialah aksara rawak (bahasa dikesan "nn"/"jw", p ≈ 0.3).
- **Kesimpulan: tiada transkripsi yang sah.** Saya tidak mencipta sebarang teks. Butiran penuh ada dalam `03_VIDEO_TRANSCRIPT/Transkripsi_Video.md`.

Penerangan lisan pemilik dalam Master Prompt (Flow 1–6) dijadikan sumber arahan bertulis.

---

## 4. Jadual analisis video

| Fail | Timestamp | Perkara yang dikenal pasti | Kedudukan (dari jalan, menghadap ke dalam) | Status |
|---|---|---|---|---|
| V1 | 0.0 s | Kamera di atas **jalan utama berturap**, menghadap pintu masuk | Titik mula: jalan utama | Disahkan |
| V1 | 0.0–4.0 s | **Jambatan / lintasan konkrit** berkerb rendah merentasi parit | Di hadapan bukaan pintu | Disahkan (ukuran TBC) |
| V1 | 0.0–4.0 s | **Tembok hadapan**: panel konkrit pratuang bermotif, dengan **2 tiang pintu** dan bukaan tanpa daun pagar | Sepanjang sempadan hadapan; bukaan **hampir di tengah** | Disahkan (kedudukan tepat TBC) |
| V1 | 2.0–4.0 s | **Air parit** kelihatan di sebelah kanan jambatan | Bawah/tepi jambatan | Disahkan |
| V1 | 0.0→4.0 s | Kamera bergerak/berpusing perlahan ke **kanan**; titik akhir masih di jalan | — | Disahkan |
| V2 | 0.0–1.5 s | Kamera di **ambang pintu masuk**, kedua-dua tiang kelihatan, menghadap ke dalam | Titik mula: pintu | Disahkan |
| V2 | 2.0–5.0 s | Tanah **telah dibersihkan**, kesan tayar, rombongan ±8 orang | Hadapan tengah | Disahkan |
| V2 | 4.0–7.75 s | Kamera berpusing **ikut arah jam** (ke kanan): dinding bata sempadan **kanan**, baldi hijau, **daun pagar besi lama** di tanah | Hadapan-kanan, dekat pintu | Disahkan |
| V2 | 6.5–7.0 s | Tiang pintu (dalam) di kanan bingkai | Pintu | Disahkan |
| V2 | 8.0–10.5 s | Pusingan diteruskan melepasi rombongan | — | — |
| V2 | 11.5–12.9 s | **Bucu hadapan-kiri**: panel kayu pada tembok hadapan, dinding bata kiri, 2 orang (seorang mencangkung) di bucu | Hadapan-kiri | Disahkan; **tujuan aktiviti TBC** |
| V3 | 0.0–1.5 s | Menghadap **ke arah jalan** dari dalam: tembok hadapan, kenderaan di luar, pokok besar di bucu hadapan-kiri | Kamera di bahagian hadapan dalam tapak | Disahkan |
| V3 | 0.0→4.0 s | Kamera berpusing **lawan arah jam** (ke kiri) melepasi dinding bata sempadan **kanan** | — | Disahkan |
| V3 | 4.0–9.8 s | Pandangan **ke belakang tanah**: koridor panjang berdinding bata di kedua-dua sisi, **2 paip pembetung konkrit**, pokok matang, laluan tanah | Ke dalam (jarak TBC) | Disahkan |
| V3 | 4.5–9.8 s | **Air bertakung / alur air** dalam kesan tayar sepanjang laluan | Tengah koridor | Disahkan (punca/paras TBC) |
| Foto G11, G12 | — | **Parit** tepi jalan: air tenang, teratai, tebing tanah; bersambung di bawah lintasan | Antara jalan & tembok | Disahkan (lebar/dalam TBC) |
| Foto G09 | — | Tiang / talian utiliti di luar tembok hadapan | Luar sempadan, sisi kiri pintu | **TBC** |

---

## 5. Kefahaman tapak (ringkasan)

**Aliran ketibaan (disahkan oleh foto/video):**
`Jalan utama (asfalt) → parit tepi jalan → jambatan/lintasan konkrit → tembok hadapan pratuang dengan bukaan pintu (2 tiang) → kawasan hadapan yang telah dibersihkan → laluan tanah lurus ke belakang tanah.`

**Keadaan tapak:**
- Lot panjang dan sempit. Bahagian yang dirakam memaparkan koridor ±29 m lebar, berdinding bata di kiri dan kanan. Ini selaras dengan 95 : 970.
- Bahagian hadapan sudah dibersihkan (tanah merah laterit, sisa ranting). **Tiada bangunan sedia ada.**
- Pokok matang dikekalkan di sepanjang sisi koridor, dan sebatang pokok besar berada di bucu hadapan-kiri.
- Kawasan sekeliling: ladang kelapa sawit di semua sisi yang kelihatan.
- Petunjuk saliran: air bertakung di laluan tanah (V3) dan air tenang dalam parit. **Ini bukan bukti paras banjir.**

**Struktur sedia ada (dilihat):** jalan utama, parit tepi jalan, jambatan/lintasan konkrit dengan kerb, tembok hadapan panel pratuang bermotif, 2 tiang pintu, satu panel kayu pada tembok hadapan (kiri), dinding bata sempadan kiri dan kanan, daun pagar besi lama (terbaring), 2 paip pembetung konkrit (lepas), dan tiang/talian utiliti di luar tembok (TBC).

**Struktur dirancang (arahan pemilik, belum dibina):** bangunan urut di **kiri selepas tembok**. Model sedia ada (Dangau Urut.pdf + Plan 2D Versi 1) termasuk 2 bilik urut, 2 bilik air, tempat mandi berasingan dan parkir 1 & 2.

**Lakaran:** `Lakaran_Kefahaman_Tapak_v0.png`. Lot penuh dilukis pada nisbah sebenar, dengan pembesaran bahagian hadapan. Utara tidak dilukis kerana belum disahkan.

---

## 6. Disahkan vs belum disahkan

| Perkara | Status |
|---|---|
| Jalan utama → parit → jambatan → tembok → tanah (urutan) | ✅ Disahkan |
| Parit wujud di bawah/tepi jambatan | ✅ Disahkan |
| Tembok hadapan sedia ada (bukan akan dibina) | ✅ Disahkan |
| Tanah sudah dibersihkan; tiada bangunan | ✅ Disahkan |
| Dinding bata sempadan kiri & kanan di bahagian hadapan | ✅ Disahkan |
| Bangunan urut di **kiri** selepas tembok | ✅ Arahan pemilik · ⏳ kedudukan tepat TBC |
| Unit ukuran 95 × 970 | ⏳ TBC (diandaikan kaki) |
| Maksud "jalan masuk sebelah kiri" | ⏳ TBC — lihat percanggahan 7.1 |
| Lebar jalan, parit, jambatan, bukaan pintu | ⏳ TBC |
| Arah utara, aras tanah, paras banjir, keadaan tanah | ⏳ TBC — **tidak direka** |
| Keadaan bahagian tengah & belakang tanah (±220 m) | ⏳ Tiada data |
| Sempadan belakang & kesinambungan dinding sisi | ⏳ Tiada data |

---

## 7. Percanggahan / perkara yang perlu dijelaskan

1. **"Jalan masuk sebelah kiri" vs kedudukan pintu.** Dalam SS01, bukaan pintu dan jambatan kelihatan **hampir di tengah** tembok hadapan (±5 panel di kiri, ≥5 panel di kanan). Ada tiga tafsiran yang mungkin:
   - (a) dari jalan utama, kereta membelok ke kiri untuk masuk;
   - (b) laluan masuk sebenar berada di bahagian kiri hadapan lot;
   - (c) selepas pintu, laluan menyusur ke kiri ke arah bangunan.
2. **Alamat.** Lukisan terdahulu menulis "Batu Putih, Batu Pahat". Alamat baharu ialah "Kampung Padang Sari Darat, Mukim 4, Simpang Lima, 83020 Batu Pahat". Maksud "T/TNB NO. PSD 57" juga belum jelas.
3. **Parkir dalam Plan 2D Versi 1 / model Versi 2.** Model meletakkan petak parkir di sisi bangunan, dengan kereta masuk lurus dari hadapan. Di tapak sebenar, sempadan hadapan ialah tembok + parit, jadi kereta **hanya boleh masuk melalui jambatan dan pintu**, kemudian ke kiri ke arah bangunan. Susunan parkir model perlu **disemak semula** pada peringkat master plan. Ia tidak diubah sekarang.
4. **Senarai ruang.** Master Prompt (Bahagian 15) menyenaraikan bilik rawatan lelaki/wanita/VIP, ruang kakitangan, stor dan lain-lain. Pelan pemilik (Dangau Urut / Plan 2D Versi 1) hanya ada 2 bilik urut + 2 bilik air + lobi + tempat mandi. Perlu keputusan: kekal saiz sedia ada, atau tambah ruang.
5. **Video penerangan pemilik** disebut sebagai rujukan, tetapi video dalam folder pendek (4–13 s), dimampatkan WhatsApp dan tanpa percakapan.

---

## 8. Soalan untuk pemilik (ikut keutamaan)

### A. Kritikal — perlu sebelum Pelan Tapak Sedia Ada (Approval Gate 1)
| # | Soalan | Rujukan |
|---|---|---|
| S1 | "Jalan masuk sebelah kiri" bermaksud apa: (a) belok kiri dari jalan utama, (b) laluan masuk di bahagian kiri lot, atau (c) selepas pintu, laluan ke kiri? Kenderaan datang dari arah mana di jalan utama? | SS01, SS03 (V1 0.0–4.0 s) |
| S2 | Ukuran 95 × 970 dalam **kaki**? Dari mana sumbernya (geran / pelan ukur / anggaran)? Ada salinan pelan ukur atau geran? | — |
| S3 | Adakah bangunan urut di **bucu hadapan-kiri** seperti SS06 (tempat rombongan menanda)? Anggaran jarak dari tembok hadapan dan dinding kiri? Bangunan menghadap ke mana — ke jalan, atau ke laluan dalam (ke kanan)? | SS06, V2 11.5–12.9 s |
| S4 | Adakah dinding bata kiri & kanan ialah **sempadan lot**? Adakah ia berterusan hingga ke belakang? Apa yang ada di sempadan belakang? | SS05, SS08 |
| S5 | Jambatan: anggaran lebar dan panjang? Adakah ia papak di atas paip pembetung? Siapa yang membinanya, dan boleh ditambah baik? Adakah parit milik JPS/JKR/PBT (rizab)? | SS01, SS02 |
| S6 | Alamat dan nama tempat mana yang betul untuk lukisan: Batu Putih atau Kg. Padang Sari Darat, Simpang Lima? Apa maksud "T/TNB NO. PSD 57"? | — |

### B. Penting — perlu sebelum Master Plan
| # | Soalan | Rujukan |
|---|---|---|
| S7 | Pokok besar di bucu hadapan-kiri: dalam atau luar lot? Mahu dikekalkan? Pokok matang lain (SS08): kekal? | SS07, SS08 |
| S8 | Tembok hadapan & tiang pintu: kekal dan dibaiki/dihias, atau diganti? Daun pagar lama (SS10): dipasang semula? Panel kayu (SS05 #4): pintu kecil / laluan pejalan kaki? | SS05, SS10 |
| S9 | 2 paip pembetung (SS08): untuk lintasan tambahan, longkang dalam tapak, atau lebihan? | SS08, SS09 |
| S10 | Pernahkah tapak atau jalan dinaiki air (banjir kilat)? Air bertakung di laluan (SS09): selepas hujan sahaja? | SS09 |
| S11 | Tiang/talian di luar tembok: TNB? Ada bekalan elektrik & air (meter) di tapak? Lokasi sambungan? | SS05 #6 |
| S12 | Fungsi bahagian tengah & belakang tanah (±220 m)? Ada foto/video bahagian itu? Boleh kongsi pin lokasi Google Maps (untuk arah utara)? | Lakaran v0 |
| S13 | Bangunan: kekal susun atur sedia ada (2 bilik urut + 2 bilik air + tempat mandi), atau tambah ruang seperti dalam Master Prompt? | Percanggahan 7.4 |

### C. Boleh dijawab kemudian
| # | Soalan |
|---|---|
| S14 | Jangkaan pelanggan sehari dan bilangan terapis/kakitangan (untuk bilangan parkir). |
| S15 | Bajet pembangunan (jika ada had). |
| S16 | Fail logo rasmi (vektor/PNG). Video penerangan atau rakaman suara asal (bukan versi WhatsApp), jika ada. |

---

## 9. Langkah seterusnya (selepas jawapan)
1. Kemas kini lakaran → **Existing Site Plan** (berwarna + hitam-putih) → Approval Gate 2.
2. Hanya selepas itu: master plan, landskap, infrastruktur, model 3D tapak, render dan video (Approval Gate 3–5).

> Semua lukisan dan visual: **CONCEPT DESIGN — NOT FOR CONSTRUCTION**. Ukuran, struktur jambatan, saliran dan kepatuhan pihak berkuasa mesti disahkan oleh juruukur, jurutera dan arkitek berdaftar.
