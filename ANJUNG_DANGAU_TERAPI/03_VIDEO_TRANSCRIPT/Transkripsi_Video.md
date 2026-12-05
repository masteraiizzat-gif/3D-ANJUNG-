# Transkripsi video tapak (04.12.2026)

**Kesimpulan: tiada percakapan yang boleh ditranskripsi dalam ketiga-tiga video. Tiada teks direka.**

## Kaedah
- Audio diekstrak dengan FFmpeg (16 kHz mono).
- Dijalankan melalui `faster-whisper`, model *small* (int8, CPU), beam 5, dua kali: bahasa = Melayu, dan pengesanan automatik.
- Paras audio (FFmpeg `volumedetect`): V1 purata −39.9 dB, V2 −31.7 dB, V3 −33.2 dB. Puncak −2 hingga −7 dB (kemungkinan bunyi angin atau sentuhan mikrofon).

## Output mentah (seadanya)
| Video | Tempoh | Mod Melayu | Mod automatik | Tafsiran |
|---|---|---|---|---|
| V1 (3.52.07 PM) | 4.3 s | [0.0–4.0] "Terima kasih kerana menonton." (no_speech 0.59) | Aksara rawak, bahasa "nn" p=0.38 | Halusinasi — tiada ucapan |
| V2 (3.52.15 PM) | 12.9 s | [0.0–13.0] "Terima kasih kerana menonton." (no_speech 0.48) | Aksara rawak, "nn" p=0.30 | Halusinasi — tiada ucapan |
| V3 (3.52.21 PM) | 9.9 s | [0.0–10.0] "Terima kasih kerana menonton." (no_speech 0.51) | Teks tidak bermakna, "jw" p=0.29 | Halusinasi — tiada ucapan |

"Terima kasih kerana menonton" ialah frasa halusinasi Whisper yang terkenal pada audio tanpa ucapan, kerana ia dilatih dengan sari kata video. Ayat yang sama muncul pada ketiga-tiga klip dan meliputi seluruh tempoh, jadi ia **bukan** transkripsi.

## Cadangan
Jika ada penerangan lisan pemilik, sila hantar fail asal (bukan versi WhatsApp), nota suara, atau ringkasan bertulis.
