"""Kamera bernama untuk semua pandangan (dikunci sebelum perincian geometri)."""
import math

import bpy
from mathutils import Vector

from adt_common import XW, Y1, Y2, ZF, ZW, ZR, XC

# nama: (jenis, lokasi, sasaran/rotasi, lensa atau ortho_scale, shift(x,y), resolusi, clip)
SEC_X = -2.80   # satah keratan A-A (melalui katil Bilik Urut 1, hadapan -> belakang)
PLAN_CUT = ZF + 1.20

CAMS = {
    "CAM_A_Luar_34_Hadapan": dict(kind="PERSP", loc=(-7.3, -9.4, 1.60), target=(0.45, 2.4, 1.60), lens=28,
                                  shift=(0.0, 0.12), res=(1920, 1280)),
    "CAM_B1_Dalam_Lobi": dict(kind="PERSP", loc=(0.30, 0.62, ZF + 1.45), target=(-0.15, 3.6, ZF + 1.45), lens=16,
                              shift=(0.0, -0.06), res=(1600, 1200)),
    "CAM_B2_Dalam_Bilik_Urut_1": dict(kind="PERSP", loc=(-1.40, 0.20, ZF + 1.55), target=(-3.60, 3.30, ZF + 1.55),
                                      lens=14, shift=(0.0, -0.04), res=(1600, 1200)),
    "CAM_C_Aksonometri_Potongan": dict(kind="ORTHO", loc=(-9.9, -12.0, 19.0), target=(1.1, 3.7, 0.6), scale=16.5,
                                       shift=(0, 0), res=(2400, 1800)),
    "CAM_D1_Pelan_Lantai": dict(kind="ORTHO", loc=(0.0, 3.0, 30.0), rot=(0, 0, 0), scale=16.2,
                                shift=(0, 0), res=(2400, 1800), clip=(30.0 - PLAN_CUT, 60.0)),
    "CAM_D2_Elevasi_Hadapan": dict(kind="ORTHO", loc=(1.2, -30.0, 2.95), rot=(math.pi / 2, 0, 0), scale=16.4,
                                   shift=(0, 0), res=(2400, 1200)),
    "CAM_D3_Elevasi_Sisi": dict(kind="ORTHO", loc=(30.0, 3.3, 2.50), rot=(math.pi / 2, 0, math.pi / 2), scale=12.8,
                                shift=(0, 0), res=(2400, 1200)),
    "CAM_D5_Elevasi_Kiri": dict(kind="ORTHO", loc=(-30.0, 3.3, 2.50), rot=(math.pi / 2, 0, -math.pi / 2), scale=12.8,
                                shift=(0, 0), res=(2400, 1200)),
    "CAM_D6_Elevasi_Belakang": dict(kind="ORTHO", loc=(1.2, 40.0, 2.95), rot=(math.pi / 2, 0, math.pi), scale=16.4,
                                    shift=(0, 0), res=(2400, 1200)),
    "CAM_D4_Keratan_A_A": dict(kind="ORTHO", loc=(30.0, 2.55, 2.10), rot=(math.pi / 2, 0, math.pi / 2), scale=10.4,
                               shift=(0, 0), res=(2400, 1200), clip=(30.0 - SEC_X - 0.001, 80.0)),
}


def look_rot(loc, target):
    d = Vector(target) - Vector(loc)
    return d.to_track_quat("-Z", "Y").to_euler()


def make_cameras(col):
    out = {}
    for name, s in CAMS.items():
        cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
        ob = bpy.data.objects.get(name)
        if ob is None:
            ob = bpy.data.objects.new(name, cd)
            col.objects.link(ob)
        ob.location = s["loc"]
        if "rot" in s:
            ob.rotation_euler = s["rot"]
        else:
            ob.rotation_euler = look_rot(s["loc"], s["target"])
        if s["kind"] == "ORTHO":
            cd.type = "ORTHO"
            cd.ortho_scale = s["scale"]
        else:
            cd.type = "PERSP"
            cd.lens = s["lens"]
            cd.sensor_width = 36
            cd.sensor_fit = "HORIZONTAL"
        cd.shift_x, cd.shift_y = s["shift"]
        c0, c1 = s.get("clip", (0.05, 200.0))
        cd.clip_start, cd.clip_end = c0, c1
        ob["resolusi"] = list(s["res"])
        out[name] = ob
    return out


def use_camera(scene, name):
    ob = bpy.data.objects[name]
    scene.camera = ob
    scene.render.resolution_x, scene.render.resolution_y = ob["resolusi"]
    return ob
