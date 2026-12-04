"""Render walkthrough daripada blend/Anjung_Dangau_Terapi_Walkthrough.blend.

  --check        semak laluan kamera: ray-cast antara kedudukan berturutan (tembus dinding/perabot?)
  --storyboard   satu gambar pegun bagi setiap syot (bingkai kunci)
  --stills       render pegun untuk S05/S07 (aksonometri berbumbung, senja lampu padam, papan tanda)
  --frames       semua bingkai syot animasi (pratonton 720p: 1280x600 + jalur maklumat semasa suntingan)
  --shots S01,S03b   hadkan syot;  --q final  -> 1920x900 & sampel lebih tinggi (selepas kelulusan)
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt_shots import SHOTS, A  # noqa

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLEND = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi_Walkthrough.blend")
OUT = os.path.join(ROOT, "renders", "walkthrough")
FINAL = "--q" in sys.argv and sys.argv[sys.argv.index("--q") + 1] == "final"
RES = (1920, 900) if FINAL else (1280, 600)


def cam_of(s):
    return next(o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith(f"CAM_WT_{s['id']}_"))


def interp(pairs, f):
    pairs = sorted(pairs)
    if f <= pairs[0][0]:
        return pairs[0][1]
    for (f0, v0), (f1, v1) in zip(pairs[:-1], pairs[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / (f1 - f0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return pairs[-1][1]


def setup(sc, s, f, samples):
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = True
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    c = sc.cycles
    c.samples = samples
    c.use_adaptive_sampling = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 1
    c.transmission_bounces, c.transparent_max_bounces = 4, 10
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    vs = sc.view_settings
    vs.view_transform = "AgX"
    interior = s.get("wb") is not None
    vs.look = "AgX - Base Contrast" if interior else "AgX - Medium High Contrast"
    vs.exposure = interp(s["exp"], f) if "exp" in s else 0.0
    vs.use_white_balance = interior
    if interior:
        vs.white_balance_temperature = s["wb"]
    # syot dalaman: sembunyikan pokok latar jauh (tidak kelihatan melalui bukaan) untuk mempercepat render
    far = ("Pokok_Latar", "Kelapa", "Renek")
    for ob in bpy.data.objects:
        if ob.name.startswith("SM_Landskap_") and any(k in ob.name for k in far):
            ob.hide_render = interior and not s.get("bg", False)
    sc.camera = cam_of(s)
    sc.frame_set(f)


def meta(sc, cam, s, f):
    W, H = sc.render.resolution_x, sc.render.resolution_y
    mw = cam.matrix_world
    fwd = mw.to_3x3() @ Vector((0, 0, -1))
    m = dict(frame=f, shot=s["id"], cam=list(mw.translation), fwd=list(fwd), anchors={})
    keys = {k for cp in s.get("cap", []) for _, k in cp[4]}
    dg = bpy.context.evaluated_depsgraph_get()
    for k in keys:
        p = Vector(A[k])
        v = world_to_camera_view(sc, cam, p)
        # keterlihatan: ray-cast dari kamera ke anchor
        d = p - mw.translation
        hit, loc, *_ = sc.ray_cast(dg, mw.translation, d.normalized(), distance=d.length)
        vis = (not hit) or (loc - p).length < 0.5
        m["anchors"][k] = [v.x * W, (1 - v.y) * H, v.z, bool(vis)]
    return m


def render_frame(sc, s, f, path, samples):
    setup(sc, s, f, samples)
    sc.render.filepath = path
    m = meta(sc, sc.camera, s, f)
    bpy.ops.render.render(write_still=True, scene=sc.name)
    with open(path.replace(".png", ".json"), "w") as fh:
        json.dump(m, fh)


def check():
    sc = bpy.data.scenes["ADT_Siang"]
    dg = bpy.context.evaluated_depsgraph_get()
    rep = []
    for s in SHOTS:
        if s["scene"] == "still":
            continue
        cam = cam_of(s)
        prev = None
        worst = None
        for f in range(s["f0"], s["f1"] + 1):
            sc.frame_set(f)
            p = cam.matrix_world.translation.copy()
            # ruang bebas di sekeliling kamera (6 arah, 0.12 m)
            for dvec in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                hit, loc, n, i, ob, mx = sc.ray_cast(dg, p, Vector(dvec), distance=0.12)
                if hit:
                    worst = worst or f"bingkai {f}: terlalu dekat {ob.name}"
            if prev is not None:
                d = p - prev
                if d.length > 1e-5:
                    hit, loc, n, i, ob, mx = sc.ray_cast(dg, prev, d.normalized(), distance=d.length)
                    if hit:
                        rep.append(f"{s['id']}: TEMBUS {ob.name} pada bingkai {f}")
            prev = p
        rep.append(f"{s['id']}: {'OK' if not worst else worst}")
    txt = "\n".join(rep)
    print(txt)
    with open(os.path.join(OUT, "semakan_laluan_kamera.txt"), "w") as fh:
        fh.write(txt + "\n")


def stills():
    import render_views as rv
    os.makedirs(os.path.join(OUT, "pegun"), exist_ok=True)
    # 1) aksonometri BERBUMBUNG, pencahayaan sama seperti C (untuk resapan ke versi bumbung dibuang)
    sc = bpy.data.scenes["ADT_Siang"]
    rv.set_visibility("C", "axo")
    for c in ("COL_30_Bumbung", "COL_31_Papan_Tanda"):
        for ob in bpy.data.collections[c].all_objects:
            ob.hide_render = ob.name.startswith("LBL_")
    for ob in bpy.data.collections["COL_33_Tempat_Mandi"].all_objects:
        ob.hide_render = False
    rv.use_camera(sc, "CAM_C_Aksonometri_Potongan")
    sc.render.resolution_percentage = 100
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.view_settings.use_white_balance = False
    w = bpy.data.worlds["WLD_Lukisan_Putih"]
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    sc.world = w
    bpy.data.objects["LGT_Matahari_Siang"].data.energy = 3.2
    sc.render.filepath = os.path.join(OUT, "pegun", "S05_Aksonometri_Berbumbung.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    # 2) senja — lampu tangga, lobi & papan tanda PADAM (keadaan sebelum dinyalakan)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sn = bpy.data.scenes["ADT_Senja"]
    for ob in bpy.data.objects:
        ob.hide_render = False
    for ob in bpy.data.objects:
        if ob.name.startswith("LBL_"):
            ob.hide_render = True
    off = [o for o in bpy.data.objects if o.name.startswith(("LGT_Dalam_Lobi", "LGT_Senja_Lobi", "LGT_Senja_Papan",
                                                             "SM_Tangga_Lampu_LED", "SM_Lampu_Lobi"))]
    for o in off:
        o.hide_render = True
    sn.camera = bpy.data.objects["CAM_A_Luar_34_Hadapan"]
    sn.render.resolution_x, sn.render.resolution_y, sn.render.resolution_percentage = 1920, 1280, 100
    sn.cycles.samples = 96
    sn.view_settings.exposure = 0.9
    sn.render.filepath = os.path.join(OUT, "pegun", "S07_Senja_Lampu_Padam.png")
    bpy.ops.render.render(write_still=True, scene=sn.name)
    # 3) papan tanda dekat (senja, semua lampu menyala)
    for o in off:
        o.hide_render = False
    sn.camera = bpy.data.objects["CAM_WT_S07_Papan_Tanda_Senja"]
    sn.render.resolution_x, sn.render.resolution_y = RES
    sn.cycles.samples = 64
    sn.render.filepath = os.path.join(OUT, "pegun", "S07_Papan_Tanda_Senja.png")
    bpy.ops.render.render(write_still=True, scene=sn.name)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    only = None
    if "--shots" in sys.argv:
        only = set(sys.argv[sys.argv.index("--shots") + 1].split(","))
    if "--check" in sys.argv:
        check()
        return
    if "--stills" in sys.argv:
        stills()
        return
    if "--meta" in sys.argv:   # kira semula unjuran label sahaja (tanpa render) bagi bingkai sedia ada
        sc = bpy.data.scenes["ADT_Siang"]
        d = os.path.join(OUT, "frames_final_raw" if FINAL else "frames_raw")
        for s in SHOTS:
            if s["scene"] == "still":
                continue
            sc.camera = cam_of(s)
            sc.render.resolution_x, sc.render.resolution_y = RES
            sc.render.resolution_percentage = 100
            for f in range(s["f0"], s["f1"] + 1):
                p = os.path.join(d, f"{f:04d}.json")
                if os.path.exists(p):
                    sc.frame_set(f)
                    with open(p, "w") as fh:
                        json.dump(meta(sc, sc.camera, s, f), fh)
            sb = os.path.join(OUT, "storyboard_raw", f"{s['id']}.json")
            if os.path.exists(sb):
                f = json.load(open(sb))["frame"]
                sc.frame_set(f)
                with open(sb, "w") as fh:
                    json.dump(meta(sc, sc.camera, s, f), fh)
            print("META", s["id"], flush=True)
        return
    sc = bpy.data.scenes["ADT_Siang"]
    for ob in bpy.data.objects:
        if ob.name.startswith("LBL_"):
            ob.hide_render = True
    for s in SHOTS:
        if s["scene"] == "still" or (only and s["id"] not in only):
            continue
        if "--storyboard" in sys.argv:
            d = os.path.join(OUT, "storyboard_raw")
            os.makedirs(d, exist_ok=True)
            f = s["cap"][-1][0] + (s["cap"][-1][1] - s["cap"][-1][0]) // 2 if s["cap"] else (s["f0"] + s["f1"]) // 2
            render_frame(sc, s, f, os.path.join(d, f"{s['id']}.png"), 16)
            print("SB", s["id"], f, flush=True)
        if "--frames" in sys.argv:
            d = os.path.join(OUT, "frames_final_raw" if FINAL else "frames_raw")
            os.makedirs(d, exist_ok=True)
            step = 1 if FINAL else s["step"]
            fl = list(range(s["f0"], s["f1"] + 1, step))
            if fl[-1] != s["f1"]:
                fl.append(s["f1"])
            setup(sc, s, fl[0], 48 if FINAL else 6)      # sekali setiap syot (data berterusan kekal sah)
            for f in fl:
                p = os.path.join(d, f"{f:04d}.png")
                if os.path.exists(p) and os.path.exists(p.replace(".png", ".json")):
                    continue
                sc.frame_set(f)
                sc.view_settings.exposure = interp(s["exp"], f)
                sc.render.filepath = p
                m = meta(sc, sc.camera, s, f)
                bpy.ops.render.render(write_still=True, scene=sc.name)
                with open(p.replace(".png", ".json"), "w") as fh:
                    json.dump(m, fh)
            print("FR", s["id"], len(fl), flush=True)


if __name__ == "__main__":
    main()
