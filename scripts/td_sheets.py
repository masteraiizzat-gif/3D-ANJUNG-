"""
ANJUNG DANGAU TERAPI - Set Pelan Teknikal Arkitek 2D (Rev. 04, PRATONTON)
Jalankan:  python3 scripts/td_sheets.py [--mode warna|hp|both]
Output:    renders/pelan_teknikal_rev04/{SVG,PDF_A1,PDF_A3,PNG_A3,DXF}/...
"""
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from td_model import (FT, FT2_M2, f_len, f_ft, f_area, ft, build_levels, schedule,
                      TE, TI, DW, BED, REF, A0, A1, A2, A3, A4, A5, W, B1, B2,
                      C0, C1, C2, C3, C4, C5, H, TM, ST_R, ST_L, RAMP,
                      LOT_W, LOT_D, SITE_X0, SITE_Y0, GATE, BAY, AISLE, to_site,
                      AJ_D, AJ_X0, AJ_X1, EAVE, POST, AJ_Y, AY1, SITE_ANG, SITE_CLR_L, SITE_FRONT,
                      SITE_DEPTH, SITE_P0, bpoly, site_schedule, site_extent, GUARD, WALK, TERRACE_B,
                      STONE_B, POND, HERB, REFLEX, TANK_B,
                      FFL1, FFL2, SLAB, BEAM, WP, KERB, HEAD2, PITCH, OVH, RTH, AJ_PITCH, AJ_TOP, AJ_FFL,
                      TILE_PER_M2, GLASS_MOD, RIDGE_U, ROOF_DZ, RIDGE, EAVE_U, EAVE_T, AJ_EAVE, AJ_BEAM,
                      OPEN_TYPES, OPENINGS, FROST, FACES, face_u, elev_schedule)
from td_engine import Sheet, View, C, dim_chain, text_w, write_dxf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REV_TAG = "Rev04"
OUT = os.path.join(ROOT, "renders", "pelan_teknikal_rev04")

PROJECT = "ANJUNG DANGAU TERAPI"
PROJECT_SUB = "Pusat Terapi & Urutan Tradisional – Bangunan 2 Tingkat"
CLIENT = "Mohd Abiddin Bin Ahmad (Pak Su Den)"
PREPARED_FOR = "Pak Su Den"
LOCATION = "Batu Pahat, Johor (alamat & no. lot: TBC)"
DATE = "11.12.2026"
REV = "Rev. 04"
STATUS = "Preliminary Drawing – For Review"
REVISIONS = [
    ("01", "10.12.2026", "Pratonton pertama untuk semakan"),
    ("02", "10.12.2026", "Tambah anjung belakang berbumbung Aras 1"),
    ("03", "10.12.2026", "Tapak: bangunan serong 30° & ke dalam lot"),
    ("04", "11.12.2026", "Tambah pandangan sisi 4 sisi + kiraan"),
]

DXF_LAYERS = {
    "A-WALL": (7, "Continuous"), "A-WALL-HATCH": (8, "Continuous"), "A-GLAZ": (5, "Continuous"),
    "A-DOOR": (7, "Continuous"), "A-STAIR": (7, "Continuous"), "A-FURN": (8, "Continuous"),
    "A-CURT": (8, "DASHED"), "A-FIXT": (8, "Continuous"), "A-DIM": (5, "Continuous"),
    "A-TEXT": (7, "Continuous"), "A-AREA": (7, "Continuous"), "A-TBC": (1, "Continuous"),
    "A-CIRC": (5, "Continuous"), "L-PLNT": (3, "Continuous"), "L-HARD": (8, "Continuous"),
    "L-WATR": (4, "Continuous"), "A-ROOF": (7, "DASHED"), "A-ANJG": (7, "Continuous"), "C-PROP": (1, "PHANTOM"), "C-ROAD": (8, "Continuous"),
    "A-SITE": (7, "Continuous"),
}

# ===================================================================== bingkai
FR = dict(x0=20.0, y0=10.0, x1=831.0, y1=584.0)
TBX = 656.0          # tepi kiri lajur blok tajuk


def frame(sh, num, title, scale_txt, legend_keys, notes, sheet_i, sheet_n):
    m = sh.mode
    k = C(m, "black")
    sh.rect(FR["x0"], FR["y0"], FR["x1"] - FR["x0"], FR["y1"] - FR["y0"], k, 0.7)
    sh.rect(FR["x0"] + 2, FR["y0"] + 2, FR["x1"] - FR["x0"] - 4, FR["y1"] - FR["y0"] - 4, k, 0.18)
    x0, x1 = TBX, FR["x1"] - 2
    sh.line(x0, FR["y0"] + 2, x0, FR["y1"] - 2, k, 0.5)
    wdt = x1 - x0
    y = FR["y0"] + 2

    # ---- petunjuk (legend)
    y_leg_top = y
    sh.text(x0 + 4, y + 7, "PETUNJUK / LEGEND", 3.4, bold=True, fill=k)
    yy = y + 13
    for key in legend_keys:
        yy = legend_item(sh, key, x0 + 4, yy, wdt - 8)
    y = yy + 2
    sh.line(x0, y, x1, y, k, 0.35)

    # ---- nota
    sh.text(x0 + 4, y + 7, "NOTA / NOTES", 3.4, bold=True, fill=k)
    yy = y + 12.5
    for i, n in enumerate(notes):
        tb = n.startswith("!")
        n = n.lstrip("!")
        lines = wrap(f"{i + 1}. {n}", 2.45, wdt - 10)
        for j, ln in enumerate(lines):
            sh.text(x0 + 4 + (0 if j == 0 else 3.2), yy, ln, 2.45,
                    fill=C(m, "tbc") if tb else k)
            yy += 3.25
        yy += 0.9
    y = max(yy + 1, y + 20)
    sh.line(x0, y, x1, y, k, 0.35)

    # ---- blok tajuk (dari bawah)
    yb = FR["y1"] - 2
    rows = [
        ("DATE / TARIKH", DATE, "SHEET / HELAIAN", f"{sheet_i} / {sheet_n}"),
        ("REVISION / SEMAKAN", REV, "UNIT", "Meter (Feet)"),
        ("SCALE / SKALA", scale_txt, "DRAWN / LUKIS", "ADT – Konsep"),
    ]
    h_row = 11.0
    for (a, av, b, bv) in rows:
        yb -= h_row
        sh.line(x0, yb, x1, yb, k, 0.25)
        sh.line(x0 + wdt / 2, yb, x0 + wdt / 2, yb + h_row, k, 0.25)
        sh.text(x0 + 2.5, yb + 3.6, a, 2.0, fill=k)
        sh.text(x0 + 2.5, yb + 8.8, av, 3.3 if len(av) < 22 else 2.6, bold=True, fill=k)
        sh.text(x0 + wdt / 2 + 2.5, yb + 3.6, b, 2.0, fill=k)
        sh.text(x0 + wdt / 2 + 2.5, yb + 8.8, bv, 3.3, bold=True, fill=k)
    # status
    yb -= 12
    sh.line(x0, yb, x1, yb, k, 0.25)
    sh.rect(x0 + 1.5, yb + 1.5, wdt - 3, 9, C(m, "tbc"), 0.4)
    sh.text(x0 + wdt / 2, yb + 5.0, "DRAWING STATUS / STATUS LUKISAN", 1.9, "middle", fill=C(m, "tbc"))
    sh.text(x0 + wdt / 2, yb + 9.2, STATUS.upper() + "  ·  BUKAN UNTUK PEMBINAAN", 2.7, "middle",
            fill=C(m, "tbc"), bold=True)
    # no lukisan
    yb -= 22
    sh.line(x0, yb, x1, yb, k, 0.5)
    sh.text(x0 + 2.5, yb + 4.2, "DRAWING NUMBER / NO. LUKISAN", 2.0, fill=k)
    sh.text(x0 + wdt / 2, yb + 17.5, num, 12.5, "middle", bold=True, fill=k)
    # tajuk lukisan
    tl = wrap(title, 4.6, wdt - 8, bold=True)
    hh = 9 + 6 * len(tl)
    yb -= hh
    sh.line(x0, yb, x1, yb, k, 0.35)
    sh.text(x0 + 2.5, yb + 4.2, "DRAWING TITLE / TAJUK LUKISAN", 2.0, fill=k)
    for i, ln in enumerate(tl):
        sh.text(x0 + 4, yb + 10.5 + i * 6, ln, 4.6, bold=True, fill=k)
    # klien / disediakan untuk
    for lab, val in (("PREPARED FOR / DISEDIAKAN UNTUK", PREPARED_FOR),
                     ("CLIENT / KLIEN", CLIENT), ("LOCATION / LOKASI", LOCATION)):
        yb -= 11
        sh.line(x0, yb, x1, yb, k, 0.25)
        sh.text(x0 + 2.5, yb + 3.6, lab, 2.0, fill=k)
        sh.text(x0 + 4, yb + 8.8, val, 3.0, bold=True, fill=k)
    # tajuk projek
    yb -= 24
    sh.line(x0, yb, x1, yb, k, 0.5)
    sh.text(x0 + 2.5, yb + 4.2, "PROJECT TITLE / TAJUK PROJEK", 2.0, fill=k)
    sh.text(x0 + 4, yb + 13, PROJECT, 6.2, bold=True, fill=k)
    sh.text(x0 + 4, yb + 19.5, PROJECT_SUB, 2.9, fill=k)
    # jadual semakan
    yb -= 12 + 4.3 * len(REVISIONS)
    sh.line(x0, yb, x1, yb, k, 0.35)
    sh.text(x0 + 2.5, yb + 4.0, "REVISION / SEMAKAN", 2.0, fill=k, bold=True)
    cols = [x0 + 2.5, x0 + 13, x0 + 33]
    for c_, t in zip(cols, ("REV.", "TARIKH", "PERKARA")):
        sh.text(c_, yb + 8.5, t, 2.0, fill=k, bold=True)
    for i, (r_, d_, t_) in enumerate(REVISIONS):
        sh.text(cols[0], yb + 13.5 + i * 4.3, r_, 2.3, fill=k, bold=(i == len(REVISIONS) - 1))
        sh.text(cols[1], yb + 13.5 + i * 4.3, d_, 2.3, fill=k)
        sh.text(cols[2], yb + 13.5 + i * 4.3, t_, 2.3, fill=k, bold=(i == len(REVISIONS) - 1))
    return y, yb   # ruang kosong antara nota dan semakan


def wrap(s, size, width, bold=False):
    out = []
    for para in str(s).split("\n"):
        cur = ""
        for w_ in para.split(" "):
            t = (cur + " " + w_).strip()
            if text_w(t, size, bold) <= width:
                cur = t
            else:
                if cur:
                    out.append(cur)
                cur = w_
        out.append(cur)
    return out


def legend_item(sh, key, x, y, wdt):
    m = sh.mode
    k = C(m, "black")
    sw_x, tx = x, x + 15
    h = 4.2
    yc = y + 1.6
    if key == "wall":
        sh.rect(sw_x, yc - 1.4, 12, 2.8, k, 0.35, C(m, "wall_fill"))
        if m == "hp":
            sh.hatch_rect(sw_x, yc - 1.4, 12, 2.8, k, 0.12, 0.9)
        t = "Dinding bata/konkrit (dipotong) – tebal ANDAIAN TBC"
    elif key == "glz":
        sh.rect(sw_x, yc - 1.0, 12, 2.0, k, 0.3)
        sh.line(sw_x, yc, sw_x + 12, yc, C(m, "glass"), 0.25)
        t = "Dinding kaca berbingkai (Aras 2) – TBC"
    elif key == "door":
        sh.line(sw_x + 1, yc + 1.8, sw_x + 1, yc - 1.8, k, 0.35)
        sh.poly([(sw_x + 1 + 3.6 * math.cos(math.radians(a)), yc + 1.8 - 3.6 * math.sin(math.radians(a)))
                 for a in range(0, 91, 10)], k, 0.18)
        t = f"Pintu D# – lebar {DW:.3f} ({f_ft(DW)}) ANDAIAN TBC"
    elif key == "curtain":
        sh.line(sw_x, yc, sw_x + 12, yc, C(m, "furn"), 0.35, (1.6, 0.8))
        t = "Langsir pemisah (kain tebal, tidak telus)"
    elif key == "furn":
        sh.rect(sw_x + 2, yc - 1.4, 8, 2.8, C(m, "furn"), 0.25)
        t = "Perabot / kelengkapan (kelabu) – saiz tipikal TBC"
    elif key == "dim":
        sh.line(sw_x, yc, sw_x + 12, yc, C(m, "dim"), 0.2)
        for xx in (sw_x, sw_x + 12):
            sh.line(xx - 0.9, yc + 0.9, xx + 0.9, yc - 0.9, C(m, "dim"), 0.4)
        t = "Dimensi: meter (kaki) – biru gelap"
    elif key == "tbc":
        sh.text(sw_x + 6, yc + 1.2, "TBC", 3.0, "middle", C(m, "tbc"), bold=True)
        t = "TBC – To Be Confirmed / Perlu Pengesahan"
    elif key == "derived":
        sh.text(sw_x + 6, yc + 1.1, "(T)", 2.8, "middle", k, bold=True)
        t = "Ukuran TERBITAN: dari lakaran + modul 8'×10'"
    elif key == "stair":
        for i in range(5):
            sh.line(sw_x + i * 3, yc - 1.6, sw_x + i * 3, yc + 1.6, k, 0.2)
        sh.line(sw_x, yc, sw_x + 11, yc, k, 0.2)
        t = "Tangga (anak panah: arah NAIK)"
    elif key == "land":
        sh.rect(sw_x, yc - 1.4, 12, 2.8, C(m, "land"), 0.3, C(m, "land_fill"))
        t = "Landskap lembut (rumput/tanaman)"
    elif key == "tree":
        sh.circle(sw_x + 6, yc, 2.0, C(m, "land"), 0.3, C(m, "land_fill"))
        t = "Pokok (cadangan / sedia ada TBC)"
    elif key == "water":
        sh.rect(sw_x, yc - 1.4, 12, 2.8, C(m, "water"), 0.3, C(m, "water_fill"))
        t = "Air (parit / kolam ikan) – biru muda"
    elif key == "gravel":
        sh.rect(sw_x, yc - 1.4, 12, 2.8, k, 0.25, C(m, "gravel"))
        for i in range(6):
            sh.circle(sw_x + 1 + i * 2, yc + (0.6 if i % 2 else -0.6), 0.25, k, 0.12)
        t = "Laluan batu kasar / batu sungai (tiada simen)"
    elif key == "prop":
        sh.line(sw_x, yc, sw_x + 12, yc, C(m, "tbc"), 0.35, (3, 0.8, 0.6, 0.8))
        t = "Sempadan lot (95' × 970' – TBC, tiada ukur)"
    elif key == "bay":
        sh.rect(sw_x + 2, yc - 1.6, 8, 3.2, k, 0.25)
        t = f"Petak kereta {BAY[0]:.3f} × {BAY[1]:.3f} (ANDAIAN)"
    elif key == "c_pub":
        _route_key(sh, sw_x, yc, C(m, "c_pub"), None)
        t = "Laluan pelanggan / umum"
    elif key == "c_f":
        _route_key(sh, sw_x, yc, C(m, "c_f"), (2.2, 0.9))
        t = "Laluan pelanggan wanita (Aras 2)"
    elif key == "c_oku":
        _route_key(sh, sw_x, yc, C(m, "c_oku"), (1.5, 0.8, 0.4, 0.8))
        t = "Laluan OKU / kerusi roda"
    elif key == "c_staff":
        _route_key(sh, sw_x, yc, C(m, "c_staff"), (3.0, 1.0))
        t = "Laluan staf / servis"
    elif key == "c_esc":
        _route_key(sh, sw_x, yc, C(m, "c_esc"), (0.6, 0.8))
        t = "Laluan keluar kecemasan – TBC (Bomba)"
    elif key == "roof":
        sh.line(sw_x, yc, sw_x + 12, yc, k, 0.3, (2.4, 0.8, 0.5, 0.8))
        t = f"Garis cucur atap anjung (unjuran {EAVE:.3f} ANDAIAN TBC)"
    elif key == "post":
        sh.rect(sw_x + 4.5, yc - 1.5, 3, 3, k, 0.3, k)
        t = f"Tiang anjung {POST * 1000:.0f}×{POST * 1000:.0f} – ANDAIAN TBC"
    elif key == "screen":
        sh.line(sw_x, yc, sw_x + 12, yc, C(m, "land"), 0.6, (0.8, 0.5))
        t = "Pagar buluh / skrin privasi (Proposal) – TBC"
    elif key.startswith("el_"):
        sh.rect(sw_x, yc - 1.6, 12, 3.2, k, 0.25, C(m, key + "_fill"))
        if key == "el_frost":
            sh.hatch_rect(sw_x, yc - 1.6, 12, 3.2, C(m, "glass"), 0.1, 0.9)
        if key == "el_roof":
            for i in range(1, 4):
                sh.line(sw_x, yc - 1.6 + i * 0.8, sw_x + 12, yc - 1.6 + i * 0.8, C(m, "furn"), 0.12)
        t = {"el_roof": f"Bumbung genting (pelana {PITCH:.0f}°) – ANDAIAN", "el_wall": "Dinding plaster & cat",
             "el_glass": "Kaca jernih berbingkai", "el_frost": "Kaca frosted (privasi)",
             "el_plinth": "Kaki dinding / anak tangga / lantai anjung", "el_band": "Rasuk / kerb"}[key]
    elif key.startswith("a_"):
        sh.rect(sw_x, yc - 1.6, 12, 3.2, k, 0.25, C(m, key))
        t = {"a_rawat": "Ruang rawatan", "a_servis": "Servis (tandas/stor)",
             "a_sirk": "Sirkulasi / laluan", "a_zon": "Zon terbuka (kafe/menunggu)",
             "a_tangga": "Tangga", "a_anjung": "Anjung berbumbung (luar dinding)"}[key]
    else:
        t = key
    sh.text(tx, yc + 1.0, t, 2.45, fill=k)
    return y + h + 0.6


def _route_key(sh, x, yc, col, dash):
    sh.line(x, yc, x + 10, yc, col, 0.6, dash)
    sh.poly([(x + 10, yc - 1.2), (x + 12.5, yc), (x + 10, yc + 1.2)], col, 0.2, col, True)


def scale_bar(sh, x, y, scale, max_m, step_m, label):
    """Bar skala sebenar (meter) + bar kaki di bawah. x,y = bucu kiri atas."""
    m = sh.mode
    k = C(m, "black")
    kk = 1000.0 / scale
    n = int(round(max_m / step_m))
    for i in range(n):
        sh.rect(x + i * step_m * kk, y, step_m * kk, 1.6, k, 0.2, k if i % 2 == 0 else "#ffffff")
    for i in range(n + 1):
        v_ = i * step_m
        sh.text(x + v_ * kk, y - 1.2, f"{v_:g}", 2.2, "middle", k)
    sh.text(x + n * step_m * kk + 3, y + 1.5, "m", 2.4, fill=k)
    # kaki
    fstep = {1: 2, 2: 5, 5: 10, 10: 20, 20: 50, 50: 100, 100: 200}.get(step_m, step_m * 3)
    fmax = max_m / FT
    nf = int(fmax // fstep)
    yy = y + 4.2
    for i in range(nf):
        sh.rect(x + i * fstep * FT * kk, yy, fstep * FT * kk, 1.2, k, 0.2, k if i % 2 == 1 else "#ffffff")
    for i in range(nf + 1):
        sh.text(x + i * fstep * FT * kk, yy + 4.4, f"{i * fstep:g}", 2.0, "middle", k)
    sh.text(x + nf * fstep * FT * kk + 3, yy + 1.4, "ft", 2.4, fill=k)
    sh.text(x, y - 5.0, label, 2.9, fill=k, bold=True)


def north_tbc(sh, x, y):
    m = sh.mode
    sh.circle(x, y, 7, C(m, "black"), 0.35)
    sh.text(x, y + 3.2, "?", 9, "middle", C(m, "tbc"), bold=True)
    sh.text(x, y + 12, "ARAH UTARA: TBC", 2.3, "middle", C(m, "tbc"), bold=True)
    sh.text(x, y + 15, "(belum disahkan – tidak direka)", 1.9, "middle", C(m, "tbc"))


def view_title(sh, x, y, title, scale_txt, sub=None):
    m = sh.mode
    k = C(m, "black")
    sh.circle(x + 5, y - 1.6, 5, k, 0.4)
    sh.text(x + 13, y, title, 5.0, bold=True, fill=k)
    w = text_w(title, 5.0, True)
    sh.line(x + 13, y + 1.8, x + 13 + w, y + 1.8, k, 0.6)
    sh.text(x + 13, y + 6.6, scale_txt, 2.8, fill=k)
    if sub:
        sh.text(x + 13 + w + 5, y, sub, 2.6, fill=C(m, "tbc"), italic=True)


# ================================================================ pelan aras
def draw_level(v, lv, opt):
    """opt: dict(furn, dims, labels, tags, curtains, ext_notes, room_dims, area_fill)"""
    m = v.mode
    k = C(m, "black")
    # isi kawasan (A-006)
    if opt.get("area_fill"):
        for r in lv.rooms:
            key = {"bilik": "a_rawat", "servis": "a_servis", "tangga": "a_tangga",
                   "sirkulasi": "a_sirk", "zon": "a_zon"}[r.kind]
            if r.kind in ("zon",) or r.code in ("1.10",):
                continue
            v.rect(*r.rect, stroke="none", sw=0, fill=C(m, key), layer="A-AREA")
    # lantai bersih untuk garis luar aras 2 (kaca)
    for (x0, y0, x1, y1, kind) in lv.walls:
        if kind == "glz":
            v.rect(x0, y0, x1, y1, k, 0.35, "#ffffff", layer="A-GLAZ")
            if (x1 - x0) > (y1 - y0):
                v.line(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, C(m, "glass"), 0.2, layer="A-GLAZ")
                n = int((x1 - x0) / 1.2)
                for i in range(1, n + 1):
                    xx = x0 + i * (x1 - x0) / (n + 1)
                    v.line(xx, y0, xx, y1, k, 0.25, layer="A-GLAZ")
            else:
                v.line((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, C(m, "glass"), 0.2, layer="A-GLAZ")
                n = int((y1 - y0) / 1.2)
                for i in range(1, n + 1):
                    yy = y0 + i * (y1 - y0) / (n + 1)
                    v.line(x0, yy, x1, yy, k, 0.25, layer="A-GLAZ")
    for (x0, y0, x1, y1, kind) in lv.walls:
        if kind == "glz":
            continue
        v.rect(x0, y0, x1, y1, k, 0.5 if kind == "ext" else 0.4, C(m, "wall_fill"), layer="A-WALL")
        if m == "hp" or opt.get("hatch"):
            v.hatch_rect(x0, y0, x1, y1, k, 0.13, 0.9)
    if lv.anjung:
        draw_anjung(v, lv, opt)
    # garis zon (kaunter/produk/ref/sofa) & landai
    for r in lv.rooms:
        if r.kind == "zon":
            v.rect(*r.rect, C(m, "grey"), 0.2, dash=(1.2, 0.8), layer="A-AREA")
    if lv.n == 1:
        x0, y0, x1, y1 = RAMP
        v.rect(x0, y0, x1, y1, C(m, "tbc"), 0.3, dash=(2.0, 0.8), layer="A-TBC")
        n_ = int((y1 - y0) / 0.6)
        for i in range(n_):
            yy = y0 + 0.3 + i * 0.6
            v.poly([(x0 + 0.25, yy), ((x0 + x1) / 2, yy + 0.25), (x1 - 0.25, yy)], C(m, "tbc"), 0.18, layer="A-TBC")
    # pintu
    for d in lv.doors:
        draw_door(v, d)
    # tangga
    for (r, arah, lab) in lv.stairs:
        draw_stair(v, r, arah, lab)
    # langsir
    if opt.get("curtains", True):
        for (p, q) in lv.curtains:
            v.line(*p, *q, C(m, "furn"), 0.35, (1.6, 0.8), layer="A-CURT")
    # perabot
    if opt.get("furn", True):
        draw_furniture(v, lv, full=opt.get("furn_full", True))
    else:
        draw_fixtures_only(v, lv)
    # label ruang
    if opt.get("labels", True):
        for r in lv.rooms + lv.anjung:
            room_tag(v, r, opt)
        for (x, y, t, kind) in lv.labels:
            v.text(x, y, t, 2.8 if v.scale <= 50 else 2.0, "middle", k, bold=True, layer="A-TEXT")
    if opt.get("ext_notes", True):
        for (x, y, t) in lv.tbc:
            anc = "start" if x > W / 2 else "end"
            if x < 0:
                anc = "end"
                x = -v.mm(46)
            else:
                x = W + v.mm(17)
            v.text(x, y, t, 2.4 if v.scale <= 50 else 1.8, anc, C(m, "tbc"), layer="A-TBC")


def draw_anjung(v, lv, opt):
    """Anjung belakang berbumbung (Rev. 02): lantai, zon, tiang, cucur atap, pagar buluh."""
    m = v.mode
    k = C(m, "black")
    tb = C(m, "tbc")
    y0, y1, y2, y3 = AJ_Y
    big = v.scale <= 50
    if opt.get("area_fill"):
        v.rect(AJ_X0, 0, AJ_X1, H, stroke="none", sw=0, fill=C(m, "a_anjung"), layer="A-AREA")
    # lantai anjung (tepi lantai/aras TBC)
    v.rect(AJ_X0, 0, AJ_X1, H, k, 0.35, layer="A-ANJG")
    # sempadan zon (garis putus nipis - bukan dinding)
    for yy in (y1, y2):
        v.line(AJ_X0, yy, AJ_X1, yy, C(m, "grey"), 0.25, (3.0, 1.0, 0.6, 1.0), layer="A-ANJG")
    # tiang 150x150 di tepi luar, pada hujung & sempadan zon
    for yy in (y0, y1, y2, y3):
        ya = min(max(yy - POST / 2, 0), H - POST)
        v.rect(AJ_X1 - POST, ya, AJ_X1, ya + POST, k, 0.3, k, layer="A-ANJG")
    # garis cucur atap (unjuran luar)
    xr = AJ_X1 + EAVE
    v.poly([(AJ_X0, y0), (xr, y0), (xr, y3), (AJ_X0, y3)], k, 0.3, dash=(2.4, 0.8, 0.5, 0.8), layer="A-ROOF")
    # pagar buluh / skrin privasi mandian aura (Proposal; kedudukan TBC)
    for it in lv.furn:
        if it[0] == "screen":
            _, sx0, sy0, sx1, sy1 = it
            off = 0.08
            v.poly([(sx0 + 0.05, sy0 + off), (sx1 - POST - 0.02, sy0 + off), (sx1 - POST - 0.02, sy1 - off)],
                   C(m, "land"), 0.6, dash=(0.8, 0.5), layer="L-PLNT")
    if not opt.get("ext_notes", True):
        return
    s_ = 2.2 if big else 1.6
    v.text(AJ_X0 + AJ_D / 2, y3 + v.mm(18 if big else 4.5), "ANJUNG BELAKANG BERBUMBUNG – ARAS 1", 3.0 if big else 2.0, "middle",
           k, bold=True, layer="A-TEXT")
    v.text(AJ_X0 + AJ_D / 2, y3 + v.mm(15 if big else 1.5), f"dalam {f_len(AJ_D)} ANDAIAN TBC · lantai, aras & bumbung TBC",
           s_, "middle", tb, layer="A-TBC")


def draw_door(v, d):
    m = v.mode
    k = C(m, "black")
    w = d.width
    if d.wall == "h":
        face = d.line + (d.t if d.swing > 0 else 0)
        hx = d.at + (w if d.hinge else 0)
        ox = d.at if d.hinge else d.at + w
        tip = (hx, face + d.swing * w)
        v.line(hx, face, *tip, k, 0.35, layer="A-DOOR")
        a0 = math.degrees(math.atan2(tip[1] - face, tip[0] - hx))
        a1 = math.degrees(math.atan2(0, ox - hx))
        # pastikan lengkok 90 darjah
        if abs(((a1 - a0 + 180) % 360) - 180) > 91:
            a1 = a0 - 90
        if a1 - a0 > 180:
            a1 -= 360
        if a0 - a1 > 180:
            a1 += 360
        v.arc(hx, face, w, a0, a1, k, 0.18, layer="A-DOOR")
        # garis ambang
        v.line(d.at, d.line, d.at, d.line + d.t, k, 0.18, layer="A-DOOR")
        v.line(d.at + w, d.line, d.at + w, d.line + d.t, k, 0.18, layer="A-DOOR")
        tx, ty = d.at + w / 2, d.line + d.t / 2
    else:
        face = d.line + (d.t if d.swing > 0 else 0)
        hy = d.at + (w if d.hinge else 0)
        oy = d.at if d.hinge else d.at + w
        tip = (face + d.swing * w, hy)
        v.line(face, hy, *tip, k, 0.35, layer="A-DOOR")
        a0 = math.degrees(math.atan2(0, tip[0] - face))
        a1 = math.degrees(math.atan2(oy - hy, 0))
        if a1 - a0 > 180:
            a1 -= 360
        if a0 - a1 > 180:
            a1 += 360
        v.arc(face, hy, w, a0, a1, k, 0.18, layer="A-DOOR")
        v.line(d.line, d.at, d.line + d.t, d.at, k, 0.18, layer="A-DOOR")
        v.line(d.line, d.at + w, d.line + d.t, d.at + w, k, 0.18, layer="A-DOOR")
        tx, ty = d.line + d.t / 2, d.at + w / 2
    # tag pintu
    r_ = v.mm(2.1 if v.scale <= 50 else 1.6)
    if d.wall == "h":
        cx, cy = tx + (w / 2 + r_ * 1.3) * (1 if d.hinge == 0 else -1), ty - d.swing * (d.t / 2 + r_ * 1.4)
    else:
        cx, cy = tx - d.swing * (d.t / 2 + r_ * 1.4), ty + (w / 2 + r_ * 1.3) * (1 if d.hinge == 0 else -1)
    if v.scale <= 100:
        v.circle(cx, cy, r_, k, 0.18, "#ffffff", layer="A-DOOR")
        v.text(cx, cy, d.code, 1.9 if v.scale <= 50 else 1.3, "middle", k, valign="mid", layer="A-DOOR")


def draw_stair(v, r, arah, lab):
    m = v.mode
    k = C(m, "black")
    x0, y0, x1, y1 = r
    v.rect(x0, y0, x1, y1, k, 0.35, "#ffffff", layer="A-STAIR")
    n = int((y1 - y0) / 0.25)
    for i in range(1, n + 1):
        yy = y0 + i * (y1 - y0) / (n + 1)
        v.line(x0, yy, x1, yy, k, 0.18, layer="A-STAIR")
    cx = (x0 + x1) / 2
    v.line(cx, y0 + 0.15, cx, y1 - 0.25, k, 0.25, layer="A-STAIR")
    v.poly([(cx - 0.12, y1 - 0.45), (cx, y1 - 0.2), (cx + 0.12, y1 - 0.45)], k, 0.25, k, True, layer="A-STAIR")
    # garis putus
    v.line(x0, y0 + (y1 - y0) * 0.55, x1, y0 + (y1 - y0) * 0.70, k, 0.3, layer="A-STAIR")
    v.text(cx, y0 + 0.25, lab, 2.2 if v.scale <= 50 else 1.4, "middle", k, bold=True, layer="A-STAIR")


def draw_bed(v, cx, cy, head):
    m = v.mode
    f = C(m, "furn")
    w, l = BED
    v.rect(cx - w / 2, cy - l / 2, cx + w / 2, cy + l / 2, f, 0.3, layer="A-FURN")
    v.circle(cx, cy + head * (l / 2 - 0.16), 0.08, f, 0.25, layer="A-FURN")
    v.line(cx - w / 2, cy + head * (l / 2 - 0.32), cx + w / 2, cy + head * (l / 2 - 0.32), f, 0.18, layer="A-FURN")


def draw_chair(v, cx, cy):
    m = v.mode
    f = C(m, "furn")
    w, l = REF
    v.rect(cx - w / 2, cy - l / 2, cx + w / 2, cy + l / 2, f, 0.3, layer="A-FURN")
    v.rect(cx - w / 2 + 0.06, cy + l / 2 - 0.45, cx + w / 2 - 0.06, cy + l / 2 - 0.06, f, 0.2, layer="A-FURN")
    v.line(cx - w / 2 + 0.06, cy - l / 2 + 0.45, cx + w / 2 - 0.06, cy - l / 2 + 0.45, f, 0.2, layer="A-FURN")


def draw_wc(v, x0, y0, x1, y1):
    m = v.mode
    f = C(m, "furn")
    # WC di hujung kanan, sinki di tengah dinding atas/bawah
    cx = x1 - 0.40
    cy = (y0 + y1) / 2
    v.rect(x1 - 0.20, cy - 0.22, x1, cy + 0.22, f, 0.25, layer="A-FIXT")
    v.poly([(x1 - 0.20, cy - 0.18), (x1 - 0.62, cy - 0.16), (x1 - 0.68, cy), (x1 - 0.62, cy + 0.16),
            (x1 - 0.20, cy + 0.18)], f, 0.25, layer="A-FIXT")
    v.rect(x0 + 0.85, y1 - 0.42, x0 + 1.35, y1, f, 0.25, layer="A-FIXT")
    v.circle(x0 + 1.10, y1 - 0.20, 0.13, f, 0.2, layer="A-FIXT")


def draw_furniture(v, lv, full=True):
    m = v.mode
    f = C(m, "furn")
    for (cx, cy, rot, head) in lv.beds:
        draw_bed(v, cx, cy, head)
    for (cx, cy, rot) in lv.chairs:
        draw_chair(v, cx, cy)
    for item in lv.furn:
        kind = item[0]
        if kind == "cafe_set" and full:
            _, x, y = item
            v.circle(x, y, 0.30, f, 0.3, layer="A-FURN")
            v.circle(x - 0.55, y, 0.18, f, 0.25, layer="A-FURN")
            v.circle(x + 0.55, y, 0.18, f, 0.25, layer="A-FURN")
        elif kind == "seat" and full:
            _, x, y = item
            v.rect(x - 0.32, y - 0.32, x + 0.32, y + 0.32, f, 0.3, layer="A-FURN")
            v.line(x - 0.32, y + 0.20, x + 0.32, y + 0.20, f, 0.2, layer="A-FURN")
        elif kind in ("counter", "shelf"):
            _, x0, y0, x1, y1 = item
            v.rect(x0, y0, x1, y1, f, 0.3, layer="A-FURN")
            if kind == "shelf":
                v.line(x0, y0, x1, y1, f, 0.15, layer="A-FURN")
                v.line(x0, y1, x1, y0, f, 0.15, layer="A-FURN")
        elif kind == "wc":
            draw_wc(v, *item[1:5])
        elif kind == "washer" and full:
            _, x0, y0, x1, y1 = item
            v.rect(x0, y0, x1, y1, f, 0.3, layer="A-FURN")
            v.circle((x0 + x1) / 2, (y0 + y1) / 2, 0.21, f, 0.25, layer="A-FURN")
        elif kind == "lines" and full:
            _, x0, y0, x1, y1, n = item
            for i in range(n):
                xx = x0 + i * (x1 - x0) / (n - 1)
                v.line(xx, y0, xx, y1, f, 0.2, (1.0, 0.6), layer="A-FURN")
            for yy in (y0, y1):
                v.line(x0 - 0.1, yy, x1 + 0.1, yy, f, 0.35, layer="A-FURN")
            if v.scale <= 50:
                v.text((x0 + x1) / 2, y0 - 0.22, "ampaian (4 tali)", 1.9, "middle", f, layer="A-FURN")
        elif kind == "pantry" and full:
            _, x0, y0, x1, y1 = item
            v.rect(x0, y0, x1, y1, f, 0.3, layer="A-FURN")
            v.rect(x0 + 0.1, y0 + 0.35, x1 - 0.1, y0 + 0.85, f, 0.25, layer="A-FURN")
            v.circle((x0 + x1) / 2, y0 + 0.6, 0.06, f, 0.2, layer="A-FURN")
            if v.scale <= 50:
                v.text(x1 + 0.08, y1 - 0.25, "kabinet + sinki", 1.9, "start", f, layer="A-FURN")
        elif kind == "table4" and full:
            _, x, y = item
            v.rect(x - 0.375, y - 0.6, x + 0.375, y + 0.6, f, 0.3, layer="A-FURN")
            for dx_ in (-0.62, 0.62):
                for dy_ in (-0.3, 0.3):
                    v.rect(x + dx_ - 0.2, y + dy_ - 0.2, x + dx_ + 0.2, y + dy_ + 0.2, f, 0.22, layer="A-FURN")
        elif kind == "tub" and full:
            _, x, y = item
            v.rect(x - 0.4, y - 0.85, x + 0.4, y + 0.85, f, 0.3, layer="A-FURN")
            v.rect(x - 0.32, y - 0.77, x + 0.32, y + 0.77, f, 0.2, layer="A-FURN")
            v.circle(x, y + 0.62, 0.05, f, 0.2, layer="A-FURN")
            if v.scale <= 50:
                v.text(x + 0.55, y, "tab / kolah mandian (TBC)", 1.9, "start", f, rot=-90, layer="A-FURN")


def draw_fixtures_only(v, lv):
    for item in lv.furn:
        if item[0] == "wc":
            draw_wc(v, *item[1:5])


def room_tag(v, r, opt):
    m = v.mode
    k = C(m, "black")
    x0, y0, x1, y1 = r.rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    big = v.scale <= 50
    s1 = (2.9 if big else 1.9)
    s2 = (2.3 if big else 1.6)
    name = r.name
    if r.code in ("1.06", "1.07"):
        cy = y0 + 1.05
    if r.code == "1.08":
        cx, cy = (x0 + x1) / 2, y1 + 0.75
    if r.code == "1.10":
        cx = x1 + 0.3
    if r.kind == "servis" and r.code not in ("1.05", "2.05"):
        cy = cy + 0.22
    if r.code in ("1.01", "2.01"):
        cy = C4 + 0.72
    if r.code in ("1.01",):
        cx = A2 + 1.7
    if r.code in ("1.02",):
        cy, cx = C1 - 0.42, A2 + 1.7
    if r.kind == "servis" and r.code not in ("1.05", "2.05"):
        cx = x0 + 1.12
    if r.code in ("2.02",):
        cy = (C0 + ft(10)) + 0.75
    if r.code == "2.08":
        cx, cy = x0 + 1.4, y0 - 0.35
    if r.code == "2.09":
        cx = x1 + v.mm(2)
    if r.kind == "anjung":
        cx = (x0 + x1) / 2 - 0.05
        cy = {"1.13": y1 - 0.55, "1.14": y1 - 0.55, "1.15": y0 + 1.15}[r.code]
    w_avail = (x1 - x0) * v.k - 2
    rot = 0
    if r.code in ("1.10",):
        rot = -90
    if r.code in ("1.09", "2.07", "2.06"):
        return_tag_stair(v, r, s2)
        return
    if r.kind == "servis" and r.code not in ("1.05", "2.05"):
        w_avail = 30
    lines = wrap(name, s1, max(w_avail, 30), bold=True) if rot == 0 else [name]
    anc = "middle"
    if r.code == "2.09":
        anc = "start"
    yy = cy + (len(lines) - 1) * v.mm(s1 * 1.2) / 2
    for i, ln in enumerate(lines):
        v.text(cx, yy - i * v.mm(s1 * 1.2), ln, s1, anc, k, bold=True, rot=rot, layer="A-TEXT")
    yy -= len(lines) * v.mm(s1 * 1.2)
    tag = f"[{r.code}]"
    if opt.get("tags", True) and rot == 0:
        if r.kind == "servis" and r.code not in ("1.05", "2.05"):
            v.text(cx, yy, tag, s2, anc, k, layer="A-TEXT")
            yy -= v.mm(s2 * 1.25)
            v.text(cx, yy, f"{r.area:.2f} m²", s2, anc, k, layer="A-TEXT")
            yy -= v.mm(s2 * 1.25)
            v.text(cx, yy, f"({r.area / FT2_M2:.2f} ft²)", s2, anc, k, layer="A-TEXT")
        else:
            v.text(cx, yy, f"{tag}  {f_area(r.area)}", s2, anc, k, layer="A-TEXT")
        yy -= v.mm(s2 * 1.25)
        if (r.status != "TERBITAN" or r.note) and not (r.kind == "servis" and r.code not in ("1.05", "2.05")):
            note = r.note if r.note else ""
            col = C(m, "tbc") if ("TBC" in note or r.status != "TERBITAN") else k
            if note:
                v.text(cx, yy, note, s2 * 0.9, anc, col, italic=True, layer="A-TBC" if col != k else "A-TEXT")
    elif rot != 0:
        v.text(cx + v.mm(s1 * 1.4), cy, f"{tag} lebar 1.200 ANDAIAN · panjang (T) – TBC", s2 * 0.9, "middle",
               C(m, "tbc"), rot=rot, layer="A-TBC")


def return_tag_stair(v, r, s):
    m = v.mode
    x0, y0, x1, y1 = r.rect
    k = C(m, "black")
    if r.code == "2.06":
        v.text(x1 + v.mm(2), y1 - v.mm(4), f"{r.name} [{r.code}]", s, "start", k, bold=True, layer="A-TEXT")
        v.text(x1 + v.mm(2), y1 - v.mm(4 + s * 1.3), f"{f_area(r.area)} (T)", s * 0.9, "start", k, layer="A-TEXT")
        v.text(x1 + v.mm(2), y1 - v.mm(4 + s * 2.6), r.note, s * 0.9, "start", C(m, "tbc"), italic=True, layer="A-TBC")
    else:
        v.text(x0 - v.mm(2), y1 - v.mm(3), f"{r.name} [{r.code}]", s, "end", k, bold=True, layer="A-TEXT")
        v.text(x0 - v.mm(2), y1 - v.mm(3 + s * 1.3), f"{f_area(r.area)} (T)", s * 0.9, "end", k, layer="A-TEXT")
        v.text(x0 - v.mm(2), y1 - v.mm(3 + s * 2.6), "Saiz ikut lakaran – TIDAK mencukupi, TBC", s * 0.9,
               "end", C(m, "tbc"), italic=True, layer="A-TBC")


# ---------------------------------------------------------------- dimensi aras
def level_dims(v, lv, detail=3):
    """3 lapisan: (1) dalaman, (2) luaran (bukaan & garis sekatan), (3) keseluruhan."""
    m = v.mode
    L2 = lv.n == 2
    xb = [0, A0, B1, B2, A3, A4, A5, W] if L2 else [0, A0, A1, A2, A3, A4, A5, W]
    yb = [0, C0, C1, C2, C3, C4, C5, H]
    g = v.mm(11)
    # bawah
    if detail >= 3:
        if lv.anjung:
            dim_chain(v, xb + [AJ_X1, AJ_X1 + EAVE], "x", -v.mm(9), 0, f_len, label="(1) DALAMAN",
                      tbc_idx=(len(xb) - 1, len(xb)))
        else:
            dim_chain(v, xb, "x", -v.mm(9), 0, f_len, label="(1) DALAMAN")
    if detail >= 2:
        x2 = [0]
        for d in lv.doors:
            if d.wall == "h" and d.line == 0.0:
                x2 += [d.at, d.at + d.width]
        x2 += [(A3 + A4) / 2, W]
        x2 = sorted(set(round(x, 6) for x in x2))
        dim_chain(v, x2, "x", -v.mm(9) - g, 0, f_len, label="(2) LUARAN")
    if detail == 2:
        dim_chain(v, [0, (C1 + C2) / 2, (C3 + C4) / 2, H], "y", -v.mm(9) - g, 0, f_len, label="(2)")
    dim_chain(v, [0, W], "x", -v.mm(9) - 2 * g, 0, lambda L: f_len(L, True) + " KESELURUHAN",
              tsize=3.0, label="(3)")
    xr = W + v.mm(9)           # kedudukan rantai kanan
    if lv.anjung:
        # anjung: dalam + cucur atap (bawah) ; zon (kanan) ; keseluruhan termasuk anjung
        if detail < 3:
            dim_chain(v, [W, AJ_X1, AJ_X1 + EAVE], "x", -v.mm(9), 0, f_len, tbc_idx=(0, 1))
        dim_chain(v, [0, AJ_X1], "x", -v.mm(9) - 3 * g, 0,
                  lambda L: f_len(L, True) + " KESELURUHAN TERMASUK ANJUNG (ANDAIAN)", tsize=2.6,
                  tbc_idx=(0,))
        xr = AJ_X1 + EAVE + v.mm(9)
        dim_chain(v, list(AJ_Y), "y", xr, AJ_X1 + EAVE, f_len)
        xr += g
    # kiri
    if detail >= 3:
        dim_chain(v, yb, "y", -v.mm(9), 0, f_len, label="(1)")
        dim_chain(v, [0, (C1 + C2) / 2, (C3 + C4) / 2, H], "y", -v.mm(9) - g, 0, f_len, label="(2)")
    dim_chain(v, [0, H], "y", -v.mm(9) - 2 * g, 0, lambda L: f_len(L, True) + " KESELURUHAN", tsize=3.0,
              label="(3)")
    if detail >= 3:
        # atas: dalaman baris atas
        dim_chain(v, xb, "x", H + v.mm(9), H, f_len)
        # kanan: tandas / tangga
        yr = [0, C0, C1, C2, ST_R[3], C3, C4, TM, TM + TI, C5, H]
        dim_chain(v, yr, "y", xr, (AJ_X1 + EAVE) if lv.anjung else W, f_len)


def room_dims(v, lv):
    """Dimensi dalaman terperinci (A-003): modul kubikel, tandas, stor, tangga, zon."""
    m = v.mode
    L2 = lv.n == 2
    off = v.mm(5)
    if not L2:
        # kubikel blok atas: 3 x 8'
        xs = [A2 + i * ft(8) for i in range(4)]
        dim_chain(v, xs, "x", C5 - 0.45, C5 - ft(10), f_len)
        dim_chain(v, [C5 - ft(10), C5], "y", A2 + 0.25, A2, f_len)
        dim_chain(v, [C4, C5 - ft(10)], "y", A2 + 0.25, A2, f_len)
        xs = [A2 + i * ft(8) for i in range(4)]
        dim_chain(v, xs, "x", C0 + 0.45, C0 + ft(10), f_len)
        dim_chain(v, [C0, C0 + ft(10)], "y", A3 - 0.25, A3, f_len)
        # zon hadapan
        dim_chain(v, [A0, A0 + ft(5), A0 + ft(12), A0 + ft(19), A1 - ft(4), A1], "x",
                  C0 + ft(7) + v.mm(7), C0 + ft(7), f_len)
        dim_chain(v, [C0, C0 + ft(7), C0 + ft(14)], "y", A1 - ft(4) - 0.3, A1 - ft(4), f_len)
        # landai
        dim_chain(v, [RAMP[1], RAMP[3]], "y", RAMP[2] + 1.25, RAMP[2], f_len, tbc_idx=(0,))
        dim_chain(v, [RAMP[0], RAMP[2]], "x", RAMP[3] + 0.35, RAMP[3], f_len, tbc_idx=(0,))
        # koridor
        dim_chain(v, [C2, C3], "y", A2 + 1.2, A2, f_len)
        # anjung: mesin basuh / kabinet pantri / tab (saiz tipikal ANDAIAN)
        y0, y1, y2, y3 = AJ_Y
        dim_chain(v, [AJ_X0, AJ_X1], "x", y1 + 0.35, y1, f_len, tbc_idx=(0,), tsize=2.2)
    else:
        xs = [B2 + i * ft(8) for i in range(5)]
        dim_chain(v, xs, "x", C5 - 0.45, C5 - ft(10), f_len)
        dim_chain(v, [C5 - ft(10), C5], "y", B2 + 0.25, B2, f_len)
        dim_chain(v, [C4, C5 - ft(10)], "y", B2 + 0.25, B2, f_len)
        dim_chain(v, xs, "x", C0 + 0.45, C0 + ft(10), f_len)
        dim_chain(v, [C0, C0 + ft(10)], "y", A3 - 0.25, A3, f_len)
        dim_chain(v, [C0, C0 + ft(1), C0 + ft(7), C0 + ft(13)], "y", A0 + ft(4) + 0.3, A0 + ft(4), f_len)
        dim_chain(v, [A0, A0 + ft(4)], "x", C0 + ft(13) + 0.3, C0 + ft(13), f_len)
        dim_chain(v, [ST_L[0], ST_L[2]], "x", ST_L[1] - 0.35, ST_L[1], f_len)
        dim_chain(v, [ST_L[1], ST_L[3]], "y", ST_L[2] + 0.35, ST_L[2], f_len)
        dim_chain(v, [C2, C3], "y", B2 + 1.2, B2, f_len)
    # biasa: tandas, stor, tangga kanan
    dim_chain(v, [A4, A5], "x", TM + TI + v.mm(5), TM + TI, f_len)
    dim_chain(v, [A4, A5], "x", C0 + v.mm(9), C0, f_len)
    dim_chain(v, [ST_R[0], ST_R[2]], "x", ST_R[3] + v.mm(3), ST_R[3], f_len, tbc_idx=(0,))
    dim_chain(v, [ST_R[1], ST_R[3]], "y", ST_R[0] - v.mm(3), ST_R[0], f_len, tbc_idx=(0,))


# ============================================================ helaian pelan
def sheet_plan(kind, lv, mode, num, sheet_i, sheet_n, dxf_ents):
    sh = Sheet(mode=mode)
    titles = {
        "A-002": "PELAN LANTAI ARKITEK – ",
        "A-003": "PELAN DIMENSI TERPERINCI – ",
        "A-004": "PELAN SUSUN ATUR PERABOT & RUANG – ",
    }
    title = titles[kind] + lv.name
    legends = {
        "A-002": ["wall", "glz", "door", "stair", "curtain", "tbc", "derived"],
        "A-003": ["wall", "glz", "door", "dim", "tbc", "derived"],
        "A-004": ["wall", "glz", "door", "furn", "curtain", "stair", "tbc"],
    }[kind]
    if lv.n == 1:
        legends = [k for k in legends if k != "glz"] + ["roof", "post", "screen"]
    notes = base_notes(kind, lv)
    _, free_bottom = frame(sh, num, title, "1:50 @ A1  |  1:100 @ A3", legends, notes, sheet_i, sheet_n)
    ox, oy = 136.0, 405.0
    v = View(sh, ox, oy, 50, dxf=dxf_ents, dxf_off=(0.0, 0.0 if lv.n == 1 else -20.0))
    opt = dict(furn=(kind == "A-004"), labels=True, tags=True, curtains=True,
               furn_full=(kind == "A-004"))
    if kind == "A-002":
        opt["furn"] = False
    draw_level(v, lv, opt)
    if kind == "A-004":
        for b in lv.beds[:1]:
            pass
    if kind in ("A-002", "A-004"):
        level_dims(v, lv, detail=1 if kind == "A-004" else 2)
        if kind == "A-002":
            # garis grid / paksi
            grid_lines(v, lv)
    else:
        level_dims(v, lv, detail=3)
        room_dims(v, lv)
    view_title(sh, 40, 66, title.split(" – ")[1] if " – " in title else title, "SKALA 1:50 @ A1 | 1:100 @ A3",
               "Semua ukuran TERBITAN (T) – lihat nota")
    scale_bar(sh, 40, 560, 50, 5, 1, "BAR SKALA (sebenar pada A1 1:50)")
    north_tbc(sh, 600, 60)
    # kotak kunci (key plan) kecil
    key_plan(sh, 520, 560, lv)
    if kind == "A-004":
        furniture_schedule(sh, 260, 548, lv)
    return sh


def grid_lines(v, lv):
    m = v.mode
    k = C(m, "grey")
    xs = [(A0 + 0) / 1, (A1 + A2) / 2 if lv.n == 1 else (B1 + B2) / 2, (A3 + A4) / 2, A5]
    xs = [TE / 2, (A1 + A2) / 2 if lv.n == 1 else (B1 + B2) / 2, (A3 + A4) / 2, W - TE / 2]
    ys = [TE / 2, (C1 + C2) / 2, (C3 + C4) / 2, H - TE / 2]
    top = H + v.mm(30)
    right = (AJ_X1 + EAVE + v.mm(36)) if lv.anjung else W + v.mm(30)
    for i, x in enumerate(xs):
        v.line(x, -v.mm(2), x, top, k, 0.13, (6, 1.5, 1, 1.5), layer="A-GRID")
        v.circle(x, top + v.mm(3.5), v.mm(3.5), C(m, "black"), 0.25, "#ffffff", layer="A-GRID")
        v.text(x, top + v.mm(3.5), str(i + 1), 3.0, "middle", C(m, "black"), valign="mid", layer="A-GRID")
    for j, y in enumerate(ys):
        v.line(-v.mm(2), y, right, y, k, 0.13, (6, 1.5, 1, 1.5), layer="A-GRID")
        v.circle(right + v.mm(3.5), y, v.mm(3.5), C(m, "black"), 0.25, "#ffffff", layer="A-GRID")
        v.text(right + v.mm(3.5), y, "ABCD"[j], 3.0, "middle", C(m, "black"), valign="mid", layer="A-GRID")
    v.text(W + v.mm(12) + (AJ_D if lv.anjung else 0), H + v.mm(36), "Garis grid = garis tengah dinding (T) – grid struktur/tiang TBC",
           2.2, "start", C(m, "tbc"), italic=True, layer="A-TBC")


def key_plan(sh, x, y, lv):
    """Pelan kunci kecil 1:400 menunjukkan aras."""
    m = sh.mode
    k = C(m, "black")
    v = View(sh, x, y, 400)
    v.rect(0, 0, W, H, k, 0.3, C(m, "light"))
    if lv.anjung:
        v.rect(AJ_X0, 0, AJ_X1, H, k, 0.25, C(m, "a_anjung"))
        v.line(AJ_X1 + EAVE, 0, AJ_X1 + EAVE, H, k, 0.2, (1.2, 0.5))
    v.text(W / 2, H / 2, f"ARAS {lv.n}", 2.4, "middle", k, bold=True, valign="mid")
    sh.text(x, y - H * v.k - 2.5, "PELAN KUNCI (1:400)", 2.2, fill=k, bold=True)
    v.text(W / 2, -v.mm(3.5), "Sisi PINTU masuk", 1.8, "middle", k)


def furniture_schedule(sh, x, y, lv):
    m = sh.mode
    k = C(m, "black")
    rows = [("Katil urut", len(lv.beds), f"{BED[0]:.3f} × {BED[1]:.3f} ({f_ft(BED[0])} × {f_ft(BED[1])})"),
            ("Kerusi refleksologi", len(lv.chairs), f"{REF[0]:.3f} × {REF[1]:.3f} ({f_ft(REF[0])} × {f_ft(REF[1])})")]
    if lv.n == 1:
        rows.append(("Set meja kafe (indikatif)", sum(1 for f in lv.furn if f[0] == 'cafe_set'), "Ø0.600 + 2 bangku – TBC"))
    else:
        rows.append(("Tempat duduk sofa (indikatif)", sum(1 for f in lv.furn if f[0] == 'seat'), "0.650 × 0.650 – TBC"))
    rows.append(("Kubikel berlangsir", len(lv.beds), "2.438 × 3.048 (8 ft × 10 ft)"))
    sh.text(x, y - 3, "JADUAL PERABOT (saiz tipikal – ANDAIAN TBC)", 2.6, fill=k, bold=True)
    yy = y + 2
    for a, n, s in rows:
        sh.text(x, yy, a, 2.3, fill=k)
        sh.text(x + 52, yy, str(n), 2.3, fill=k, bold=True)
        sh.text(x + 60, yy, s, 2.3, fill=C(m, "tbc") if "TBC" in s else k)
        yy += 4


def base_notes(kind, lv):
    n = [
        "Lukisan ini dilukis semula daripada lakaran tangan 'Plan Anjung.pdf' (tiada angka ukuran). "
        "Susun atur, urutan ruang dan bilangan katil DIKEKALKAN seperti lakaran.",
        "Satu-satunya ukuran bertulis dalam bahan: kubikel/bilik 8 ft × 10 ft (Proposal, 1:12:55). "
        "Semua ukuran lain ialah TERBITAN (T) daripada nisbah lakaran dan dibundarkan ke kaki penuh.",
        f"!Tebal dinding luar {TE:.3f} ({f_ft(TE)}) & sekatan {TI:.3f} ({f_ft(TI)}) ialah ANDAIAN – TBC.",
        "Unit: meter (3 t.p.) dengan kaki dalam kurungan. 1 ft = 0.3048 m; 1 ft² = 0.09290304 m². "
        "Luas dikira daripada nilai penuh, dibundar 2 t.p.",
        "Luas bilik = luas bersih dalaman (muka dalam dinding).",
    ]
    if kind == "A-003":
        n.append("Dimensi: (1) dalaman – ruang & dinding; (2) luaran – bukaan & garis tengah sekatan; "
                 "(3) keseluruhan – muka luar ke muka luar.")
    if lv.n == 1:
        n.append("!Tangga kanan 1.524 × 2.134 (5 ft × 7 ft) ikut lakaran TIDAK mencukupi untuk satu "
                 "penerbangan (tinggi aras TBC). Perlu reka bentuk tangga – lihat A-008.")
        n.append("!Laluan tangga + landai kerusi roda: lebar 1.200 ANDAIAN; aras lantai, kecerunan & "
                 "pintu masuk landai TBC.")
        n.append(f"!REV. 02 – Anjung belakang berbumbung (arahan pemilik): Ruang Mandian Aura / Ruang Makan "
                 f"Staf (Pantri) / Ruang Mesin Basuh & Sidai Kain. Dalam {f_len(AJ_D)} ANDAIAN; panjang = "
                 f"dinding belakang {f_len(H)} (T); sempadan zon ikut garis tengah sekatan (T). Urutan zon, "
                 f"tiang, cucur atap, aras lantai & jenis bumbung TBC.")
        n.append("Anjung = luar dinding (separuh terbuka) – TIDAK dimasukkan dalam GFA tertutup; "
                 "dilapor berasingan dalam A-006.")
    else:
        n.append("!Aras 2: dinding luar kaca berbingkai (panel kecil) mengikut Proposal; tebal & modul "
                 "bingkai TBC. Garis bingkai yang dilukis ialah indikatif.")
        n.append("!Tangga 1 (kiri) ada dalam lakaran Aras 2 tetapi TIADA dalam lakaran Aras 1 – TBC.")
    n.append("Lukisan konsep untuk semakan sahaja – BUKAN untuk pembinaan atau kelulusan PBT/Bomba.")
    return n


# ============================================================ A-005 sirkulasi
def arrow_path(v, pts, col, dash, w=0.6):
    v.poly(pts, col, w, dash=dash, layer="A-CIRC")
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    L = v.mm(3.2)
    p1 = (x1 - L * math.cos(a) + L * 0.45 * math.sin(a), y1 - L * math.sin(a) - L * 0.45 * math.cos(a))
    p2 = (x1 - L * math.cos(a) - L * 0.45 * math.sin(a), y1 - L * math.sin(a) + L * 0.45 * math.cos(a))
    v.poly([p1, (x1, y1), p2], col, 0.2, col, True, layer="A-CIRC")


def sheet_circulation(L1, L2, mode, num, si, sn, dxf_ents):
    sh = Sheet(mode=mode)
    legends = ["wall", "door", "stair", "c_pub", "c_f", "c_oku", "c_staff", "c_esc", "tbc"]
    notes = [
        "Laluan pergerakan ialah TAFSIRAN daripada lakaran & Proposal (pengasingan jantina, akses OKU, "
        "laluan staf). Perlu pengesahan pemilik.",
        "Proposal: dua tangga – satu untuk lelaki, satu untuk perempuan (0:30:18–0:32:20).",
        "Proposal: rawatan OKU/warga emas di Aras 1 berhampiran tandas, dengan laluan landai.",
        "!Laluan keluar kecemasan, jarak perjalanan, lebar tangga & pintu keluar perlu disemak "
        "mengikut UBBL/Bomba – TBC. Lakaran hanya menunjukkan 2 pintu luar di Aras 1 (D1, D7).",
        "Rev. 02: pintu belakang D7 kini keluar ke anjung belakang berbumbung (pantri staf). "
        "Laluan pelanggan ke Ruang Mandian Aura (dari dalam / dari luar) – TBC.",
        "!Aras 2 tidak mempunyai tangga keluar luaran dalam lakaran – TBC.",
        "Skala 1:100 @ A1 (1:200 @ A3).",
    ]
    frame(sh, num, "PELAN SIRKULASI & PERGERAKAN – ARAS 1 & ARAS 2", "1:100 @ A1  |  1:200 @ A3",
          legends, notes, si, sn)
    for idx, lv in enumerate((L1, L2)):
        ox = 75 + idx * 300
        oy = 290
        v = View(sh, ox, oy, 100, dxf=dxf_ents, dxf_off=(30.0 * idx, -50.0))
        draw_level(v, lv, dict(furn=True, furn_full=False, labels=False, curtains=True, ext_notes=False))
        for r in lv.rooms:
            x0, y0, x1, y1 = r.rect
            if r.kind in ("bilik",):
                v.text((x0 + x1) / 2, (y0 + y1) / 2 - 0.4 if r.code in ("1.01", "2.01") else (y0 + y1) / 2 + 0.8,
                       r.name.split(" (")[0], 1.9, "middle", C(mode, "black"), bold=True)
        level_dims(v, lv, detail=1)
        view_title(sh, ox - 40, oy - H * 10 - 22, lv.name, "SKALA 1:100 @ A1")
        cp, cf, co, cs, ce = (C(mode, "c_pub"), C(mode, "c_f"), C(mode, "c_oku"), C(mode, "c_staff"),
                              C(mode, "c_esc"))
        mid = (C2 + C3) / 2
        if lv.n == 1:
            d1x = A0 + ft(1.5) + DW / 2
            arrow_path(v, [(d1x, -1.2), (d1x, C0 + ft(9)), (A0 + 3.0, mid), (A2 + 1.0, mid - 0.4),
                           (A0 + ft(34), mid - 0.4), (A0 + ft(34), C4 + 0.6)], cp, None)
            arrow_path(v, [(A0 + ft(38), mid - 0.4), (A0 + ft(38), C1 - 0.6)], cp, None)
            arrow_path(v, [(A2 + 3.0, mid - 0.4), (ST_R[0] - 0.4, mid - 0.4), (ST_R[0] - 0.4, ST_R[1] + 0.3),
                           ((ST_R[0] + ST_R[2]) / 2, ST_R[1] + 0.3), ((ST_R[0] + ST_R[2]) / 2, ST_R[3] - 0.4)],
                        cp, None)
            # OKU: landai -> kafe -> koridor -> tandas 2
            arrow_path(v, [(-1.5, RAMP[1] + 0.4), (RAMP[0] + 0.6, RAMP[1] + 0.4), (RAMP[0] + 0.6, RAMP[3] - 0.5),
                           (A0 + 4.5, C3 - 0.6), (A4 + 0.75, C3 - 0.6), (A4 + 0.75, C4 + 0.7)], co,
                        (1.5, 0.8, 0.4, 0.8))
            # staf: pintu belakang -> stor
            dy7 = C2 + ft(7) + 0.3 + DW / 2
            arrow_path(v, [(AJ_X0 + 2.0, AJ_Y[1] + 0.6), (AJ_X0 + 2.0, dy7), (A5 - 0.4, dy7),
                           (A4 + 0.75, C2 + 2.6), (A4 + 0.75, C1 - 0.7)], cs, (3.0, 1.0))
            arrow_path(v, [(AJ_X0 + 1.2, dy7 + 0.2), (AJ_X0 + 1.2, AJ_Y[2] + 1.0)], cs, (3.0, 1.0))
            arrow_path(v, [(AJ_X0 + 2.6, dy7 - 0.5), (AJ_X0 + 2.6, AJ_Y[1] - 1.0)], cs, (3.0, 1.0))
            # kecemasan
            arrow_path(v, [(A2 + 2.0, C4 + 0.6), (A2 + 2.0, mid + 0.5), (A0 + 2.5, mid + 0.5),
                           (A0 + 1.0, C0 + 1.0), (d1x, -0.9)], ce, (0.6, 0.8))
            arrow_path(v, [(A2 + 5.5, C0 + 3.5), (A0 + ft(38) + 0.2, C1 + 0.4), (A4 - 0.6, mid + 0.9),
                           (AJ_X1 + EAVE + 0.8, mid + 0.9)], ce, (0.6, 0.8))
            v.text(-1.7, RAMP[1] + 0.4, "OKU (dari luar?) TBC", 1.8, "end", co)
            v.text(AJ_X0 + 1.85, AJ_Y[1] + 0.95, "STAF", 1.8, "end", cs, bold=True)
            for r in lv.anjung:
                x0, y0, x1, y1 = r.rect
                v.text((x0 + x1) / 2, (y0 + 0.3) if r.code == "1.14" else (y1 - 0.45), r.name.replace("RUANG ", "").replace(" & SIDAI KAIN", "\n& SIDAI KAIN"),
                       1.5, "middle", C(mode, "black"), bold=True)
            v.text(d1x, -1.9, "MASUK (D1)", 1.9, "middle", cp, bold=True)
        else:
            # wanita: tangga kiri -> D8 -> ruang wanita -> tandas 3
            arrow_path(v, [((ST_L[0] + ST_L[2]) / 2, ST_L[1] + 0.4), ((ST_L[0] + ST_L[2]) / 2, C4 + 0.75),
                           (B2 + 0.6, C4 + 0.75), (A3 - 0.6, C4 + 0.75), (A3 - 0.6, C5 - 0.9), (A4 + 0.6, C5 - 0.75)],
                        cf, (2.2, 0.9))
            # lelaki / umum: tangga kanan -> koridor -> kubikel lelaki / tandas 4
            arrow_path(v, [((ST_R[0] + ST_R[2]) / 2, ST_R[3] - 0.3), ((ST_R[0] + ST_R[2]) / 2, mid + 0.5),
                           (B2 + 1.0, mid + 0.5), (B2 + 1.0, C0 + ft(10) + 0.4)], cp, None)
            arrow_path(v, [(A3 - 1.2, mid + 0.5), (A4 + 0.75, mid + 0.5), (A4 + 0.75, C4 + 0.7)], cp, None)
            arrow_path(v, [(A0 + 1.5, mid), (A0 + 1.5, C0 + ft(13) + 0.4)], cp, None)
            arrow_path(v, [((ST_R[0] + ST_R[2]) / 2 - 0.3, mid - 0.4), (A4 + 1.6, C1 + 0.5), (A4 + 1.6, C1 - 0.6)],
                        cs, (3.0, 1.0))
            arrow_path(v, [(B2 + 4.0, C0 + 1.0), (B2 + 4.0, mid - 0.6), ((ST_R[0] + ST_R[2]) / 2 - 0.9, mid - 0.6),
                           ((ST_R[0] + ST_R[2]) / 2 - 0.9, ST_R[3] - 0.5)], ce, (0.6, 0.8))
            v.text(W / 2, -v.mm(19), "Keluar kecemasan Aras 2 hanya melalui tangga dalaman – TBC", 2.0,
                   "middle", ce, bold=True)
    scale_bar(sh, 40, 560, 100, 10, 2, "BAR SKALA (sebenar pada A1 1:100)")
    north_tbc(sh, 600, 60)
    # jadual ringkas pergerakan
    k = C(mode, "black")
    tx, ty = 60, 400
    sh.text(tx, ty, "RINGKASAN PERGERAKAN (tafsiran – TBC)", 3.6, fill=k, bold=True)
    rows = [
        ("Pelanggan", "Pintu D1 → kaunter → kafe/menunggu → koridor → Bilik Rawatan 1/2 → tangga kanan ke Aras 2"),
        ("Pelanggan wanita", "Tangga 1 (kiri, TBC) → D8 → Ruang Rawatan Wanita (bertutup) → Tandas 3"),
        ("Pelanggan lelaki", "Tangga 2 (kanan) → ruang terbuka → kubikel berlangsir → Tandas 4"),
        ("OKU / warga emas", "Laluan tangga + landai → kafe → koridor → Bilik Rawatan Aras 1 / Tandas 2"),
        ("Staf / servis", "Anjung belakang (pantri, dobi & sidaian, mandian aura) ↔ pintu belakang D7 → stor kabinet (D4) → bilik"),
        ("Kecemasan", "Aras 1 → D1 / D7. Aras 2 → tangga dalaman sahaja (TBC – semakan Bomba)"),
    ]
    for i, (a, b) in enumerate(rows):
        sh.text(tx, ty + 8 + i * 6.2, a, 3.1, fill=k, bold=True)
        sh.text(tx + 45, ty + 8 + i * 6.2, b, 3.1, fill=k)
    return sh


# ============================================================ A-006 jadual
def sheet_area(rows, summ, L1, L2, mode, num, si, sn):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    legends = ["a_rawat", "a_servis", "a_sirk", "a_tangga", "a_zon", "a_anjung", "derived", "tbc"]
    notes = [
        "Luas bilik = luas bersih dalaman (muka dalam dinding). Luas kasar (GFA) = muka luar ke muka luar.",
        "Kiraan dari nilai penuh: m = ft × 0.3048; m² = ft² × 0.09290304; dibundar hanya pada paparan.",
        "Semakan tertutup: Σ ruang + dinding dalaman + bukaan pintu = luas dalaman (ralat 0.00 m² kedua-dua aras).",
        "!Semua ukuran ialah TERBITAN (T) – luas akan berubah jika ukuran sebenar diberi.",
        "!Keluasan tanah 95' × 970' daripada bahan tapak terdahulu – unit & sumber TBC; tiada pelan ukur.",
        "!Rev. 02: anjung belakang berbumbung 1.13–1.15 dilapor berasingan – TIDAK termasuk GFA & "
        "semakan tertutup (luar dinding). Dalam anjung ANDAIAN TBC.",
        f"Excel: Jadual_Keluasan_ADT_{REV_TAG}.xlsx (formula boleh disemak).",
    ]
    frame(sh, num, "JADUAL KELUASAN (AREA SCHEDULE)", "1:100 @ A1 (pelan kod)  |  Jadual: tiada skala",
          legends, notes, si, sn)
    # jadual
    x = 34
    cols = [0, 13, 30, 160, 214, 268, 302, 344, 400]
    heads = ["Bil.", "Kod", "Nama Ruang", "Panjang m (ft)", "Lebar m (ft)", "Luas m²", "Luas ft²", "Status"]
    y = 34
    sh.text(x, y - 9, "JADUAL KELUASAN RUANG – ARAS 1 & ARAS 2 (luas bersih dalaman)", 5.0, fill=k, bold=True)
    sh.rect(x - 2, y - 5, 384, 7.5, k, 0.3, C(mode, "light"))
    for c_, h_ in zip(cols, heads):
        sh.text(x + c_, y, h_, 2.9, fill=k, bold=True)
    y += 7.5
    bil = 0
    rh = 5.4
    TS = 2.9
    cur_lv = None
    for r in rows:
        if r["level"] != cur_lv:
            cur_lv = r["level"]
            sh.text(x, y, f"ARAS {cur_lv}", 3.2, fill=k, bold=True)
            y += rh
        sub = r["kind"] == "subzon"
        if not sub:
            bil += 1
        sh.text(x + cols[0], y, "" if sub else str(bil), TS, fill=k)
        sh.text(x + cols[1], y, r["code"], TS, fill=k)
        nm = r["name"].strip()
        while text_w(nm, TS) > 126:
            nm = nm[:-2]
        sh.text(x + cols[2] + (3 if sub else 0), y, nm, TS, fill=k, italic=sub)
        if r["L"]:
            sh.text(x + cols[3], y, f_len(r["L"]), TS, fill=k)
            sh.text(x + cols[4], y, f_len(r["W"]), TS, fill=k)
        else:
            sh.text(x + cols[3], y, "baki (dikira)", TS, fill=k, italic=True)
        sh.text(x + cols[5] + 24, y, f"{r['area']:.2f}", TS, "end", fill=k, italic=sub)
        sh.text(x + cols[6] + 30, y, f"{r['area'] / FT2_M2:.2f}", TS, "end", fill=k, italic=sub)
        st = "T" if r["status"] == "TERBITAN" else "ANDAIAN–TBC"
        sh.text(x + cols[7], y, st, TS, fill=C(mode, "tbc") if "TBC" in st else k)
        sh.line(x - 2, y + 1.6, x + 382, y + 1.6, C(mode, "grey"), 0.1)
        y += rh
    # ringkasan
    y += 4
    sh.rect(x - 2, y - 5, 384, 7.5, k, 0.3, C(mode, "light"))
    sh.text(x, y, "RINGKASAN KELUASAN", 3.2, fill=k, bold=True)
    sh.text(x + cols[5] + 24, y, "m²", 2.9, "end", fill=k, bold=True)
    sh.text(x + cols[6] + 30, y, "ft²", 2.9, "end", fill=k, bold=True)
    y += 7
    land = LOT_W * LOT_D
    rawat1 = sum(r["area"] for r in rows if r["level"] == 1 and r["code"] in ("1.01", "1.02"))
    rawat2 = sum(r["area"] for r in rows if r["level"] == 2 and r["code"] in ("2.01", "2.02"))
    servis = sum(r["area"] for r in rows if r["kind"] == "servis")
    stairs = sum(r["area"] for r in rows if r["kind"] == "tangga")
    summary = [
        ("Keluasan tanah (95' × 970' – TBC, belum diukur)", land, True),
        ("Tapak bangunan (footprint, muka luar) – Aras 1", summ["gfa"], False),
        ("Luas kasar lantai (GFA) Aras 1", summ["gfa"], False),
        ("Luas kasar lantai (GFA) Aras 2", summ["gfa"], False),
        ("JUMLAH LUAS KASAR BANGUNAN (2 aras)", 2 * summ["gfa"], False),
        ("Luas bersih dalaman Aras 1 (tolak semua dinding)", summ["net1"], False),
        ("Luas bersih dalaman Aras 2 (tolak semua dinding)", summ["net2"], False),
        ("JUMLAH LUAS BERSIH DALAMAN", summ["net1"] + summ["net2"], False),
        ("Ruang rawatan (1.01, 1.02, 2.01, 2.02)", rawat1 + rawat2, False),
        ("Servis: tandas & stor", servis, False),
        ("Tangga (semua)", stairs, False),
        ("Sirkulasi: koridor Aras 1 + ruang terbuka/laluan Aras 2 (+bukaan pintu)", summ["circ1"] + summ["circ2"], False),
        ("Zon terbuka Aras 1 (kafe, menunggu, kaunter, produk, ref.)", rows[6]["area"], False),
        ("Anjung belakang berbumbung 1.13–1.15 (luar GFA) – ANDAIAN", summ["anjung"], True),
        (f"Luas bumbung anjung termasuk cucur {EAVE:.3f} – ANDAIAN", summ["aj_roof"], True),
        ("Kawasan luar bangunan dalam lot (tanah − bangunan − anjung) – TBC", land - summ["gfa"] - summ["anjung"], True),
        ("Tapak – landskap keras dlm kawasan dilukis (A-001) – ANDAIAN", _ss()["hard"], True),
        ("Tapak – landskap lembut dlm kawasan dilukis (A-001) – ANDAIAN", _ss()["soft"], True),
    ]
    for (a, val, tb) in summary:
        col = C(mode, "tbc") if tb else k
        bold = a.startswith("JUMLAH")
        sh.text(x, y, a, TS, fill=col, bold=bold)
        if val is not None:
            sh.text(x + cols[5] + 24, y, f"{val:,.2f}", TS, "end", fill=col, bold=bold)
            sh.text(x + cols[6] + 30, y, f"{val / FT2_M2:,.2f}", TS, "end", fill=col, bold=bold)
        else:
            sh.text(x + cols[5] + 24, y, "TBC", TS, "end", fill=col, bold=True)
        y += rh
    y += 3
    sh.text(x, y, f"Bilangan katil: Aras 1 = {summ['beds1']}, Aras 2 = {summ['beds2']} (jumlah {summ['beds1'] + summ['beds2']}).  "
                  f"Kerusi refleksologi: Aras 1 = {summ['chairs1']}, Aras 2 = {summ['chairs2']}.  "
                  f"Tandas: 4.  (ikut lakaran)", 3.0, fill=k, bold=True)
    # pelan kunci berwarna
    for i, lv in enumerate((L1, L2)):
        ox, oy = 428, 200 + i * 175
        v = View(sh, ox, oy, 100)
        draw_level(v, lv, dict(furn=False, labels=False, curtains=False, ext_notes=False, area_fill=True))
        if lv.n == 1:
            v.rect(*lv.corridor, stroke="none", sw=0, fill=C(mode, "a_sirk"))
            v.rect(*lv.open_zone, stroke="none", sw=0, fill=C(mode, "a_zon"))
            draw_level(v, lv, dict(furn=False, labels=False, curtains=False, ext_notes=False))
        for r in lv.rooms:
            x0, y0, x1, y1 = r.rect
            if r.kind == "zon" and lv.n == 1:
                continue
            if r.kind == "tangga":
                v.text((x0 + x1) / 2, y0 - 0.45, r.code, 2.6, "middle", k, valign="mid", bold=True)
            else:
                v.text((x0 + x1) / 2, (y0 + y1) / 2, r.code, 2.8, "middle", k, valign="mid", bold=True)
        if lv.n == 1:
            for r in lv.anjung:
                x0, y0, x1, y1 = r.rect
                v.text((x0 + x1) / 2, (y0 + y1) / 2, r.code, 2.8, "middle", k, valign="mid", bold=True)
            v.text((A0 + A1) / 2, C0 + ft(26), "1.11", 2.8, "middle", k, valign="mid", bold=True)
            v.text((A1 + A5) / 2, (C2 + C3) / 2, "1.12", 2.8, "middle", k, valign="mid", bold=True)
        else:
            v.text((A1 + A5) / 2, (C2 + C3) / 2, "2.10", 2.8, "middle", k, valign="mid", bold=True)
        sh.text(ox, oy - H * 10 - 5, f"ARAS {lv.n} – kod ruang (1:100 @ A1)", 3.2, fill=k, bold=True)
    sh.text(428, 392, f"Bangunan (T): {f_len(W, True)} × {f_len(H, True)}", 3.0, fill=k, bold=True)
    sh.text(428, 398, f"GFA setingkat {f_area(summ['gfa'])}", 3.0, fill=k, bold=True)
    sh.text(428, 404, f"+ Anjung belakang (1.13–1.15): {f_len(AJ_D, True)} × {f_len(H, True)} – ANDAIAN",
            3.0, fill=C(mode, "tbc"), bold=True)
    return sh


def _ss():
    return site_schedule()[1]


# ============================================================ tapak
def site_base(v, mode, show_land=True, depth=52.0, detail=1, road=True):
    m = mode
    k = C(m, "black")
    tb = C(m, "tbc")
    # jalan & parit (lebar TBC)
    if road:
        v.rect(-6, -12.0, LOT_W + 6, -5.0, C(m, "grey"), 0.2, C(m, "road"), layer="C-ROAD")
        v.text(LOT_W / 2, -9.2, "JALAN UTAMA (asfalt) – lebar TBC", 3.0, "middle", k, bold=True, layer="C-ROAD")
    else:
        v.text(LOT_W / 2, -4.6, "↓ ke JALAN UTAMA", 2.6, "middle", k, bold=True)
    v.rect(-6, -4.0, LOT_W + 6, -1.2, C(m, "water"), 0.25, C(m, "water_fill"), layer="L-WATR")
    v.text(3.0, -2.9, "PARIT tepi jalan – lebar TBC", 2.6, "start", C(m, "water"), layer="L-WATR")
    # jambatan di bukaan pintu
    v.rect(GATE[0], -5.0, GATE[1], 0, k, 0.35, "#ffffff", layer="A-SITE")
    v.text((GATE[0] + GATE[1]) / 2, -2.6, "JAMBATAN\n(saiz TBC)", 2.2, "middle", k, valign="mid", layer="A-SITE")
    # tembok hadapan & dinding sisi (sedia ada)
    v.rect(0, -0.2, GATE[0], 0, k, 0.4, k, layer="A-SITE")
    v.rect(GATE[1], -0.2, LOT_W, 0, k, 0.4, k, layer="A-SITE")
    v.rect(-0.2, -0.2, 0, depth, k, 0.3, C(m, "grey"), layer="A-SITE")
    v.rect(LOT_W, -0.2, LOT_W + 0.2, depth, k, 0.3, C(m, "grey"), layer="A-SITE")
    v.circle(GATE[0], -0.1, 0.25, k, 0.3, k)
    v.circle(GATE[1], -0.1, 0.25, k, 0.3, k)
    v.text((GATE[0] + GATE[1]) / 2, 0.8, "PINTU PAGAR (sedia ada, lebar TBC)", 2.3, "middle", k, layer="A-SITE")
    # garis sempadan lot TBC
    v.poly([(0, 0), (0, depth), ], tb, 0.35, dash=(3, 0.8, 0.6, 0.8), layer="C-PROP")
    v.poly([(LOT_W, 0), (LOT_W, depth)], tb, 0.35, dash=(3, 0.8, 0.6, 0.8), layer="C-PROP")
    # garis putus (break)
    for xx0, xx1 in ((-2, LOT_W + 2),):
        zz = [(xx0, depth), (LOT_W * 0.45, depth), (LOT_W * 0.48, depth + 0.9), (LOT_W * 0.52, depth - 0.9),
              (LOT_W * 0.55, depth), (xx1, depth)]
        v.poly(zz, k, 0.3, layer="A-SITE")
    v.text(LOT_W / 2, depth + v.mm(6), f"BAKI LOT KE BELAKANG ±{LOT_D - depth:.0f} m – tiada data (TBC)", 2.6,
           "middle", tb, layer="A-TBC")


def building_on_site(v, mode, fill=True, walls=False):
    """Bangunan serong + anjung belakang pada tapak. Pulang dict titik rujukan."""
    k = C(mode, "black")
    v.poly(bpoly(AJ_X0, 0, AJ_X1, H), k, 0.3, C(mode, "a_anjung"), True, layer="A-SITE")
    v.poly(bpoly(AJ_X0, 0, AJ_X1 + EAVE, H), k, 0.25, dash=(2.4, 0.8, 0.5, 0.8), layer="A-SITE")
    corners = bpoly(0, 0, W, H)
    v.poly(corners, k, 0.6, C(mode, "wall_fill") if (fill and not walls) else "#ffffff", True, layer="A-SITE")
    if walls:
        L1 = build_levels()[0]
        for (x0, y0, x1, y1, kind) in L1.walls:
            v.poly(bpoly(x0, y0, x1, y1), k, 0.2, C(mode, "wall_fill"), True, layer="A-WALL")
    cx, cy = to_site(W / 2, H / 2)
    return dict(c=(cx, cy), d1=to_site(A0 + ft(1.5) + DW / 2, 0), ext=site_extent())


def site_angle(v, mode, r=5.0):
    """Anotasi sudut serong pada bucu D1."""
    tb = C(mode, "tbc")
    x0, y0 = SITE_P0
    v.line(x0, y0, x0, y0 + r + 1.5, tb, 0.2, (1.5, 0.8), layer="A-TBC")
    pts = [(x0 + r * math.cos(math.radians(a)), y0 + r * math.sin(math.radians(a)))
           for a in [90 - SITE_ANG + i * SITE_ANG / 12 for i in range(13)]]
    v.poly(pts, tb, 0.25, layer="A-TBC")
    a = math.radians(90 - SITE_ANG / 2)
    return (x0 + (r + 0.6) * math.cos(a), y0 + (r + 0.6) * math.sin(a))


def site_area_table(sh, x, y, mode, title="JADUAL KELUASAN TAPAK (kawasan dilukis)", ts=2.7, rh=4.9):
    k = C(mode, "black")
    tb = C(mode, "tbc")
    rows, s = site_schedule()
    sh.text(x, y, title, 3.4, fill=k, bold=True)
    y += 3
    sh.rect(x - 1.5, y, 196, 5.5, k, 0.25, C(mode, "light"))
    sh.text(x, y + 4, "Elemen", ts, fill=k, bold=True)
    sh.text(x + 150, y + 4, "m²", ts, "end", fill=k, bold=True)
    sh.text(x + 180, y + 4, "ft²", ts, "end", fill=k, bold=True)
    sh.text(x + 183, y + 4, "St.", ts, fill=k, bold=True)
    y += 5.5 + rh
    for name, a, st in rows:
        sub = name.startswith("  ")
        sh.text(x + (3 if sub else 0), y, name.strip(), ts, fill=k, italic=sub)
        sh.text(x + 150, y, f"{a:,.2f}", ts, "end", fill=k, italic=sub)
        sh.text(x + 180, y, f"{a / FT2_M2:,.2f}", ts, "end", fill=k, italic=sub)
        sh.text(x + 183, y, "(T)" if st == "T" else "AND.", ts, fill=k if st == "T" else tb)
        sh.line(x - 1.5, y + 1.4, x + 194.5, y + 1.4, C(mode, "grey"), 0.1)
        y += rh
    for name, a, bold in (
            (f"JUMLAH KAWASAN DILUKIS ({f_len(LOT_W)} × {f_len(SITE_DEPTH)})", s["total"], True),
            ("Landskap keras (tidak termasuk bangunan/anjung/pondok)", s["hard"], False),
            ("Landskap lembut (rumput + taman herba)", s["soft"], False),
            ("Petak pilihan P7–P10 (jika dibina, dari rumput)", s["bays_opt"], False)):
        sh.text(x, y, name, ts, fill=k, bold=bold)
        sh.text(x + 150, y, f"{a:,.2f}", ts, "end", fill=k, bold=bold)
        sh.text(x + 180, y, f"{a / FT2_M2:,.2f}", ts, "end", fill=k, bold=bold)
        y += rh
    sh.text(x, y, f"Semakan tertutup: Σ elemen − kawasan dilukis = {s['check']:.2f} m²  ·  "
                  f"Liputan (bangunan + anjung) / lot = {100 * s['cover']:.2f} % (lot TBC)", ts * 0.92, fill=k)
    return y + rh


def sheet_site(mode, num, si, sn, dxf_ents):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    tb = C(mode, "tbc")
    legends = ["prop", "wall", "a_anjung", "roof", "bay", "water", "land", "tree", "gravel", "dim", "tbc"]
    notes = [
        "!PELAN TAPAK SKEMATIK. Tiada pelan ukur, geran atau arah utara. Saiz lot, kedudukan bangunan, "
        "anjakan & susunan luaran ialah ANDAIAN penyedia (diterima pemilik untuk kiraan pratonton, 10.12.2026) – TBC.",
        "Aliran tapak: jalan utama → parit → jambatan → tembok hadapan & pintu pagar → tanah. "
        "Bangunan di sebelah KIRI (arahan pemilik).",
        f"Rev. 03 – ikut 'PLAN tapak 1.png': bangunan lebih ke dalam lot & SERONG. Sudut diukur pada lakaran "
        f"29.4° → dilukis {SITE_ANG:.0f}° (ANDAIAN). Pintu masuk D1 di bucu hadapan; anjung belakang menghadap belakang lot.",
        f"!Anjakan: bucu D1 {f_len(SITE_FRONT)} dari sempadan hadapan; bucu kiri {f_len(SITE_CLR_L)} dari "
        f"sempadan kiri – ANDAIAN (lakaran tiada skala).",
        "Proposal: parkir di hadapan dekat pintu masuk; pondok pengawal di hadapan; kereta tidak masuk ke "
        "kawasan rawatan. Laluan berbumbung segaris pintu pagar → D1.",
        "!Parkir: 6 petak + 4 pilihan (putus-putus) – TBC. Pokok besar bucu hadapan-kiri bertindih P1 – TBC.",
        "!Lebar lot 95 ft & panjang 970 ft daripada bahan terdahulu – unit/sumber TBC.",
    ]
    frame(sh, num, "PELAN INDUK TAPAK (MASTER SITE PLAN) – SKEMATIK", "1:200 @ A1  |  1:400 @ A3",
          legends, notes, si, sn)
    ox, oy = 150.0, 482.0
    v = View(sh, ox, oy, 200, dxf=dxf_ents, dxf_off=(100.0, 0.0))
    depth = SITE_DEPTH
    site_base(v, mode, depth=depth)
    v.rect(0.2, AY1, LOT_W - 0.2, depth - 0.2, "none", 0, C(mode, "land_fill"), layer="L-PLNT")
    # elemen luaran (bawah bangunan)
    v.poly(bpoly(*TERRACE_B), k, 0.25, C(mode, "hard"), True, layer="L-HARD")
    v.poly(bpoly(*STONE_B), k, 0.2, C(mode, "gravel"), True, layer="L-HARD")
    v.rect(*HERB, tb, 0.3, dash=(2, 0.8), layer="A-TBC")
    v.text((HERB[0] + HERB[2]) / 2, (HERB[1] + HERB[3]) / 2, "ZON TAMAN HERBA\n(lokasi ditanda\npemilik) – TBC",
           2.4, "middle", tb, valign="mid")
    v.rect(*REFLEX, k, 0.25, C(mode, "gravel"), layer="L-HARD")
    b = building_on_site(v, mode)
    cx, cy = b["c"]
    wt = "#ffffff" if mode == "warna" else k
    l1 = to_site(W / 2, H / 2 + 1.0)
    l2 = to_site(W / 2, H / 2 - 1.2)
    v.text(*l1, "BANGUNAN TERAPI – 2 TINGKAT", 2.8, "middle", wt, bold=True, rot=-(90 - SITE_ANG), valign="mid")
    v.text(*l2, f"{f_len(W)} × {f_len(H)} (T)", 2.4, "middle", wt, rot=-(90 - SITE_ANG), valign="mid")
    ax, ay = to_site(AJ_X0 + AJ_D / 2, H / 2)
    v.text(ax, ay, "ANJUNG BELAKANG", 2.2, "middle", k, bold=True, rot=SITE_ANG, valign="mid")
    tx_, ty_ = to_site(-1.5, H / 2 + 0.5)
    v.text(tx_, ty_, "teres kafe luar", 2.0, "middle", k, italic=True, rot=-(90 - SITE_ANG), valign="mid")
    # pintu masuk D1
    dx, dy = b["d1"]
    v.poly([(dx + 0.25 * _c(), dy - 0.25 * _s()),
            (dx + 1.6 * _c() + 0.6 * _s(), dy - 1.6 * _s() + 0.6 * _c()),
            (dx + 1.6 * _c() - 0.6 * _s(), dy - 1.6 * _s() - 0.6 * _c())], k, 0.2, k, True)
    v.text(dx + 2.3, dy - 0.7, "PINTU MASUK (D1)", 2.7, "start", k, bold=True)
    # lorong pemanduan & parkir
    v.rect(0.2, 0.0, LOT_W - 0.2, AY1, C(mode, "grey"), 0.2, C(mode, "gravel"), layer="L-HARD")
    v.text(9.0, (5.5 + AY1) / 2, "LORONG PEMANDUAN (batu kasar) – lebar 6.000 ANDAIAN", 2.7, "middle", k, layer="L-HARD")
    bays = [(0.5 + i * BAY[0], 0.5, False) for i in range(4)]
    gx = GUARD[0]
    v.rect(GUARD[0], GUARD[1], GUARD[2], GUARD[3], k, 0.35, "#ffffff", layer="A-SITE")
    v.text(gx + 1.2, 2.3, "PONDOK\nPENGAWAL\n(TBC)", 2.2, "middle", k, valign="mid")
    for i in range(2):
        bays.append((gx + 2.9 + i * BAY[0], 0.5, False))
    for i in range(4):
        bays.append((LOT_W - 0.3 - BAY[1], AY1 + 0.5 + i * BAY[0], True))
    for j, (bx, byy, side) in enumerate(bays):
        dash = (1.5, 0.8) if j >= 6 else None
        col = tb if j >= 6 else k
        w_, h_ = (BAY[1], BAY[0]) if side else BAY
        v.rect(bx, byy, bx + w_, byy + h_, col, 0.3, "#ffffff", dash=dash, layer="A-SITE")
        v.text(bx + w_ / 2, byy + h_ / 2, f"P{j + 1}", 2.7, "middle", col, valign="mid")
    v.text(LOT_W - 2.8, AY1 + 0.5 + 4 * BAY[0] + 0.9, "P7–P10: pilihan – TBC", 2.4, "middle", tb)
    dim_chain(v, [0.5 + i * BAY[0] for i in range(5)], "x", 0.5 + BAY[1] + 1.4, 0.5 + BAY[1], f_len, tsize=1.9)
    dim_chain(v, [0.5, 0.5 + BAY[1]], "y", 0.5 + 4 * BAY[0] + 1.2, 0.5 + 4 * BAY[0], f_len, tsize=1.9)
    # laluan berbumbung (pintu pagar -> D1)
    from shapely.geometry import box as _box, Polygon as _Poly
    wk = _box(*WALK).difference(_Poly(bpoly(0, 0, W, H)))
    v.poly(list(wk.exterior.coords)[:-1], k, 0.3, "#ffffff", True, dash=(2, 0.8), layer="A-SITE")
    v.text(WALK[0] - 0.6, (WALK[1] + WALK[3]) / 2 - 2.0, "Laluan berbumbung\n1.500 (ANDAIAN)", 2.3, "end", k)
    # kolam ikan
    v.poly([(POND[0] + POND[2] * math.cos(t / 12 * math.pi), POND[1] + POND[3] * math.sin(t / 12 * math.pi))
            for t in range(25)], C(mode, "water"), 0.3, C(mode, "water_fill"), True, layer="L-WATR")
    v.text(POND[0], POND[1] - POND[3] - 1.0, "Kolam ikan (TBC)", 2.2, "middle", tb)
    # pokok sedia ada bucu hadapan-kiri
    v.circle(1.6, 2.2, 2.4, C(mode, "land"), 0.4, C(mode, "land_fill"), layer="L-PLNT")
    v.circle(1.6, 2.2, 0.35, C(mode, "land"), 0.3, layer="L-PLNT")
    v.text(-7.5, 4.9, "Pokok besar sedia ada\n(SS07) – kedudukan TBC", 2.5, "end", tb)
    v.text(LOT_W / 2, depth - 3.0, "Unit VIP kayu cengal (fasa kemudian) – di belakang tapak, lokasi TBC ↑", 2.0,
           "middle", tb)
    # sudut serong
    tx_, ty_ = site_angle(v, mode)
    v.text(tx_ + 0.2, ty_, f"{SITE_ANG:.0f}° (ANDAIAN)", 2.6, "start", tb, bold=True)
    # dimensi lot & anjakan
    x0e, y0e, x1e, y1e = b["ext"]
    dim_chain(v, [0, LOT_W], "x", -14.5, -12.0, lambda L: f_len(L, True) + " (95 ft – TBC)", tbc_idx=(0,),
              tsize=2.4)
    dim_chain(v, [0, x0e, x1e, LOT_W], "x", depth + 5.5, depth, f_len, tbc_idx=(0, 1, 2), tsize=2.0)
    dim_chain(v, [0, AY1, SITE_FRONT, y1e], "y", -4.0, 0, f_len, tbc_idx=(1, 2), tsize=2.0)
    v.text(-7.0, SITE_FRONT / 2 + 3, "Anjakan ke bucu D1 – ANDAIAN", 2.4, "end", tb, rot=-90)
    view_title(sh, 40, 66, "PELAN INDUK TAPAK – BAHAGIAN HADAPAN LOT", "SKALA 1:200 @ A1 | 1:400 @ A3",
               "Skematik – kedudukan serong ikut PLAN tapak 1")
    # pelan kunci lot penuh 1:2000
    kx, ky = 560, 560
    kv = View(sh, kx, ky, 2000)
    kv.rect(0, 0, LOT_W, LOT_D, tb, 0.35, dash=(2, 0.6))
    kv.rect(0, 0, LOT_W, depth, k, 0.2, C(mode, "light"))
    kv.rect(-10, -12, LOT_W + 10, -5, C(mode, "grey"), 0.2, C(mode, "road"))
    kv.poly(bpoly(0, 0, AJ_X1, H), k, 0.3, C(mode, "wall_fill"), True)
    sh.text(kx - 2, ky - LOT_D * kv.k - 4, "PELAN KUNCI LOT PENUH (1:2000)", 2.4, fill=k, bold=True)
    sh.text(kx + 18, ky - LOT_D * kv.k / 2, f"{f_len(LOT_D, True)}\n(970 ft – TBC)", 2.2, fill=tb)
    sh.text(kx + 18, ky - 12, "Kawasan dilukis\npada 1:200", 2.4, fill=k)
    # jadual data tapak
    tx, ty = 345, 96
    sh.text(tx, ty, "DATA TAPAK (ANDAIAN kecuali dinyatakan)", 3.4, fill=k, bold=True)
    land = LOT_W * LOT_D
    rows, s = site_schedule()
    data = [
        ("Saiz lot", f"{f_len(LOT_W, True)} × {f_len(LOT_D, True)} – TBC", True),
        ("Keluasan lot", f"{f_area(land)} – TBC", True),
        ("Tapak bangunan (T)", f"{f_len(W, True)} × {f_len(H, True)} = {f_area(W * H)}", False),
        ("Anjung belakang", f"{f_len(AJ_D, True)} × {f_len(H, True)} = {f_area(AJ_D * H)}", True),
        ("Luas kasar 2 aras (T)", f_area(2 * W * H), False),
        ("Liputan tapak", f"{100 * s['cover']:.2f} % (bangunan + anjung / lot)", True),
        ("Sudut serong bangunan", f"{SITE_ANG:.0f}° dari sempadan sisi (lakaran 29.4°)", True),
        ("Anjakan hadapan → bucu D1", f"{f_len(SITE_FRONT)}", True),
        ("Jarak sisi kiri / kanan (min.)", f"{f_len(x0e)} / {f_len(LOT_W - x1e)}", True),
        ("Petak kereta", f"6 (+4 pilihan) @ {BAY[0]:.3f} × {BAY[1]:.3f} ({f_ft(BAY[0])} × {f_ft(BAY[1])})", True),
        ("Lorong pemanduan", f"{f_len(AISLE)}", True),
        ("Arah utara, aras tanah, banjir", "TBC – tidak direka", True),
    ]
    for i, (a_, b_, t_) in enumerate(data):
        sh.text(tx, ty + 7 + i * 5.2, a_, 2.7, fill=k, bold=True)
        sh.text(tx + 58, ty + 7 + i * 5.2, b_, 2.7, fill=tb if t_ else k)
    site_area_table(sh, tx, ty + 7 + len(data) * 5.2 + 6, mode)
    scale_bar(sh, 40, 565, 200, 20, 5, "BAR SKALA (sebenar pada A1 1:200)")
    north_tbc(sh, 600, 60)
    return sh


def _c():
    return math.cos(math.radians(SITE_ANG))


def _s():
    return math.sin(math.radians(SITE_ANG))


# ============================================================ A-007 landskap
def sheet_landscape(mode, num, si, sn, dxf_ents):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    tb = C(mode, "tbc")
    lc, lf = C(mode, "land"), C(mode, "land_fill")
    legends = ["wall", "a_anjung", "land", "tree", "gravel", "water", "bay", "prop", "screen", "tbc"]
    notes = [
        "Laluan pejalan kaki: batu kasar halus di tengah, batu sungai untuk laluan refleksologi – "
        "TIADA simen (tanah gambut mendap) – Proposal 0:18:24–0:20:25.",
        "Lapisan batu kasar diratakan dahulu sebelum rumput (keping 1'×1' / 1'×2') – 0:15:02–0:17:00.",
        "Tanaman: cempaka (putih, kuning, ungu), pokok herba; penghalau nyamuk – neem, serai wangi, "
        "bunga tahi ayam (0:47:50–0:50:05). Kedudukan indikatif.",
        "Batas taman herba selebar 2 ft = 0.610 m (Proposal 1:39:51). Lokasi ditanda oleh pemilik – TBC.",
        "!Kolam ikan rendam kaki (fish spa): 'perlu dibincangkan' – dilukis dekat pintu masuk; saiz TBC.",
        f"Rev. 03: bangunan serong {SITE_ANG:.0f}° & lebih ke dalam lot (ikut A-001). Mandian aura, pantri staf, "
        "mesin basuh & sidai kain di bawah anjung belakang (rujuk A-002.1).",
        "Skala 1:150 @ A1 (1:300 @ A3). Skematik – tiada ukur tapak. Keluasan: lihat jadual.",
    ]
    frame(sh, num, "PELAN LANDSKAP & SUSUN ATUR LUARAN", "1:150 @ A1  |  1:300 @ A3", legends, notes, si, sn)
    ox, oy = 100.0, 528.0
    v = View(sh, ox, oy, 150, dxf=dxf_ents, dxf_off=(150.0, 0.0))
    depth = SITE_DEPTH
    v.rect(0.2, 0.2, LOT_W - 0.2, depth, "none", 0, lf, layer="L-PLNT")
    site_base(v, mode, depth=depth, road=False)
    v.rect(0.2, 0.2, LOT_W - 0.2, AY1, C(mode, "grey"), 0.2, C(mode, "gravel"), layer="L-HARD")
    v.text(6.0, AY1 - 1.0, "Lorong & parkir: batu kasar dimampat (TBC)", 2.0, "start", k)
    for i in range(4):
        v.rect(0.5 + i * BAY[0], 0.5, 0.5 + (i + 1) * BAY[0], 0.5 + BAY[1], k, 0.25, layer="A-SITE")
        v.text(0.5 + (i + 0.5) * BAY[0], 3.0, f"P{i + 1}", 2.0, "middle", k, valign="mid")
    gx = GUARD[0]
    v.rect(*GUARD, k, 0.3, "#ffffff")
    v.text(gx + 1.2, 1.6, "PONDOK\nPENGAWAL", 1.5, "middle", k, valign="mid")
    for i in range(2):
        v.rect(gx + 2.9 + i * BAY[0], 0.5, gx + 2.9 + (i + 1) * BAY[0], 0.5 + BAY[1], k, 0.25)
        v.text(gx + 2.9 + (i + 0.5) * BAY[0], 3.0, f"P{5 + i}", 2.0, "middle", k, valign="mid")
    # teres kafe & laluan batu (bawah bangunan)
    v.poly(bpoly(*TERRACE_B), k, 0.25, C(mode, "hard"), True, layer="L-HARD")
    for i in range(4):
        tx_, ty_ = to_site(-1.5, 1.8 + i * 2.9)
        v.circle(tx_, ty_, 0.3, C(mode, "furn"), 0.25)
        v.circle(tx_ - 0.55 * _c(), ty_ + 0.55 * _s(), 0.18, C(mode, "furn"), 0.2)
        v.circle(tx_ + 0.55 * _c(), ty_ - 0.55 * _s(), 0.18, C(mode, "furn"), 0.2)
    tx_, ty_ = to_site(-3.6, H / 2)
    v.text(tx_, ty_, "TERES MEJA KAFE LUAR (3.000 ANDAIAN)", 1.8, "middle", k, rot=-(90 - SITE_ANG), valign="mid")
    v.poly(bpoly(*STONE_B), k, 0.25, C(mode, "gravel"), True, layer="L-HARD")
    n_ = int((STONE_B[2] - STONE_B[0]) / 0.6)
    for j in range(n_):
        px, py = to_site(STONE_B[0] + 0.3 + j * 0.6, -1.6 + (0.25 if j % 2 else -0.25))
        v.circle(px, py, 0.12, k, 0.15)
    tx_, ty_ = to_site(W * 0.55, -2.9)
    v.text(tx_, ty_, "Laluan batu kasar halus 1.200 (ANDAIAN) ke belakang", 1.7, "middle", k,
           rot=-(90 - SITE_ANG), valign="mid")
    building_on_site(v, mode, fill=False, walls=True)
    cx, cy = to_site(W * 0.32, H * 0.42)
    v.text(cx, cy, "BANGUNAN TERAPI (Aras 1 – rujuk A-002.1)", 2.0, "middle", k, bold=True,
           rot=-(90 - SITE_ANG), valign="mid")
    # zon anjung
    zl = ["DOBI & SIDAI", "PANTRI STAF", "MANDIAN AURA"]
    for i in range(3):
        if i:
            p0, p1 = to_site(AJ_X0, AJ_Y[i]), to_site(AJ_X1, AJ_Y[i])
            v.line(*p0, *p1, C(mode, "grey"), 0.25, (2.0, 0.8))
        zx, zy = to_site(AJ_X0 + AJ_D / 2, (AJ_Y[i] + AJ_Y[i + 1]) / 2)
        v.text(zx, zy, zl[i], 1.5, "middle", k, bold=True, rot=SITE_ANG, valign="mid")
    # pagar buluh di sisi luar mandian aura
    n_ = int((AJ_Y[3] - AJ_Y[2]) / 0.35)
    for i in range(n_):
        px, py = to_site(AJ_X1 + EAVE + 0.35, AJ_Y[2] + 0.2 + i * 0.35)
        v.circle(px, py, 0.13, lc, 0.2)
    px, py = to_site(AJ_X1 + EAVE + 1.2, AJ_Y[3] - 0.2)
    v.text(px, py, "pagar buluh + pokok menjalar\n(mandian aura) – TBC", 1.5, "start", tb, valign="mid")
    # tangki air hujan
    tx_, ty_ = to_site(TANK_B[0], TANK_B[1])
    v.circle(tx_, ty_, TANK_B[2], C(mode, "water"), 0.3, C(mode, "water_fill"))
    v.text(tx_ + 1.0, ty_, "Tangki air hujan\n(cadangan, TBC)", 1.5, "start", tb, valign="mid")
    # laluan berbumbung
    from shapely.geometry import box as _box, Polygon as _Poly
    wk = _box(*WALK).difference(_Poly(bpoly(0, 0, W, H)))
    v.poly(list(wk.exterior.coords)[:-1], k, 0.3, "#ffffff", True, dash=(2, 0.8))
    v.text((WALK[0] + WALK[2]) / 2, (WALK[1] + WALK[3]) / 2 - 2, "Laluan berbumbung 1.500", 1.5, "middle", k, rot=-90)
    # kolam ikan
    v.poly([(POND[0] + POND[2] * math.cos(t / 12 * math.pi), POND[1] + POND[3] * math.sin(t / 12 * math.pi))
            for t in range(25)], C(mode, "water"), 0.35, C(mode, "water_fill"), True, layer="L-WATR")
    v.text(POND[0], POND[1], "KOLAM IKAN\nRENDAM KAKI (TBC)", 1.4, "middle", tb, valign="mid")
    # laluan refleksologi & taman herba
    rx0, ry0, rx1, ry1 = REFLEX
    v.rect(rx0, ry0, rx1, ry1, k, 0.25, C(mode, "gravel"), layer="L-HARD")
    for j in range(int((rx1 - rx0) / 0.6)):
        v.circle(rx0 + 0.3 + j * 0.6, (ry0 + ry1) / 2, 0.2, k, 0.15)
    v.text((rx0 + rx1) / 2, ry1 + 0.5, "Laluan refleksologi batu sungai – TBC", 1.6, "middle", k)
    hx0, hy0, hx1, hy1 = HERB
    nb = int((hy1 - hy0 - 0.4) / (ft(2) + 0.6))
    for j in range(nb):
        yb = hy0 + 0.4 + j * (ft(2) + 0.6)
        v.rect(hx0 + 0.3, yb, hx1 - 0.3, yb + ft(2), lc, 0.3, lf, layer="L-PLNT")
        for i in range(int((hx1 - hx0 - 0.6) / 0.75)):
            v.circle(hx0 + 0.7 + i * 0.75, yb + ft(1), 0.18, lc, 0.2, layer="L-PLNT")
    v.rect(hx0, hy0, hx1, hy1, tb, 0.3, dash=(2, 0.8), layer="A-TBC")
    v.text((hx0 + hx1) / 2, hy0 - 0.6, "TAMAN HERBA – batas 0.610 (2 ft), lorong 0.600 (ANDAIAN)", 1.6, "middle", tb)
    dim_chain(v, [hy0 + 0.4, hy0 + 0.4 + ft(2)], "y", hx1 + 0.4, hx1 - 0.3, f_len, tsize=1.6)
    # pokok cempaka & penghalau nyamuk
    trees = [(1.6, 2.2, 2.4)]
    for (tx_, ty_) in [(1.6, 15.0), (1.6, 21.0), (6.0, 16.5), (10.0, 14.5), (21.0, 14.5), (2.5, 51.0),
                       (8.0, 53.0), (19.0, 55.0), (26.5, 47.0), (26.5, 38.5)]:
        trees.append((tx_, ty_, 1.1))
    for (tx_, ty_, r_) in trees:
        v.circle(tx_, ty_, r_, lc, 0.35, lf, layer="L-PLNT")
        v.circle(tx_, ty_, 0.15, lc, 0.25, layer="L-PLNT")
    v.text(-1.0, 4.9, "Pokok besar sedia ada\n(SS07) – TBC", 1.7, "end", tb)
    v.text(-1.0, 18.0, "Cempaka (putih/kuning/ungu)\n– kedudukan indikatif", 1.7, "end", lc)
    # pagar tanaman penghalau nyamuk di sisi belakang-kiri (y = H) bangunan
    n_ = int((AJ_X1 + 1.0) / 0.6)
    for i in range(n_ + 1):
        px, py = to_site(-0.4 + i * 0.6, H + 1.0)
        v.circle(px, py, 0.22, lc, 0.2, lf)
    px, py = to_site(W * 0.45, H + 2.4)
    v.text(px, py, "Neem / serai wangi / bunga tahi ayam (penghalau nyamuk)", 1.6, "middle", lc,
           rot=-(90 - SITE_ANG), valign="mid")
    view_title(sh, 40, 30, "PELAN LANDSKAP & SUSUN ATUR LUARAN", "SKALA 1:150 @ A1 | 1:300 @ A3",
               "Skematik – kedudukan TBC")
    scale_bar(sh, 360, 120, 150, 15, 3, "BAR SKALA (sebenar pada A1 1:150)")
    north_tbc(sh, 600, 60)
    # jadual bahan landskap
    tx, ty = 345, 150
    sh.text(tx, ty, "JADUAL ELEMEN LUARAN (Proposal)", 2.8, fill=k, bold=True)
    items = [
        ("Rumput keping 1'×1'", "RM0.80 seunit (harga disebut)"),
        ("Rumput keping 1'×2'", "RM1.80 seunit (alternatif)"),
        ("Laluan batu kasar halus", "Tengah laluan – tiada simen"),
        ("Laluan batu sungai", "Laluan refleksologi"),
        ("Cempaka 3 warna", "Dari Negeri Sembilan, selepas bina"),
        ("Pokok herba", "Cekur, kunyit hitam (anak pokok)"),
        ("Penghalau nyamuk", "Neem, serai wangi, bunga tahi ayam"),
        ("Kolam ikan rendam kaki", "Perlu dibincangkan – TBC"),
        ("Mandian aura", "Di anjung belakang + pagar buluh – TBC"),
        ("Tuaian air hujan", "Cadangan – TBC"),
    ]
    for i, (a, b_) in enumerate(items):
        sh.text(tx, ty + 6 + i * 4.4, a, 2.3, fill=k, bold=True)
        sh.text(tx + 50, ty + 6 + i * 4.4, b_, 2.3, fill=tb if "TBC" in b_ else k)
    # anggaran kuantiti landskap
    rows, s = site_schedule()
    rumput = s["soft"] - (HERB[2] - HERB[0]) * (HERB[3] - HERB[1])
    q = [
        ("Rumput / landskap lembut", f"{rumput:,.2f} m²", f"≈ {rumput / (FT * FT):,.0f} keping 1'×1'"),
        ("Batu kasar (lorong, parkir, laluan)", f"{dict((r[0], r[1]) for r in rows)['Lorong pemanduan + parkir hadapan (batu kasar)'] + dict((r[0], r[1]) for r in rows)['Laluan batu kasar halus ke belakang']:,.2f} m²", "tebal TBC"),
        ("Teres kafe luar", f"{dict((r[0], r[1]) for r in rows)['Teres meja kafe luar']:,.2f} m²", "kemasan TBC"),
        ("Taman herba", f"{(HERB[2] - HERB[0]) * (HERB[3] - HERB[1]):,.2f} m²", f"{nb} batas 0.610"),
        ("Kolam ikan", f"{math.pi * POND[2] * POND[3]:,.2f} m²", "kedalaman TBC"),
    ]
    yq = ty + 6 + len(items) * 4.4 + 8
    sh.text(tx, yq, "ANGGARAN KUANTITI LANDSKAP (ANDAIAN – untuk bajet awal)", 2.8, fill=k, bold=True)
    for i, (a, b_, c_) in enumerate(q):
        sh.text(tx, yq + 6 + i * 4.4, a, 2.3, fill=k, bold=True)
        sh.text(tx + 62, yq + 6 + i * 4.4, b_, 2.3, fill=k)
        sh.text(tx + 92, yq + 6 + i * 4.4, c_, 2.3, fill=tb)
    sh.text(tx, yq + 6 + len(q) * 4.4 + 2, f"Kawasan dilukis: {f_len(LOT_W)} × {f_len(SITE_DEPTH)} sahaja; "
            f"baki lot ke belakang TBC.", 2.2, fill=tb)
    return sh




# ============================================================ A-009 pandangan sisi
MATERIALS = [
    ("M1", f"Genting tanah liat/konkrit atas reng & kasau – bumbung pelana {PITCH:.0f}°"),
    ("M2", "Lisplang papan simen/kayu + talang (gutter)"),
    ("M3", "Tebar layar: papan kayu menegak + louvre ventilasi"),
    ("M4", f"Kaca jernih berbingkai aluminium – modul {GLASS_MOD:.3f}"),
    ("M5", "Kaca frosted berbingkai aluminium (privasi rawatan/tandas/stor)"),
    ("M6", "Dinding bata, plaster & cat (Aras 1)"),
    ("M7", "Jalur rasuk / papak & kerb – plaster & cat"),
    ("M8", f"Kaki dinding jubin/batu – tinggi {FFL1:.3f}"),
    ("M9", f"Tiang anjung {POST * 1000:.0f}×{POST * 1000:.0f} (kayu cengal / konkrit)"),
    ("M10", "Pagar buluh – Ruang Mandian Aura"),
    ("M11", f"Bumbung sengkuap anjung – genting {AJ_PITCH:.0f}° (min. ±17.5°)"),
]


def _mtag(v, x, y, code, mode):
    k = C(mode, "black")
    r = v.mm(2.4 if v.scale <= 50 else 1.6)
    v.rect(x - r * 1.25, y - r * 0.8, x + r * 1.25, y + r * 0.8, k, 0.2, "#ffffff", layer="A-TEXT")
    v.text(x, y, code, 1.9 if v.scale <= 50 else 1.3, "middle", k, bold=True, valign="mid", layer="A-TEXT")


def _out(face, d):
    """u bagi titik d meter keluar dari dinding x=W (anjung) pada pandangan H/B."""
    return (W + d) if face == "H" else -d


def draw_elevation(v, face, mode, small=False):
    m = mode
    k = C(m, "black")
    g = C(m, "grey")
    t, sub, L = FACES[face]
    ajw = AJ_D + EAVE
    ul = -OVH - (ajw - OVH if face == "B" else 0)
    ur = L + OVH + (ajw - OVH if face == "H" else 0)
    # tanah
    v.rect(ul - 1.5, -0.35, ur + 1.5, 0, "none", 0, C(m, "light"), layer="A-SITE")
    v.hatch_rect(ul - 1.5, -0.35, ur + 1.5, 0, g, 0.12, 1.2)
    # ---------------- Aras 1
    v.rect(0, 0, L, FFL2 - BEAM, k, 0.45, C(m, "el_wall_fill"), layer="A-WALL")
    v.rect(0, 0, L, FFL1, k, 0.3, C(m, "el_plinth_fill"), layer="A-WALL")
    v.rect(0, FFL2 - BEAM, L, FFL2, k, 0.3, C(m, "el_band_fill"), layer="A-WALL")
    # ---------------- Aras 2 (kerb, kaca, rasuk atas)
    gz0, gz1 = FFL2 + KERB, WP - HEAD2
    v.rect(0, FFL2, L, gz0, k, 0.3, C(m, "el_band_fill"), layer="A-WALL")
    v.rect(0, gz0, L, gz1, k, 0.3, C(m, "el_glass_fill"), layer="A-GLAZ")
    for a, b in FROST[face]:
        u0, u1 = sorted((face_u(face, a), face_u(face, b)))
        u0, u1 = max(u0, 0), min(u1, L)
        v.rect(u0, gz0, u1, gz1, "none", 0, C(m, "el_frost_fill"), layer="A-GLAZ")
        v.hatch_rect(u0, gz0, u1, gz1, C(m, "glass"), 0.08, 0.9 if v.scale <= 50 else 1.4)
    n = max(1, round(L / GLASS_MOD))
    for i in range(n + 1):
        uu = i * L / n
        v.line(uu, gz0, uu, gz1, k, 0.35 if i in (0, n) else 0.25, layer="A-GLAZ")
    v.line(0, gz1 - 0.6, L, gz1 - 0.6, k, 0.2, layer="A-GLAZ")       # palang atas (fanlight)
    v.rect(0, gz1, L, WP, k, 0.3, C(m, "el_band_fill"), layer="A-WALL")
    # ---------------- bukaan Aras 1
    tags = []
    for (ff, code, c) in OPENINGS:
        if ff != face:
            continue
        w, h, sill, _ = OPEN_TYPES[code]
        uc = face_u(face, c)
        x0, x1 = uc - w / 2, uc + w / 2
        z0 = FFL1 + sill
        z1 = z0 + h
        fill = C(m, "el_frost_fill") if code in ("T2", "T3") else C(m, "el_glass_fill")
        if code == "D7":
            fill = C(m, "el_band_fill")
        v.rect(x0 - 0.05, z0 - (0 if code.startswith("D") else 0.05), x1 + 0.05, z1 + 0.05, k, 0.35, "#ffffff",
               layer="A-DOOR")
        v.rect(x0, z0, x1, z1, k, 0.25, fill, layer="A-DOOR")
        if code == "T1":
            v.line(uc, z0, uc, z1, k, 0.25, layer="A-DOOR")
        if code == "T3":
            for j in range(1, 5):
                v.line(x0, z0 + j * h / 5, x1, z0 + j * h / 5, k, 0.15, layer="A-DOOR")
        if code.startswith("D"):
            v.rect(x0 + 0.08, z0 + 0.08 if code == "D1" else z0, x1 - 0.08, z1 - 0.08, k, 0.18, layer="A-DOOR")
            v.line(x1 - 0.15, z0 + 1.0, x1 - 0.15, z0 + 1.1, k, 0.5, layer="A-DOOR")
            # anak tangga
            base = 0.0 if code == "D1" else AJ_FFL
            nst = round((FFL1 - base) / 0.150)
            v.rect(x0 - 0.45, base, x1 + 0.45, FFL1, k, 0.3, C(m, "el_plinth_fill"), layer="A-STAIR")
            for j in range(1, nst):
                v.line(x0 - 0.45, base + j * 0.150, x1 + 0.45, base + j * 0.150, k, 0.2, layer="A-STAIR")
        tags.append((uc, z1, code))
    # ---------------- bumbung utama
    if face in ("H", "B"):
        v.poly([(-OVH, EAVE_T), (L + OVH, EAVE_T), (L + OVH, RIDGE), (-OVH, RIDGE)], k, 0.4,
               C(m, "el_roof_fill"), True, layer="A-ROOF")
        zz = EAVE_T + 0.18
        while zz < RIDGE - 0.15:
            v.line(-OVH, zz, L + OVH, zz, C(m, "furn"), 0.12, layer="A-ROOF")
            zz += 0.18
        v.rect(-OVH, RIDGE - 0.16, L + OVH, RIDGE, k, 0.3, C(m, "el_band_fill"), layer="A-ROOF")
        v.rect(-OVH, EAVE_U, L + OVH, EAVE_T, k, 0.4, "#ffffff", layer="A-ROOF")
    else:
        rz = RIDGE_U
        v.poly([(0, WP), (L, WP), (L / 2, rz)], k, 0.3, C(m, "el_wall_fill"), True, layer="A-WALL")
        uu = 0.3
        while uu < L:
            ztop = WP + (min(uu, L - uu)) * math.tan(math.radians(PITCH))
            v.line(uu, WP, uu, ztop, C(m, "furn"), 0.12, layer="A-WALL")
            uu += 0.3
        vh = 0.9
        v.poly([(L / 2 - 1.0, rz - 1.25 - vh), (L / 2 + 1.0, rz - 1.25 - vh), (L / 2 + 1.0, rz - 1.25),
                (L / 2 - 1.0, rz - 1.25)], k, 0.3, "#ffffff", True, layer="A-WALL")
        for j in range(1, 6):
            zz = rz - 1.25 - vh + j * vh / 6
            v.line(L / 2 - 1.0, zz, L / 2 + 1.0, zz, k, 0.15, layer="A-WALL")
        v.poly([(-OVH, EAVE_U), (L / 2, RIDGE_U), (L + OVH, EAVE_U), (L + OVH, EAVE_T), (L / 2, RIDGE),
                (-OVH, EAVE_T)], k, 0.4, C(m, "el_roof_fill"), True, layer="A-ROOF")
    # ---------------- anjung
    rt = 0.2 / math.cos(math.radians(AJ_PITCH))
    if face in ("H", "B"):
        u_w, u_p0, u_p1, u_e = _out(face, 0), _out(face, AJ_D - POST), _out(face, AJ_D), _out(face, ajw)
        v.rect(min(u_w, u_p1), 0, max(u_w, u_p1), AJ_FFL, k, 0.3, C(m, "el_plinth_fill"), layer="A-ANJG")
        if face == "B":
            for j in range(int((AJ_D - POST - 0.1) / 0.1)):
                uu = _out(face, 0.05 + j * 0.1)
                v.line(uu, AJ_FFL, uu, AJ_FFL + 2.1, C(m, "el_bamboo"), 0.2, layer="L-PLNT")
            v.line(_out(face, 0.05), AJ_FFL + 2.1, _out(face, AJ_D - POST), AJ_FFL + 2.1, C(m, "el_bamboo"), 0.4,
                   layer="L-PLNT")
            tags.append(((_out(face, AJ_D / 2)), AJ_FFL + 1.0, "M10"))
        v.rect(min(u_p0, u_p1), AJ_FFL, max(u_p0, u_p1), AJ_BEAM, k, 0.35, C(m, "el_band_fill"), layer="A-ANJG")
        v.poly([(u_w, AJ_TOP), (u_e, AJ_EAVE), (u_e, AJ_EAVE + rt), (u_w, AJ_TOP + rt)], k, 0.4,
               C(m, "el_roof_fill"), True, layer="A-ROOF")
    elif face == "KA":
        v.rect(0, 0, L, AJ_FFL, k, 0.3, C(m, "el_plinth_fill"), layer="A-ANJG")
        y0, y1, y2, y3 = AJ_Y
        for j in range(int((y3 - y2 - 0.1) / 0.1)):
            uu = y2 + 0.05 + j * 0.1
            v.line(uu, AJ_FFL, uu, AJ_FFL + 2.1, C(m, "el_bamboo"), 0.2, layer="L-PLNT")
        v.line(y2, AJ_FFL + 2.1, y3, AJ_FFL + 2.1, C(m, "el_bamboo"), 0.4, layer="L-PLNT")
        for yy in AJ_Y:
            ya = min(max(yy - POST / 2, 0), H - POST)
            v.rect(ya, AJ_FFL, ya + POST, AJ_EAVE, k, 0.35, C(m, "el_band_fill"), layer="A-ANJG")
        v.rect(0, AJ_EAVE + rt, L, AJ_TOP + rt, k, 0.4, C(m, "el_roof_fill"), layer="A-ROOF")
        zz = AJ_EAVE + rt + 0.16
        while zz < AJ_TOP + rt - 0.1:
            v.line(0, zz, L, zz, C(m, "furn"), 0.12, layer="A-ROOF")
            zz += 0.16
        v.rect(0, AJ_EAVE, L, AJ_EAVE + rt, k, 0.4, "#ffffff", layer="A-ROOF")
        if not small:
            for i, nm in enumerate(["DOBI & SIDAI KAIN", "PANTRI STAF", "MANDIAN AURA"]):
                v.text((AJ_Y[i] + AJ_Y[i + 1]) / 2, AJ_FFL + (1.7 if i == 2 else 1.2), nm, 2.2, "middle", k,
                       bold=True, layer="A-TEXT")
            tags.append(((y2 + y3) / 2 + 1.2, AJ_FFL + 1.0, "M10"))
    # garis tanah tebal
    v.line(ul - 1.5, 0, ur + 1.5, 0, k, 0.8, layer="A-SITE")
    if small:
        return ul, ur
    # tag bukaan
    if face == "KA":
        v.text(L / 2, AJ_EAVE + rt + 0.35, "Bukaan D7 / T2 / T3 di dinding belakang anjung (terlindung) – lihat jadual & pelan A-002.1",
               1.9, "middle", k, italic=True, layer="A-TEXT")
    for (uc, z1, code) in tags:
        if face == "KA" and not code.startswith("M") and z1 + 0.12 > AJ_EAVE:
            continue
        if code.startswith("M"):
            _mtag(v, uc, z1, code, m)
            continue
        r_ = v.mm(2.4)
        v.poly([(uc - r_, z1 + 0.12 + r_), (uc, z1 + 0.12 + 2 * r_), (uc + r_, z1 + 0.12 + r_), (uc, z1 + 0.12)],
               k, 0.2, "#ffffff", True, layer="A-DOOR")
        v.text(uc, z1 + 0.12 + r_, code, 1.8, "middle", k, bold=True, valign="mid", layer="A-DOOR")
    # tag kemasan
    gl = sorted(FROST[face]) and FROST[face][0]
    mt = [("M1" if face in ("H", "B") else "M3", L * 0.30, (RIDGE + EAVE_T) / 2 if face in ("H", "B") else WP + 1.2),
          ("M2", L * 0.72, (EAVE_U + EAVE_T) / 2),
          ("M6", L * 0.5, FFL1 + 0.45),
          ("M7", L * 0.62, FFL2 - BEAM / 2), ("M8", L * 0.45, FFL1 / 2 + (AJ_FFL / 2 if face == "KA" else 0)),
          ("M4", 0.6 if face in ("H", "B") else L * 0.5, (gz0 + gz1) / 2)]
    if face in ("KI", "KA"):
        mt.append(("M1", L * 0.15, EAVE_T + 0.9))
    if face != "KI":
        fr = FROST[face]
        a, b = sorted((face_u(face, fr[0][0]), face_u(face, fr[0][1])))
        mt.append(("M5", (max(a, 0) + min(b, L)) / 2, (gz0 + gz1) / 2))
    if face in ("H", "B"):
        mt += [("M9", (_out(face, AJ_D - POST) + _out(face, AJ_D)) / 2, 1.2),
               ("M11", (_out(face, 0) + _out(face, ajw)) / 2, (AJ_TOP + AJ_EAVE) / 2 + 0.5)]
    if face == "KA":
        mt = [t for t in mt if t[0] != "M6"]
        mt += [("M9", AJ_Y[1], 1.6), ("M11", L * 0.75, (AJ_EAVE + AJ_TOP) / 2 + 0.1)]
    for code, uu, zz in mt:
        _mtag(v, uu, zz, code, m)
    # penanda aras
    xm = ul - 0.4
    for name, z in elev_schedule()[3]:
        v.line(xm, z, 0 if z < WP + 0.01 else ul + 0.4, z, g, 0.13, (2, 1), layer="A-DIM")
        p = v.mm(1.8)
        v.poly([(xm - p, z + p * 1.4), (xm + p, z + p * 1.4), (xm, z)], k, 0.25, k, True, layer="A-DIM")
        v.text(xm - v.mm(3), z + v.mm(1.2), f"{'±' if z == 0 else '+'}{z:.3f}", 2.4, "end", k, bold=True,
               layer="A-DIM")
        v.text(xm - v.mm(3), z - v.mm(2.4), name, 1.9, "end", k, layer="A-DIM")
    # dimensi
    xs = [0]
    for (ff, code, c) in OPENINGS:
        if ff == face:
            w = OPEN_TYPES[code][0]
            uc = face_u(face, c)
            xs += [uc - w / 2, uc + w / 2]
    xs = sorted(set(round(x, 6) for x in xs + [L]))
    dim_chain(v, xs, "x", -v.mm(13), 0, f_len, tsize=2.0, label="BUKAAN")
    ov = [-OVH, 0, L, L + OVH]
    if face == "H":
        ov = [-OVH, 0, L, L + AJ_D, L + ajw]
    if face == "B":
        ov = [-ajw, -AJ_D, 0, L, L + OVH]
    dim_chain(v, ov, "x", -v.mm(24), 0, f_len, tsize=2.2, tbc_idx=tuple(range(len(ov) - 1)) if False else ())
    dim_chain(v, [0, L], "x", -v.mm(35), 0, lambda x: f_len(x, True) + " DINDING KE DINDING (T)", tsize=2.8)
    xr = ur + v.mm(9)
    dim_chain(v, [0, FFL1, FFL2, WP, RIDGE], "y", xr, ur, f_len, tsize=2.2)
    dim_chain(v, [FFL2, FFL2 + KERB, WP - HEAD2, WP], "y", xr + v.mm(11), L if face != "H" else L, f_len, tsize=2.0)
    if face in ("H", "B", "KA"):
        dim_chain(v, [AJ_FFL, AJ_EAVE, AJ_TOP], "y", xr + v.mm(22), ur, f_len, tsize=2.0)
    return ul, ur


def key_elev(sh, x, y, face):
    """Pelan kunci: arah pandangan."""
    m = sh.mode
    k = C(m, "black")
    v = View(sh, x, y, 400)
    v.rect(0, 0, W, H, k, 0.3, C(m, "light"))
    v.rect(AJ_X0, 0, AJ_X1, H, k, 0.25, C(m, "a_anjung"))
    tb = C(m, "tbc")
    a = {"H": ((W / 2, -4.5), (W / 2, -0.8)), "B": ((W / 2, H + 4.5), (W / 2, H + 0.8)),
         "KI": ((-4.5, H / 2), (-0.8, H / 2)), "KA": ((AJ_X1 + 4.5, H / 2), (AJ_X1 + 0.8, H / 2))}[face]
    (x0, y0), (x1, y1) = a
    v.line(x0, y0, x1, y1, tb, 0.6)
    ang = math.atan2(y1 - y0, x1 - x0)
    q = 1.4
    v.poly([(x1, y1), (x1 - q * math.cos(ang) + q * 0.5 * math.sin(ang), y1 - q * math.sin(ang) - q * 0.5 * math.cos(ang)),
            (x1 - q * math.cos(ang) - q * 0.5 * math.sin(ang), y1 - q * math.sin(ang) + q * 0.5 * math.cos(ang))],
           tb, 0.2, tb, True)
    v.text(A0 + ft(1.5) + DW / 2, 0.9, "D1", 1.6, "middle", k, bold=True)
    sh.text(x - 8, y - H * v.k - 9, "PELAN KUNCI – ARAH PANDANGAN (1:400)", 2.2, fill=k, bold=True)


def elev_tables(sh, x, y, face, mode):
    k = C(mode, "black")
    tb = C(mode, "tbc")
    faces, counts, roof, levels = elev_schedule()
    fd = faces[face]
    # bukaan sisi ini
    sh.text(x, y, "JADUAL BUKAAN – SISI INI (ANDAIAN)", 3.0, fill=k, bold=True)
    yy = y + 6
    for h_, cx in (("Kod", 0), ("Bil.", 13), ("L × T (m)", 25), ("Ambang", 58), ("Luas m²", 92), ("Keterangan", 100)):
        sh.text(x + cx, yy, h_, 2.3, "end" if h_ == "Luas m²" else "start", fill=k, bold=True)
    yy += 4.6
    tot = 0
    for code, (w, h, sill, desc) in OPEN_TYPES.items():
        nn = counts.get(code, {}).get(face, 0)
        if not nn:
            continue
        a = nn * w * h
        tot += a
        sh.text(x, yy, code, 2.3, fill=k, bold=True)
        sh.text(x + 13, yy, str(nn), 2.3, fill=k)
        sh.text(x + 25, yy, f"{w:.3f} × {h:.3f}", 2.3, fill=k)
        sh.text(x + 58, yy, f"+{FFL1 + sill:.3f}" if sill else f"FFL +{FFL1:.3f}", 2.3, fill=k)
        sh.text(x + 92, yy, f"{a:.2f}", 2.3, "end", fill=k)
        sh.text(x + 100, yy, desc.split(" – ")[0], 2.1, fill=k)
        yy += 4.4
    sh.text(x, yy, f"Jumlah bukaan Aras 1: {fd['n']} unit = {tot:.2f} m² ({tot / FT2_M2:.2f} ft²)", 2.4, fill=k, bold=True)
    # keluasan fasad
    yy += 9
    sh.text(x, yy, "KIRAAN KELUASAN FASAD – SISI INI (ANDAIAN)", 3.0, fill=k, bold=True)
    yy += 6
    rows = [
        (f"Panjang dinding (T)", f_len(fd["L"])),
        (f"Aras 1 kasar: {fd['L']:.3f} × {FFL2:.3f}", f_area(fd["a1"])),
        ("  tolak bukaan Aras 1", f_area(fd["ops"])),
        ("  Aras 1 dinding padu (bersih)", f_area(fd["net1"])),
        (f"Aras 2 kasar: {fd['L']:.3f} × {WP - FFL2:.3f}", f_area(fd["a2"])),
        (f"  kaca jernih (tinggi {WP - HEAD2 - FFL2 - KERB:.3f})", f_area(fd["clear"])),
        ("  kaca frosted", f_area(fd["frost"])),
        ("  kerb + rasuk atas", f_area(fd["band2"])),
    ]
    if fd["gable"]:
        rows.append((f"Tebar layar (segi tiga) {H:.3f} × {RIDGE_U - WP:.3f} ÷ 2", f_area(fd["gable"])))
    rows.append(("JUMLAH FASAD KASAR SISI INI", f_area(fd["total"])))
    for a, b in rows:
        bold = a.startswith("JUMLAH")
        sh.text(x + (3 if a.startswith("  ") else 0), yy, a.strip(), 2.3, fill=k, bold=bold)
        sh.text(x + 150, yy, b, 2.3, "end", fill=k, bold=bold)
        yy += 4.4
    return yy


def materials_table(sh, x, y, mode, ts=2.3):
    k = C(mode, "black")
    sh.text(x, y, "KEMASAN / BAHAN (ANDAIAN – TBC)", 3.0, fill=k, bold=True)
    yy = y + 6
    for code, desc in MATERIALS:
        sh.rect(x, yy - 2.6, 8, 3.6, k, 0.2, "#ffffff")
        sh.text(x + 4, yy - 0.2, code, 2.0, "middle", k, bold=True)
        sh.text(x + 11, yy, desc, ts, fill=k)
        yy += 4.5
    return yy


def elev_notes():
    return [
        "!Tiada lukisan pandangan sisi dalam bahan sumber. Semua ketinggian, tingkap, bumbung & kemasan ialah "
        "ANDAIAN penyedia (arahan pemilik 11.12.2026: kiraan mengikut penyedia) – TBC.",
        f"Aras: tanah ±0.000; lantai Aras 1 +{FFL1:.3f}; lantai Aras 2 +{FFL2:.3f} (lantai ke lantai {FFL2 - FFL1:.3f}); "
        f"alang bumbung +{WP:.3f}; perabung +{RIDGE:.3f}.",
        f"Bumbung utama genting pelana {PITCH:.0f}°, perabung sepanjang bangunan, cucur atap {OVH:.3f} semua sisi. "
        f"Anjung belakang: sengkuap {AJ_PITCH:.0f}°.",
        "Aras 1 konkrit/bata berplaster; Aras 2 dinding kaca berbingkai (Proposal). Kaca frosted di ruang "
        "rawatan, tandas & stor untuk privasi.",
        "Panjang dinding (T) ikut pelan A-002; tingkap diletak ikut fungsi ruang dalam pelan (tiada dalam lakaran).",
        "!Tingkap/pintu kecemasan, ventilasi & pencahayaan perlu disemak ikut UBBL – TBC.",
    ]


def sheet_elev(face, mode, num, si, sn, dxf_ents):
    sh = Sheet(mode=mode)
    t, sub, L = FACES[face]
    legends = ["el_roof", "el_wall", "el_glass", "el_frost", "el_plinth", "dim", "tbc", "derived"]
    if face in ("KA", "B"):
        legends.insert(5, "screen")
    frame(sh, num, f"{t} – ARAS 1 & ARAS 2", "1:50 @ A1  |  1:100 @ A3", legends, elev_notes(), si, sn)
    ajw = AJ_D + EAVE
    ul = -OVH - (ajw - OVH if face == "B" else 0)
    ur = L + OVH + (ajw - OVH if face == "H" else 0)
    kk = 20.0
    content = (ur - ul) * kk + 48 + 48
    ox = 22 + (634 - content) / 2 + 48 - ul * kk
    v = View(sh, ox, 335, 50, dxf=dxf_ents)
    draw_elevation(v, face, mode)
    view_title(sh, 40, 66, f"{t} ({sub})", "SKALA 1:50 @ A1 | 1:100 @ A3", "Ketinggian & bukaan ANDAIAN – lihat nota")
    yb = elev_tables(sh, 40, 418, face, mode)
    materials_table(sh, 240, 418, mode)
    key_elev(sh, 520, 520, face)
    scale_bar(sh, 40, 565, 50, 5, 1, "BAR SKALA (sebenar pada A1 1:50)")
    return sh


def sheet_elev_summary(mode, num, si, sn):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    tb = C(mode, "tbc")
    frame(sh, num, "PANDANGAN SISI – RINGKASAN 4 SISI & JADUAL KIRAAN FASAD / BUMBUNG", "1:200 @ A1  |  1:400 @ A3",
          ["el_roof", "el_wall", "el_glass", "el_frost", "tbc"], elev_notes()[:3] + [
              "Jadual: keluasan fasad kasar = panjang dinding × tinggi (tanah → alang bumbung) + tebar layar.",
              "Kuantiti genting = luas cerun × 10.5 keping/m² (ANDAIAN; ikut jenis genting dipilih)."], si, sn)
    pos = {"H": (70, 140), "B": (360, 140), "KI": (95, 262), "KA": (385, 262)}
    for f, (x, y) in pos.items():
        v = View(sh, x, y, 200)
        draw_elevation(v, f, mode, small=True)
        t, sub, L = FACES[f]
        sh.text(x - 6, y + 9, f"{t}", 3.0, fill=k, bold=True)
        sh.text(x - 6, y + 13.5, sub, 2.2, fill=k)
    faces, counts, roof, levels = elev_schedule()
    # jadual fasad
    x, y = 34, 300
    sh.text(x, y, "A. KELUASAN FASAD (m²) – ANDAIAN", 3.4, fill=k, bold=True)
    cols = [("Sisi", 0), ("Panjang m (ft)", 34), ("Aras 1 kasar", 92), ("Bukaan", 115), ("A1 bersih", 138),
            ("Aras 2 kasar", 163), ("Kaca jernih", 188), ("Frosted", 210), ("Tebar layar", 235), ("JUMLAH", 262)]
    y += 6.5
    sh.rect(x - 1.5, y - 4, 268, 5.6, k, 0.25, C(mode, "light"))
    for h_, cx in cols:
        sh.text(x + cx, y, h_, 2.3, "end" if cx >= 92 else "start", fill=k, bold=True)
    y += 5.5
    sums = dict(a1=0, ops=0, net1=0, a2=0, clear=0, frost=0, gable=0, total=0)
    for f in ("H", "B", "KI", "KA"):
        d = faces[f]
        vals = [FACES[f][0].replace("PANDANGAN ", "").title(), f_len(d["L"])] + [f"{d[q]:.2f}" for q in
                                                                                  ("a1", "ops", "net1", "a2", "clear", "frost", "gable", "total")]
        for (h_, cx), val in zip(cols, vals):
            sh.text(x + cx, y, val, 2.3, "end" if cx >= 92 else "start", fill=k)
        for q in sums:
            sums[q] += d[q]
        y += 4.6
    vals = ["JUMLAH", ""] + [f"{sums[q]:.2f}" for q in ("a1", "ops", "net1", "a2", "clear", "frost", "gable", "total")]
    for (h_, cx), val in zip(cols, vals):
        sh.text(x + cx, y, val, 2.3, "end" if cx >= 92 else "start", fill=k, bold=True)
    y += 4.6
    sh.text(x, y, f"(ft²: jumlah fasad {sums['total'] / FT2_M2:,.2f}; kaca keseluruhan "
                  f"{(sums['clear'] + sums['frost']) / FT2_M2:,.2f}; dinding padu Aras 1 {sums['net1'] / FT2_M2:,.2f})",
            2.2, fill=k)
    # jadual bukaan keseluruhan
    y += 9
    sh.text(x, y, "B. JADUAL BUKAAN KESELURUHAN (Aras 1) – ANDAIAN", 3.4, fill=k, bold=True)
    y += 6.5
    hd = [("Kod", 0), ("L × T (m)", 14), ("Ambang", 52), ("Hadapan", 82), ("Belakang", 102), ("Kiri", 118),
          ("Kanan", 134), ("Jumlah", 152), ("Luas m²", 175), ("Keterangan", 180)]
    sh.rect(x - 1.5, y - 4, 268, 5.6, k, 0.25, C(mode, "light"))
    for h_, cx in hd:
        sh.text(x + cx, y, h_, 2.3, "end" if h_ in ("Luas m²",) else "start", fill=k, bold=True)
    y += 5.5
    tota = 0
    totn = 0
    for code, (w, h, sill, desc) in OPEN_TYPES.items():
        c = counts.get(code, {})
        nn = sum(c.values())
        a = nn * w * h
        tota += a
        totn += nn
        vals = [code, f"{w:.3f} × {h:.3f}", f"+{FFL1 + sill:.3f}" if sill else "FFL"] + \
               [str(c.get(f, 0)) for f in ("H", "B", "KI", "KA")] + [str(nn), f"{a:.2f}", desc.split(" – ")[0]]
        for (h_, cx), val in zip(hd, vals):
            sh.text(x + cx, y, val, 2.3, "end" if h_ == "Luas m²" else "start", fill=k, bold=(h_ == "Kod"))
        y += 4.6
    sh.text(x, y, f"JUMLAH: {totn} bukaan = {tota:.2f} m² ({tota / FT2_M2:.2f} ft²)", 2.4, fill=k, bold=True)
    # bumbung & ketinggian
    x2, y2 = 330, 300
    sh.text(x2, y2, "C. BUMBUNG, KETINGGIAN & KUANTITI – ANDAIAN", 3.4, fill=k, bold=True)
    rows = [
        (f"Bumbung utama pelana {PITCH:.0f}° – panjang cerun", f_len(roof["slope"])),
        (f"Panjang bumbung (dinding + 2 × cucur {OVH:.3f})", f_len(roof["length"])),
        ("Luas cerun bumbung utama (2 cerun)", f_area(roof["area"])),
        ("Luas pelan bumbung (unjuran mendatar)", f_area(roof["plan_area"])),
        (f"Anggaran genting @ {TILE_PER_M2} keping/m²", f"{math.ceil(roof['tiles']):,} keping"),
        ("Panjang perabung (ridge)", f_len(roof["ridge"])),
        ("Panjang lisplang cucur (2 sisi)", f_len(roof["fascia"])),
        ("Panjang papan tebar layar / barge (4)", f_len(roof["barge"])),
        ("Panjang talang (2 sisi + anjung)", f_len(roof["gutter"])),
        (f"Bumbung anjung sengkuap {AJ_PITCH:.0f}° – luas", f_area(roof["aj_area"])),
        (f"Anggaran genting anjung", f"{math.ceil(roof['aj_tiles']):,} keping"),
        ("JUMLAH LUAS BUMBUNG (utama + anjung)", f_area(roof["area"] + roof["aj_area"])),
    ]
    y2 += 6.5
    for a, b in rows:
        bold = a.startswith("JUMLAH")
        sh.text(x2, y2, a, 2.3, fill=k, bold=bold)
        sh.text(x2 + 160, y2, b, 2.3, "end", fill=k, bold=bold)
        y2 += 4.5
    y2 += 3
    sh.text(x2, y2, "ARAS (dari aras tanah)", 2.8, fill=k, bold=True)
    y2 += 5
    for name, z in levels + [("Bawah cucur bumbung utama", EAVE_U), ("Bawah cucur anjung", AJ_EAVE),
                             ("Aras lantai anjung", AJ_FFL)]:
        sh.text(x2, y2, name, 2.3, fill=k)
        sh.text(x2 + 160, y2, f"{'±' if z == 0 else '+'}{z:.3f} ({f_ft(z)})", 2.3, "end", fill=k)
        y2 += 4.4
    sh.text(x2, y2 + 2, f"Tinggi keseluruhan bangunan ≈ {f_len(RIDGE, True)} (ANDAIAN)", 2.6, fill=tb, bold=True)
    scale_bar(sh, 470, 565, 200, 20, 5, "BAR SKALA (1:200)")
    return sh


# ============================================================ A-000 & A-008
SHEETS = [
    ("A-000", "KULIT, SENARAI LUKISAN & NOTA AM", "—"),
    ("A-001", "PELAN INDUK TAPAK (MASTER SITE PLAN) – SKEMATIK", "1:200 @ A1"),
    ("A-002.1", "PELAN LANTAI ARKITEK – ARAS 1", "1:50 @ A1"),
    ("A-002.2", "PELAN LANTAI ARKITEK – ARAS 2", "1:50 @ A1"),
    ("A-003.1", "PELAN DIMENSI TERPERINCI – ARAS 1", "1:50 @ A1"),
    ("A-003.2", "PELAN DIMENSI TERPERINCI – ARAS 2", "1:50 @ A1"),
    ("A-004.1", "PELAN SUSUN ATUR PERABOT & RUANG – ARAS 1", "1:50 @ A1"),
    ("A-004.2", "PELAN SUSUN ATUR PERABOT & RUANG – ARAS 2", "1:50 @ A1"),
    ("A-005", "PELAN SIRKULASI & PERGERAKAN – ARAS 1 & 2", "1:100 @ A1"),
    ("A-006", "JADUAL KELUASAN (AREA SCHEDULE)", "1:200 @ A1"),
    ("A-007", "PELAN LANDSKAP & SUSUN ATUR LUARAN", "1:150 @ A1"),
    ("A-008", "JADUAL PERCANGGAHAN & SENARAI SEMAKAN QC", "—"),
    ("A-009.1", "PANDANGAN HADAPAN (SISI PINTU MASUK D1)", "1:50 @ A1"),
    ("A-009.2", "PANDANGAN BELAKANG", "1:50 @ A1"),
    ("A-009.3", "PANDANGAN SISI KIRI (SISI KAFE)", "1:50 @ A1"),
    ("A-009.4", "PANDANGAN SISI KANAN (SISI ANJUNG)", "1:50 @ A1"),
    ("A-010", "PANDANGAN SISI – RINGKASAN & JADUAL KIRAAN FASAD/BUMBUNG", "1:200 @ A1"),
]

DISCREPANCIES = [
    ("D01", "Konsep bangunan", "Proposal & lakaran: bangunan 2 tingkat (bawah konkrit, atas kaca). Model 3D & pelan HP-01..04 terdahulu: dangau 1 tingkat, 2 bilik urut.",
     "Set ini mengikut bahan terbaru (2 tingkat). Model 3D/HP lama TIDAK dikemas kini.", "Sahkan model/pelan lama digantikan."),
    ("D02", "Tiada ukuran", "Lakaran 'Plan Anjung.pdf' tiada sebarang angka ukuran atau skala.",
     "Ukuran diterbitkan daripada modul 8'×10' + nisbah lakaran (T).", "Beri ukuran sebenar / keluasan kontraktor."),
    ("D03", "Bilangan katil Aras 1", "Proposal: 2 lelaki + 2 perempuan (1:00:26). Lakaran: 3 + 3 katil.",
     "Ikut lakaran (3 + 3).", "Sahkan 2+2 atau 3+3."),
    ("D04", "Bilangan katil Aras 2", "Proposal: 5 lelaki + 5 perempuan (1:00:29). Lakaran: 4 + 4 katil.",
     "Ikut lakaran (4 + 4).", "Sahkan 4+4 atau 5+5."),
    ("D05", "Kerusi refleksologi", "Proposal: 2 di atas + 1 di bawah. Lakaran: 2 di Aras 1 + 2 di Aras 2.",
     "Ikut lakaran (2 + 2).", "Sahkan bilangan."),
    ("D06", "Tangga", "Tangga 5'×7' (lakaran) terlalu kecil untuk 1 penerbangan. Tangga kiri ada di Aras 2 sahaja.",
     "Dilukis ikut lakaran, ditanda TBC.", "Sahkan tinggi aras & jenis tangga (L/U); kedudukan tangga wanita."),
    ("D07", "Bilik staf & pejabat", "Proposal: bilik kakitangan di belakang kaunter + pejabat kecil. Tiada dalam lakaran.",
     "Tidak dilukis.", "Sahkan perlu/tidak & lokasi."),
    ("D08", "Bilik rawatan OKU", "Proposal: bilik OKU berhampiran tandas, asing L/P. Lakaran tidak melabel bilik OKU.",
     "Bilik Rawatan 1 (dengan tandas dalaman) dicadang untuk OKU – TBC.", "Sahkan bilik OKU & tandas OKU."),
    ("D09", "Akses Tandas 1 & 3", "Pintu tandas (lakaran) membuka ke kubikel ke-3/ke-4, bukan ke lorong.",
     "Dilukis ikut lakaran.", "Pertimbang alih pintu ke lorong (pelan alternatif)."),
    ("D10", "Landai OKU", "Lakaran: 'laluan tangga kerusi roda' di sisi kafe; tiada saiz/aras lantai.",
     "Lebar 1.200 ANDAIAN; panjang dari lakaran.", "Sahkan aras lantai & kedudukan pintu landai."),
    ("D11", "Parkir", "Proposal: 5–6 atau 10 petak; bangunan di kiri; pintu pagar hampir tengah (foto tapak).",
     "6 petak + 4 pilihan (skematik).", "Sahkan bilangan & susunan."),
    ("D12", "Pokok bucu hadapan-kiri", "Pokok besar sedia ada (SS07) bertindih dengan P1 dalam susunan skematik.",
     "Ditanda TBC.", "Kekal atau tebang? Kedudukan tepat."),
    ("D13", "Bangunan serong", "Proposal: bangunan diletak serong untuk pemandangan belakang. 'PLAN tapak 1.png': serong ±29.4°, lebih ke dalam lot.",
     f"Rev. 03: dilukis serong {SITE_ANG:.0f}°, bucu D1 {SITE_FRONT:.3f} m dari sempadan hadapan (ANDAIAN).", "Sahkan sudut & anjakan di tapak (ukur)."),
    ("D14", "Klien / pemilik", "Proposal: 'Tok/Datuk' = pemilik tanah & projek; 'Paksu' = perancang konsep.",
     f"Blok tajuk: KLIEN = {CLIENT}; DISEDIAKAN UNTUK = Pak Su Den.", "Sahkan nama klien untuk blok tajuk."),
    ("D15", "Dimensi lot", "95 × 970 (diandaikan kaki) dari bahan terdahulu; tiada pelan ukur/geran; arah utara tiada.",
     "Digunakan sebagai TBC sahaja.", "Beri pelan ukur / geran / pin lokasi."),
    ("D16", "Anjung belakang (Rev. 02)", "Lakaran: 'ruang mesin staff / mandian aura' & 'mesin basuh & sidaian' di luar dinding kanan. "
     "Arahan pemilik Rev. 02: Mandian Aura / Makan Staf (Pantri) / Mesin Basuh & Sidai Kain di bawah bumbung (anjung) belakang Aras 1.",
     f"Anjung dilukis sepanjang dinding belakang, dalam {f_len(AJ_D)} ANDAIAN; zon atas→bawah ikut urutan arahan.",
     "Sahkan dalam anjung, urutan zon, privasi mandian aura, aras lantai, bumbung & bekalan air/longkang."),
    ("D17", "Keluasan besar", f"Keluasan terbitan {2 * W * H:.2f} m² (2 aras) – mungkin melebihi bajet ±RM200,000.",
     "Dilapor sahaja.", "Semak dengan kontraktor."),
    ("D18", "Skala lakaran tapak", "'PLAN tapak 1.png' tiada skala: saiz bangunan dalam lakaran ±½ saiz sebenar berbanding lebar lot 95 ft.",
     f"Saiz bangunan sebenar (T) dikekalkan; jarak sisi kiri {SITE_CLR_L:.3f} m & hadapan {SITE_FRONT:.3f} m – ANDAIAN selesa.",
     "Sahkan lebar lot sebenar (95 ft?) & kedudukan bangunan."),
    ("D19", "Pandangan sisi", "Tiada lukisan pandangan sisi, ketinggian, tingkap atau bentuk bumbung dalam bahan (selain 'bumbung genting' & 'atas kaca').",
     f"Rev. 04: dilukis dengan ANDAIAN – lantai ke lantai {FFL2 - FFL1:.3f}, bumbung pelana {PITCH:.0f}°, perabung +{RIDGE:.3f}; tingkap ikut fungsi ruang.",
     "Sahkan ketinggian aras, bentuk bumbung (pelana/limas/tebar layar), jenis & saiz tingkap."),
]

QC = [
    ("Semua bahan Drive dibaca (Proposal .docx, Plan Anjung.pdf, PLAN tapak 1.png)", "LULUS"),
    ("Rev. 03: tapak – Σ elemen luaran = kawasan dilukis (ralat 0.00 m²)", "LULUS"),
    ("Rev. 04: pandangan sisi 4 sisi – panjang dinding sama dengan pelan (T)", "LULUS"),
    ("Rev. 02: anjung belakang ditambah tanpa ubah susun atur dalaman", "LULUS"),
    ("Lakaran diputar 180° & dibaca untuk Aras 1 dan Aras 2", "LULUS"),
    ("Susun atur & bilangan katil lakaran dikekalkan tanpa ubah", "LULUS"),
    ("Tiada ukuran direka sebagai 'disahkan' – semua ditanda (T)/ANDAIAN/TBC", "LULUS"),
    ("Unit dwi: meter 3 t.p. + kaki dalam kurungan (2 t.p. jika bukan bulat)", "LULUS"),
    ("Penukaran: 1 ft = 0.3048 m; 1 ft² = 0.09290304 m² (kiraan nilai penuh)", "LULUS"),
    ("Rantai dimensi Σ segmen = keseluruhan (lebar & dalam, kedua-dua aras)", "LULUS"),
    ("Semakan tertutup luas: Σ ruang + dinding + bukaan = dalaman (ralat 0.00 m²)", "LULUS"),
    ("3 lapisan dimensi (dalaman, luaran, keseluruhan) pada A-003", "LULUS"),
    ("Blok tajuk lengkap pada setiap helaian + petunjuk", "LULUS"),
    ("Bar skala sebenar (m & ft) pada setiap pelan berskala", "LULUS"),
    ("Arah utara tidak direka – ditanda TBC", "LULUS"),
    ("Versi warna CAD + versi hitam-putih tulen", "LULUS"),
    ("Ukuran tapak / ukur / aras tanah / banjir", "TBC – tiada data"),
    ("Pematuhan UBBL / Bomba / MS 1184 (OKU)", "BELUM – di luar skop pratonton"),
    ("Format akhir A1 PDF, DWG, PNG 300 dpi semua helaian", "Selepas kelulusan"),
]


def sheet_discrepancy(mode, num, si, sn):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    tb = C(mode, "tbc")
    frame(sh, num, "JADUAL PERCANGGAHAN & SENARAI SEMAKAN QC", "Tiada skala", ["tbc", "derived"],
          ["Jadual ini mesti dijawab sebelum Fasa 5 (pembetulan) & Fasa 6 (lukisan akhir).",
           "Tiada percanggahan diselesaikan dengan meneka – semua dibiarkan TBC.",
           "Penambahbaikan (cth. tangga, pintu tandas) akan dilukis sebagai PELAN ALTERNATIF berasingan, "
           "bukan mengubah pelan asal."], si, sn)
    x, y = 34, 30
    sh.text(x, y, "A. JADUAL PERCANGGAHAN (DISCREPANCY TABLE)", 4.0, fill=k, bold=True)
    y += 8
    cols = [0, 15, 58, 250, 420, 610]
    widths = [14, 42, 190, 168, 186, 0]
    heads = ["No.", "Perkara", "Bahan sumber menyatakan / ditemui", "Tindakan dalam set ini", "Soalan / keputusan diperlukan"]
    sh.rect(x - 2, y - 4.5, 610, 7, k, 0.3, C(mode, "light"))
    for c_, h_ in zip(cols, heads):
        sh.text(x + c_, y, h_, 3.0, fill=k, bold=True)
    y += 7.5
    for row in DISCREPANCIES:
        cells = [wrap(t, 2.8, widths[i] - 3) for i, t in enumerate(row)]
        n = max(len(c_) for c_ in cells)
        for i, c_ in enumerate(cells):
            for j, ln in enumerate(c_):
                sh.text(x + cols[i], y + j * 3.6, ln, 2.8, fill=tb if i == 4 else k, bold=(i <= 1))
        y += n * 3.6 + 2.0
        sh.line(x - 2, y - 3.2, x + 608, y - 3.2, C(mode, "grey"), 0.12)
    y += 6
    sh.text(x, y, "B. SENARAI SEMAKAN QC (QUALITY CONTROL)", 4.0, fill=k, bold=True)
    y += 7
    for i, (a, b) in enumerate(QC):
        col = k if b == "LULUS" else tb
        half = (len(QC) + 1) // 2
        cx_ = x + (0 if i < half else 305)
        cy_ = y + (i % half) * 5.0
        sh.text(cx_, cy_, f"[  ]  {a}" if b != "LULUS" else f"[√]  {a}", 2.9, fill=k)
        sh.text(cx_ + 232, cy_, b, 2.9, fill=col, bold=True)
    return sh


def sheet_cover(rows, summ, mode, num, si, sn):
    sh = Sheet(mode=mode)
    k = C(mode, "black")
    tb = C(mode, "tbc")
    frame(sh, num, "KULIT, SENARAI LUKISAN & NOTA AM", "Tiada skala",
          ["wall", "glz", "door", "stair", "curtain", "furn", "dim", "land", "water", "tbc", "derived"],
          ["Set pratonton untuk semakan pemilik (Fasa 4). Format akhir selepas kelulusan."], si, sn)
    x = 40
    sh.text(x, 60, PROJECT, 16, fill=k, bold=True)
    sh.text(x, 72, PROJECT_SUB, 6, fill=k)
    sh.text(x, 84, "SET LUKISAN TEKNIKAL ARKITEK 2D – REV. 04 (PRATONTON)", 5, fill=k, bold=True)
    sh.text(x, 92, f"{STATUS}  ·  {DATE}  ·  Disediakan untuk: {PREPARED_FOR}", 3.4, fill=tb, bold=True)
    y = 110
    sh.text(x, y, "SENARAI LUKISAN", 4.0, fill=k, bold=True)
    y += 7
    for i, (n_, t_, s_) in enumerate(SHEETS):
        sh.text(x, y, n_, 3.4, fill=k, bold=True)
        sh.text(x + 24, y, t_, 3.4, fill=k)
        sh.text(x + 180, y, s_, 3.4, fill=k)
        y += 5.8
    y += 6
    sh.text(x, y, "SUMBER BAHAN (Google Drive – folder baharu)", 4.0, fill=k, bold=True)
    y += 7
    for t_ in ["1. Plan Anjung.pdf – lakaran tangan 1 halaman (imbasan CamScanner), Aras 1 & Aras 2, diputar 180°.",
               "    Tiada angka ukuran. Label: katil, langsir, tandas, tangga, kaunter, produk, kerusi ref, kafe, sofa, kabinet.",
               "2. Proposal_Anjung_Dangau_Terapi.docx – draf proposal daripada rakaman mesyuarat 10.12.2026 (±2 j 22 m).",
               "    Ukuran bertulis: bilik/kubikel 8 ft × 10 ft (1:12:55); pelan dalam meter, kaki dalam kurungan (1:13:21).",
               "3. Bahan tapak terdahulu (04.12.2026): aliran jalan → parit → jambatan → tembok; lot 95 × 970 (TBC).",
               "4. PLAN tapak 1.png (Rev. 03) – pelan A-002.1 diletak serong (±29.4°) & lebih ke dalam lot; tiada skala.",
               "5. Arahan pemilik Rev. 02: anjung belakang berbumbung Aras 1 – mandian aura / pantri staf / mesin basuh & sidai."]:
        sh.text(x, y, t_, 3.1, fill=k)
        y += 5.2
    y += 6
    sh.text(x, y, "KAEDAH UKURAN & ANDAIAN", 4.0, fill=k, bold=True)
    y += 7
    for t_ in [f"• Modul kubikel 8' × 10' = 2.438 × 3.048 m (DIBERI). Zon lain diterbitkan dari nisbah lakaran, dibundar ke kaki penuh (T).",
               f"• Dinding luar {TE:.3f} m ({f_ft(TE)}), sekatan {TI:.3f} m ({f_ft(TI)}), pintu {DW:.3f} m ({f_ft(DW)}) – ANDAIAN TBC.",
               f"• Katil urut {BED[0]:.3f} × {BED[1]:.3f} m; kerusi refleksologi {REF[0]:.3f} × {REF[1]:.3f} m – saiz tipikal ANDAIAN TBC.",
               f"• Bangunan (T): {f_len(W, True)} × {f_len(H, True)}; GFA {f_area(summ['gfa'])} setingkat; "
               f"{f_area(2 * summ['gfa'])} dua aras.",
               f"• Katil: Aras 1 = {summ['beds1']}, Aras 2 = {summ['beds2']}. Kerusi refleksologi: {summ['chairs1']} + {summ['chairs2']}. Tandas: 2 + 2.",
               f"• Rev. 02: anjung belakang berbumbung {f_len(AJ_D, True)} (ANDAIAN) × {f_len(H, True)} = "
               f"{f_area(summ['anjung'])} – luar GFA, dilapor berasingan.",
               "• Aras lantai, tinggi aras, tiang/struktur, tingkap, bumbung & keperluan Bomba/PBT: TBC (tidak dilukis)."]:
        for j, ln in enumerate(wrap(t_, 3.1, 365)):
            sh.text(x + (3 if j else 0), y, ln, 3.1, fill=tb if "TBC" in t_ else k)
            y += 4.6
        y += 0.8
    # imej lakaran sumber (rujukan)
    img = os.path.join(ROOT, "ANJUNG_DANGAU_TERAPI", "06_PELAN_TEKNIKAL", "00_Sumber_Drive",
                       "Plan_Anjung_lakaran_diputar180.jpg")
    if os.path.exists(img) and mode == "warna":
        import base64
        from PIL import Image as _I
        import io
        im = _I.open(img).convert("L")
        im.thumbnail((1400, 1400))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80)
        b64 = base64.b64encode(buf.getvalue()).decode()
        sh.el.append(f'<image x="420" y="110" width="220" height="300.9" '
                     f'href="data:image/jpeg;base64,{b64}" preserveAspectRatio="xMidYMid meet"/>')
        sh.rect(420, 110, 220, 300.9, k, 0.3)
        sh.text(420, 106, "RUJUKAN: lakaran sumber (diputar 180°) – tiada skala", 2.8, fill=k, bold=True)
    elif mode == "hp":
        sh.rect(420, 110, 220, 300.9, k, 0.3)
        sh.text(530, 260, "Lakaran sumber – lihat versi warna", 3.0, "middle", k)
    return sh


# ============================================================ eksport
def export(sh, name, mode):
    sub = "" if mode == "warna" else "_HP"
    d_svg = os.path.join(OUT, "SVG" + sub)
    d_a1 = os.path.join(OUT, "PDF_A1" + sub)
    d_a3 = os.path.join(OUT, "PDF_A3" + sub)
    d_png = os.path.join(OUT, "PNG_A3_300dpi" + sub)
    for d in (d_svg, d_a1, d_a3, d_png):
        os.makedirs(d, exist_ok=True)
    svg_path = os.path.join(d_svg, name + ".svg")
    with open(svg_path, "w") as f:
        f.write(sh.svg())
    import cairosvg
    cairosvg.svg2pdf(url=svg_path, write_to=os.path.join(d_a1, name + ".pdf"), unsafe=True)
    cairosvg.svg2pdf(url=svg_path, write_to=os.path.join(d_a3, name + ".pdf"), scale=0.5, unsafe=True)
    # A3 @ 300 dpi = 4961 x 3508
    cairosvg.svg2png(url=svg_path, write_to=os.path.join(d_png, name + ".png"), output_width=4961,
                     output_height=3508, unsafe=True, background_color="white")
    return svg_path


def main():
    modes = ["warna", "hp"]
    if "--mode" in sys.argv:
        a = sys.argv[sys.argv.index("--mode") + 1]
        modes = ["warna", "hp"] if a == "both" else [a]
    rows, summ, (L1, L2) = schedule()
    n = len(SHEETS)
    for mode in modes:
        dxf = {}
        made = []

        def go(num, sh):
            fn = f"ADT_{num}_{REV_TAG}" + ("" if mode == "warna" else "_HP")
            export(sh, fn, mode)
            made.append(fn)
            print("  ", mode, num)

        idx = {s[0]: i + 1 for i, s in enumerate(SHEETS)}
        go("A-000", sheet_cover(rows, summ, mode, "A-000", idx["A-000"], n))
        dxf["A-001"] = []
        go("A-001", sheet_site(mode, "A-001", idx["A-001"], n, dxf["A-001"]))
        for kind in ("A-002", "A-003", "A-004"):
            for lv in (L1, L2):
                num = f"{kind}.{lv.n}"
                dxf[num] = []
                go(num, sheet_plan(kind, lv, mode, num, idx[num], n, dxf[num]))
        dxf["A-005"] = []
        go("A-005", sheet_circulation(L1, L2, mode, "A-005", idx["A-005"], n, dxf["A-005"]))
        go("A-006", sheet_area(rows, summ, L1, L2, mode, "A-006", idx["A-006"], n))
        dxf["A-007"] = []
        go("A-007", sheet_landscape(mode, "A-007", idx["A-007"], n, dxf["A-007"]))
        go("A-008", sheet_discrepancy(mode, "A-008", idx["A-008"], n))
        for i, f in enumerate(("H", "B", "KI", "KA")):
            num = f"A-009.{i + 1}"
            dxf[num] = []
            go(num, sheet_elev(f, mode, num, idx[num], n, dxf[num]))
        go("A-010", sheet_elev_summary(mode, "A-010", idx["A-010"], n))
        # gabung PDF
        sub = "" if mode == "warna" else "_HP"
        for size in ("A1", "A3"):
            d = os.path.join(OUT, f"PDF_{size}{sub}")
            files = [os.path.join(d, f + ".pdf") for f in made]
            outp = os.path.join(OUT, f"ADT_Set_Pelan_Teknikal_{REV_TAG}_{size}{'_HitamPutih' if sub else ''}.pdf")
            subprocess.run(["pdfunite", *files, outp], check=True)
        if mode == "warna":
            d = os.path.join(OUT, "DXF")
            os.makedirs(d, exist_ok=True)
            for num, ents in dxf.items():
                if ents:
                    write_dxf(os.path.join(d, f"ADT_{num}_{REV_TAG}.dxf"), ents, DXF_LAYERS)
    print("siap:", OUT)


if __name__ == "__main__":
    main()
