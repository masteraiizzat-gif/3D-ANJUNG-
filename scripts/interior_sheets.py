"""Tiga helaian reka bentuk dalaman (A4 landskap, 300 dpi) -> renders/walkthrough/Helaian_Reka_Bentuk_Dalaman.pdf

Semua imej daripada model induk / salinan walkthrough; label & orientasi sepadan dengan video (wt_shots.py).
  python interior_sheets.py [--draf]
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt_shots import SHOTS, A, FPS, Y1, Y2, ZF  # noqa
import compose_walkthrough as cw  # noqa

ROOT = cw.ROOT
WT = cw.WT
MEN = os.path.join(ROOT, "renders", "_mentah")
DRAF = "--draf" in sys.argv
PW, PH = 3508, 2480
INK, ACC, GREY, TEAL = (34, 28, 24), (150, 62, 36), (115, 110, 105), (0, 128, 128)
FB, FR = cw.FB, cw.FR
XW, XL, XC, TW, TB = 4.2926, 1.2235, 2.758, 0.10, 0.115


def F(sz, b=False):
    return ImageFont.truetype(FB if b else FR, int(sz))


def page_base(num, title, sub):
    pg = Image.new("RGB", (PW, PH), "white")
    d = ImageDraw.Draw(pg)
    d.rectangle([0, 0, PW, 210], fill=(36, 28, 24))
    d.text((90, 42), f"{num} · {title}", font=F(70, True), fill="white")
    d.text((92, 132), sub, font=F(34), fill=(240, 230, 212))
    d.text((PW - 1180, 50), "ANJUNG DANGAU TERAPI", font=F(56, True), fill=(196, 110, 70))
    d.text((PW - 1180, 126), "Batu Putih, Batu Pahat, Johor · Helaian reka bentuk dalaman", font=F(30), fill=(240, 230, 212))
    d.line([(90, PH - 150), (PW - 90, PH - 150)], fill=INK, width=4)
    d.text((90, PH - 128), "KONSEP REKA BENTUK AWAL" + ("  —  DRAF UNTUK SEMAKAN" if DRAF else ""), font=F(40, True), fill=ACC)
    d.text((90, PH - 72), "Perabot, pintu & ukuran ialah cadangan / anggaran konsep — perlu disahkan. Rujukan: Dangau Urut.pdf; "
           "model: Anjung_Dangau_Terapi.blend; video: ADT_Walkthrough (label & orientasi sepadan).", font=F(27), fill=GREY)
    d.text((PW - 760, PH - 128), f"Halaman {num} / 3   ·   04.12.2026 (Versi 2)", font=F(30), fill=INK)
    return pg, d


def wrap(d, xy, text, font, fill, width, lh=1.3):
    x, y = xy
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) > width and line:
                d.text((x, y), line, font=font, fill=fill)
                y += font.size * lh
                line = w
            else:
                line = t
        d.text((x, y), line, font=font, fill=fill)
        y += font.size * lh
    return y


def boxed(pg, d, im, x, y, w, h, caption=None, cover=True):
    im = im.copy()
    s = (max if cover else min)(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    ox, oy = (im.width - w) // 2, (im.height - h) // 2
    if cover:
        im = im.crop((ox, oy, ox + w, oy + h))
        pg.paste(im, (x, y))
    else:
        pg.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
    d.rectangle([x, y, x + w, y + h], outline=(170, 160, 150), width=3)
    if caption:
        d.rectangle([x, y + h - 62, x + d.textlength(caption, font=F(34, True)) + 40, y + h], fill=(36, 28, 24))
        d.text((x + 20, y + h - 54), caption, font=F(34, True), fill="white")


def frame_img(shot_id, which="mid"):
    """Bingkai video (frames_raw) atau gambar storyboard bagi syot."""
    s = next(x for x in SHOTS if x["id"] == shot_id)
    sb = os.path.join(WT, "storyboard_raw", f"{shot_id}.png")
    m0 = json.load(open(sb.replace(".png", ".json")))
    p = os.path.join(cw.RAW, f"{m0['frame']:04d}.png")
    if not (os.path.exists(p) and os.path.exists(p.replace(".png", ".json"))):
        p = sb
    return Image.open(p).convert("RGB"), json.load(open(p.replace(".png", ".json")))


def crop_anchor(im, m, key, w, h, zoom=1.0):
    ax, ay = m["anchors"][key][:2]
    cwid, chei = int(im.width / zoom), int(im.width / zoom * h / w)
    x0 = int(min(max(0, ax - cwid / 2), im.width - cwid))
    y0 = int(min(max(0, ay - chei / 2), im.height - chei))
    return im.crop((x0, y0, x0 + cwid, y0 + chei))


# ------------------------------------------------------------------ pelan asas
def plan_img(x0, x1, y0, y1, scale_to_w):
    im, ext = cw.plan_crop(x0, x1, y0, y1)
    s = scale_to_w / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

    def P(x, y):
        return ((x - ext[0]) / (ext[1] - ext[0]) * im.width, (ext[3] - y) / (ext[3] - ext[2]) * im.height)
    return im, P, s * cw.plan_base()["ppm"]


def arrow(d, a, b, col, w, head=26):
    d.line([a, b], fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45)),
               (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))], fill=col)


def label(d, xy, text, size=36, bold=True, fill=INK, bg=(255, 255, 255)):
    f = F(size, bold)
    lines = text.split("\n")
    w = max(d.textlength(t, font=f) for t in lines)
    h = size * 1.25 * len(lines)
    x, y = xy[0] - w / 2, xy[1] - h / 2
    d.rectangle([x - 12, y - 8, x + w + 12, y + h + 4], fill=bg, outline=INK, width=2)
    for i, t in enumerate(lines):
        d.text((x + (w - d.textlength(t, font=f)) / 2, y + i * size * 1.25), t, font=f, fill=fill)


DOORS = {  # engsel, lebar, sudut tertutup, arah buka (sama seperti model induk)
    "Lobi → BU1": ((-XL, 3.52), 0.75, -90, -1), "Lobi → BU2": ((XL, 3.52), 0.75, -90, 1),
    "BU1 → BA1": ((-4.05, Y1 - TB / 2 - 0.03), 0.74, 0, -1), "BU2 → BA2": ((4.05, Y1 - TB / 2 - 0.03), 0.74, 180, 1),
}


def draw_doors(d, P, ppm):
    for nm, ((hx, hy), w, base, sg) in DOORS.items():
        pts = [P(hx + w * math.cos(math.radians(base + sg * a)), hy + w * math.sin(math.radians(base + sg * a)))
               for a in range(0, 91, 5)]
        d.line(pts, fill=ACC, width=4)
        d.line([P(hx, hy), pts[-1]], fill=ACC, width=9)


def page1():
    pg, d = page_base(1, "SUSUN ATUR & LALUAN PELANGGAN",
                      "Pelan lantai berperabot · arah bukaan pintu · lima ruang · arah pandangan kamera video · laluan ke setiap sayap")
    im, P, ppm = plan_img(-7.7, 7.7, -2.0, 8.7, 2250)
    pg.paste(im, (90, 260))
    d2 = ImageDraw.Draw(pg)
    Q = lambda x, y: (P(x, y)[0] + 90, P(x, y)[1] + 260)
    draw_doors(d2, Q, ppm)
    for (fa, fb, pts) in cw.PATHS:
        pp = [Q(*p) for p in pts]
        d2.line(pp, fill=TEAL, width=10, joint="curve")
        arrow(d2, pp[-2], pp[-1], TEAL, 10, 40)
    for t, (x, y), sub in (("LOBI", (0, 2.95), "≈ 2.45 × 3.66 m"), ("BILIK URUT 1", (-3.35, 0.42), "≈ 3.07 × 3.66 m"),
                           ("BILIK URUT 2", (3.35, 0.42), "≈ 3.07 × 3.66 m"), ("BILIK AIR 1", (-2.3, 4.85), "≈ 3.55 × 1.83 m, +0.30"),
                           ("BILIK AIR 2", (2.3, 4.85), "≈ 3.55 × 1.83 m, +0.30"), ("TEMPAT MANDI", (5.45, 8.62), "tempayan + paip"),
                           ("PARKING 1", (-6.14, 0.3), "2.5 × 5.0 m"), ("PARKING 2", (6.14, 0.3), "2.5 × 5.0 m")):
        label(d2, Q(x, y), f"{t}\n{sub}", size=30)
    # arah pandangan kamera video
    cams = ["S02a", "S02b", "S03b", "S03e", "S04a", "S04c", "S04d", "S04e", "S06c"]
    for sid in cams:
        s = next(x for x in SHOTS if x["id"] == sid)
        f, p, t = s["keys"][-1]
        a = Q(p[0], p[1])
        ang = math.atan2(-(t[1] - p[1]), t[0] - p[0])
        L = 95
        b = (a[0] + L * math.cos(ang), a[1] + L * math.sin(ang))
        arrow(d2, a, b, (230, 60, 40), 7, 30)
        d2.ellipse([a[0] - 13, a[1] - 13, a[0] + 13, a[1] + 13], fill="white", outline=(230, 60, 40), width=5)
        tx = a[0] - 70 if math.cos(ang) > 0.3 else a[0] + 16
        d2.rectangle([tx - 4, a[1] + 16, tx + d2.textlength(sid, font=F(28, True)) + 4, a[1] + 50], fill="white")
        d2.text((tx, a[1] + 16), sid, font=F(28, True), fill=(200, 40, 30))
    for nm, ((hx, hy), *_r) in DOORS.items():
        x, y = Q(hx, hy)
        tx = x + (14 if hx > 0 else -14 - d2.textlength(nm, font=F(26, True)))
        d2.rectangle([tx - 4, y + 34, tx + d2.textlength(nm, font=F(26, True)) + 4, y + 66], fill="white")
        d2.text((tx, y + 34), nm, font=F(26, True), fill=ACC)
    # lajur kanan
    x0, w = 2440, PW - 2440 - 90
    y = 280
    d.text((x0, y), "PETUNJUK", font=F(44, True), fill=INK)
    y += 80
    d.line([(x0, y + 18), (x0 + 120, y + 18)], fill=TEAL, width=10)
    y = wrap(d, (x0 + 150, y), "Laluan pelanggan: tangga → lobi → bilik urut → bilik air (sama seperti video 00:08–00:48, termasuk laluan belakang ke tempat mandi)",
             F(30), INK, w - 150) + 20
    d.line([(x0, y + 18), (x0 + 120, y + 18)], fill=ACC, width=9)
    y = wrap(d, (x0 + 150, y), "Pintu & ayunan 90° (cadangan konsep)", F(30), INK, w - 150) + 20
    arrow(d, (x0 + 14, y + 30), (x0 + 120, y + 30), (230, 60, 40), 7, 30)
    d.ellipse([x0, y + 17, x0 + 26, y + 43], fill="white", outline=(230, 60, 40), width=5)
    y = wrap(d, (x0 + 150, y), "Kedudukan & arah pandangan kamera video (kod syot = storyboard)", F(30), INK, w - 150) + 40
    d.text((x0, y), "RUANG (kiri/kanan dari hadapan)", font=F(38, True), fill=INK)
    y += 66
    rows = ["Lobi — tengah, tangga 5 aras naik × 152 mm terbenam", "Bilik Urut 1 — kiri; 1 katil", "Bilik Urut 2 — kanan; 1 katil",
            "Bilik Air 1/2 — di belakang bilik urut; simen atas tapak (+0.30), 3 anak tangga naik ke bilik urut",
            "Tangga belakang lobi → takuk → halaman belakang",
            "Tempat Mandi — pondok berasingan, tempayan besar + paip, bumbung kecil",
            "Parking 1 (kiri) & 2 (kanan) — 2.5 × 5.0 m, kereta masuk lurus dari hadapan"]
    for r in rows:
        y = wrap(d, (x0, y), "• " + r, F(30), INK, w) + 6
    y += 30
    d.text((x0, y), "PINTU (cadangan konsep)", font=F(38, True), fill=INK)
    y += 66
    for r in ["Lobi → Bilik Urut 1/2: 0.76 × 2.04 m, di belakang dinding sisi lobi, buka ke dalam bilik",
              "Bilik Urut → Bilik Air: 0.75 × 2.00 m, bucu luar dinding sekatan, buka ke bilik urut",
              "Lobi: hadapan terbuka (anjung) dengan langsir krim diikat pada tiang"]:
        y = wrap(d, (x0, y), "• " + r, F(30), INK, w) + 6
    y += 30
    d.text((x0, y), "LAPISAN PRIVASI", font=F(38, True), fill=INK)
    y += 66
    for r in ["1  Pintu panel kayu", "2  Skrin lipat anyaman buluh di belakang pintu", "3  Langsir linen pada landasan siling",
              "4  Katil di zon hadapan, terlindung dari lobi & tangga", "5  Fasad: panel berbilah, panel penuh, kaca kabur + langsir"]:
        y = wrap(d, (x0, y), r, F(30), INK, w) + 4
    y += 30
    wrap(d, (x0, y), "Ukuran: anggaran konsep (angka PDF tanpa unit, ditafsir inci) — PERLU DISAHKAN.", F(30, True), ACC, w)
    return pg


def page2():
    pg, d = page_base(2, "LOBI & KEDUA-DUA BILIK URUT",
                      "Render luas setiap ruang · perincian panel privasi, rak kasut, troli minyak, penyangkut & simpanan tuala · ruang kerja terapis")
    lobi = Image.open(os.path.join(MEN, "B1_Dalam_Lobi.png")).convert("RGB")
    bu1, m1 = frame_img("S03b")
    bu2, m2 = frame_img("S04c")
    W3 = (PW - 180 - 60) // 3
    for i, (im, cap) in enumerate(((lobi, "LOBI — dari pintu masuk"), (bu1, "BILIK URUT 1 (kiri)"), (bu2, "BILIK URUT 2 (kanan)"))):
        boxed(pg, d, im, 90 + i * (W3 + 30), 250, W3, 640, cap)
    # gambar rajah ruang kerja terapis (pelan BU1 diperbesar)
    im, P, ppm = plan_img(-4.45, -1.05, -0.15, 3.85, 900)
    yb = 960
    pg.paste(im, (90, yb))
    d2 = ImageDraw.Draw(pg)
    Q = lambda x, y: (P(x, y)[0] + 90, P(x, y)[1] + yb)
    ix0, ix1 = -(XW - TW / 2), -(XL + TW / 2)
    bx0, bx1, by0, by1 = -(1.2735 + 1.88), -(1.2735 + 1.13), 0.70, 2.60

    def dimline(a, b, txt, off=(0, 0)):
        pa, pb = Q(*a), Q(*b)
        pa, pb = (pa[0] + off[0], pa[1] + off[1]), (pb[0] + off[0], pb[1] + off[1])
        d2.line([pa, pb], fill=(200, 30, 30), width=5)
        for p in (pa, pb):
            d2.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=(200, 30, 30))
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        tw = d2.textlength(txt, font=F(28, True))
        d2.rectangle([mx - tw / 2 - 8, my - 22, mx + tw / 2 + 8, my + 18], fill="white")
        d2.text((mx - tw / 2, my - 20), txt, font=F(28, True), fill=(200, 30, 30))
    dimline((ix0, 1.65), (bx0, 1.65), f"{bx0 - ix0:.2f} m")
    dimline((bx1, 1.30), (ix1, 1.30), f"{ix1 - bx1:.2f} m")
    dimline(((bx0 + bx1) / 2, 0.05), ((bx0 + bx1) / 2, by0), f"{by0 - 0.05:.2f} m")
    dimline((-3.4, 2.82), (-3.4, Y1 - TB / 2), f"{Y1 - TB / 2 - 2.82:.2f} m")
    label(d2, Q((bx0 + bx1) / 2, 1.65), "KATIL\n0.75 × 1.90", size=28)
    yy = wrap(d, (90, yb + im.height + 14), "Ruang kerja terapis — Bilik Urut 1 (Bilik Urut 2 cerminan)", F(30, True), INK, 900)
    wrap(d, (90, yy + 4), "Sisi katil ≈ 1.1 m, kepala ≈ 0.65 m, zon masuk di belakang langsir ≈ 0.8 m. "
         "Ukuran: ANGGARAN KONSEP — perlu disahkan.", F(26), GREY, 900)
    # perincian
    s02b, mb = frame_img("S02b")
    s03a, ma = frame_img("S03a")
    s03c, mc = frame_img("S03c")
    s06c, mt = frame_img("S06c")
    s06b, mbb = frame_img("S06b")
    det = [(s03c, "Panel privasi: skrin anyaman buluh"), (s06b, "Langsir linen krim (landasan siling)"),
           (crop_anchor(s02b, mb, "rak_kasut", 4, 3, 2.2), "Rak kasut di sisi tangga"),
           (crop_anchor(bu1, m1, "troli_bu1", 4, 3, 2.4), "Troli minyak 2 tingkat"),
           (crop_anchor(s03a, ma, "penyangkut_bu1", 4, 3, 1.6), "Penyangkut & bangku pelanggan"),
           (s06c, "Simpanan tuala: rak kayu terbuka")]
    gx, gy = 1100, 960
    gw = (PW - gx - 90 - 2 * 30) // 3
    gh = 560
    for i, (im2, cap) in enumerate(det):
        boxed(pg, d, im2, gx + (i % 3) * (gw + 30), gy + (i // 3) * (gh + 40), gw, gh, cap)
    return pg


def page3():
    pg, d = page_base(3, "BILIK AIR, BAHAN & PENCAHAYAAN",
                      "Pandangan kedua-dua bilik air · besen, tandas, ruang mandi & pengudaraan · palet kemasan · titik lampu · perkara untuk disahkan")
    ba1, _ = frame_img("S03e")
    ba2, _ = frame_img("S04d")
    boxed(pg, d, ba1, 90, 250, 1240, 560, "BILIK AIR 1 (kiri)")
    boxed(pg, d, ba2, 1360, 250, 1240, 560, "BILIK AIR 2 (kanan)")
    # pelan bilik air 1 diperbesar dengan label & pengudaraan
    im, P, ppm = plan_img(-4.45, -0.45, 3.35, 5.75, 790)
    pg.paste(im, (2628, 250))
    d2 = ImageDraw.Draw(pg)
    Q = lambda x, y: (P(x, y)[0] + 2628, P(x, y)[1] + 250)
    for t, (x, y) in (("Besen", (-3.65, 5.05)), ("Tandas", (-2.75, 4.85)), ("Ruang\nmandi", (-1.45, 4.65)),
                      ("Pintu + 3 anak\ntangga simen", (-3.68, 4.10)), ("Perangkap", (-1.50, 3.90))):
        label(d2, Q(x, y), t, size=24)
    for (a, b) in (((-2.85, Y2 - 0.25), (-2.85, Y2 + 0.25)), ((-4.0, 4.6), (-4.55, 4.6)), ((-1.05, 4.9), (-0.55, 4.9))):
        arrow(d2, Q(*a), Q(*b), (40, 120, 200), 6, 24)
    d.text((2628, 250 + im.height + 10), "Pelan Bilik Air 1 (Bilik Air 2 cerminan)", font=F(26, True), fill=INK)
    wrap(d, (2628, 250 + im.height + 48), "Biru: bilah udara silang (belakang, sisi luar, sisi taman) + kipas ekzos siling. "
         "Binaan simen atas tapak (+0.30), naik 3 anak tangga ke bilik urut (+0.76). Jubin kasar, perangkap di ruang mandi. "
         "Susun atur cadangan — perlu disahkan.", F(22), GREY, 790)
    # palet kemasan
    y0 = 1060
    d.text((90, y0), "PALET KEMASAN (cadangan)", font=F(40, True), fill=INK)
    tex = os.path.join(ROOT, "textures")
    sw = [("T_Kayu_Ira_BC.png", (0.52, 0.36, 0.27), "Kayu struktur & bingkai", "coklat gelap, minyak"),
          ("T_Kayu_Papan_BC.png", (0.78, 0.55, 0.40), "Papan dinding", "kayu keras mendatar"),
          ("T_Kayu_Papan_BC.png", (0.62, 0.36, 0.26), "Lantai kayu", "merah gelap, salutan"),
          ("T_Kayu_Ira_BC.png", (0.95, 0.74, 0.55), "Kasau & perabot", "madu hangat"),
          ("T_Anyaman_Buluh_BC.png", (1.0, 0.92, 0.80), "Anyaman buluh", "kelarai: skrin, siling"),
          ("T_Kain_Linen_BC.png", (0.93, 0.89, 0.80), "Kain linen krim", "langsir, cadar"),
          ("T_Genting_BC.png", (1.0, 0.97, 0.95), "Genting terracotta", "bumbung pelana"),
          ("T_Jubin_Kasar_BC.png", (0.95, 0.92, 0.88), "Jubin kasar", "lantai zon basah R11"),
          ("T_Bata_BC.png", (1, 1, 1), "Bata terdedah", "dinding bilik air")]
    sx, sy, sww, shh = 90, y0 + 80, 236, 236
    for i, (fn, tint, nm, sub) in enumerate(sw):
        im2 = Image.open(os.path.join(tex, fn)).convert("RGB").resize((sww, shh))
        px = im2.load()
        for yy in range(shh):
            for xx in range(sww):
                r, g, b = px[xx, yy]
                px[xx, yy] = (min(255, int(r * tint[0])), min(255, int(g * tint[1])), min(255, int(b * tint[2])))
        x = sx + (i % 3) * (sww + 150)
        y = sy + (i // 3) * (shh + 110)
        pg.paste(im2, (x, y))
        d.rectangle([x, y, x + sww, y + shh], outline=(150, 140, 130), width=2)
        d.text((x, y + shh + 8), nm, font=F(26, True), fill=INK)
        d.text((x, y + shh + 42), sub, font=F(22), fill=GREY)
    # titik lampu (lobi & bilik urut)
    lx = 1290
    d.text((lx, y0), "TITIK LAMPU (cadangan, 2700 K suam)", font=F(40, True), fill=INK)
    im, P, ppm = plan_img(-4.5, 4.5, -0.3, 6.0, 1180)
    pg.paste(im, (lx, y0 + 80))
    d3 = ImageDraw.Draw(pg)
    Q = lambda x, y: (P(x, y)[0] + lx, P(x, y)[1] + y0 + 80)
    lights = json.load(open(os.path.join(MEN, "titik_lampu.json")))
    sym = {"Loket": ((255, 190, 60), "o"), "Dinding": ((255, 120, 40), "s"), "Siling": ((80, 170, 255), "q"),
           "Lantun": ((255, 230, 120), "r")}
    for L in lights:
        if L["type"] == "FIXTURE":
            continue
        key = next((k for k in sym if k in L["name"]), None)
        if not key:
            continue
        col, shp = sym[key]
        x, y = Q(L["loc"][0], L["loc"][1])
        if shp == "o":
            d3.ellipse([x - 26, y - 26, x + 26, y + 26], fill=col, outline=INK, width=4)
        elif shp == "s":
            d3.polygon([(x, y - 26), (x + 24, y + 18), (x - 24, y + 18)], fill=col, outline=INK)
        elif shp == "q":
            d3.rectangle([x - 22, y - 22, x + 22, y + 22], fill=col, outline=INK, width=4)
        else:
            d3.rectangle([x - 60, y - 10, x + 60, y + 10], outline=(200, 150, 0), width=5)
    a, b = Q(-0.55, 0.05), Q(0.55, 0.81)
    for yy in (0.0, 0.27, 0.54, 0.81):
        p0, p1 = Q(-0.5, yy), Q(0.5, yy)
        d3.line([p0, p1], fill=(255, 170, 0), width=7)
    ly = y0 + 80 + im.height + 16
    for col, shp, t in (((255, 190, 60), "o", "Lampu loket rotan"), ((255, 120, 40), "s", "Lampu dinding anyaman"),
                        ((80, 170, 255), "q", "Lampu siling bilik air"), ((255, 170, 0), "l", "LED bawah anak tangga"),
                        ((200, 150, 0), "r", "Lampu lantun ke kasau")):
        if shp == "o":
            d.ellipse([lx, ly, lx + 36, ly + 36], fill=col, outline=INK, width=3)
        elif shp == "s":
            d.polygon([(lx + 18, ly), (lx + 36, ly + 34), (lx, ly + 34)], fill=col, outline=INK)
        elif shp == "q":
            d.rectangle([lx, ly, lx + 36, ly + 36], fill=col, outline=INK, width=3)
        elif shp == "l":
            d.line([(lx, ly + 18), (lx + 36, ly + 18)], fill=col, width=7)
        else:
            d.rectangle([lx, ly + 10, lx + 36, ly + 26], outline=col, width=4)
        d.text((lx + 50, ly), t, font=F(26), fill=INK)
        lx += 50 + d.textlength(t, font=F(26)) + 40
        if lx > 2400:
            lx, ly = 1290, ly + 50
    # perkara untuk disahkan
    vx, vw = 2560, PW - 2560 - 90
    d.text((vx, y0), "PERLU DISAHKAN", font=F(40, True), fill=ACC)
    items = ["Unit & skala PDF; kedalaman keseluruhan (2?8)", "Ukuran tapak, arah utara, aras tanah & banjir",
             "Lebar pintu & arah ayunan (lobi, bilik air)", "Saiz katil & ruang kerja terapis minimum",
             "Kedudukan paip, pembetungan, tangki septik", "Pengudaraan bilik air: bilah + kipas ekzos",
             "Kemasan lantai basah: gred anti-gelincir", "Spesies kayu, rawatan anai-anai, kemasan",
             "Bahan skrin & langsir (kalis api?)", "Suhu warna & pemalap lampu, kedudukan suis",
             "Bumbung penghubung: aras ±3.1 m vs lakaran ±2.9 m", "Akses OKU: tanjakan 1:12 (±9.2 m)",
             "Tempat mandi: saiz, saliran & sumber air", "Parkir: arah masuk kenderaan & jalan masuk tapak"]
    y = y0 + 80
    for it in items:
        d.rectangle([vx, y + 6, vx + 26, y + 32], outline=INK, width=3)
        y = wrap(d, (vx + 44, y), it, F(28), INK, vw - 44) + 14
    return pg


def main():
    pages = [page1(), page2(), page3()]
    out = os.path.join(WT, "Helaian_Reka_Bentuk_Dalaman.pdf")
    for i, p in enumerate(pages):
        p.save(os.path.join(WT, f"Helaian_Dalaman_{i + 1}.png"))
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
    print("PDF", out)


if __name__ == "__main__":
    main()
