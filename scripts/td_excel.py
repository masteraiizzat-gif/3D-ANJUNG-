"""Buku kerja Excel: jadual ukuran, jadual keluasan (dengan formula), percanggahan, QC."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from td_model import (AJ_D, EAVE, POST, FT, FT2_M2, schedule, ft, TE, TI, DW, BED, REF, W, H, A0, A1, A2, A3, A4, A5,
                      B1, B2, C0, C1, C2, C3, C4, C5, TM, ST_R, ST_L, RAMP, LOT_W, LOT_D,
                      SITE_X0, SITE_Y0, BAY, AISLE, SITE_ANG, SITE_CLR_L, SITE_FRONT, site_schedule,
                      FFL1, FFL2, WP, KERB, HEAD2, PITCH, OVH, AJ_PITCH, AJ_TOP, AJ_FFL, TILE_PER_M2, RIDGE,
                      OPEN_TYPES, FACES, elev_schedule)
from td_sheets import DISCREPANCIES, QC, OUT, PROJECT, CLIENT, PREPARED_FOR, DATE, REV, STATUS, REV_TAG

HDR = PatternFill("solid", fgColor="1F2F6E")
SUB = PatternFill("solid", fgColor="EDEDED")
RED = Font(color="D0021B")
B = Font(bold=True)
WH = Font(bold=True, color="FFFFFF")
thin = Side(style="thin", color="BBBBBB")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def head(ws, row, titles, widths=None):
    for i, t in enumerate(titles, 1):
        c = ws.cell(row=row, column=i, value=t)
        c.font, c.fill = WH, HDR
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BOX
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w


def title(ws, t):
    ws["A1"] = f"{PROJECT} – {t}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"Klien: {CLIENT} · Disediakan untuk: {PREPARED_FOR} · {REV} · {STATUS} · {DATE}"
    ws["A3"] = "Unit: Meter (Feet). 1 ft = 0.3048 m; 1 m = 3.280839895 ft; 1 ft² = 0.09290304 m². " \
               "Kiraan dari nilai penuh; paparan dibundar (m 3 t.p., luas 2 t.p.)."
    ws["A3"].font = Font(italic=True, size=9)


def main():
    rows, summ, (L1, L2) = schedule()
    wb = Workbook()

    # ---------------------------------------------------------- ukuran
    ws = wb.active
    ws.title = "Jadual_Ukuran"
    title(ws, "Jadual Ukuran & Penukaran")
    head(ws, 5, ["Kod", "Elemen / ukuran", "Nilai (ft)", "Nilai (m)", "Status", "Sumber / nota"],
         [8, 52, 12, 12, 16, 70])
    U = [
        ("U01", "Modul kubikel – lebar", 8, "DIBERI", "Proposal 1:12:55 '8 kaki × 10 kaki'"),
        ("U02", "Modul kubikel – dalam", 10, "DIBERI", "Proposal 1:12:55"),
        ("U03", "Zon terbuka Aras 1 (kafe/kaunter/produk/ref) – lebar", 24, "TERBITAN", "Nisbah lakaran ±23.5 ft"),
        ("U04", "Blok rawatan Aras 1 – 3 kubikel", 24, "TERBITAN", "3 × 8 ft"),
        ("U05", "Zon servis (tandas/stor) – lebar", 8, "TERBITAN", "Nisbah lakaran ±7.5–8 ft"),
        ("U06", "Zon kiri Aras 2 (tangga/sofa/ref) – lebar", 16, "TERBITAN", "Nisbah lakaran ±16 ft"),
        ("U07", "Blok rawatan Aras 2 – 4 kubikel", 32, "TERBITAN", "4 × 8 ft"),
        ("U08", "Blok bawah / atas – dalam (kubikel 10 + lorong 4)", 14, "TERBITAN", "Nisbah lakaran ±13.4–14.4 ft"),
        ("U09", "Lorong dalam blok rawatan", 4, "TERBITAN", "14 − 10"),
        ("U10", "Koridor tengah – lebar", 12, "TERBITAN", "Nisbah lakaran ±11–12 ft"),
        ("U11", "Kaunter pendaftaran (zon)", 7, "TERBITAN", "7 × 7 ft"),
        ("U12", "Ruang jualan produk (zon)", 7, "TERBITAN", "7 × 7 ft"),
        ("U13", "Kerusi refleksologi Aras 1 (zon) – lebar", 4, "TERBITAN", "zon 4 × 14 ft"),
        ("U14", "Tangga kanan – lebar", 5, "TERBITAN – TIDAK MENCUKUPI", "Lakaran ±5 × 7 ft; perlu reka bentuk"),
        ("U15", "Tangga kanan – panjang", 7, "TERBITAN – TIDAK MENCUKUPI", "Lakaran"),
        ("U16", "Tangga kiri Aras 2 – lebar × panjang", "8 × 9", "TERBITAN", "Tiada di lakaran Aras 1 – TBC"),
        ("U17", "Batas taman herba – lebar", 2, "DIBERI", "Proposal 1:39:51"),
        ("U18", "Panjang laluan tangga + landai", round((RAMP[3] - RAMP[1]) / FT, 4), "TERBITAN", "Lakaran ±18.9 ft"),
        ("U19", "Lebar lot", 95, "TBC", "Bahan tapak terdahulu; unit diandaikan kaki"),
        ("U20", "Panjang lot", 970, "TBC", "Bahan tapak terdahulu; unit diandaikan kaki"),
    ]
    r = 6
    for code, name, v, st, src in U:
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=v)
        if isinstance(v, (int, float)):
            ws.cell(row=r, column=4, value=f"=C{r}*0.3048").number_format = "0.000"
        else:
            ws.cell(row=r, column=4, value="2.438 × 2.743")
        c = ws.cell(row=r, column=5, value=st)
        if st != "DIBERI":
            c.font = RED if "TBC" in st or "TIDAK" in st else Font()
        ws.cell(row=r, column=6, value=src)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="ANDAIAN (meter → kaki)").font = B
    r += 1
    head(ws, r, ["Kod", "Elemen", "Nilai (m)", "Nilai (ft)", "Status", "Nota"])
    r += 1
    AND = [("A01", "Tebal dinding luar Aras 1", TE), ("A02", "Tebal sekatan dalaman", TI),
           ("A03", "Lebar pintu", DW), ("A04", "Katil urut – lebar", BED[0]), ("A05", "Katil urut – panjang", BED[1]),
           ("A06", "Kerusi refleksologi – lebar", REF[0]), ("A07", "Kerusi refleksologi – panjang", REF[1]),
           ("A08", "Lebar laluan tangga + landai", RAMP[2] - RAMP[0]), ("A09", "Petak kereta – lebar", BAY[0]),
           ("A10", "Petak kereta – panjang", BAY[1]), ("A11", "Lorong pemanduan", AISLE),
           ("A12", "Anjakan hadapan → bucu D1 (Rev. 03)", SITE_FRONT), ("A13", "Jarak sisi kiri min. (Rev. 03)", SITE_CLR_L),
           ("A14", "Dalam anjung belakang berbumbung (Rev. 02)", AJ_D), ("A15", "Unjuran cucur atap anjung", EAVE),
           ("A16", "Tiang anjung (segi empat)", POST)]
    for code, name, v in AND:
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=v).number_format = "0.000"
        ws.cell(row=r, column=4, value=f"=C{r}/0.3048").number_format = "0.00"
        ws.cell(row=r, column=5, value="ANDAIAN – TBC").font = RED
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="KESELURUHAN BANGUNAN (terbitan)").font = B
    r += 1
    head(ws, r, ["Kod", "Elemen", "Nilai (m)", "Nilai (ft)", "Status", "Kiraan"])
    r += 1
    for code, name, v, calc in [
        ("K01", "Lebar keseluruhan (muka luar)", W, "2×0.150 + 2×0.100 + (24+24+8) ft"),
        ("K02", "Dalam keseluruhan (muka luar)", H, "2×0.150 + 2×0.100 + (14+12+14) ft"),
    ]:
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=v).number_format = "0.000"
        ws.cell(row=r, column=4, value=f"=C{r}/0.3048").number_format = "0.00"
        ws.cell(row=r, column=5, value="TERBITAN")
        ws.cell(row=r, column=6, value=calc)
        r += 1

    # ---------------------------------------------------------- keluasan
    ws = wb.create_sheet("Jadual_Keluasan")
    title(ws, "Jadual Keluasan Ruang (luas bersih dalaman)")
    head(ws, 5, ["Bil.", "Kod", "Nama Ruang", "Panjang (m)", "Panjang (ft)", "Lebar (m)", "Lebar (ft)",
                 "Luas (m²)", "Luas (ft²)", "Status", "Nota"],
         [6, 7, 56, 12, 12, 12, 12, 12, 12, 14, 44])
    r = 6
    bil = 0
    lvl = None
    main_rows = {1: [], 2: []}
    aj_rows = []
    for row in rows:
        if row["level"] != lvl:
            lvl = row["level"]
            ws.cell(row=r, column=1, value=f"ARAS {lvl}").font = B
            for c_ in range(1, 12):
                ws.cell(row=r, column=c_).fill = SUB
            r += 1
        sub = row["kind"] == "subzon"
        if not sub:
            bil += 1
            ws.cell(row=r, column=1, value=bil)
            if row["kind"] == "anjung":
                aj_rows.append(r)
            else:
                main_rows[lvl].append(r)
        ws.cell(row=r, column=2, value=row["code"])
        ws.cell(row=r, column=3, value=row["name"].strip()).font = Font(italic=sub)
        if row["L"]:
            ws.cell(row=r, column=4, value=row["L"]).number_format = "0.000"
            ws.cell(row=r, column=5, value=f"=D{r}/0.3048").number_format = "0.00"
            ws.cell(row=r, column=6, value=row["W"]).number_format = "0.000"
            ws.cell(row=r, column=7, value=f"=F{r}/0.3048").number_format = "0.00"
            if row["code"] == "1.12":
                ws.cell(row=r, column=8, value=f"=D{r}*F{r}-{ST_R[2] - ST_R[0]:.6f}*{ST_R[3] - ST_R[1]:.6f}")
            else:
                ws.cell(row=r, column=8, value=f"=D{r}*F{r}")
        else:
            ws.cell(row=r, column=8, value=round(row["area"], 6))
        ws.cell(row=r, column=8).number_format = "0.00"
        ws.cell(row=r, column=9, value=f"=H{r}/0.09290304").number_format = "0.00"
        st = "T" if row["status"] == "TERBITAN" else "ANDAIAN–TBC"
        c = ws.cell(row=r, column=10, value=st)
        if "TBC" in st:
            c.font = RED
        ws.cell(row=r, column=11, value=row["note"])
        r += 1
    r += 1
    tot = {}
    for lv in (1, 2):
        refs = ",".join(f"H{x}" for x in main_rows[lv])
        ws.cell(row=r, column=3, value=f"JUMLAH RUANG ARAS {lv} (tanpa sub-zon)").font = B
        ws.cell(row=r, column=8, value=f"=SUM({refs})").number_format = "0.00"
        ws.cell(row=r, column=9, value=f"=H{r}/0.09290304").number_format = "0.00"
        tot[lv] = r
        r += 1
    ws.cell(row=r, column=3, value="JUMLAH ANJUNG BELAKANG BERBUMBUNG 1.13–1.15 (luar GFA) – ANDAIAN").font = RED
    ws.cell(row=r, column=8, value=f"=SUM({','.join(f'H{x}' for x in aj_rows)})").number_format = "0.00"
    ws.cell(row=r, column=9, value=f"=H{r}/0.09290304").number_format = "0.00"
    r += 1
    r += 1
    ws.cell(row=r, column=3, value="RINGKASAN").font = B
    r += 1
    land = LOT_W * LOT_D
    summary = [
        ("Keluasan tanah 95' × 970' – TBC", f"={LOT_W:.6f}*{LOT_D:.6f}", True),
        ("GFA setingkat (muka luar)", f"={W:.6f}*{H:.6f}", False),
        ("Jumlah GFA (2 aras)", f"=2*{W:.6f}*{H:.6f}", False),
        ("Luas dinding luar setingkat", round(summ["gfa"] - summ["internal"], 6), False),
        ("Luas dinding dalaman Aras 1", round(summ["wall_int1"], 6), False),
        ("Luas dinding dalaman Aras 2", round(summ["wall_int2"], 6), False),
        ("Luas bersih dalaman Aras 1", round(summ["net1"], 6), False),
        ("Luas bersih dalaman Aras 2", round(summ["net2"], 6), False),
        ("Sirkulasi Aras 1 (koridor bersih + bukaan pintu)", round(summ["circ1"], 6), False),
        ("Sirkulasi Aras 2 (ruang terbuka/laluan + bukaan pintu)", round(summ["circ2"], 6), False),
        ("Anjung belakang berbumbung (luar GFA) – ANDAIAN", f"={AJ_D:.6f}*{H:.6f}", True),
        ("Luas bumbung anjung termasuk cucur – ANDAIAN", f"=({AJ_D:.6f}+{EAVE:.6f})*{H:.6f}", True),
        ("Kawasan lot di luar bangunan – TBC", round(land - summ["gfa"], 6), True),
        *[(f"Tapak (ANDAIAN): {n.strip()}", round(a, 6), True) for n, a, st in site_schedule()[0]],
    ]
    for name, val, tb in summary:
        ws.cell(row=r, column=3, value=name).font = RED if tb else Font()
        if val is not None:
            ws.cell(row=r, column=8, value=val).number_format = "#,##0.00"
            ws.cell(row=r, column=9, value=f"=H{r}/0.09290304").number_format = "#,##0.00"
        else:
            ws.cell(row=r, column=8, value="TBC").font = RED
        r += 1
    r += 1
    ws.cell(row=r, column=3, value=f"Semakan tertutup Aras 1: Σ ruang + dinding + bukaan − dalaman = "
                                   f"{summ['check1']:.6f} m² ; Aras 2 = {summ['check2']:.6f} m²")
    ws.freeze_panes = "A6"

    # ---------------------------------------------------------- fasad & bumbung (Rev. 04)
    ws = wb.create_sheet("Fasad_Bumbung")
    title(ws, "Pandangan Sisi – Keluasan Fasad, Bukaan & Bumbung (ANDAIAN)")
    faces, counts, roof, levels = elev_schedule()
    head(ws, 5, ["Sisi", "Panjang dinding (m)", "Tinggi Aras 1 (m)", "Aras 1 kasar (m²)", "Bukaan (m²)",
                 "Aras 1 bersih (m²)", "Tinggi Aras 2 (m)", "Aras 2 kasar (m²)", "Tinggi kaca (m)", "Kaca (m²)",
                 "Frosted (m²)", "Kaca jernih (m²)", "Kerb+rasuk (m²)", "Tebar layar (m²)", "JUMLAH (m²)", "JUMLAH (ft²)"],
         [22, 12, 11, 12, 11, 12, 11, 12, 11, 11, 11, 12, 12, 12, 13, 13])
    hg = WP - FFL2 - KERB - HEAD2
    r0 = 6
    for i, f in enumerate(("H", "B", "KI", "KA")):
        d = faces[f]; r = r0 + i
        ws.cell(row=r, column=1, value=FACES[f][0])
        ws.cell(row=r, column=2, value=round(d["L"], 4))
        ws.cell(row=r, column=3, value=FFL2)
        ws.cell(row=r, column=4, value=f"=B{r}*C{r}")
        ws.cell(row=r, column=5, value=round(d["ops"], 4))
        ws.cell(row=r, column=6, value=f"=D{r}-E{r}")
        ws.cell(row=r, column=7, value=round(WP - FFL2, 4))
        ws.cell(row=r, column=8, value=f"=B{r}*G{r}")
        ws.cell(row=r, column=9, value=round(hg, 4))
        ws.cell(row=r, column=10, value=f"=B{r}*I{r}")
        ws.cell(row=r, column=11, value=round(d["frost"], 4))
        ws.cell(row=r, column=12, value=f"=J{r}-K{r}")
        ws.cell(row=r, column=13, value=f"=H{r}-J{r}")
        ws.cell(row=r, column=14, value=round(d["gable"], 4))
        ws.cell(row=r, column=15, value=f"=D{r}+H{r}+N{r}")
        ws.cell(row=r, column=16, value=f"=O{r}/{FT2_M2}")
    r = r0 + 4
    ws.cell(row=r, column=1, value="JUMLAH").font = B
    for c in range(4, 17):
        if c in (7, 9):
            continue
        L_ = get_column_letter(c)
        ws.cell(row=r, column=c, value=f"=SUM({L_}{r0}:{L_}{r0 + 3})").font = B
    for rr in range(r0, r + 1):
        for c in range(2, 17):
            ws.cell(row=rr, column=c).number_format = "0.000" if c in (2, 3, 7, 9) else "0.00"

    r += 3
    ws.cell(row=r, column=1, value="JADUAL BUKAAN (Aras 1) – ANDAIAN").font = B
    r += 1
    head_r = r
    for i, t in enumerate(["Kod", "Lebar (m)", "Tinggi (m)", "Ambang (m)", "Hadapan", "Belakang", "Kiri", "Kanan",
                           "Jumlah", "Luas seunit (m²)", "Luas jumlah (m²)", "Keterangan"], 1):
        c = ws.cell(row=r, column=i, value=t); c.font, c.fill = WH, HDR
    r += 1; rs = r
    for code in ("D1", "D7", "T1", "T2", "T3"):
        t = OPEN_TYPES[code]
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=t[0]); ws.cell(row=r, column=3, value=t[1])
        ws.cell(row=r, column=4, value=t[2])
        for j, f in enumerate(("H", "B", "KI", "KA")):
            ws.cell(row=r, column=5 + j, value=counts[code][f])
        ws.cell(row=r, column=9, value=f"=SUM(E{r}:H{r})")
        ws.cell(row=r, column=10, value=f"=B{r}*C{r}")
        ws.cell(row=r, column=11, value=f"=I{r}*J{r}")
        ws.cell(row=r, column=12, value=t[3])
        r += 1
    ws.cell(row=r, column=1, value="JUMLAH").font = B
    ws.cell(row=r, column=9, value=f"=SUM(I{rs}:I{r - 1})").font = B
    ws.cell(row=r, column=11, value=f"=SUM(K{rs}:K{r - 1})").font = B

    r += 3
    ws.cell(row=r, column=1, value="BUMBUNG & ARAS – ANDAIAN").font = B
    r += 1
    for i, t in enumerate(["Perkara", "Nilai", "Unit / formula"], 1):
        c = ws.cell(row=r, column=i, value=t); c.font, c.fill = WH, HDR
    r += 1
    q0 = r
    Q = [
        ("Lebar bangunan W (dinding ke dinding)", round(W, 4), "m"),
        ("Dalam bangunan H (dinding ke dinding)", round(H, 4), "m"),
        ("Cucur atap (overhang) semua sisi", OVH, "m"),
        ("Kecerunan bumbung utama", PITCH, "darjah"),
        ("Panjang cerun", f"=(B{q0 + 1}/2+B{q0 + 2})/COS(RADIANS(B{q0 + 3}))", "m = (H/2+cucur)/cos θ"),
        ("Panjang bumbung (selari perabung)", f"=B{q0}+2*B{q0 + 2}", "m = W + 2×cucur"),
        ("Luas cerun bumbung utama (2 cerun)", f"=2*B{q0 + 4}*B{q0 + 5}", "m²"),
        ("Luas pelan bumbung (unjuran)", f"=B{q0 + 5}*(B{q0 + 1}+2*B{q0 + 2})", "m²"),
        ("Kadar genting", TILE_PER_M2, "keping/m² (ANDAIAN)"),
        ("Anggaran genting bumbung utama", f"=ROUNDUP(B{q0 + 6}*B{q0 + 8},0)", "keping (tanpa pembaziran)"),
        ("Panjang perabung", f"=B{q0 + 5}", "m"),
        ("Panjang lisplang cucur (2 sisi)", f"=2*B{q0 + 5}", "m"),
        ("Panjang papan tebar layar (4)", f"=4*B{q0 + 4}", "m"),
        ("Bumbung anjung sengkuap – luas", round(roof["aj_area"], 4), f"m² (kecerunan {AJ_PITCH}°)"),
        ("Anggaran genting anjung", f"=ROUNDUP(B{q0 + 13}*B{q0 + 8},0)", "keping"),
        ("JUMLAH LUAS BUMBUNG (utama + anjung)", f"=B{q0 + 6}+B{q0 + 13}", "m²"),
    ]
    for (a_, v_, u_) in Q:
        ws.cell(row=r, column=1, value=a_); c = ws.cell(row=r, column=2, value=v_); c.number_format = "0.000"
        ws.cell(row=r, column=3, value=u_)
        r += 1
    ws.cell(row=r - 1, column=1).font = B
    r += 1
    for name, z in levels + [("Aras lantai anjung", AJ_FFL), ("Atas bumbung anjung (pada dinding)", AJ_TOP)]:
        ws.cell(row=r, column=1, value=name); c = ws.cell(row=r, column=2, value=round(z, 4)); c.number_format = "0.000"
        ws.cell(row=r, column=3, value="m dari aras tanah (±0.000) – ANDAIAN")
        r += 1
    ws.column_dimensions["A"].width = 40
    ws.freeze_panes = "A6"

    # ---------------------------------------------------------- percanggahan
    ws = wb.create_sheet("Percanggahan")
    title(ws, "Jadual Percanggahan")
    head(ws, 5, ["No.", "Perkara", "Bahan sumber / ditemui", "Tindakan dalam set ini", "Soalan / keputusan"],
         [6, 26, 70, 55, 50])
    for i, row in enumerate(DISCREPANCIES):
        for j, v in enumerate(row):
            c = ws.cell(row=6 + i, column=j + 1, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if j == 4:
                c.font = RED
    # ---------------------------------------------------------- QC
    ws = wb.create_sheet("QC")
    title(ws, "Senarai Semakan QC")
    head(ws, 5, ["Bil.", "Semakan", "Keputusan"], [6, 80, 30])
    for i, (a, b) in enumerate(QC):
        ws.cell(row=6 + i, column=1, value=i + 1)
        ws.cell(row=6 + i, column=2, value=a)
        c = ws.cell(row=6 + i, column=3, value=b)
        c.font = Font(bold=True, color="1D8A3A" if b == "LULUS" else "D0021B")

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"Jadual_Keluasan_ADT_{REV_TAG}.xlsx")
    wb.save(p)
    print(p)


if __name__ == "__main__":
    main()
