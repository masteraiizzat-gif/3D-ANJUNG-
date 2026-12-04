"""Suntingan walkthrough: jalur maklumat (label BM), penanda bernombor, peta kecil "Anda di sini",
segmen pelan/aksonometri & senja daripada render pegun, kemudian MP4 25 fps.

  python compose_walkthrough.py --storyboard   -> renders/walkthrough/Storyboard_Walkthrough.pdf (+ PNG)
  python compose_walkthrough.py --video        -> renders/walkthrough/ADT_Walkthrough_Pratonton_720p.mp4
  --q final                                    -> 1920x1080 daripada frames_final_raw
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt_shots import SHOTS, A, FPS, TOTAL, shot_at, Y1, Y2  # noqa

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WT = os.path.join(ROOT, "renders", "walkthrough")
FINAL = "--q" in sys.argv and sys.argv[sys.argv.index("--q") + 1] == "final"
W = 1920 if FINAL else 1280
K = W / 1280
IH = int(600 * K)            # tinggi kawasan imej
BH = int(120 * K)            # jalur maklumat
H = IH + BH
RAW = os.path.join(WT, "frames_final_raw" if FINAL else "frames_raw")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ACC = (196, 110, 70)
BAR = (36, 28, 24)
CREAM = (240, 230, 212)
XW, XL = 4.2926, 1.2235
SEG = {"1": "LUARAN", "2": "LOBI", "3": "SAYAP KIRI", "4": "SAYAP KANAN", "5": "PELAN", "6": "KEMASAN", "7": "SENJA"}
_FC = {}


def F(sz, bold=False):
    key = (int(sz * K), bold)
    if key not in _FC:
        _FC[key] = ImageFont.truetype(FB if bold else FR, key[0])
    return _FC[key]


def tc(f):
    s = (f - 1) / FPS
    return f"{int(s // 60):02d}:{s % 60:04.1f}"


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ peta asas (pelan D1, model induk)
_PLAN = {}


def plan_base():
    if "img" in _PLAN:
        return _PLAN
    p = os.path.join(ROOT, "renders", "_mentah", "D1_Pelan_Lantai.png")
    m = json.load(open(p.replace(".png", ".json")))
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    a = m["pts"]["d_x_-XW"]
    ppm = m["px_per_m"]
    _PLAN.update(img=bg.convert("RGB"), ppm=ppm, ox=a[0] + XW * ppm, oy=a[1])
    return _PLAN


def w2p(x, y):
    pb = plan_base()
    return pb["ox"] + x * pb["ppm"], pb["oy"] - y * pb["ppm"]


def plan_crop(x0, x1, y0, y1):
    pb = plan_base()
    a, b = w2p(x0, y1), w2p(x1, y0)
    return pb["img"].crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))), (x0, x1, y0, y1)


_MINI = {}


def minimap(size_h):
    if size_h in _MINI:
        return _MINI[size_h]
    im, ext = plan_crop(-7.7, 7.7, -1.6, 8.6)
    s = size_h / im.height
    im = im.resize((int(im.width * s), size_h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, max(9, int(10 * K)))
    for t, (x, y) in (("BU1", (-2.76, 1.7)), ("BU2", (2.76, 1.7)), ("LOBI", (0, 2.2)), ("BA1", (-2.76, 4.6)),
                      ("BA2", (2.76, 4.6)), ("MANDI", (5.45, 7.25))):
        px = (x - ext[0]) / (ext[1] - ext[0]) * im.width
        py = (ext[3] - y) / (ext[3] - ext[2]) * im.height
        tw = d.textlength(t, font=f)
        d.rectangle([px - tw / 2 - 2, py - 7 * K, px + tw / 2 + 2, py + 6 * K], fill=(255, 255, 255))
        d.text((px - tw / 2, py - 7 * K), t, font=f, fill=(30, 30, 30))
    _MINI[size_h] = (im, ext)
    return _MINI[size_h]


def where(cam):
    x, y = cam[0], cam[1]
    if abs(y - Y1) < 0.35 and 3.2 < abs(x) < 4.1:
        return f"Bukaan Bilik Air {1 if x < 0 else 2}"
    if 3.29 <= y <= 4.6 and abs(x) < 0.74:
        return "Tangga belakang"
    if (y > 4.6 and abs(x) < 0.74) or y > Y2:
        return "Halaman belakang"
    if y >= Y1 and abs(x) > 0.74:
        return f"Bilik Air {1 if x < 0 else 2}"
    if 0 <= y < Y1 and abs(x) > XL:
        return f"Bilik Urut {1 if x < 0 else 2}"
    if 0 <= y < Y1 + 0.1 and abs(x) <= XL:
        return "Lobi"
    if -0.65 <= y < 0.9 and abs(x) < 0.7:
        return "Tangga"
    return "Laluan taman"


# ------------------------------------------------------------------ jalur maklumat & penanda
def draw_bar(img, f, s, title, sub, items, alpha_items, cam=None):
    d = ImageDraw.Draw(img)
    d.rectangle([0, IH, W, H], fill=BAR)
    d.rectangle([0, IH, W, IH + int(3 * K)], fill=ACC)
    sn = s["id"][1:3].lstrip("0")
    d.text((20 * K, IH + 12 * K), f"{int(sn):02d} · {s['seg']}   {tc(f)}", font=F(14, True), fill=ACC)
    ts = 24
    while ts > 14 and d.textlength(title, font=F(ts, True)) > 420 * K:
        ts -= 1
    d.text((20 * K, IH + 34 * K), title, font=F(ts, True), fill=(255, 255, 255))
    if sub:
        ss = 14
        while ss > 10 and d.textlength(sub, font=F(ss)) > 425 * K:
            ss -= 1
        d.text((20 * K, IH + 70 * K), sub, font=F(ss), fill=CREAM)
    d.text((20 * K, IH + 94 * K), "Konsep reka bentuk awal — perabot, pintu & ukuran: cadangan",
           font=F(11), fill=(160, 150, 140))
    # senarai item bernombor (2 lajur jika > 4)
    rows = 4 if len(items) <= 4 else 3
    colw = 400 * K if len(items) <= 4 else 238 * K
    x0, y0 = 462 * K, IH + 16 * K
    for i, (txt, _) in enumerate(items):
        a = alpha_items[i] if i < len(alpha_items) else 1
        if a <= 0:
            continue
        col = tuple(int(BAR[j] + (c - BAR[j]) * a) for j, c in enumerate((255, 255, 255)))
        cx = x0 + (i // rows) * colw
        cy = y0 + (i % rows) * (24 if rows == 4 else 30) * K
        r = 9 * K
        d.ellipse([cx, cy, cx + 2 * r, cy + 2 * r], fill=tuple(int(BAR[j] + (c - BAR[j]) * a) for j, c in enumerate(ACC)))
        d.text((cx + r - 4 * K, cy + 1 * K), str(i + 1), font=F(12, True), fill=col)
        fs = 15
        while fs > 10 and d.textlength(txt, font=F(fs)) > colw - 2 * r - 14 * K:
            fs -= 1
        d.text((cx + 2 * r + 8 * K, cy + 1 * K), txt, font=F(fs), fill=col)
    if s.get("minimap") and cam is not None:
        mm, ext = minimap(int(104 * K))
        mx, my = W - mm.width - 14 * K, IH + 8 * K
        img.paste(mm, (int(mx), int(my)))
        px = mx + (cam[0] - ext[0]) / (ext[1] - ext[0]) * mm.width
        py = my + (ext[3] - cam[1]) / (ext[3] - ext[2]) * mm.height
        fx, fy = s["_fwd"][0], s["_fwd"][1]
        n = math.hypot(fx, fy) or 1
        fx, fy = fx / n, fy / n
        L = 26 * K
        a1, a2 = math.atan2(-fy, fx) - 0.6, math.atan2(-fy, fx) + 0.6
        d.polygon([(px, py), (px + L * math.cos(a1), py + L * math.sin(a1)), (px + L * math.cos(a2), py + L * math.sin(a2))],
                  fill=(230, 60, 40))
        d.ellipse([px - 6 * K, py - 6 * K, px + 6 * K, py + 6 * K], fill=(230, 40, 30), outline="white", width=max(1, int(2 * K)))
        d.text((mx - 170 * K, IH + 30 * K), "Anda di sini:", font=F(13), fill=CREAM)
        d.text((mx - 170 * K, IH + 50 * K), where(cam), font=F(15, True), fill=(255, 255, 255))
        d.ellipse([mx - 186 * K, IH + 35 * K, mx - 176 * K, IH + 45 * K], fill=(230, 40, 30))
    else:
        d.text((W - 300 * K, IH + 40 * K), "ANJUNG DANGAU TERAPI", font=F(18, True), fill=ACC)
        d.text((W - 300 * K, IH + 66 * K), "Batu Putih, Batu Pahat, Johor", font=F(13), fill=CREAM)


def draw_markers(img, items, anchors, alpha_items):
    d = ImageDraw.Draw(img)
    for i, (txt, key) in enumerate(items):
        a = anchors.get(key)
        if not a or (alpha_items[i] if i < len(alpha_items) else 1) < 0.3:
            continue
        x, y, z, vis = a
        x, y = x * K if not FINAL else x, y * K if not FINAL else y
        if z <= 0 or not (12 * K < x < W - 12 * K and 12 * K < y < IH - 12 * K) or not vis:
            continue
        r = 12 * K
        d.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=(255, 255, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=ACC)
        d.text((x - 4.5 * K, y - 8 * K), str(i + 1), font=F(14, True), fill="white")


def captions(s, f):
    cur = None
    for (fa, fb, t, sub, items) in s.get("cap", []):
        if fa <= f <= fb:
            cur = (fa, fb, t, sub, items)
    if cur is None:
        return s["title"], "", [], []
    fa, fb, t, sub, items = cur
    al = [smooth((f - fa - 6 * i) / 8) for i in range(len(items))]
    return t, sub, items, al


# ------------------------------------------------------------------ bingkai animasi (3D)
def raw_frame(f, s, src_dir=RAW):
    p = os.path.join(src_dir, f"{f:04d}.png")
    if os.path.exists(p):
        return Image.open(p).convert("RGB"), json.load(open(p.replace(".png", ".json")))
    # campur jiran (12.5 fps -> 25 fps)
    a, b = f - 1, f + 1
    pa, pb = os.path.join(src_dir, f"{a:04d}.png"), os.path.join(src_dir, f"{b:04d}.png")
    if os.path.exists(pa) and os.path.exists(pb) and s["f0"] <= a and b <= s["f1"]:
        ia, ib = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
        ma, mb = json.load(open(pa.replace(".png", ".json"))), json.load(open(pb.replace(".png", ".json")))
        m = dict(ma)
        m["cam"] = [(u + v) / 2 for u, v in zip(ma["cam"], mb["cam"])]
        m["fwd"] = [(u + v) / 2 for u, v in zip(ma["fwd"], mb["fwd"])]
        m["anchors"] = {k: [(ma["anchors"][k][0] + mb["anchors"][k][0]) / 2, (ma["anchors"][k][1] + mb["anchors"][k][1]) / 2,
                            min(ma["anchors"][k][2], mb["anchors"][k][2]), ma["anchors"][k][3] and mb["anchors"][k][3]]
                        for k in ma["anchors"]}
        return Image.blend(ia, ib, 0.5), m
    for g in (f - 1, f - 2, f + 1):
        p = os.path.join(src_dir, f"{g:04d}.png")
        if os.path.exists(p):
            return Image.open(p).convert("RGB"), json.load(open(p.replace(".png", ".json")))
    return None, None


def compose_anim(f, s, im, m):
    canvas = Image.new("RGB", (W, H), BAR)
    canvas.paste(im.resize((W, IH)) if im.size != (W, IH) else im, (0, 0))
    t, sub, items, al = captions(s, f)
    draw_markers(canvas, items, m["anchors"], al)
    s["_fwd"] = m["fwd"]
    draw_bar(canvas, f, s, t, sub, items, al, cam=m["cam"])
    return canvas


# ------------------------------------------------------------------ segmen pegun
_ST = {}


def load_rgba_white(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def fit(im, zoom=1.0, cx=0.5, cy=0.5, bg=(255, 255, 255), cover=False):
    """Letak imej dalam kawasan W x IH dengan zum (Ken Burns) di sekitar (cx, cy) pecahan imej."""
    s = (max if cover else min)(W / im.width, IH / im.height) * zoom
    nw, nh = int(im.width * s), int(im.height * s)
    big = im.resize((nw, nh), Image.LANCZOS)
    ox = W / 2 - cx * nw
    oy = IH / 2 - cy * nh
    if not cover and zoom <= 1.0:
        ox, oy = (W - nw) / 2, (IH - nh) / 2
    ox = min(0, max(W - nw, ox)) if nw >= W else (W - nw) / 2
    oy = min(0, max(IH - nh, oy)) if nh >= IH else (IH - nh) / 2
    out = Image.new("RGB", (W, IH), bg)
    out.paste(big, (int(ox), int(oy)))
    return out, (s, ox, oy)


def label_box(d, x, y, text, size=17, bold=True):
    f = F(size, bold)
    tw = d.textlength(text, font=f)
    d.rectangle([x - tw / 2 - 8 * K, y - 14 * K, x + tw / 2 + 8 * K, y + 12 * K], fill=(255, 255, 255), outline=(40, 30, 25),
                width=max(1, int(2 * K)))
    d.text((x - tw / 2, y - 12 * K), text, font=f, fill=(30, 24, 20))


def seg_axo(f, s):
    if "axo" not in _ST:
        _ST["axo_roof"] = load_rgba_white(os.path.join(WT, "pegun", "S05_Aksonometri_Berbumbung.png"))
        pc = os.path.join(ROOT, "renders", "_mentah", "C_Aksonometri_Potongan_Bumbung.png")
        _ST["axo"] = load_rgba_white(pc)
        _ST["axo_m"] = json.load(open(pc.replace(".png", ".json")))
    A0, A1 = s["f0"], s["f1"]
    z = 1.0 + 0.10 * smooth((f - A0) / (A1 - A0))
    a, tr = fit(_ST["axo_roof"], z, 0.5, 0.48)
    b, _ = fit(_ST["axo"], z, 0.5, 0.48)
    t = smooth((f - A0 - 30) / 20)
    img = Image.blend(a, b, t) if t > 0 else a
    rooms = [("lbl_Lobi", "LOBI"), ("lbl_BU1", "BILIK URUT 1"), ("lbl_BU2", "BILIK URUT 2"), ("lbl_BA1", "BILIK AIR 1"),
             ("lbl_BA2", "BILIK AIR 2")]
    items = [(r[1].title().replace("Bilik", "Bilik"), None) for r in rooms]
    d = ImageDraw.Draw(img)
    al = []
    sc, ox, oy = tr
    for i, (k, txt) in enumerate(rooms):
        aa = smooth((f - A0 - 55 - 12 * i) / 8)
        al.append(aa)
        if aa > 0.05:
            px, py = _ST["axo_m"]["pts"][k][:2]
            label_box(d, ox + px * sc, oy + py * sc - 18 * K, f"{i + 1}  {txt}", size=17)
    if f >= A1 - 17:  # resapan ke pelan
        p = seg_plan(A1 + 1, s, base_only=True)
        img = Image.blend(img, p, smooth((f - (A1 - 17)) / 17))
    canvas = Image.new("RGB", (W, H), BAR)
    canvas.paste(img, (0, 0))
    title = "PELAN 3D — aksonometri" if f < A0 + 40 else "PELAN 3D — bumbung disembunyikan sementara"
    draw_bar(canvas, f, s, title, "Lima ruang mengikut PDF: lobi & tangga di tengah, bilik air di belakang bilik urut",
             items, al)
    return canvas


PATHS = [  # laluan pelanggan (dunia) — sama seperti pelan D1 (S05b bermula 1331)
    (1337, 1357, [(0.0, -2.4), (0.0, 0.2), (0.0, 1.2)]),
    (1357, 1377, [(0.0, 1.2), (-0.45, 2.6), (-0.95, 3.14), (-1.6, 3.18), (-3.0, 3.18), (-3.95, 3.0), (-3.95, 2.3), (-3.4, 1.8)]),
    (1377, 1389, [(-3.95, 3.18), (-3.68, 3.9), (-3.68, 4.35)]),
    (1389, 1409, [(0.0, 1.2), (0.45, 2.6), (0.95, 3.14), (1.6, 3.18), (3.0, 3.18), (3.95, 3.0), (3.95, 2.3), (3.4, 1.8)]),
    (1409, 1421, [(3.95, 3.18), (3.68, 3.9), (3.68, 4.35)]),
    (1421, 1443, [(0.0, 1.2), (0.0, 2.6), (0.0, 3.3), (0.0, 4.6), (0.15, 5.9), (0.9, 6.4), (2.4, 7.0), (4.4, 7.05)]),
]


def seg_plan(f, s, base_only=False):
    if "plan" not in _ST:
        im, ext = plan_crop(-7.8, 7.8, -2.2, 8.6)
        _ST["plan"], _ST["plan_ext"] = im, ext
    im, ext = _ST["plan"], _ST["plan_ext"]
    img, (sc, ox, oy) = fit(im, 1.0)
    d = ImageDraw.Draw(img)

    def P(x, y):
        return (ox + (x - ext[0]) / (ext[1] - ext[0]) * im.width * sc, oy + (ext[3] - y) / (ext[3] - ext[2]) * im.height * sc)
    for t, (x, y) in (("LOBI", (0, 3.30)), ("BILIK URUT 1", (-2.76, 2.25)), ("BILIK URUT 2", (2.76, 2.25)),
                      ("BILIK AIR 1", (-2.3, 4.85)), ("BILIK AIR 2", (2.3, 4.85)), ("TEMPAT MANDI", (5.45, 5.95)),
                      ("PARKING 1", (-6.14, 1.9)), ("PARKING 2", (6.14, 1.9))):
        label_box(d, *P(x, y), t, size=16)
    d.text((14 * K, 10 * K), "PELAN LANTAI — Konsep reka bentuk awal", font=F(16, True), fill=(150, 62, 36))
    d.text((14 * K, 32 * K), "Ukuran: anggaran konsep — perlu disahkan", font=F(12), fill=(110, 110, 110))
    if base_only:
        return img
    for (fa, fb, pts) in PATHS:
        if f < fa:
            continue
        t = smooth((f - fa) / (fb - fa))
        pp = [P(*q) for q in pts]
        seg = [math.dist(pp[i], pp[i + 1]) for i in range(len(pp) - 1)]
        tot = sum(seg) * t
        drawn = [pp[0]]
        for i, L in enumerate(seg):
            if tot >= L:
                drawn.append(pp[i + 1])
                tot -= L
            else:
                r = tot / L if L else 0
                drawn.append((pp[i][0] + (pp[i + 1][0] - pp[i][0]) * r, pp[i][1] + (pp[i + 1][1] - pp[i][1]) * r))
                break
        d.line(drawn, fill=(0, 140, 140), width=int(6 * K), joint="curve")
        if len(drawn) >= 2:
            (x1, y1), (x2, y2) = drawn[-2], drawn[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            L = 18 * K
            d.polygon([(x2 + 6 * K * math.cos(ang), y2 + 6 * K * math.sin(ang)),
                       (x2 + L * math.cos(ang + 2.5), y2 + L * math.sin(ang + 2.5)),
                       (x2 + L * math.cos(ang - 2.5), y2 + L * math.sin(ang - 2.5))], fill=(0, 140, 140))
    canvas = Image.new("RGB", (W, H), BAR)
    canvas.paste(img, (0, 0))
    steps = [("Tangga → Lobi", 1337), ("Lobi → Bilik Urut 1 (kiri)", 1357), ("Bilik Urut 1 → Bilik Air 1", 1377),
             ("Lobi → Bilik Urut 2 (kanan)", 1389), ("Bilik Urut 2 → Bilik Air 2", 1409),
             ("Lobi → tangga belakang → Tempat Mandi", 1421)]
    al = [smooth((f - fa) / 8) for _, fa in steps]
    draw_bar(canvas, f, s, "PELAN ATAS — laluan pelanggan", "Anak panah: laluan cadangan dari tangga ke setiap sayap",
             [(t, None) for t, _ in steps], al)
    return canvas


def seg_dusk(f, s, last_anim=None):
    if "off" not in _ST:
        _ST["off"] = Image.open(os.path.join(WT, "pegun", "S07_Senja_Lampu_Padam.png")).convert("RGB")
        pa = os.path.join(ROOT, "renders", "_mentah", "A2_Luar_Senja.png")
        _ST["on"] = Image.open(pa).convert("RGB")
        _ST["sign"] = Image.open(os.path.join(WT, "pegun", "S07_Papan_Tanda_Senja.png")).convert("RGB")
        ma = json.load(open(os.path.join(ROOT, "renders", "_mentah", "A1_Luar_Siang.json")))
        px, py = ma["pts"]["papan_tanda"][:2]
        _ST["sign_c"] = (px / ma["res"][0], py / ma["res"][1])
    scx, scy = _ST["sign_c"]
    z = 1.0 + 0.45 * smooth((f - 1886) / 64)
    cx = 0.5 + (scx - 0.5) * smooth((f - 1886) / 64)
    cy = 0.52 + (scy - 0.52) * smooth((f - 1886) / 64)
    a, _ = fit(_ST["off"], z, cx, cy, cover=True)
    b, _ = fit(_ST["on"], z, cx, cy, cover=True)
    img = Image.blend(a, b, smooth((f - 1840) / 40))
    if f >= 1951:
        c, _ = fit(_ST["sign"], 1.0, cover=True)
        img = Image.blend(img, c, smooth((f - 1951) / 22))
    if f < 1792 and last_anim is not None:
        img = Image.blend(last_anim, img, smooth((f - 1776) / 16))
    canvas = Image.new("RGB", (W, H), BAR)
    canvas.paste(img, (0, 0))
    if f < 1840:
        t, sub = "LUARAN SENJA — sudut pembukaan", "Kamera sama seperti syot pembukaan (CAM_A)"
    elif f < 1951:
        t, sub = "Lampu tangga & lobi dinyalakan", "Lampu suam 2700 K: LED bawah anak tangga, lampu loket lobi, sorot papan tanda"
    else:
        t, sub = "ANJUNG DANGAU TERAPI", "Papan tanda tengah hadapan — ejaan disahkan dalam model"
    draw_bar(canvas, f, s, t, sub, [], [])
    return canvas


# ------------------------------------------------------------------ keluaran
def frame(f, cache):
    s = shot_at(f)
    if s["id"] == "S05a":
        return seg_axo(f, s)
    if s["id"] == "S05b":
        return seg_plan(f, s)
    if s["id"] == "S07":
        return seg_dusk(f, s, cache.get("last_anim"))
    im, m = raw_frame(f, s)
    if im is None:
        im = Image.new("RGB", (W, IH), (60, 60, 60))
        ImageDraw.Draw(im).text((40, 40), f"bingkai {f} belum dirender", font=F(24, True), fill="white")
        m = dict(cam=[0, 0, 0], fwd=[0, 1, 0], anchors={})
    out = compose_anim(f, s, im, m)
    cache["last_anim"] = out.crop((0, 0, W, IH))
    return out


def video():
    d = os.path.join(WT, "frames_1080" if FINAL else "frames_720")
    os.makedirs(d, exist_ok=True)
    cache = {}
    for f in range(1, TOTAL + 1):
        frame(f, cache).save(os.path.join(d, f"{f:04d}.jpg"), quality=92)
        if f % 200 == 0:
            print("komposit", f, flush=True)
    name = "ADT_Walkthrough_1080p_25fps.mp4" if FINAL else "ADT_Walkthrough_Pratonton_720p.mp4"
    out = os.path.join(WT, name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(d, "%04d.jpg"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "20" if FINAL else "23", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
    print("MP4", out)


def storyboard():
    """Satu gambar pegun bagi setiap syot + masa, kamera & penerangan -> PNG halaman + PDF."""
    sbraw = os.path.join(WT, "storyboard_raw")
    panels = []
    for s in SHOTS:
        if s["scene"] == "still":
            f = {"S05a": 1312, "S05b": 1460, "S07": 1990}[s["id"]]
            im = frame(f, {})
        else:
            p = os.path.join(sbraw, f"{s['id']}.png")
            m0 = json.load(open(p.replace(".png", ".json")))
            pf = os.path.join(RAW, f"{m0['frame']:04d}.png")   # utamakan bingkai video sebenar jika sudah dirender
            if os.path.exists(pf) and os.path.exists(pf.replace(".png", ".json")):
                p = pf
            src = Image.open(p).convert("RGB")
            m = json.load(open(p.replace(".png", ".json")))
            im = compose_anim(m["frame"], s, src, m)
            f = m["frame"]
        lens = f"{s['lens']} mm" if "lens" in s else "ortografik / pegun"
        cam = f"CAM_WT_{s['id']}" if s["scene"] != "still" else {"S05a": "CAM_C (+ versi berbumbung)", "S05b": "CAM_D1",
                                                                  "S07": "CAM_A + CAM_WT_S07_Papan_Tanda"}[s["id"]]
        panels.append((s, im, f, lens, cam))
    PW, PH = 2480, 1754   # A4 landskap @ 300 dpi
    cols, rows = 2, 3
    pages = []
    per = cols * rows
    for pg in range(math.ceil(len(panels) / per)):
        page = Image.new("RGB", (PW, PH), "white")
        d = ImageDraw.Draw(page)
        fb = ImageFont.truetype(FB, 40)
        fr = ImageFont.truetype(FR, 24)
        frs = ImageFont.truetype(FR, 21)
        d.text((60, 36), "STORYBOARD WALKTHROUGH — ANJUNG DANGAU TERAPI", font=fb, fill=(150, 62, 36))
        d.text((60, 92), f"80 s · 25 fps · 16:9 · untuk semakan Pak Su Den · Konsep reka bentuk awal · halaman {pg + 1}",
               font=fr, fill=(90, 90, 90))
        cw = 1150
        frs2 = ImageFont.truetype(FR, 22)

        def wrap_draw(tx, yy, text, font, fill, width):
            words, line = text.split(), ""
            for w_ in words:
                if d.textlength((line + " " + w_).strip(), font=font) > width:
                    d.text((tx, yy), line.strip(), font=font, fill=fill)
                    yy += int(font.size * 1.3)
                    line = ""
                line += " " + w_
            if line.strip():
                d.text((tx, yy), line.strip(), font=font, fill=fill)
                yy += int(font.size * 1.3)
            return yy
        for i, (s, im, f, lens, cam) in enumerate(panels[pg * per:(pg + 1) * per]):
            x = 60 + (i % cols) * (cw + 60)
            y = 150 + (i // cols) * 530
            th = im.copy()
            th.thumbnail((720, 405))
            page.paste(th, (x, y))
            d.rectangle([x, y, x + th.width, y + th.height], outline=(180, 170, 160), width=2)
            tx = x + th.width + 22
            tw = cw - th.width - 22
            d.text((tx, y), f"{s['id']}  {s['seg']}", font=ImageFont.truetype(FB, 30), fill=(150, 62, 36))
            d.text((tx, y + 40), f"{tc(s['f0'])} – {tc(s['f1'] + 1)}", font=ImageFont.truetype(FB, 23), fill=(30, 30, 30))
            d.text((tx, y + 70), f"({(s['f1'] - s['f0'] + 1) / FPS:.1f} s)", font=ImageFont.truetype(FR, 21), fill=(90, 90, 90))
            yy = wrap_draw(tx, y + 104, s["title"], ImageFont.truetype(FB, 23), (30, 30, 30), tw)
            yy = wrap_draw(tx, yy + 6, s["desc"], frs, (60, 60, 60), tw)
            yy = wrap_draw(tx, yy + 8, f"Kamera: {cam} · {lens}", ImageFont.truetype(FR, 19), (110, 110, 110), tw)
            labs = [t for cp in s.get("cap", []) for t, _ in cp[4]]
            if labs:
                wrap_draw(tx, yy + 4, "Label: " + "; ".join(labs), ImageFont.truetype(FR, 19), (110, 110, 110), tw)
        pages.append(page)
        page.save(os.path.join(WT, f"Storyboard_Halaman_{pg + 1}.png"))
    pages[0].save(os.path.join(WT, "Storyboard_Walkthrough.pdf"), save_all=True, append_images=pages[1:], resolution=300)
    print("STORYBOARD", len(pages), "halaman")


if __name__ == "__main__":
    if "--storyboard" in sys.argv:
        storyboard()
    if "--video" in sys.argv:
        video()
