"""Bina SALINAN .blend untuk walkthrough: kamera beranimasi (Track To + sasaran), penanda syot terikat kamera,
pintu dibuka untuk laluan kamera, lampu dalaman diterangkan untuk penilaian warna. Model induk tidak diubah.

  python build_walkthrough.py  ->  blend/Anjung_Dangau_Terapi_Walkthrough.blend
"""
import math
import os
import shutil
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt_shots import SHOTS, FPS, TOTAL  # noqa
from adt_common import kelvin  # noqa

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi.blend")
DST = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi_Walkthrough.blend")

DOORS = {  # sudut daun (darjah, putaran Z) untuk walkthrough — pintu terbuka luas supaya kamera melalui bukaan sebenar
    "SM_Pintu_Lobi_BU1_Daun": -90 - 92, "SM_Pintu_Lobi_BU2_Daun": -90 + 92,
    "SM_Pintu_BU1_BA1_Daun": 0 - 85, "SM_Pintu_BU2_BA2_Daun": 180 + 85,
}


def main():
    shutil.copyfile(SRC, DST)
    bpy.ops.wm.open_mainfile(filepath=DST)
    sc = bpy.data.scenes["ADT_Siang"]
    for nm, ang in DOORS.items():
        bpy.data.objects[nm].rotation_euler.z = math.radians(ang)
    for ob in bpy.data.collections["COL_70_Lampu_Dalaman"].all_objects:
        if ob.type == "LIGHT" and not ob.data.cycles.is_portal:
            ob.data.energy *= 1.8
            ob.data.color = kelvin(3300)   # lebih neutral untuk menilai warna & tekstur kemasan
    for s in (sc, bpy.data.scenes["ADT_Senja"]):
        s.render.fps = FPS
        s.frame_start, s.frame_end = 1, TOTAL
        s.render.resolution_x, s.render.resolution_y = 1280, 600
    top = bpy.data.collections["COL_ANJUNG_DANGAU_TERAPI"]
    col = bpy.data.collections.new("COL_81_Kamera_Walkthrough")
    top.children.link(col)
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    for s in SHOTS:
        if s["scene"] == "still":
            cam = {"S05a": "CAM_C_Aksonometri_Potongan", "S05b": "CAM_D1_Pelan_Lantai",
                   "S07": "CAM_A_Luar_34_Hadapan"}[s["id"]]
            mk = sc.timeline_markers.new(f"{s['id']} {s['title']}", frame=s["f0"])
            mk.camera = bpy.data.objects[cam]
            continue
        slug = s["title"].replace(" ", "_").replace("—", "").replace("&", "dan").replace("(", "").replace(")", "")
        cd = bpy.data.cameras.new(f"CAM_WT_{s['id']}")
        cd.lens = s["lens"]
        cd.sensor_width = 36
        cd.sensor_fit = "HORIZONTAL"
        cd.clip_start = 0.03
        cd.shift_y = s.get("shift", 0.0)   # lens shift: garis menegak kekal lurus
        cam = bpy.data.objects.new(f"CAM_WT_{s['id']}_{slug}"[:60], cd)
        tgt = bpy.data.objects.new(f"EMPTY_CamTarget_{s['id']}", None)
        tgt.empty_display_size = 0.15
        col.objects.link(cam)
        col.objects.link(tgt)
        con = cam.constraints.new("TRACK_TO")
        con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"
        for f, p, t in s["keys"]:
            cam.location = p
            cam.keyframe_insert("location", frame=f)
            tgt.location = t
            tgt.keyframe_insert("location", frame=f)
        for ob in (cam, tgt):
            for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        cam["syot"] = s["id"]
        cam["penerangan"] = s["desc"]
        mk = sc.timeline_markers.new(f"{s['id']} {s['title']}", frame=s["f0"])
        mk.camera = cam
    # kamera dekat papan tanda (senja) untuk penutup
    cd = bpy.data.cameras.new("CAM_WT_S07_Papan_Tanda")
    cd.lens = 45
    cd.sensor_fit = "HORIZONTAL"
    cam = bpy.data.objects.new("CAM_WT_S07_Papan_Tanda_Senja", cd)
    cam.location = (0.0, -4.2, 1.55)
    from mathutils import Vector
    cam.rotation_euler = (Vector((0.0, -0.3, 2.45)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(cam)
    sc.camera = bpy.data.objects[[o.name for o in col.objects if o.name.startswith("CAM_WT_S01")][0]]
    sc.frame_set(1)
    txt = bpy.data.texts.new("NOTA_WALKTHROUGH")
    txt.write("Walkthrough 80 s @ 25 fps (1–2000). Penanda (marker) pada garis masa menukar kamera ikut syot.\n"
              "S05 (pelan/aksonometri) & S07 (senja) disunting daripada render pegun CAM_C, CAM_D1, CAM_A & "
              "CAM_WT_S07_Papan_Tanda.\nPintu dibuka luas dalam salinan ini sahaja; lampu dalaman x1.8 pada 3300 K.\n"
              "Render: scripts/render_walkthrough.py; suntingan & label: scripts/compose_walkthrough.py.\n")
    bpy.ops.wm.save_as_mainfile(filepath=DST, compress=True)
    print("SIAP", DST, len(col.objects), "objek kamera/sasaran")


if __name__ == "__main__":
    main()
