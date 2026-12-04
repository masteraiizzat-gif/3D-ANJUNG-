"""FASA 2 — MODEL INDUK TERPERINCI ANJUNG DANGAU TERAPI.

Membina model induk tunggal (semua pandangan dirender daripada model yang sama), dua scene
(ADT_Siang, ADT_Senja) yang berkongsi koleksi yang sama, kamera bernama, dan memakej tekstur.

Jalankan:  <python-dengan-bpy> build_scene.py
Hasil:     blend/Anjung_Dangau_Terapi.blend
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adt_common import *  # noqa
from adt_cameras import make_cameras
import adt_materials
import adt_envelope as env
import adt_interior as itr
import adt_landscape as land
import adt_lighting as lit
import adt_site as site
import build_blockout as bo

FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_LABEL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def labels(c, font):
    m = mat_simple("MAT_Label_Teks_Hitam", (0.02, 0.02, 0.02), 0.6)
    L = {"LBL_Lobi": ("LOBI", (0, 2.05)), "LBL_Bilik_Urut_1": ("BILIK URUT 1", (-XC, 1.65)),
         "LBL_Bilik_Urut_2": ("BILIK URUT 2", (XC, 1.65)), "LBL_Bilik_Air_1": ("BILIK AIR 1", (-XC, 4.55)),
         "LBL_Bilik_Air_2": ("BILIK AIR 2", (XC, 4.55))}
    for k, (t, (x, y)) in L.items():
        ob = text_obj(k, t, 0.26, (x, y, ZF + 0.03), (0, 0, 0), m, c, font=font)
        ob.hide_render = True


def main():
    clear_scene()
    sc = bpy.context.scene
    sc.name = "ADT_Siang"
    bo.setup_units(sc)
    top = coll("COL_ANJUNG_DANGAU_TERAPI")
    C = {k: coll(k, top) for k in (
        "COL_00_Rujukan_PDF", "COL_01_Blockout", "COL_10_Struktur_Tiang_Rasuk", "COL_11_Lantai", "COL_20_Dinding",
        "COL_21_Bukaan_Tingkap_Bilah_Kerawang", "COL_22_Pintu", "COL_30_Bumbung", "COL_31_Papan_Tanda",
        "COL_32_Tangga_Pagar", "COL_33_Tempat_Mandi", "COL_40_Perabot_Lobi", "COL_41_Perabot_Bilik_Urut", "COL_42_Kelengkapan_Bilik_Air",
        "COL_50_Landskap", "COL_70_Lampu_Dalaman", "COL_71_Lampu_Luar_Senja", "COL_72_Matahari_Siang",
        "COL_80_Kamera", "COL_90_Label_Ruang")}
    # rujukan + blockout (disimpan, disembunyikan) supaya perbandingan boleh dibuat dalam fail yang sama
    bo.reference_planes(C["COL_00_Rujukan_PDF"])
    bo.blockout(C["COL_01_Blockout"])
    adt_materials.make_materials()
    font = bpy.data.fonts.load(FONT)
    font_l = bpy.data.fonts.load(FONT_LABEL)
    env.structure(C["COL_10_Struktur_Tiang_Rasuk"], C["COL_11_Lantai"])
    env.envelope(C["COL_20_Dinding"], C["COL_21_Bukaan_Tingkap_Bilah_Kerawang"], C["COL_22_Pintu"])
    for n, s in ((1, -1), (2, 1)):
        env.wing_roof(s, n, C["COL_30_Bumbung"])
    env.link_roof(C["COL_30_Bumbung"])
    env.signboard(C["COL_31_Papan_Tanda"], font)
    env.stair(C["COL_32_Tangga_Pagar"])
    env.back_stair(C["COL_32_Tangga_Pagar"])
    env.back_roofs(C["COL_30_Bumbung"])
    site.tempat_mandi(C["COL_33_Tempat_Mandi"])
    itr.interiors(C["COL_40_Perabot_Lobi"], C["COL_41_Perabot_Bilik_Urut"], C["COL_42_Kelengkapan_Bilik_Air"])
    land.landscape(C["COL_50_Landskap"])
    site.parking(C["COL_50_Landskap"])
    lit.lights(C["COL_72_Matahari_Siang"], C["COL_70_Lampu_Dalaman"], C["COL_71_Lampu_Luar_Senja"])
    make_cameras(C["COL_80_Kamera"])
    labels(C["COL_90_Label_Ruang"], font_l)
    # dunia & scene
    wd, wn, wl = lit.world_day(), lit.world_dusk(), lit.world_drawing()
    sc.world = wd
    lit.render_settings(sc)
    sc.camera = bpy.data.objects["CAM_A_Luar_34_Hadapan"]
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1280
    sn = bpy.data.scenes.new("ADT_Senja")
    sn.collection.children.link(top)
    sn.world = wn
    bo.setup_units(sn)
    lit.render_settings(sn)
    sn.camera = sc.camera
    sn.render.resolution_x, sn.render.resolution_y = 1920, 1280
    sn["catatan"] = "Scene senja berkongsi koleksi yang sama dengan ADT_Siang; hanya dunia & lampu berbeza."
    wl.use_fake_user = True

    def excl(scene, names):
        scene.view_layers[0].update()
        root = scene.view_layers[0].layer_collection.children["COL_ANJUNG_DANGAU_TERAPI"]
        for ch in root.children:
            ch.exclude = ch.name in names
    excl(sc, {"COL_71_Lampu_Luar_Senja", "COL_00_Rujukan_PDF", "COL_01_Blockout"})
    excl(sn, {"COL_72_Matahari_Siang", "COL_00_Rujukan_PDF", "COL_01_Blockout"})
    for ob in C["COL_90_Label_Ruang"].objects:
        ob.hide_viewport = False
    # maklumat ringkas dalam fail
    txt = bpy.data.texts.new("BACA_SAYA_ADT")
    txt.write(
        "ANJUNG DANGAU TERAPI — Konsep reka bentuk awal\n"
        "Unit: meter. Ukuran PDF dibaca tanpa unit dan ditafsir sebagai inci (x25.4 mm): ANGGARAN KONSEP, PERLU DISAHKAN.\n"
        "Scene ADT_Siang = cahaya siang; ADT_Senja = senja (kamera luar sama: CAM_A_Luar_34_Hadapan).\n"
        "Koleksi COL_01_Blockout & COL_00_Rujukan_PDF dikecualikan (exclude) — hidupkan untuk semakan.\n"
        "Pandangan keratan/pelan dirender dengan scripts/render_views.py (Boolean sementara pada model induk).\n")
    # pakej tekstur & fon dalam .blend
    out = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    nobj = len(bpy.data.objects)
    ntri = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"SIAP: {out}  objek={nobj}  poligon~{ntri}  imej={len(bpy.data.images)} (dipakej: "
          f"{sum(1 for i in bpy.data.images if i.packed_file)})")


if __name__ == "__main__":
    main()
