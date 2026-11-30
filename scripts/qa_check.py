"""QA: buka semula Anjung_Dangau_Terapi.blend dan semak tekstur, kamera, koleksi, papan tanda, bilangan ruang.
Tulis docs/04a_QA_Automatik.md
"""
import os
import sys

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLEND = os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
L = ["# QA Automatik — fail .blend dibuka semula", "", f"Fail: `blend/{os.path.basename(BLEND)}` "
     f"({os.path.getsize(BLEND) / 1e6:.1f} MB), Blender {bpy.app.version_string}", ""]
ok_all = True


def chk(cond, text):
    global ok_all
    ok_all &= bool(cond)
    L.append(f"- {'✅' if cond else '❌'} {text}")


L.append("## Unit & scene")
sc = bpy.data.scenes["ADT_Siang"]
chk(sc.unit_settings.system == "METRIC" and abs(sc.unit_settings.scale_length - 1) < 1e-6, "Unit metrik, skala 1.0 (meter)")
chk({"ADT_Siang", "ADT_Senja"} <= set(bpy.data.scenes.keys()), f"Scene: {', '.join(bpy.data.scenes.keys())}")
chk(bpy.data.scenes["ADT_Siang"].camera == bpy.data.scenes["ADT_Senja"].camera,
    "Kamera luar sama untuk siang & senja (CAM_A_Luar_34_Hadapan)")
L.append("")
L.append("## Tekstur (imej)")
imgs = [i for i in bpy.data.images if i.source == "FILE"]
for i in imgs:
    packed = i.packed_file is not None
    has = packed and i.size[0] > 0
    chk(packed and has, f"`{i.name}` dipakej={packed}, saiz={tuple(i.size)}")
L.append("")
L.append("## Kamera")
L.append("| Kamera | Jenis | Lensa / skala orto | Resolusi |")
L.append("|---|---|---|---|")
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
for o in sorted(cams, key=lambda o: o.name):
    cd = o.data
    lens = f"{cd.lens:.0f} mm" if cd.type == "PERSP" else f"orto {cd.ortho_scale:.1f} m"
    L.append(f"| `{o.name}` | {cd.type} | {lens} | {tuple(o.get('resolusi', []))} |")
need = ["CAM_A_Luar_34_Hadapan", "CAM_B1_Dalam_Lobi", "CAM_B2_Dalam_Bilik_Urut_1", "CAM_C_Aksonometri_Potongan",
        "CAM_D1_Pelan_Lantai", "CAM_D2_Elevasi_Hadapan", "CAM_D3_Elevasi_Sisi", "CAM_D4_Keratan_A_A"]
chk(all(n in bpy.data.objects for n in need), "Semua 8 kamera wujud dan bernama jelas")
chk(all(bpy.data.objects[n].data.type == "ORTHO" for n in need[3:]), "Pelan, elevasi, keratan & aksonometri = ortografik")
L.append("")
L.append("## Koleksi")
top = bpy.data.collections["COL_ANJUNG_DANGAU_TERAPI"]
for c in top.children:
    L.append(f"- `{c.name}` — {len(c.all_objects)} objek")
for req in ("COL_30_Bumbung", "COL_20_Dinding", "COL_11_Lantai", "COL_22_Pintu", "COL_40_Perabot_Lobi",
            "COL_41_Perabot_Bilik_Urut", "COL_42_Kelengkapan_Bilik_Air", "COL_50_Landskap"):
    chk(req in top.children and len(bpy.data.collections[req].all_objects) > 0, f"Koleksi {req} wujud & berisi")
L.append("")
L.append("## Kandungan reka bentuk")
sign = bpy.data.objects.get("TXT_Papan_Tanda_ANJUNG_DANGAU_TERAPI")
body = sign.data.body if sign else ""
chk(body.replace("\n", " ") == "ANJUNG DANGAU TERAPI", f"Ejaan papan tanda tepat: \"{body.replace(chr(10), ' / ')}\"")
names = [o.name for o in bpy.data.objects]
chk(sum(1 for n in names if n.startswith("SM_Bumbung_Sayap_") and n.endswith("_Perabung")) == 2, "Dua bumbung pelana (2 perabung)")
chk(sum(1 for n in names if n.endswith("_Katil_Urut_Tilam")) == 2, "Satu katil setiap bilik urut (2 katil)")
chk(sum(1 for n in names if n.startswith("SM_Pintu_") and n.endswith("_Daun")) == 4,
    "4 pintu: Lobi→BU1, Lobi→BU2, BU1→BA1, BU2→BA2")
chk(sum(1 for n in names if n.endswith("_Tandas_Tangki")) == 2 and sum(1 for n in names if n.endswith("_Besen_Seramik")) == 2
    and sum(1 for n in names if n.endswith("_Mandi_Skrin_Kaca")) == 2, "Setiap bilik air: tandas, besen, ruang mandi")
chk(all(f"LBL_{k}" in names for k in ("Lobi", "Bilik_Urut_1", "Bilik_Urut_2", "Bilik_Air_1", "Bilik_Air_2")),
    "Label 5 ruang (Lobi, Bilik Urut 1/2, Bilik Air 1/2) dalam COL_90_Label_Ruang")
chk("SM_Tangga_Anak_Tangga" in names and "SM_Tangga_Tapak_Batu" in names, "Tangga tengah + tapak batu")
missing = [m.name for m in bpy.data.materials if m.use_nodes and any(
    n.type == "TEX_IMAGE" and (n.image is None or (n.image.packed_file is None)) for n in m.node_tree.nodes)]
chk(not missing, "Semua nod tekstur imej merujuk imej yang dipakej" + (f" (bermasalah: {missing})" if missing else ""))
nm = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
L.append(f"- Jumlah objek: {len(bpy.data.objects)}, poligon mesh: {nm:,}, bahan: {len(bpy.data.materials)}")
L.append("")
L.append(f"**Keputusan automatik: {'LULUS' if ok_all else 'ADA ISU'}**")
open(os.path.join(ROOT, "docs", "04a_QA_Automatik.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
