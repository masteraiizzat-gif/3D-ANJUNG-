"""Bahan (materials + lookdev) dengan tekstur berskala sebenar."""
import math

import bpy

from adt_common import mat_tex, mat_simple, mat_emit, new_mat, principled, load_img, tex_scale, kelvin, PITCH

M = {}


def _leaf(name, color, color2):
    m, nt, out = new_mat(name)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*color, 1)
    ramp.color_ramp.elements[1].color = (*color2, 1)
    nt.links.new(oi.outputs["Random"], ramp.inputs[0])
    b = principled(nt, (1, 1, 1, 1), 0.45)
    b.inputs["Thin Wall"].default_value = True
    b.inputs["Subsurface Weight"].default_value = 0.0
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    nt.links.new(ramp.outputs[0], tr.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.25
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def _alpha_wood(name, tint):
    """Kerawang: kayu dengan topeng alfa (lubang ukiran)."""
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ia = nt.nodes.new("ShaderNodeTexImage")
    ia.image = load_img("T_Kerawang_A.png", noncolor=True)
    nt.links.new(tc.outputs["UV"], ia.inputs[0])
    iw = nt.nodes.new("ShaderNodeTexImage")
    iw.image = load_img("T_Kayu_Ira_BC.png")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.85, 0.6, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    nt.links.new(mp.outputs[0], iw.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(iw.outputs[0], mix.inputs[6])
    b = principled(nt, (1, 1, 1, 1), 0.55)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ia.outputs[0], ms.inputs[0])
    nt.links.new(tr.outputs[0], ms.inputs[1])
    nt.links.new(b.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs[0])
    m.diffuse_color = (*[t * 0.5 for t in tint], 1)
    return m


def _glass(name, rough, tint=(0.95, 0.97, 0.96)):
    m, nt, out = new_mat(name)
    b = principled(nt, (*tint, 1), rough)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Thin Wall"].default_value = True
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*tint, 0.3)
    return m


def _fabric(name, tint, translucent=0.0, stripes=None):
    m, nt, out = new_mat(name)
    rw, rh = tex_scale("T_Kain_Linen_BC.png")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / rw, 1 / rh, 1 / rh)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = load_img("T_Kain_Linen_BC.png")
    it.projection = "BOX"
    it.projection_blend = 0.2
    nt.links.new(mp.outputs[0], it.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(it.outputs[0], mix.inputs[6])
    col = mix.outputs[2]
    if stripes:
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = stripes[0]
        nt.links.new(tc.outputs["Object"], wv.inputs[0])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.interpolation = "CONSTANT"
        rp.color_ramp.elements[0].position = 0.0
        rp.color_ramp.elements[0].color = (*tint, 1)
        rp.color_ramp.elements[1].position = 0.82
        rp.color_ramp.elements[1].color = (*stripes[1], 1)
        nt.links.new(wv.outputs["Fac"], rp.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMix")
        m2.data_type = "RGBA"
        m2.blend_type = "MULTIPLY"
        m2.inputs[0].default_value = 1
        nt.links.new(it.outputs[0], m2.inputs[6])
        nt.links.new(rp.outputs[0], m2.inputs[7])
        col = m2.outputs[2]
    b = principled(nt, (1, 1, 1, 1), 0.85)
    b.inputs["Sheen Weight"].default_value = 0.4
    nt.links.new(col, b.inputs["Base Color"])
    sh = b.outputs[0]
    if translucent > 0:
        b.inputs["Thin Wall"].default_value = True
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(col, tr.inputs[0])
        ms = nt.nodes.new("ShaderNodeMixShader")
        ms.inputs[0].default_value = translucent
        nt.links.new(b.outputs[0], ms.inputs[1])
        nt.links.new(tr.outputs[0], ms.inputs[2])
        sh = ms.outputs[0]
    nt.links.new(sh, out.inputs[0])
    m.diffuse_color = (*tint, 1)
    return m


def _grass(name):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.35
    n1.inputs["Detail"].default_value = 6
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 60
    n2.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], n1.inputs[0])
    nt.links.new(tc.outputs["Object"], n2.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.06, 0.13, 0.03, 1)
    rp.color_ramp.elements[1].color = (0.20, 0.30, 0.07, 1)
    nt.links.new(n1.outputs["Fac"], rp.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.6
    nt.links.new(rp.outputs[0], mx.inputs[6])
    nt.links.new(n2.outputs["Color"], mx.inputs[7])
    b = principled(nt, (1, 1, 1, 1), 0.9)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.12, 0.22, 0.05, 1)
    return m


def _voronoi_stone(name, c1, c2, scale, rough=0.8):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs[0])
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = scale * 0.2
    nt.links.new(tc.outputs["Object"], no.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (*c1, 1)
    rp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(vo.outputs["Color"], rp.inputs[0])
    b = principled(nt, (1, 1, 1, 1), rough)
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*c2, 1)
    return m


def _metal_roof(name):
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 1.0 / 0.40 * 0.5
    nt.links.new(tc.outputs["Object"], wv.inputs[0])
    b = principled(nt, (0.42, 0.16, 0.10, 1), 0.45, Metallic=0.6)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.3
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def make_materials():
    # Kayu — tona daripada foto rujukan (coklat sederhana-gelap luar, madu dalaman, lantai merah gelap)
    M["kayu_struktur"] = mat_tex("MAT_Kayu_Struktur_Gelap", "T_Kayu_Ira_BC.png", "T_Kayu_Ira_H.png",
                                 tint=(0.52, 0.36, 0.27), rough=0.55, bump=0.15, hue_var=0.08)
    M["kayu_dinding"] = mat_tex("MAT_Kayu_Dinding_Papan", "T_Kayu_Papan_BC.png", "T_Kayu_Papan_H.png",
                                tint=(0.78, 0.55, 0.40), rough=0.6, bump=0.25, hue_var=0.05)
    M["kayu_tegak"] = mat_tex("MAT_Kayu_Papan_Tegak_Tebar_Layar", "T_Kayu_Papan_BC.png", "T_Kayu_Papan_H.png",
                              tint=(0.70, 0.48, 0.34), rough=0.6, bump=0.25)
    tr = M["kayu_tegak"].node_tree.nodes["Mapping"]
    tr.inputs["Rotation"].default_value = (0, math.pi / 2, 0)
    M["kayu_lantai"] = mat_tex("MAT_Kayu_Lantai_Merah_Gelap", "T_Kayu_Papan_BC.png", "T_Kayu_Papan_H.png",
                               tint=(0.62, 0.36, 0.26), rough=0.32, bump=0.2, coat=0.3)
    M["kayu_dalam"] = mat_tex("MAT_Kayu_Dalaman_Madu", "T_Kayu_Ira_BC.png", "T_Kayu_Ira_H.png",
                              tint=(0.95, 0.74, 0.55), rough=0.5, bump=0.1, hue_var=0.07)
    M["kayu_bilah"] = mat_tex("MAT_Kayu_Bilah_Panel", "T_Kayu_Ira_BC.png", "T_Kayu_Ira_H.png",
                              tint=(0.62, 0.42, 0.30), rough=0.55, bump=0.1)
    M["kayu_perabot"] = mat_tex("MAT_Kayu_Perabot_Jati", "T_Kayu_Ira_BC.png", "T_Kayu_Ira_H.png",
                                tint=(0.72, 0.48, 0.32), rough=0.35, bump=0.08, coat=0.2, hue_var=0.05)
    M["kayu_tanda"] = mat_tex("MAT_Kayu_Papan_Tanda_Gelap", "T_Kayu_Ira_BC.png", "T_Kayu_Ira_H.png",
                              tint=(0.30, 0.18, 0.12), rough=0.4, bump=0.1, coat=0.3)
    # Bumbung: genting terracotta (paksi tempatan X = arah cerun), anyaman buluh lapik bawah
    M["genting"] = mat_tex("MAT_Genting_Terracotta", "T_Genting_BC.png", "T_Genting_H.png",
                           tint=(1.0, 0.97, 0.95), rough=0.6, bump=1.6, rotz=math.pi / 2, hue_var=0.06)
    M["perabung"] = mat_simple("MAT_Genting_Perabung", (0.45, 0.16, 0.09), 0.6)
    M["anyaman"] = mat_tex("MAT_Anyaman_Buluh_Kelarai", "T_Anyaman_Buluh_BC.png", "T_Anyaman_Buluh_H.png",
                           tint=(1.0, 0.92, 0.80), rough=0.65, bump=0.4)
    M["bumbung_logam"] = _metal_roof("MAT_Bumbung_Logam_Berpenebat_Terracotta")
    M["bata"] = mat_tex("MAT_Bata_Terdedah", "T_Bata_BC.png", "T_Bata_H.png", tint=(1, 1, 1), rough=0.88, bump=0.6)
    M["plaster"] = mat_simple("MAT_Plaster_Putih_Suam", (0.80, 0.76, 0.69), 0.8)
    M["jubin_lantai"] = mat_tex("MAT_Jubin_Kasar_Anti_Gelincir", "T_Jubin_Kasar_BC.png", "T_Jubin_Kasar_H.png",
                                tint=(0.95, 0.92, 0.88), rough=0.75, bump=0.5)
    M["jubin_dinding"] = mat_tex("MAT_Jubin_Dinding_Zon_Basah", "T_Jubin_Kasar_BC.png", "T_Jubin_Kasar_H.png",
                                 tint=(1.25, 1.2, 1.12), rough=0.35, bump=0.2)
    M["kerawang"] = _alpha_wood("MAT_Kerawang_Ukiran_Tebuk", (0.62, 0.42, 0.30))
    M["kaca_kabur"] = _glass("MAT_Kaca_Kabur_Privasi", 0.35)
    M["kaca"] = _glass("MAT_Kaca_Jernih", 0.02)
    M["kain_krim"] = _fabric("MAT_Kain_Langsir_Krim", (0.93, 0.89, 0.80), translucent=0.45)
    M["kain_cadar"] = _fabric("MAT_Kain_Cadar_Putih", (0.94, 0.93, 0.90))
    M["kain_jalur"] = _fabric("MAT_Kain_Selimut_Jalur", (0.92, 0.90, 0.85), stripes=(9.0, (0.16, 0.22, 0.38)))
    M["kain_tuala"] = _fabric("MAT_Kain_Tuala_Krim", (0.88, 0.80, 0.66))
    M["kain_kusyen"] = _fabric("MAT_Kain_Kusyen_Hijau_Pandan", (0.30, 0.40, 0.25))
    M["kain_kusyen2"] = _fabric("MAT_Kain_Kusyen_Terracotta", (0.62, 0.30, 0.18))
    M["seramik"] = mat_simple("MAT_Seramik_Putih", (0.92, 0.92, 0.90), 0.08, **{"Coat Weight": 0.5})
    M["krom"] = mat_simple("MAT_Logam_Krom", (0.85, 0.85, 0.85), 0.12, metallic=1.0)
    M["gangsa"] = mat_simple("MAT_Logam_Gangsa_Gelap_Talang", (0.18, 0.12, 0.08), 0.4, metallic=0.9)
    M["konkrit"] = mat_simple("MAT_Konkrit_Pelapik_Tiang", (0.52, 0.50, 0.46), 0.85)
    M["batu_laluan"] = _voronoi_stone("MAT_Batu_Laluan", (0.42, 0.40, 0.36), (0.62, 0.59, 0.54), 6)
    M["kerikil"] = _voronoi_stone("MAT_Kerikil_Putih", (0.30, 0.29, 0.27), (0.75, 0.73, 0.69), 60, 0.9)
    M["batu_sungai"] = _voronoi_stone("MAT_Batu_Sungai", (0.18, 0.17, 0.16), (0.38, 0.36, 0.33), 8, 0.6)
    M["rumput"] = _grass("MAT_Rumput_Tropika")
    M["tanah"] = mat_simple("MAT_Tanah_Gelap", (0.10, 0.07, 0.05), 0.95)
    M["daun"] = _leaf("MAT_Daun_Tropika", (0.05, 0.16, 0.04), (0.16, 0.32, 0.08))
    M["daun_pandan"] = _leaf("MAT_Daun_Pandan_Hiasan", (0.10, 0.28, 0.06), (0.32, 0.42, 0.10))
    M["daun_pakis"] = _leaf("MAT_Daun_Paku_Pakis", (0.08, 0.24, 0.05), (0.20, 0.38, 0.08))
    M["daun_kelapa"] = _leaf("MAT_Daun_Kelapa", (0.16, 0.26, 0.06), (0.32, 0.38, 0.12))
    M["buluh"] = mat_simple("MAT_Batang_Buluh_Hijau", (0.22, 0.30, 0.08), 0.35)
    M["batang_kelapa"] = _voronoi_stone("MAT_Batang_Kelapa", (0.22, 0.19, 0.16), (0.40, 0.36, 0.30), 14, 0.9)
    M["pasu"] = _voronoi_stone("MAT_Pasu_Batu_Krim", (0.55, 0.52, 0.47), (0.74, 0.71, 0.65), 18, 0.85)
    M["tempayan"] = mat_simple("MAT_Tempayan_Seramik_Gelap", (0.10, 0.07, 0.05), 0.25, **{"Coat Weight": 0.6})
    M["air"] = _glass("MAT_Air", 0.02, (0.6, 0.7, 0.7))
    M["botol"] = _glass("MAT_Kaca_Botol_Minyak_Ambar", 0.05, (0.75, 0.40, 0.10))
    M["rotan"] = M["anyaman"]
    M["huruf"] = mat_simple("MAT_Huruf_Papan_Tanda_Krim_Emas", (0.85, 0.68, 0.40), 0.3, metallic=0.6,
                            **{"Emission Color": (1.0, 0.78, 0.45, 1), "Emission Strength": 0.0})
    M["lampu"] = mat_emit("MAT_Emisi_Lampu_Suam_2700K", kelvin(2700), 6.0)
    M["lampu_led"] = mat_emit("MAT_Emisi_LED_Anak_Tangga", kelvin(2700), 8.0)
    M["kipas"] = M["kayu_perabot"]
    M["hitam"] = mat_simple("MAT_Logam_Hitam_Matte", (0.03, 0.03, 0.03), 0.5, metallic=0.5)
    M["poche"] = mat_simple("MAT_Poche_Keratan", (0.06, 0.05, 0.05), 0.9)
    M["poche"].use_fake_user = True   # digunakan hanya semasa render pelan/keratan
    M["kunyit"] = mat_simple("MAT_Bunga_Kuning", (0.95, 0.65, 0.08), 0.6)
    M["bunga_merah"] = mat_simple("MAT_Bunga_Merah_Jambu", (0.80, 0.10, 0.30), 0.6)
    return M
