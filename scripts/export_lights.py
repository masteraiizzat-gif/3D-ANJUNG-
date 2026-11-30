"""Eksport titik lampu dalaman (model induk) -> renders/_mentah/titik_lampu.json untuk helaian dalaman."""
import bpy, json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blend", "Anjung_Dangau_Terapi.blend"))
out = []
for ob in bpy.data.objects:
    if ob.type == "LIGHT" and ob.name.startswith("LGT_Dalam") and not ob.data.cycles.is_portal:
        out.append(dict(name=ob.name, type=ob.data.type, loc=list(ob.location), w=ob.data.energy))
for ob in bpy.data.objects:
    if ob.name.endswith("_Mentol") or ob.name.startswith("SM_Kipas_BU") and ob.name.endswith("_Motor"):
        out.append(dict(name=ob.name, type="FIXTURE", loc=list(ob.location), w=0))
json.dump(out, open(os.path.join(ROOT, "renders", "_mentah", "titik_lampu.json"), "w"), indent=1)
print(len(out))
