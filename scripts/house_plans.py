"""Set lukisan gaya PELAN RUMAH (meter) — ANJUNG DANGAU TERAPI, Versi 2.

HP-01 Pelan Lantai (1:50 @ A3) · HP-02 Pelan Bumbung genting (1:50 @ A3)
HP-03 Elevasi Hadapan & Belakang (1:75) · HP-04 Elevasi Sisi Kiri & Kanan (1:75)
Pelan & bumbung dilukis vektor daripada ukuran model induk (adt_common); elevasi daripada render model induk
(hp_render_elev.py). Semua ukuran dalam METER — anggaran konsep (asas: tafsiran PDF), perlu disahkan.

  python house_plans.py  -> renders/pelan_rumah/HP-0*.png + Set_Pelan_Rumah_ADT.pdf
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "renders", "pelan_rumah")
RAW = os.path.join(ROOT, "renders", "_mentah")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PW, PH = 4961, 3508                      # A3 landskap @ 300 dpi
MM = 300 / 25.4                          # px per mm
INK, GREY, LG, RED = (20, 20, 20), (110, 110, 110), (190, 190, 190), (190, 40, 30)
TILE, TILE_D = (236, 196, 176), (170, 80, 55)


def _consts():
    """Baca pemalar ukuran daripada adt_common tanpa memuatkan bpy."""
    src = open(os.path.join(os.path.dirname(__file__), "adt_common.py"), encoding="utf-8").read()
    start = src.index("# ------------------------------------------------------------------ UKURAN")
    end = src.index("def roof_top_z")
    ns = {"math": math}
    exec(src[start:end], ns)
    return ns


C = _consts()
XW, XL, XC, HW = C["XW"], C["XL"], C["XC"], C["HW"]
Y1, Y2, ZF, ZW, ZR, ZBA = C["Y1"], C["Y2"], C["ZF"], C["ZW"], C["ZR"], C["ZBA"]
XN, YB0, YN, TW, TB, STW, TREAD = C["XN"], C["YB0"], C["YN"], C["TW"], C["TB"], C["STW"], C["TREAD"]
OHF, OHO, OHI, OHB = C["OH_FRONT"], C["OH_OUT"], C["OH_IN"], C["OH_BACK"]
LX, LY0, LY1 = C["LINK_X"], C["LINK_Y0"], C["LINK_Y1"]
PKW, PKL, PKG, PKY1 = C["PK_W"], C["PK_L"], C["PK_GAP"], C["PK_Y1"]
TMX, TMY, TMH = C["TMX"], C["TMY"], C["TM_HALF"]
PITCH = math.degrees(C["PITCH"])
SX = STW / 2
EAVE_O, EAVE_I = XC + HW + OHO, XC - HW - OHI          # 5.043 / 1.074


def F(s, b=False):
    return ImageFont.truetype(FB if b else FR, int(s))


class Sheet:
    def __init__(self, scale, ox_m, oy_m, x0px, y0px):
        self.img = Image.new("RGB", (PW, PH), "white")
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.k = 1000 / scale * MM               # px per m
        self.ox, self.oy, self.x0, self.y0 = ox_m, oy_m, x0px, y0px

    def P(self, x, y):
        return (self.x0 + (x - self.ox) * self.k, self.y0 - (y - self.oy) * self.k)

    def rect(self, x0, y0, x1, y1, fill=None, outline=INK, w=3):
        a, b = self.P(min(x0, x1), max(y0, y1)), self.P(max(x0, x1), min(y0, y1))
        self.d.rectangle([a, b], fill=fill, outline=outline, width=w)

    def line(self, pts, col=INK, w=3):
        self.d.line([self.P(*p) for p in pts], fill=col, width=w)

    def dash(self, p, q, col=INK, w=3, dash=0.18, gap=0.10):
        L = math.dist(p, q)
        if L == 0:
            return
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        t = 0
        while t < L:
            b = min(L, t + dash)
            self.line([(p[0] + ux * t, p[1] + uy * t), (p[0] + ux * b, p[1] + uy * b)], col, w)
            t += dash + gap

    def dash_rect(self, x0, y0, x1, y1, col=INK, w=3, **kw):
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            self.dash(p, q, col, w, **kw)

    def circle(self, x, y, r, fill=None, outline=INK, w=3):
        a, b = self.P(x - r, y + r), self.P(x + r, y - r)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=w)

    def arc(self, cx, cy, r, a0, a1, col=INK, w=2):
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24)))
               for i in range(25)]
        self.line(pts, col, w)

    def text(self, x, y, t, size=36, bold=False, col=INK, anchor="c", bg=None):
        f = F(size, bold)
        lines = t.split("\n")
        px, py = self.P(x, y)
        h = size * 1.22 * len(lines)
        for i, ln in enumerate(lines):
            w = self.d.textlength(ln, font=f)
            tx = px - w / 2 if anchor == "c" else (px if anchor == "l" else px - w)
            ty = py - h / 2 + i * size * 1.22
            if bg:
                self.d.rectangle([tx - 6, ty - 2, tx + w + 6, ty + size * 1.2], fill=bg)
            self.d.text((tx, ty), ln, font=f, fill=col)

    def arrow(self, p, q, col=INK, w=3, head=0.18):
        self.line([p, q], col, w)
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        self.d.polygon([self.P(*q), self.P(q[0] - head * math.cos(a - 0.4), q[1] - head * math.sin(a - 0.4)),
                        self.P(q[0] - head * math.cos(a + 0.4), q[1] - head * math.sin(a + 0.4))], fill=col)

    def dim(self, pts, off, horizontal=True, size=34, label=None):
        """Rantai ukuran (meter, 2 t.p.). pts: senarai koordinat sepanjang paksi; off: kedudukan garis."""
        for i, v in enumerate(pts):
            if horizontal:
                self.line([(v, off - 0.12), (v, off + 0.12)], INK, 2)
                a, b = self.P(v - 0.07, off - 0.07), self.P(v + 0.07, off + 0.07)
            else:
                self.line([(off - 0.12, v), (off + 0.12, v)], INK, 2)
                a, b = self.P(off - 0.07, v - 0.07), self.P(off + 0.07, v + 0.07)
            self.d.line([a, b], fill=INK, width=4)
        if horizontal:
            self.line([(pts[0], off), (pts[-1], off)], INK, 2)
        else:
            self.line([(off, pts[0]), (off, pts[-1])], INK, 2)
        for a, b in zip(pts[:-1], pts[1:]):
            t = label if (label and len(pts) == 2) else f"{abs(b - a):.2f}"
            if horizontal:
                self.text((a + b) / 2, off + 0.17, t, size=size)
            else:
                f = F(size)
                w = int(self.d.textlength(t, font=f)) + 10
                ti = Image.new("RGBA", (w, size + 12), (255, 255, 255, 0))
                ImageDraw.Draw(ti).text((5, 2), t, font=f, fill=INK)
                ti = ti.rotate(90, expand=True)
                px, py = self.P(off - 0.17, (a + b) / 2)
                self.img.paste(ti, (int(px - ti.width / 2), int(py - ti.height / 2)), ti)

    def hatch(self, x0, y0, x1, y1, step=0.08, col=INK, w=1):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        k = x0 - (y1 - y0)
        while k < x1:
            pts = []
            for t in (0, 1):
                pass
            ax, ay = max(x0, k), y0 + (max(x0, k) - k)
            bx = min(x1, k + (y1 - y0))
            by = y0 + (bx - k)
            if ay <= y1 and by >= y0:
                self.line([(ax, ay), (bx, min(by, y1))], col, w)
            k += step


def title_block(sh, code, title, scale_txt, notes):
    d = sh.d
    y0 = PH - 420
    d.line([(120, y0), (PW - 120, y0)], fill=INK, width=4)
    d.text((140, y0 + 30), "ANJUNG DANGAU TERAPI", font=F(64, True), fill=(150, 62, 36))
    d.text((142, y0 + 115), "Bangunan urut tradisional Melayu · Kg. Padang Sari Darat / Batu Putih (TBC), Batu Pahat, Johor",
           font=F(32), fill=INK)
    d.text((142, y0 + 165), "Disediakan untuk: Mohd Abiddin Bin Ahmad (Pak Su Den)", font=F(32), fill=GREY)
    xm = 2080
    d.line([(xm - 30, y0 + 20), (xm - 30, PH - 120)], fill=LG, width=3)
    d.text((xm, y0 + 30), f"{code}  {title}", font=F(56, True), fill=INK)
    d.text((xm, y0 + 110), scale_txt, font=F(34), fill=INK)
    yy = y0 + 160
    for n in notes:
        d.text((xm, yy), n, font=F(28), fill=GREY)
        yy += 40
    xr = 3700
    d.line([(xr - 30, y0 + 20), (xr - 30, PH - 120)], fill=LG, width=3)
    d.text((xr, y0 + 30), "CONCEPT DESIGN —", font=F(40, True), fill=RED)
    d.text((xr, y0 + 80), "NOT FOR CONSTRUCTION", font=F(40, True), fill=RED)
    d.text((xr, y0 + 140), "Unit: METER · Rev 0 · 06.12.2026", font=F(30), fill=INK)
    d.text((xr, y0 + 182), "Ukuran = anggaran konsep, perlu disahkan", font=F(28), fill=GREY)
    d.text((xr, y0 + 222), "oleh arkitek / jurutera berdaftar", font=F(28), fill=GREY)


def scale_bar(sh, x_m, y_m, n=5, step=1.0):
    for i in range(n):
        a, b = sh.P(x_m + i * step, y_m + 0.12), sh.P(x_m + (i + 1) * step, y_m)
        sh.d.rectangle([a, b], fill=INK if i % 2 == 0 else "white", outline=INK, width=3)
        sh.text(x_m + i * step, y_m - 0.22, f"{i * step:g}", size=30)
    sh.text(x_m + n * step, y_m - 0.22, f"{n * step:g} m", size=30)


# =================================================================== HP-01 PELAN LANTAI
def wall(sh, axis, coord, u0, u1, t, openings=(), kind="kayu"):
    """axis 'x': dinding sepanjang X pada y=coord; 'y': sepanjang Y pada x=coord. openings: [(a,b,jenis)]."""
    u0, u1 = sorted((u0, u1))
    cuts = sorted([(min(a, b), max(a, b), k) for a, b, k in openings])
    segs, cur = [], u0
    for a, b, k in cuts:
        if a > cur:
            segs.append((cur, a))
        cur = max(cur, b)
    if cur < u1:
        segs.append((cur, u1))
    for a, b in segs:
        if axis == "x":
            x0, x1, y0, y1 = a, b, coord - t / 2, coord + t / 2
        else:
            x0, x1, y0, y1 = coord - t / 2, coord + t / 2, a, b
        if kind == "bata":
            sh.rect(x0, y0, x1, y1, fill="white", outline=INK, w=4)
            sh.hatch(x0, y0, x1, y1, step=0.05, col=INK, w=1)
        else:
            sh.rect(x0, y0, x1, y1, fill=(60, 45, 35), outline=INK, w=3)
    for a, b, k in cuts:
        if k in ("tingkap", "bilah"):
            for off in (-t / 2, 0, t / 2):
                if axis == "x":
                    sh.line([(a, coord + off), (b, coord + off)], INK, 2)
                else:
                    sh.line([(coord + off, a), (coord + off, b)], INK, 2)
            if k == "bilah":
                n = int((b - a) / 0.09)
                for i in range(n):
                    u = a + (i + 0.5) * (b - a) / n
                    if axis == "x":
                        sh.line([(u - 0.03, coord - t / 2), (u + 0.03, coord + t / 2)], INK, 1)
                    else:
                        sh.line([(coord - t / 2, u - 0.03), (coord + t / 2, u + 0.03)], INK, 1)
        if k == "tinggi":       # bukaan tinggi di atas aras potongan -> garis putus di luar dinding
            pass


def door(sh, hinge, w, base_deg, sign):
    hx, hy = hinge
    a1 = base_deg + sign * 90
    ex, ey = hx + w * math.cos(math.radians(a1)), hy + w * math.sin(math.radians(a1))
    sh.line([(hx, hy), (ex, ey)], INK, 5)
    sh.arc(hx, hy, w, min(base_deg, a1), max(base_deg, a1), INK, 2)


def pelan_lantai():
    sh = Sheet(50, 0.0, 2.85, PW / 2 - 180, 1530)
    k = sh.k
    # konteks: parkir, laluan, tempat mandi (garis nipis)
    for s, n in ((-1, 1), (1, 2)):
        x0, x1 = sorted((s * (XW + PKG), s * (XW + PKG + PKW)))
        sh.rect(x0, PKY1 - PKL, x1, PKY1, fill=(244, 244, 244), outline=INK, w=3)
        sh.rect(x0 + 0.55, PKY1 - 0.95, x1 - 0.55, PKY1 - 0.80, fill=LG, outline=INK, w=2)
        sh.text((x0 + x1) / 2, 1.9, f"PARKING {n}\n2.50 × 5.00", size=40, bold=True)
        sh.arrow(((x0 + x1) / 2, PKY1 - PKL + 0.2), ((x0 + x1) / 2, PKY1 - PKL + 1.2), GREY, 3)
    cx = -(XW + PKG + PKW / 2)
    sh.dash_rect(cx - 0.88, PKY1 - 0.30 - 4.5, cx + 0.88, PKY1 - 0.30, GREY, 2, dash=0.12, gap=0.08)
    sh.text(cx, 0.2, "kereta\ncontoh", size=28, col=GREY)
    # bumbung (garis putus atas)
    for s in (-1, 1):
        x0, x1 = sorted((s * EAVE_I, s * EAVE_O))
        sh.dash_rect(x0, -OHF, x1, Y2 + OHB, GREY, 2)
    sh.dash_rect(TMX - 1.23, TMY - 1.30, TMX + 1.23, TMY + 1.30, GREY, 2)
    # tangga hadapan + pelapik batu
    sh.rect(-XL, -0.62, XL, 0.0, fill=(235, 235, 230), outline=INK, w=3)
    sh.text(0, -0.40, "TAPAK BATU +0.15", size=26)
    for i in range(4):
        sh.line([(-SX, i * TREAD), (SX, i * TREAD)], INK, 3)
    sh.line([(-SX, 0), (-SX, 3 * TREAD)], INK, 3)
    sh.line([(SX, 0), (SX, 3 * TREAD)], INK, 3)
    sh.arrow((0, 0.05), (0, 0.78), INK, 3, 0.14)
    sh.text(0.30, 0.42, "NAIK", size=26, bold=True)
    # pagar lobi
    for s in (-1, 1):
        sh.line([(s * XL, 0.03), (s * (SX + 0.03), 0.03)], INK, 4)
        sh.line([(s * (SX + 0.03), 0.03), (s * (SX + 0.03), 3 * TREAD)], INK, 4)
        sh.circle(s * (SX + 0.03), 0.03, 0.07, fill=INK)
        sh.line([(s * (SX + 0.03), YB0), (s * (SX + 0.03), Y1 - 0.06)], INK, 4)
    # tangga belakang (turun ke halaman)
    for i in range(5):
        sh.line([(-SX, YB0 + i * TREAD), (SX, YB0 + i * TREAD)], INK, 3)
    sh.line([(-SX, YB0), (-SX, YN)], INK, 3)
    sh.line([(SX, YB0), (SX, YN)], INK, 3)
    sh.rect(-SX - 0.05, YN, SX + 0.05, YN + 0.45, fill=(235, 235, 230), outline=INK, w=2)
    sh.arrow((0, YB0 + 0.08), (0, YN - 0.08), INK, 3, 0.14)
    sh.text(0.33, (YB0 + YN) / 2 + 0.25, "TURUN", size=26, bold=True)
    # ---- dinding
    for s, n in ((-1, 1), (1, 2)):
        xo, xi = s * XW, s * XL

        def ax(a):
            return xo - s * a
        ops = [(ax(0.075), ax(0.717), "bilah"), (ax(0.817), ax(2.252), "tingkap"), (ax(2.352), ax(2.994), "bilah")]
        wall(sh, "x", 0.0, xo, xi, TW, ops)
        wall(sh, "y", xo, 0, Y1, TW, [(0.075, 0.64, "bilah"), (3.02, 3.58, "bilah")])
        wall(sh, "y", xi, 0, Y1, TW, [(2.76, 3.52, "pintu")])
        wall(sh, "x", Y1, xi, xo, TB, [(s * 3.30, s * 4.05, "pintu")], kind="bata")
        wall(sh, "y", xo, Y1, Y2, TB, kind="bata")
        wall(sh, "x", Y2, s * XN, xo, TB, kind="bata")
        wall(sh, "y", s * XN, Y1, Y2, TB, kind="bata")
        # bukaan tinggi (di atas potongan) - garis putus
        sh.dash((xo + s * 0.12, 4.25), (xo + s * 0.12, 4.95), INK, 3, 0.08, 0.05)
        sh.dash((s * 2.40, Y2 + 0.12), (s * 3.30, Y2 + 0.12), INK, 3, 0.08, 0.05)
        sh.dash((s * (XN - 0.12), 4.60), (s * (XN - 0.12), 5.20), INK, 3, 0.08, 0.05)
        # tiang
        for (px, py) in ((xo, 0), (xo, Y1), (xi, 0), (xi, Y1), (ax(0.767), 0), (ax(2.302), 0), (xo, 0.69), (xo, 2.97)):
            sh.rect(px - 0.075, py - 0.075, px + 0.075, py + 0.075, fill=INK, outline=INK, w=1)
        # panel penuh (sisi) tanda
        sh.text(xo - s * 0.42, 1.83, "PANEL\nPENUH", size=22, col=GREY)
        # pintu
        door(sh, (xi, 3.52), 0.75, -90, s)
        door(sh, (s * 4.05, Y1 - TB / 2 - 0.03), 0.74, 0 if s < 0 else 180, -1 if s < 0 else 1)
        # 3 anak tangga simen bilik air
        ux0, ux1 = sorted((s * 3.30, s * 4.05))
        for i in range(3):
            yy = Y1 + TB / 2 + i * 0.28
            sh.line([(ux0, yy), (ux1, yy)], INK, 3)
        sh.arrow(((ux0 + ux1) / 2, Y1 + 0.09), ((ux0 + ux1) / 2, Y1 + 0.62), INK, 3, 0.12)
        sh.text((ux0 + ux1) / 2 - s * 0.95, Y1 + 0.30, "3 anak tangga\nturun ke BA", size=22)
        # perabot bilik urut
        def X(a):
            return s * (XL + TW / 2 + a)
        bx0, bx1 = sorted((X(1.13), X(1.88)))
        sh.rect(bx0, 0.70, bx1, 2.60, fill="white", outline=INK, w=3)
        sh.rect(bx0 + 0.20, 0.75, bx1 - 0.20, 1.00, outline=INK, w=2)
        sh.line([(bx0, 1.85), (bx1, 1.85)], INK, 2)
        sh.text((bx0 + bx1) / 2, 1.40, "KATIL\n0.75×1.90", size=24)
        t0, t1 = sorted((X(0.45), X(0.90)))
        sh.rect(t0, 0.20, t1, 0.55, outline=INK, w=2)
        sh.text((t0 + t1) / 2, 0.08, "troli", size=22)
        r0, r1 = sorted((s * (XW - TW / 2), s * (XW - TW / 2 - 0.36)))
        sh.rect(r0, 1.10, r1, 2.00, outline=INK, w=2)
        sh.line([(r0, 1.10), (r1, 2.00)], INK, 1)
        sh.line([(r0, 2.00), (r1, 1.10)], INK, 1)
        sh.text((r0 + r1) / 2 - s * 0.40, 2.12, "rak tuala", size=22)
        h0, h1 = sorted((X(0.95), X(1.85)))
        sh.rect(h0, Y1 - TB / 2 - 0.04, h1, Y1 - TB / 2, fill=INK, outline=INK, w=1)
        b0, b1 = sorted((X(1.30), X(1.70)))
        sh.rect(b0, Y1 - 0.43, b1, Y1 - 0.11, outline=INK, w=2)
        pts = []
        for i in range(31):
            u = 0.80 + (2.33 - 0.80) * i / 30
            pts.append((X(u), 2.82 + 0.035 * math.sin(i * 1.3)))
        sh.line(pts, INK, 2)
        zz = [(X(0.05), 2.80), (X(0.29), 2.66), (X(0.53), 2.80), (X(0.77), 2.66)]
        sh.line(zz, INK, 4)
        sh.circle(s * (XW - 0.35), 0.35, 0.16, outline=INK, w=2)
        sh.circle(s * XC, 2.10, 0.62, outline=LG, w=2)
        # kelengkapan bilik air
        iy0, iy1 = Y1 + TB / 2, Y2 - TB / 2
        wx = s * 2.75
        sh.rect(wx - 0.19, iy1 - 0.20, wx + 0.19, iy1 - 0.02, outline=INK, w=2)
        a, b = sh.P(wx - 0.19, iy1 - 0.17), sh.P(wx + 0.19, iy1 - 0.67)
        sh.d.ellipse([a, b], outline=INK, width=3)
        v0, v1 = sorted((s * 3.35, s * 3.95))
        sh.rect(v0, iy1 - 0.46, v1, iy1 - 0.02, outline=INK, w=2)
        sh.circle((v0 + v1) / 2, iy1 - 0.25, 0.17, outline=INK, w=2)
        g = s * 2.20
        sh.line([(g, iy0 + 0.05), (g, iy0 + 1.05)], INK, 3)
        d0, d1 = sorted((s * 0.86, s * 2.12))
        sh.rect(d0, iy0 + 0.35, d1, iy0 + 1.24, outline=INK, w=1)
        for i in range(1, 9):
            sh.line([(d0, iy0 + 0.35 + i * 0.10), (d1, iy0 + 0.35 + i * 0.10)], LG, 1)
        sh.rect(s * 1.50 - 0.06, iy0 + 0.18, s * 1.50 + 0.06, iy0 + 0.30, fill=INK, outline=INK, w=1)
        sh.circle(s * 1.45, iy0 + 0.95, 0.10, outline=INK, w=2)
        sh.text(s * 1.48, iy0 + 1.42, "MANDI", size=22, bold=True)
        sh.text(wx, iy1 - 0.85, "WC", size=22)
        sh.text((v0 + v1) / 2, iy1 - 0.62, "besen", size=22)
    # dinding belakang lobi + bukaan ke tangga belakang
    wall(sh, "x", Y1, -XL, XL, TW, [(-SX, SX, "bukaan")])
    # perabot lobi
    sh.rect(-XL + 0.06, 1.15, -XL + 0.50, 2.45, outline=INK, w=3)
    sh.text(-XL + 0.28, 1.80, "bangku", size=22)
    sh.rect(XL - 0.52, 1.10, XL - 0.06, 2.20, fill=(235, 235, 235), outline=INK, w=3)
    sh.text(XL - 0.29, 1.65, "kaunter", size=22)
    sh.rect(-XL + 0.08, 0.17, -XL + 0.40, 0.77, outline=INK, w=2)
    sh.text(-XL + 0.24, 0.47, "rak\nkasut", size=20)
    sh.circle(XL - 0.30, 0.42, 0.20, outline=INK, w=2)
    # label ruang (keluasan bersih anggaran)
    a_bu = (XW - XL - TW) * (Y1 - TW / 2 - TB / 2)
    a_lb = (2 * XL - TW) * (Y1 - TW / 2)
    a_ba = (XW - XN - TB) * (Y2 - Y1 - TB)
    for s, n in ((-1, 1), (1, 2)):
        sh.text(s * 2.70, 3.30, f"BILIK URUT {n}", size=42, bold=True, bg="white")
        sh.text(s * 2.70, 3.07, f"±{a_bu:.1f} m² · AL +0.76", size=28, bg="white")
        sh.text(s * 3.20, 4.60, f"BILIK AIR {n}", size=38, bold=True, bg="white")
        sh.text(s * 3.20, 4.39, f"±{a_ba:.1f} m² · AL +0.30", size=26, bg="white")
    sh.text(0, 2.95, "LOBI", size=44, bold=True, bg="white")
    sh.text(0, 2.71, f"±{a_lb:.1f} m² · AL +0.76", size=28, bg="white")
    sh.text(0, Y2 + 0.05, "taman", size=24, col=GREY)
    # tempat mandi
    sh.rect(TMX - TMH, TMY - TMH, TMX + TMH, TMY + TMH, fill=(240, 240, 240), outline=INK, w=4)
    for px in (TMX - TMH + 0.12, TMX + TMH - 0.12):
        for py in (TMY - TMH + 0.12, TMY + TMH - 0.12):
            sh.rect(px - 0.06, py - 0.06, px + 0.06, py + 0.06, fill=INK, outline=INK, w=1)
    sh.circle(TMX - 0.42, TMY + 0.38, 0.42, outline=INK, w=4)
    sh.circle(TMX - 0.42, TMY + 0.38, 0.27, outline=INK, w=2)
    sh.rect(TMX + 0.20, TMY - 0.55, TMX + 0.60, TMY - 0.25, outline=INK, w=2)
    sh.circle(TMX + TMH - 0.19, TMY + TMH - 0.45, 0.09, outline=INK, w=2)
    sh.rect(TMX - TMH, TMY + TMH + 0.02, TMX + TMH + 0.08, TMY + TMH + 0.08, fill=(120, 140, 70), outline=INK, w=1)
    sh.rect(TMX + TMH + 0.02, TMY - TMH, TMX + TMH + 0.08, TMY + TMH + 0.08, fill=(120, 140, 70), outline=INK, w=1)
    sh.text(TMX + 0.15, TMY - 0.05, "TEMPAT MANDI", size=34, bold=True, bg="white")
    sh.text(TMX + 0.15, TMY - 0.30, "±4.0 m² · AL +0.15", size=24, bg="white")
    sh.text(TMX - 0.42, TMY + 0.38, "tempayan", size=20)
    # laluan batu ke tempat mandi
    for (x, y) in ((0.10, YN + 0.75), (0.14, YN + 1.25), (0.25, Y2 + 0.35), (0.80, Y2 + 0.90), (1.55, Y2 + 1.30),
                   (2.40, Y2 + 1.55), (3.25, Y2 + 1.70), (4.05, Y2 + 1.78)):
        sh.rect(x - 0.22, y - 0.20, x + 0.22, y + 0.20, outline=GREY, w=2)
    # ---- rantai ukuran (meter)
    pk = XW + PKG + PKW
    sh.dim([-pk, -XW - PKG, -XW, -XL, XL, XW, XW + PKG, pk], -1.85)
    sh.dim([-XW, XW], -2.40, label="8.59 (garis tengah dinding)")
    sh.dim([-pk, pk], -2.95, label="14.79 (keseluruhan termasuk parkir)")
    sh.dim([0, Y1, Y2], -pk - 0.55, horizontal=False)
    sh.dim([0, Y2], -pk - 1.05, horizontal=False, label="5.49")
    sh.dim([PKY1 - PKL, 0, Y1], -pk - 0.55 + 0.0, horizontal=False) if False else None
    sh.dim([0, Y1, Y2, TMY - TMH, TMY + TMH], pk + 0.55, horizontal=False)
    sh.dim([TMX - TMH, TMX + TMH], TMY + TMH + 0.45, label="2.00")
    sh.dim([-XL, -SX, SX, XL], 4.05 - 0.0 + 1.55) if False else None
    sh.text(-0.33, (YB0 + YN) / 2 - 0.20, "lebar\n1.22", size=22, anchor="r")
    # utara & petunjuk
    nx, ny = -7.6, 7.6
    sh.d.polygon([sh.P(nx, ny + 0.45), sh.P(nx - 0.18, ny - 0.20), sh.P(nx, ny - 0.05), sh.P(nx + 0.18, ny - 0.20)], fill=INK)
    sh.text(nx, ny - 0.45, "U ?\n(perlu disahkan)", size=26, bold=True)
    lx, ly = -6.7, 7.9
    items = [("kayu", "Dinding papan kayu (tebal 0.10)"), ("bata", "Dinding bata (0.115) — zon basah"),
             ("bilah", "Panel berbilah / tingkap"), ("tinggi", "Bukaan tinggi (atas aras potongan)"),
             ("putus", "Tepi bumbung / cucur (atas)")]
    for i, (kk, t) in enumerate(items):
        y = ly - i * 0.33
        if kk == "kayu":
            sh.rect(lx, y - 0.05, lx + 0.5, y + 0.05, fill=(60, 45, 35), outline=INK, w=2)
        elif kk == "bata":
            sh.rect(lx, y - 0.06, lx + 0.5, y + 0.06, fill="white", outline=INK, w=3)
            sh.hatch(lx, y - 0.06, lx + 0.5, y + 0.06, 0.05)
        elif kk == "bilah":
            wall(sh, "x", y, lx, lx + 0.5, 0.10, [(lx, lx + 0.5, "bilah")])
        elif kk == "tinggi":
            sh.dash((lx, y), (lx + 0.5, y), INK, 3, 0.08, 0.05)
        else:
            sh.dash((lx, y), (lx + 0.5, y), GREY, 2)
        sh.text(lx + 0.62, y, t, size=26, anchor="l")
    sh.text(2.2, 8.15, "AL = aras lantai siap dari aras tanah (±0.00, TBC)", size=26, col=GREY)
    scale_bar(sh, 2.6, -3.55)
    title_block(sh, "HP-01", "PELAN LANTAI", "Skala 1:50 @ A3 · ukuran dalam meter",
                ["Garis tengah dinding: lebar 3.07 + 2.45 + 3.07 = 8.59; dalam 3.66 + 1.83 = 5.49.",
                 "Pintu, perabot & tempat mandi = cadangan konsep. Asas ukuran: tafsiran PDF (inci) — TBC."])
    return sh.img


# =================================================================== HP-02 PELAN BUMBUNG
def tiles(sh, x0, x1, y0, y1, ridge_x, course=0.32, joint=0.30):
    """Corak genting dalam pandangan atas: barisan selari perabung + sambungan berselang."""
    sh.rect(x0, y0, x1, y1, fill=TILE, outline=None, w=0)
    xs = []
    x = ridge_x
    side = 1 if x1 > ridge_x + 0.01 else -1
    while (x <= x1 + 1e-6) if side > 0 else (x >= x0 - 1e-6):
        xs.append(x)
        x += side * course
    for i, xx in enumerate(xs):
        sh.line([(xx, y0), (xx, y1)], TILE_D, 2)
        if i + 1 < len(xs):
            nx = xs[i + 1]
            off = (i % 2) * joint / 2
            yy = y0 + off
            while yy < y1:
                sh.line([(xx, yy), (nx, yy)], TILE_D, 1)
                yy += joint


def pelan_bumbung():
    sh = Sheet(50, 0.6, 3.35, PW / 2 - 60, 1600)
    # konteks parkir & tapak (nipis)
    for s in (-1, 1):
        x0, x1 = sorted((s * (XW + PKG), s * (XW + PKG + PKW)))
        sh.rect(x0, PKY1 - PKL, x1, PKY1, fill=None, outline=LG, w=2)
    # dinding bawah bumbung (garis putus)
    for s in (-1, 1):
        x0, x1 = sorted((s * XW, s * XL))
        sh.dash_rect(x0, 0, x1, Y1, GREY, 2)
        x0, x1 = sorted((s * XW, s * XN))
        sh.dash_rect(x0, Y1, x1, Y2, GREY, 2)
    # papak simen bilik air (jalur dalam) & bumbung pelantar & bumbung penghubung
    for s in (-1, 1):
        x0, x1 = sorted((s * (XN - TB / 2 - 0.04), s * EAVE_I))
        sh.rect(x0, Y1, x1, Y2 + 0.10, fill=(215, 215, 210), outline=INK, w=3)
    sh.rect(-(XN - TB / 2), Y1 - 0.02, XN - TB / 2, YN + 0.30, fill=(200, 205, 210), outline=INK, w=3)
    for i in range(1, 7):
        x = -(XN - TB / 2) + i * 2 * (XN - TB / 2) / 7
        sh.line([(x, Y1), (x, YN + 0.30)], (150, 155, 160), 1)
    sh.arrow((0.25, Y1 + 0.20), (0.25, YN + 0.15), INK, 3, 0.14)
    sh.rect(-EAVE_I, LY0, EAVE_I, LY1, fill=(200, 205, 210), outline=INK, w=3)
    for i in range(1, 11):
        x = -EAVE_I + i * 2 * EAVE_I / 11
        sh.line([(x, LY0), (x, LY1)], (150, 155, 160), 1)
    sh.arrow((0, 0.3), (0, 3.2), INK, 3, 0.16)
    sh.text(0, 1.6, "BUMBUNG\nPENGHUBUNG\nlogam berpenebat\ncerun ±1°\nke belakang", size=26, bg=(255, 255, 255, 200))
    sh.text(0, YN + 0.55, "bumbung pelantar\ntangga belakang", size=22)
    sh.circle(-(XN - TB / 2) + 0.07, YN + 0.36, 0.05, fill=INK)
    for s in (-1, 1):
        sh.text(s * 0.90, Y2 + 0.32, "papak\nsimen", size=20)
    # dua bumbung pelana genting
    for s, n in ((-1, 1), (1, 2)):
        xi, xo = s * EAVE_I, s * EAVE_O
        r = s * XC
        a, b = sorted((xi, r))
        tiles(sh, a, b, -OHF, Y2 + OHB, r)
        a, b = sorted((r, xo))
        tiles(sh, a, b, -OHF, Y2 + OHB, r)
        x0, x1 = sorted((xi, xo))
        sh.rect(x0, -OHF, x1, Y2 + OHB, fill=None, outline=INK, w=5)
        sh.line([(r, -OHF), (r, Y2 + OHB)], INK, 9)                     # perabung
        sh.circle(r, -OHF, 0.09, fill=INK)                              # tunjuk langit
        for dx in (-1, 1):
            sh.arrow((r + dx * 0.25, 1.2), (r + dx * 1.35, 1.2), INK, 3, 0.15)
            sh.text(r + dx * 0.80, 1.38, f"{PITCH:.0f}°", size=30, bold=True, bg=TILE)
        sh.text(r, 3.0, f"BUMBUNG PELANA {n}\nGENTING TANAH LIAT\n(terracotta)", size=30, bold=True, bg=(255, 255, 255, 215))
        # talang & paip turun (cucur luar)
        g0, g1 = sorted((xo, xo + s * 0.15))
        sh.rect(g0, -OHF, g1, Y2 + OHB + 0.05, fill=(90, 70, 55), outline=INK, w=2)
        sh.circle(xo + s * 0.09, Y2 + OHB - 0.05, 0.06, fill="white", outline=INK, w=3)
        sh.text(xo + s * 0.62, Y2 + OHB - 0.05, "paip\nturun", size=22)
    for s in (-1, 1):                                                   # dinding di bawah (garis putus, atas genting)
        x0, x1 = sorted((s * XW, s * XL))
        sh.dash_rect(x0, 0, x1, Y1, (60, 60, 60), 2)
        x0, x1 = sorted((s * XW, s * XN))
        sh.dash_rect(x0, Y1, x1, Y2, (60, 60, 60), 2)
    sh.text(XC + 0.25, -OHF - 0.30, "perabung", size=24, anchor="l")
    sh.text(EAVE_O + 0.35, 2.4, "talang", size=24, anchor="l")
    # bumbung tempat mandi
    hw = 0.88 + 0.35
    tiles(sh, TMX - hw, TMX, TMY - 1.30, TMY + 1.30, TMX)
    tiles(sh, TMX, TMX + hw, TMY - 1.30, TMY + 1.30, TMX)
    sh.rect(TMX - hw, TMY - 1.30, TMX + hw, TMY + 1.30, outline=INK, w=5)
    sh.line([(TMX, TMY - 1.30), (TMX, TMY + 1.30)], INK, 8)
    for dx in (-1, 1):
        sh.arrow((TMX + dx * 0.15, TMY - 0.6), (TMX + dx * 1.0, TMY - 0.6), INK, 3, 0.13)
    sh.text(TMX, TMY + 0.30, "TEMPAT MANDI\ngenting · 30°", size=26, bold=True, bg=(255, 255, 255, 215))
    # ukuran
    sh.dim([-EAVE_O, -XW, -XC, -EAVE_I, EAVE_I, XC, XW, EAVE_O], -1.55)
    sh.dim([-EAVE_O, EAVE_O], -2.10, label=f"{2 * EAVE_O:.2f} (tepi cucur ke tepi cucur)")
    sh.dim([-OHF, 0, Y2, Y2 + OHB], -EAVE_O - 0.75, horizontal=False)
    sh.dim([TMY - 1.30, TMY + 1.30], TMX + hw + 0.55, horizontal=False)
    sh.dim([TMX - hw, TMX + hw], TMY + 1.30 + 0.45)
    # nota
    notes = [f"Cerun bumbung pelana {PITCH:.0f}° · rabung +4.11 · atas dinding +3.17",
             "Cucur: sisi luar 0.75, hadapan 0.75, belakang 0.30, sisi dalam 0.15",
             "Genting tanah liat atas reng, kasau kayu @450, lapik anyaman buluh",
             "Air hujan: talang luar → paip turun belakang; bumbung penghubung → belakang"]
    for i, t in enumerate(notes):
        sh.text(-7.6, 8.30 - i * 0.30, "• " + t, size=28, anchor="l")
    scale_bar(sh, 2.0, -2.55)
    title_block(sh, "HP-02", "PELAN BUMBUNG (GENTING)", "Skala 1:50 @ A3 · ukuran dalam meter",
                ["Garis putus = dinding di bawah bumbung. Corak = genting tanah liat (barisan selari perabung).",
                 "Bumbung penghubung & pelantar: logam berpenebat warna terracotta (cadangan)."])
    return sh.img


# =================================================================== HP-03/04 ELEVASI
ELEV = {   # kamera: lokasi, skala orto (m), fungsi paksi mendatar
    "D2": dict(L=(1.2, -30.0, 2.95), S=16.4, u=lambda x, y: x - 1.2, title="ELEVASI HADAPAN"),
    "D6": dict(L=(1.2, 40.0, 2.95), S=16.4, u=lambda x, y: -(x - 1.2), title="ELEVASI BELAKANG"),
    "D5": dict(L=(-30.0, 3.3, 2.50), S=12.8, u=lambda x, y: -(y - 3.3), title="ELEVASI SISI KIRI"),
    "D3": dict(L=(30.0, 3.3, 2.50), S=12.8, u=lambda x, y: y - 3.3, title="ELEVASI SISI KANAN"),
}
SC_E = 75


def elev_image(key):
    col = Image.open(os.path.join(RAW, f"HP_{key}_warna.png")).convert("RGB")
    ln = Image.open(os.path.join(RAW, f"HP_{key}_garis.png")).convert("L")
    col = ImageEnhance.Color(col).enhance(0.75)
    col = Image.blend(col, Image.new("RGB", col.size, "white"), 0.30)
    ln = ln.point(lambda v: 0 if v < 140 else 255)
    out = ImageChops.multiply(col, Image.merge("RGB", (ln, ln, ln)))
    return out


def elev_place(sh_img, key, x0, y0, umin, umax, zmin, zmax):
    """Letak elevasi pada skala 1:75; pulangkan fungsi world->px pada helaian."""
    e = ELEV[key]
    img = elev_image(key)
    W, H = img.size
    ppm = W / e["S"]
    k = 1000 / SC_E * MM
    f = k / ppm

    def to_img(u, z):
        return W / 2 + u * ppm, H / 2 - (z - e["L"][2]) * ppm
    a, b = to_img(umin, zmax), to_img(umax, zmin)
    crop = img.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1])))
    crop = crop.resize((int(crop.width * f), int(crop.height * f)), Image.LANCZOS)
    sh_img.paste(crop, (int(x0), int(y0)))

    def P(u, z):
        return x0 + (u - umin) * k, y0 + (zmax - z) * k
    return P, k


def elev_annot(sh, d, P, k, key, umin, umax):
    e = ELEV[key]
    u = e["u"]
    gx0, gy = P(umin, 0)
    gx1, _ = P(umax, 0)
    d.line([(gx0, gy), (gx1, gy)], fill=INK, width=6)
    # aras
    lv = [(0.0, "±0.00 aras tanah"), (ZF, "+0.76 aras lantai"), (ZW, "+3.17 atas dinding"), (ZR, "+4.11 rabung")]
    if key in ("D6", "D3", "D5"):
        lv.insert(1, (ZBA, "+0.30 lantai bilik air"))
    xr = P(umax, 0)[0] + 40
    for z, t in lv:
        px, py = P(umax, z)
        for xx in range(int(P(umin, 0)[0]), int(px), 30):
            d.line([(xx, py), (xx + 14, py)], fill=LG, width=2)
        d.polygon([(xr, py), (xr - 16, py - 24), (xr + 16, py - 24)], fill=(150, 62, 36))
        d.text((xr + 26, py - 34), t, font=F(34, True), fill=INK)
    # rantai ukuran mendatar
    if key in ("D2", "D6"):
        pts = sorted([u(-XW, 0), u(-XL, 0), u(XL, 0), u(XW, 0)])
        pts2 = sorted([u(-EAVE_O, 0), u(EAVE_O, 0)])
        tm = sorted([u(TMX - TMH, 0), u(TMX + TMH, 0)])
    else:
        sgn = 1
        pts = sorted([u(0, 0), u(0, Y1), u(0, Y2)])
        pts2 = sorted([u(0, -OHF), u(0, Y2 + OHB)])
        tm = sorted([u(0, TMY - TMH), u(0, TMY + TMH)])

    def chain(vals, yoff, label=None):
        y = gy + yoff
        xs = [P(v, 0)[0] for v in vals]
        d.line([(xs[0], y), (xs[-1], y)], fill=INK, width=2)
        for x in xs:
            d.line([(x, y - 18), (x, y + 18)], fill=INK, width=2)
            d.line([(x - 10, y + 10), (x + 10, y - 10)], fill=INK, width=4)
        for a, b, va, vb in zip(xs[:-1], xs[1:], vals[:-1], vals[1:]):
            t = label if label else f"{abs(vb - va):.2f}"
            f = F(32)
            w = d.textlength(t, font=f)
            d.text(((a + b) / 2 - w / 2, y - 46), t, font=f, fill=INK)
    chain(pts, 70)
    chain(pts2, 150, f"{abs(pts2[1] - pts2[0]):.2f} (tepi cucur)")
    if (min(tm) > umin and max(tm) < umax):
        chain(tm, 70, "2.00 tempat mandi")
    # tinggi keseluruhan (kiri)
    x = P(umin, 0)[0] - 60
    for z in (0, ZF, ZW, ZR):
        d.line([(x - 18, P(umin, z)[1]), (x + 18, P(umin, z)[1])], fill=INK, width=2)
    d.line([(x, P(umin, ZR)[1]), (x, P(umin, 0)[1])], fill=INK, width=2)
    for a, b in ((0, ZF), (ZF, ZW), (ZW, ZR)):
        t = f"{b - a:.2f}"
        f = F(30)
        ti = Image.new("RGBA", (int(d.textlength(t, font=f)) + 10, 44), (255, 255, 255, 0))
        ImageDraw.Draw(ti).text((5, 2), t, font=f, fill=INK)
        ti = ti.rotate(90, expand=True)
        y = (P(umin, a)[1] + P(umin, b)[1]) / 2
        sh.paste(ti, (int(x - 50), int(y - ti.height / 2)), ti)


def tag(d, xy, anchor_xy, t, size=30):
    f = F(size)
    lines = t.split("\n")
    w = max(d.textlength(s, font=f) for s in lines)
    h = size * 1.25 * len(lines)
    x, y = xy
    d.line([anchor_xy, (x + (0 if anchor_xy[0] < x else w), y + h / 2)], fill=INK, width=2)
    d.ellipse([anchor_xy[0] - 6, anchor_xy[1] - 6, anchor_xy[0] + 6, anchor_xy[1] + 6], fill=INK)
    d.rectangle([x - 8, y - 4, x + w + 8, y + h + 2], fill="white", outline=INK, width=2)
    for i, s in enumerate(lines):
        d.text((x, y + i * size * 1.25), s, font=f, fill=INK)


def sheet_elev(code, title, keys, ranges, labels):
    img = Image.new("RGB", (PW, PH), "white")
    d = ImageDraw.Draw(img, "RGBA")
    y = 150
    for key in keys:
        umin, umax, zmin, zmax = ranges[key]
        x0 = 520
        P, k = elev_place(img, key, x0, y + 70, umin, umax, zmin, zmax)
        d.text((x0, y), f"{ELEV[key]['title']}  ·  skala 1:{SC_E}", font=F(46, True), fill=INK)
        elev_annot(img, d, P, k, key, umin, umax)
        e = ELEV[key]
        items = []
        for (wx, wy, wz), t in labels.get(key, []):
            items.append((P(e["u"](wx, wy), wz), t))
        items.sort(key=lambda it: it[0][1])
        top_y = y + 60
        bot_y = P(umin, zmin)[1]
        col_x = P(umax, 0)[0] + 560
        cur = top_y
        hs = [(28 * 1.25 * len(t.split("\n")) + 30) for _, t in items]
        total = sum(hs)
        cur = max(top_y, min(items[0][0][1] - 40 if items else top_y, bot_y - total))
        for ((ax_, ay_), t), h in zip(items, hs):
            ty = max(cur, min(ay_ - h / 2, bot_y - h))
            tag(d, (col_x, ty), (ax_, ay_), t, size=28)
            cur = ty + h
        y = P(umin, zmin)[1] + 230
    sh = Sheet(SC_E, 0, 0, 0, 0)
    sh.img, sh.d = img, d
    k = 1000 / SC_E * MM
    for i in range(5):
        x = 520 + i * k
        d.rectangle([x, PH - 520, x + k, PH - 505], fill=INK if i % 2 == 0 else "white", outline=INK, width=3)
        d.text((x - 8, PH - 495), str(i), font=F(28), fill=INK)
    d.text((520 + 5 * k - 8, PH - 495), "5 m", font=F(28), fill=INK)
    title_block(sh, code, title, f"Skala 1:{SC_E} @ A3 · ukuran & aras dalam meter",
                ["Dijana terus daripada model induk 3D (kamera ortografik) — sepadan dengan pelan & render.",
                 "Bumbung: genting tanah liat terracotta, cerun 26°; tempat mandi: genting, cerun 30°."])
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    pages = []
    p1 = pelan_lantai(); p1.save(os.path.join(OUT, "HP-01_Pelan_Lantai.png")); pages.append(p1)
    p2 = pelan_bumbung(); p2.save(os.path.join(OUT, "HP-02_Pelan_Bumbung.png")); pages.append(p2)
    have = all(os.path.exists(os.path.join(RAW, f"HP_{k}_garis.png")) for k in ELEV)
    if have:
        R = {"D2": (-6.5, 5.7, -0.4, 4.9), "D6": (-5.7, 6.5, -0.4, 4.9),
             "D5": (-5.6, 4.4, -0.4, 4.9), "D3": (-4.4, 5.6, -0.4, 4.9)}
        LB = {
            "D2": [((-XC, 0, 3.70), "Bumbung pelana — genting tanah liat\n(terracotta), cerun 26°"),
                   ((-XC, 0, 2.86), "Jalur kerawang (bukaan tinggi)"),
                   ((0.0, -0.3, 2.85), "Papan tanda ANJUNG DANGAU TERAPI"),
                   ((-XW + 0.40, 0, 1.70), "Panel berbilah kayu"),
                   ((-XC, 0, 1.60), "Tingkap kaca kabur + langsir"),
                   ((-XC, 0, 1.05), "Panel rendah berbilah"),
                   ((-0.75, 0, 1.20), "Pagar berjeriji + tiang berbola"),
                   ((0.0, 0, 0.45), "Tangga tengah — 5 aras naik"),
                   ((-XW, 0, 0.35), "Tiang kayu atas pelapik konkrit"),
                   ((TMX, TMY, 2.75), "Tempat mandi — bumbung genting 30°")],
            "D6": [((XC, Y2, 3.70), "Bumbung pelana — genting tanah liat 26°"),
                   ((2.85, Y2, 2.80), "Bilah udara bilik air"),
                   ((0.0, Y1, 2.60), "Bumbung pelantar tangga belakang"),
                   ((XC, Y2, 1.50), "Dinding bata terdedah — bilik air\n(binaan simen atas tapak)"),
                   ((0.0, Y1, 0.40), "Bukaan & tangga belakang (5 aras)"),
                   ((TMX, TMY + 1.05, 1.20), "Tempat mandi: skrin buluh,\ntempayan + paip di dalam")],
            "D5": [((-XW, 1.5, 3.70), "Bumbung pelana — genting 26°"),
                   ((-XW, 1.8, 2.86), "Jalur kerawang 7 panel"),
                   ((-XW, 0.36, 1.70), "Panel berbilah"),
                   ((-XW, 1.83, 1.40), "4 panel penuh berbingkai\n(privasi)"),
                   ((-XW, 4.60, 1.50), "Dinding bata — bilik air"),
                   ((-XW, 4.60, 2.75), "Bilah udara bilik air"),
                   ((-XW, 0.0, 0.35), "Tiang kayu atas pelapik")],
            "D3": [((XW, 1.5, 3.70), "Bumbung pelana — genting 26°"),
                   ((XW, 1.83, 1.40), "4 panel penuh berbingkai"),
                   ((XW, 4.60, 1.50), "Dinding bata — bilik air"),
                   ((TMX + 1.0, TMY, 2.75), "Tempat mandi — genting 30°"),
                   ((TMX + 1.05, TMY, 1.00), "Skrin buluh tempat mandi")],
        }
        p3 = sheet_elev("HP-03", "ELEVASI HADAPAN & BELAKANG", ["D2", "D6"], R, LB)
        p3.save(os.path.join(OUT, "HP-03_Elevasi_Hadapan_Belakang.png")); pages.append(p3)
        p4 = sheet_elev("HP-04", "ELEVASI SISI KIRI & KANAN", ["D5", "D3"], R, LB)
        p4.save(os.path.join(OUT, "HP-04_Elevasi_Sisi_Kiri_Kanan.png")); pages.append(p4)
    pages[0].save(os.path.join(OUT, "Set_Pelan_Rumah_ADT.pdf"), save_all=True, append_images=pages[1:], resolution=300)
    print("HALAMAN", len(pages))


if __name__ == "__main__":
    main()
