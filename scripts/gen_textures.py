"""Jana tekstur imej berskala sebenar untuk ANJUNG DANGAU TERAPI.

Setiap tekstur boleh diulang (tileable). Saiz dunia sebenar setiap imej dicatat dalam
textures/SKALA_TEKSTUR.json dan digunakan oleh build_scene.py untuk pemetaan berskala sebenar.
Jalankan:  python gen_textures.py <folder_textures>
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "textures")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261130)
SCALE = {}


def noise(w, h, cw, ch, seed=None):
    """Hingar nilai berkala (seamless) 0..1, sel cw x ch."""
    r = np.random.default_rng(seed) if seed is not None else rng
    g = r.random((ch, cw)).astype(np.float32)
    big = np.tile(g, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((w * 3, h * 3), Image.BICUBIC)
    a = np.asarray(im, dtype=np.float32)[h:2 * h, w:2 * w] / 255.0
    return a


def fbm(w, h, base=4, octaves=5, aspect=(1, 1), seed=0):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cw = max(1, int(base * aspect[0] * 2 ** o))
        ch = max(1, int(base * aspect[1] * 2 ** o))
        acc += amp * noise(w, h, cw, ch, seed + o * 17)
        tot += amp
        amp *= 0.5
    return acc / tot


def save(name, arr, real_w, real_h, mode="RGB"):
    arr = np.clip(arr, 0, 1)
    if mode == "L":
        im = Image.fromarray((arr * 255).astype(np.uint8), "L")
    else:
        im = Image.fromarray((arr * 255).astype(np.uint8), mode)
    p = os.path.join(OUT, name)
    im.save(p, optimize=True)
    SCALE[name] = {"lebar_m": real_w, "tinggi_m": real_h}
    print("tulis", p, im.size)


def lerp(a, b, t):
    return a + (b - a) * t


def wood_grain(w, h, seed, along="x", ring=38.0):
    """Ira kayu: hingar diregang sepanjang arah ira."""
    if along == "x":
        n1 = fbm(w, h, base=2, octaves=6, aspect=(1, 8), seed=seed)
        n2 = fbm(w, h, base=3, octaves=4, aspect=(1, 24), seed=seed + 5)
    else:
        n1 = fbm(w, h, base=2, octaves=6, aspect=(8, 1), seed=seed)
        n2 = fbm(w, h, base=3, octaves=4, aspect=(24, 1), seed=seed + 5)
    rings = 0.5 + 0.5 * np.sin(n1 * ring + n2 * 6.0)
    rings = rings ** 3
    return rings, n2


def tint(gray, dark, light):
    dark = np.array(dark, np.float32) / 255
    light = np.array(light, np.float32) / 255
    return dark[None, None, :] + (light - dark)[None, None, :] * gray[..., None]


# ---------------------------------------------------------------- 1. Papan kayu (lantai/dinding)
def planks():
    W = H = 2048
    real = 2.10  # 14 papan x 150 mm
    nb = 14
    rings, n2 = wood_grain(W, H, 11, "x", ring=46)
    base = np.zeros((H, W), np.float32)
    height = np.ones((H, W), np.float32)
    bh = H // nb
    for b in range(nb):
        y0, y1 = b * bh, (b + 1) * bh
        # sambungan hujung papan pada kedudukan rawak
        joints = sorted(rng.choice([0.0, 0.25, 0.5, 0.75], size=2, replace=False))
        segs = joints + [joints[0] + 1.0]
        for i in range(len(segs) - 1):
            x0 = int((segs[i] % 1.0) * W)
            x1 = int((segs[i + 1] % 1.0) * W)
            v = 0.75 + 0.35 * rng.random()
            if x1 > x0:
                base[y0:y1, x0:x1] = v
            else:
                base[y0:y1, x0:] = v
                base[y0:y1, :x1] = v
            height[y0:y1, max(0, x0 - 2):x0 + 2] = 0.0
        height[y0:y0 + 3, :] = 0.0
    g = base * (0.72 + 0.28 * rings) * (0.9 + 0.2 * n2)
    g = np.clip(g, 0, 1)
    col = tint(g, (92, 52, 28), (196, 132, 78))
    col *= (0.25 + 0.75 * height)[..., None]
    save("T_Kayu_Papan_BC.png", col, real, real)
    h = 0.55 + 0.25 * rings * base
    h *= height
    save("T_Kayu_Papan_H.png", h, real, real, "L")


# ---------------------------------------------------------------- 2. Ira kayu tanpa papan (struktur/perabot)
def grain():
    W = H = 1024
    real = 0.60
    rings, n2 = wood_grain(W, H, 31, "x", ring=30)
    g = (0.70 + 0.30 * rings) * (0.85 + 0.3 * n2)
    col = tint(np.clip(g, 0, 1), (88, 50, 26), (190, 126, 72))
    save("T_Kayu_Ira_BC.png", col, real, real)
    save("T_Kayu_Ira_H.png", 0.5 + 0.4 * rings, real, real, "L")


# ---------------------------------------------------------------- 3. Bata terdedah
def brick():
    real_w, real_h = 0.90, 0.60  # 4 bata x 225, 8 lapis x 75
    W, H = 1536, 1024
    px = W / real_w
    bw, bh, mj = 0.225 * px, 0.075 * px, 0.010 * px
    col = np.zeros((H, W, 3), np.float32)
    hgt = np.zeros((H, W), np.float32)
    mort = np.array([205, 196, 180], np.float32) / 255
    col[:] = mort
    hgt[:] = 0.15
    speck = fbm(W, H, base=24, octaves=3, seed=3)
    for r in range(8):
        off = 0 if r % 2 == 0 else bw / 2
        y0 = r * bh + mj / 2
        y1 = (r + 1) * bh - mj / 2
        for c in range(-1, 5):
            x0 = c * bw + off + mj / 2
            x1 = (c + 1) * bw + off - mj / 2
            hue = rng.random()
            base = np.array(lerp(np.array([150, 70, 46]), np.array([185, 98, 64]), hue), np.float32)
            if rng.random() < 0.15:
                base *= 0.8
            base /= 255
            for xs in (0, W, -W):
                a0, a1 = int(max(0, x0 + xs)), int(min(W, x1 + xs))
                b0, b1 = int(y0), int(y1)
                if a1 <= a0:
                    continue
                col[b0:b1, a0:a1] = base[None, None, :]
                hgt[b0:b1, a0:a1] = 0.85
    col *= (0.82 + 0.3 * speck)[..., None]
    col = np.clip(col, 0, 1)
    save("T_Bata_BC.png", col, real_w, real_h)
    hgt = np.asarray(Image.fromarray((hgt * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    save("T_Bata_H.png", hgt * (0.9 + 0.1 * speck), real_w, real_h, "L")


# ---------------------------------------------------------------- 4. Genting terracotta
def roof_tiles():
    real_w, real_h = 0.60, 0.72  # 2 keping x 300 mm, 2 lapis x 360 mm
    W, H = 1024, 1228
    x = np.linspace(0, 1, W, endpoint=False)
    y = np.linspace(0, 1, H, endpoint=False)
    X, Y = np.meshgrid(x, y)
    tx = (X * 2) % 1.0  # dalam keping
    ty = (Y * 2) % 1.0  # 0 = hujung bawah (tepi tindih), 1 = atas
    prof = 0.5 - 0.5 * np.cos(tx * 2 * math.pi)  # gulung (puncak di tengah keping)
    prof = 0.15 + 0.85 * prof ** 0.8
    seam = np.clip(np.minimum(tx, 1 - tx) / 0.025, 0, 1)
    lap = np.clip(ty / 0.10, 0, 1)  # bayang tepi bawah
    hgt = prof * (0.6 + 0.4 * (1 - ty)) * (0.3 + 0.7 * lap) * (0.6 + 0.4 * seam)
    ix = (X * 2).astype(int)
    iy = (Y * 2).astype(int)
    var = np.zeros_like(X)
    vals = rng.random((2, 2))
    for i in range(2):
        for j in range(2):
            var[(ix == i) & (iy == j)] = vals[j, i]
    n = fbm(W, H, base=8, octaves=5, seed=41)
    g = np.clip(0.30 + 0.25 * var + 0.25 * (n - 0.5) + 0.50 * prof, 0, 1)
    col = tint(g, (132, 52, 34), (204, 104, 70))
    dirt = fbm(W, H, base=3, octaves=4, seed=77)
    col *= (0.82 + 0.25 * dirt)[..., None]
    col *= (0.45 + 0.55 * lap)[..., None] * (0.55 + 0.45 * seam)[..., None]
    save("T_Genting_BC.png", col, real_w, real_h)
    save("T_Genting_H.png", hgt, real_w, real_h, "L")


# ---------------------------------------------------------------- 5. Anyaman buluh (kelarai)
def bamboo_weave():
    real = 0.24
    W = H = 1024
    n = 16  # jalur 15 mm
    s = W / n
    x = np.arange(W)
    X, Y = np.meshgrid(x, x)
    cx = (X // s).astype(int)
    cy = (Y // s).astype(int)
    fx = (X % s) / s
    fy = (Y % s) / s
    over = ((cx + cy) % 4) < 2  # kelarai 2/2 serong
    fib_h = fbm(W, H, base=2, octaves=4, aspect=(1, 32), seed=5)
    fib_v = fbm(W, H, base=2, octaves=4, aspect=(32, 1), seed=6)
    edge_h = np.sin(fy * math.pi) ** 0.6
    edge_v = np.sin(fx * math.pi) ** 0.6
    g = np.where(over, edge_h * (0.75 + 0.35 * fib_h), edge_v * (0.75 + 0.35 * fib_v))
    stripvar = np.where(over, (np.sin(cy * 12.9898) * 43758.5453) % 1, (np.sin(cx * 78.233) * 12345.678) % 1)
    g = g * (0.85 + 0.2 * stripvar)
    col = tint(np.clip(g, 0, 1), (96, 70, 36), (222, 190, 128))
    save("T_Anyaman_Buluh_BC.png", col, real, real)
    save("T_Anyaman_Buluh_H.png", g, real, real, "L")


# ---------------------------------------------------------------- 6. Kain linen
def linen():
    real = 0.10
    W = H = 512
    x = np.arange(W)
    X, Y = np.meshgrid(x, x)
    th = 64
    a = 0.5 + 0.5 * np.sin(X / W * th * 2 * math.pi)
    b = 0.5 + 0.5 * np.sin(Y / H * th * 2 * math.pi)
    n = fbm(W, H, base=16, octaves=3, seed=9)
    g = 0.78 + 0.12 * (a * b) + 0.1 * n
    col = tint(np.clip(g, 0, 1), (170, 160, 140), (250, 245, 232))
    save("T_Kain_Linen_BC.png", col, real, real)


# ---------------------------------------------------------------- 7. Jubin kasar zon basah
def wet_tile():
    real = 0.60  # 2 x 2 jubin 300 mm
    W = H = 1024
    px = W / real
    g3 = 0.003 * px
    col = np.zeros((H, W, 3), np.float32)
    hgt = np.ones((H, W), np.float32)
    sp = fbm(W, H, base=64, octaves=3, seed=13)
    sp2 = fbm(W, H, base=6, octaves=4, seed=14)
    base = np.array([158, 150, 136], np.float32) / 255
    col[:] = base * (0.82 + 0.25 * sp2[..., None]) * (0.85 + 0.3 * sp[..., None])
    for k in range(3):
        c = int(k * W / 2)
        for d in range(-int(g3), int(g3) + 1):
            hgt[:, (c + d) % W] = 0
            hgt[(c + d) % H, :] = 0
    col *= (0.55 + 0.45 * hgt)[..., None]
    save("T_Jubin_Kasar_BC.png", col, real, real)
    save("T_Jubin_Kasar_H.png", hgt * (0.6 + 0.4 * sp), real, real, "L")


# ---------------------------------------------------------------- 8. Kerawang (ukiran tebuk) - alpha
def kerawang():
    W, H = 1024, 720
    im = Image.new("L", (W, H), 255)  # 255 = kayu, 0 = lubang
    d = ImageDraw.Draw(im)
    fr = 60
    d.rectangle([fr, fr, W - fr, H - fr], fill=0)
    cx, cy = W / 2, H / 2
    # bunga tengah (motif bunga cengkih ringkas)
    for k in range(8):
        a = k * math.pi / 4
        px, py = cx + math.cos(a) * 120, cy + math.sin(a) * 120
        d.ellipse([px - 70, py - 70, px + 70, py + 70], fill=255)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        px, py = cx + math.cos(a) * 125, cy + math.sin(a) * 125
        d.ellipse([px - 34, py - 34, px + 34, py + 34], fill=0)
    d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=0)
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=255)
    # awan larat di sudut
    for sx in (1, -1):
        for sy in (1, -1):
            ox, oy = cx + sx * 330, cy + sy * 180
            d.arc([ox - 110, oy - 110, ox + 110, oy + 110], 0, 360, fill=255, width=26)
            d.ellipse([ox - 40, oy - 40, ox + 40, oy + 40], fill=255)
            d.line([ox, oy, cx + sx * 190, cy + sy * 70], fill=255, width=26)
    d.line([fr, cy, W - fr, cy], fill=255, width=14)
    d.line([cx, fr, cx, H - fr], fill=255, width=14)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(im, np.float32) / 255
    save("T_Kerawang_A.png", a, 0.51, 0.36, "L")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "genting":
        roof_tiles(); sys.exit()
    planks()
    grain()
    brick()
    roof_tiles()
    bamboo_weave()
    linen()
    wet_tile()
    kerawang()
    with open(os.path.join(OUT, "SKALA_TEKSTUR.json"), "w") as f:
        json.dump(SCALE, f, indent=2)
    print("siap")
