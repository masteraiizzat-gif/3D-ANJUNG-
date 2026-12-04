"""Perabot & kelengkapan dalaman: lobi, bilik urut (x2), bilik air (x2)."""
import math

import bpy
from mathutils import Vector

from adt_common import *  # noqa
from adt_materials import M

ZT = ZW - 0.14


# ------------------------------------------------------------------ pembantu bentuk
def lathe(name, profile, center, mat, c, seg=24, axis="z", smooth=True):
    """Bentuk putaran dari profil [(r, h)] (h sepanjang paksi)."""
    v, f = [], []
    for (r, h) in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            x, y = r * math.cos(a), r * math.sin(a)
            if axis == "z":
                v.append((x, y, h))
            elif axis == "x":
                v.append((h, x, y))
            else:
                v.append((x, h, y))
    n = len(profile)
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            f.append((a, b, b + seg, a + seg))
    if profile[0][0] > 1e-4:
        f.append(tuple(range(seg))[::-1])
    if profile[-1][0] > 1e-4:
        f.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh_obj(name, v, f, mat, c, loc=center, smooth=smooth)


def cyl(name, center, r, h, mat, c, seg=20, axis="z"):
    return lathe(name, [(r, -h / 2), (r, h / 2)], center, mat, c, seg=seg, axis=axis, smooth=True)


def curtain(name, p0, p1, ztop, zbot, mat, c, folds=10, amp=0.03, gather=None, nx=60, nz=24):
    """Langsir berlipat. gather=(z_ikat, sisi 0|1, lebar_baki) -> diikat ke satu sisi."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    t = d.normalized()
    nrm = Vector((-t.y, t.x, 0))
    v, f = [], []
    for j in range(nz + 1):
        z = ztop - (ztop - zbot) * j / nz
        g = 1.0
        if gather:
            zt, side, rest = gather
            k = max(0.0, 1.0 - abs(z - zt) / (ztop - zbot) * 2.2)
            g = 1.0 - (1.0 - rest / L) * (0.35 + 0.65 * k) if z < ztop - 0.05 else 1.0
        for i in range(nx + 1):
            u = i / nx
            uu = u * g if (not gather or gather[1] == 0) else 1 - (1 - u) * g
            a = amp * (1.0 if g > 0.99 else 1.0 + 1.5 * (1 - g))
            off = a * math.sin(u * folds * 2 * math.pi)
            p = p0 + t * (uu * L) + nrm * off
            v.append((p.x, p.y, z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_obj(name, v, f, mat, c, smooth=True)


def rolled_towel(name, x, y, z, length, r, mat, c, axis="x"):
    return cyl(name, (x, y, z), r, length, mat, c, seg=16, axis=axis)


def pendant(name, x, y, zc, c, r=0.20, h=0.28):
    """Lampu loket rotan (anyaman) dengan mentol emisi."""
    prof = [(0.02, h / 2 + 0.01), (r * 0.55, h / 2), (r, h * 0.1), (r * 0.92, -h / 2)]
    sh = lathe(name + "_Rotan", prof, (x, y, zc), M["rotan"], c, seg=28)
    lathe(name + "_Mentol", [(0.0, -0.05), (0.045, -0.02), (0.045, 0.02), (0.0, 0.05)], (x, y, zc - h * 0.05),
          M["lampu"], c, seg=12)
    box(name + "_Kord", x - 0.004, x + 0.004, y - 0.004, y + 0.004, zc + h / 2, zc + h / 2 + 0.6, M["hitam"], c)
    return sh


def sconce(name, x, y, z, nrm, c):
    """Lampu dinding kecil (anyaman) — nrm = arah keluar dari dinding (unit pada X/Y)."""
    px, py = x + nrm[0] * 0.09, y + nrm[1] * 0.09
    lathe(name + "_Rotan", [(0.06, -0.09), (0.085, 0.0), (0.06, 0.09)], (px, py, z), M["rotan"], c, seg=20)
    lathe(name + "_Mentol", [(0.0, -0.03), (0.03, 0.0), (0.0, 0.03)], (px, py, z), M["lampu"], c, seg=10)
    box(name + "_Lengan", min(x, px), max(x, px) + 0.01, min(y, py), max(y, py) + 0.01, z - 0.01, z + 0.01, M["gangsa"], c)


def plant_pot(name, x, y, z, c, r=0.22, h=0.45, leaves=14, leaf_len=0.65, mat_leaf=None, seed=1):
    import random
    rnd = random.Random(seed)
    lathe(name + "_Pasu", [(r * 0.6, 0), (r, h * 0.55), (r * 0.9, h), (r * 0.8, h * 0.96)], (x, y, z), M["pasu"], c, seg=24)
    lathe(name + "_Tanah", [(r * 0.8, 0), (0.0, 0.0)], (x, y, z + h * 0.94), M["tanah"], c, seg=16)
    mb_v, mb_f = [], []
    for k in range(leaves):
        a = 2 * math.pi * k / leaves + rnd.random() * 0.3
        el = math.radians(35 + rnd.random() * 35)
        ll = leaf_len * (0.7 + 0.5 * rnd.random())
        wd = 0.06 + 0.04 * rnd.random()
        base = len(mb_v)
        ns = 6
        for i in range(ns + 1):
            t = i / ns
            dist = ll * t
            droop = (t ** 2) * ll * 0.45
            cx = x + math.cos(a) * dist * math.cos(el)
            cy = y + math.sin(a) * dist * math.cos(el)
            cz = z + h + dist * math.sin(el) - droop
            w = wd * math.sin(math.pi * min(1, t * 1.05)) + 0.004
            px, py = -math.sin(a) * w, math.cos(a) * w
            mb_v += [(cx - px, cy - py, cz), (cx + px, cy + py, cz)]
        for i in range(ns):
            q = base + 2 * i
            mb_f.append((q, q + 1, q + 3, q + 2))
    mesh_obj(name + "_Daun", mb_v, mb_f, mat_leaf or M["daun"], c, smooth=True)


# ------------------------------------------------------------------ LOBI
def lobby(c):
    # bangku menunggu (dinding kiri)
    bn = MultiBox()
    x0, x1, y0, y1 = -XL + 0.06, -XL + 0.50, 1.15, 2.45
    for (xa, ya) in ((x0 + 0.03, y0 + 0.03), (x1 - 0.06, y0 + 0.03), (x0 + 0.03, y1 - 0.06), (x1 - 0.06, y1 - 0.06)):
        bn.add(xa, xa + 0.05, ya, ya + 0.05, ZF, ZF + 0.40)
    bn.add(x0, x1, y0, y1, ZF + 0.40, ZF + 0.45)
    bn.add(x0, x0 + 0.04, y0, y1, ZF + 0.45, ZF + 0.85)
    bn.add(x0 + 0.04, x1 - 0.06, y0 + 0.04, y1 - 0.04, ZF + 0.08, ZF + 0.10)
    ob = bn.build("SM_Perabot_Lobi_Bangku_Menunggu", M["kayu_perabot"], c)
    add_bevel(ob, 0.005)
    box("SM_Perabot_Lobi_Bangku_Kusyen", x0 + 0.05, x1, y0 + 0.02, y1 - 0.02, ZF + 0.45, ZF + 0.52, M["kain_kusyen"], c)
    add_bevel(bpy.data.objects["SM_Perabot_Lobi_Bangku_Kusyen"], 0.025, 3)
    for i, yy in enumerate((1.45, 1.95)):
        box(f"SM_Perabot_Lobi_Bantal_{i + 1}", x0 + 0.05, x0 + 0.17, yy - 0.18, yy + 0.18, ZF + 0.52, ZF + 0.82,
            M["kain_kusyen2"] if i == 0 else M["kain_krim"], c)
        add_bevel(bpy.data.objects[f"SM_Perabot_Lobi_Bantal_{i + 1}"], 0.045, 4)
    # kaunter sambut ringkas (dinding kanan) dengan panel anyaman
    kx0, kx1, ky0, ky1 = XL - 0.52, XL - 0.06, 1.10, 2.20
    box("SM_Perabot_Lobi_Kaunter_Badan", kx0 + 0.03, kx1, ky0 + 0.03, ky1 - 0.03, ZF, ZF + 0.92, M["kayu_perabot"], c)
    box("SM_Perabot_Lobi_Kaunter_Panel_Anyaman", kx0 + 0.02, kx0 + 0.03, ky0 + 0.10, ky1 - 0.10, ZF + 0.12, ZF + 0.82,
        M["anyaman"], c)
    ob = box("SM_Perabot_Lobi_Kaunter_Atas", kx0 - 0.03, kx1, ky0, ky1, ZF + 0.92, ZF + 0.97, M["kayu_struktur"], c)
    add_bevel(ob, 0.008)
    plant_pot("SM_Perabot_Lobi_Kaunter_Pasu_Kecil", kx0 + 0.20, ky0 + 0.22, ZF + 0.97, c, r=0.07, h=0.13, leaves=9,
              leaf_len=0.22, seed=21)
    box("SM_Perabot_Lobi_Kaunter_Buku_Tempahan", kx0 + 0.10, kx0 + 0.30, ky1 - 0.46, ky1 - 0.24, ZF + 0.97, ZF + 0.985,
        M["kayu_tanda"], c)
    box("SM_Perabot_Lobi_Kaunter_Loceng", kx0 + 0.10, kx0 + 0.16, ky1 - 0.15, ky1 - 0.09, ZF + 0.97, ZF + 1.02, M["gangsa"], c)
    # rak kasut (jalur kiri tangga)
    rk = MultiBox()
    ra0, ra1, rb0, rb1 = -XL + 0.08, -XL + 0.40, 0.17, 0.77
    for z in (ZF + 0.04, ZF + 0.20, ZF + 0.36):
        rk.add(ra0, ra1, rb0, rb1, z, z + 0.022)
    for yy in (rb0, rb1 - 0.03):
        rk.add(ra0, ra1, yy, yy + 0.03, ZF, ZF + 0.42)
    ob = rk.build("SM_Perabot_Lobi_Rak_Kasut", M["kayu_perabot"], c)
    add_bevel(ob, 0.004)
    for i in range(4):
        yy = rb0 + 0.06 + i * 0.15
        for k, zz in enumerate((ZF + 0.062, ZF + 0.222)):
            box(f"SM_Perabot_Lobi_Selipar_{i}_{k}", ra0 + 0.04, ra0 + 0.28, yy, yy + 0.10, zz, zz + 0.02,
                M["kain_kusyen2"] if (i + k) % 2 else M["kain_tuala"], c)
    # tikar mengkuang di kepala tangga
    box("SM_Perabot_Lobi_Tikar_Mengkuang", -0.55, 0.55, 3 * TREAD + 0.08, 3 * TREAD + 0.68, ZF, ZF + 0.006, M["anyaman"], c)
    # pasu batu & tanaman (jalur kanan tangga)
    plant_pot("SM_Perabot_Lobi_Pasu_Tanaman", XL - 0.30, 0.42, ZF, c, r=0.20, h=0.42, leaves=16, leaf_len=0.55, seed=4)
    # lampu loket rotan x2 + lampu dinding
    zc = 2.55
    pendant("SM_Lampu_Lobi_Loket_1", 0.0, 1.55, zc, c)
    pendant("SM_Lampu_Lobi_Loket_2", 0.0, 2.75, zc, c)
    sconce("SM_Lampu_Lobi_Dinding_Kiri", -XL + 0.05, 2.55, ZF + 1.75, (1, 0), c)
    sconce("SM_Lampu_Lobi_Dinding_Kanan", XL - 0.05, 2.55, ZF + 1.75, (-1, 0), c)
    # langsir krim diikat pada tiang hadapan (rujukan pavilion taman)
    for s in (-1, 1):
        xa, xb = s * (XL - 0.07), s * (XL - 0.52)
        curtain(f"SM_Langsir_Lobi_Hadapan_{'Kiri' if s < 0 else 'Kanan'}", (xa, 0.09, 0), (xb, 0.09, 0), 2.58, ZF + 0.02,
                M["kain_krim"], c, folds=7, amp=0.025, gather=(ZF + 1.05, 0, 0.14))
    box("SM_Langsir_Lobi_Rel", -XL + 0.05, XL - 0.05, 0.075, 0.105, 2.58, 2.61, M["gangsa"], c)


# ------------------------------------------------------------------ BILIK URUT
def massage_room(n, s, c):
    def X(a):           # a = jarak dari dinding dalam (lobi) ke arah luar
        return s * (XL + TW / 2 + a)
    xo_in = s * (XW - TW / 2)
    pfx = f"SM_Perabot_BU{n}"
    # katil urut (satu katil sebilik) — 0.75 x 1.90 m, tinggi 0.68 m
    bx0, bx1 = sorted((X(1.13), X(1.88)))
    by0, by1 = 0.70, 2.60
    kb = MultiBox()
    for xa in (bx0 + 0.04, bx1 - 0.09):
        for ya in (by0 + 0.06, by1 - 0.11):
            kb.add(xa, xa + 0.05, ya, ya + 0.05, ZF, ZF + 0.56)
    kb.add(bx0 + 0.03, bx1 - 0.03, by0 + 0.05, by1 - 0.05, ZF + 0.50, ZF + 0.58)
    kb.add(bx0 + 0.06, bx1 - 0.06, by0 + 0.10, by1 - 0.10, ZF + 0.14, ZF + 0.16)
    ob = kb.build(pfx + "_Katil_Urut_Rangka", M["kayu_perabot"], c)
    add_bevel(ob, 0.006)
    box(pfx + "_Katil_Urut_Tilam", bx0, bx1, by0, by1, ZF + 0.58, ZF + 0.66, M["kain_cadar"], c)
    add_bevel(bpy.data.objects[pfx + "_Katil_Urut_Tilam"], 0.025, 3)
    box(pfx + "_Katil_Urut_Cadar_Jatuh", bx0 - 0.01, bx1 + 0.01, by0 + 0.15, by1 - 0.02, ZF + 0.40, ZF + 0.62, M["kain_cadar"], c)
    box(pfx + "_Katil_Urut_Selimut_Jalur", bx0 - 0.015, bx1 + 0.015, by1 - 0.75, by1 - 0.20, ZF + 0.60, ZF + 0.685, M["kain_jalur"], c)
    add_bevel(bpy.data.objects[pfx + "_Katil_Urut_Selimut_Jalur"], 0.02, 2)
    xm = (bx0 + bx1) / 2
    box(pfx + "_Katil_Urut_Bantal_Muka", xm - 0.18, xm + 0.18, by0 + 0.05, by0 + 0.30, ZF + 0.66, ZF + 0.74, M["kain_tuala"], c)
    add_bevel(bpy.data.objects[pfx + "_Katil_Urut_Bantal_Muka"], 0.03, 3)
    rolled_towel(pfx + "_Katil_Urut_Tuala_Gulung", xm, by1 - 0.45, ZF + 0.73, 0.40, 0.055, M["kain_tuala"], c)
    box(pfx + "_Katil_Bunga_Kemboja", xm - 0.04, xm + 0.04, by1 - 0.58, by1 - 0.50, ZF + 0.725, ZF + 0.745, M["kunyit"], c)
    # troli minyak 2 tingkat (kepala katil, sisi dalam)
    tx0, tx1 = sorted((X(0.45), X(0.90)))
    ty0, ty1 = 0.20, 0.55
    tr = MultiBox()
    for xa in (tx0, tx1 - 0.03):
        for ya in (ty0, ty1 - 0.03):
            tr.add(xa, xa + 0.03, ya, ya + 0.03, ZF + 0.03, ZF + 0.82)
    for z in (ZF + 0.30, ZF + 0.80):
        tr.add(tx0, tx1, ty0, ty1, z, z + 0.025)
    ob = tr.build(pfx + "_Troli_Minyak", M["kayu_perabot"], c)
    for i, (dx, dy) in enumerate(((0.08, 0.10), (0.18, 0.12), (0.28, 0.09))):
        cyl(f"{pfx}_Troli_Botol_Minyak_{i + 1}", (tx0 + dx, ty0 + dy, ZF + 0.825 + 0.08), 0.03, 0.16, M["botol"], c)
    lathe(pfx + "_Troli_Mangkuk_Batu", [(0.02, 0), (0.08, 0.03), (0.09, 0.06), (0.075, 0.055), (0.0, 0.02)],
          (tx0 + 0.30, ty1 - 0.12, ZF + 0.825), M["pasu"], c, seg=20)
    rolled_towel(pfx + "_Troli_Tuala_1", (tx0 + tx1) / 2, ty0 + 0.12, ZF + 0.38, 0.36, 0.05, M["kain_tuala"], c)
    rolled_towel(pfx + "_Troli_Tuala_2", (tx0 + tx1) / 2, ty0 + 0.24, ZF + 0.38, 0.36, 0.05, M["kain_cadar"], c)
    for wx in (tx0 + 0.015, tx1 - 0.015):
        for wy in (ty0 + 0.015, ty1 - 0.015):
            cyl(f"{pfx}_Troli_Roda_{wx:.2f}_{wy:.2f}", (wx, wy, ZF + 0.025), 0.025, 0.02, M["hitam"], c, axis="x")
    # rak tuala terbuka (dinding luar)
    rx0, rx1 = sorted((xo_in, xo_in - s * 0.36))
    ry0, ry1 = 1.10, 2.00
    rk = MultiBox()
    for z in (ZF + 0.10, ZF + 0.50, ZF + 0.90, ZF + 1.30):
        rk.add(rx0, rx1, ry0, ry1, z, z + 0.025)
    for yy in (ry0, ry1 - 0.03):
        rk.add(rx0, rx1, yy, yy + 0.03, ZF, ZF + 1.45)
    rk.build(pfx + "_Rak_Tuala", M["kayu_perabot"], c)
    for j, z in enumerate((ZF + 0.18, ZF + 0.58, ZF + 0.98)):
        for i in range(5):
            yy = ry0 + 0.11 + i * 0.17
            rolled_towel(f"{pfx}_Rak_Tuala_Gulung_{j}_{i}", (rx0 + rx1) / 2, yy, z, 0.30, 0.06,
                         M["kain_tuala"] if (i + j) % 2 else M["kain_cadar"], c)
    plant_pot(pfx + "_Rak_Tuala_Pasu_Kecil", (rx0 + rx1) / 2, (ry0 + ry1) / 2, ZF + 1.325, c, r=0.09, h=0.16,
              leaves=9, leaf_len=0.25, seed=7 + n)
    # penyangkut barang pelanggan + bangku kecil + bakul (dinding belakang, zon masuk)
    hy = Y1 - TB / 2 - 0.02
    hx0, hx1 = sorted((X(0.95), X(1.85)))
    box(pfx + "_Penyangkut_Papan", hx0, hx1, hy - 0.02, hy, ZF + 1.55, ZF + 1.65, M["kayu_perabot"], c)
    for k in range(4):
        xx = hx0 + 0.15 + k * 0.2
        box(f"{pfx}_Penyangkut_Cangkuk_{k + 1}", xx - 0.01, xx + 0.01, hy - 0.09, hy - 0.02, ZF + 1.57, ZF + 1.59, M["gangsa"], c)
    box(pfx + "_Penyangkut_Jubah", hx0 + 0.10, hx0 + 0.40, hy - 0.10, hy - 0.04, ZF + 0.90, ZF + 1.58, M["kain_tuala"], c)
    add_bevel(bpy.data.objects[pfx + "_Penyangkut_Jubah"], 0.02, 2)
    bk = MultiBox()
    sxa, sxb = sorted((X(1.30), X(1.70)))
    bk.add(sxa, sxb, hy - 0.36, hy - 0.04, ZF + 0.42, ZF + 0.46)
    for xa in (sxa + 0.02, sxb - 0.05):
        for ya in (hy - 0.34, hy - 0.09):
            bk.add(xa, xa + 0.03, ya, ya + 0.03, ZF, ZF + 0.42)
    bk.build(pfx + "_Bangku_Kecil", M["kayu_perabot"], c)
    lathe(pfx + "_Bakul_Rotan_Barang", [(0.16, 0), (0.19, 0.22), (0.20, 0.25)], ((sxa + sxb) / 2, hy - 0.20, ZF + 0.46),
          M["rotan"], c, seg=24)
    # lapisan privasi: langsir pada landasan siling + skrin lipat anyaman buluh (memisahkan zon masuk)
    cy = 2.82
    curtain(f"SM_Langsir_BU{n}_Privasi", (X(0.80), cy, 0), (X(2.33), cy, 0), ZF + 2.26, ZF + 0.04, M["kain_krim"], c,
            folds=14, amp=0.035, nx=90)
    ra, rb = sorted((X(0.0), X(2.40)))
    box(f"SM_Langsir_BU{n}_Landasan", ra, rb, cy - 0.015, cy + 0.015, ZF + 2.26, ZF + 2.29, M["gangsa"], c)
    # skrin lipat 3 panel (zigzag) di hujung langsir, berdekatan pintu bilik air
    sc_v, sc_f = [], []
    pts = [(X(0.05), cy - 0.02), (X(0.29), cy - 0.16), (X(0.53), cy - 0.02), (X(0.77), cy - 0.16)]
    fr = MultiBox()
    for i in range(3):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        base = len(sc_v)
        for (xx, yy) in ((xa, ya), (xb, yb)):
            pass
        sc_v += [(xa, ya, ZF + 0.08), (xb, yb, ZF + 0.08), (xb, yb, ZF + 1.78), (xa, ya, ZF + 1.78)]
        sc_f.append((base, base + 1, base + 2, base + 3))
        for (xx, yy) in ((xa, ya), (xb, yb)):
            fr.add(xx - 0.02, xx + 0.02, yy - 0.02, yy + 0.02, ZF, ZF + 1.82)
        fr.add_oriented((xa, ya, ZF + 1.80), (xb, yb, ZF + 1.80), 0.03, 0.04)
        fr.add_oriented((xa, ya, ZF + 0.06), (xb, yb, ZF + 0.06), 0.03, 0.04)
    cen = Vector((sum(p[0] for p in sc_v) / len(sc_v), sum(p[1] for p in sc_v) / len(sc_v), ZF + 0.93))
    mesh_obj(f"SM_Skrin_Privasi_BU{n}_Anyaman", [Vector(p) - cen for p in sc_v], sc_f, M["anyaman"], c, loc=cen)
    fr.build(f"SM_Skrin_Privasi_BU{n}_Bingkai", M["kayu_perabot"], c)
    # langsir dalam pada tingkap hadapan (lapisan privasi kedua di fasad)
    wa, wb = sorted((s * (XW - 0.817), s * (XW - 2.252)))
    curtain(f"SM_Langsir_BU{n}_Tingkap_Hadapan", (wa - 0.05, 0.13, 0), (wb + 0.05, 0.13, 0), ZF + 1.98, ZF + 0.62,
            M["kain_krim"], c, folds=9, amp=0.02)
    box(f"SM_Langsir_BU{n}_Tingkap_Rel", wa - 0.08, wb + 0.08, 0.11, 0.15, ZF + 1.98, ZF + 2.00, M["gangsa"], c)
    # lampu: loket rotan tinggi + 2 lampu dinding + kipas siling (rujukan foto 1)
    xc = s * XC
    pendant(f"SM_Lampu_BU{n}_Loket", xc, 1.30, ZW + 0.35, c, r=0.24, h=0.32)
    sconce(f"SM_Lampu_BU{n}_Dinding_1", xo_in, 0.69, ZF + 1.70, (-s, 0), c)
    sconce(f"SM_Lampu_BU{n}_Dinding_2", xo_in, 2.30, ZF + 1.70, (-s, 0), c)
    fan_y = 2.10
    zfan = ZW + 0.55
    box(f"SM_Kipas_BU{n}_Batang", xc - 0.012, xc + 0.012, fan_y - 0.012, fan_y + 0.012, zfan, roof_top_z(0) - 0.40, M["hitam"], c)
    cyl(f"SM_Kipas_BU{n}_Motor", (xc, fan_y, zfan), 0.09, 0.10, M["gangsa"], c)
    kb = MultiBox()
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        kb.add_oriented((xc + 0.08 * math.cos(a), fan_y + 0.08 * math.sin(a), zfan - 0.04),
                        (xc + 0.62 * math.cos(a), fan_y + 0.62 * math.sin(a), zfan - 0.05), 0.12, 0.008)
    kb.build(f"SM_Kipas_BU{n}_Bilah", M["kayu_perabot"], c)
    # tanaman kecil di bucu hadapan luar
    plant_pot(f"{pfx}_Pasu_Bucu", s * (XW - 0.35), 0.35, ZF, c, r=0.16, h=0.35, leaves=12, leaf_len=0.45,
              mat_leaf=M["daun_pandan"], seed=11 + n)


# ------------------------------------------------------------------ BILIK AIR
def bathroom(n, s, c):
    pfx = f"SM_Kelengkapan_BA{n}"
    iy0, iy1 = Y1 + TB / 2, Y2 - TB / 2
    xo_i, xi_i = s * (XW - TB / 2), s * (XN + TB / 2)
    # tandas (WC) menghadap hadapan di dinding belakang
    wx = s * 2.75
    lathe(pfx + "_Tandas_Pedestal", [(0.12, 0), (0.11, 0.25), (0.17, 0.40), (0.0, 0.40)], (wx, iy1 - 0.42, ZBA), M["seramik"], c, seg=24)
    lathe(pfx + "_Tandas_Tempat_Duduk", [(0.10, 0), (0.19, 0.0), (0.19, 0.025), (0.10, 0.025)], (wx, iy1 - 0.40, ZBA + 0.40), M["seramik"], c, seg=28)
    box(pfx + "_Tandas_Tangki", wx - 0.19, wx + 0.19, iy1 - 0.20, iy1 - 0.02, ZBA + 0.38, ZBA + 0.80, M["seramik"], c)
    add_bevel(bpy.data.objects[pfx + "_Tandas_Tangki"], 0.02, 2)
    box(pfx + "_Tandas_Paip_Pancut", wx + s * 0.28, wx + s * 0.31, iy1 - 0.06, iy1 - 0.02, ZBA + 0.55, ZBA + 0.70, M["krom"], c)
    # besen di atas almari kayu + cermin berbingkai rotan
    vx0, vx1 = sorted((s * 3.35, s * 3.95))
    box(pfx + "_Almari_Besen", vx0, vx1, iy1 - 0.46, iy1 - 0.02, ZBA + 0.25, ZBA + 0.80, M["kayu_perabot"], c)
    ob = box(pfx + "_Almari_Besen_Atas", vx0 - 0.02, vx1 + 0.02, iy1 - 0.48, iy1 - 0.02, ZBA + 0.80, ZBA + 0.84, M["kayu_struktur"], c)
    add_bevel(ob, 0.006)
    vm = (vx0 + vx1) / 2
    lathe(pfx + "_Besen_Seramik", [(0.10, 0), (0.18, 0.05), (0.20, 0.14), (0.185, 0.14), (0.16, 0.06), (0.0, 0.03)],
          (vm, iy1 - 0.26, ZBA + 0.84), M["seramik"], c, seg=32)
    box(pfx + "_Besen_Pili", vm - 0.015, vm + 0.015, iy1 - 0.08, iy1 - 0.05, ZBA + 0.84, ZBA + 1.12, M["krom"], c)
    box(pfx + "_Besen_Pili_Muncung", vm - 0.012, vm + 0.012, iy1 - 0.16, iy1 - 0.05, ZBA + 1.09, ZBA + 1.12, M["krom"], c)
    lathe(pfx + "_Cermin_Bingkai_Rotan", [(0.24, -0.015), (0.30, -0.015), (0.30, 0.015), (0.24, 0.015)], (vm, iy1 - 0.03, ZBA + 1.55),
          M["rotan"], c, seg=36, axis="y")
    lathe(pfx + "_Cermin", [(0.0, -0.004), (0.245, -0.004), (0.245, 0.004), (0.0, 0.004)], (vm, iy1 - 0.03, ZBA + 1.55),
          M["krom"], c, seg=36, axis="y")
    # ruang mandi: skrin kaca, pancuran hujan, pengadun, papan kayu berjalur, perangkap lantai
    gx = s * 2.20
    box(pfx + "_Mandi_Skrin_Kaca", gx - 0.005, gx + 0.005, iy0 + 0.05, iy0 + 1.05, ZBA + 0.02, ZBA + 2.00, M["kaca"], c)
    box(pfx + "_Mandi_Skrin_Profil", gx - 0.012, gx + 0.012, iy0 + 0.04, iy0 + 0.07, ZBA, ZBA + 2.02, M["krom"], c)
    shx = xi_i + s * (-0.0)
    hx = s * 1.45
    cyl(pfx + "_Mandi_Kepala_Pancuran", (hx, iy0 + 0.95, ZBA + 2.15), 0.12, 0.015, M["krom"], c, seg=28)
    box(pfx + "_Mandi_Lengan_Pancuran", *sorted((hx, xi_i + s * 0.02)), iy0 + 0.94, iy0 + 0.96, ZBA + 2.16, ZBA + 2.18, M["krom"], c)
    box(pfx + "_Mandi_Pengadun", *sorted((xi_i + s * 0.02, xi_i + s * 0.07)), iy0 + 0.90, iy0 + 1.00, ZBA + 1.05, ZBA + 1.15, M["krom"], c)
    dk = MultiBox()
    dx0, dx1 = sorted((s * 0.86, s * 2.12))
    for k in range(9):
        yy = iy0 + 0.35 + k * 0.10
        dk.add(dx0, dx1, yy, yy + 0.07, ZBA + 0.005, ZBA + 0.03)
    dk.build(pfx + "_Mandi_Papan_Kayu_Berjalur", M["kayu_perabot"], c)
    box(pfx + "_Mandi_Perangkap_Lantai", s * 1.50 - 0.06, s * 1.50 + 0.06, iy0 + 0.18, iy0 + 0.30, ZBA, ZBA + 0.004, M["krom"], c)
    box(pfx + "_Mandi_Rel_Tuala", *sorted((s * 2.30, s * 2.90)), iy1 - 0.08, iy1 - 0.05, ZBA + 1.40, ZBA + 1.42, M["krom"], c)
    box(pfx + "_Mandi_Tuala_Tergantung", *sorted((s * 2.35, s * 2.75)), iy1 - 0.10, iy1 - 0.07, ZBA + 0.95, ZBA + 1.41, M["kain_tuala"], c)
    # pengudaraan: kipas ekzos siling + lampu siling
    cyl(pfx + "_Kipas_Ekzos_Gril", (s * 2.75, Y1 + 0.95, ZT - 0.03), 0.13, 0.02, M["plaster"], c, seg=24)
    cyl(pfx + "_Lampu_Siling", (s * 3.30, Y1 + 0.70, ZT - 0.03), 0.08, 0.015, M["lampu"], c, seg=20)
    # bilik air atas tapak simen: 3 anak tangga simen dari bilik air NAIK ke ambang pintu bilik urut
    ux0, ux1 = sorted((s * 4.05, s * 3.30))
    box(pfx + "_Ambang_Pintu", ux0, ux1, Y1 - TB / 2, Y1 + TB / 2, ZBA, ZF, M["kayu_struktur"], c)
    rz = (ZF - ZBA) / 3
    for i in range(2):
        ya = Y1 + TB / 2 + i * 0.28
        zt = ZF - rz * (i + 1)
        box(f"{pfx}_Tangga_Simen_{i + 1}", ux0, ux1, ya, ya + 0.28, ZBA, zt - 0.012, M["konkrit"], c)
        box(f"{pfx}_Tangga_Simen_{i + 1}_Jubin", ux0, ux1, ya, ya + 0.28, zt - 0.012, zt, M["jubin_lantai"], c)
        box(f"{pfx}_Tangga_Simen_{i + 1}_Bucu_Anti_Gelincir", ux0, ux1, ya + 0.235, ya + 0.285, zt - 0.03, zt + 0.004,
            M["kayu_struktur"], c)
    gx = s * (XW - TB / 2 - 0.05)
    box(pfx + "_Tangga_Pemegang", min(gx, gx + s * 0.03), max(gx, gx + s * 0.03), Y1 + 0.15, Y1 + 0.75, ZF + 0.30, ZF + 0.33,
        M["krom"], c)


def interiors(c_lobi, c_bu, c_ba):
    lobby(c_lobi)
    for n, s in ((1, -1), (2, 1)):
        massage_room(n, s, c_bu)
        bathroom(n, s, c_ba)
