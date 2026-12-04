"""Render semua pandangan daripada model induk yang sama (blend/Anjung_Dangau_Terapi.blend).

  python render_views.py --preview [--views A1,B1,...]   -> renders/pratonton/  (sampel rendah, 50%)
  python render_views.py --final   [--views ...]         -> renders/_mentah/    (untuk dianotasi oleh annotate.py)

Pelan, keratan & aksonometri: Boolean SEMENTARA (tidak disimpan) memotong model induk dan
menutup permukaan potongan dengan bahan poché. Kedudukan label 3D -> 2D ditulis ke JSON.
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adt_common import *  # noqa
from adt_cameras import CAMS, SEC_X, PLAN_CUT, use_camera

BLEND = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi.blend")

BUILDING = ["COL_10_Struktur_Tiang_Rasuk", "COL_11_Lantai", "COL_20_Dinding", "COL_21_Bukaan_Tingkap_Bilah_Kerawang",
            "COL_22_Pintu", "COL_30_Bumbung", "COL_31_Papan_Tanda", "COL_32_Tangga_Pagar", "COL_33_Tempat_Mandi",
            "COL_40_Perabot_Lobi",
            "COL_41_Perabot_Bilik_Urut", "COL_42_Kelengkapan_Bilik_Air"]
LAND_NEAR = ("Kerikil", "Batu_Hentian", "Batu_Langkah", "Batas", "Paku", "Pandan", "Pasu", "Keladi", "Taman_Belakang",
             "Sisi", "Bollard", "Parking", "Kereta", "Jalan_Masuk", "Laluan_Belakang")

VIEWS = {
    "A1": dict(out="A1_Luar_Siang", scene="ADT_Siang", cam="CAM_A_Luar_34_Hadapan", samples=(24, 160), exp=0.0),
    "A2": dict(out="A2_Luar_Senja", scene="ADT_Senja", cam="CAM_A_Luar_34_Hadapan", samples=(24, 200), exp=0.9),
    "B1": dict(out="B1_Dalam_Lobi", scene="ADT_Siang", cam="CAM_B1_Dalam_Lobi", samples=(32, 224), exp=1.5,
               look="AgX - Base Contrast", wb=5400),
    "B2": dict(out="B2_Dalam_Bilik_Urut_1", scene="ADT_Siang", cam="CAM_B2_Dalam_Bilik_Urut_1", samples=(32, 224),
               exp=1.55, look="AgX - Base Contrast", wb=4800),
    "C": dict(out="C_Aksonometri_Potongan_Bumbung", scene="ADT_Siang", cam="CAM_C_Aksonometri_Potongan",
              samples=(16, 128), mode="axo"),
    "D1": dict(out="D1_Pelan_Lantai", scene="ADT_Siang", cam="CAM_D1_Pelan_Lantai", samples=(12, 64), mode="plan"),
    "D2": dict(out="D2_Elevasi_Hadapan", scene="ADT_Siang", cam="CAM_D2_Elevasi_Hadapan", samples=(12, 96), mode="elev"),
    "D3": dict(out="D3_Elevasi_Sisi", scene="ADT_Siang", cam="CAM_D3_Elevasi_Sisi", samples=(12, 96), mode="elev"),
    "D4": dict(out="D4_Keratan_A_A", scene="ADT_Siang", cam="CAM_D4_Keratan_A_A", samples=(12, 96), mode="section"),
}

# titik label (dunia) untuk anotasi
ANCHORS = {
    "Lobi": (0, 2.05, ZF), "Bilik Urut 1": (-XC, 1.65, ZF), "Bilik Urut 2": (XC, 1.65, ZF),
    "Bilik Air 1": (-XC, 4.55, ZBA), "Bilik Air 2": (XC, 4.55, ZBA), "Tangga": (0, 0.35, 0.45),
    "Taman belakang": (0, 5.1, 0.0), "Katil 1": (-2.78, 1.65, ZF + 0.66), "Katil 2": (2.78, 1.65, ZF + 0.66),
    "Tandas 1": (-2.75, Y2 - 0.45, ZBA + 0.4), "Tandas 2": (2.75, Y2 - 0.45, ZBA + 0.4),
    "Besen 1": (-3.65, Y2 - 0.3, ZBA + 0.85), "Besen 2": (3.65, Y2 - 0.3, ZBA + 0.85),
    "Mandi 1": (-1.45, 4.40, ZBA), "Mandi 2": (1.45, 4.40, ZBA),
    "Pintu Lobi-BU1": (-XL, 3.14, ZF + 1.0), "Pintu Lobi-BU2": (XL, 3.14, ZF + 1.0),
    "Pintu BU1-BA1": (-3.68, Y1, ZF + 1.0), "Pintu BU2-BA2": (3.68, Y1, ZF + 1.0),
    "Kaunter": (0.93, 1.65, ZF + 0.95), "Bangku": (-0.95, 1.8, ZF + 0.5), "Rak kasut": (-0.92, 0.47, ZF + 0.42),
    "Skrin privasi 1": (-1.70, 2.74, ZF + 1.2), "Langsir privasi 1": (-2.9, 2.82, ZF + 1.5),
    "Skrin privasi 2": (1.70, 2.74, ZF + 1.2), "Troli minyak 1": (-1.95, 0.37, ZF + 0.8),
    "Rak tuala 1": (-4.06, 1.55, ZF + 1.2), "Penyangkut 1": (-2.6, Y1 - 0.08, ZF + 1.6),
    "Tangga belakang": (0.0, 3.85, 0.45), "Tempat mandi": (TMX - 0.42, TMY + 0.38, 0.95),
    "Parking 1": (-(XW + PK_GAP + PK_W / 2), PK_Y1 - PK_L / 2, 0.03), "Parking 2": (XW + PK_GAP + PK_W / 2, PK_Y1 - PK_L / 2, 0.03),
    "Tangga BA1": (-3.68, Y1 + 0.35, 0.55), "Tangga BA2": (3.68, Y1 + 0.35, 0.55),
    "lbl_Lobi": (0.2, 2.5, ZF), "lbl_BU1": (-3.6, 2.2, ZF), "lbl_BU2": (3.6, 2.4, ZF),
    "lbl_BA1": (-3.2, 5.2, ZBA + 1.0), "lbl_BA2": (3.2, 5.2, ZBA + 1.0), "pusat": (0, 2.6, ZF),
}


def set_visibility(view, mode):
    for ob in bpy.data.objects:
        ob.hide_render = False
    for c in ("COL_90_Label_Ruang",):
        for ob in bpy.data.collections[c].all_objects:
            ob.hide_render = True
    land = bpy.data.collections["COL_50_Landskap"].all_objects
    for ob in land:   # kereta contoh: rujukan skala dalam pelan atas sahaja
        if "Kereta" in ob.name:
            ob.hide_render = mode != "plan"
    if mode == "plan":
        for c in ("COL_30_Bumbung", "COL_31_Papan_Tanda"):
            for ob in bpy.data.collections[c].all_objects:
                ob.hide_render = True
        for ob in land:
            ob.hide_render = not any(k in ob.name for k in ("Kerikil", "Batu_Hentian", "Batu_Langkah", "Pasu_Batu",
                                                            "Pandan_Pasu", "Taman_Belakang", "Bollard", "Parking",
                                                            "Kereta", "Jalan_Masuk", "Laluan_Belakang"))
        for ob in bpy.data.collections["COL_33_Tempat_Mandi"].all_objects:
            ob.hide_render = "_Bumbung" in ob.name
    elif mode == "axo":
        for c in ("COL_30_Bumbung", "COL_31_Papan_Tanda"):
            for ob in bpy.data.collections[c].all_objects:
                ob.hide_render = True
        for ob in land:
            ob.hide_render = not any(k in ob.name for k in LAND_NEAR) or "Renek" in ob.name or "Kereta" in ob.name
    if mode in ("elev", "section"):
        for ob in land:
            ob.hide_render = not any(k in ob.name for k in ("Kerikil", "Batu_Hentian", "Taman_Belakang_Tanah"))
    if mode == "section":
        for ob in land:
            if "Tanah_Rumput" in ob.name:
                ob.hide_render = False


def bbox_world(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def make_cutter(mn, mx):
    me = bpy.data.meshes.new("TMP_Pemotong")
    me.from_pydata(box_verts(mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2], (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2,
                             (mn[2] + mx[2]) / 2), [], BOX_F)
    me.materials.append(bpy.data.materials["MAT_Poche_Keratan"])
    ob = bpy.data.objects.new("TMP_Pemotong", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def apply_cut(axis, value, keep_below=True, cols=BUILDING + ["COL_50_Landskap"]):
    """Potong semua objek mesh yang melintasi satah (axis=value). Bahagian di atas/sebelah dibuang."""
    big = 200
    mn, mx = [-big, -big, -big], [big, big, big]
    mn[axis] = value
    names = []
    for cn in cols:
        for o in bpy.data.collections[cn].all_objects:
            if o.name not in names:
                names.append(o.name)
    cutter = make_cutter(mn, mx)
    mods = []
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.hide_render:
            continue
        if ob.type == "FONT":
            lo, hi = bbox_world(ob)
            if lo[axis] > value:
                ob.hide_render = True
            continue
        if ob.type != "MESH":
            continue
        lo, hi = bbox_world(ob)
        if lo[axis] >= value:
            ob.hide_render = True
        elif hi[axis] > value:
            closed = len(ob.data.polygons) >= 6 and all(p.loop_total == 4 for p in ob.data.polygons[:6]) \
                and not any(k in ob.name for k in ("Langsir", "Kerawang", "Daun", "Pelepah", "Paku", "Pandan",
                                                   "Keladi", "Renek", "Kanopi", "Skrin_Privasi_BU1_Anyaman",
                                                   "Skrin_Privasi_BU2_Anyaman")) or "Pintu" in ob.name
            if closed:
                m = ob.modifiers.new("TMP_Potong", "BOOLEAN")
                m.operation = "DIFFERENCE"
                m.object = cutter
                m.solver = "EXACT"
                m.use_self = True
                m.material_mode = "TRANSFER"
                mods.append((ob, m))
            else:
                # mesh terbuka: buang bahagian dengan BISECT tidak tersedia -> sembunyikan jika kebanyakannya di atas
                if (hi[axis] - value) > (value - lo[axis]):
                    ob.hide_render = True
    return cutter, mods


def project(scene, cam, pts):
    out = {}
    W = scene.render.resolution_x * scene.render.resolution_percentage / 100
    H = scene.render.resolution_y * scene.render.resolution_percentage / 100
    for k, p in pts.items():
        v = world_to_camera_view(scene, cam, Vector(p))
        out[k] = [v.x * W, (1 - v.y) * H, v.z]
    return out


def doors_info():
    d = {}
    for ob in bpy.data.objects:
        if ob.name.endswith("_Daun") and "engsel" in ob:
            d[ob.name] = dict(engsel=list(ob["engsel"]), lebar=ob["lebar"], rot=ob.rotation_euler.z)
    return d


def render(key, final):
    v = VIEWS[key]
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.data.scenes[v["scene"]]
    bpy.context.window_manager  # noqa
    mode = v.get("mode", "persp")
    set_visibility(key, mode)
    cam = use_camera(sc, v["cam"])
    sc.cycles.samples = v["samples"][1 if final else 0]
    sc.render.resolution_percentage = 100 if final else 50
    sc.view_settings.exposure = v.get("exp", 0.0)
    if "look" in v:
        sc.view_settings.look = v["look"]
    if "wb" in v:   # imbangan putih: cahaya 2700 K kekal hangat tetapi cadar/kain kelihatan krim, bukan jingga
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = v["wb"]
    if mode != "persp":
        sc.render.film_transparent = True
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = 0.0
        w = bpy.data.worlds["WLD_Lukisan_Putih"]
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.75 if mode != "axo" else 0.55
        sc.world = w
        sun = bpy.data.objects["LGT_Matahari_Siang"]
        sun.data.energy = 2.2 if mode != "axo" else 3.2
        if mode in ("elev", "section"):
            # matahari dari kiri-hadapan untuk bayang kedalaman yang konsisten
            pass
        # lampu dalaman tidak perlu bagi lukisan (kecuali aksonometri)
        if mode != "axo":
            for ob in bpy.data.collections["COL_70_Lampu_Dalaman"].all_objects:
                ob.hide_render = True
    cutter, mods = None, []
    if mode == "plan":
        cam.data.clip_start = 0.05
        cutter, mods = apply_cut(2, PLAN_CUT)
    elif mode == "axo":
        cutter, mods = apply_cut(2, ZF + 1.15, cols=BUILDING)
    elif mode == "section":
        cam.data.clip_start = 0.05
        cutter, mods = apply_cut(0, SEC_X)
    outdir = os.path.join(ROOT, "renders", "_mentah" if final else "pratonton")
    os.makedirs(outdir, exist_ok=True)
    fp = os.path.join(outdir, v["out"] + ("" if final else "_pratonton") + ".png")
    sc.render.filepath = fp
    if mode != "persp":
        sc.render.image_settings.color_mode = "RGBA"
    meta = dict(view=key, out=v["out"], cam=v["cam"], mode=mode, res=[sc.render.resolution_x * sc.render.resolution_percentage // 100,
                sc.render.resolution_y * sc.render.resolution_percentage // 100])
    if cam.data.type == "ORTHO":
        meta["px_per_m"] = meta["res"][0] / cam.data.ortho_scale
    pts = dict(ANCHORS)
    dims = {
        "d_x_-XW": (-XW, Y0, ZF), "d_x_-XL": (-XL, Y0, ZF), "d_x_XL": (XL, Y0, ZF), "d_x_XW": (XW, Y0, ZF),
        "d_y_0": (XW, Y0, ZF), "d_y_Y1": (XW, Y1, ZF), "d_y_Y2": (XW, Y2, ZF),
        "d_st_-": (-STW / 2, Y0, ZF), "d_st_+": (STW / 2, Y0, ZF),
        "lv_tanah": (0, Y0, 0.0), "lv_lantai": (0, Y0, ZF), "lv_dinding": (0, Y0, ZW), "lv_rabung": (0, Y0, ZR),
        "lv_penghubung": (0, Y0, LINK_TOP_F), "lv_ba": (0, Y0, ZBA),
        "sec_y0": (SEC_X, Y0, 0), "sec_y1": (SEC_X, Y1, 0), "sec_y2": (SEC_X, Y2, 0),
        "sec_cut_a": (SEC_X, -1.6, ZF), "sec_cut_b": (SEC_X, Y2 + 1.0, ZF),
        "papan_tanda": (0, LINK_Y0, 2.85), "bumbung_kiri": (-XC, 1.0, ZR), "bumbung_kanan": (XC, 1.0, ZR),
        "paip_turun_taman": (0.575, LINK_Y1 + 0.05, 1.2), "talang_kiri": (-XC - HW - OH_OUT, Y2, 2.9),
        "talang_kanan": (XC + HW + OH_OUT, Y2, 2.9),
    }
    pts.update(dims)
    for nm, dd in doors_info().items():
        h = dd["engsel"]
        pts["door_h_" + nm] = h
        a = dd["rot"]
        pts["door_t_" + nm] = (h[0] + math.cos(a) * dd["lebar"], h[1] + math.sin(a) * dd["lebar"], h[2])
        meta.setdefault("doors", {})[nm] = dd
    meta["pts"] = project(sc, cam, pts)
    # laluan pelanggan (titik dunia)
    path_pts = {
        "laluan_kiri": [(0.0, -2.4, ZF), (0.0, 0.2, ZF), (0.0, 1.2, ZF), (-0.45, 2.6, ZF), (-0.95, 3.14, ZF),
                        (-1.6, 3.18, ZF), (-3.0, 3.18, ZF), (-3.95, 3.0, ZF), (-3.95, 2.3, ZF), (-3.4, 1.8, ZF)],
        "laluan_kiri_ba": [(-3.95, 3.18, ZF), (-3.68, 3.9, ZBA), (-3.68, 4.35, ZBA)],
        "laluan_kanan": [(0.0, 1.2, ZF), (0.45, 2.6, ZF), (0.95, 3.14, ZF), (1.6, 3.18, ZF), (3.0, 3.18, ZF),
                         (3.95, 3.0, ZF), (3.95, 2.3, ZF), (3.4, 1.8, ZF)],
        "laluan_kanan_ba": [(3.95, 3.18, ZF), (3.68, 3.9, ZBA), (3.68, 4.35, ZBA)],
        "tanjakan_pilihan": [(1.35, -0.75, 0), (1.35, -5.35, 0), (3.55, -5.35, 0), (3.55, -0.75, 0)],
        "tanjakan_pemisah": [(2.45, -0.75, 0), (2.45, -4.35, 0)],
        "laluan_belakang": [(0.0, 1.2, ZF), (0.0, 2.6, ZF), (0.0, 3.3, ZF), (0.0, YN + 0.2, 0), (0.15, Y2 + 0.4, 0),
                            (0.9, Y2 + 0.95, 0), (2.4, Y2 + 1.55, 0), (TMX - 1.05, TMY - 0.45, 0)],
        "kereta_masuk_1": [(-(XW + PK_GAP + PK_W / 2), -6.8, 0), (-(XW + PK_GAP + PK_W / 2), PK_Y1 - 1.2, 0)],
        "kereta_masuk_2": [(XW + PK_GAP + PK_W / 2, -6.8, 0), (XW + PK_GAP + PK_W / 2, PK_Y1 - 1.2, 0)],
        "aliran_hujan_kiri": [(-XC - 0.5, 2.0, ZR), (-XC - HW - OH_OUT, 2.0, 2.9)],
        "aliran_hujan_kanan": [(XC + 0.5, 2.0, ZR), (XC + HW + OH_OUT, 2.0, 2.9)],
        "aliran_hujan_penghubung": [(0, 0.4, LINK_TOP_F), (0, LINK_Y1, LINK_TOP_B)],
    }
    DOORS = {"SM_Pintu_Lobi_BU1_Daun": (-90, -1), "SM_Pintu_Lobi_BU2_Daun": (-90, 1),
             "SM_Pintu_BU1_BA1_Daun": (0, -1), "SM_Pintu_BU2_BA2_Daun": (180, 1)}
    for nm, (base, sgn) in DOORS.items():
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        h, w = list(ob["engsel"]), ob["lebar"]
        arc = [(h[0] + w * math.cos(math.radians(base + sgn * a)), h[1] + w * math.sin(math.radians(base + sgn * a)), h[2])
               for a in range(0, 91, 6)]
        path_pts["pintu_arc_" + nm] = arc
        path_pts["pintu_daun_" + nm] = [tuple(h), arc[-1]]
    meta["paths"] = {k: [list(project(sc, cam, {i: p for i, p in enumerate(v2)})[i]) for i in range(len(v2))]
                     for k, v2 in path_pts.items()}
    with open(fp.replace(".png", ".json"), "w") as f:
        json.dump(meta, f, indent=1)
    if "--meta-only" not in sys.argv:
        bpy.ops.render.render(write_still=True, scene=sc.name)
    print("RENDER", key, fp)


if __name__ == "__main__":
    final = "--final" in sys.argv
    keys = list(VIEWS)
    if "--views" in sys.argv:
        keys = sys.argv[sys.argv.index("--views") + 1].split(",")
    for k in keys:
        render(k, final)
