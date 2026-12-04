# Walkthrough 3D: Ringkasan Produksi (blender-director)

**Projek:** ANJUNG DANGAU TERAPI, Batu Putih, Batu Pahat, Johor
**Untuk:** Pak Su Den, sebagai semakan susun atur, laluan pelanggan, perabot, privasi dan kemasan
**Status:** **PRATONTON UNTUK SEMAKAN.** Render akhir 1080p dibuat hanya selepas kelulusan.
**Tempoh:** 80 s, 25 fps (2000 bingkai), 16:9 (1280×720 pratonton, 1920×1080 akhir)

## 1. Sumber dan aliran kerja
- **Model induk tunggal:** `blend/Anjung_Dangau_Terapi.blend` (daripada `Dangau Urut.pdf`). Kerja animasi dibuat pada **salinan** `blend/Anjung_Dangau_Terapi_Walkthrough.blend`. Geometri, bahan dan perabot adalah sama.
- **Aliran skill arjun988/blender-skills:**
  - blender-director: ringkasan ini dan senarai syot
  - archviz + lookdev: skala, perabot dan bahan
  - camera-cinematography + animation: kamera `CAM_WT_*` dengan sasaran `EMPTY_CamTarget_*`, Track To, Bezier
  - lighting + rendering: Cycles
  - compositing: label, peta kecil dan anak panah (Python/PIL)
  - qa-review: semakan laluan kamera dan konsistensi
- **Blender MCP dan Blender CLI tiada.** Semuanya dijalankan melalui Blender 5.3 sebagai modul Python (`bpy`).
- **Pilihan enjin:** EEVEE hanya dapat berjalan melalui pemacu perisian (lavapipe) pada ±35 s sebingkai. Cycles CPU dengan 6 sampel dan OIDN mengambil ±4 s (luaran) hingga ±10 s (dalaman). Jadi Cycles dipilih.

## 2. Keputusan kamera dan suntingan
- **Aras mata 1.55 m** dari lantai (+2.31 m dalam bangunan, +1.60 m di luar). Kamera kekal mendatar, dan **lens shift** menggantikan condongan supaya garis menegak lurus. Lensa 20 mm untuk ruang dan 24–35 mm untuk close-up (tiada kanta ultra-lebar). Pengecualian: close-up kasau (S06a) dan lantai bilik air (S06d) sengaja dicondongkan ke atas atau ke bawah.
- **Kamera melalui bukaan sebenar:** tangga tengah, pintu lobi → bilik urut (0.76 m), celah langsir di sisi luar, dan pintu bilik urut → bilik air (0.75 m). Dalam salinan walkthrough sahaja, pintu dibuka lebih luas (92° dan 85°) supaya laluan jelas.
- **Semakan tembus dinding:** setiap bingkai disemak dengan ray-cast antara kedudukan kamera berturutan, ditambah ruang bebas 0.12 m. Lihat `renders/walkthrough/semakan_laluan_kamera.txt`. Semua syot **OK**.
- **Potongan syot** digunakan apabila arah atau ruang bertukar (lobi → bilik urut → bilik air). Syot luas diberi 3–4 s sebelum close-up.
- **Jalur maklumat 120 px di bawah imej** memuatkan semua label Bahasa Melayu, senarai bernombor dan peta kecil **"Anda di sini"**. Label tidak menutup pintu atau perabot. Di dalam imej hanya ada bulatan nombor kecil pada objek, dan bulatan itu hanya dilukis jika objek benar-benar kelihatan (disemak dengan ray-cast).
- **Pelan dan aksonometri (S05)** dan **senja (S07)** disunting daripada render pegun beresolusi tinggi model induk. Teknik yang digunakan: zum perlahan, resapan bumbung → potongan, anak panah laluan beranimasi, dan resapan lampu padam → menyala.
- **Audio:** pratonton tanpa audio. Video difahami tanpa bunyi. Bunyi suasana taman boleh ditambah semasa render akhir jika diluluskan.

## 2b. Status pratonton (30.11.2026)
- `renders/walkthrough/ADT_Walkthrough_Pratonton_720p.mp4`: H.264, 1280×720, 25 fps, 2000 bingkai, 80.0 s, ±15 MB, tanpa audio.
- 1 110 bingkai 3D dirender (Cycles, 6 sampel + OIDN). Syot luaran dirender pada 25 fps; syot dalaman pada 12.5 fps dengan bingkai perantaraan dicampur. Segmen S05 dan S07 disunting daripada render pegun.
- Storyboard dan helaian dalaman dibina daripada bingkai video yang sama. Label, orientasi kiri/kanan, pintu, katil dan bilik air sepadan.
- Semakan laluan kamera selepas suntingan akhir: 17/17 syot OK (tiada tembus dinding, ruang bebas ≥ 0.12 m).
- Had pratonton: hingar dan kehalusan rendah pada sampel 6, sedikit kesan "ghosting" pada syot dalaman 12.5 fps, dan nada jingga pada close-up kayu. Semua ini akan diperbaiki dalam render akhir (48 sampel, 25 fps penuh).

## 2c. Kemas kini Versi 2 — Plan 2D Versi 1 (04.12.2026)
- Model induk dikemas kini: parkir 1 & 2 (2.5 × 5.0 m), tempat mandi berasingan (tempayan besar + paip, bumbung kecil), tangga belakang lobi, bilik air binaan simen atas tapak (+0.30) dengan 3 anak tangga naik ke bilik urut, takuk belakang lebih sempit.
- Syot baharu **S04e (00:44–00:48)**: lobi → tangga belakang → halaman → tempat mandi. Segmen pelan dipendekkan: S05a 00:48–00:53.2, S05b 00:53.2–00:59; anak panah keenam lobi → tempat mandi.
- Bingkai dirender semula bagi syot yang terkesan: S01, S02a–c, S03e, S04a, S04d, S04e, S06d. Syot bilik urut lain tidak berubah.
- Semakan laluan kamera: 18/18 syot OK.

## 3. Andaian dan cadangan konsep yang dipaparkan
- Semua pintu, perabot dan ukuran ialah **cadangan konsep / anggaran konsep**. Unit PDF **perlu disahkan** (ditafsir sebagai inci).
- Pratonton dirender pada 12.5 fps untuk syot dalaman (bingkai perantaraan dicampur) dan 6 sampel. Render akhir akan dibuat pada 25 fps penuh, 1080p dan sampel lebih tinggi.
- Lampu dalaman dalam salinan walkthrough dinaikkan (×1.8, 3300 K) supaya warna dan tekstur boleh dinilai. Dalam model induk, lampu kekal 2700 K.
- Pembetulan reka bentuk semasa produksi: lampu dinding lobi dialihkan dari bukaan pintu (y 3.0 m) ke y 2.55 m, dalam model induk dan salinan.
