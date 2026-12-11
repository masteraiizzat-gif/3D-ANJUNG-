"""
Enjin lukisan 2D vektor untuk set pelan teknikal ADT (Rev. 01).
Kertas dalam mm (A1 841 x 594). Model dalam meter.
Satu panggilan melukis ke SVG (kertas) dan, jika diminta, ke DXF (ruang model).
Mod: 'warna' (gaya CAD berwarna) atau 'hp' (hitam-putih tulen).
"""
import math
from xml.sax.saxutils import escape
from PIL import ImageFont

FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONTB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
_F = ImageFont.truetype(FONT, 100)
_FB = ImageFont.truetype(FONTB, 100)


def text_w(s, size, bold=False):
    f = _FB if bold else _F
    return max((f.getlength(line) for line in str(s).split("\n")), default=0) / 100 * size


# ------------------------------------------------------------------- gaya
# warna CAD: putih latar, garis hitam, perabot kelabu, dimensi biru gelap,
# landskap hijau lembut, air biru muda, TBC merah
COL = {
    "black": "#000000", "wall_fill": "#8f8f8f", "furn": "#7a7a7a", "dim": "#14286e",
    "land": "#4f8f4a", "land_fill": "#dcefd4", "water": "#3b8cc4", "water_fill": "#cfe8f6",
    "tbc": "#d0021b", "grey": "#9a9a9a", "light": "#f2f2f2", "glass": "#3b8cc4",
    "c_pub": "#14286e", "c_oku": "#1d8a3a", "c_staff": "#d9822b", "c_esc": "#d0021b",
    "c_f": "#b0307a", "a_rawat": "#f6dcc0", "a_servis": "#dcd3ee", "a_sirk": "#fbf1b8",
    "a_zon": "#d6ecd2", "a_tangga": "#e3e3e3", "a_anjung": "#cfe3dc", "road": "#d9d9d9", "hard": "#efe9df",
    "gravel": "#e8e1d3", "el_wall_fill": "#f5f2ea", "el_plinth_fill": "#d6cfbf", "el_roof_fill": "#e7b595",
    "el_glass_fill": "#d5eaf7", "el_frost_fill": "#bfcfdb", "el_band_fill": "#e4dfd3", "el_bamboo": "#8a7a3c",
}


def C(mode, key):
    if mode == "hp":
        if key.endswith("fill") or key.startswith("a_") or key in ("light", "road", "hard", "gravel"):
            return "none"
        return "#000000"
    return COL[key]


class Sheet:
    def __init__(self, w=841.0, h=594.0, mode="warna"):
        self.w, self.h, self.mode = w, h, mode
        self.el = []
        self.defs = []

    # ---------------------------------------------------------- primitif
    def _st(self, stroke, sw, dash=None, fill="none", op=None):
        s = f'stroke="{stroke}" stroke-width="{sw:.3f}" fill="{fill}"'
        if dash:
            s += f' stroke-dasharray="{" ".join(f"{d:.2f}" for d in dash)}"'
        if op is not None:
            s += f' fill-opacity="{op}"'
        return s + ' stroke-linecap="butt" stroke-linejoin="miter"'

    def line(self, x0, y0, x1, y1, stroke="#000", sw=0.25, dash=None):
        self.el.append(f'<line x1="{x0:.3f}" y1="{y0:.3f}" x2="{x1:.3f}" y2="{y1:.3f}" {self._st(stroke, sw, dash)}/>')

    def poly(self, pts, stroke="#000", sw=0.25, fill="none", closed=False, dash=None, op=None):
        if len(pts) < 2:
            return
        d = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        tag = "polygon" if closed else "polyline"
        self.el.append(f'<{tag} points="{d}" {self._st(stroke, sw, dash, fill, op)}/>')

    def rect(self, x, y, w, h, stroke="#000", sw=0.25, fill="none", dash=None, rx=0):
        r = f' rx="{rx}"' if rx else ""
        self.el.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}"{r} {self._st(stroke, sw, dash, fill)}/>')

    def circle(self, cx, cy, r, stroke="#000", sw=0.25, fill="none", dash=None):
        self.el.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" {self._st(stroke, sw, dash, fill)}/>')

    def text(self, x, y, s, size=3.0, anchor="start", fill="#000", bold=False, rot=0, italic=False,
             lh=1.25, valign="base"):
        lines = str(s).split("\n")
        if valign == "mid":
            y = y - (len(lines) - 1) * size * lh / 2 + size * 0.35
        elif valign == "top":
            y = y + size * 0.8
        for i, ln in enumerate(lines):
            yy = y + i * size * lh
            tr = f' transform="rotate({rot:.2f} {x:.3f} {y:.3f})"' if rot else ""
            self.el.append(
                f'<text x="{x:.3f}" y="{yy:.3f}" font-family="Liberation Sans, Arial, sans-serif" '
                f'font-size="{size:.2f}" text-anchor="{anchor}" fill="{fill}"'
                f'{" font-weight=\"bold\"" if bold else ""}{" font-style=\"italic\"" if italic else ""}{tr}>'
                f'{escape(ln)}</text>')

    def hatch_rect(self, x, y, w, h, stroke="#000", sw=0.13, sp=1.2, ang=45):
        # garis 45 darjah dipotong ke segi empat
        if w <= 0 or h <= 0:
            return
        c0, c1 = -h, w
        c = c0 + (sp - (c0 % sp))
        while c < c1:
            # garis: u - v = c  (u ke kanan, v ke atas dari bucu bawah-kiri)
            pts = []
            for (u, v) in ((c, 0), (c + h, h), (0, -c), (w, w - c)):
                if -1e-9 <= u <= w + 1e-9 and -1e-9 <= v <= h + 1e-9:
                    pts.append((u, v))
            pts = sorted(set((round(a, 6), round(b, 6)) for a, b in pts))
            if len(pts) >= 2:
                (u0, v0), (u1, v1) = pts[0], pts[-1]
                self.line(x + u0, y + h - v0, x + u1, y + h - v1, stroke, sw)
            c += sp

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}">\n<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#ffffff"/>\n'
                + "\n".join(self.el) + "\n</svg>\n")


class View:
    """Pandangan model (m) -> kertas (mm) pada skala 1:s. ox,oy = kedudukan
    kertas bagi titik model (0,0). Paksi-y model ke atas."""

    def __init__(self, sheet, ox, oy, scale, dxf=None, dxf_off=(0.0, 0.0)):
        self.s, self.ox, self.oy, self.k = sheet, ox, oy, 1000.0 / scale
        self.scale = scale
        self.mode = sheet.mode
        self.dxf = dxf          # senarai entiti, atau None
        self.doff = dxf_off

    def P(self, x, y):
        return self.ox + x * self.k, self.oy - y * self.k

    def mm(self, d):  # mm kertas -> m model
        return d / self.k

    def _dx(self, *ent):
        if self.dxf is not None:
            self.dxf.append(ent)

    def _o(self, x, y):
        return (x + self.doff[0], y + self.doff[1])

    # ---------------------------------------------------------- model
    def line(self, x0, y0, x1, y1, stroke="#000", sw=0.25, dash=None, layer="0"):
        a, b = self.P(x0, y0), self.P(x1, y1)
        self.s.line(*a, *b, stroke, sw, dash)
        self._dx("line", layer, self._o(x0, y0), self._o(x1, y1))

    def poly(self, pts, stroke="#000", sw=0.25, fill="none", closed=False, dash=None, layer="0", op=None):
        self.s.poly([self.P(x, y) for x, y in pts], stroke, sw, fill, closed, dash, op)
        self._dx("poly", layer, [self._o(x, y) for x, y in pts], closed)

    def rect(self, x0, y0, x1, y1, stroke="#000", sw=0.25, fill="none", dash=None, layer="0"):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], stroke, sw, fill, True, dash, layer)

    def circle(self, cx, cy, r, stroke="#000", sw=0.25, fill="none", dash=None, layer="0"):
        px, py = self.P(cx, cy)
        self.s.circle(px, py, r * self.k, stroke, sw, fill, dash)
        self._dx("circle", layer, self._o(cx, cy), r)

    def arc(self, cx, cy, r, a0, a1, stroke="#000", sw=0.25, dash=None, layer="0", n=18):
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        self.poly(pts, stroke, sw, "none", False, dash, layer)

    def text(self, x, y, s, size=3.0, anchor="start", fill="#000", bold=False, rot=0, layer="TEXT",
             valign="base", italic=False):
        px, py = self.P(x, y)
        self.s.text(px, py, s, size, anchor, fill, bold, rot, italic=italic, valign=valign)
        if self.dxf is not None:
            al = {"start": 0, "middle": 1, "end": 2}[anchor]
            lines = str(s).split("\n")
            h = size / self.k
            n = len(lines)
            for i, ln in enumerate(lines):
                if valign == "mid":
                    yy = y + (n - 1) * h * 1.25 / 2 - i * h * 1.25 - h * 0.35
                elif valign == "top":
                    yy = y - h * 0.8 - i * h * 1.25
                else:
                    yy = y - i * h * 1.25
                self._dx("text", layer, self._o(x, yy), ln, h, al, -rot)

    def hatch_rect(self, x0, y0, x1, y1, stroke="#000", sw=0.13, sp=1.2):
        a = self.P(x0, y1)
        self.s.hatch_rect(a[0], a[1], (x1 - x0) * self.k, (y1 - y0) * self.k, stroke, sw, sp)


# ------------------------------------------------------------- dimensi
def dim_chain(v, pts, axis, at, ref, fmt, layer="A-DIM", tsize=2.6, color=None, label=None,
              tbc_idx=(), ext_gap=1.2):
    """Rantai dimensi.
    axis='x': titik pts ialah koordinat-x; garis dimensi pada y=at (model);
              garis sambungan bermula dari y=ref.
    axis='y': titik pts ialah koordinat-y; garis dimensi pada x=at.
    fmt(m) -> teks.  tbc_idx: indeks segmen yang ditanda merah."""
    mode = v.mode
    col = color or C(mode, "dim")
    tb = C(mode, "tbc")
    g = v.mm(ext_gap)
    ov = v.mm(1.5)
    sgn = 1 if at > ref else -1
    pts = list(pts)
    for p in pts:
        if axis == "x":
            v.line(p, ref + sgn * g, p, at + sgn * ov, col, 0.13, layer=layer)
        else:
            v.line(ref + sgn * g, p, at + sgn * ov, p, col, 0.13, layer=layer)
    if axis == "x":
        v.line(pts[0] - ov, at, pts[-1] + ov, at, col, 0.18, layer=layer)
    else:
        v.line(at, pts[0] - ov, at, pts[-1] + ov, col, 0.18, layer=layer)
    t = v.mm(1.3)
    for p in pts:  # tanda 45 darjah
        if axis == "x":
            v.line(p - t, at - t, p + t, at + t, col, 0.45, layer=layer)
        else:
            v.line(at - t, p - t, at + t, p + t, col, 0.45, layer=layer)
    alt = 0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = b - a
        s = fmt(L)
        c = tb if i in tbc_idx else col
        fits = text_w(s, tsize) + 1.5 < L * v.k
        m = (a + b) / 2
        if fits:
            off = v.mm(0.9)
        else:
            off = v.mm(0.9 + tsize * 1.3) if alt % 2 == 0 else -v.mm(0.9 + tsize)
            alt += 1
        if axis == "x":
            v.text(m, at + off, s, tsize, "middle", c, layer=layer)
        else:
            v.text(at - off, m, s, tsize, "middle", c, rot=-90, layer=layer)
    if label:
        if axis == "x":
            v.text(pts[-1] + v.mm(4), at - v.mm(0.9), label, 2.0, "start", col, italic=True, layer=layer)
        else:
            v.text(at, pts[-1] + v.mm(4), label, 2.0, "middle", col, italic=True, layer=layer)


# ------------------------------------------------------------- DXF
def write_dxf(path, ents, layers):
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 6      # meter
    doc.header["$MEASUREMENT"] = 1
    for name, (aci, lt) in layers.items():
        if name not in doc.layers:
            doc.layers.add(name, color=aci, linetype=lt if lt in doc.linetypes else "Continuous")
    msp = doc.modelspace()
    for e in ents:
        kind, layer = e[0], e[1]
        if layer not in doc.layers:
            doc.layers.add(layer, color=7)
        if kind == "line":
            msp.add_line(e[2], e[3], dxfattribs={"layer": layer})
        elif kind == "poly":
            msp.add_lwpolyline(e[2], close=e[3], dxfattribs={"layer": layer})
        elif kind == "circle":
            msp.add_circle(e[2], e[3], dxfattribs={"layer": layer})
        elif kind == "text":
            _, _, p, s, h, al, rot = e
            t = msp.add_text(s, height=h, dxfattribs={"layer": layer, "rotation": rot, "style": "OpenSans"})
            from ezdxf.enums import TextEntityAlignment as A
            t.set_placement(p, align={0: A.LEFT, 1: A.CENTER, 2: A.RIGHT}[al])
    doc.saveas(path)
