"""Anotasi helaian lukisan & render: label Bahasa Melayu, ukuran, aras, ayunan pintu, laluan pelanggan,
blok tajuk "Konsep reka bentuk awal". Semua kedudukan diambil daripada unjuran kamera model induk (JSON).

  python annotate.py            -> baca renders/_mentah, tulis renders/*.png
  python annotate.py --preview  -> baca renders/pratonton/*_pratonton, tulis renders/pratonton/*_anotasi.png
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PREVIEW = "--preview" in sys.argv
SRC = os.path.join(ROOT, "renders", "pratonton" if PREVIEW else "_mentah")
OUT = os.path.join(ROOT, "renders", "pratonton" if PREVIEW else "")
SUF = "_pratonton" if PREVIEW else ""
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
INK = (34, 28, 24)
ACC = (150, 62, 36)       # terracotta
PATH = (0, 128, 128)      # laluan pelanggan
GREY = (120, 120, 120)
U = 0.0254


def F(sz, bold=False):
    return ImageFont.truetype(FB if bold else FR, max(8, int(sz)))


def load(name):
    p = os.path.join(SRC, name + SUF + ".png")
    meta = json.load(open(p.replace(".png", ".json")))
    im = Image.open(p).convert("RGBA")
    return im, meta


def on_white(im):
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def title_block(img, code, title, subtitle, notes=None, scale=None):
    W, H0 = img.size
    k = W / 2400
    band = int(110 * k) if scale else 0
    th = int(230 * k)
    sheet = Image.new("RGB", (W, H0 + band + th), "white")
    sheet.paste(img, (0, 0))
    d = ImageDraw.Draw(sheet)
    if scale:
        scale_bar(d, int(60 * k), H0 + int(48 * k), scale[0], k, n=scale[1])
        d.text((int(60 * k) + scale[0] * scale[1] + int(90 * k), H0 + int(44 * k)),
               "Skala grafik anggaran — rujuk ukuran bertulis (Anggaran konsep, perlu disahkan).", font=F(21 * k), fill=GREY)
    H = H0 + band
    y0 = H + int(12 * k)
    d.line([(int(30 * k), H + 4), (W - int(30 * k), H + 4)], fill=INK, width=max(2, int(3 * k)))
    d.text((int(40 * k), y0 + int(18 * k)), "ANJUNG DANGAU TERAPI", font=F(44 * k, True), fill=ACC)
    d.text((int(40 * k), y0 + int(78 * k)), "Bangunan urut tradisional Melayu", font=F(26 * k), fill=INK)
    d.text((int(40 * k), y0 + int(114 * k)), "Batu Putih, Batu Pahat, Johor", font=F(26 * k), fill=INK)
    xm = int(W * 0.36)
    d.line([(xm - int(20 * k), y0 + int(10 * k)), (xm - int(20 * k), H + th - int(14 * k))], fill=GREY, width=2)
    ft = F(40 * k, True)
    if d.textlength(f"{code}  {title}", font=ft) > (W * 0.74 - xm - 40 * k):
        ft = F(31 * k, True)
    d.text((xm, y0 + int(16 * k)), f"{code}  {title}", font=ft, fill=INK)
    xr = int(W * 0.74)
    colw = xr - xm - int(50 * k)
    yy = y0 + int(68 * k)
    for t in wrap(d, subtitle, F(23 * k), colw):
        d.text((xm, yy), t, font=F(23 * k), fill=INK)
        yy += int(29 * k)
    if notes:
        for t in wrap(d, notes, F(20 * k), colw):
            d.text((xm, yy + int(4 * k)), t, font=F(20 * k), fill=GREY)
            yy += int(25 * k)
    d.line([(xr - int(20 * k), y0 + int(10 * k)), (xr - int(20 * k), H + th - int(14 * k))], fill=GREY, width=2)
    d.text((xr, y0 + int(16 * k)), "KONSEP REKA BENTUK AWAL", font=F(32 * k, True), fill=ACC)
    d.text((xr, y0 + int(62 * k)), "Ukuran: Anggaran konsep — perlu disahkan", font=F(22 * k), fill=INK)
    d.text((xr, y0 + int(94 * k)), "Rujukan: Dangau Urut.pdf, Plan 2D Versi 1, 3 foto", font=F(22 * k), fill=INK)
    d.text((xr, y0 + int(126 * k)), "Tarikh: 04.12.2026 (Versi 2)   Unit: meter", font=F(22 * k), fill=INK)
    d.text((xr, y0 + int(158 * k)), "Model induk: Anjung_Dangau_Terapi.blend", font=F(20 * k), fill=GREY)
    return sheet


def tag(d, anchor, pos, text, k, bold=False, size=26, color=INK, box=True, dot=True):
    """Label dengan garis penunjuk dari 'pos' (teks) ke 'anchor' (titik model)."""
    f = F(size * k, bold)
    lines = text.split("\n")
    wmax = max(d.textlength(t, font=f) for t in lines)
    lh = size * k * 1.25
    hgt = lh * len(lines)
    x, y = pos
    pad = 8 * k
    if anchor is not None:
        ax, ay = anchor
        ex = min(max(ax, x - pad), x + wmax + pad)
        ey = min(max(ay, y - pad), y + hgt + pad)
        d.line([(ex, ey), (ax, ay)], fill=color, width=max(1, int(2.2 * k)))
        if dot:
            r = 5 * k
            d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=color)
    if box:
        d.rectangle([x - pad, y - pad * 0.6, x + wmax + pad, y + hgt + pad * 0.2], fill=(255, 255, 255), outline=color,
                    width=max(1, int(2 * k)))
    for i, t in enumerate(lines):
        d.text((x, y + i * lh), t, font=f, fill=color)


def room_label(d, p, name, sub, k, size=40):
    f1, f2 = F(size * k, True), F(size * 0.55 * k)
    w1 = d.textlength(name, font=f1)
    w2 = d.textlength(sub, font=f2) if sub else 0
    x, y = p[0], p[1]
    wbox = max(w1, w2) / 2 + 12 * k
    hb = size * k * (1.0 + (0.75 if sub else 0))
    d.rectangle([x - wbox, y - hb / 2 - 6 * k, x + wbox, y + hb / 2 + 6 * k], fill=(255, 255, 255))
    d.text((x - w1 / 2, y - hb / 2), name, font=f1, fill=INK)
    if sub:
        d.text((x - w2 / 2, y - hb / 2 + size * k * 1.1), sub, font=f2, fill=GREY)


def arrowhead(d, p, q, color, k, s=16):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    a1, a2 = ang + math.radians(152), ang - math.radians(152)
    d.polygon([q, (q[0] + s * k * math.cos(a1), q[1] + s * k * math.sin(a1)),
               (q[0] + s * k * math.cos(a2), q[1] + s * k * math.sin(a2))], fill=color)


def dim(d, p, q, off, text, k, color=INK, horizontal=True):
    """Garis ukuran antara p dan q (piksel), dianjak 'off' piksel tegak lurus."""
    if horizontal:
        y = p[1] + off
        x0, x1 = p[0], q[0]
        d.line([(x0, p[1] + off * 0.15), (x0, y + 10 * k * math.copysign(1, off))], fill=color, width=max(1, int(1.6 * k)))
        d.line([(x1, q[1] + off * 0.15), (x1, y + 10 * k * math.copysign(1, off))], fill=color, width=max(1, int(1.6 * k)))
        d.line([(x0, y), (x1, y)], fill=color, width=max(1, int(2 * k)))
        for x in (x0, x1):
            d.line([(x - 8 * k, y + 8 * k), (x + 8 * k, y - 8 * k)], fill=color, width=max(1, int(3 * k)))
        f = F(22 * k)
        w = d.textlength(text, font=f)
        d.rectangle([(x0 + x1) / 2 - w / 2 - 4 * k, y - 30 * k, (x0 + x1) / 2 + w / 2 + 4 * k, y - 4 * k], fill="white")
        d.text(((x0 + x1) / 2 - w / 2, y - 30 * k), text, font=f, fill=color)
    else:
        x = p[0] + off
        y0, y1 = p[1], q[1]
        d.line([(p[0] + off * 0.15, y0), (x + 10 * k * math.copysign(1, off), y0)], fill=color, width=max(1, int(1.6 * k)))
        d.line([(q[0] + off * 0.15, y1), (x + 10 * k * math.copysign(1, off), y1)], fill=color, width=max(1, int(1.6 * k)))
        d.line([(x, y0), (x, y1)], fill=color, width=max(1, int(2 * k)))
        for yy in (y0, y1):
            d.line([(x - 8 * k, yy + 8 * k), (x + 8 * k, yy - 8 * k)], fill=color, width=max(1, int(3 * k)))
        f = F(22 * k)
        txt = Image.new("RGBA", (int(d.textlength(text, font=f) + 10 * k), int(32 * k)), (255, 255, 255, 255))
        ImageDraw.Draw(txt).text((5 * k, 2 * k), text, font=f, fill=color)
        txt = txt.rotate(90, expand=True)
        d._image.paste(txt, (int(x - 34 * k), int((y0 + y1) / 2 - txt.size[1] / 2)))


def level(d, x, y, text, k, x_line_end=None, left=True):
    if x_line_end is not None:
        dash_line(d, (x, y), (x_line_end, y), GREY, k, w=1.6, dash=14, gap=10)
    s = 14 * k
    d.polygon([(x, y), (x - s, y - s * 1.2), (x + s, y - s * 1.2)], fill=ACC)
    f = F(23 * k, True)
    w = d.textlength(text, font=f)
    tx = x - w - 22 * k if left else x + 22 * k
    d.text((tx, y - 30 * k), text, font=f, fill=INK)


def dash_line(d, p, q, color, k, w=3, dash=18, gap=12):
    L = math.dist(p, q)
    if L < 1:
        return
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = 0
    while t < L:
        a = t
        b = min(L, t + dash * k)
        d.line([(p[0] + ux * a, p[1] + uy * a), (p[0] + ux * b, p[1] + uy * b)], fill=color, width=max(1, int(w * k)))
        t += (dash + gap) * k


def dash_poly(d, pts, color, k, w=4, arrow=True, closed=False):
    pts = [tuple(p[:2]) for p in pts]
    seq = pts + ([pts[0]] if closed else [])
    for a, b in zip(seq[:-1], seq[1:]):
        dash_line(d, a, b, color, k, w=w)
    if arrow and len(pts) > 1:
        arrowhead(d, pts[-2], pts[-1], color, k, s=22)


def scale_bar(d, x, y, px_per_m, k, n=5):
    for i in range(n):
        x0 = x + i * px_per_m
        d.rectangle([x0, y, x0 + px_per_m, y + 12 * k], fill=INK if i % 2 == 0 else "white", outline=INK,
                    width=max(1, int(2 * k)))
        d.text((x0 - 6 * k, y + 18 * k), str(i), font=F(20 * k), fill=INK)
    d.text((x + n * px_per_m - 6 * k, y + 18 * k), f"{n} m", font=F(20 * k), fill=INK)
    d.text((x, y - 34 * k), "Skala grafik (anggaran)", font=F(20 * k), fill=GREY)


def P(meta, key):
    p = meta["pts"][key]
    return (p[0], p[1])


def door_arcs(d, meta, k):
    for key, pts in meta["paths"].items():
        if key.startswith("pintu_arc_"):
            nm = key[len("pintu_arc_"):]
            arc = [tuple(p[:2]) for p in pts]
            for p0, p1 in zip(arc[:-1], arc[1:]):
                d.line([p0, p1], fill=ACC, width=max(1, int(2 * k)))
            leaf = [tuple(p[:2]) for p in meta["paths"]["pintu_daun_" + nm]]
            d.line(leaf, fill=ACC, width=max(2, int(5 * k)))


# ------------------------------------------------------------------ helaian
def sheet_plan():
    im, m = load("D1_Pelan_Lantai")
    img = on_white(im)
    W, H = img.size
    k = W / 2400
    d = ImageDraw.Draw(img)
    door_arcs(d, m, k)
    # laluan pelanggan
    for key in ("laluan_kiri", "laluan_kanan", "laluan_kiri_ba", "laluan_kanan_ba", "laluan_belakang"):
        dash_poly(d, m["paths"][key], PATH, k, w=4)
    for key in ("kereta_masuk_1", "kereta_masuk_2"):
        dash_poly(d, m["paths"][key], (110, 110, 110), k, w=3)
    dash_poly(d, m["paths"]["tanjakan_pilihan"], GREY, k, w=2.5, arrow=False, closed=True)
    dash_poly(d, m["paths"]["tanjakan_pemisah"], GREY, k, w=2.0, arrow=False)
    tp = m["paths"]["tanjakan_pilihan"]
    tag(d, None, (tp[0][0] + 14 * k, tp[0][1] + 150 * k),
        "PILIHAN tanjakan OKU 1:12\n2 larian ±4.6 m + pelantar\n(ikut ukuran tapak)", k, size=17, color=GREY)
    rooms = [("Lobi", "LOBI", "≈ 2.45 × 3.66 m"), ("Bilik Urut 1", "BILIK URUT 1", "≈ 3.07 × 3.66 m"),
             ("Bilik Urut 2", "BILIK URUT 2", "≈ 3.07 × 3.66 m"), ("Bilik Air 1", "BILIK AIR 1", "≈ 3.55 × 1.83 m · +0.30"),
             ("Bilik Air 2", "BILIK AIR 2", "≈ 3.55 × 1.83 m · +0.30")]
    for key, name, sub in rooms:
        p = P(m, key)
        off = {"Lobi": (0, -10), "Bilik Urut 1": (0, -150 * k), "Bilik Urut 2": (0, -150 * k), "Bilik Air 1": (0, -20 * k),
               "Bilik Air 2": (0, -20 * k)}[key]
        if key.startswith("Bilik Urut"):
            p = (p[0] + (110 * k if "1" in key else -110 * k), p[1] + off[1] + 120 * k)
        elif key == "Lobi":
            p = (p[0], p[1] - 160 * k)
        else:   # bilik air: label di luar dinding belakang (bilik air melebar, ruang dalam padat)
            p = (p[0] + (-60 * k if "1" in key else 60 * k), P(m, "d_y_Y2")[1] - 75 * k)
        room_label(d, p, name, sub, k, size=34)
    small = [("Tangga", "Tangga tengah\n5 aras naik × 152 mm", (60, 120)),
             ("Katil 1", "Katil urut", (-40, 90)), ("Katil 2", "Katil urut", (-110, 90)),
             ("Troli minyak 1", "Troli minyak", (-60, 120)), ("Rak tuala 1", "Rak tuala", (-170, -120)),
             ("Skrin privasi 1", "Skrin anyaman\n+ langsir privasi", (40, 70)),
             ("Penyangkut 1", "Penyangkut &\nbangku", (60, 30)),
             ("Kaunter", "Kaunter\nsambut", (40, 30)), ("Bangku", "Bangku\nmenunggu", (50, 50)),
             ("Rak kasut", "Rak kasut", (60, 110)),
             ("Tandas 1", "Tandas", (-30, 60)), ("Besen 1", "Besen", (-90, 60)), ("Mandi 1", "Ruang mandi\n+ perangkap", (-250, 40)),
             ("Tangga belakang", "Tangga belakang\nlobi → halaman", (70, 60)),
             ("Tangga BA1", "3 anak tangga naik\nke bilik urut", (-40, 150)),
             ("Tempat mandi", "TEMPAT MANDI: tempayan besar\n+ paip, bumbung kecil berasingan", (-110, 225)),
             ("Parking 1", "PARKING 1\n2.5 × 5.0 m", (-110, -40)), ("Parking 2", "PARKING 2\n2.5 × 5.0 m", (-110, -40))]
    for key, text, (dx, dy) in small:
        p = P(m, key)
        tag(d, p, (p[0] + dx * k, p[1] + dy * k), text, k, size=19)
    # ukuran (Anggaran konsep)
    yb = P(m, "d_x_-XW")[1]
    dim(d, P(m, "d_x_-XW"), P(m, "d_x_XW"), 250 * k, "8.59 m  (PDF 338)", k)
    dim(d, P(m, "d_x_-XW"), P(m, "d_x_-XL"), 170 * k, "3.07 m (120.83)", k)
    dim(d, P(m, "d_x_-XL"), P(m, "d_x_XL"), 170 * k, "2.45 m (96)", k)
    dim(d, P(m, "d_x_XL"), P(m, "d_x_XW"), 170 * k, "3.07 m (120)", k)
    vo = (3.22 * m["px_per_m"])        # di luar Parking 2
    dim(d, P(m, "d_y_0"), P(m, "d_y_Y1"), vo, "3.66 m (144)", k, horizontal=False)
    dim(d, P(m, "d_y_Y1"), P(m, "d_y_Y2"), vo, "1.83 m (72)", k, horizontal=False)
    dim(d, P(m, "d_y_0"), P(m, "d_y_Y2"), vo + 52 * k, "5.49 m (2?8) perlu disahkan", k, horizontal=False)
    # garis keratan A-A
    a, b = P(m, "sec_cut_a"), P(m, "sec_cut_b")
    dash_line(d, a, b, ACC, k, w=3, dash=40, gap=12)
    for q in (a, b):
        d.ellipse([q[0] - 26 * k, q[1] - 26 * k, q[0] + 26 * k, q[1] + 26 * k], fill="white", outline=ACC, width=int(3 * k))
        d.text((q[0] - 10 * k, q[1] - 15 * k), "A", font=F(26 * k, True), fill=ACC)
        arrowhead(d, (q[0] + 30 * k, q[1]), (q[0] - 40 * k, q[1]), ACC, k, s=22)
    # legenda & skala
    lx, ly = int(40 * k), int(30 * k)
    d.rectangle([lx - 20 * k, ly - 14 * k, lx + 700 * k, ly + 250 * k], fill="white", outline=GREY, width=max(1, int(2 * k)))
    d.text((lx, ly), "PETUNJUK", font=F(26 * k, True), fill=INK)
    dash_line(d, (lx, ly + 55 * k), (lx + 90 * k, ly + 55 * k), PATH, k, w=4)
    d.text((lx + 110 * k, ly + 34 * k), "Laluan pelanggan: tangga → lobi → bilik urut →\nbilik air; lobi → tangga belakang → tempat mandi",
           font=F(18 * k), fill=INK)
    d.line([(lx, ly + 95 * k), (lx + 90 * k, ly + 95 * k)], fill=ACC, width=int(4 * k))
    d.text((lx + 110 * k, ly + 80 * k), "Pintu & ayunan (cadangan)", font=F(21 * k), fill=INK)
    d.rectangle([lx, ly + 122 * k, lx + 42 * k, ly + 142 * k], fill=(150, 90, 55))
    d.rectangle([lx + 48 * k, ly + 122 * k, lx + 90 * k, ly + 142 * k], fill=(170, 80, 55))
    d.text((lx + 110 * k, ly + 118 * k), "Dinding terpotong +1.20 m: kayu / bata", font=F(19 * k), fill=INK)
    dash_line(d, (lx, ly + 175 * k), (lx + 90 * k, ly + 175 * k), (110, 110, 110), k, w=3)
    d.text((lx + 110 * k, ly + 162 * k), "Kereta masuk lurus dari hadapan (tafsiran)", font=F(19 * k), fill=INK)
    d.text((lx, ly + 205 * k), "Angka dalam ( ) = bacaan PDF tanpa unit; ditafsir inci.", font=F(17 * k), fill=GREY)
    nx, ny = int(W - 90 * k), int(110 * k)
    d.polygon([(nx, ny - 60 * k), (nx - 26 * k, ny + 30 * k), (nx, ny + 12 * k), (nx + 26 * k, ny + 30 * k)], fill=INK)
    d.text((nx - 50 * k, ny + 40 * k), "U (perlu\ndisahkan)", font=F(20 * k, True), fill=INK)
    s = title_block(img, "D1", "PELAN LANTAI — PANDANGAN ATAS",
                    "Potongan pelan pada +1.20 m dari aras lantai; bumbung dibuang. Pintu & laluan ialah cadangan.",
                    "Dikemas kini ikut Plan 2D Versi 1: parkir 1 & 2, tempat mandi berasingan, tangga belakang, bilik air atas tapak simen.",
                    scale=(m["px_per_m"], 5))
    s.save(os.path.join(OUT, "D1_Pelan_Lantai" + ("_anotasi" if PREVIEW else "") + ".png"))


def elevation(name, code, title, subtitle, notes, labels, dims_fn=None, levels_side="left", extra=None):
    im, m = load(name)
    img = on_white(im)
    W, H = img.size
    k = W / 2400
    d = ImageDraw.Draw(img)
    g = P(m, "lv_tanah")[1]
    d.line([(int(40 * k), g), (W - int(40 * k), g)], fill=INK, width=max(2, int(5 * k)))
    xl = int(330 * k) if levels_side == "left" else W - int(330 * k)
    xe = W - int(80 * k) if levels_side == "left" else int(80 * k)
    for key, txt in (("lv_tanah", "±0.00 Aras tanah"), ("lv_lantai", "+0.76 Aras lantai"),
                     ("lv_dinding", "+3.17 Atas dinding"), ("lv_rabung", "+4.11 Rabung")):
        level(d, xl, P(m, key)[1], txt, k, x_line_end=None, left=(levels_side == "left"))
        dash_line(d, (xl, P(m, key)[1]), (xl + (60 if levels_side == "left" else -60) * k, P(m, key)[1]), GREY, k, w=2)
    for anchor, text, pos in labels:
        if isinstance(anchor, str):
            anchor = P(m, anchor)
        tag(d, anchor, (pos[0] * W, pos[1] * H), text, k, size=21)
    if dims_fn:
        dims_fn(d, m, k)
    if extra:
        extra(d, m, k, W, H)
    s = title_block(img, code, title, subtitle, notes, scale=(m["px_per_m"], 3))
    s.save(os.path.join(OUT, name + ("_anotasi" if PREVIEW else "") + ".png"))


def px(m, W, H, fx, fy):
    return (fx * W, fy * H)


def sheet_front():
    def dims(d, m, k):
        g = P(m, "lv_tanah")
        dim(d, (P(m, "d_x_-XW")[0], g[1]), (P(m, "d_x_XW")[0], g[1]), 150 * k, "8.59 m (338) — garis tengah dinding", k)
        dim(d, (P(m, "d_x_-XW")[0], g[1]), (P(m, "d_x_-XL")[0], g[1]), 80 * k, "3.07 m", k)
        dim(d, (P(m, "d_x_-XL")[0], g[1]), (P(m, "d_x_XL")[0], g[1]), 80 * k, "2.45 m", k)
        dim(d, (P(m, "d_x_XL")[0], g[1]), (P(m, "d_x_XW")[0], g[1]), 80 * k, "3.07 m", k)
    im, m = load("D2_Elevasi_Hadapan")
    W, H = im.size
    pp = lambda wx, wz: None
    labels = [
        ("papan_tanda", "Papan tanda:\nANJUNG DANGAU TERAPI", (0.41, 0.03)),
        ("bumbung_kiri", "Bumbung pelana kiri\ngenting terracotta ≈26°", (0.14, 0.06)),
        ("bumbung_kanan", "Bumbung pelana kanan\n+ tebar layar berkerawang", (0.72, 0.06)),
    ]
    def extra(d, m, k, W, H):
        g = P(m, "lv_tanah")[1]
        fl = P(m, "lv_lantai")[1]
        xw = P(m, "d_x_-XW")[0]
        xl = P(m, "d_x_-XL")[0]
        xr = P(m, "d_x_XW")[0]
        ppm = m["px_per_m"]
        tag(d, (xw + 0.38 * ppm, (fl + P(m, "lv_dinding")[1]) / 2), "Panel berbilah\n(udara, privasi)", k,
            size=21) if False else None
        items = [((xw + 0.40 * ppm, fl - 1.0 * ppm), "Panel berbilah condong", (0.03, 0.30)),
                 ((xw + 1.53 * ppm, fl - 1.3 * ppm), "Tingkap kaca kabur\n+ langsir krim dalam", (0.18, 0.20)),
                 ((xw + 1.53 * ppm, fl - 0.35 * ppm), "Panel rendah berbilah", (0.13, 0.60)),
                 ((xw + 1.0 * ppm, fl - 2.12 * ppm), "Jalur kerawang\n(bukaan tinggi)", (0.02, 0.17)),
                 ((xl + 0.25 * ppm, fl - 0.45 * ppm), "Pagar berjeriji\n+ tiang berbola", (0.30, 0.60)),
                 (((xl + P(m, 'd_x_XL')[0]) / 2, (g + fl) / 2), "Tangga tengah\n+ tapak batu", (0.54, 0.62)),
                 ((xw + 0.05 * ppm, (g + fl) / 2), "Tiang kayu di atas\npelapik konkrit", (0.03, 0.55)),
                 ((xr - 0.6 * ppm, fl - 3.0 * ppm), "Cucur atap 0.75 m +\ntalang ke paip turun\ndi belakang", (0.865, 0.03)),
                 ((P(m, "d_x_XW")[0] + 2.2 * ppm, fl - 0.1 * ppm), "Tempat mandi berasingan\n(belakang kanan)", (0.80, 0.68)),
                 (((xl + P(m, 'd_x_XL')[0]) / 2, P(m, "lv_penghubung")[1]), "Bumbung penghubung\nlandai (cadangan)", (0.56, 0.18))]
        for a, t, p in items:
            tag(d, a, (p[0] * W, p[1] * H), t, k, size=20)
    elevation("D2_Elevasi_Hadapan", "D2", "ELEVASI HADAPAN",
              "Fasad hadapan mengikut Pandangan Hadapan PDF: dua bumbung pelana, lobi & tangga di tengah.",
              "Cadangan: bumbung penghubung pada ±3.10 m (lakaran ±2.9 m) untuk ruang bersih lobi ±2.2 m.",
              labels, dims, levels_side="right", extra=extra)


def sheet_side():
    def dims(d, m, k):
        g = P(m, "lv_tanah")[1]
        dim(d, (P(m, "d_y_0")[0], g), (P(m, "d_y_Y1")[0], g), 62 * k, "3.66 m (144) Bilik Urut 2", k)
        dim(d, (P(m, "d_y_Y1")[0], g), (P(m, "d_y_Y2")[0], g), 62 * k, "1.83 m (72) Bilik Air 2", k)
        dim(d, (P(m, "d_y_0")[0], g), (P(m, "d_y_Y2")[0], g), 112 * k, "5.49 m (2?8) — perlu disahkan", k)
    def extra(d, m, k, W, H):
        fl = P(m, "lv_lantai")[1]
        y0, y1, y2 = P(m, "d_y_0")[0], P(m, "d_y_Y1")[0], P(m, "d_y_Y2")[0]
        ppm = m["px_per_m"]
        items = [((y0 + 0.35 * ppm, fl - 1.0 * ppm), "Panel berbilah condong", (0.17, 0.42)),
                 ((y0 + 1.8 * ppm, fl - 1.0 * ppm), "4 panel penuh berbingkai\n(privasi aras pandangan)", (0.30, 0.13)),
                 ((y0 + 0.6 * ppm, fl - 2.45 * ppm), "Cucur 0.75 m melindungi jalur kerawang\n& bilah udara (dilihat dari bawah cucur)", (0.17, 0.02)),
                 (((y1 + y2) / 2, fl - 1.0 * ppm), "Dinding bata terdedah\n(zon basah bilik air)", (0.62, 0.30)),
                 (((y1 + y2) / 2, fl + 0.35 * ppm), "Bilik air binaan simen atas\ntapak — bata hingga ke tanah", (0.55, 0.70)),
                 ((y0 + 1.6 * ppm, fl + 0.40 * ppm), "Ruang bawah lantai berudara\n(tiang + pelapik konkrit, kerikil)", (0.22, 0.72)),
                 ((y2 + 1.8 * ppm, fl - 0.4 * ppm), "Tempat mandi berasingan\n(skrin buluh, bumbung kecil)", (0.83, 0.42))]
        for a, t, p in items:
            tag(d, a, (p[0] * W, p[1] * H), t, k, size=20)
    elevation("D3_Elevasi_Sisi", "D3", "ELEVASI SISI (KANAN)",
              "Mengikut Pandangan Sisi PDF: bukaan bilik urut di hadapan, dinding bata bilik air di belakang.",
              "Hadapan di kiri helaian. Grid di bawah bilik air dalam Plan 2D Versi 1 ditafsir sebagai binaan simen/bata atas tapak.",
              [], dims, extra=extra)


def sheet_section():
    def dims(d, m, k):
        g = P(m, "lv_tanah")[1]
        dim(d, (P(m, "sec_y0")[0], g), (P(m, "sec_y1")[0], g), 90 * k, "3.66 m Bilik Urut 1", k)
        dim(d, (P(m, "sec_y1")[0], g), (P(m, "sec_y2")[0], g), 90 * k, "1.83 m Bilik Air 1", k)
    def extra(d, m, k, W, H):
        fl = P(m, "lv_lantai")[1]
        y0, y1, y2 = P(m, "sec_y0")[0], P(m, "sec_y1")[0], P(m, "sec_y2")[0]
        ppm = m["px_per_m"]
        room_label(d, ((y0 + y1) / 2, fl - 1.85 * ppm), "BILIK URUT 1", "lantai kayu +0.76", k, size=34)
        room_label(d, ((y1 + y2) / 2, fl - 1.65 * ppm), "BILIK AIR 1", "jubin kasar +0.30", k, size=30)
        items = [((y0 + 1.6 * ppm, fl - 2.75 * ppm), "Kasau terdedah + lapik anyaman buluh\n(ruang tinggi tanpa siling)", (0.20, 0.03)),
                 ((y0 + 1.6 * ppm, fl - 0.62 * ppm), "Katil urut", (0.30, 0.62)),
                 ((y0 + 2.82 * ppm, fl - 1.4 * ppm), "Langsir privasi", (0.555, 0.44)),
                 ((y1, fl - 1.0 * ppm), "Pintu ke bilik air\n(sekatan bata)", (0.53, 0.55)),
                 ((y1 + 0.3 * ppm, fl + 0.02 * ppm), "Naik 3 anak tangga simen\n(±0.46 m) ke bilik urut", (0.60, 0.70)),
                 (((y1 + y2) / 2, fl - 2.36 * ppm), "Siling bilik air +\nkipas ekzos", (0.62, 0.12)),
                 ((y0 + 0.5 * ppm, fl + 0.40 * ppm), "Ruang bawah lantai berudara,\ntiang + pelapik konkrit", (0.17, 0.78)),
                 ((y0 + 0.02 * ppm, fl - 1.0 * ppm), "Fasad hadapan:\nbilah + tingkap", (0.17, 0.42)),
                 ((y2 + 0.15 * ppm, fl - 2.0 * ppm), "Bilah udara\n(pengudaraan silang)", (0.80, 0.25))]
        for a, t, p in items:
            tag(d, a, (p[0] * W, p[1] * H), t, k, size=20)
    elevation("D4_Keratan_A_A", "D4", "KERATAN A–A",
              "Melalui Bilik Urut 1 dan Bilik Air 1, dari hadapan (kiri) ke belakang (kanan); lihat garis A–A pada pelan.",
              "Hubungan aras: bilik urut +0.76 (kayu bertiang) → bilik air +0.30 (simen atas tapak), 3 anak tangga.",
              [], dims, extra=extra)


def auto_tags(d, m, items, k, L=230, size=21, bold=False, boxes=None):
    """Letak label secara jejarian keluar dari pusat bangunan; elak pertindihan kotak."""
    cx, cy = P(m, "pusat")
    boxes = boxes if boxes is not None else []
    f = F(size * k, bold)
    for key, text in items:
        ax, ay = P(m, key)
        vx, vy = ax - cx, ay - cy
        n = math.hypot(vx, vy) or 1
        vx, vy = vx / n, vy / n
        lines = text.split("\n")
        w = max(d.textlength(t, font=f) for t in lines) + 16 * k
        h = size * k * 1.25 * len(lines) + 10 * k
        best = None
        for dist in [L * k + i * 50 * k for i in range(14)]:
            for ang in (0, 30, -30, 60, -60, 95, -95, 130, -130, 180):
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                ux, uy = vx * ca - vy * sa, vx * sa + vy * ca
                px, py = ax + ux * dist, ay + uy * dist
                x0 = px - (0 if ux >= 0 else w)
                y0 = py - h / 2
                bb = (x0 - 10 * k, y0 - 10 * k, x0 + w + 10 * k, y0 + h + 10 * k)
                hit = any(not (bb[2] < o[0] or bb[0] > o[2] or bb[3] < o[1] or bb[1] > o[3]) for o in boxes)
                inside = bb[0] > 0 and bb[1] > 0 and bb[2] < d.im.size[0] and bb[3] < d.im.size[1]
                if not hit and inside:
                    best = (x0, y0, bb)
                    break
            if best:
                break
        if best is None:
            best = (x0, y0, bb)
        x0, y0, bb = best
        boxes.append(bb)
        tag(d, (ax, ay), (x0 + 8 * k, y0 + 6 * k), text, k, bold=bold, size=size)
    return boxes


def sheet_axo():
    im, m = load("C_Aksonometri_Potongan_Bumbung")
    img = on_white(im)
    W, H = img.size
    k = W / 2400
    d = ImageDraw.Draw(img)
    boxes = auto_tags(d, m, [("lbl_Lobi", "LOBI"), ("lbl_BU1", "BILIK URUT 1"), ("lbl_BU2", "BILIK URUT 2"),
                             ("lbl_BA1", "BILIK AIR 1"), ("lbl_BA2", "BILIK AIR 2")], k, L=330, size=36, bold=True)
    small = [("Tangga", "Tangga tengah (5 aras naik)"), ("Katil 1", "Katil urut"), ("Katil 2", "Katil urut"),
             ("Pintu Lobi-BU1", "Pintu lobi → bilik urut"), ("Pintu Lobi-BU2", "Pintu lobi → bilik urut"),
             ("Pintu BU1-BA1", "Pintu → bilik air"), ("Pintu BU2-BA2", "Pintu → bilik air"),
             ("Tandas 2", "Tandas"), ("Besen 2", "Besen"), ("Mandi 2", "Ruang mandi"),
             ("Tandas 1", "Tandas"), ("Mandi 1", "Ruang mandi"),
             ("Skrin privasi 1", "Skrin anyaman + langsir"), ("Kaunter", "Kaunter sambut"),
             ("Bangku", "Bangku menunggu"), ("Rak kasut", "Rak kasut"), ("Taman belakang", "Taman belakang"),
             ("Troli minyak 1", "Troli minyak"), ("Rak tuala 1", "Rak tuala"),
             ("Tangga belakang", "Tangga belakang"), ("Tempat mandi", "Tempat mandi (tempayan + paip)"),
             ("Parking 1", "Parking 1"), ("Parking 2", "Parking 2"), ("Tangga BA1", "Tangga simen bilik air")]
    auto_tags(d, m, small, k, L=260, boxes=boxes)
    s = title_block(img, "C", "AKSONOMETRI — BUMBUNG DIPOTONG",
                    "Bumbung dibuang; dinding dipotong pada +1.15 m dari lantai untuk menunjukkan susun atur dalaman.",
                    "Model induk yang sama dengan render & lukisan. Pintu BU1 terbuka untuk menunjukkan lapisan privasi.")
    s.save(os.path.join(OUT, "C_Aksonometri_Potongan_Bumbung" + ("_anotasi" if PREVIEW else "") + ".png"))


def copy_persp():
    for n in ("A1_Luar_Siang", "A2_Luar_Senja", "B1_Dalam_Lobi", "B2_Dalam_Bilik_Urut_1"):
        p = os.path.join(SRC, n + SUF + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
            if not PREVIEW:
                im.save(os.path.join(OUT, n + ".png"), optimize=True)


def wrap(d, text, font, width):
    out = []
    for para in text.split("\n"):
        words, line = para.split(" "), ""
        for w in words:
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) <= width:
                line = t
            else:
                if line:
                    out.append(line)
                line = w
        out.append(line)
    return out


def parse_md_table(path, header_startswith):
    rows, on = [], False
    for ln in open(path, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.startswith("| " + header_startswith):
            on = True
            rows.append([c.strip() for c in ln.strip("|").split("|")])
            continue
        if on:
            if not ln.startswith("|"):
                break
            if set(ln.replace("|", "").strip()) <= set("-: "):
                continue
            rows.append([c.strip().replace("**", "") for c in ln.strip("|").split("|")])
    return rows


def draw_table(d, x, y, W, rows, colw, k, fs=19, head_fill=(150, 62, 36)):
    fh, fb = F(fs * k, True), F(fs * k)
    lh = fs * k * 1.32
    for ri, row in enumerate(rows):
        cells = [wrap(d, c, fh if (ri == 0 or ci == 0) else fb, colw[ci] * W - 16 * k) for ci, c in enumerate(row)]
        h = max(len(c) for c in cells) * lh + 14 * k
        cx = x
        for ci, lines in enumerate(cells):
            cw = colw[ci] * W
            fill = head_fill if ri == 0 else ((248, 243, 236) if ri % 2 else (255, 255, 255))
            d.rectangle([cx, y, cx + cw, y + h], fill=fill, outline=(190, 180, 170), width=1)
            for li, t in enumerate(lines):
                d.text((cx + 8 * k, y + 7 * k + li * lh), t, font=fh if (ri == 0 or ci == 0) else fb,
                       fill="white" if ri == 0 else INK)
            cx += cw
        y += h
    return y


def sheet_table():
    W = 2400
    k = 1.0
    img = Image.new("RGB", (W, 2350), "white")
    d = ImageDraw.Draw(img)
    md = os.path.join(ROOT, "docs", "03_Jadual_Kemasan_dan_Keputusan.md")
    d.text((60, 40), "E1. KEMASAN & PILIHAN", font=F(40, True), fill=ACC)
    d.text((60, 95), "Lajur 'Dalam model' = pilihan yang dipaparkan dalam semua render & lukisan. Semua ukuran: anggaran konsep.",
           font=F(22), fill=GREY)
    r1 = parse_md_table(md, "Elemen")
    y = draw_table(d, 60, 140, W - 120, r1, [0.13, 0.30, 0.17, 0.17, 0.23], k, fs=18)
    y += 50
    d.text((60, y), "E2. KEPUTUSAN & MAKLUMAT YANG MASIH DIPERLUKAN", font=F(40, True), fill=ACC)
    r2 = parse_md_table(md, "#")
    y = draw_table(d, 60, y + 60, W - 120, r2, [0.04, 0.50, 0.46], k, fs=19)
    img = img.crop((0, 0, W, int(y + 40)))
    s = title_block(img, "E", "JADUAL KEMASAN & KEPUTUSAN",
                    "Pilihan bumbung, dinding, lantai, panel privasi, lampu; maklumat yang perlu disahkan.",
                    "Sumber: docs/03_Jadual_Kemasan_dan_Keputusan.md")
    s.save(os.path.join(OUT, "E_Jadual_Kemasan_Keputusan" + ("_anotasi" if PREVIEW else "") + ".png"))


def sheet_overview():
    items = [("A1_Luar_Siang", "A1 Luar — siang"), ("A2_Luar_Senja", "A2 Luar — senja (kamera sama)"),
             ("B1_Dalam_Lobi", "B1 Lobi dari pintu masuk"), ("B2_Dalam_Bilik_Urut_1", "B2 Bilik Urut 1"),
             ("C_Aksonometri_Potongan_Bumbung", "C Aksonometri potongan bumbung"), ("D1_Pelan_Lantai", "D1 Pelan lantai"),
             ("D2_Elevasi_Hadapan", "D2 Elevasi hadapan"), ("D3_Elevasi_Sisi", "D3 Elevasi sisi"),
             ("D4_Keratan_A_A", "D4 Keratan A–A")]
    W, cols, pad = 2400, 3, 30
    cw = (W - pad * (cols + 1)) // cols
    ch = int(cw * 0.72)
    rows = math.ceil(len(items) / cols)
    img = Image.new("RGB", (W, 110 + rows * (ch + 70) + pad), "white")
    d = ImageDraw.Draw(img)
    d.text((pad, 30), "ANJUNG DANGAU TERAPI — set visual konsep reka bentuk awal", font=F(40, True), fill=ACC)
    for i, (n, t) in enumerate(items):
        p = os.path.join(OUT, n + ".png")
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        im.thumbnail((cw, ch))
        x = pad + (i % cols) * (cw + pad)
        y = 110 + (i // cols) * (ch + 70)
        img.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2))
        d.rectangle([x, y, x + cw, y + ch], outline=(200, 190, 180), width=2)
        d.text((x, y + ch + 12), t, font=F(26, True), fill=INK)
    s = title_block(img, "00", "PAPAN RINGKASAN", "Semua pandangan daripada satu model induk Blender.",
                    "Ukuran: anggaran konsep — perlu disahkan.")
    s.save(os.path.join(OUT, "00_Papan_Ringkasan.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in (sheet_plan, sheet_front, sheet_side, sheet_section, sheet_axo, sheet_table, copy_persp) + ((sheet_overview,) if not PREVIEW else ()):
        try:
            fn()
            print("ok", fn.__name__)
        except FileNotFoundError as e:
            print("tiada", fn.__name__, e)
