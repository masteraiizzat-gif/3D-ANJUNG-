"""Unsur tapak daripada Plan 2D Versi 1: Parking 1 & 2 (saiz kereta) dan Tempat Mandi (pondok berasingan).

Tafsiran (perlu disahkan):
- Petak parkir 2.5 x 5.0 m di sisi bangunan, 0.6 m dari dinding; kereta masuk lurus dari hadapan.
  Hujung belakang petak sejajar dengan belakang bilik urut, jadi petak menjangkau ±1.3 m ke hadapan bangunan.
- Tempat Mandi: pelantar simen berjubin 2.0 x 2.0 m di bawah bumbung pelana kecil yang berasingan, dengan tempayan
  besar, gayung, paip pili & pancuran. Dianjak ±0.9 m ke belakang berbanding lakaran supaya tidak bertembung
  dengan cucur atap Bilik Air 2.
- Kereta contoh hanya dirender dalam pelan atas (rujukan skala); disembunyikan dalam render perspektif.
"""
import math

import bpy
from mathutils import Vector

from adt_common import *  # noqa
from adt_materials import M
from adt_interior import lathe, cyl


def _mats():
    if "cat_kereta" not in M:
        M["cat_kereta"] = mat_simple("MAT_Cat_Kereta_Contoh_Kelabu", (0.42, 0.45, 0.48), 0.28, metallic=0.7,
                                     **{"Coat Weight": 0.8})
        M["kaca_kereta"] = mat_simple("MAT_Kaca_Kereta_Gelap", (0.03, 0.04, 0.05), 0.05, metallic=0.2)
        M["tayar"] = mat_simple("MAT_Tayar_Getah", (0.02, 0.02, 0.02), 0.8)
        M["garis_putih"] = mat_simple("MAT_Cat_Garis_Parkir_Putih", (0.85, 0.85, 0.82), 0.6)
        M["turapan"] = mat_simple("MAT_Turapan_Konkrit_Berus", (0.55, 0.53, 0.49), 0.85)


def parking_xy(n):
    s = -1 if n == 1 else 1
    xa = s * (XW + PK_GAP)
    xb = s * (XW + PK_GAP + PK_W)
    x0, x1 = sorted((xa, xb))
    return x0, x1, PK_Y1 - PK_L, PK_Y1


def parking(c):
    _mats()
    for n in (1, 2):
        x0, x1, y0, y1 = parking_xy(n)
        box(f"SM_Landskap_Parking_{n}_Turapan", x0, x1, y0, y1, 0.0, 0.03, M["turapan"], c)
        ln = MultiBox()
        for x in (x0 + 0.05, x1 - 0.05):
            ln.add(x - 0.05, x + 0.05, y0 + 0.2, y1 - 0.05, 0.03, 0.034)
        ln.add(x0 + 0.05, x1 - 0.05, y1 - 0.15, y1 - 0.05, 0.03, 0.034)
        ln.build(f"SM_Landskap_Parking_{n}_Garis", M["garis_putih"], c)
        box(f"SM_Landskap_Parking_{n}_Hentian_Roda", x0 + 0.55, x1 - 0.55, y1 - 0.95, y1 - 0.80, 0.03, 0.15, M["konkrit"], c)
        # jalan masuk lurus dari hadapan tapak (kerikil padat)
        box(f"SM_Landskap_Jalan_Masuk_{n}", x0 - 0.15, x1 + 0.15, y0 - 6.0, y0, 0.0, 0.02, M["kerikil"], c)
    car(c, 1)


def car(c, n):
    """Kereta contoh (saloon kompak ±4.5 x 1.75 x 1.45 m) untuk rujukan skala petak — masuk ke hadapan (nose-in)."""
    x0, x1, y0, y1 = parking_xy(n)
    cx = (x0 + x1) / 2
    yf = y1 - 1.05            # muncung hampir hentian roda
    yb = yf - 4.50
    L, Wd = 4.50, 1.76
    pfx = f"SM_Landskap_Kereta_Contoh_P{n}"
    body = [(yb, 0.32), (yb, 0.72), (yb + 0.25, 0.86), (yf - 0.85, 0.88), (yf - 0.15, 0.78), (yf, 0.62), (yf, 0.32),
            (yf - 0.55, 0.30), (yb + 0.55, 0.30)]
    ob = prism_yz(pfx + "_Badan", body, cx - Wd / 2, cx + Wd / 2, M["cat_kereta"], c)
    add_bevel(ob, 0.04, 3)
    cab = [(yb + 0.45, 0.86), (yb + 0.85, 1.40), (yf - 1.95, 1.44), (yf - 1.15, 0.88)]
    ob = prism_yz(pfx + "_Kabin", cab, cx - Wd / 2 + 0.10, cx + Wd / 2 - 0.10, M["kaca_kereta"], c)
    add_bevel(ob, 0.03, 2)
    roof = [(yb + 0.95, 1.40), (yf - 2.05, 1.44), (yf - 2.05, 1.46), (yb + 0.95, 1.42)]
    prism_yz(pfx + "_Bumbung_Kereta", roof, cx - Wd / 2 + 0.16, cx + Wd / 2 - 0.16, M["cat_kereta"], c)
    for wy in (yb + 0.85, yf - 0.95):
        for wx in (cx - Wd / 2 + 0.10, cx + Wd / 2 - 0.10):
            cyl(f"{pfx}_Tayar_{wy:.1f}_{wx:.1f}", (wx, wy, 0.31), 0.31, 0.20, M["tayar"], c, seg=20, axis="x")
    for wx in (cx - 0.55, cx + 0.55):
        box(f"{pfx}_Lampu_Hadapan_{wx:.1f}", wx - 0.18, wx + 0.18, yf - 0.02, yf + 0.005, 0.62, 0.70, M["seramik"], c)
    for ob in list(c.objects):
        if ob.name.startswith(pfx):
            ob.hide_render = True


def tempat_mandi(c_tm, c_roof_dusk_light=None):
    """Pondok Tempat Mandi berasingan: pelantar simen, 4 tiang, bumbung pelana genting, tempayan & paip."""
    _mats()
    h = TM_HALF
    x0, x1, y0, y1 = TMX - h, TMX + h, TMY - h, TMY + h
    pfx = "SM_Tempat_Mandi"
    box(pfx + "_Pelantar_Simen", x0, x1, y0, y1, 0.0, 0.135, M["konkrit"], c_tm)
    box(pfx + "_Pelantar_Jubin", x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, 0.135, 0.15, M["jubin_lantai"], c_tm)
    box(pfx + "_Perangkap_Lantai", x1 - 0.40, x1 - 0.25, y0 + 0.25, y0 + 0.40, 0.15, 0.154, M["krom"], c_tm)
    zt = 2.30
    pm = MultiBox()
    for px in (x0 + 0.12, x1 - 0.12):
        for py in (y0 + 0.12, y1 - 0.12):
            pm.add(px - 0.06, px + 0.06, py - 0.06, py + 0.06, 0.15, zt)
    for py in (y0 + 0.12, y1 - 0.12):
        pm.add(x0 + 0.06, x1 - 0.06, py - 0.05, py + 0.05, zt, zt + 0.14)
    for px in (x0 + 0.12, x1 - 0.12):
        pm.add(px - 0.05, px + 0.05, y0 + 0.06, y1 - 0.06, zt, zt + 0.14)
    ob = pm.build(pfx + "_Tiang_Alang", M["kayu_struktur"], c_tm)
    add_bevel(ob, 0.006)
    # bumbung pelana kecil (rabung arah hadapan-belakang, sama seperti bangunan utama), genting terracotta
    pitch = math.radians(30)
    cp, sp = math.cos(pitch), math.sin(pitch)
    hw, oh = h - 0.12, 0.35
    zr = zt + 0.14 + hw * math.tan(pitch) + 0.12
    ridge = Vector((TMX, 0, zr))
    yF, yB = y0 - 0.30, y1 + 0.30
    raf = MultiBox()
    for dirx in (-1, 1):
        L = (hw + oh) / cp
        xa = Vector((dirx * cp, 0, -sp))
        ya = Vector((0, dirx, 0))
        ly0, ly1 = (yF, yB) if dirx > 0 else (-yB, -yF)
        framed_slab(f"{pfx}_Bumbung_Genting_{'Kiri' if dirx < 0 else 'Kanan'}", ridge, xa, ya, L, ly0, ly1, 0.03,
                    M["genting"], c_tm)
        framed_slab(f"{pfx}_Bumbung_Anyaman_{'Kiri' if dirx < 0 else 'Kanan'}", ridge + xa.cross(ya).normalized() * -0.08,
                    xa, ya, L - 0.05, ly0 + 0.02, ly1 - 0.02, 0.012, M["anyaman"], c_tm)
        za = xa.cross(ya).normalized()
        for i in range(6):
            y = yF + 0.05 + i * (yB - yF - 0.10) / 5
            p0 = Vector((TMX, y, zr)) + za * -0.14
            raf.add_oriented(p0, p0 + xa * (L - 0.06), 0.05, 0.09)
    raf.build(pfx + "_Bumbung_Kasau", M["kayu_dalam"], c_tm)
    arc = [(TMX + 0.11 * math.cos(t), zr - 0.02 + 0.08 * math.sin(t)) for t in [i * math.pi / 8 for i in range(9)]]
    prism_xz(pfx + "_Bumbung_Perabung", arc, yF - 0.03, yB + 0.03, M["perabung"], c_tm)
    for yy, nm in ((yF + 0.02, "Hadapan"), (yB - 0.05, "Belakang")):
        prism_xz(f"{pfx}_Bumbung_Tebar_Layar_{nm}", [(TMX - hw, zt + 0.14), (TMX + hw, zt + 0.14), (TMX, zr - 0.10)],
                 yy, yy + 0.03, M["kayu_tegak"], c_tm)
    # tempayan besar + air + gayung
    jx, jy = TMX - 0.42, TMY + 0.38
    lathe(pfx + "_Tempayan_Besar", [(0.24, 0.0), (0.36, 0.18), (0.42, 0.42), (0.37, 0.68), (0.27, 0.82), (0.29, 0.86),
                                   (0.27, 0.88), (0.23, 0.86)], (jx, jy, 0.15), M["tempayan"], c_tm, seg=36)
    lathe(pfx + "_Tempayan_Air", [(0.0, 0.0), (0.25, 0.0)], (jx, jy, 0.15 + 0.80), M["air"], c_tm, seg=24)
    lathe(pfx + "_Gayung", [(0.0, 0.0), (0.06, 0.01), (0.085, 0.05), (0.09, 0.08), (0.08, 0.08)], (jx + 0.22, jy - 0.05, 1.04),
          M["kayu_perabot"], c_tm, seg=16)
    box(pfx + "_Gayung_Pemegang", jx + 0.29, jx + 0.47, jy - 0.065, jy - 0.035, 1.08, 1.11, M["kayu_perabot"], c_tm)
    # paip pili mengisi tempayan + pancuran pada tiang belakang
    px, py = TMX - 0.42, y1 - 0.12 + 0.07
    box(pfx + "_Paip_Tegak", px - 0.02, px + 0.02, py - 0.02, py + 0.02, 0.15, 1.30, M["krom"], c_tm)
    box(pfx + "_Paip_Muncung", px - 0.016, px + 0.016, jy - 0.05, py, 1.24, 1.28, M["krom"], c_tm)
    box(pfx + "_Paip_Pili", px - 0.05, px + 0.05, py - 0.06, py - 0.02, 1.14, 1.18, M["krom"], c_tm)
    sx_ = x1 - 0.12 - 0.07
    box(pfx + "_Pancuran_Paip", sx_ - 0.018, sx_ + 0.018, y1 - 0.14, y1 - 0.10, 0.15, 2.05, M["krom"], c_tm)
    box(pfx + "_Pancuran_Lengan", sx_ - 0.016, sx_ + 0.016, y1 - 0.45, y1 - 0.10, 2.02, 2.05, M["krom"], c_tm)
    cyl(pfx + "_Pancuran_Kepala", (sx_, y1 - 0.45, 2.00), 0.09, 0.015, M["krom"], c_tm, seg=24)
    box(pfx + "_Pancuran_Pili", sx_ - 0.05, sx_ + 0.05, y1 - 0.18, y1 - 0.14, 1.05, 1.09, M["krom"], c_tm)
    # bangku kecil & penyangkut tuala
    bk = MultiBox()
    bk.add(TMX + 0.20, TMX + 0.60, TMY - 0.55, TMY - 0.25, 0.42, 0.46)
    for bx in (TMX + 0.22, TMX + 0.55):
        for by in (TMY - 0.53, TMY - 0.30):
            bk.add(bx, bx + 0.03, by, by + 0.03, 0.15, 0.42)
    bk.build(pfx + "_Bangku_Kecil", M["kayu_perabot"], c_tm)
    box(pfx + "_Penyangkut_Tuala", x0 + 0.07, x0 + 0.09, y1 - 0.65, y1 - 0.25, 1.55, 1.58, M["gangsa"], c_tm)
    box(pfx + "_Tuala", x0 + 0.06, x0 + 0.11, y1 - 0.62, y1 - 0.28, 1.05, 1.57, M["kain_tuala"], c_tm)
    # skrin buluh privasi pada sisi belakang & sisi luar (kanan); hadapan & kiri terbuka ke laluan
    sk = MultiBox()
    for i in range(int((x1 - x0) / 0.065)):
        x = x0 + 0.04 + i * 0.065
        sk.add(x - 0.028, x + 0.028, y1 + 0.02, y1 + 0.08, 0.0, 1.85 + 0.04 * math.sin(i * 1.7))
    for i in range(int((y1 - y0) / 0.065)):
        y = y0 + 0.04 + i * 0.065
        sk.add(x1 + 0.02, x1 + 0.08, y - 0.028, y + 0.028, 0.0, 1.85 + 0.04 * math.sin(i * 1.3))
    for z in (0.35, 1.40):
        sk.add(x0, x1 + 0.08, y1 + 0.08, y1 + 0.11, z, z + 0.05)
        sk.add(x1 + 0.08, x1 + 0.11, y0, y1 + 0.08, z, z + 0.05)
    sk.build(pfx + "_Skrin_Buluh_Privasi", M["buluh"], c_tm)
    # lampu dinding kecil pada tiang hadapan kiri
    lathe(pfx + "_Lampu_Rotan", [(0.05, -0.08), (0.07, 0.0), (0.05, 0.08)], (x0 + 0.12, y0 + 0.21, 1.95), M["rotan"], c_tm,
          seg=16)
    lathe(pfx + "_Lampu_Mentol", [(0.0, -0.025), (0.025, 0.0), (0.0, 0.025)], (x0 + 0.12, y0 + 0.21, 1.95), M["lampu"], c_tm,
          seg=10)
