"""Pencahayaan & dunia: siang (langit + matahari) dan senja (langit senja + lampu suam)."""
import math

import bpy
from mathutils import Vector

from adt_common import *  # noqa
from adt_cameras import look_rot

SUN_ELEV = 48.0      # darjah
SUN_AZ = -38.0       # putaran Z (cahaya datang dari kiri-hadapan)


def light(name, kind, loc, c, energy, color=(1, 1, 1), size=0.1, rot=None, target=None, spot=None, portal=False,
          size_y=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y else size
        if portal:
            ld.cycles.is_portal = True
    if kind == "SPOT" and spot:
        ld.spot_size = math.radians(spot[0])
        ld.spot_blend = spot[1]
    if kind == "SUN":
        ld.angle = math.radians(1.2)
    ob = bpy.data.objects.new(name, ld)
    ob.visible_camera = False      # lampu tidak kelihatan sebagai panel putih dalam render
    ob.location = loc
    if target is not None:
        ob.rotation_euler = look_rot(loc, target)
    elif rot is not None:
        ob.rotation_euler = rot
    c.objects.link(ob)
    return ob


def world_day():
    w = bpy.data.worlds.new("WLD_Siang_Langit_Tropika")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = False
    sky.sun_elevation = math.radians(SUN_ELEV)
    sky.sun_rotation = math.radians(SUN_AZ + 180)
    sky.air_density = 1.0
    sky.aerosol_density = 2.5
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[1].default_value = 0.22
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def world_dusk():
    w = bpy.data.worlds.new("WLD_Senja")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    els = rp.color_ramp.elements
    els[0].position = 0.0
    els[0].color = (0.015, 0.014, 0.018, 1)
    els[1].position = 0.50
    els[1].color = (0.85, 0.42, 0.20, 1)
    e = els.new(0.56)
    e.color = (0.55, 0.36, 0.38, 1)
    e = els.new(0.66)
    e.color = (0.16, 0.19, 0.36, 1)
    e = els.new(1.0)
    e.color = (0.020, 0.032, 0.090, 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = -1.0
    mr.inputs[2].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    nt.links.new(mr.outputs[0], rp.inputs[0])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[1].default_value = 0.55
    nt.links.new(rp.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def world_drawing():
    w = bpy.data.worlds.new("WLD_Lukisan_Putih")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    nt.nodes["Background"].inputs[1].default_value = 0.9
    return w


def lights(c_sun, c_int, c_dusk):
    warm = kelvin(2700)
    warm2 = kelvin(3000)
    # matahari siang
    light("LGT_Matahari_Siang", "SUN", (0, 0, 20), c_sun, 4.2, color=(1.0, 0.96, 0.90),
          rot=(math.radians(90 - SUN_ELEV), 0, math.radians(SUN_AZ)))
    # lampu dalaman (praktikal) — wujud dalam kedua-dua suasana
    for i, y in enumerate((1.55, 2.75)):
        light(f"LGT_Dalam_Lobi_Loket_{i + 1}", "POINT", (0, y, 2.53), c_int, 55, warm, 0.05)
    for s in (-1, 1):
        light(f"LGT_Dalam_Lobi_Dinding_{s:+d}", "POINT", (s * (XL - 0.14), 2.55, ZF + 1.75), c_int, 14, warm, 0.03)
    for n, s in ((1, -1), (2, 1)):
        xc = s * XC
        light(f"LGT_Dalam_BU{n}_Loket", "POINT", (xc, 1.30, ZW + 0.33), c_int, 70, warm, 0.06)
        light(f"LGT_Dalam_BU{n}_Lantun_Kasau", "AREA", (xc, 1.6, ZW + 0.02), c_int, 45, warm, 1.4,
              rot=(math.pi, 0, 0), size_y=2.4)
        for y in (0.69, 2.30):
            light(f"LGT_Dalam_BU{n}_Dinding_{y:.2f}", "POINT", (s * (XW - TW / 2 - 0.10), y, ZF + 1.70), c_int, 16, warm, 0.03)
        light(f"LGT_Dalam_BA{n}_Siling", "AREA", (s * 3.0, (Y1 + Y2) / 2, ZW - 0.20), c_int, 30, warm2, 0.6,
              rot=(0, 0, 0))
    # portal cahaya pada bukaan (bantu persampelan Cycles untuk cahaya siang masuk)
    light("LGT_Portal_Lobi_Hadapan", "AREA", (0, -0.02, 1.95), c_int, 1, (1, 1, 1), 2.3,
          rot=(math.pi / 2, 0, 0), portal=True, size_y=2.2)
    for n, s in ((1, -1), (2, 1)):
        light(f"LGT_Portal_BU{n}_Hadapan", "AREA", (s * XC, -0.06, ZF + 1.15), c_int, 1, (1, 1, 1), 3.0,
              rot=(math.pi / 2, 0, 0), portal=True, size_y=2.3)
        light(f"LGT_Portal_BU{n}_Sisi", "AREA", (s * (XW + 0.06), Y1 / 2, ZF + 1.15), c_int, 1, (1, 1, 1), 3.6,
              rot=(0, s * math.pi / 2, 0), portal=True, size_y=2.3)
    # lampu luar senja
    for n, s in ((1, -1), (2, 1)):
        xc = s * XC
        for dx in (-0.85, 0.85):
            light(f"LGT_Senja_Cucur_BU{n}_{dx:+.1f}", "SPOT", (xc + dx, -0.40, roof_top_z(abs(dx) + 0.3) - 0.28), c_dusk, 40,
                  warm, 0.04, target=(xc + dx, 0.2, 0.0), spot=(75, 0.6))
        light(f"LGT_Senja_Sorot_Tebar_Layar_{n}", "SPOT", (xc, -2.2, 0.15), c_dusk, 25, warm, 0.05,
              target=(xc, -0.1, ZW + 0.4), spot=(30, 0.8))
    light("LGT_Senja_Papan_Tanda", "AREA", (0, -0.75, 2.42), c_dusk, 14, warm, 2.0,
          target=(0, -0.30, 2.85), size_y=0.08)
    light("LGT_Senja_Lobi_Isi", "AREA", (0, 1.8, 2.80), c_dusk, 40, warm, 1.6, rot=(0, 0, 0))
    for i, (x, y) in enumerate(((-7.2, 5.8), (-11.5, 4.5), (7.6, 6.5), (4.5, 12.0))):
        light(f"LGT_Senja_Sorot_Kelapa_{i + 1}", "SPOT", (x + 0.6, y - 0.6, 0.15), c_dusk, 60, warm2, 0.05,
              target=(x + 0.3, y, 6.0), spot=(28, 0.7))
    for i, y in enumerate((-3.0, -6.0)):
        for s in (-1, 1):
            light(f"LGT_Senja_Bollard_{s:+d}_{i + 1}", "POINT", (s * 0.70, y, 0.30), c_dusk, 4, warm, 0.03)
    light("LGT_Senja_Taman_Belakang", "SPOT", (0.35, YN + 0.35, 0.10), c_dusk, 14, warm, 0.04, target=(-0.4, 5.3, 2.0),
          spot=(60, 0.8))
    light("LGT_Senja_Tangga_Belakang", "POINT", (0.0, (Y1 + YN) / 2, 2.55), c_dusk, 10, warm, 0.05)
    light("LGT_Senja_Tempat_Mandi", "POINT", (TMX - 0.80, TMY - 0.80, 1.95), c_dusk, 14, warm, 0.04)
    light("LGT_Senja_Tempat_Mandi_Isi", "AREA", (TMX, TMY, 2.25), c_dusk, 18, warm, 1.2, rot=(math.pi, 0, 0))
    for s in (-1, 1):
        light(f"LGT_Senja_Pasu_Tangga_{s:+d}", "SPOT", (s * 1.45, -1.55, 0.08), c_dusk, 10, warm, 0.03,
              target=(s * 1.45, -0.95, 1.0), spot=(50, 0.8))


def render_settings(sc, samples=128, pct=100):
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.015
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 10
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 4
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 24
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6.0
    sc.render.resolution_percentage = pct
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0
    sc.render.film_transparent = False
