"""Tangkapan skrin tapak beranotasi (nombor rujukan + anak panah + kapsyen) daripada foto & video sebenar.

Koordinat penanda dibaca secara visual daripada imej asal; label kiri/kanan menggunakan pandangan
"dari jalan utama menghadap ke dalam tanah". Semua kedudukan yang tidak pasti ditanda TBC.
  python site_screenshots.py  ->  ANJUNG_DANGAU_TERAPI/04_SITE_SCREENSHOTS/SS??_*.png
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "ANJUNG_DANGAU_TERAPI", "01_RAW_MATERIALS", "site_2026-12-04")
OUT = os.path.join(ROOT, "ANJUNG_DANGAU_TERAPI", "04_SITE_SCREENSHOTS")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RED, YEL, INK = (225, 40, 30), (255, 214, 0), (25, 25, 25)


def F(s, b=False):
    return ImageFont.truetype(FB if b else FR, s)


def frame(video, t, w=1280):
    p = tempfile.mktemp(suffix=".png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(RAW, video), "-frames:v", "1",
                    "-vf", f"scale={w}:-1:flags=lanczos", p], check=True)
    return Image.open(p).convert("RGB")


def photo(name):
    return Image.open(os.path.join(RAW, name)).convert("RGB")


def annotate(img, marks, title, source, notes):
    """marks: [(no, (x, y), (lx, ly), teks, tbc)] — titik objek, kedudukan label."""
    W, H = img.size
    pad = 230
    nl = len(marks)
    rows = (nl + 1) // 2
    cap_h = 70 + rows * 34 + 20 + 26 * len(notes)
    out = Image.new("RGB", (W, H + cap_h), "white")
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    for no, (x, y), (lx, ly), txt, tbc in marks:
        col = YEL if tbc else RED
        d.line([(lx, ly), (x, y)], fill=(0, 0, 0), width=6)
        d.line([(lx, ly), (x, y)], fill=col, width=3)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col, outline="black", width=2)
        r = 17
        d.ellipse([lx - r, ly - r, lx + r, ly + r], fill=col, outline="black", width=3)
        f = F(18, True)
        tw = d.textlength(str(no), font=f)
        d.text((lx - tw / 2, ly - 11), str(no), font=f, fill="black")
    y0 = H + 12
    d.text((16, y0), title, font=F(24, True), fill=INK)
    d.text((16, y0 + 32), source, font=F(15), fill=(90, 90, 90))
    for i, (no, _, _, txt, tbc) in enumerate(marks):
        cx = 16 + (i % 2) * (W // 2)
        cy = y0 + 66 + (i // 2) * 34
        col = YEL if tbc else RED
        d.ellipse([cx, cy, cx + 26, cy + 26], fill=col, outline="black", width=2)
        f = F(15, True)
        d.text((cx + 13 - d.textlength(str(no), font=f) / 2, cy + 4), str(no), font=f, fill="black")
        d.text((cx + 36, cy + 3), txt + ("  [TBC]" if tbc else ""), font=F(17), fill=INK)
    ny = y0 + 66 + rows * 34 + 8
    for n in notes:
        d.text((16, ny), n, font=F(16), fill=(60, 60, 60))
        ny += 26
    return out


def stack(*ims):
    W = max(i.width for i in ims)
    out = Image.new("RGB", (W, sum(i.height for i in ims)), "white")
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    return out


SHOTS = []


def ss(code, fname):
    def deco(fn):
        SHOTS.append((code, fname, fn))
        return fn
    return deco


@ss("SS01", "SS01_Dari_Jalan_Utama_Jambatan_Tembok")
def _():
    img = photo("G01_3.52.02.jpeg")
    m = [(1, (900, 552), (1000, 520), "Jalan utama berturap (asfalt)", False),
         (2, (600, 470), (560, 500), "Lintasan/jambatan konkrit di atas parit", False),
         (3, (420, 450), (330, 500), "Bebendul (kerb) konkrit tepi jambatan", False),
         (4, (150, 440), (90, 500), "Tebing/zon parit tepi jalan (berumput)", False),
         (5, (250, 340), (250, 250), "Tembok hadapan: panel konkrit pratuang bermotif", False),
         (6, (545, 320), (480, 230), "Tiang pintu pagar (kiri)", False),
         (7, (800, 320), (870, 230), "Tiang pintu pagar (kanan)", False),
         (8, (670, 380), (700, 300), "Bukaan pintu masuk — tiada daun pagar terpasang", False)]
    return annotate(img, m, "SS01 · Ketibaan dari jalan utama: jalan → jambatan → tembok & pintu masuk",
                    "Sumber: WhatsApp Image 2026-12-04 at 3.52.02 PM.jpeg (sama seperti video V1 t=0.0 s)",
                    ["Kamera di atas jalan utama, menghadap ke dalam tanah. Bukaan pintu kelihatan hampir di TENGAH tembok hadapan "
                     "(±5 panel di kiri, ≥5 panel di kanan).",
                     "Lebar jambatan & bukaan pintu dianggar visual ±3.5–4.5 m — TBC (perlu ukuran di tapak)."])


@ss("SS02", "SS02_Parit_Bawah_dan_Tepi_Jambatan")
def _():
    a = photo("G11_3.52.23_1.jpeg")
    b = photo("G12_3.52.23_2.jpeg")
    ma = [(1, (430, 330), (330, 420), "Parit berair bertakung, tumbuhan teratai", False),
          (2, (1100, 60), (1150, 160), "Jalan utama (asfalt) di sebelah parit", False),
          (3, (720, 160), (720, 250), "Bahu jalan berumput", False),
          (4, (90, 160), (120, 260), "Tebing tanah merah (sisi tapak)", False)]
    mb = [(5, (640, 330), (760, 420), "Parit bersambung di bawah lintasan", False),
          (6, (220, 530), (330, 470), "Tepi konkrit jambatan (latar depan)", False)]
    return stack(annotate(a, ma, "SS02 · Parit di sepanjang jalan utama dan di bawah jambatan",
                          "Sumber: WhatsApp Image 2026-12-04 at 3.52.23 PM (1).jpeg", []),
                 annotate(b, mb, "", "Sumber: WhatsApp Image 2026-12-04 at 3.52.23 PM (2).jpeg",
                          ["Air tenang & tumbuhan akuatik: aliran perlahan / bertakung semasa rakaman — TBC kedalaman, lebar, "
                           "arah aliran & pemilikan (JPS/PBT).",
                           "Jenis lintasan (papak di atas paip pembetung atau jambatan papak) tidak dapat disahkan dari foto — TBC."]))


@ss("SS03", "SS03_V1_Pergerakan_Kamera_Jalan_Utama")
def _():
    ims = [frame("V1_3.52.07.mp4", t, 640) for t in (0.0, 2.0, 4.0)]
    row = Image.new("RGB", (1920, ims[0].height), "white")
    for i, im in enumerate(ims):
        row.paste(im, (i * 640, 0))
    m = [(1, (320, 320), (230, 330), "t=0.0 s: kamera di jalan utama, jambatan di tengah", False),
         (2, (1210, 320), (1110, 340), "t=2.0 s: kamera beralih ke kanan", False),
         (3, (1880, 330), (1800, 300), "t=4.0 s: air parit kelihatan di kanan jambatan", False)]
    return annotate(row, m, "SS03 · Video V1 (4.3 s): rakaman dari jalan utama ke arah pintu masuk",
                    "Sumber: WhatsApp Video 2026-12-04 at 3.52.07 PM.mp4 — bingkai t=0.0, 2.0, 4.0 s",
                    ["Pergerakan: kamera berjalan/berpusing perlahan ke KANAN di sepanjang jalan; titik mula & akhir kedua-duanya "
                     "di jalan utama.", "Tiada percakapan yang boleh ditranskripsi."])


@ss("SS04", "SS04_V2_Ambang_Pintu_Masuk")
def _():
    img = frame("V2_3.52.15.mp4", 1.0, 1280)
    m = [(1, (90, 200), (200, 120), "Tiang pintu & tembok pratuang (kiri)", False),
         (2, (1220, 160), (1110, 110), "Tiang pintu (kanan)", False),
         (3, (640, 330), (640, 450), "Laluan tanah merah (kesan tayar)", False),
         (4, (420, 150), (420, 60), "Kumpulan lawatan tapak (skala ±1.7 m)", False)]
    return annotate(img, m, "SS04 · Video V2 t=1.0 s: dari ambang pintu masuk, menghadap ke dalam",
                    "Sumber: WhatsApp Video 2026-12-04 at 3.52.15 PM.mp4", [
                        "Selepas pintu: tanah telah dibersihkan (land clearing), tiada bangunan sedia ada kelihatan."])


@ss("SS05", "SS05_Pandangan_Balik_ke_Jalan_Utama")
def _():
    img = photo("G09_3.52.22_2.jpeg")
    m = [(1, (180, 360), (150, 260), "Tembok hadapan — bahagian KANAN tapak", False),
         (2, (412, 330), (390, 230), "Tiang pintu masuk", False),
         (3, (440, 352), (480, 440), "Kenderaan di jalan utama (melalui bukaan pintu)", False),
         (4, (585, 345), (600, 440), "Panel kayu pada tembok hadapan (bahagian kiri)", False),
         (5, (1000, 330), (1010, 240), "Dinding bata sempadan KIRI", False),
         (6, (612, 230), (700, 160), "Tiang/talian utiliti di luar tembok", True),
         (7, (298, 388), (240, 470), "Baldi hijau (rujukan silang dengan V2)", False)]
    return annotate(img, m, "SS05 · Pandangan dari dalam tapak ke arah jalan utama (orientasi kiri/kanan)",
                    "Sumber: WhatsApp Image 2026-12-04 at 3.52.22 PM (2).jpeg",
                    ["PENTING: kamera menghadap jalan utama — kiri foto = KANAN tapak, kanan foto = KIRI tapak "
                     "(dari jalan menghadap ke dalam).",
                     "Tembok hadapan = panel pratuang + satu panel kayu; sempadan sisi = dinding bata tanpa plaster."])


@ss("SS06", "SS06_Bucu_Hadapan_Kiri_Calon_Lokasi_Bangunan")
def _():
    img = photo("G10_3.52.23.jpeg")
    m = [(1, (55, 330), (110, 250), "Panel kayu pada tembok hadapan", False),
         (2, (190, 330), (240, 250), "Tembok hadapan pratuang", False),
         (3, (720, 320), (720, 230), "Dinding bata sempadan KIRI", False),
         (4, (668, 400), (560, 470), "Pemilik/rombongan menanda di bucu hadapan-kiri", True),
         (5, (900, 420), (1000, 480), "Kawasan rata dibersihkan — calon tapak bangunan urut", True)]
    return annotate(img, m, "SS06 · Bucu hadapan-kiri selepas tembok (calon kedudukan bangunan urut — TBC)",
                    "Sumber: WhatsApp Image 2026-12-04 at 3.52.23 PM.jpeg; juga video V2 t=11.5–12.9 s",
                    ["Kamera menghadap dinding sempadan KIRI; tembok hadapan berada di kiri foto (ke arah jalan).",
                     "Aktiviti rombongan di sini menunjukkan kawasan ini dibincangkan, tetapi kedudukan tepat bangunan belum disahkan."])


@ss("SS07", "SS07_Pokok_Besar_Bucu_Hadapan_Kiri")
def _():
    img = photo("G06_3.52.16_3.jpeg")
    m = [(1, (1050, 150), (950, 60), "Pokok matang besar (melepasi dinding)", False),
         (2, (720, 290), (720, 200), "Dinding bata sempadan KIRI", False),
         (3, (285, 300), (300, 200), "Panel kayu pada tembok hadapan", False),
         (4, (25, 300), (90, 200), "Kenderaan di luar (jalan utama)", False),
         (5, (180, 330), (180, 430), "Rombongan lawatan tapak", False)]
    return annotate(img, m, "SS07 · Pokok matang di bucu hadapan-kiri (perlu keputusan: kekal atau tidak)",
                    "Sumber: WhatsApp Image 2026-12-04 at 3.52.16 PM (3).jpeg; juga video V3 t=0.0 s",
                    ["Spesies, saiz kanopi & kedudukan batang dari sempadan — TBC."])


@ss("SS08", "SS08_Koridor_Tanah_Panjang_ke_Belakang")
def _():
    img = photo("G04_3.52.16_1.jpeg")
    m = [(1, (200, 390), (130, 470), "Dinding bata sempadan KIRI", False),
         (2, (1180, 390), (1200, 470), "Dinding bata sempadan KANAN", False),
         (3, (860, 395), (900, 480), "Paip pembetung konkrit (2) di atas tanah", False),
         (4, (470, 230), (380, 120), "Pokok matang dalam tapak", False),
         (5, (900, 220), (980, 120), "Pokok matang dalam tapak", False),
         (6, (700, 400), (640, 470), "Laluan tanah terus ke belakang tanah", False)]
    return annotate(img, m, "SS08 · Koridor tanah panjang & sempit, berdinding bata di kedua-dua sisi",
                    "Sumber: WhatsApp Image 2026-12-04 at 3.52.16 PM (1).jpeg; juga video V3 t=4.0–9.8 s",
                    ["Bentuk koridor ini selaras dengan nisbah tanah 95 : 970 (≈1 : 10).",
                     "Hanya bahagian hadapan tanah dirakam; keadaan bahagian tengah & belakang (±200 m+) belum dilihat."])


@ss("SS09", "SS09_V3_Laluan_Berair_Saliran")
def _():
    a = frame("V3_3.52.21.mp4", 4.75, 640)
    b = frame("V3_3.52.21.mp4", 7.0, 640)
    row = Image.new("RGB", (1280, a.height), "white")
    row.paste(a, (0, 0))
    row.paste(b, (640, 0))
    m = [(1, (70, 290), (150, 330), "Air bertakung dalam kesan tayar", False),
         (2, (1220, 290), (1120, 330), "Alur air di sepanjang laluan tanah", False),
         (3, (245, 135), (330, 60), "Paip pembetung konkrit", False),
         (4, (640 + 260, 240), (640 + 300, 140), "Pokok matang & dinding bata", False)]
    return annotate(row, m, "SS09 · Video V3: laluan tanah ke belakang dengan air bertakung",
                    "Sumber: WhatsApp Video 2026-12-04 at 3.52.21 PM.mp4 — bingkai t=4.75 s & 7.0 s",
                    ["Menunjukkan potensi masalah saliran permukaan / takungan air — tidak boleh dirumuskan sebagai paras banjir.",
                     "Perlu ukur aras & kajian saliran sebelum reka bentuk parkir, laluan & bangunan."])


@ss("SS10", "SS10_V2_Daun_Pagar_Lama_dan_Sisi_Kanan")
def _():
    img = frame("V2_3.52.15.mp4", 6.75, 1280)
    m = [(1, (1160, 300), (1080, 150), "Tiang pintu (dalam), sisi KANAN pintu", False),
         (2, (880, 520), (760, 600), "Daun pagar besi lama terbaring di tanah", False),
         (3, (650, 400), (560, 330), "Baldi hijau", False),
         (4, (400, 240), (330, 140), "Dinding bata sempadan KANAN", False)]
    return annotate(img, m, "SS10 · Video V2 t=6.75 s: kamera berpusing ke kanan, menghadap sempadan kanan",
                    "Sumber: WhatsApp Video 2026-12-04 at 3.52.15 PM.mp4",
                    ["V2 berpusing mengikut arah jam: ke dalam → sempadan kanan → ke arah jalan → bucu hadapan-kiri (t=12.5 s).",
                     "Daun pagar lama: mungkin untuk dipasang semula — TBC."])


def main():
    os.makedirs(OUT, exist_ok=True)
    for code, fname, fn in SHOTS:
        im = fn()
        im.save(os.path.join(OUT, fname + ".png"), optimize=True)
        print(code, im.size)


if __name__ == "__main__":
    main()
