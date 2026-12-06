"""Render elevasi gaya pelan rumah (4 arah) daripada model induk: laluan warna + laluan garisan Freestyle.

  python hp_render_elev.py [--views D2,D3,D5,D6]  -> renders/_mentah/HP_<view>_warna.png & HP_<view>_garis.png
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_views as rv  # noqa
from adt_cameras import use_camera  # noqa

OUT = os.path.join(rv.ROOT, "renders", "_mentah")
VIEWS = {"D2": "CAM_D2_Elevasi_Hadapan", "D6": "CAM_D6_Elevasi_Belakang",
         "D5": "CAM_D5_Elevasi_Kiri", "D3": "CAM_D3_Elevasi_Sisi"}
RES = 3600


def prep(cam_name):
    bpy.ops.wm.open_mainfile(filepath=rv.BLEND)
    sc = bpy.data.scenes["ADT_Siang"]
    rv.set_visibility("elev", "elev")
    for ob in bpy.data.collections["COL_70_Lampu_Dalaman"].all_objects:
        ob.hide_render = True
    for ob in bpy.data.objects:            # buang pokok/renek di sekitar tempat mandi & bangunan dalam elevasi
        if ob.name.startswith(("SM_Taman_Belakang_Buluh", "SM_Taman_Belakang_Paku", "SM_Landskap_Kereta")):
            ob.hide_render = True
    cam = use_camera(sc, cam_name)
    ar = cam["resolusi"][1] / cam["resolusi"][0]
    sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * ar)
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    w = bpy.data.worlds["WLD_Lukisan_Putih"]
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w
    bpy.data.objects["LGT_Matahari_Siang"].data.energy = 2.4
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    return sc


def main():
    keys = list(VIEWS)
    if "--views" in sys.argv:
        keys = sys.argv[sys.argv.index("--views") + 1].split(",")
    os.makedirs(OUT, exist_ok=True)
    for k in keys:
        sc = prep(VIEWS[k])
        sc.render.use_freestyle = False
        sc.render.filepath = os.path.join(OUT, f"HP_{k}_warna.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        # laluan garisan: semua bahan = emisi putih, Freestyle hitam
        m = bpy.data.materials.new("MAT_TMP_Putih")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (1, 1, 1, 1)
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(e.outputs[0], o.inputs[0])
        vl = sc.view_layers[0]
        vl.material_override = m
        sc.render.use_freestyle = True
        sc.render.line_thickness_mode = "ABSOLUTE"
        fs = vl.freestyle_settings
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new("LS")
        ls.select_by_visibility = True
        ls.select_silhouette = ls.select_border = ls.select_crease = True
        fs.crease_angle = 2.4
        ls.linestyle.color = (0, 0, 0)
        ls.linestyle.thickness = 2.6
        sc.cycles.samples = 4
        sc.cycles.use_denoising = False
        sc.render.filepath = os.path.join(OUT, f"HP_{k}_garis.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("RENDER", k, flush=True)


if __name__ == "__main__":
    main()
