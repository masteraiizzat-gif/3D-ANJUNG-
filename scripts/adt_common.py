"""ANJUNG DANGAU TERAPI — modul bersama: ukuran konsep, koleksi, pembantu geometri & bahan.

Semua ukuran dalam METER (unit metrik Blender, skala 1.0).
Angka PDF dibaca tanpa unit; ditafsir sebagai inci (x 0.0254) -> "Anggaran konsep, perlu disahkan".
"""
import json
import math
import os

import bpy
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "textures")
REF = os.path.join(ROOT, "reference")

# ------------------------------------------------------------------ UKURAN (Anggaran konsep)
U = 0.0254                      # tafsiran unit PDF = inci  (PERLU DISAHKAN)
PDF = dict(lebar=338, sayap=120.83, sayap2=120, lobi=96.34, dlm_bilik=144, dlm_air=72,
           dlm_jumlah=216, tangga=48, aras_lantai=30, tinggi_dinding=94.62, rabung=162)

XW = PDF["lebar"] / 2 * U       # 4.2926  garis tengah dinding luar sayap
XL = PDF["lobi"] / 2 * U        # 1.2235  garis tengah dinding lobi / bilik urut
XC = (XW + XL) / 2              # 2.758   paksi rabung sayap
HW = (XW - XL) / 2              # 1.5345  separuh lebar sayap
Y0 = 0.0                        # garis hadapan
Y1 = PDF["dlm_bilik"] * U       # 3.6576  dinding bilik urut | bilik air
Y2 = PDF["dlm_jumlah"] * U      # 5.4864  dinding belakang
ZF = PDF["aras_lantai"] * U     # 0.762   aras lantai siap
ZW = ZF + PDF["tinggi_dinding"] * U   # 3.1653 atas dinding (alang)
ZR = PDF["rabung"] * U          # 4.1148  atas rabung
STW = PDF["tangga"] * U         # 1.2192  lebar tangga

ROOF_BUILD = 0.201              # tebal tegak susunan bumbung (genting+reng+anyaman+kasau)
PITCH = math.atan((ZR - (ZW + ROOF_BUILD)) / HW)   # ~26 darjah
TANP = math.tan(PITCH)
OH_FRONT, OH_OUT, OH_IN, OH_BACK = 0.75, 0.75, 0.15, 0.30

TW = 0.10                       # tebal dinding kayu
TB = 0.115                      # tebal dinding bata (zon basah)
ZBA = 0.30                      # aras lantai bilik air: binaan simen atas tapak (Plan 2D Versi 1), naik 3 anak tangga ke bilik urut
XN = 0.74                       # garis tengah dinding dalam bilik air (takuk belakang lebih sempit, Plan 2D Versi 1)
YN = 4.37                       # kaki tangga belakang / dasar takuk (anggaran daripada lakaran)

RISER = ZF / 5                  # 5 aras naik x 152 mm
TREAD = 0.27
LINK_TOP_F, LINK_TOP_B = 3.10, 3.04   # bumbung penghubung (cadangan)
LINK_X = XL - 0.20
LINK_Y0, LINK_Y1 = -0.30, Y1 + 0.02
YB0 = YN - 4 * TREAD            # 3.29: tangga belakang bermula di dalam lantai lobi (terbenam, 5 aras naik)
# Parkir (saiz kereta 2.5 x 5.0 m, kereta masuk lurus dari hadapan) & Tempat Mandi (pondok berasingan)
PK_W, PK_L, PK_GAP = 2.5, 5.0, 0.60
PK_Y1 = Y1                      # hujung belakang petak sejajar dengan belakang bilik urut
TMX, TMY, TM_HALF = 5.45, 7.25, 1.0   # pusat & separuh saiz pelantar tempat mandi (anjak ke belakang elak cucur)

def roof_top_z(d):
    """Aras permukaan atas genting pada jarak mendatar d dari paksi rabung."""
    return ZR - d * TANP


# ------------------------------------------------------------------ KOLEKSI
COLS = {}

def coll(name, parent=None):
    if name in bpy.data.collections:
        c = bpy.data.collections[name]
    else:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    COLS[name] = c
    return c


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights,
                bpy.data.cameras, bpy.data.images, bpy.data.node_groups):
        for b in list(blk):
            blk.remove(b)


# ------------------------------------------------------------------ GEOMETRI
def _link(ob, c, mat):
    c.objects.link(ob)
    if mat is not None:
        mats = mat if isinstance(mat, (list, tuple)) else [mat]
        for m in mats:
            ob.data.materials.append(m)
    return ob


def mesh_obj(name, verts, faces, mat, c, loc=(0, 0, 0), uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uvl.data[li].uv = uvs[vi]
    me.validate()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    return _link(ob, c, mat)


BOX_F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def box_verts(sx, sy, sz, cx=0, cy=0, cz=0):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    return [(cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz), (cx + hx, cy + hy, cz - hz),
            (cx - hx, cy + hy, cz - hz), (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
            (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)]


def box(name, x0, x1, y0, y1, z0, z1, mat, c):
    """Kotak paksi-sejajar dari had dunia. Asalan di tengah (koordinat objek = meter)."""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    return mesh_obj(name, box_verts(x1 - x0, y1 - y0, z1 - z0), BOX_F, mat, c, loc=(cx, cy, cz))


class MultiBox:
    """Kumpul banyak kotak (boleh berputar) ke dalam satu mesh."""

    def __init__(self):
        self.v, self.f = [], []

    def add(self, x0, x1, y0, y1, z0, z1):
        b = len(self.v)
        self.v += box_verts(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        self.f += [tuple(i + b for i in f) for f in BOX_F]

    def add_oriented(self, p0, p1, w, h, up=(0, 0, 1), roll=0.0):
        """Kotak sepanjang segmen p0->p1, lebar w, tinggi h."""
        p0, p1 = Vector(p0), Vector(p1)
        ax = p1 - p0
        L = ax.length
        if L < 1e-6:
            return
        xa = ax.normalized()
        upv = Vector(up)
        if abs(xa.dot(upv)) > 0.99:
            upv = Vector((0, 1, 0)) if abs(xa.y) < 0.9 else Vector((1, 0, 0))
        ya = upv.cross(xa).normalized()
        za = xa.cross(ya).normalized()
        if roll:
            R = Matrix.Rotation(roll, 3, xa)
            ya, za = R @ ya, R @ za
        mid = (p0 + p1) / 2
        b = len(self.v)
        for sx, sy, sz in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]:
            self.v.append(mid + xa * (sx * L / 2) + ya * (sy * w / 2) + za * (sz * h / 2))
        self.f += [tuple(i + b for i in f) for f in BOX_F]

    def build(self, name, mat, c):
        if not self.v:
            return None
        cen = sum((Vector(v) for v in self.v), Vector()) / len(self.v)
        vv = [Vector(v) - cen for v in self.v]
        return mesh_obj(name, vv, self.f, mat, c, loc=cen)


def prism_xz(name, poly, y0, y1, mat, c):
    """Ekstrud poligon (x,z) di sepanjang Y dari y0 ke y1."""
    n = len(poly)
    cx = sum(p[0] for p in poly) / n
    cz = sum(p[1] for p in poly) / n
    cy = (y0 + y1) / 2
    v = [(x - cx, y0 - cy, z - cz) for x, z in poly] + [(x - cx, y1 - cy, z - cz) for x, z in poly]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    return mesh_obj(name, v, f, mat, c, loc=(cx, cy, cz))


def prism_yz(name, poly, x0, x1, mat, c):
    """Ekstrud poligon (y,z) di sepanjang X."""
    n = len(poly)
    cy = sum(p[0] for p in poly) / n
    cz = sum(p[1] for p in poly) / n
    cx = (x0 + x1) / 2
    v = [(x0 - cx, y - cy, z - cz) for y, z in poly] + [(x1 - cx, y - cy, z - cz) for y, z in poly]
    f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
    for i in range(n):
        j = (i + 1) % n
        f.append((j, i, n + i, n + j))
    return mesh_obj(name, v, f, mat, c, loc=(cx, cy, cz))


def framed_slab(name, origin, xaxis, yaxis, L, y0, y1, t_below, mat, c):
    """Papak tempatan: X 0..L (arah cerun ke bawah), Y y0..y1, Z -t_below..0 (permukaan atas di Z=0).
    Asalan objek pada 'origin'; paksi tempatan = xaxis, yaxis, z = x cross y."""
    xa, ya = Vector(xaxis).normalized(), Vector(yaxis).normalized()
    za = xa.cross(ya).normalized()
    v = [(0, y0, -t_below), (L, y0, -t_below), (L, y1, -t_below), (0, y1, -t_below),
         (0, y0, 0), (L, y0, 0), (L, y1, 0), (0, y1, 0)]
    ob = mesh_obj(name, v, BOX_F, mat, c)
    M = Matrix((xa, ya, za)).transposed().to_4x4()
    M.translation = Vector(origin)
    ob.matrix_world = M
    return ob


def plane_uv(name, corners, mat, c):
    """Satah 4 bucu (dunia) dengan UV 0..1."""
    cen = sum((Vector(p) for p in corners), Vector()) / 4
    v = [Vector(p) - cen for p in corners]
    return mesh_obj(name, v, [(0, 1, 2, 3)], mat, c, loc=cen, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def add_bevel(ob, w=0.006, seg=1):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = w
    m.segments = seg
    m.limit_method = "ANGLE"
    return m


def text_obj(name, body, size, loc, rot, mat, c, font=None, extrude=0.0, align="CENTER", bevel=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = align
    cu.align_y = "CENTER"
    if font:
        cu.font = font
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    c.objects.link(ob)
    if mat is not None:
        cu.materials.append(mat)
    return ob


# ------------------------------------------------------------------ BAHAN
_SCALE = None


def tex_scale(fname):
    global _SCALE
    if _SCALE is None:
        with open(os.path.join(TEX, "SKALA_TEKSTUR.json")) as f:
            _SCALE = json.load(f)
    s = _SCALE[fname]
    return s["lebar_m"], s["tinggi_m"]


def load_img(fname, noncolor=False):
    p = os.path.join(TEX, fname)
    name = fname
    img = bpy.data.images.get(name) or bpy.data.images.load(p, check_existing=True)
    if noncolor:
        img.colorspace_settings.name = "Non-Color"
    return img


def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    return m, nt, out


def principled(nt, color=(0.8, 0.8, 0.8, 1), rough=0.5, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = color if len(color) == 4 else (*color, 1)
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    return b


def mat_simple(name, color, rough=0.5, metallic=0.0, **kw):
    m, nt, out = new_mat(name)
    b = principled(nt, color, rough, Metallic=metallic, **kw)
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*color[:3], 1)
    return m


def _mapping(nt, sx, sy, sz, rotz=0.0, coord="Object", uv=False):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (sx, sy, sz)
    mp.inputs["Rotation"].default_value = (0, 0, rotz)
    nt.links.new(tc.outputs["UV" if uv else coord], mp.inputs["Vector"])
    return mp


def mat_tex(name, bc, h=None, tint=(1, 1, 1), rough=0.5, bump=0.3, rotz=0.0, proj="BOX",
            stretch=(1.0, 1.0), sheen=0.0, coat=0.0, spec=0.5, uv=False, hue_var=0.0):
    """Bahan PBR dengan tekstur imej pada skala dunia sebenar (koordinat objek, unjuran kotak)."""
    m, nt, out = new_mat(name)
    rw, rh = tex_scale(bc)
    if uv:
        mp = _mapping(nt, 1, 1, 1, uv=True)
    else:
        sx, sy = 1.0 / (rw * stretch[0]), 1.0 / (rh * stretch[1])
        if abs(rotz) > 0.1:   # Mapping: skala dahulu, kemudian putaran -> tukar paksi skala
            sx, sy = sy, sx
        mp = _mapping(nt, sx, sy, sy, rotz)
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = load_img(bc)
    it.projection = proj if not uv else "FLAT"
    it.projection_blend = 0.15
    nt.links.new(mp.outputs[0], it.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(it.outputs[0], mix.inputs[6])
    col_out = mix.outputs[2]
    if hue_var > 0:
        # variasi rona per objek (Object Info random) supaya papan/komponen tidak seragam
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = 1 - hue_var
        mr.inputs[4].default_value = 1 + hue_var
        nt.links.new(oi.outputs["Random"], mr.inputs[0])
        nt.links.new(mr.outputs[0], hsv.inputs["Value"])
        nt.links.new(col_out, hsv.inputs["Color"])
        col_out = hsv.outputs[0]
    b = principled(nt, (1, 1, 1, 1), rough)
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
    nt.links.new(col_out, b.inputs["Base Color"])
    if h:
        ih = nt.nodes.new("ShaderNodeTexImage")
        ih.image = load_img(h, noncolor=True)
        ih.projection = proj if not uv else "FLAT"
        ih.projection_blend = 0.15
        nt.links.new(mp.outputs[0], ih.inputs[0])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.01
        nt.links.new(ih.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*[0.6 * t for t in tint], 1)
    return m


def mat_emit(name, color, strength):
    m, nt, out = new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def kelvin(k):
    """Anggaran warna RGB linear bagi suhu warna (K)."""
    t = k / 100.0
    if t <= 66:
        r = 255
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * ((t - 60) ** -0.1332047592)
        g = 288.1221695283 * ((t - 60) ** -0.0755148492)
        b = 255
    srgb = [max(0, min(255, x)) / 255 for x in (r, g, b)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb)
