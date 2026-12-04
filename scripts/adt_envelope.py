"""Sampul bangunan: struktur bertiang, lantai, dinding, bukaan, pintu, bumbung, tangga, papan tanda."""
import math

import bpy
from mathutils import Vector

from adt_common import *  # noqa
from adt_materials import M

ZT = ZW - 0.14          # bawah alang (atas dinding papan)
CL0, CL1 = 1.98, 2.25   # jalur bukaan tinggi (dari aras lantai)
OP0, OP1 = 0.10, 1.89   # panel berbilah / tingkap (dari aras lantai)


# ------------------------------------------------------------------ DINDING DENGAN BUKAAN
def wall(name, axis, coord, u0, u1, z0, z1, t, openings, mat, c):
    """axis 'x': dinding sepanjang X pada y=coord. axis 'y': sepanjang Y pada x=coord.
    openings: senarai (ua, ub, za, zb) dalam koordinat dunia."""
    us = sorted(set([u0, u1] + [min(max(o[0], u0), u1) for o in openings] + [min(max(o[1], u0), u1) for o in openings]))
    mb = MultiBox()
    for a, b in zip(us[:-1], us[1:]):
        if b - a < 1e-4:
            continue
        mid = (a + b) / 2
        cov = sorted((o[2], o[3]) for o in openings if o[0] <= mid <= o[1])
        free, z = [], z0
        for za, zb in cov:
            if za > z + 1e-4:
                free.append((z, za))
            z = max(z, zb)
        if z1 > z + 1e-4:
            free.append((z, z1))
        for za, zb in free:
            if axis == "x":
                mb.add(a, b, coord - t / 2, coord + t / 2, za, zb)
            else:
                mb.add(coord - t / 2, coord + t / 2, a, b, za, zb)
    return mb.build(name, mat, c)


def _pt(axis, coord, u, z, off=0.0):
    return (u, coord + off, z) if axis == "x" else (coord + off, u, z)


def frame(mb, axis, coord, u0, u1, z0, z1, fw=0.045, depth=0.09, off=0.0):
    """Bingkai empat sisi di dalam bukaan."""
    def add(ua, ub, za, zb):
        if axis == "x":
            mb.add(ua, ub, coord + off - depth / 2, coord + off + depth / 2, za, zb)
        else:
            mb.add(coord + off - depth / 2, coord + off + depth / 2, ua, ub, za, zb)
    add(u0, u0 + fw, z0, z1)
    add(u1 - fw, u1, z0, z1)
    add(u0, u1, z0, z0 + fw)
    add(u0, u1, z1 - fw, z1)


def louvre(name, axis, coord, u0, u1, z0, z1, c, outward=-1, pitch=0.055, tilt=40):
    """Panel berbilah condong (bilah jatuh ke luar: menghalang pandangan, membenarkan udara)."""
    fr = MultiBox()
    frame(fr, axis, coord, u0, u1, z0, z1)
    fr.build(name + "_Bingkai", M["kayu_struktur"], c)
    sl = MultiBox()
    n = int((z1 - z0 - 0.09) / pitch)
    roll = math.radians(tilt) * (1 if outward < 0 else -1)
    for i in range(n):
        z = z0 + 0.045 + pitch * (i + 0.5) + ((z1 - z0 - 0.09) - n * pitch) / 2
        p0, p1 = _pt(axis, coord, u0 + 0.04, z), _pt(axis, coord, u1 - 0.04, z)
        sl.add_oriented(p0, p1, 0.075, 0.012, roll=roll if axis == "x" else -roll)
    sl.build(name + "_Bilah", M["kayu_bilah"], c)


def casement(name, axis, coord, u0, u1, z0, z1, c, low_panel=True):
    """Bukaan tengah: tingkap dua daun kaca kabur di atas panel rendah berbilah mendatar (ikut lakaran)."""
    zl = z0 + 0.56 if low_panel else z0
    fr = MultiBox()
    frame(fr, axis, coord, u0, u1, z0, z1, fw=0.06, depth=0.10)
    um = (u0 + u1) / 2
    if axis == "x":
        fr.add(um - 0.03, um + 0.03, coord - 0.05, coord + 0.05, z0, z1)
        fr.add(u0, u1, coord - 0.05, coord + 0.05, zl - 0.03, zl + 0.03)
    else:
        fr.add(coord - 0.05, coord + 0.05, um - 0.03, um + 0.03, z0, z1)
        fr.add(coord - 0.05, coord + 0.05, u0, u1, zl - 0.03, zl + 0.03)
    # daun tingkap (bingkai daun)
    for a, b in ((u0 + 0.06, um - 0.03), (um + 0.03, u1 - 0.06)):
        frame(fr, axis, coord, a, b, zl + 0.03, z1 - 0.06, fw=0.05, depth=0.05)
    fr.build(name + "_Bingkai", M["kayu_struktur"], c)
    gl = MultiBox()
    for a, b in ((u0 + 0.11, um - 0.08), (um + 0.08, u1 - 0.11)):
        if axis == "x":
            gl.add(a, b, coord - 0.004, coord + 0.004, zl + 0.08, z1 - 0.11)
        else:
            gl.add(coord - 0.004, coord + 0.004, a, b, zl + 0.08, z1 - 0.11)
    gl.build(name + "_Kaca_Kabur", M["kaca_kabur"], c)
    if low_panel:
        lp = MultiBox()
        n = 3
        h = (zl - 0.03 - z0 - 0.06) / n
        for i in range(n):
            za = z0 + 0.06 + i * h + 0.012
            zb = za + h - 0.024
            if axis == "x":
                lp.add(u0 + 0.06, u1 - 0.06, coord - 0.03, coord + 0.03, za, zb)
            else:
                lp.add(coord - 0.03, coord + 0.03, u0 + 0.06, u1 - 0.06, za, zb)
        lp.build(name + "_Panel_Rendah", M["kayu_bilah"], c)


def raised_panels(name, axis, coord, u0, u1, z0, z1, n, c):
    """Panel penuh berbingkai (privasi aras pandangan) - zon tengah dinding sisi bilik urut."""
    fr = MultiBox()
    pn = MultiBox()
    w = (u1 - u0) / n
    for i in range(n):
        a, b = u0 + i * w, u0 + (i + 1) * w
        frame(fr, axis, coord, a + 0.01, b - 0.01, z0, z1, fw=0.07, depth=0.08)
        for off in (-0.025, 0.025):
            if axis == "x":
                pn.add(a + 0.09, b - 0.09, coord + off - 0.012, coord + off + 0.012, z0 + 0.09, z1 - 0.09)
            else:
                pn.add(coord + off - 0.012, coord + off + 0.012, a + 0.09, b - 0.09, z0 + 0.09, z1 - 0.09)
    fr.build(name + "_Bingkai", M["kayu_struktur"], c)
    pn.build(name + "_Panel", M["kayu_bilah"], c)


def clerestory(name, axis, coord, u0, u1, z0, z1, n, c):
    """Jalur bukaan tinggi: panel kerawang ukiran tebuk untuk cahaya ditapis & pengudaraan silang."""
    fr = MultiBox()
    frame(fr, axis, coord, u0, u1, z0, z1, fw=0.035, depth=0.08)
    w = (u1 - u0) / n
    for i in range(1, n):
        um = u0 + i * w
        if axis == "x":
            fr.add(um - 0.025, um + 0.025, coord - 0.04, coord + 0.04, z0, z1)
        else:
            fr.add(coord - 0.04, coord + 0.04, um - 0.025, um + 0.025, z0, z1)
    fr.build(name + "_Bingkai", M["kayu_struktur"], c)
    for i in range(n):
        a, b = u0 + i * w + 0.025, u0 + (i + 1) * w - 0.025
        za, zb = z0 + 0.035, z1 - 0.035
        if axis == "x":
            cs = [(a, coord, za), (b, coord, za), (b, coord, zb), (a, coord, zb)]
        else:
            cs = [(coord, a, za), (coord, b, za), (coord, b, zb), (coord, a, zb)]
        plane_uv(f"{name}_Kerawang_{i + 1}", cs, M["kerawang"], c)


def door(name, hinge, width, height, closed_dir, open_dir_sign, angle_deg, c, thick=0.045):
    """Daun pintu berpanel. hinge=(x,y,z) bucu engsel; closed_dir: vektor unit sepanjang bukaan bila tertutup.
    Pintu berputar sekitar Z pada engsel (sudut positif ikut open_dir_sign)."""
    mb = MultiBox()
    mb.add(0, width, -thick / 2, thick / 2, 0, height)
    pn = MultiBox()
    for off in (-thick / 2 - 0.006, thick / 2 + 0.006):
        for za, zb in ((0.12, 0.95), (1.08, height - 0.12)):
            pn.add(0.10, width - 0.10, off - 0.006, off + 0.006, za, zb)
    hd = MultiBox()
    for off in (-thick / 2 - 0.035, thick / 2 + 0.035):
        hd.add(width - 0.12, width - 0.07, off - 0.012, off + 0.012, 0.98, 1.06)
    leaf = mb.build(name + "_Daun", M["kayu_perabot"], c)
    p2 = pn.build(name + "_Panel", M["kayu_bilah"], c)
    h2 = hd.build(name + "_Pemegang", M["gangsa"], c)
    base = math.atan2(closed_dir[1], closed_dir[0])
    rot = base + math.radians(angle_deg) * open_dir_sign
    for ob in (leaf, p2, h2):
        # mesh MultiBox dibina dengan asalan di pusat; pindah ke engsel tempatan
        from mathutils import Matrix
        ob.data.transform(Matrix.Translation(ob.location))   # bakar pusat ke dalam mesh (asalan = engsel)
        ob.matrix_world.identity()
        ob.location = (0, 0, 0)
        ob.rotation_euler = (0, 0, rot)
        ob.location = hinge
    bpy.context.view_layer.update()
    for ob in (p2, h2):
        ob.parent = leaf
        ob.matrix_parent_inverse = leaf.matrix_world.inverted()
    leaf["engsel"] = list(hinge)
    leaf["lebar"] = width
    return leaf


def architrave(name, axis, coord, u0, u1, z0, z1, c, t):
    mb = MultiBox()
    for side in (-1, 1):
        off = side * (t / 2 + 0.01)
        if axis == "x":
            mb.add(u0 - 0.07, u0, coord + off - 0.01, coord + off + 0.01, z0, z1 + 0.07)
            mb.add(u1, u1 + 0.07, coord + off - 0.01, coord + off + 0.01, z0, z1 + 0.07)
            mb.add(u0 - 0.07, u1 + 0.07, coord + off - 0.01, coord + off + 0.01, z1, z1 + 0.07)
        else:
            mb.add(coord + off - 0.01, coord + off + 0.01, u0 - 0.07, u0, z0, z1 + 0.07)
            mb.add(coord + off - 0.01, coord + off + 0.01, u1, u1 + 0.07, z0, z1 + 0.07)
            mb.add(coord + off - 0.01, coord + off + 0.01, u0 - 0.07, u1 + 0.07, z1, z1 + 0.07)
    return mb.build(name, M["kayu_struktur"], c)


# ------------------------------------------------------------------ STRUKTUR & LANTAI
def structure(c_str, c_floor):
    pads = MultiBox()
    posts = MultiBox()
    beams = MultiBox()
    joists = MultiBox()
    zb1 = ZF - 0.025          # bawah papan lantai
    zb0 = zb1 - 0.25          # bawah rasuk
    for x in (-XW, -XL, XL, XW):
        for y in (Y0, Y1):            # bilik air kini atas tapak simen: tiada tiang di Y2
            pads.add(x - 0.23, x + 0.23, y - 0.23, y + 0.23, -0.05, 0.20)
            posts.add(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0.20, zb0)
    sx = STW / 2
    beams.add(-XW - 0.04, -sx, Y0 - 0.04, Y0 + 0.04, zb0, zb1)     # dipotong di lubang tangga; di dalam tebal dinding
    beams.add(sx, XW + 0.04, Y0 - 0.04, Y0 + 0.04, zb0, zb1)
    beams.add(-sx - 0.05, sx + 0.05, 3 * TREAD - 0.05, 3 * TREAD + 0.05, zb0 + 0.10, zb1)   # rasuk kepala tangga
    beams.add(-sx - 0.05, sx + 0.05, YB0 - 0.05, YB0 + 0.05, zb0 + 0.10, zb1)               # kepala tangga belakang
    beams.add(-XW - 0.04, -sx, Y1 - 0.04, Y1 + 0.04, zb0, zb1)     # dipotong di bukaan tangga belakang
    beams.add(sx, XW + 0.04, Y1 - 0.04, Y1 + 0.04, zb0, zb1)
    for x in (-XW, -XL, XL, XW):
        beams.add(x - 0.04, x + 0.04, Y0 - 0.04, Y1 + 0.04, zb0, zb1)
    # gelegar (joist) @400 mm sepanjang Y, dalam sayap & lobi
    for x0, x1, y0, y1 in ((-XW, -XL, Y0, Y1), (XL, XW, Y0, Y1), (-XL, XL, Y0, Y1)):
        n = int((x1 - x0) / 0.4)
        for i in range(1, n + 1):
            x = x0 + (x1 - x0) * i / (n + 1)
            inside = abs(x) < STW / 2 + 0.03 and x0 == -XL
            ys = 3 * TREAD + 0.05 if inside else y0 + 0.05
            ye = YB0 - 0.05 if inside else y1 - 0.05
            joists.add(x - 0.025, x + 0.025, ys, ye, zb1 - 0.15, zb1)
    pads.build("SM_Struktur_Pelapik_Tiang_Konkrit", M["konkrit"], c_str)
    ob = posts.build("SM_Struktur_Tiang_Bawah_Lantai", M["kayu_struktur"], c_str)
    add_bevel(ob, 0.008)
    beams.build("SM_Struktur_Rasuk_Lantai", M["kayu_struktur"], c_str)
    joists.build("SM_Struktur_Gelegar", M["kayu_struktur"], c_str)
    # papan lantai: bilik urut
    box("SM_Lantai_Bilik_Urut_1", -XW - 0.035, -XL, Y0 - 0.035, Y1, zb1, ZF, M["kayu_lantai"], c_floor)
    box("SM_Lantai_Bilik_Urut_2", XL, XW + 0.035, Y0 - 0.035, Y1, zb1, ZF, M["kayu_lantai"], c_floor)
    # lantai lobi dengan lubang tangga terbenam (3 tapak x 270 mm)
    sx = STW / 2
    ly = 3 * TREAD
    lob = MultiBox()
    lob.add(-XL, -sx, Y0 - 0.05, Y1, zb1, ZF)
    lob.add(sx, XL, Y0 - 0.05, Y1, zb1, ZF)
    lob.add(-sx, sx, ly, YB0, zb1, ZF)
    lob.build("SM_Lantai_Lobi", M["kayu_lantai"], c_floor)
    # bilik air: binaan simen atas tapak (papak di atas tanah) + jubin kasar
    for s, n in ((-1, 1), (1, 2)):
        x0, x1 = sorted((s * XW, s * XN))
        box(f"SM_Lantai_Bilik_Air_{n}_Papak", x0, x1, Y1, Y2, 0.0, ZBA - 0.012, M["konkrit"], c_floor)
        box(f"SM_Lantai_Bilik_Air_{n}_Jubin", x0 + TB / 2, x1 - TB / 2, Y1 + TB / 2, Y2 - TB / 2, ZBA - 0.012, ZBA,
            M["jubin_lantai"], c_floor)


# ------------------------------------------------------------------ DINDING & BUKAAN
def envelope(c_wall, c_open, c_door):
    z0e = ZF - 0.27
    for s, n in ((-1, 1), (1, 2)):
        xo, xi = s * XW, s * XL                 # dinding luar / dalam
        def ax(a):                              # jarak dari tepi luar sayap -> x dunia
            return xo - s * a
        bays = [(0.075, 0.717, "L"), (0.817, 2.252, "W"), (2.352, 2.994, "L")]
        # --- dinding hadapan (y=0)
        ops = []
        for a0, a1, k in bays:
            u0, u1 = sorted((ax(a0), ax(a1)))
            ops.append((u0, u1, ZF + OP0, ZF + OP1))
        c0, c1 = sorted((ax(0.075), ax(2.994)))
        ops.append((c0, c1, ZF + CL0, ZF + CL1))
        x0, x1 = sorted((xo, xi))
        wall(f"SM_Dinding_Hadapan_Bilik_Urut_{n}", "x", Y0, x0, x1, z0e, ZT, TW, ops, M["kayu_dinding"], c_wall)
        for i, (a0, a1, k) in enumerate(bays):
            u0, u1 = sorted((ax(a0), ax(a1)))
            if k == "L":
                louvre(f"SM_Bukaan_Hadapan_BU{n}_Bilah_{i + 1}", "x", Y0, u0, u1, ZF + OP0, ZF + OP1, c_open)
            else:
                casement(f"SM_Bukaan_Hadapan_BU{n}_Tingkap", "x", Y0, u0, u1, ZF + OP0, ZF + OP1, c_open)
        clerestory(f"SM_Bukaan_Hadapan_BU{n}_Tinggi", "x", Y0, c0, c1, ZF + CL0, ZF + CL1, 6, c_open)
        # --- dinding sisi luar zon bilik urut (x=xo)
        sb = [(0.075, 0.64, "L"), (0.74, 2.92, "P"), (3.02, 3.58, "L")]
        ops = [(a, b, ZF + OP0, ZF + OP1) for a, b, k in sb] + [(0.075, 3.58, ZF + CL0, ZF + CL1)]
        wall(f"SM_Dinding_Sisi_Bilik_Urut_{n}", "y", xo, Y0, Y1, z0e, ZT, TW, ops, M["kayu_dinding"], c_wall)
        for i, (a, b, k) in enumerate(sb):
            if k == "L":
                louvre(f"SM_Bukaan_Sisi_BU{n}_Bilah_{i + 1}", "y", xo, a, b, ZF + OP0, ZF + OP1, c_open, outward=s)
            else:
                raised_panels(f"SM_Bukaan_Sisi_BU{n}_Panel_Penuh", "y", xo, a, b, ZF + OP0, ZF + OP1, 4, c_open)
        clerestory(f"SM_Bukaan_Sisi_BU{n}_Tinggi", "y", xo, 0.075, 3.58, ZF + CL0, ZF + CL1, 7, c_open)
        # --- dinding dalam bilik urut | lobi (x=xi) dengan pintu di belakang
        dy0, dy1 = 2.76, 3.52
        wall(f"SM_Dinding_Lobi_Bilik_Urut_{n}", "y", xi, Y0, Y1, ZF - 0.27, ZT, TW,
             [(dy0, dy1, ZF - 0.01, ZF + 2.05)], M["kayu_dinding"], c_wall)
        architrave(f"SM_Pintu_Lobi_BU{n}_Bingkai", "y", xi, dy0, dy1, ZF, ZF + 2.05, c_door, TW)
        ang = 72 if n == 1 else 0
        door(f"SM_Pintu_Lobi_BU{n}", (xi, dy1, ZF + 0.005), dy1 - dy0 - 0.01, 2.04, (0, -1), s, ang, c_door)
        # --- zon bilik air: dinding bata (sisi luar, belakang, sisi taman) + sekatan
        xn = s * XN
        xb0, xb1 = sorted((xo, xn))
        wall(f"SM_Dinding_Bata_Sisi_Bilik_Air_{n}", "y", xo, Y1, Y2, 0.0, ZT, TB,
             [(4.25, 4.95, ZF + 1.95, ZF + 2.25)], M["bata"], c_wall)
        louvre(f"SM_Bukaan_Sisi_BA{n}_Bilah_Udara", "y", xo, 4.25, 4.95, ZF + 1.95, ZF + 2.25, c_open, outward=s)
        bx0, bx1 = sorted((s * 3.30, s * 2.40))
        wall(f"SM_Dinding_Bata_Belakang_Bilik_Air_{n}", "x", Y2, xb0, xb1, 0.0, ZT, TB,
             [(bx0, bx1, ZF + 1.85, ZF + 2.25)], M["bata"], c_wall)
        louvre(f"SM_Bukaan_Belakang_BA{n}_Bilah_Udara", "x", Y2, bx0, bx1, ZF + 1.85, ZF + 2.25, c_open, outward=1)
        wall(f"SM_Dinding_Bata_Taman_Bilik_Air_{n}", "y", xn, Y1, Y2, 0.0, ZT, TB,
             [(4.60, 5.20, ZF + 1.95, ZF + 2.25)], M["bata"], c_wall)
        louvre(f"SM_Bukaan_Taman_BA{n}_Bilah_Udara", "y", xn, 4.60, 5.20, ZF + 1.95, ZF + 2.25, c_open, outward=-s)
        # sekatan bata di bawah lantai lobi (bilik air melebar ke dalam hingga XN)
        xs0, xs1 = sorted((s * XL, xn))
        box(f"SM_Dinding_Bata_Bawah_Lobi_BA{n}", xs0, xs1, Y1 - TB / 2, Y1 + TB / 2, 0.0, ZF - 0.27, M["bata"], c_wall)
        ux0, ux1 = sorted((s * 4.05, s * 3.30))
        wall(f"SM_Dinding_Sekatan_BU{n}_BA{n}", "x", Y1, x0, x1, 0.0, ZT, TB,
             [(ux0, ux1, ZBA - 0.02, ZF + 2.0)], M["bata"], c_wall)
        # lapik papan di muka bilik urut (hangat, bukan bata) & plaster/jubin di muka bilik air
        lx0, lx1 = sorted((s * (XW - TW / 2), s * (XL + TW / 2)))
        wall(f"SM_Dinding_Lapik_Kayu_Sekatan_BU{n}", "x", Y1 - TB / 2 - 0.008, lx0, lx1, ZF, ZT, 0.016,
             [(ux0, ux1, ZF - 0.02, ZF + 2.0)], M["kayu_dinding"], c_wall)
        architrave(f"SM_Pintu_BU{n}_BA{n}_Bingkai", "x", Y1, ux0, ux1, ZF, ZF + 2.0, c_door, TB + 0.02)
        hx = s * 4.05
        door(f"SM_Pintu_BU{n}_BA{n}", (hx, Y1 - TB / 2 - 0.03, ZF + 0.005), 0.74, 1.99, (-s, 0), s, 28 if n == 1 else 0, c_door)
        # tiang dinding & alang atas
        pm = MultiBox()
        for x in (xo, xi):
            for y in (Y0, Y1):
                pm.add(x - 0.075, x + 0.075, y - 0.075, y + 0.075, ZF - 0.27, ZT)
        for a in (0.767, 2.302):
            pm.add(ax(a) - 0.05, ax(a) + 0.05, Y0 - 0.06, Y0 + 0.06, ZF, ZT)
        for y in (0.69, 2.97):
            pm.add(xo - 0.06, xo + 0.06, y - 0.05, y + 0.05, ZF, ZT)
        ob = pm.build(f"SM_Struktur_Tiang_Dinding_Sayap_{n}", M["kayu_struktur"], c_wall)
        add_bevel(ob, 0.006)
        al = MultiBox()
        al.add(x0 - 0.08, x1 + 0.08, Y0 - 0.075, Y0 + 0.075, ZT, ZW)
        al.add(xb0 - 0.08, xb1 + 0.08, Y2 - 0.075, Y2 + 0.075, ZT, ZW)
        al.add(x0 - 0.08, x1 + 0.08, Y1 - 0.075, Y1 + 0.075, ZT, ZW)
        al.add(xo - 0.075, xo + 0.075, Y0 - 0.08, Y2 + 0.08, ZT, ZW)
        al.add(xi - 0.075, xi + 0.075, Y0 - 0.08, Y1 + 0.08, ZT, ZW)
        al.add(xn - 0.075, xn + 0.075, Y1 - 0.08, Y2 + 0.08, ZT, ZT + 0.12)
        al.build(f"SM_Struktur_Alang_Atas_Sayap_{n}", M["kayu_struktur"], c_wall)
        # kemasan dalam bilik air: plaster & jubin zon mandi
        ix0, ix1 = sorted((s * (XW - TB / 2), s * (XN + TB / 2)))
        iy0, iy1 = Y1 + TB / 2, Y2 - TB / 2
        pl = MultiBox()
        pl.add(ix0, ix1, iy1 - 0.012, iy1, ZBA, ZT)                       # belakang
        pl.add(ix0, ix0 + 0.012, iy0, iy1, ZBA, ZT) if s < 0 else pl.add(ix1 - 0.012, ix1, iy0, iy1, ZBA, ZT)
        pl.build(f"SM_Kemasan_Plaster_Bilik_Air_{n}", M["plaster"], c_wall)
        jb = MultiBox()
        shx0, shx1 = sorted((s * (XN + TB / 2), s * 2.20))
        jb.add(shx0, shx1, iy1 - 0.02, iy1 - 0.008, ZBA, ZBA + 2.1)
        xi_face = s * (XN + TB / 2)
        jb.add(xi_face + 0.012 * s - 0.006, xi_face + 0.012 * s + 0.006, iy0, iy1, ZBA, ZBA + 2.1)
        jb.build(f"SM_Kemasan_Jubin_Zon_Mandi_{n}", M["jubin_dinding"], c_wall)
        box(f"SM_Siling_Bilik_Air_{n}", ix0, ix1, iy0, iy1, ZT - 0.02, ZT, M["plaster"], c_wall)
    # --- dinding belakang lobi dengan bukaan ke tangga belakang (Plan 2D Versi 1)
    zlb = LINK_TOP_B - 0.10
    sx = STW / 2
    wall("SM_Dinding_Belakang_Lobi", "x", Y1, -XL, XL, ZF - 0.27, zlb, TW,
         [(-sx, sx, ZF - 0.30, ZF + 2.10)], M["kayu_dinding"], c_wall)
    architrave("SM_Bukaan_Lobi_Belakang_Bingkai", "x", Y1, -sx, sx, ZF, ZF + 2.10, c_door, TW)


# ------------------------------------------------------------------ BUMBUNG
def zigzag_fascia(name, x, y0, y1, ztop, h, c, teeth=0.10):
    """Papan cantik (papan tumpu kasau) dengan hujung bergerigi."""
    n = int((y1 - y0) / teeth)
    poly = [(y0, ztop)] + [(y1, ztop), (y1, ztop - h)]
    for i in range(n, 0, -1):
        ya = y0 + i * teeth
        poly.append((ya - teeth / 2, ztop - h - 0.05))
        poly.append((ya - teeth, ztop - h))
    return prism_yz(name, poly, x - 0.0125, x + 0.0125, M["kayu_struktur"], c)


def wing_roof(s, n, c_roof):
    xc = s * XC
    cp, sp = math.cos(PITCH), math.sin(PITCH)
    ridge = Vector((xc, 0, ZR))
    yF, yB = -OH_FRONT, Y2 + OH_BACK
    raf = MultiBox()
    pur = MultiBox()
    barge = MultiBox()
    for dirx in (-1, 1):
        outer = (dirx == s)
        d_e = HW + (OH_OUT if outer else OH_IN)
        L = d_e / cp
        xa = Vector((dirx * cp, 0, -sp))
        ya = Vector((0, dirx, 0))
        za = xa.cross(ya).normalized()
        ly0, ly1 = (yF, yB) if dirx > 0 else (-yB, -yF)
        side = "Luar" if outer else "Dalam"
        framed_slab(f"SM_Bumbung_Sayap_{n}_Genting_{side}", ridge, xa, ya, L, ly0, ly1, 0.03, M["genting"], c_roof)
        framed_slab(f"SM_Bumbung_Sayap_{n}_Anyaman_Lapik_{side}", ridge + za * -0.065 + xa * 0.05, xa, ya, L - 0.05,
                    ly0 + 0.02, ly1 - 0.02, 0.012, M["anyaman"], c_roof)
        # kasau @450 mm
        ny = int((yB - yF) / 0.45)
        for i in range(ny + 1):
            y = yF + 0.03 + i * (yB - yF - 0.06) / ny
            p0 = Vector((xc, y, ZR)) + za * -0.127 + xa * 0.06
            raf.add_oriented(p0, p0 + xa * (L - 0.08), 0.05, 0.10)
        # gulung-gulung (purlin) di bawah kasau
        for d in (HW * 0.5, HW):
            p = Vector((xc + dirx * d, 0, roof_top_z(d))) + za * (-0.177 - 0.06)
            pur.add_oriented((p.x, yF + 0.02, p.z), (p.x, yB - 0.02, p.z), 0.08, 0.12)
        # papan meleh (bargeboard) hadapan & belakang
        for yy in (yF - 0.02, yB + 0.02):
            p0 = Vector((xc, yy, ZR)) + za * -0.07
            barge.add_oriented(p0, p0 + xa * (L + 0.02), 0.035, 0.24)
        # papan cantik bergerigi di cucur
        xe = xc + dirx * d_e
        zigzag_fascia(f"SM_Bumbung_Sayap_{n}_Papan_Cantik_{side}", xe + dirx * 0.012, yF, yB,
                      roof_top_z(d_e) - 0.03, 0.17, c_roof)
        if outer:
            # talang separuh bulat (dipermudah) & paip turun di bucu belakang
            tg = MultiBox()
            zt = roof_top_z(d_e) - 0.20
            tg.add(xe + dirx * 0.03, xe + dirx * 0.15, yF, yB + 0.05, zt - 0.09, zt)
            tg.add(xe + dirx * 0.07, xe + dirx * 0.12, yB - 0.10, yB - 0.05, 0.10, zt - 0.05)
            tg.build(f"SM_Bumbung_Sayap_{n}_Talang_Paip_Turun", M["gangsa"], c_roof)
    ob = raf.build(f"SM_Bumbung_Sayap_{n}_Kasau", M["kayu_dalam"], c_roof)
    add_bevel(ob, 0.004)
    pur.build(f"SM_Bumbung_Sayap_{n}_Gulung_Gulung", M["kayu_dalam"], c_roof)
    barge.build(f"SM_Bumbung_Sayap_{n}_Papan_Meleh", M["kayu_struktur"], c_roof)
    # perabung (ridge cap) separuh bulat
    arc = [(xc + 0.13 * math.cos(t), ZR - 0.02 + 0.10 * math.sin(t)) for t in [i * math.pi / 10 for i in range(11)]]
    prism_xz(f"SM_Bumbung_Sayap_{n}_Perabung", arc, yF - 0.04, yB + 0.04, M["perabung"], c_roof)
    # tulang perabung, alang bumbung, tiang gantung & topang
    st = MultiBox()
    zr_u = ZR - ROOF_BUILD
    st.add(xc - 0.05, xc + 0.05, yF + 0.02, yB - 0.02, zr_u - 0.20, zr_u + 0.03)
    for y in (1.83,):
        st.add(xc - HW, xc + HW, y - 0.05, y + 0.05, ZW, ZW + 0.18)
        st.add(xc - 0.05, xc + 0.05, y - 0.05, y + 0.05, ZW + 0.18, zr_u - 0.20)
        for dx in (-1, 1):
            st.add_oriented((xc + dx * 0.04, y, ZW + 0.30), (xc + dx * HW * 0.55, y, roof_top_z(HW * 0.55) - 0.28),
                            0.07, 0.07)
    ob = st.build(f"SM_Bumbung_Sayap_{n}_Kekuda_Tiang_Gantung", M["kayu_dalam"], c_roof)
    add_bevel(ob, 0.004)
    # tebar layar (gable) hadapan, belakang & dalaman (atas sekatan bilik air)
    hg = zr_u - ZW
    vz0, vz1 = ZW + 0.16, ZW + 0.50
    vx = 0.38
    def xl(z):
        return HW * (1 - (z - ZW) / hg)
    for yy, nm, vent in ((Y0 - 0.05, "Hadapan", True), (Y2 + 0.06, "Belakang", True), (Y1, "Dalaman", False)):
        y0g, y1g = (yy - 0.03, yy + 0.03) if nm != "Hadapan" else (yy - 0.035, yy)
        if not vent:
            prism_xz(f"SM_Bumbung_Sayap_{n}_Tebar_Layar_{nm}", [(xc - HW, ZW), (xc + HW, ZW), (xc, zr_u)],
                     y0g, y1g, M["kayu_tegak"], c_roof)
            continue
        parts = [
            [(xc - HW, ZW), (xc + HW, ZW), (xc + xl(vz0), vz0), (xc - xl(vz0), vz0)],
            [(xc - xl(vz0), vz0), (xc - vx, vz0), (xc - vx, vz1), (xc - xl(vz1), vz1)],
            [(xc + vx, vz0), (xc + xl(vz0), vz0), (xc + xl(vz1), vz1), (xc + vx, vz1)],
            [(xc - xl(vz1), vz1), (xc + xl(vz1), vz1), (xc, zr_u)],
        ]
        for i, p in enumerate(parts):
            prism_xz(f"SM_Bumbung_Sayap_{n}_Tebar_Layar_{nm}_{i + 1}", p, y0g, y1g, M["kayu_tegak"], c_roof)
        yk = (y0g + y1g) / 2
        plane_uv(f"SM_Bumbung_Sayap_{n}_Tebar_Layar_{nm}_Kerawang",
                 [(xc - vx, yk, vz0), (xc + vx, yk, vz0), (xc + vx, yk, vz1), (xc - vx, yk, vz1)], M["kerawang"], c_roof)
        # tiang tengah (king post) seperti garis tengah dalam lakaran
        box(f"SM_Bumbung_Sayap_{n}_Tebar_Layar_{nm}_Tiang", xc - 0.04, xc + 0.04, y0g - 0.02, y0g,
            vz1, zr_u - 0.02, M["kayu_struktur"], c_roof)
    # buah buton / tunjuk langit di puncak hadapan
    tl = MultiBox()
    tl.add(xc - 0.03, xc + 0.03, yF - 0.06, yF - 0.0, ZR - 0.05, ZR + 0.45)
    for k in range(3):
        w = 0.10 - k * 0.025
        z = ZR + 0.10 + k * 0.11
        tl.add(xc - w, xc + w, yF - 0.05, yF - 0.01, z, z + 0.04)
    tl.build(f"SM_Bumbung_Sayap_{n}_Tunjuk_Langit", M["kayu_struktur"], c_roof)


def link_roof(c_roof):
    poly = [(LINK_Y0, LINK_TOP_F), (LINK_Y1, LINK_TOP_B), (LINK_Y1, LINK_TOP_B - 0.10), (LINK_Y0, LINK_TOP_F - 0.10)]
    prism_yz("SM_Bumbung_Penghubung_Lobi", poly, -LINK_X, LINK_X, M["bumbung_logam"], c_roof)
    # siling anyaman buluh lobi (ikut cerun bumbung)
    k = (LINK_TOP_B - LINK_TOP_F) / (LINK_Y1 - LINK_Y0)
    zf = lambda y: LINK_TOP_F - 0.10 + k * (y - LINK_Y0)
    poly = [(Y0, zf(Y0)), (Y1 - 0.05, zf(Y1 - 0.05)), (Y1 - 0.05, zf(Y1 - 0.05) - 0.015), (Y0, zf(Y0) - 0.015)]
    prism_yz("SM_Siling_Lobi_Anyaman", poly, -XL + 0.05, XL - 0.05, M["anyaman"], c_roof)
    # rasuk siling lobi
    rb = MultiBox()
    for y in (0.05, 1.2, 2.4, Y1 - 0.10):
        rb.add(-XL + 0.05, XL - 0.05, y - 0.04, y + 0.04, zf(y) - 0.13, zf(y) - 0.015)
    rb.build("SM_Siling_Lobi_Rasuk", M["kayu_dalam"], c_roof)
    # talang kotak di antara bumbung penghubung & dinding sayap + talang belakang + paip turun ke taman
    tg = MultiBox()
    for s in (-1, 1):
        a, b = sorted((s * LINK_X, s * (XL - 0.05)))
        tg.add(a, b, LINK_Y0, LINK_Y1, LINK_TOP_B - 0.16, LINK_TOP_B - 0.10)
    tg.add(-XL, XL, LINK_Y1, LINK_Y1 + 0.12, LINK_TOP_B - 0.20, LINK_TOP_B - 0.08)
    tg.build("SM_Bumbung_Penghubung_Talang_Paip_Turun", M["gangsa"], c_roof)


def signboard(c_sign, font):
    zb, zt = 2.58, LINK_TOP_F + 0.03
    yb = LINK_Y0 - 0.005
    box("SM_Papan_Tanda_Papan", -XL + 0.06, XL - 0.06, yb - 0.04, yb, zb, zt, M["kayu_tanda"], c_sign)
    fr = MultiBox()
    xa, xb = -XL + 0.10, XL - 0.10
    for z0, z1 in ((zb + 0.03, zb + 0.06), (zt - 0.06, zt - 0.03)):
        fr.add(xa, xb, yb - 0.055, yb - 0.04, z0, z1)
    for x in (xa, xb - 0.03):
        fr.add(x, x + 0.03, yb - 0.055, yb - 0.04, zb + 0.03, zt - 0.03)
    fr.build("SM_Papan_Tanda_Bingkai_Ukiran", M["huruf"], c_sign)
    t = text_obj("TXT_Papan_Tanda_ANJUNG_DANGAU_TERAPI", "ANJUNG DANGAU\nTERAPI", 0.16,
                 (0, yb - 0.045, (zb + zt) / 2 - 0.01), (math.pi / 2, 0, 0), M["huruf"], c_sign, font=font,
                 extrude=0.006)
    t.data.space_line = 1.05
    # bunga kecil di kiri & kanan teks (motif ringkas)
    for x in (-0.98, 0.98):
        for k in range(6):
            a = k * math.pi / 3
            box(f"SM_Papan_Tanda_Motif_{x:+.0f}_{k}", x + 0.035 * math.cos(a) - 0.012, x + 0.035 * math.cos(a) + 0.012,
                yb - 0.055, yb - 0.04, (zb + zt) / 2 + 0.035 * math.sin(a) - 0.012,
                (zb + zt) / 2 + 0.035 * math.sin(a) + 0.012, M["huruf"], c_sign)
    return t


# ------------------------------------------------------------------ TANGGA & PAGAR
def stair(c_st):
    sx = STW / 2
    box("SM_Tangga_Tapak_Batu", -XL, XL, -0.62, 0.0, -0.02, RISER, M["batu_laluan"], c_st)
    tr = MultiBox()
    rs = MultiBox()
    led = MultiBox()
    for i in range(3):
        zt = RISER * (i + 2)
        y0, y1 = i * TREAD - 0.025, (i + 1) * TREAD
        tr.add(-sx + 0.05, sx - 0.05, y0, y1, zt - 0.045, zt)
        rs.add(-sx + 0.05, sx - 0.05, y0 + 0.02, y0 + 0.045, zt - RISER - 0.045, zt - 0.045)
        led.add(-sx + 0.10, sx - 0.10, y0 + 0.045, y0 + 0.055, zt - 0.075, zt - 0.06)
    rs.add(-sx + 0.05, sx - 0.05, 3 * TREAD - 0.005, 3 * TREAD + 0.02, ZF - RISER - 0.045, ZF - 0.02)
    led.add(-sx + 0.10, sx - 0.10, 3 * TREAD + 0.02, 3 * TREAD + 0.03, ZF - 0.05, ZF - 0.035)
    ob = tr.build("SM_Tangga_Anak_Tangga", M["kayu_lantai"], c_st)
    add_bevel(ob, 0.006)
    rs.build("SM_Tangga_Penaik", M["kayu_struktur"], c_st)
    led.build("SM_Tangga_Lampu_LED_Bawah_Tapak", M["lampu_led"], c_st)
    sg = MultiBox()
    for x in (-sx, sx):
        sg.add_oriented((x, -0.05, RISER), (x, 3 * TREAD + 0.02, ZF - 0.04), 0.05, 0.22)
    sg.build("SM_Tangga_Rasuk_Sisi", M["kayu_struktur"], c_st)
    # pagar berjeriji tegak + tiang berbola (ikut lakaran)
    rl = MultiBox()
    bal = MultiBox()
    hr = 0.80
    xr = sx + 0.03
    runs = [((-XL + 0.07, 0.03), (-xr, 0.03)), ((xr, 0.03), (XL - 0.07, 0.03)),
            ((-xr, 0.03), (-xr, 3 * TREAD)), ((xr, 0.03), (xr, 3 * TREAD))]
    for (xa, ya), (xb, yb) in runs:
        for z in (ZF + 0.08, ZF + hr - 0.04):
            rl.add_oriented((xa, ya, z), (xb, yb, z), 0.06, 0.05)
        L = math.hypot(xb - xa, yb - ya)
        n = int(L / 0.10)
        for i in range(1, n):
            t = i / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            bal.add(x - 0.016, x + 0.016, y - 0.016, y + 0.016, ZF + 0.08, ZF + hr - 0.04)
    for (xa, ya), (xb, yb) in runs[:2]:
        rl.add_oriented((xa, ya, ZF + hr), (xb, yb, ZF + hr), 0.09, 0.04)
    for (xa, ya), (xb, yb) in runs[2:]:
        rl.add_oriented((xa, ya, ZF + hr), (xb, yb, ZF + hr), 0.09, 0.04)
    ob = rl.build("SM_Pagar_Lobi_Rel", M["kayu_struktur"], c_st)
    add_bevel(ob, 0.006)
    bal.build("SM_Pagar_Lobi_Jeriji", M["kayu_bilah"], c_st)
    for x in (-xr, xr):
        box(f"SM_Pagar_Tiang_Bola_{'Kiri' if x < 0 else 'Kanan'}", x - 0.05, x + 0.05, 0.03 - 0.05, 0.03 + 0.05,
            ZF - 0.30, ZF + hr + 0.05, M["kayu_struktur"], c_st)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(x, 0.03, ZF + hr + 0.12), segments=20, ring_count=12)
        b = bpy.context.active_object
        b.name = f"SM_Pagar_Bola_{'Kiri' if x < 0 else 'Kanan'}"
        for cc in b.users_collection:
            cc.objects.unlink(b)
        c_st.objects.link(b)
        b.data.materials.append(M["kayu_struktur"])
        bpy.ops.object.shade_smooth()
        box(f"SM_Pagar_Tiang_Belakang_{'Kiri' if x < 0 else 'Kanan'}", x - 0.04, x + 0.04, 3 * TREAD - 0.04,
            3 * TREAD + 0.04, ZF - 0.05, ZF + hr + 0.02, M["kayu_struktur"], c_st)


# ------------------------------------------------------------------ TANGGA BELAKANG & BUMBUNG BELAKANG (Plan 2D Versi 1)
def back_stair(c_st):
    """Tangga belakang lobi: terbenam dalam lantai lobi (seperti tangga hadapan), turun ke takuk belakang
    menuju halaman & tempat mandi. 5 aras naik x 152 mm, 4 tapak x 270 mm (YB0 -> YN)."""
    sx = STW / 2
    tr, rs, sg, led = MultiBox(), MultiBox(), MultiBox(), MultiBox()
    for i in range(4):
        zt = ZF - RISER * (i + 1)
        y0, y1 = YB0 + i * TREAD, YB0 + (i + 1) * TREAD + 0.025
        tr.add(-sx + 0.05, sx - 0.05, y0, y1, zt - 0.045, zt)
        rs.add(-sx + 0.05, sx - 0.05, y0 - 0.02, y0 + 0.005, zt, zt + RISER - 0.045)
        led.add(-sx + 0.10, sx - 0.10, y0 + 0.006, y0 + 0.016, zt + 0.02, zt + 0.035)
    for x in (-sx, sx):
        sg.add_oriented((x, YB0 - 0.02, ZF - 0.03), (x, YN + 0.05, 0.0), 0.05, 0.22)
    ob = tr.build("SM_Tangga_Belakang_Anak_Tangga", M["kayu_lantai"], c_st)
    add_bevel(ob, 0.006)
    rs.build("SM_Tangga_Belakang_Penaik", M["kayu_struktur"], c_st)
    sg.build("SM_Tangga_Belakang_Rasuk_Sisi", M["kayu_struktur"], c_st)
    led.build("SM_Tangga_Belakang_Lampu_LED", M["lampu_led"], c_st)
    box("SM_Tangga_Belakang_Tapak_Batu", -sx - 0.05, sx + 0.05, YN, YN + 0.45, -0.02, 0.05, M["batu_laluan"], c_st)
    # pagar di kiri & kanan bukaan dalam lantai lobi (jeriji + rel, seperti tangga hadapan)
    rl, bal = MultiBox(), MultiBox()
    hr = 0.80
    for x in (-sx - 0.03, sx + 0.03):
        for z in (ZF + 0.08, ZF + hr - 0.04):
            rl.add_oriented((x, YB0, z), (x, Y1 - 0.06, z), 0.05, 0.05)
        rl.add_oriented((x, YB0, ZF + hr), (x, Y1 - 0.06, ZF + hr), 0.08, 0.04)
        n = int((Y1 - 0.06 - YB0) / 0.10)
        for i in range(1, n):
            y = YB0 + (Y1 - 0.06 - YB0) * i / n
            bal.add(x - 0.016, x + 0.016, y - 0.016, y + 0.016, ZF + 0.08, ZF + hr - 0.04)
        box(f"SM_Pagar_Belakang_Tiang_{'Kiri' if x < 0 else 'Kanan'}", x - 0.045, x + 0.045, YB0 - 0.045, YB0 + 0.045,
            ZF - 0.05, ZF + hr + 0.08, M["kayu_struktur"], c_st)
    ob = rl.build("SM_Pagar_Belakang_Rel", M["kayu_struktur"], c_st)
    add_bevel(ob, 0.005)
    bal.build("SM_Pagar_Belakang_Jeriji", M["kayu_bilah"], c_st)
    # susur tangan pada dinding bata kiri pelantar tangga
    hx = -XN + TB / 2 + 0.05
    box("SM_Tangga_Belakang_Susur_Tangan_Pendakap", hx - 0.01, hx + 0.03, Y1 + 0.20, Y1 + 0.24, 0.75, 1.15, M["gangsa"], c_st)
    rl2 = MultiBox()
    rl2.add_oriented((hx + 0.03, Y1 + 0.05, ZF + 0.85), (hx + 0.03, YN, 0.90), 0.04, 0.04)
    rl2.build("SM_Tangga_Belakang_Susur_Tangan", M["kayu_perabot"], c_st)


def back_roofs(c_roof):
    """Bumbung kecil atas pelantar tangga belakang & papak simen atas jalur bilik air yang melebar ke dalam."""
    xi = XN - TB / 2
    poly = [(Y1 - 0.02, 2.86), (YN + 0.30, 2.80), (YN + 0.30, 2.72), (Y1 - 0.02, 2.78)]
    prism_yz("SM_Bumbung_Pelantar_Tangga_Belakang", poly, -xi, xi, M["bumbung_logam"], c_roof)
    tg = MultiBox()
    tg.add(-xi, xi, YN + 0.30, YN + 0.40, 2.66, 2.76)
    tg.add(-xi + 0.04, -xi + 0.10, YN + 0.32, YN + 0.38, 0.55, 2.68)          # paip turun ke tempayan air hujan
    tg.build("SM_Bumbung_Pelantar_Talang_Paip_Turun", M["gangsa"], c_roof)
    rb = MultiBox()
    for y in (Y1 + 0.10, (Y1 + YN) / 2, YN + 0.22):
        rb.add(-xi, xi, y - 0.035, y + 0.035, 2.64, 2.74)
    rb.build("SM_Bumbung_Pelantar_Kasau", M["kayu_dalam"], c_roof)
    for s, n in ((-1, 1), (1, 2)):
        x0, x1 = sorted((s * (XN - TB / 2 - 0.04), s * (XL - OH_IN + 0.12)))
        box(f"SM_Bumbung_Papak_Simen_Bilik_Air_{n}", x0, x1, Y1, Y2 + 0.10, ZT + 0.002, ZT + 0.13, M["konkrit"], c_roof)
        px = s * (XN - TB / 2 - 0.04)
        box(f"SM_Bumbung_Papak_Simen_Bilik_Air_{n}_Parapet", min(px, px + s * 0.10), max(px, px + s * 0.10), Y1, Y2 + 0.10,
            ZT + 0.13, ZT + 0.25, M["konkrit"], c_roof)
