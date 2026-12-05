"""Pakej PDF A3 landskap: lakaran kefahaman + SS01–SS10 + soalan pemilik (daripada laporan .md)."""
import glob, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import annotate as A   # wrap, parse_md_table, draw_table, F

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P = os.path.join(ROOT, "ANJUNG_DANGAU_TERAPI")
PW, PH = 3508, 2480
INK, ACC, GREY = (25, 25, 25), (150, 62, 36), (110, 110, 110)

def page(title, sub):
    pg = Image.new("RGB", (PW, PH), "white"); d = ImageDraw.Draw(pg)
    d.rectangle([0, 0, PW, 150], fill=(36, 28, 24))
    d.text((70, 30), title, font=A.F(54, True), fill="white")
    d.text((72, 98), sub, font=A.F(30), fill=(240, 230, 212))
    d.line([(70, PH - 110), (PW - 70, PH - 110)], fill=INK, width=3)
    d.text((70, PH - 90), "ANJUNG DANGAU TERAPI · Kefahaman tapak Rev 0 · 05.12.2026 · DRAF UNTUK PENGESAHAN · NOT FOR CONSTRUCTION",
           font=A.F(26), fill=GREY)
    return pg, d

pages = [Image.open(os.path.join(P, "05_SITE_ANALYSIS", "Lakaran_Kefahaman_Tapak_v0.png")).convert("RGB")]
for f in sorted(glob.glob(os.path.join(P, "04_SITE_SCREENSHOTS", "SS*.png"))):
    pg, d = page("TANGKAPAN SKRIN TAPAK — " + os.path.basename(f)[:4],
                 "Kiri/kanan = dari jalan utama menghadap ke dalam · Kuning = TBC · sumber & timestamp dalam kapsyen")
    im = Image.open(f).convert("RGB"); im.thumbnail((PW - 160, PH - 330), Image.LANCZOS)
    pg.paste(im, ((PW - im.width) // 2, 180)); pages.append(pg)
md = os.path.join(P, "05_SITE_ANALYSIS", "Laporan_Analisis_Bahan_dan_Kefahaman_Tapak.md")
for hdr, rows_key, title in (("A", "# | Soalan", "SOALAN A — KRITIKAL (sebelum Pelan Tapak Sedia Ada)"),):
    pass
txt = open(md, encoding="utf-8").read()
sec = txt[txt.index("## 8. Soalan"):txt.index("## 9.")]
groups = sec.split("### ")[1:]
for g in groups:
    head = g.splitlines()[0].strip()
    tmp = os.path.join(P, "05_SITE_ANALYSIS", "_tmp.md"); open(tmp, "w", encoding="utf-8").write(g)
    rows = A.parse_md_table(tmp, "#"); os.remove(tmp)
    pg, d = page("SOALAN UNTUK PEMILIK — " + head, "Sila jawab mengikut nombor (S1, S2, …). Rujukan SS = tangkapan skrin dalam pakej ini.")
    cw = [0.05, 0.75, 0.20] if len(rows[0]) == 3 else [0.06, 0.94]
    A.draw_table(d, 90, 220, PW - 180, rows, cw, 1.0, fs=34)
    pages.append(pg)
out = os.path.join(P, "05_SITE_ANALYSIS", "Pakej_Kefahaman_Tapak_v0.pdf")
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300)
for i, pg in enumerate(pages[-3:]):
    pg.save(os.path.join(P, "05_SITE_ANALYSIS", f"Soalan_Pemilik_{'ABC'[i]}.png"))
print("PDF", len(pages), "halaman")
