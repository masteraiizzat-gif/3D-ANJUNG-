"""Landskap tropika: tanah, kerikil, laluan batu, paku pakis, pandan hiasan, kelapa, buluh, taman belakang."""
import math
import random

import bpy
from mathutils import Vector, Matrix

from adt_common import *  # noqa
from adt_materials import M
from adt_interior import lathe, cyl

R = random.Random(2026)


# ------------------------------------------------------------------ penjana mesh tanaman (mesh induk, dikongsi)
def _strip_leaf(v, f, base, direction, length, width, el, droop, ns=7, twist=0.0):
    a = direction
    for i in range(ns + 1):
        t = i / ns
        d = length * t
        cx = base[0] + math.cos(a) * d * math.cos(el)
        cy = base[1] + math.sin(a) * d * math.cos(el)
        cz = base[2] + d * math.sin(el) - droop * (t ** 2) * length
        w = width * (math.sin(math.pi * min(1.0, 0.15 + t * 0.9)) * 0.9 + 0.1) * (1 - t * 0.6)
        px, py = -math.sin(a) * w, math.cos(a) * w
        tz = math.sin(twist * t) * w
        b = len(v)
        v += [(cx - px, cy - py, cz - tz), (cx + px, cy + py, cz + tz)]
        if i > 0:
            f.append((b - 2, b - 1, b + 1, b))


def mesh_fern(name):
    v, f = [], []
    nf = 16
    for k in range(nf):
        a = 2 * math.pi * k / nf + R.random() * 0.25
        el = math.radians(40 + R.random() * 25)
        L = 0.55 + R.random() * 0.35
        ns = 14
        pts = []
        for i in range(ns + 1):
            t = i / ns
            d = L * t
            pts.append(Vector((math.cos(a) * d * math.cos(el), math.sin(a) * d * math.cos(el),
                               0.05 + d * math.sin(el) - 0.9 * (t ** 2) * L)))
        side = Vector((-math.sin(a), math.cos(a), 0))
        for i in range(1, ns):
            t = i / ns
            pl = 0.13 * math.sin(math.pi * t) + 0.02
            for sg in (-1, 1):
                p = pts[i]
                tip = p + side * sg * pl + (pts[i + 1] - pts[i]) * 0.6 + Vector((0, 0, -0.02))
                q = pts[i + 1]
                b = len(v)
                v += [tuple(p), tuple(tip), tuple(q)]
                f.append((b, b + 1, b + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    me.materials.append(M["daun_pakis"])
    return me


def mesh_pandan(name, n=26, L=1.0, w=0.035):
    v, f = [], []
    for k in range(n):
        a = k * 2.39996
        el = math.radians(30 + R.random() * 45)
        ll = L * (0.6 + 0.5 * R.random())
        _strip_leaf(v, f, (0, 0, 0.12 + 0.01 * k * 0.3), a, ll, w, el, 0.55, ns=8, twist=1.5)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    me.materials.append(M["daun_pandan"])
    return me


def mesh_broadleaf(name, n=7):
    """Tanaman daun lebar (keladi hiasan) — tangkai + helai elips."""
    v, f = [], []
    for k in range(n):
        a = 2 * math.pi * k / n + R.random() * 0.4
        h = 0.55 + R.random() * 0.5
        top = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, h))
        # tangkai (segi tiga nipis)
        b = len(v)
        v += [(0.01, 0, 0), (-0.01, 0, 0), tuple(top)]
        f.append((b, b + 1, b + 2))
        dirv = Vector((math.cos(a), math.sin(a), -0.35)).normalized()
        side = Vector((-math.sin(a), math.cos(a), 0))
        nl, nw = 8, 4
        Lf, Wf = 0.45 + R.random() * 0.15, 0.20
        base = len(v)
        for i in range(nl + 1):
            t = i / nl
            wdt = Wf * math.sin(math.pi * t) ** 0.8
            for j in range(nw + 1):
                u = j / nw * 2 - 1
                p = top + dirv * (Lf * t) + side * (u * wdt) + Vector((0, 0, -abs(u) * 0.04 - 0.15 * t * t))
                v.append(tuple(p))
        for i in range(nl):
            for j in range(nw):
                q = base + i * (nw + 1) + j
                f.append((q, q + 1, q + nw + 2, q + nw + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(M["daun"])
    return me


def mesh_leaf_cluster(name, radius, n, leaf=0.09, center=(0, 0, 0), squash=1.0):
    v, f = [], []
    for k in range(n):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        r = radius * (0.55 + 0.45 * R.random() ** 0.5)
        p = Vector(center) + Vector((d.x * r, d.y * r, d.z * r * squash))
        nrm = (d + Vector((R.random() - 0.5, R.random() - 0.5, 0.6))).normalized()
        t1 = nrm.orthogonal().normalized()
        t2 = nrm.cross(t1)
        s = leaf * (0.7 + 0.6 * R.random())
        b = len(v)
        v += [tuple(p - t1 * s * 0.5), tuple(p + t2 * s * 0.25), tuple(p + t1 * s * 1.1), tuple(p - t2 * s * 0.25)]
        f.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    me.materials.append(M["daun"])
    return me


def place(me, name, loc, c, rot=0.0, scale=1.0):
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot)
    ob.scale = (scale, scale, scale)
    c.objects.link(ob)
    return ob


def palm(name, base, height, lean, c):
    """Pokok kelapa: batang melengkung + pelepah dengan anak daun."""
    bx, by = base
    ang = R.random() * 2 * math.pi
    pts = []
    ns = 14
    for i in range(ns + 1):
        t = i / ns
        off = lean * (t ** 1.6)
        pts.append(Vector((bx + math.cos(ang) * off, by + math.sin(ang) * off, height * t)))
    v, f = [], []
    seg = 10
    for i, p in enumerate(pts):
        r = 0.17 - 0.06 * i / ns + (0.015 if i % 2 else 0)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((p.x + r * math.cos(a), p.y + r * math.sin(a), p.z))
    for i in range(ns):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            f.append((a, b, b + seg, a + seg))
    mesh_obj(name + "_Batang", v, f, M["batang_kelapa"], c, smooth=True)
    top = pts[-1]
    v, f = [], []
    nfr = 16
    for k in range(nfr):
        a = 2 * math.pi * k / nfr + R.random() * 0.2
        el = math.radians(-10 + R.random() * 55)
        L = 3.2 + R.random() * 0.8
        dirh = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-math.sin(a), math.cos(a), 0))
        nsg = 20
        rach = []
        for i in range(nsg + 1):
            t = i / nsg
            d = L * t
            rach.append(top + dirh * d * math.cos(el) + Vector((0, 0, d * math.sin(el) - 1.1 * t * t * L * 0.35)))
        for i in range(1, nsg):
            t = i / nsg
            ll = 0.85 * math.sin(math.pi * (0.15 + 0.85 * t)) * (1.1 - t * 0.6)
            for sg in (-1, 1):
                p = rach[i]
                tip = p + side * sg * ll * 0.8 + Vector((0, 0, -ll * 0.45)) + (rach[i + 1] - p) * 1.5
                q = rach[i] + (rach[i + 1] - rach[i]) * 0.45
                b = len(v)
                v += [tuple(p), tuple(tip), tuple(q + Vector((0, 0, 0.01)))]
                f.append((b, b + 1, b + 2))
    mesh_obj(name + "_Pelepah", v, f, M["daun_kelapa"], c)


def bamboo(name, base, c, n=12):
    bx, by = base
    for k in range(n):
        a = R.random() * 2 * math.pi
        r0 = R.random() * 0.30
        x, y = bx + math.cos(a) * r0, by + math.sin(a) * r0
        h = 3.2 + R.random() * 1.5
        lean = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0))
        prof = [(0.028, 0.0), (0.026, h)]
        ob = lathe(f"{name}_Batang_{k}", prof, (x, y, 0), M["buluh"], c, seg=10)
        ob.rotation_euler = (lean.y * 0.4, -lean.x * 0.4, 0)
        me = mesh_leaf_cluster(f"{name}_Daun_{k}", 0.55, 160, leaf=0.12, center=(0, 0, 0), squash=1.4)
        place(me, f"{name}_Daun_{k}", (x + lean.x * h * 0.4, y + lean.y * h * 0.4, h * 0.78), c)


def blob(name, radius, loc, c, squash=0.75, seed=0):
    """Isian kanopi padat (icosphere diherot) supaya pokok tidak jarang."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    for cc in ob.users_collection:
        cc.objects.unlink(ob)
    c.objects.link(ob)
    rr = random.Random(seed)
    for v in ob.data.vertices:
        k = 0.80 + 0.35 * rr.random()
        v.co.x *= k
        v.co.y *= k
        v.co.z *= k * squash
    ob.data.materials.append(M["daun"])
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def tree(name, base, h, crown, c, n_leaves=2600):
    bx, by = base
    lathe(name + "_Batang", [(0.18, 0), (0.13, h * 0.6), (0.09, h * 0.9)], (bx, by, 0), M["batang_kelapa"], c, seg=12)
    for k in range(5):
        dx, dy = R.uniform(-1, 1) * crown * 0.45, R.uniform(-1, 1) * crown * 0.45
        rad = crown * (0.55 + 0.25 * R.random())
        z = h * (0.82 + 0.18 * R.random())
        blob(f"{name}_Kanopi_Isi_{k}", rad * 0.82, (bx + dx, by + dy, z), c, seed=k + int(bx * 10))
        me = mesh_leaf_cluster(f"{name}_Kanopi_{k}", rad, n_leaves // 5, leaf=0.22, squash=0.75)
        place(me, f"{name}_Kanopi_{k}", (bx + dx, by + dy, z), c)


def landscape(c):
    box("SM_Landskap_Tanah_Rumput", -40, 40, -30, 50, -0.10, 0.0, M["rumput"], c)
    box("SM_Landskap_Kerikil_Bawah_Rumah", -XW - 0.45, XW + 0.45, -0.95, Y2 + 0.60, 0.0, 0.018, M["kerikil"], c)
    box("SM_Landskap_Batu_Hentian_Tangga", -0.95, 0.95, -1.40, -0.62, 0.0, 0.05, M["batu_laluan"], c)
    # laluan masuk: batu langkah dari pintu pagar ke tangga
    for i in range(12):
        y = -1.80 - i * 0.68
        x = 0.06 * math.sin(i * 1.3)
        box(f"SM_Landskap_Batu_Langkah_{i + 1:02d}", x - 0.40, x + 0.40, y - 0.24, y + 0.24, 0.0, 0.04, M["batu_laluan"], c)
    # batas tanaman hadapan (paku pakis, pandan hiasan, daun lebar) — rendah supaya fasad jelas
    fern = mesh_fern("ME_Paku_Pakis")
    pand = mesh_pandan("ME_Pandan_Hiasan")
    broad = mesh_broadleaf("ME_Keladi_Hiasan")
    for s in (-1, 1):
        box(f"SM_Landskap_Batas_Tanah_{'Kiri' if s < 0 else 'Kanan'}", *sorted((s * 1.55, s * (XW + 0.30))), -1.75, -0.95,
            0.0, 0.06, M["tanah"], c)
        for i in range(6):
            x = s * (1.75 + i * 0.47) + R.uniform(-0.08, 0.08)
            place(fern, f"SM_Landskap_Paku_Pakis_{s:+d}_{i}", (x, -1.35 + R.uniform(-0.15, 0.15), 0.05), c,
                  R.random() * 6.28, 0.75 + R.random() * 0.25)
        for x in (s * 1.95, s * 4.40):
            place(pand, f"SM_Landskap_Pandan_{s:+d}_{x:.1f}", (x, -1.05, 0.05), c, R.random() * 6.28, 0.9)
        place(broad, f"SM_Landskap_Keladi_Bucu_{s:+d}", (s * (XW + 0.05), -0.62, 0.0), c, R.random() * 6.28, 1.0)
        # pasu batu besar mengapit tangga (rujukan foto rumah kayu)
        lathe(f"SM_Landskap_Pasu_Batu_Tangga_{s:+d}", [(0.16, 0), (0.30, 0.25), (0.32, 0.45), (0.26, 0.62), (0.28, 0.66),
                                                     (0.24, 0.66)], (s * 1.45, -0.95, 0.0), M["pasu"], c, seg=28)
        place(pand, f"SM_Landskap_Pandan_Pasu_{s:+d}", (s * 1.45, -0.95, 0.55), c, R.random() * 6.28, 0.75)
        # tanaman sisi: jalur sempit antara dinding & petak parkir, dan di belakang petak
        for i in range(4):
            y = 0.5 + i * 0.95
            place(fern, f"SM_Landskap_Sisi_{s:+d}_{i}", (s * (XW + 0.32), y, 0.0), c, R.random() * 6.28, 0.55)
        place(broad, f"SM_Landskap_Sisi_{s:+d}_Belakang", (s * (XW + 1.2), Y1 + 0.9, 0.0), c, R.random() * 6.28, 1.0)
    # taman belakang (takuk antara dua bilik air — lebih sempit dalam Plan 2D Versi 1)
    box("SM_Taman_Belakang_Tanah", -XN + TB / 2, XN - TB / 2, YN + 0.45, Y2 + 0.5, 0.0, 0.03, M["tanah"], c)
    for i, (x, y, sc) in enumerate(((-0.42, 5.05, 0.55), (0.48, 5.35, 0.5), (-0.95, 6.15, 0.8), (1.25, 6.05, 0.7))):
        place(fern, f"SM_Taman_Belakang_Paku_Pakis_{i}", (x, y, 0.03), c, R.random() * 6.28, sc)
    bamboo("SM_Taman_Belakang_Buluh", (-1.5, 6.5), c, n=9)
    lathe("SM_Taman_Belakang_Tempayan_Air_Hujan", [(0.12, 0), (0.24, 0.18), (0.24, 0.36), (0.16, 0.50), (0.18, 0.53),
                                                    (0.15, 0.53)], (-0.43, YN + 0.68, 0.03), M["tempayan"], c, seg=28)
    lathe("SM_Taman_Belakang_Tempayan_Air", [(0.0, 0), (0.15, 0)], (-0.43, YN + 0.68, 0.53), M["air"], c, seg=20)
    for i in range(8):
        x, y = R.choice((R.uniform(-0.62, -0.25), R.uniform(0.40, 0.62))), R.uniform(YN + 0.5, Y2 + 0.3)
        r = R.uniform(0.05, 0.11)
        ob = lathe(f"SM_Taman_Belakang_Batu_Sungai_{i}", [(0, 0), (r, r * 0.3), (r * 0.8, r * 0.7), (0, r * 0.8)],
                   (x, y, 0.02), M["batu_sungai"], c, seg=12)
        ob.scale = (1.0, 0.7 + R.random() * 0.5, 1.0)
    # laluan batu langkah: kaki tangga belakang -> takuk -> halaman belakang -> tempat mandi
    pts = [(0.10, YN + 0.75), (0.14, YN + 1.25), (0.25, Y2 + 0.35), (0.80, Y2 + 0.90), (1.55, Y2 + 1.30),
           (2.40, Y2 + 1.55), (3.25, Y2 + 1.70), (4.05, Y2 + 1.78)]
    for i, (x, y) in enumerate(pts):
        box(f"SM_Landskap_Laluan_Belakang_Batu_{i + 1:02d}", x - 0.22, x + 0.22, y - 0.20, y + 0.20, 0.0, 0.04,
            M["batu_laluan"], c)
    # kelapa & pokok latar
    palm("SM_Landskap_Kelapa_1", (-7.2, 5.8), 8.5, 1.4, c)
    palm("SM_Landskap_Kelapa_2", (-11.5, 4.5), 7.6, 1.1, c)
    palm("SM_Landskap_Kelapa_3", (7.6, 6.5), 9.0, 1.2, c)
    palm("SM_Landskap_Kelapa_4", (4.5, 12.0), 8.0, 0.9, c)
    for i, (x, y, h, cr) in enumerate(((-3.0, 13.5, 6.5, 3.2), (2.0, 15.0, 7.5, 3.8), (-9.5, 11.0, 6.0, 3.0),
                                       (9.5, 12.5, 6.8, 3.4), (-14.0, 6.0, 7.0, 3.5), (14.0, 4.0, 6.0, 3.0),
                                       (-6.5, 18.0, 8.0, 4.0), (8.0, 19.0, 8.0, 4.0))):
        tree(f"SM_Landskap_Pokok_Latar_{i + 1}", (x, y), h, cr, c)
    # pagar hidup (renek) di belakang & sisi
    shrub = mesh_leaf_cluster("ME_Renek", 0.75, 900, leaf=0.14, squash=0.75)
    for i in range(16):
        x = -9.0 + i * 1.2
        place(shrub, f"SM_Landskap_Renek_Belakang_{i}", (x, 8.6 + R.uniform(-0.3, 0.3), 0.5), c, R.random() * 6.28,
              0.9 + R.random() * 0.4)
        blob(f"SM_Landskap_Renek_Belakang_Isi_{i}", 0.62, (x, 8.6, 0.5), c, seed=i)
    for i in range(6):
        for s in (-1, 1):
            place(shrub, f"SM_Landskap_Renek_Sisi_{s:+d}_{i}", (s * (8.8 + R.uniform(-0.3, 0.3)), -3.0 + i * 1.8, 0.5), c,
                  R.random() * 6.28, 0.9 + R.random() * 0.4)
    # lampu tiang rendah (bollard) di sepanjang laluan
    for i, y in enumerate((-3.0, -6.0)):
        for s in (-1, 1):
            nm = f"SM_Landskap_Lampu_Bollard_{s:+d}_{i + 1}"
            box(nm + "_Tiang", s * 0.70 - 0.04, s * 0.70 + 0.04, y - 0.04, y + 0.04, 0.0, 0.40, M["gangsa"], c)
            box(nm + "_Kepala", s * 0.70 - 0.055, s * 0.70 + 0.055, y - 0.055, y + 0.055, 0.40, 0.44, M["gangsa"], c)
            box(nm + "_Cahaya", s * 0.70 - 0.035, s * 0.70 + 0.035, y - 0.035, y + 0.035, 0.34, 0.40, M["lampu"], c)
