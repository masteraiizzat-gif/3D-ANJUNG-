"""FASA 1 — BLOCKOUT ANJUNG DANGAU TERAPI (archviz + blender-modeler).

Bina massa asas daripada pandangan atas, hadapan dan sisi PDF, dengan satah rujukan lakaran
diletakkan pada skala. Simpan blend/Anjung_Dangau_Terapi_blockout.blend dan render pratonton semakan.

Jalankan:  <python-dengan-bpy> build_blockout.py [--render]
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adt_common import *  # noqa
from adt_cameras import make_cameras, use_camera, CAMS


def setup_units(scene):
    us = scene.unit_settings
    us.system = "METRIC"
    us.length_unit = "METERS"
    us.scale_length = 1.0


def ref_plane(name, img_file, corners, c):
    img = bpy.data.images.load(os.path.join(REF, img_file), check_existing=True)
    m, nt, out = new_mat("MAT_Rujukan_" + name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = img
    nt.links.new(tc.outputs["UV"], it.inputs[0])
    e = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(it.outputs[0], e.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.45   # 45% lutsinar -> lakaran bertindih dengan model
    nt.links.new(e.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return plane_uv(name, corners, m, c)


def reference_planes(c):
    # PLAN (plan.png 1544x1256): dinding kiri px205=-XW, kanan px1475=+XW, belakang py185=Y2, hadapan py1035=0
    W, H = 1544, 1256
    sx = 2 * XW / (1475 - 205)
    sy = Y2 / (1035 - 185)
    X = lambda px: -XW + (px - 205) * sx
    Yy = lambda py: (1035 - py) * sy
    ref_plane("REF_Pelan_PDF", "lakaran_pelan_crop.png",
              [(X(0), Yy(H), 5.5), (X(W), Yy(H), 5.5), (X(W), Yy(0), 5.5), (X(0), Yy(0), 5.5)], c)
    # HADAPAN (front.png 1871x760): px395=-XW, px1668=+XW, tanah py693=0, rabung py50=ZR
    W, H = 1871, 760
    sx = 2 * XW / (1668 - 395)
    sz = ZR / (693 - 50)
    X = lambda px: -XW + (px - 395) * sx
    Z = lambda py: (693 - py) * sz
    yy = -6.0
    ref_plane("REF_Hadapan_PDF", "lakaran_hadapan_crop.png",
              [(X(0), yy, Z(H)), (X(W), yy, Z(H)), (X(W), yy, Z(0)), (X(0), yy, Z(0))], c)
    # SISI (side.png 1263x661): hadapan px190=y0, belakang px1020=Y2, tanah py590=0, lantai py468=ZF
    W, H = 1263, 661
    sy = Y2 / (1020 - 190)
    sz = ZF / (590 - 468)
    Yy = lambda px: (px - 190) * sy
    Z = lambda py: (590 - py) * sz
    xx = 8.0
    ref_plane("REF_Sisi_PDF", "lakaran_sisi_crop.png",
              [(xx, Yy(0), Z(H)), (xx, Yy(W), Z(H)), (xx, Yy(W), Z(0)), (xx, Yy(0), Z(0))], c)


def blockout(c):
    room_cols = {
        "Lobi": (0.95, 0.80, 0.45), "Bilik_Urut_1": (0.55, 0.75, 0.55), "Bilik_Urut_2": (0.55, 0.75, 0.55),
        "Bilik_Air_1": (0.45, 0.65, 0.90), "Bilik_Air_2": (0.45, 0.65, 0.90)}
    mats = {k: mat_simple("MAT_BO_" + k, v, 0.8) for k, v in room_cols.items()}
    m_roof = mat_simple("MAT_BO_Bumbung", (0.72, 0.32, 0.22), 0.7)
    m_wood = mat_simple("MAT_BO_Tiang", (0.35, 0.22, 0.12), 0.7)
    m_door = mat_simple("MAT_BO_Pintu", (0.85, 0.10, 0.10), 0.6)
    m_ground = mat_simple("MAT_BO_Tanah", (0.30, 0.42, 0.25), 0.9)
    box("BO_Tanah", -14, 14, -14, 16, -0.05, 0.0, m_ground, c)
    rooms = {
        "Bilik_Urut_1": (-XW, -XL, Y0, Y1, ZF), "Lobi": (-XL, XL, Y0, Y1, ZF), "Bilik_Urut_2": (XL, XW, Y0, Y1, ZF),
        "Bilik_Air_1": (-XW, -XL, Y1, Y2, ZBA), "Bilik_Air_2": (XL, XW, Y1, Y2, ZBA)}
    for k, (x0, x1, y0, y1, zf) in rooms.items():
        top = ZW if k != "Lobi" else LINK_TOP_F - 0.1
        box("BO_" + k, x0, x1, y0, y1, zf, top, mats[k], c)
    # tiang
    for x in (-XW, -XL, XL, XW):
        for y in (Y0, Y1, Y2):
            box(f"BO_Tiang_{x:+.1f}_{y:.1f}", x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0, ZF, m_wood, c)
    # bumbung pelana (prisma) x2
    for s, nm in ((-1, "Kiri"), (1, "Kanan")):
        xc = s * XC
        d_out, d_in = HW + OH_OUT, HW + OH_IN
        if s < 0:
            poly = [(xc - d_out, roof_top_z(d_out)), (xc + d_in, roof_top_z(d_in)), (xc, ZR)]
        else:
            poly = [(xc - d_in, roof_top_z(d_in)), (xc + d_out, roof_top_z(d_out)), (xc, ZR)]
        prism_xz("BO_Bumbung_Pelana_" + nm, poly, -OH_FRONT, Y2 + OH_BACK, m_roof, c)
    box("BO_Bumbung_Penghubung", -LINK_X, LINK_X, LINK_Y0, LINK_Y1, LINK_TOP_B - 0.1, LINK_TOP_F, m_roof, c)
    # tangga: tapak + 3 anak tangga terbenam
    box("BO_Tangga_Tapak", -XL, XL, -0.60, 0.0, 0, RISER, m_wood, c)
    for i in range(3):
        box(f"BO_Tangga_{i + 1}", -STW / 2, STW / 2, i * TREAD, (i + 1) * TREAD, 0, RISER * (i + 2), m_wood, c)
    # penanda pintu (merah)
    box("BO_Pintu_Lobi_BU1", -XL - 0.06, -XL + 0.06, 2.76, 3.52, ZF, ZF + 2.05, m_door, c)
    box("BO_Pintu_Lobi_BU2", XL - 0.06, XL + 0.06, 2.76, 3.52, ZF, ZF + 2.05, m_door, c)
    box("BO_Pintu_BU1_BA1", -4.05, -3.30, Y1 - 0.06, Y1 + 0.06, ZF, ZF + 2.0, m_door, c)
    box("BO_Pintu_BU2_BA2", 3.30, 4.05, Y1 - 0.06, Y1 + 0.06, ZF, ZF + 2.0, m_door, c)


def main(render=False):
    clear_scene()
    sc = bpy.context.scene
    sc.name = "ADT_Blockout"
    setup_units(sc)
    top = coll("COL_ANJUNG_DANGAU_TERAPI")
    c_ref = coll("COL_00_Rujukan_PDF", top)
    c_bo = coll("COL_01_Blockout", top)
    c_cam = coll("COL_80_Kamera", top)
    reference_planes(c_ref)
    blockout(c_bo)
    make_cameras(c_cam)
    w = bpy.data.worlds.new("WLD_Blockout")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sc.world = w
    sun = bpy.data.lights.new("LGT_Blockout_Sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("LGT_Blockout_Sun", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(-30))
    c_bo.objects.link(so)
    os.makedirs(os.path.join(ROOT, "blend"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi_blockout.blend"))
    print("blockout disimpan")
    if render:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 12
        sc.cycles.use_denoising = True
        sc.render.resolution_percentage = 40
        sc.view_settings.view_transform = "Standard"
        outdir = os.path.join(ROOT, "renders", "pratonton")
        os.makedirs(outdir, exist_ok=True)
        hide = {"CAM_D1_Pelan_Lantai": ["REF_Hadapan_PDF", "REF_Sisi_PDF", "BO_Bumbung_Pelana_Kiri", "BO_Bumbung_Pelana_Kanan", "BO_Bumbung_Penghubung", "BO_Tanah"],
                "CAM_D2_Elevasi_Hadapan": ["REF_Sisi_PDF", "REF_Pelan_PDF"],
                "CAM_D3_Elevasi_Sisi": ["REF_Hadapan_PDF", "REF_Pelan_PDF"],
                "CAM_A_Luar_34_Hadapan": ["REF_Hadapan_PDF", "REF_Sisi_PDF", "REF_Pelan_PDF"],
                "CAM_C_Aksonometri_Potongan": ["REF_Hadapan_PDF", "REF_Sisi_PDF", "BO_Bumbung_Pelana_Kiri", "BO_Bumbung_Pelana_Kanan", "BO_Bumbung_Penghubung"]}
        for cam, hid in hide.items():
            for ob in bpy.data.objects:
                ob.hide_render = ob.name in hid
            use_camera(sc, cam)
            cd = bpy.data.objects[cam].data
            keep = (cd.clip_start, cd.clip_end)
            cd.clip_start, cd.clip_end = 0.05, 200
            if cam in ("CAM_D2_Elevasi_Hadapan", "CAM_D3_Elevasi_Sisi"):
                # letak satah rujukan di belakang model supaya boleh dibandingkan bertindih
                pass
            sc.render.filepath = os.path.join(outdir, f"BO_{cam}.png")
            bpy.ops.render.render(write_still=True)
            cd.clip_start, cd.clip_end = keep
        for ob in bpy.data.objects:
            ob.hide_render = False


if __name__ == "__main__":
    main(render="--render" in sys.argv)
