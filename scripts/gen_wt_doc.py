"""Jana docs/05_Walkthrough_Ringkasan_Produksi.md daripada wt_shots.py (sumber tunggal senarai syot)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wt_shots import SHOTS, FPS

def tc(f):
    s = (f - 1) / FPS
    return f"{int(s // 60):02d}:{s % 60:04.1f}"

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
L = open(os.path.join(ROOT, "docs", "05_Walkthrough_Ringkasan_Produksi_intro.md"), encoding="utf-8").read().rstrip() + "\n\n"
L += "## 4. Senarai syot (dijana daripada `scripts/wt_shots.py`)\n\n"
L += "| Syot | Masa | Segmen | Tajuk | Kamera / lensa | Render | Label (bahasa Melayu) |\n|---|---|---|---|---|---|---|\n"
for s in SHOTS:
    cam = f"`CAM_WT_{s['id']}` {s['lens']} mm" if s["scene"] != "still" else {"S05a": "`CAM_C` ortografik (+ versi berbumbung)", "S05b": "`CAM_D1` ortografik", "S07": "`CAM_A` + `CAM_WT_S07_Papan_Tanda`"}[s["id"]]
    rend = {0: "pegun + gerakan 2D", 1: "25 fps", 2: "12.5 fps → 25 fps"}[s["step"]]
    labs = "; ".join(t for cp in s.get("cap", []) for t, _ in cp[4]) or "—"
    L += f"| {s['id']} | {tc(s['f0'])}–{tc(s['f1'] + 1)} | {s['seg']} | {s['title']} | {cam} | {rend} | {labs} |\n"
open(os.path.join(ROOT, "docs", "05_Walkthrough_Ringkasan_Produksi.md"), "w", encoding="utf-8").write(L)
print("ok")
