"""Lakaran kefahaman tapak (draf untuk pengesahan pemilik) — BUKAN pelan ukur, BUKAN reka bentuk.

Kiri: keseluruhan lot pada nisbah 95 : 970 (1 : 10.21), unit diandaikan kaki (TBC).
Kanan: pembesaran bahagian hadapan (±0–60 m) yang kelihatan dalam foto/video 4.12.2026.
Kedudukan objek dalam arah ke dalam tanah ialah anggaran visual (tidak berskala) — ditanda TBC.
  python site_sketch.py -> ANJUNG_DANGAU_TERAPI/05_SITE_ANALYSIS/Lakaran_Kefahaman_Tapak_v0.png
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "ANJUNG_DANGAU_TERAPI", "05_SITE_ANALYSIS")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FT = 0.3048
LW, LL = 95 * FT, 970 * FT                     # 28.96 x 295.66 m (jika kaki)
PW, PH = 3508, 2480                             # A3 landskap @ 300 dpi
INK, GREY, RED, ORG, BLUE = (25, 25, 25), (120, 120, 120), (205, 35, 35), (230, 130, 0), (40, 110, 200)
BRICK, STONE, SOIL, GRASS, ROAD = (184, 92, 60), (150, 150, 145), (226, 196, 160), (190, 215, 160), (95, 95, 98)


def F(s, b=False):
    return ImageFont.truetype(FB if b else FR, int(s))


def dashed(d, p, q, col, w=4, dash=22, gap=14):
    L = math.dist(p, q)
    if L == 0:
        return
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = 0
    while t < L:
        b = min(L, t + dash)
        d.line([(p[0] + ux * t, p[1] + uy * t), (p[0] + ux * b, p[1] + uy * b)], fill=col, width=w)
        t += dash + gap


def dashed_rect(d, x0, y0, x1, y1, col, w=4):
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        dashed(d, p, q, col, w)


def hatch(d, x0, y0, x1, y1, col, step=26):
    for k in range(int(x0 - (y1 - y0)), int(x1), step):
        a = (max(x0, k), y1 - (max(x0, k) - k))
        b = (min(x1, k + (y1 - y0)), y1 - (min(x1, k + (y1 - y0)) - k))
        d.line([a, b], fill=col, width=2)


def tag(d, xy, txt, col=INK, size=30, bold=False, bg=(255, 255, 255), anchor="l"):
    f = F(size, bold)
    lines = txt.split("\n")
    w = max(d.textlength(t, font=f) for t in lines)
    h = size * 1.25 * len(lines)
    x, y = xy
    if anchor == "c":
        x -= w / 2
    if anchor == "r":
        x -= w
    if bg:
        d.rectangle([x - 8, y - 5, x + w + 8, y + h + 2], fill=bg)
    for i, t in enumerate(lines):
        d.text((x, y + i * size * 1.25), t, font=f, fill=col)


def num(d, xy, n, col):
    x, y = xy
    d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=col, outline="black", width=3)
    f = F(26, True)
    d.text((x - d.textlength(str(n), font=f) / 2, y - 16), str(n), font=f, fill="black" if col != INK else "white")


def arrow(d, p, q, col, w=5, head=26):
    d.line([p, q], fill=col, width=w)
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    d.polygon([q, (q[0] - head * math.cos(a - 0.45), q[1] - head * math.sin(a - 0.45)),
               (q[0] - head * math.cos(a + 0.45), q[1] - head * math.sin(a + 0.45))], fill=col)


def cam(d, xy, ang_deg, label, col=(120, 40, 160)):
    x, y = xy
    a = math.radians(ang_deg)
    d.polygon([(x, y), (x + 70 * math.cos(a - 0.4), y - 70 * math.sin(a - 0.4)),
               (x + 70 * math.cos(a + 0.4), y - 70 * math.sin(a + 0.4))], fill=col + (90,) if len(col) == 3 else col)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=col, outline="white", width=3)
    tag(d, (x + 16, y + 10), label, col=col, size=24, bold=True, bg=(255, 255, 255))


def main():
    img = Image.new("RGB", (PW, PH), "white")
    d = ImageDraw.Draw(img, "RGBA")
    # ---------------- tajuk
    d.rectangle([0, 0, PW, 150], fill=(36, 28, 24))
    d.text((70, 28), "ANJUNG DANGAU TERAPI — LAKARAN KEFAHAMAN TAPAK (v0)", font=F(56, True), fill="white")
    d.text((72, 98), "DRAF UNTUK PENGESAHAN PEMILIK · bukan pelan ukur · bukan reka bentuk · berdasarkan 3 video & 12 foto "
           "bertarikh 4.12.2026", font=F(30), fill=(240, 230, 212))
    # ---------------- panel kiri: keseluruhan lot (nisbah sebenar)
    top, bot = 300, PH - 430
    s1 = (bot - top) / LL                         # px per m
    lw = LW * s1
    lx0 = 260
    lx1 = lx0 + lw
    d.rectangle([lx0, top, lx1, bot], fill=(238, 238, 238), outline=INK, width=4)
    yfront = bot
    seg = 60 * s1
    d.rectangle([lx0, yfront - seg, lx1, yfront], fill=SOIL)
    hatch(d, lx0, top, lx1, yfront - seg, (170, 170, 170))
    d.rectangle([lx0 - 60, bot + 4, lx1 + 60, bot + 40], fill=ROAD)
    tag(d, ((lx0 + lx1) / 2, bot + 52), "JALAN UTAMA", size=26, bold=True, anchor="c")
    tag(d, (lx1 + 30, yfront - seg / 2 - 40), "Bahagian hadapan\nyang dirakam\n(±0–60 m, anggaran)\n→ lihat pembesaran", size=26)
    tag(d, (lx1 + 30, (top + yfront - seg) / 2 - 60), "Bahagian tengah &\nbelakang: TIADA\nfoto/video\n(keadaan belum\ndiketahui)", size=26,
        col=GREY)
    # dimensi
    d.line([(lx0 - 90, top), (lx0 - 90, bot)], fill=INK, width=3)
    for yy in (top, bot):
        d.line([(lx0 - 110, yy), (lx0 - 70, yy)], fill=INK, width=3)
    t = Image.new("RGBA", (900, 50), (255, 255, 255, 0))
    ImageDraw.Draw(t).text((0, 0), "970 (kaki?) ≈ 295.7 m — unit TBC", font=F(32, True), fill=INK)
    t = t.rotate(90, expand=True)
    img.paste(t, (int(lx0 - 150), int((top + bot) / 2 - 450)), t)
    d.line([(lx0, top - 50), (lx1, top - 50)], fill=INK, width=3)
    tag(d, ((lx0 + lx1) / 2, top - 105), "95 ≈ 29.0 m", size=28, bold=True, anchor="c", bg=None)
    tag(d, (90, bot + 100), "Keseluruhan lot — nisbah 1 : 10.21 (betul)\n92,150 kaki² ≈ 8,561 m² ≈ 2.12 ekar (jika kaki)", size=26)
    # ---------------- panel kanan: pembesaran hadapan (0–60 m), jalan di bawah
    s2 = 21.5                                     # px per m (lebar lot)
    X0 = 1400
    W2 = LW * s2                                  # 623 px
    X1 = X0 + W2
    yR1, yR0 = PH - 330, PH - 330 - 7 * s2        # jalan (lebar TBC, dilukis 7 m)
    yP1, yP0 = yR0, yR0 - 3.2 * s2                # parit (lebar TBC, dilukis 3.2 m)
    yW = yP0 - 0.8 * s2                           # tembok hadapan (sempadan hadapan, TBC)
    yTop = yW - 60 * s2                           # 60 m ke dalam -> melepasi kertas; dipotong
    yTop = max(yTop, 330)
    # jalan & parit (luar sempadan, lebar penuh panel)
    d.rectangle([X0 - 320, yR0, X1 + 320, yR1], fill=ROAD)
    for k in range(int(X0 - 320), int(X1 + 320), 120):
        d.line([(k, (yR0 + yR1) / 2), (k + 60, (yR0 + yR1) / 2)], fill="white", width=4)
    tag(d, (X1 + 330, yR0 + 40), "JALAN UTAMA (asfalt)\nlebar & nama jalan TBC", size=26, bold=True, col=INK)
    d.rectangle([X0 - 320, yP0, X1 + 320, yP1], fill=(150, 190, 225))
    d.rectangle([X0 - 320, yW, X1 + 320, yP0], fill=GRASS)
    tag(d, (X1 + 330, yP0 - 10), "PARIT tepi jalan (air bertakung,\nteratai) — lebar/kedalaman TBC", size=26, col=BLUE, bold=True)
    # tanah dalam sempadan
    d.rectangle([X0, yTop, X1, yW], fill=SOIL)
    cut = yW - 60 * s2
    hatch(d, X0, yTop, X1, cut, (200, 170, 130), step=30)
    tag(d, ((X0 + X1) / 2, yTop + 18), "↑ ±60–75 m: kabur/jauh dalam foto · ±220 m lagi tidak dirakam", size=24, col=GREY, anchor="c")
    # dinding bata sempadan sisi
    for x in (X0, X1):
        d.rectangle([x - 7, yTop, x + 7, yW], fill=BRICK)
        dashed(d, (x, yTop - 60), (x, yTop), BRICK, w=10)
    tag(d, (X0 - 300, yTop + 120), "Dinding bata\nsempadan KIRI\n(sedia ada)", size=26, col=BRICK, bold=True)
    tag(d, (X1 + 30, yTop + 120), "Dinding bata\nsempadan KANAN\n(sedia ada)", size=26, col=BRICK, bold=True)
    # tembok hadapan pratuang + pintu (bukaan hampir di tengah — TBC)
    gc = (X0 + X1) / 2
    gw = 4.5 * s2
    for a, b in ((X0, gc - gw / 2), (gc + gw / 2, X1)):
        d.rectangle([a, yW - 8, b, yW + 8], fill=STONE, outline=INK, width=2)
        k = a
        while k < b:
            d.line([(k, yW - 8), (k, yW + 8)], fill=INK, width=2)
            k += 2.4 * s2
    for x in (gc - gw / 2, gc + gw / 2):
        d.rectangle([x - 12, yW - 12, x + 12, yW + 12], fill="white", outline=INK, width=3)
    wp = X0 + 6 * s2
    d.rectangle([wp, yW - 9, wp + 2.4 * s2, yW + 9], fill=(150, 105, 60))
    # jambatan di atas parit, sejajar pintu
    bw = 4.0 * s2
    d.rectangle([gc - bw / 2, yP0 - 4, gc + bw / 2, yP1 + 4], fill=(205, 205, 200), outline=INK, width=3)
    for x in (gc - bw / 2, gc + bw / 2):
        d.line([(x, yP0), (x, yP1)], fill=INK, width=7)
    # laluan tanah ke dalam
    d.line([(gc, yW), (gc + 30, yW - 18 * s2), (gc + 10, yW - 40 * s2), (gc + 30, yTop)], fill=(160, 115, 75), width=26)
    for yy in (yW - 30 * s2, yW - 34 * s2, yW - 37 * s2):
        d.ellipse([gc - 10, yy - 12, gc + 50, yy + 12], fill=(110, 150, 200, 200))
    # pokok matang (dalam tapak)
    trees = [(X0 + 3.5 * s2, yW - 14 * s2), (X0 + 4 * s2, yW - 26 * s2), (X1 - 6 * s2, yW - 22 * s2),
             (X1 - 4 * s2, yW - 33 * s2), (X0 + 8 * s2, yW - 36 * s2)]
    for x, y in trees:
        d.ellipse([x - 55, y - 55, x + 55, y + 55], fill=(80, 140, 70, 150), outline=(40, 90, 40), width=3)
    # pokok besar bucu hadapan-kiri (dalam/luar sempadan TBC)
    tx, ty = X0 - 1 * s2, yW - 4 * s2
    d.ellipse([tx - 110, ty - 110, tx + 110, ty + 110], fill=(60, 120, 55, 120), outline=ORG, width=5)
    # paip pembetung
    px, py = X1 - 4 * s2, yW - 28 * s2
    for k in (0, 1):
        d.rectangle([px - 25 + k * 34, py - 18, px + 5 + k * 34, py + 18], fill=(200, 200, 195), outline=INK, width=2)
    # daun pagar lama & baldi (sisi kanan pintu)
    gx, gy = gc + gw / 2 + 2.5 * s2, yW - 3 * s2
    d.rectangle([gx, gy - 14, gx + 2.6 * s2, gy + 14], fill=(120, 70, 40), outline=INK, width=2)
    # tiang utiliti di luar tembok (TBC)
    ux, uy = X0 + 9 * s2, yW + 0.45 * s2
    d.ellipse([ux - 11, uy - 11, ux + 11, uy + 11], fill=ORG, outline=INK, width=2)
    # calon kedudukan bangunan urut (arahan pemilik) — zon sahaja, saiz/kedudukan TBC
    bx0, bx1 = X0 + 1.0 * s2, gc - gw / 2 - 1.0 * s2
    by1, by0 = yW - 2.5 * s2, yW - 16 * s2
    d.rectangle([bx0, by0, bx1, by1], fill=(205, 35, 35, 40))
    dashed_rect(d, bx0, by0, bx1, by1, RED, w=5)
    tag(d, (X0 - 560, by0 - 40),
        "ZON CALON BANGUNAN URUT\n(kiri selepas tembok —\narahan pemilik)\nkedudukan & saiz TBC", size=26, col=RED, bold=True)
    arrow(d, (X0 - 230, by0 + 120), (bx0 + 20, by0 + 60), RED, 4, 20)
    # aliran pemilik (merah) jalan -> kiri? -> jambatan -> tembok -> bangunan kiri
    arrow(d, (X1 + 280, (yR0 + yR1) / 2), (gc + 40, (yR0 + yR1) / 2), RED, 6)
    arrow(d, (gc, (yR0 + yR1) / 2 - 10), (gc, yP0 - 10), RED, 6)
    arrow(d, (gc, yW - 20), (gc - 40, yW - 3 * s2), RED, 6)
    arrow(d, (gc - 40, yW - 3 * s2), (bx1 - 20, (by0 + by1) / 2 + 60), RED, 6)
    tag(d, (X1 + 290, (yR0 + yR1) / 2 - 70), "arah datang? (TBC)", col=RED, size=24, bold=True)
    # kamera
    cam(d, (gc + 1.5 * s2, (yR0 + yR1) / 2 + 30), 90, "V1 · SS01", (120, 40, 160))
    cam(d, (gc, yW - 1.2 * s2), 90, "V2 mula ↻ (ikut jam)", (120, 40, 160))
    cam(d, (X0 + 11 * s2, yW - 9 * s2), 270, "V3 mula ↺", (120, 40, 160))
    cam(d, (X0 + 14 * s2, yW - 12 * s2), 120, "SS06", (120, 40, 160))
    cam(d, (gc + 3 * s2, yW - 16 * s2), 270, "SS05", (120, 40, 160))
    cam(d, (gc + 2 * s2, yW - 19 * s2), 90, "SS08", (120, 40, 160))
    # nombor rujukan
    refs = [(1, (X0 - 230, (yR0 + yR1) / 2), INK), (2, (gc + bw / 2 + 40, (yP0 + yP1) / 2), (255, 255, 255)),
            (3, (X0 + 2 * s2, yW + 30), (255, 255, 255)), (4, (gc, yW + 40), (255, 255, 255)),
            (5, (wp + 1.2 * s2, yW + 40), (255, 214, 0)), (6, (ux + 40, uy + 25), (255, 214, 0)),
            (7, (tx - 150, ty + 60), (255, 214, 0)), (8, (px + 70, py), (255, 255, 255)),
            (9, (gx + 2.6 * s2 + 40, gy), (255, 255, 255)), (10, (gc + 90, yW - 34 * s2), (255, 255, 255)),
            (11, (bx0 + 30, by0 + 30), (255, 214, 0))]
    for n, xy, col in refs:
        num(d, xy, n, col)
    # dimensi lebar
    d.line([(X0, yTop - 70), (X1, yTop - 70)], fill=INK, width=3)
    for x in (X0, X1):
        d.line([(x, yTop - 90), (x, yTop - 50)], fill=INK, width=3)
    tag(d, ((X0 + X1) / 2, yTop - 128), "lebar lot 95 ≈ 29.0 m (unit TBC)", size=26, bold=True, anchor="c", bg=None)
    tag(d, (X0 - 560, yTop - 200), "PEMBESARAN HADAPAN ±0–75 m (pandangan atas)", size=32, bold=True, bg=None)
    # ---------------- senarai rujukan & legenda (lajur kanan)
    LX = 2620
    y = 230
    d.text((LX, y), "RUJUKAN", font=F(34, True), fill=INK)
    y += 60
    items = ["1  Jalan utama berturap — SS01, V1",
             "2  Jambatan / lintasan konkrit di atas parit — SS01–SS03",
             "3  Tembok hadapan: panel konkrit pratuang bermotif — SS01, SS05",
             "4  Pintu masuk: 2 tiang, tiada daun pagar — SS01, SS04",
             "5  Panel kayu pada tembok (sisi kiri) — SS05–SS07 [TBC]",
             "6  Tiang / talian utiliti di luar tembok — SS05 [TBC]",
             "7  Pokok besar bucu hadapan-kiri — SS07 [TBC dalam/luar lot]",
             "8  2 paip pembetung konkrit (lepas) — SS08, SS09",
             "9  Daun pagar besi lama di tanah — SS10",
             "10 Laluan tanah + air bertakung — SS09",
             "11 Zon calon bangunan urut (kiri) — SS06 [TBC]"]
    for it in items:
        d.text((LX, y), it, font=F(25), fill=INK)
        y += 42
    y += 30
    d.text((LX, y), "LEGENDA", font=F(34, True), fill=INK)
    y += 60
    leg = [((50, 50, 50), "solid", "Sedia ada — dilihat dalam foto/video"),
           (ORG, "dash", "Sedia ada — kedudukan/ukuran TBC"),
           (RED, "dash", "Arahan/rancangan pemilik (belum dibina)"),
           ((170, 170, 170), "hatch", "Tiada data / belum dilihat"),
           (BLUE, "solid", "Air / parit"),
           ((120, 40, 160), "cam", "Kedudukan & arah kamera (anggaran)")]
    for col, kind, txt in leg:
        if kind == "solid":
            d.rectangle([LX, y + 6, LX + 70, y + 30], fill=col)
        elif kind == "dash":
            dashed(d, (LX, y + 18), (LX + 70, y + 18), col, w=6, dash=16, gap=10)
        elif kind == "hatch":
            d.rectangle([LX, y + 4, LX + 70, y + 32], outline=col, width=2)
            hatch(d, LX, y + 4, LX + 70, y + 32, col, step=12)
        else:
            cam(d, (LX + 20, y + 18), 0, "", col)
        d.text((LX + 95, y + 2), txt, font=F(25), fill=INK)
        y += 46
    y += 30
    notes = ["CATATAN PENTING",
             "• Utara BELUM disahkan — tiada anak panah utara.",
             "• Kiri/kanan = dari jalan utama menghadap ke dalam.",
             "• Hanya lebar & panjang lot berskala (unit TBC).",
             "  Kedudukan objek ke dalam tanah = anggaran visual.",
             "• Lebar jalan, parit, jambatan & pintu: TBC.",
             "• Tiada aras/topografi — tidak direka.",
             "• Bukaan pintu kelihatan hampir di TENGAH",
             "  tembok hadapan; 'jalan masuk sebelah kiri'",
             "  perlu dijelaskan (Soalan S1)."]
    for i, t in enumerate(notes):
        d.text((LX, y), t, font=F(25, i == 0), fill=RED if i == 0 else INK)
        y += 40
    # kaki
    d.line([(70, PH - 120), (PW - 70, PH - 120)], fill=INK, width=3)
    d.text((70, PH - 100), "STATUS: KONSEP — UNTUK SEMAKAN SAHAJA · NOT FOR CONSTRUCTION · Rev 0 · 05.12.2026 · "
           "Rujukan: Drive folder projek (3 video, 12 foto unik, Dangau Urut.pdf, Plan 2D Versi 1.pdf)",
           font=F(26), fill=GREY)
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, "Lakaran_Kefahaman_Tapak_v0.png"), optimize=True)
    print("ok")


if __name__ == "__main__":
    main()
