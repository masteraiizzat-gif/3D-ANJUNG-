"""
ANJUNG DANGAU TERAPI - Pelan Teknikal 2D (Rev. 01) : MODEL GEOMETRI & KUANTITI
==============================================================================
Sumber (Google Drive folder 1tCJJN8TkZ-X04X-Tcfr-oBU8UKVqoxUZ):
  * "Plan Anjung.pdf"  - lakaran tangan 1 halaman (CamScanner), ARAS 1 & ARAS 2,
                          TIADA sebarang angka ukuran. Imej diputar 180 darjah.
  * "Proposal_Anjung_Dangau_Terapi.docx" - minit/proposal mesyuarat 10.12.2026.
      - "Saiz bilik: 8 kaki x 10 kaki bagi satu bilik dianggap selesa" (1:12:55)
      - "Pelan diukur dalam meter, dengan ukuran kaki dalam kurungan" (1:13:21)

KAEDAH (semua ukuran = TERBITAN, perlu pengesahan):
  Satu-satunya ukuran bertulis ialah modul kubikel 8' x 10' (ruang bersih).
  Susun atur lakaran dikekalkan (topologi, urutan ruang, bilangan katil);
  saiz setiap zon diterbitkan daripada nisbah lakaran dan dibundarkan kepada
  kaki penuh supaya selaras dengan modul 8' x 10'. Tebal dinding ialah
  ANDAIAN (TBC). Tiada ukuran direka sebagai 'disahkan'.

Unit: model dalam METER. 1 ft = 0.3048 m (tepat). Kira daripada nilai penuh,
bundar hanya semasa paparan (m 3 t.p., ft 2 t.p. jika bukan bulat, luas 2 t.p.).
"""
import math
from dataclasses import dataclass, field

FT = 0.3048                 # m / ft (tepat)
M2FT = 1 / FT               # 3.280839895...
FT2_M2 = 0.09290304         # m2 / ft2 (tepat)


def ft(v):
    return v * FT


# --------------------------------------------------------------------- format
def f_ft(m):
    v = m / FT
    if abs(v - round(v)) < 0.005:
        return f"{int(round(v))} ft"
    return f"{v:.2f} ft"


def f_len(m, unit=False):
    """'7.315 (24 ft)'  -  meter 3 t.p., kaki dalam kurungan."""
    return f"{m:.3f}{' m' if unit else ''} ({f_ft(m)})"


def f_area(a_m2):
    a_ft = a_m2 / FT2_M2
    return f"{a_m2:.2f} m² ({a_ft:.2f} ft²)"


# ------------------------------------------------------------ status ukuran
TERBITAN = "TERBITAN"       # diterbitkan daripada lakaran + modul 8'x10'
DIBERI = "DIBERI"           # dinyatakan dalam bahan sumber
ANDAIAN = "ANDAIAN-TBC"     # andaian penyedia, perlu pengesahan
TBC = "TBC"

# ------------------------------------------------------------- andaian asas
TE = 0.150      # tebal dinding luar Aras 1 (bata/konkrit)      - ANDAIAN TBC
TI = 0.100      # tebal dinding sekatan dalaman                 - ANDAIAN TBC
DW = 0.900      # lebar bukaan pintu (OKU-mesra)                - ANDAIAN TBC
BED = (0.700, 1.850)    # katil urut tipikal (L x P)             - ANDAIAN TBC
REF = (0.750, 1.700)    # kerusi refleksologi tipikal            - ANDAIAN TBC

# ------------------------------------------------- grid (muka dalam dinding)
# Paksi-x: kiri (sisi kafe luar) -> kanan (sisi servis/belakang)
# Paksi-y: bawah (sisi PINTU masuk) -> atas
A0 = TE
A1 = A0 + ft(24)        # zon terbuka Aras 1 (kaunter/produk/ref/kafe) 24'
A2 = A1 + TI
A3 = A2 + ft(24)        # 3 kubikel x 8' (Aras 1)
A4 = A3 + TI
A5 = A4 + ft(8)         # zon servis 8' (tandas / stor kabinet)
W = A5 + TE             # lebar keseluruhan bangunan

B1 = A0 + ft(16)        # Aras 2: zon kiri 16' (tangga/sofa/ref)
B2 = B1 + TI            # 4 kubikel x 8' -> berakhir di A3 (sama)
assert abs((B2 + ft(32)) - A3) < 1e-9

C0 = TE
C1 = C0 + ft(14)        # blok bawah 14' (kubikel 10' + lorong 4')
C2 = C1 + TI
C3 = C2 + ft(12)        # koridor tengah 12'
C4 = C3 + TI
C5 = C4 + ft(14)        # blok atas 14' (kubikel 10' + lorong 4')
H = C5 + TE             # dalam keseluruhan bangunan

TOIL_D = (C5 - C4 - TI) / 2        # dalam setiap tandas (dibahagi 2)
TM = C4 + TOIL_D                   # muka bawah sekatan antara 2 tandas

ST_R = (A5 - ft(5), C2, A5, C2 + ft(7))           # tangga kanan 5'x7' (lakaran)
ST_L = (A0, C5 - ft(9), A0 + ft(8), C5)           # tangga kiri atas Aras 2 8'x9'
RAMP = (A0, C5 - ft(22.4) , A0 + 1.200, C5 - ft(3.5))  # laluan tangga/landai

# ------------------------------------------- ANJUNG BELAKANG BERBUMBUNG (Rev. 02)
# Arahan pemilik (Rev. 02): di belakang Aras 1 - Ruang Mandian Aura / Ruang Makan
# Staf (Pantri) / Ruang Mesin Basuh & Sidai Kain - dibuat di bawah bumbung (anjung).
# Tiada ukuran diberi: dalam 10 ft = ANDAIAN TBC; panjang = sepanjang dinding
# belakang (H); pembahagian zon mengikut garis tengah sekatan dalaman (T).
AJ_D = ft(10)                       # dalam anjung (lantai berbumbung)   - ANDAIAN TBC
AJ_X0 = W                           # muka luar dinding belakang
AJ_X1 = W + AJ_D                    # tepi luar lantai anjung / muka luar tiang
EAVE = 0.600                        # unjuran cucur atap melepasi tiang  - ANDAIAN TBC
POST = 0.150                        # tiang 150 x 150                    - ANDAIAN TBC
AJ_Y = (0.0, C1 + TI / 2, C3 + TI / 2, H)   # sempadan zon (garis tengah sekatan) (T)


# ----------------------------------------------------------------- elemen
@dataclass
class Room:
    code: str
    name: str
    level: int
    rect: tuple            # (x0,y0,x1,y1) ruang bersih
    status: str = TERBITAN
    kind: str = "bilik"    # bilik | zon | sirkulasi | tangga | servis | anjung
    note: str = ""
    label_at: tuple = None

    @property
    def L(self):
        x0, y0, x1, y1 = self.rect
        return max(x1 - x0, y1 - y0)

    @property
    def Wd(self):
        x0, y0, x1, y1 = self.rect
        return min(x1 - x0, y1 - y0)

    @property
    def area(self):
        x0, y0, x1, y1 = self.rect
        return (x1 - x0) * (y1 - y0)


@dataclass
class Door:
    code: str
    level: int
    wall: str          # 'h' (dinding mendatar) | 'v'
    at: float          # koordinat mula bukaan di sepanjang dinding
    line: float        # koordinat muka dinding (y untuk 'h', x untuk 'v')
    t: float           # tebal dinding
    width: float = DW
    swing: int = 1     # +1 buka ke arah +normal, -1 ke -normal
    hinge: int = 0     # 0 engsel di 'at', 1 di 'at+width'
    name: str = ""


@dataclass
class Level:
    n: int
    name: str
    walls: list = field(default_factory=list)       # (x0,y0,x1,y1, jenis)
    rooms: list = field(default_factory=list)
    doors: list = field(default_factory=list)
    beds: list = field(default_factory=list)        # (cx,cy,rot, head_sign)
    chairs: list = field(default_factory=list)      # (cx,cy,rot)
    curtains: list = field(default_factory=list)    # ((x,y),(x,y))
    furn: list = field(default_factory=list)        # (jenis, data...)
    stairs: list = field(default_factory=list)      # (rect, arah, label)
    labels: list = field(default_factory=list)      # (x,y,teks,jenis)
    tbc: list = field(default_factory=list)         # (x,y,teks)
    anjung: list = field(default_factory=list)      # ruang anjung luar berbumbung


def _cut(segs_rect, horiz, openings):
    """Potong segi empat dinding pada bukaan pintu."""
    x0, y0, x1, y1, kind = segs_rect
    out = []
    if horiz:
        cur = x0
        for a, b in sorted(openings):
            if b <= x0 or a >= x1:
                continue
            if a > cur:
                out.append((cur, y0, a, y1, kind))
            cur = max(cur, b)
        if cur < x1:
            out.append((cur, y0, x1, y1, kind))
    else:
        cur = y0
        for a, b in sorted(openings):
            if b <= y0 or a >= y1:
                continue
            if a > cur:
                out.append((x0, cur, x1, a, kind))
            cur = max(cur, b)
        if cur < y1:
            out.append((x0, cur, x1, y1, kind))
    return out


def _walls_from(raw, doors):
    walls = []
    for r in raw:
        x0, y0, x1, y1, kind = r
        horiz = (x1 - x0) >= (y1 - y0)
        ops = []
        e = 1e-6
        for d in doors:
            if horiz and d.wall == "h" and y0 - e <= d.line <= y1 + e and x0 - e <= d.at <= x1:
                ops.append((d.at, d.at + d.width))
            if (not horiz) and d.wall == "v" and x0 - e <= d.line <= x1 + e and y0 - e <= d.at <= y1:
                ops.append((d.at, d.at + d.width))
        walls += _cut(r, horiz, ops)
    return walls


def _cubicles(lv, x_start, n, y_wall, y_front, head_up, front_curtain=True):
    """n kubikel 8' x 10' bermula x_start; katil berpusat; kepala ke dinding luar."""
    for i in range(n):
        x0 = x_start + i * ft(8)
        cx = x0 + ft(4)
        cy = (y_wall + y_front) / 2
        lv.beds.append((cx, cy, 90, 1 if head_up else -1))
        if i > 0:
            lv.curtains.append(((x0, min(y_wall, y_front)), (x0, max(y_wall, y_front))))
    if front_curtain:
        lv.curtains.append(((x_start, y_front), (x_start + n * ft(8), y_front)))


def build_levels():
    L1 = Level(1, "ARAS 1 (TINGKAT BAWAH)")
    L2 = Level(2, "ARAS 2 (TINGKAT ATAS)")

    # ---------------------------------------------------------- ARAS 1 pintu
    d1 = [
        Door("D1", 1, "h", A0 + ft(1.5), 0.0, TE, swing=1, hinge=0, name="Pintu utama"),
        Door("D2", 1, "h", A0 + ft(34) - DW / 2, C3, TI, swing=1, hinge=1, name="Bilik Rawatan 1"),
        Door("D3", 1, "h", A0 + ft(38) - DW / 2 + ft(0), C1, TI, swing=-1, hinge=1, name="Bilik Rawatan 2"),
        Door("D4", 1, "h", A4 + 0.300, C1, TI, swing=-1, hinge=0, name="Stor kabinet"),
        Door("D5", 1, "h", A4 + 0.300, C3, TI, swing=1, hinge=0, name="Tandas 2"),
        Door("D6", 1, "v", C5 - 0.300 - DW, A3, TI, swing=1, hinge=1, name="Tandas 1 (dalam bilik)"),
        Door("D7", 1, "v", C2 + ft(7) + 0.300, A5, TE, swing=-1, hinge=0, name="Pintu belakang"),
    ]
    raw1 = [
        # dinding luar
        (0, 0, W, TE, "ext"), (0, H - TE, W, H, "ext"),
        (0, TE, TE, H - TE, "ext"), (W - TE, TE, W, H - TE, "ext"),
        # blok bawah (Bilik Rawatan 2 + stor)
        (A1, C0, A2, C1, "int"), (A3, C0, A4, C1, "int"), (A1, C1, A5, C2, "int"),
        # blok atas (Bilik Rawatan 1 + tandas)
        (A1, C3, A5, C4, "int"), (A1, C4, A2, C5, "int"), (A3, C4, A4, C5, "int"),
        (A4, TM, A5, TM + TI, "int"),
    ]
    L1.doors = d1
    L1.walls = _walls_from(raw1, d1)

    # ruang (Aras 1)
    L1.rooms = [
        Room("1.01", "BILIK RAWATAN 1 (3 KATIL)", 1, (A2, C4, A3, C5), note="Lelaki/Perempuan/OKU – TBC"),
        Room("1.02", "BILIK RAWATAN 2 (3 KATIL)", 1, (A2, C0, A3, C1), note="Lelaki/Perempuan/OKU – TBC"),
        Room("1.03", "TANDAS 1", 1, (A4, TM + TI, A5, C5), kind="servis", note="Akses dari Bilik Rawatan 1"),
        Room("1.04", "TANDAS 2", 1, (A4, C4, A5, TM), kind="servis", note="Akses dari koridor"),
        Room("1.05", "STOR KABINET KAIN, TUALA & MINYAK", 1, (A4, C0, A5, C1), kind="servis"),
        Room("1.06", "KAUNTER PENDAFTARAN", 1, (A0 + ft(5), C0, A0 + ft(12), C0 + ft(7)), kind="zon"),
        Room("1.07", "RUANG JUALAN PRODUK", 1, (A0 + ft(12), C0, A0 + ft(19), C0 + ft(7)), kind="zon"),
        Room("1.08", "RUANG KERUSI REFLEKSOLOGI (2)", 1, (A1 - ft(4), C0, A1, C0 + ft(14)), kind="zon"),
        Room("1.09", "TANGGA (KE ARAS 2)", 1, ST_R, kind="tangga", note="Saiz lakaran – TIDAK mencukupi, TBC"),
        Room("1.10", "LALUAN TANGGA + LANDAI KERUSI RODA", 1, RAMP, kind="sirkulasi",
             status=ANDAIAN, note="Lebar 1.200 andaian; panjang dari lakaran"),
    ]
    # zon terbuka keseluruhan (dewan) & koridor - dikira berasingan
    L1.open_zone = (A0, C0, A1, C5)
    L1.corridor = (A1, C2, A5, C3)

    _cubicles(L1, A2, 3, C5, C5 - ft(10), head_up=True)
    _cubicles(L1, A2, 3, C0, C0 + ft(10), head_up=False, front_curtain=False)
    # kerusi refleksologi Aras 1 (2 sel 4'x7', langsir di antara)
    for k in range(2):
        L1.chairs.append((A1 - ft(2), C0 + ft(3.5) + k * ft(7), 90))
    L1.curtains.append(((A1 - ft(4), C0 + ft(7)), (A1, C0 + ft(7))))
    L1.curtains.append(((A1 - ft(4), C0 + ft(14)), (A1, C0 + ft(14))))
    # kafe - set meja indikatif (lakaran: 'oo' bertaburan)
    for i, (fx, fy) in enumerate([(8, 21), (16, 21), (8, 27.5), (16, 27.5), (8, 34), (16, 34)]):
        L1.furn.append(("cafe_set", A0 + ft(fx) + 0.5, C0 + ft(fy)))
    # kaunter & rak produk (garis indikatif)
    L1.furn.append(("counter", A0 + ft(5), C0 + ft(7) - 0.6, A0 + ft(12), C0 + ft(7)))
    L1.furn.append(("shelf", A0 + ft(12), C0, A0 + ft(19), C0 + 0.45))
    # kabinet dalam stor
    L1.furn.append(("shelf", A4 + 2.438 - 0.6, C0, A5, C1))
    L1.furn.append(("wc", A4, TM + TI, A5, C5, "L"))
    L1.furn.append(("wc", A4, C4, A5, TM, "L"))
    L1.stairs.append((ST_R, "up", "NAIK"))
    L1.labels += [
        ((A0 + A1) / 2, C0 + ft(24), "KAFE & RUANG MENUNGGU", "room"),
        (A2 + 3.4, (C2 + C3) / 2 + 0.9, "KORIDOR / LALUAN TENGAH", "room"),
    ]
    L1.tbc += [
        (-0.5, C5 - ft(8), "Luar: MEJA KAFE LUAR\n(lokasi & saiz TBC)"),
    ]
    # anjung belakang berbumbung (Rev. 02) - susunan zon ikut urutan arahan pemilik
    y0, y1, y2, y3 = AJ_Y
    L1.anjung = [
        Room("1.15", "RUANG MANDIAN AURA", 1, (AJ_X0, y2, AJ_X1, y3), status=ANDAIAN, kind="anjung",
             note="Pagar buluh / skrin privasi – TBC"),
        Room("1.14", "RUANG MAKAN STAF (PANTRI)", 1, (AJ_X0, y1, AJ_X1, y2), status=ANDAIAN, kind="anjung",
             note="Akses pintu belakang D7"),
        Room("1.13", "RUANG MESIN BASUH & SIDAI KAIN", 1, (AJ_X0, y0, AJ_X1, y1), status=ANDAIAN, kind="anjung",
             note="Berhampiran stor kain 1.05"),
    ]
    # perabot indikatif anjung (saiz tipikal - ANDAIAN TBC)
    for k in range(2):                                  # 2 mesin basuh 0.600 x 0.600
        L1.furn.append(("washer", AJ_X0 + 0.05, y0 + 0.35 + k * 0.70, AJ_X0 + 0.65, y0 + 0.95 + k * 0.70))
    L1.furn.append(("lines", AJ_X0 + 1.20, y0 + 0.40, AJ_X1 - 0.45, y1 - 1.35, 4))   # ampaian 4 tali
    L1.furn.append(("pantry", AJ_X0 + 0.05, y1 + 0.10, AJ_X0 + 0.65, C2 + ft(7) + 0.15))  # kabinet + sinki
    L1.furn.append(("table4", AJ_X0 + 2.00, (y1 + C2 + ft(7)) / 2 + 0.05))            # meja 4 kerusi
    L1.furn.append(("tub", AJ_X0 + 1.55, (y2 + y3) / 2))                              # tab/kolah mandian
    L1.furn.append(("screen", AJ_X0, y2, AJ_X1, y3))                                   # pagar buluh (TBC)

    # ---------------------------------------------------------- ARAS 2
    d2 = [
        Door("D8", 2, "v", C4 + 0.300, B1, TI, swing=1, hinge=0, name="Ruang Rawatan Wanita"),
        Door("D9", 2, "v", C5 - 0.300 - DW, A3, TI, swing=1, hinge=1, name="Tandas 3 (dalam ruang wanita)"),
        Door("D10", 2, "h", A4 + 0.300, C3, TI, swing=1, hinge=0, name="Tandas 4"),
        Door("D11", 2, "h", A4 + 1.200, C1, TI, swing=-1, hinge=0, name="Stor kabinet"),
    ]
    raw2 = [
        (0, 0, W, TE, "glz"), (0, H - TE, W, H, "glz"),
        (0, TE, TE, H - TE, "glz"), (W - TE, TE, W, H - TE, "glz"),
        # blok atas (wanita, bertutup)
        (B1, C3, A5, C4, "int"), (B1, C4, B2, C5, "int"), (A3, C4, A4, C5, "int"),
        (A4, TM, A5, TM + TI, "int"),
        # blok bawah (lelaki, terbuka berlangsir) - hanya dinding kiri + stor
        (B1, C0, B2, C1, "int"), (A3, C0, A4, C1, "int"), (A3, C1, A5, C2, "int"),
    ]
    L2.doors = d2
    L2.walls = _walls_from(raw2, d2)
    L2.rooms = [
        Room("2.01", "RUANG RAWATAN WANITA (4 KATIL, BERTUTUP)", 2, (B2, C4, A3, C5),
             note="Bersambung Tandas 3"),
        Room("2.02", "RUANG RAWATAN LELAKI (4 KATIL, BERLANGSIR)", 2, (B2, C0, A3, C0 + ft(10)),
             note="Terbuka ke koridor"),
        Room("2.03", "TANDAS 3", 2, (A4, TM + TI, A5, C5), kind="servis", note="Akses dari ruang wanita"),
        Room("2.04", "TANDAS 4", 2, (A4, C4, A5, TM), kind="servis", note="Akses dari koridor"),
        Room("2.05", "STOR KABINET KAIN & TUALA", 2, (A4, C0, A5, C1), kind="servis"),
        Room("2.06", "TANGGA 1 (KIRI)", 2, ST_L, kind="tangga", note="Sambungan ke Aras 1 tidak dilukis – TBC"),
        Room("2.07", "TANGGA 2 (KANAN)", 2, ST_R, kind="tangga", note="Saiz lakaran – TIDAK mencukupi, TBC"),
        Room("2.08", "RUANG SOFA / REHAT", 2, (A0, C5 - ft(19), A0 + ft(8), C5 - ft(11)), kind="zon"),
        Room("2.09", "RUANG KERUSI REFLEKSOLOGI (2)", 2, (A0, C0 + ft(1), A0 + ft(4), C0 + ft(13)), kind="zon"),
    ]
    L2.open_zone = None
    _cubicles(L2, B2, 4, C5, C5 - ft(10), head_up=True)
    _cubicles(L2, B2, 4, C0, C0 + ft(10), head_up=False)
    for k in range(2):
        L2.chairs.append((A0 + ft(2), C0 + ft(4) + k * ft(6), 90))
    L2.curtains.append(((A0, C0 + ft(7)), (A0 + ft(4), C0 + ft(7))))
    L2.curtains.append(((A0, C0 + ft(13)), (A0 + ft(4), C0 + ft(13))))
    L2.curtains.append(((A0 + ft(4), C0 + ft(1)), (A0 + ft(4), C0 + ft(13))))
    # sofa (lakaran: 6 tempat duduk kecil)
    for (fx, fy) in [(1.4, 27.2), (3.9, 27.6), (6.4, 27.0), (1.4, 23.8), (3.9, 23.2), (6.4, 23.8)]:
        L2.furn.append(("seat", A0 + ft(fx), C0 + ft(fy)))
    L2.furn.append(("shelf", A4 + 2.438 - 0.6, C0, A5, C1))
    L2.furn.append(("wc", A4, TM + TI, A5, C5, "L"))
    L2.furn.append(("wc", A4, C4, A5, TM, "L"))
    L2.stairs.append((ST_R, "dn", "TURUN"))
    L2.stairs.append((ST_L, "dn", "TURUN?"))
    L2.labels += [
        (A2 + 3.4, (C2 + C3) / 2 + 0.9, "RUANG TERBUKA / LALUAN", "room"),
    ]
    return L1, L2


# ----------------------------------------------------------- kuantiti/luas
def wall_area(lv, kinds=("int",)):
    return sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1, k in lv.walls if k in kinds)


def door_gap_area(lv, kinds=("int",)):
    # luas lantai di bawah bukaan pintu dalaman (dikira sebagai sirkulasi)
    tot = 0.0
    for d in lv.doors:
        if d.t == TI:
            tot += d.width * d.t
    return tot


def schedule():
    """Pulangkan senarai baris jadual keluasan + ringkasan (nilai penuh)."""
    L1, L2 = build_levels()
    rows = []
    gfa = W * H
    internal = (W - 2 * TE) * (H - 2 * TE)

    def add(lv, code, name, L, Wd, status, kind, note=""):
        rows.append(dict(level=lv, code=code, name=name, L=L, W=Wd, area=L * Wd,
                         status=status, kind=kind, note=note))

    # Aras 1
    for r in L1.rooms:
        if r.code in ("1.06", "1.07", "1.08", "1.10"):
            continue
        add(1, r.code, r.name, r.L, r.Wd, r.status, r.kind, r.note)
    oz = L1.open_zone
    oz_area = (oz[2] - oz[0]) * (oz[3] - oz[1])
    add(1, "1.11", "ZON TERBUKA: KAFE, MENUNGGU, KAUNTER, PRODUK, REF.",
        oz[3] - oz[1], oz[2] - oz[0], TERBITAN, "zon",
        "Termasuk 1.06, 1.07, 1.08, 1.10 (di bawah)")
    co = L1.corridor
    st = L1.rooms[8].area
    rows.append(dict(level=1, code="1.12", name="KORIDOR TENGAH (BERSIH, TOLAK TANGGA 1.09)",
                     L=co[2] - co[0], W=co[3] - co[1], area=(co[2] - co[0]) * (co[3] - co[1]) - st,
                     status=TERBITAN, kind="sirkulasi", note="9.954 x 3.658 tolak tangga"))
    for r in L1.rooms:
        if r.code in ("1.06", "1.07", "1.08", "1.10"):
            add(1, r.code, "  ↳ " + r.name, r.L, r.Wd, r.status, "subzon", "Sebahagian 1.11")
    # anjung belakang berbumbung (luar dinding - TIDAK termasuk GFA tertutup)
    for r in sorted(L1.anjung, key=lambda r: r.code):
        add(1, r.code, r.name + " (ANJUNG)", r.L, r.Wd, r.status, "anjung", r.note)
    # Aras 2
    for r in L2.rooms:
        if r.code in ("2.08", "2.09"):
            continue
        add(2, r.code, r.name, r.L, r.Wd, r.status, r.kind, r.note)
    # baki ruang terbuka Aras 2 = dalaman - dinding dalaman - ruang di atas
    used2 = sum(r.area for r in L2.rooms if r.code not in ("2.08", "2.09"))
    resid2 = internal - wall_area(L2) - door_gap_area(L2) - used2
    rows.append(dict(level=2, code="2.10", name="RUANG TERBUKA / LALUAN (BAKI, TERMASUK 2.08 & 2.09)",
                     L=None, W=None, area=resid2, status=TERBITAN, kind="sirkulasi",
                     note="Dikira: dalaman − dinding − ruang 2.01–2.07"))
    for r in L2.rooms:
        if r.code in ("2.08", "2.09"):
            add(2, r.code, "  ↳ " + r.name, r.L, r.Wd, r.status, "subzon", "Sebahagian 2.10")

    # semakan tertutup Aras 1: jumlah ruang + dinding dalaman = dalaman
    main1 = [r for r in rows if r["level"] == 1 and r["kind"] not in ("subzon", "anjung")]
    sum1 = sum(r["area"] for r in main1) + wall_area(L1) + door_gap_area(L1)
    main2 = [r for r in rows if r["level"] == 2 and r["kind"] != "subzon"]
    sum2 = sum(r["area"] for r in main2) + wall_area(L2) + door_gap_area(L2)
    net1 = internal - wall_area(L1) - door_gap_area(L1)
    net2 = internal - wall_area(L2) - door_gap_area(L2)
    circ1 = (co[2] - co[0]) * (co[3] - co[1]) - L1.rooms[8].area + door_gap_area(L1)
    circ2 = resid2 + door_gap_area(L2)
    summ = dict(
        W=W, H=H, gfa=gfa, internal=internal,
        wall_ext1=gfa - internal, wall_int1=wall_area(L1), wall_int2=wall_area(L2),
        net1=net1, net2=net2, check1=sum1 - internal, check2=sum2 - internal,
        circ1=circ1, circ2=circ2,
        anjung=sum(r.area for r in L1.anjung), aj_roof=(AJ_D + EAVE) * H,
        beds1=len(L1.beds), beds2=len(L2.beds), chairs1=len(L1.chairs), chairs2=len(L2.chairs),
    )
    return rows, summ, (L1, L2)


# -------------------------------------------------------------- data tapak
LOT_W = ft(95)          # 95 kaki - TBC (unit diandaikan kaki; dari bahan tapak terdahulu)
LOT_D = ft(970)         # 970 kaki - TBC
GATE = (12.500, 16.500) # bukaan pintu pagar (lakaran tapak: hampir tengah) - TBC
BAY = (2.500, 5.000)    # petak kereta (saiz kereta - arahan pemilik terdahulu)
AISLE = 6.000           # lorong pemanduan - ANDAIAN
AY1 = 5.500 + AISLE     # tepi belakang lorong/parkir hadapan

# ---- kedudukan bangunan (Rev. 03, 'PLAN tapak 1.png'): SERONG & lebih ke dalam lot
# Lakaran pemilik: pelan A-002.1 diletak serong, pintu masuk D1 di bucu bawah,
# anjung belakang menghadap belakang lot. Sudut diukur pada lakaran = 29.4 darjah.
SITE_ANG = 30.0         # sudut serong paksi-x bangunan dari sempadan sisi lot - ANDAIAN (lakaran 29.4)
SITE_CLR_L = 2.000      # jarak bersih min. bucu bangunan ke sempadan kiri  - ANDAIAN
SITE_FRONT = 25.000     # sempadan hadapan -> bucu bangunan terdekat (bucu D1) - ANDAIAN
SITE_DEPTH = 60.000     # kedalaman lot yang dilukis pada A-001/A-007
_sa, _ca = math.sin(math.radians(SITE_ANG)), math.cos(math.radians(SITE_ANG))
SITE_P0 = (SITE_CLR_L + H * _ca, SITE_FRONT)   # kedudukan tapak bagi bucu bangunan (0,0)
# kompat. lama
SITE_X0, SITE_Y0 = SITE_P0


def to_site(x, y):
    """Koordinat bangunan -> tapak (X kanan, Y ke belakang lot dari sempadan hadapan).
    Paksi-x bangunan (kafe -> anjung) condong SITE_ANG dari sempadan sisi; bucu (0,0)
    (sisi PINTU D1, sisi kafe) ialah bucu paling hampir dengan jalan."""
    return SITE_P0[0] + x * _sa - y * _ca, SITE_P0[1] + x * _ca + y * _sa


def bpoly(x0, y0, x1, y1):
    return [to_site(x0, y0), to_site(x1, y0), to_site(x1, y1), to_site(x0, y1)]


# elemen luaran (ANDAIAN susunan selesa - untuk kiraan keluasan pratonton)
GUARD = (GATE[1] + 0.400, 0.400, GATE[1] + 2.800, 2.800)     # pondok pengawal 2.4 x 2.4
WALK = (12.900, AY1, 14.400, 27.500)                          # laluan berbumbung 1.500 (dipotong dinding)
TERRACE_B = (-3.000, 0.600, 0.0, H - 0.600)                   # teres kafe luar (koord. bangunan)
STONE_B = (2.500, -2.200, AJ_X1 + EAVE + 1.500, -1.000)       # laluan batu kasar 1.200 (koord. bangunan)
POND = (17.600, 18.500, 1.600, 1.100)                         # kolam ikan elips (cx, cy, rx, ry)
HERB = (21.000, 24.000, 28.200, 31.000)                       # taman herba
REFLEX = (21.000, 31.600, 28.200, 32.600)                     # laluan refleksologi batu sungai
TANK_B = (AJ_X1 + EAVE + 1.300, 1.200, 0.700)                 # tangki air hujan (koord. bangunan)


def site_schedule():
    """Keluasan tapak bagi kawasan dilukis (0..SITE_DEPTH) - semua ANDAIAN susunan."""
    from shapely.geometry import Polygon, box, Point
    from shapely import affinity
    from shapely.ops import unary_union
    zone = box(0, 0, LOT_W, SITE_DEPTH)
    bld = Polygon(bpoly(0, 0, W, H))
    anj = Polygon(bpoly(AJ_X0, 0, AJ_X1, H))
    roof = Polygon(bpoly(AJ_X0, 0, AJ_X1 + EAVE, H))
    guard = box(*GUARD)
    gravel = box(0.2, 0.0, LOT_W - 0.2, AY1).difference(guard)
    walk = box(*WALK).difference(bld)
    terr = Polygon(bpoly(*TERRACE_B))
    stone = Polygon(bpoly(*STONE_B)).difference(walk).difference(anj)
    pond = affinity.scale(Point(POND[0], POND[1]).buffer(1.0, 64), POND[2], POND[3])
    herb = box(*HERB)
    refl = box(*REFLEX)
    hard = unary_union([bld, anj, guard, gravel, walk, terr, stone, pond, refl])
    soft = zone.difference(hard).difference(herb)
    bays6 = 6 * BAY[0] * BAY[1]
    rows = [
        ("Bangunan terapi – tapak tertutup (Aras 1)", bld.area, "T"),
        ("Anjung belakang berbumbung (lantai)", anj.area, "A"),
        ("Pondok pengawal", guard.area, "A"),
        ("Lorong pemanduan + parkir hadapan (batu kasar)", gravel.area, "A"),
        ("  ↳ termasuk 6 petak kereta", bays6, "A"),
        ("Laluan berbumbung parkir → D1", walk.area, "A"),
        ("Teres meja kafe luar", terr.area, "A"),
        ("Laluan batu kasar halus ke belakang", stone.area, "A"),
        ("Laluan refleksologi batu sungai", refl.area, "A"),
        ("Kolam ikan rendam kaki", pond.area, "A"),
        ("Taman herba (batas + lorong)", herb.area, "A"),
        ("Rumput / landskap lembut (baki)", soft.area, "A"),
    ]
    tot = sum(r[1] for r in rows if not r[0].startswith("  "))
    summ = dict(zone=zone.area, total=tot, check=tot - zone.area, roof=roof.area,
                hard=hard.area - bld.area - anj.area - guard.area, soft=soft.area + herb.area,
                cover=(bld.area + anj.area) / (LOT_W * LOT_D), bays_opt=4 * BAY[0] * BAY[1])
    return rows, summ


def site_extent():
    pts = bpoly(0, 0, AJ_X1 + EAVE, H)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)



# ======================================================= PANDANGAN SISI (Rev. 04)
# Tiada lukisan pandangan sisi / ketinggian dalam bahan sumber. Semua ketinggian,
# tingkap, bumbung & kemasan di bawah ialah ANDAIAN penyedia (arahan pemilik
# 11.12.2026: "kiraan keluasan panjang semua mengikut awak").
FFL1 = 0.450        # aras lantai Aras 1 dari aras tanah (3 anak tangga 150)     - ANDAIAN
FFL2 = 3.750        # aras lantai Aras 2 (lantai ke lantai 3.300)                - ANDAIAN
SLAB = 0.150        # tebal papak                                                - ANDAIAN
BEAM = 0.300        # jalur rasuk tepi di bawah FFL2                             - ANDAIAN
WP = 6.750          # aras alang bumbung (atas dinding Aras 2; siling 3.000)     - ANDAIAN
KERB = 0.300        # dinding kaki (kerb) kaca Aras 2                            - ANDAIAN
HEAD2 = 0.300       # jalur rasuk atas kaca Aras 2                               - ANDAIAN
PITCH = 30.0        # kecerunan bumbung utama genting (pelana, perabung sepanjang paksi-x)
OVH = 0.900         # unjuran cucur atap bumbung utama (semua sisi)              - ANDAIAN
RTH = 0.250         # tebal bumbung (kasau + reng + genting, serenjang)          - ANDAIAN
AJ_PITCH = 20.0     # kecerunan bumbung sengkuap anjung (genting min. ±17.5°)    - ANDAIAN
AJ_TOP = 3.600      # aras sambungan bumbung anjung pada dinding (bawah papak)   - ANDAIAN
AJ_FFL = 0.150      # aras lantai anjung (2 anak tangga turun dari D7)           - ANDAIAN
TILE_PER_M2 = 10.5  # genting tanah liat / konkrit tipikal per m²                - ANDAIAN
GLASS_MOD = 1.200   # modul bingkai kaca Aras 2 (ikut pelan)                     - ANDAIAN

_tp = math.tan(math.radians(PITCH))
RIDGE_U = WP + (H / 2) * _tp                        # bawah bumbung di perabung
ROOF_DZ = RTH / math.cos(math.radians(PITCH))       # tebal menegak
RIDGE = RIDGE_U + ROOF_DZ                           # aras perabung (atas)
EAVE_U = WP - OVH * _tp                             # bawah hujung cucur
EAVE_T = EAVE_U + ROOF_DZ                           # atas hujung cucur
_ta = math.tan(math.radians(AJ_PITCH))
AJ_EAVE = AJ_TOP - (AJ_D + EAVE) * _ta              # bawah cucur anjung
AJ_BEAM = AJ_TOP - AJ_D * _ta                       # bawah bumbung di garis tiang

# jenis bukaan: (lebar, tinggi, ambang dari FFL, keterangan)
OPEN_TYPES = {
    "D1": (DW, 2.100, 0.0, "Pintu utama – bingkai aluminium + kaca (ikut pelan D1)"),
    "D7": (DW, 2.100, 0.0, "Pintu belakang ke anjung – kayu/aluminium (ikut pelan D7)"),
    "T1": (1.500, 1.500, 0.900, "Tingkap kafe – aluminium, kaca jernih, gelangsar"),
    "T2": (1.200, 0.600, 1.800, "Tingkap tinggi – kaca frosted (privasi rawatan)"),
    "T3": (0.600, 0.450, 1.950, "Tingkap ventilasi – louvre kaca frosted (tandas/stor)"),
}
# bukaan Aras 1: (sisi, kod, pusat di sepanjang dinding dalam koord. bangunan)
# sisi: 'H' hadapan (y=0, D1) | 'B' belakang (y=H) | 'KI' kiri (x=0, kafe) | 'KA' kanan (x=W, anjung)
_cub = [A2 + ft(4) + i * ft(8) for i in range(3)]
OPENINGS = (
    [("H", "D1", A0 + ft(1.5) + DW / 2), ("H", "T1", A0 + ft(8.5)), ("H", "T2", A0 + ft(15.5)),
     ("H", "T2", A1 - ft(2))] + [("H", "T2", c) for c in _cub] + [("H", "T3", (A4 + A5) / 2)]
    + [("B", "T1", A0 + 2.600), ("B", "T1", A0 + 5.300)] + [("B", "T2", c) for c in _cub]
    + [("B", "T3", (A4 + A5) / 2)]
    + [("KI", "T1", C0 + 2.900), ("KI", "T1", C0 + 6.400), ("KI", "T1", C0 + 9.900)]
    + [("KA", "T3", (C0 + C1) / 2), ("KA", "T2", (ST_R[1] + ST_R[3]) / 2),
       ("KA", "D7", C2 + ft(7) + 0.300 + DW / 2), ("KA", "T3", (C4 + TM) / 2), ("KA", "T3", (TM + TI + C5) / 2)]
)
# zon kaca frosted Aras 2 (koord. sepanjang dinding) - privasi ruang rawatan/tandas/stor
FROST = {"H": [(B1, W)], "B": [(B1, W)], "KI": [], "KA": [(0, C1 + TI / 2), (C3 + TI / 2, H)]}
FACES = {
    "H": ("PANDANGAN HADAPAN", "sisi pintu masuk D1 (y = 0)", W),
    "B": ("PANDANGAN BELAKANG", "sisi belakang (y = H)", W),
    "KI": ("PANDANGAN SISI KIRI", "sisi kafe (x = 0)", H),
    "KA": ("PANDANGAN SISI KANAN", "sisi servis & anjung belakang (x = W)", H),
}


def face_u(face, c):
    """Koordinat sepanjang dinding -> u pada lukisan (kiri ke kanan bila dipandang dari luar)."""
    if face == "B":
        return W - c
    if face == "KI":
        return H - c
    return c


def elev_schedule():
    """Kiraan fasad, bukaan & bumbung (semua ANDAIAN kecuali panjang dinding (T))."""
    faces = {}
    for f, (t, sub, L) in FACES.items():
        ops = [(code, c) for (ff, code, c) in OPENINGS if ff == f]
        a_ops = sum(OPEN_TYPES[code][0] * OPEN_TYPES[code][1] for code, _ in ops)
        a1 = L * FFL2                           # tanah -> FFL2 (termasuk kaki dinding & rasuk)
        glass_h = WP - HEAD2 - (FFL2 + KERB)
        a2 = L * (WP - FFL2)
        glass = L * glass_h
        frost = sum((min(b, L) - max(a, 0)) * glass_h for a, b in FROST[f])
        gable = (H * (RIDGE_U - WP) / 2) if f in ("KI", "KA") else 0.0
        faces[f] = dict(L=L, a1=a1, ops=a_ops, net1=a1 - a_ops, a2=a2, glass=glass, frost=frost,
                        clear=glass - frost, band2=a2 - glass, gable=gable, total=a1 + a2 + gable,
                        n=len(ops))
    counts = {}
    for (f, code, c) in OPENINGS:
        counts.setdefault(code, {k: 0 for k in FACES})
        counts[code][f] += 1
    slope = (H / 2 + OVH) / math.cos(math.radians(PITCH))
    rlen = W + 2 * OVH
    roof = dict(slope=slope, length=rlen, area=2 * slope * rlen, ridge=rlen,
                fascia=2 * rlen, barge=4 * slope, gutter=2 * rlen + H,
                tiles=2 * slope * rlen * TILE_PER_M2,
                aj_slope=(AJ_D + EAVE) / math.cos(math.radians(AJ_PITCH)),
                aj_area=(AJ_D + EAVE) / math.cos(math.radians(AJ_PITCH)) * H,
                plan_area=(W + 2 * OVH) * (H + 2 * OVH))
    roof["aj_tiles"] = roof["aj_area"] * TILE_PER_M2
    levels = [("ARAS TANAH", 0.0), ("ARAS LANTAI 1 (FFL)", FFL1), ("ARAS LANTAI 2 (FFL)", FFL2),
              ("ARAS ALANG BUMBUNG", WP), ("ARAS PERABUNG", RIDGE)]
    return faces, counts, roof, levels


if __name__ == "__main__":
    rows, s, _ = schedule()
    print(f"Bangunan {f_len(W)} x {f_len(H)}  GFA {f_area(s['gfa'])} setingkat")
    for r in rows:
        dims = f"{f_len(r['L'])} x {f_len(r['W'])}" if r["L"] else "-"
        print(f"{r['level']} {r['code']:5s} {r['name'][:52]:52s} {dims:34s} {f_area(r['area'])}")
    print({k: round(v, 4) if isinstance(v, float) else v for k, v in s.items()})
