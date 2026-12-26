"""Blender 5.3.1.0 PBR Material & World Sky Library for CIT Chennai v6_clean_build.

Rules enforced:
- Locate Principled BSDF via node.type == "BSDF_PRINCIPLED".
- World sky uses MULTIPLE_SCATTERING (fallback SINGLE_SCATTERING); never NISHITA.
- Self-contained texture reads from v6_clean_build/textures/.
"""
from __future__ import annotations

import math
import os
from typing import Any

import bpy

ROOT = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity"
V6_ROOT = os.path.join(ROOT, "06_blender_3d", "v6_clean_build")
TEX_DIR_V6 = os.path.join(V6_ROOT, "textures")

_MAT_CACHE: dict[str, bpy.types.Material] = {}
_IMG_CACHE: dict[str, bpy.types.Image] = {}


def reset_material_caches() -> None:
    _MAT_CACHE.clear()
    _IMG_CACHE.clear()


def _bsdf(mat: bpy.types.Material):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def set_input(node: bpy.types.Node, names: str | tuple[str, ...], val: Any) -> None:
    for n in (names if isinstance(names, (list, tuple)) else (names,)):
        if n in node.inputs:
            node.inputs[n].default_value = val
            return


def load_img(filename: str, colorspace: str = "sRGB") -> bpy.types.Image | None:
    key = f"{filename}::{colorspace}"
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]
    fp = filename if os.path.isabs(filename) else os.path.join(TEX_DIR_V6, filename)
    if not os.path.exists(fp):
        print(f"  [WARN] missing v6 texture: {fp}")
        return None
    img = bpy.data.images.load(fp, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    try:
        img.pack()
    except Exception:
        pass
    _IMG_CACHE[key] = img
    return img


def make_pbr_mat(
    name: str,
    color=(0.8, 0.8, 0.8, 1.0),
    rough: float = 0.65,
    metal: float = 0.0,
    spec: float = 0.45,
    alpha: float = 1.0,
    emission=None,
    em_strength: float = 0.0,
    noise_scale: float = 0.0,
    noise_amt: float = 0.0,
    albedo_tex: str | None = None,
    normal_tex: str | None = None,
    rough_tex: str | None = None,
    uv_scale: tuple[float, float] = (1.0, 1.0),
    normal_strength: float = 0.45,
    use_obj_coords: bool = False,
) -> bpy.types.Material:
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    if len(color) == 3:
        color = (color[0], color[1], color[2], 1.0)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["Object" if use_obj_coords else "UV"], mp.inputs["Vector"])

    # Base Color
    if albedo_tex and (img_alb := load_img(albedo_tex, "sRGB")) is not None:
        tex_a = nt.nodes.new("ShaderNodeTexImage")
        tex_a.image = img_alb
        if use_obj_coords:
            tex_a.projection = "BOX"
            tex_a.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], tex_a.inputs["Vector"])
        if color != (1.0, 1.0, 1.0, 1.0):
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.65
            mix.inputs[7].default_value = color
            nt.links.new(tex_a.outputs["Color"], mix.inputs[6])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tex_a.outputs["Color"], bsdf.inputs["Base Color"])
    elif noise_scale > 0.0 and noise_amt > 0.0:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.58
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (
            max(0.0, color[0] * (1.0 - noise_amt)),
            max(0.0, color[1] * (1.0 - noise_amt)),
            max(0.0, color[2] * (1.0 - noise_amt)),
            1.0,
        )
        ramp.color_ramp.elements[1].color = (
            min(1.0, color[0] * (1.0 + noise_amt)),
            min(1.0, color[1] * (1.0 + noise_amt)),
            min(1.0, color[2] * (1.0 + noise_amt)),
            1.0,
        )
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if not normal_tex:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = min(0.22, noise_amt * 0.75)
            nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        set_input(bsdf, "Base Color", color)

    # Roughness map or scalar
    if rough_tex and (img_r := load_img(rough_tex, "Non-Color")) is not None:
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.image = img_r
        nt.links.new(mp.outputs["Vector"], tex_r.inputs["Vector"])
        nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        set_input(bsdf, "Roughness", rough)

    # Normal map
    if normal_tex and (img_n := load_img(normal_tex, "Non-Color")) is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img_n
        nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    set_input(bsdf, "Metallic", metal)
    set_input(bsdf, ("Specular IOR Level", "Specular"), spec)

    if alpha < 0.999:
        set_input(bsdf, "Alpha", alpha)
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    if emission is not None and em_strength > 0.0:
        if len(emission) == 3:
            emission = (emission[0], emission[1], emission[2], 1.0)
        set_input(bsdf, ("Emission Color", "Emission"), emission)
        set_input(bsdf, "Emission Strength", em_strength)

    _MAT_CACHE[name] = mat
    return mat


def make_tex_mat(
    name: str,
    filename: str,
    rough: float = 0.52,
    metal: float = 0.0,
    spec: float = 0.45,
    em_strength: float = 0.0,
    scale_uv: tuple[float, float] = (1.0, 1.0),
    normal_tex: str | None = None,
    normal_strength: float = 0.3,
) -> bpy.types.Material:
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    img = load_img(filename, "sRGB")
    if img is None:
        return make_pbr_mat(name, (0.7, 0.7, 0.7, 1.0), rough=rough, metal=metal, spec=spec)
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale_uv[0], scale_uv[1], 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if normal_tex and (img_n := load_img(normal_tex, "Non-Color")) is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img_n
        nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    set_input(bsdf, "Roughness", rough)
    set_input(bsdf, "Metallic", metal)
    set_input(bsdf, ("Specular IOR Level", "Specular"), spec)
    if em_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        set_input(bsdf, "Emission Strength", em_strength)
    _MAT_CACHE[name] = mat
    return mat


def make_alpha_tex_mat(
    name: str,
    filename: str,
    rough: float = 0.55,
    metal: float = 0.4,
    spec: float = 0.4,
    clip_mode: bool = True,
    scale_uv: tuple[float, float] = (1.0, 1.0),
) -> bpy.types.Material:
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    img = load_img(filename, "sRGB")
    if img is None:
        return make_pbr_mat(name, (0.4, 0.4, 0.4, 0.5), rough=rough, alpha=0.5)
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale_uv[0], scale_uv[1], 1.0)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP" if not clip_mode else "REPEAT"
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    set_input(bsdf, "Roughness", rough)
    set_input(bsdf, "Metallic", metal)
    set_input(bsdf, ("Specular IOR Level", "Specular"), spec)
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP" if clip_mode else "BLEND"
    mat.use_backface_culling = False
    _MAT_CACHE[name] = mat
    return mat


def make_glass_mat(
    name: str = "Glass_Architectural",
    tint=(0.76, 0.90, 0.92, 1.0),
    rough: float = 0.06,
    alpha: float = 0.35,
    ior: float = 1.52,
) -> bpy.types.Material:
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    if len(tint) == 3:
        tint = (tint[0], tint[1], tint[2], 1.0)
    set_input(bsdf, "Base Color", tint)
    set_input(bsdf, "Roughness", rough)
    set_input(bsdf, "IOR", ior)
    set_input(bsdf, ("Specular IOR Level", "Specular"), 0.85)
    set_input(bsdf, ("Transmission Weight", "Transmission"), 0.65)
    set_input(bsdf, "Alpha", alpha)
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    _MAT_CACHE[name] = mat
    return mat


def make_water_mat(
    name: str = "Water_Turquoise",
    color=(0.03, 0.38, 0.48, 1.0),
    rough: float = 0.04,
    alpha: float = 0.56,
) -> bpy.types.Material:
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    set_input(bsdf, "Base Color", color)
    set_input(bsdf, "Roughness", rough)
    set_input(bsdf, "IOR", 1.333)
    set_input(bsdf, ("Specular IOR Level", "Specular"), 0.95)
    set_input(bsdf, ("Coat Weight", "Clearcoat"), 0.85)
    set_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    set_input(bsdf, ("Transmission Weight", "Transmission"), 0.15)
    set_input(bsdf, "Alpha", alpha)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "surface_render_method"):
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            pass
    _MAT_CACHE[name] = mat
    return mat


def setup_world_sky_v6(
    sun_elevation_deg: float = 36.0,
    sun_rotation_deg: float = 222.0,
    strength: float = 0.85,
) -> bpy.types.World:
    """Configure realistic sunny clouded sky HDRI (sky_sunny.exr ported from super blend),
    with clean fallback to Blender 5.3.1.0 physical sky (MULTIPLE_SCATTERING)."""
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("CIT_Sky_v6")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")

    hdri_path = os.path.join(TEX_DIR_V6, "sky_sunny.exr")
    if os.path.isfile(hdri_path):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env_img = bpy.data.images.load(hdri_path, check_existing=True)
        env.image = env_img
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(sun_rotation_deg - 90.0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.65
    else:
        bg.inputs["Strength"].default_value = strength
        sky = nt.nodes.new("ShaderNodeTexSky")
        enum_ids = [item.identifier for item in sky.bl_rna.properties["sky_type"].enum_items]
        if "MULTIPLE_SCATTERING" in enum_ids:
            sky.sky_type = "MULTIPLE_SCATTERING"
        elif "SINGLE_SCATTERING" in enum_ids:
            sky.sky_type = "SINGLE_SCATTERING"
        else:
            sky.sky_type = enum_ids[0]
        if hasattr(sky, "sun_disc"):
            sky.sun_disc = True
        if hasattr(sky, "sun_elevation"):
            sky.sun_elevation = math.radians(sun_elevation_deg)
        if hasattr(sky, "sun_rotation"):
            sky.sun_rotation = math.radians(sun_rotation_deg)
        if hasattr(sky, "air_density"):
            sky.air_density = 1.15
        if hasattr(sky, "dust_density"):
            sky.dust_density = 1.25
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Ensure a crisp warm directional Sun light exists for Cycles/EEVEE shadow definition
    if not any(o.type == "LIGHT" and o.data.type == "SUN" for o in scene.objects):
        sun_data = bpy.data.lights.new("CIT_Sun_Key", type="SUN")
        sun_data.energy = 3.6
        sun_data.color = (1.0, 0.96, 0.89)
        sun_data.angle = math.radians(1.2)
        sun_obj = bpy.data.objects.new("CIT_Sun_Key", sun_data)
        sun_obj.rotation_euler = (
            math.radians(90.0 - sun_elevation_deg),
            0.0,
            math.radians(sun_rotation_deg),
        )
        scene.collection.objects.link(sun_obj)
    return world


# === CAMPUS ARCHITECTURAL MATERIAL PRESETS ===
# Note: geom_v6._apply_box_uvs now outputs REAL-WORLD meter UVs (default 4.0m per repeat),
# so uv_scale=(1.0, 1.0) produces crisp micro-texture everywhere!

def mat_peach_hostel() -> bpy.types.Material:
    return make_pbr_mat(
        "Hostel_Peach_Stucco",
        (0.95, 0.66, 0.54, 1.0),
        rough=0.74,
        normal_tex="pbr_stucco_nrm.png",
        rough_tex="pbr_stucco_rough.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.38,
    )


def mat_yellow_trim() -> bpy.types.Material:
    return make_pbr_mat(
        "Hostel_Yellow_Trim",
        (0.90, 0.72, 0.14, 1.0),
        rough=0.62,
        normal_tex="pbr_stucco_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.28,
    )


def mat_terracotta() -> bpy.types.Material:
    return make_pbr_mat(
        "Terracotta_Sunshade_Tile",
        (0.92, 0.86, 0.80, 1.0),
        rough=0.72,
        albedo_tex="pbr_terracotta_albedo.png",
        normal_tex="pbr_terracotta_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.55,
    )


def mat_terracotta_accent() -> bpy.types.Material:
    """Signature burnt-orange / terracotta accent plaster on Main Block M central bay & parapet."""
    return make_pbr_mat(
        "MainBlock_Terracotta_Accent",
        (0.76, 0.30, 0.16, 1.0),
        rough=0.68,
        normal_tex="pbr_stucco_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.34,
    )


def mat_white_plaster() -> bpy.types.Material:
    return make_pbr_mat(
        "White_Arch_Plaster",
        (0.88, 0.88, 0.86, 1.0),
        rough=0.68,
        normal_tex="pbr_stucco_nrm.png",
        rough_tex="pbr_stucco_rough.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.32,
    )


def mat_cream_mustard() -> bpy.types.Material:
    return make_pbr_mat(
        "CWing_Cream_Plaster",
        (0.88, 0.81, 0.65, 1.0),
        rough=0.70,
        normal_tex="pbr_stucco_nrm.png",
        rough_tex="pbr_stucco_rough.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.34,
    )


def mat_mustard_pilaster() -> bpy.types.Material:
    return make_pbr_mat(
        "CWing_Mustard_Pilaster",
        (0.80, 0.60, 0.15, 1.0),
        rough=0.65,
        normal_tex="pbr_stucco_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.32,
    )


def mat_corrugated_metal(name: str = "Corrugated_Silver_Roof", color=(0.74, 0.77, 0.80, 1.0), rough: float = 0.36, metal: float = 0.72) -> bpy.types.Material:
    return make_pbr_mat(
        name,
        color,
        rough=rough,
        metal=metal,
        spec=0.72,
        albedo_tex="pbr_corrugated_metal_albedo.png",
        normal_tex="pbr_corrugated_metal_nrm.png",
        uv_scale=(1.6, 1.6),
        normal_strength=1.15,
    )


def mat_solar_clean() -> bpy.types.Material:
    return make_tex_mat(
        "Solar_Array_Clean_PV",
        "pbr_solar_clean.png",
        rough=0.14,
        metal=0.62,
        spec=0.88,
    )


def mat_solar_rack() -> bpy.types.Material:
    return make_pbr_mat(
        "Solar_Rack_Aluminum",
        (0.56, 0.60, 0.64, 1.0),
        rough=0.38,
        metal=0.84,
        spec=0.72,
    )


def mat_barrel_vault_metal() -> bpy.types.Material:
    return make_pbr_mat(
        "Roof_Barrel_Vault_Silver",
        (0.68, 0.72, 0.76, 1.0),
        rough=0.32,
        metal=0.74,
        spec=0.82,
        albedo_tex="pbr_corrugated_metal_albedo.png",
        normal_tex="pbr_corrugated_metal_nrm.png",
        uv_scale=(1.4, 1.4),
        normal_strength=0.65,
    )


def mat_window_cit_glass(name: str = "Win_CIT_GreenGlass") -> bpy.types.Material:
    return make_tex_mat(
        name,
        "pbr_window_cit_glass.png",
        rough=0.08,
        metal=0.18,
        spec=0.92,
    )


def mat_thatch() -> bpy.types.Material:
    return make_tex_mat(
        "Hut_Thatch_Woven",
        "pbr_thatch_albedo.png",
        rough=0.92,
        scale_uv=(3.0, 2.0),
    )


def mat_oat_granite() -> bpy.types.Material:
    return make_tex_mat(
        "OAT_Granite_Speckled",
        "pbr_oat_granite.png",
        rough=0.40,
        spec=0.62,
        scale_uv=(1.2, 1.2),
    )


def mat_parking_asphalt() -> bpy.types.Material:
    return make_pbr_mat(
        "Parking_Asphalt_Dark",
        (0.92, 0.92, 0.94, 1.0),
        rough=0.82,
        albedo_tex="pbr_parking_asphalt.png",
        normal_tex="pbr_asphalt_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.45,
    )


def mat_charcoal_granite() -> bpy.types.Material:
    return make_tex_mat(
        "Charcoal_Granite_Wall",
        "real_charcoal_granite_wall.png",
        rough=0.28,
        spec=0.65,
        scale_uv=(2.0, 1.0),
    )


def mat_sandstone() -> bpy.types.Material:
    return make_pbr_mat(
        "Carved_Sandstone",
        (0.84, 0.72, 0.50, 1.0),
        rough=0.76,
        noise_scale=6.0,
        noise_amt=0.14,
    )


def mat_emerald_canopy() -> bpy.types.Material:
    return make_glass_mat(
        "Canteen_Emerald_Canopy",
        tint=(0.06, 0.68, 0.52, 1.0),
        rough=0.16,
        alpha=0.68,
        ior=1.49,
    )


def mat_wood_planks() -> bpy.types.Material:
    return make_tex_mat(
        "Wood_Slats_Warm",
        "real_security_wood_slats.png",
        rough=0.58,
        scale_uv=(1.5, 1.0),
    )


def mat_brushed_ss() -> bpy.types.Material:
    return make_pbr_mat(
        "Brushed_Stainless_Steel",
        (0.76, 0.78, 0.80, 1.0),
        rough=0.26,
        metal=0.92,
        spec=0.80,
    )


def mat_asphalt() -> bpy.types.Material:
    return make_pbr_mat(
        "Road_Asphalt_PBR",
        (0.86, 0.86, 0.88, 1.0),
        rough=0.80,
        albedo_tex="pbr_asphalt_albedo.png",
        normal_tex="pbr_asphalt_nrm.png",
        rough_tex="pbr_asphalt_rough.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.55,
    )


def mat_concrete_sidewalk() -> bpy.types.Material:
    return make_pbr_mat(
        "Concrete_Sidewalk_PBR",
        (0.64, 0.63, 0.60, 1.0),
        rough=0.84,
        normal_tex="pbr_stucco_nrm.png",
        rough_tex="pbr_stucco_rough.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.38,
    )


def mat_cricket_turf() -> bpy.types.Material:
    return make_pbr_mat(
        "Ground_Cricket_Turf",
        (1.0, 1.0, 1.0, 1.0),
        rough=0.88,
        albedo_tex="pbr_cricket_turf_striped.png",
        normal_tex="pbr_turf_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.45,
    )


def mat_herringbone_paver() -> bpy.types.Material:
    return make_pbr_mat(
        "Herringbone_Brick_Paver",
        (1.0, 1.0, 1.0, 1.0),
        rough=0.78,
        albedo_tex="pbr_herringbone_albedo.png",
        normal_tex="pbr_herringbone_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.65,
    )


def mat_tree_bark() -> bpy.types.Material:
    return make_pbr_mat(
        "Tree_Bark_PBR",
        (1.0, 1.0, 1.0, 1.0),
        rough=0.90,
        albedo_tex="pbr_bark_albedo.png",
        normal_tex="pbr_bark_nrm.png",
        uv_scale=(1.0, 1.0),
        normal_strength=0.65,
    )


def mat_leaf_deep() -> bpy.types.Material:
    return make_pbr_mat(
        "Tree_Leaf_Deep",
        (0.055, 0.19, 0.035, 1.0),
        rough=0.68,
        spec=0.35,
        noise_scale=9.0,
        noise_amt=0.22,
    )


def mat_leaf_bright() -> bpy.types.Material:
    return make_pbr_mat(
        "Tree_Leaf_Bright",
        (0.095, 0.28, 0.055, 1.0),
        rough=0.64,
        spec=0.38,
        noise_scale=9.0,
        noise_amt=0.20,
    )


def mat_campus_ground_terrain() -> bpy.types.Material:
    """Multi-octave procedural PBR ground blending Tamil Nadu red-ochre earth, grass & gravel."""
    name = "Terrain_Campus_Ground"
    if name in _MAT_CACHE:
        return _MAT_CACHE[name]
    mat = bpy.data.materials.new(name)
    nt, bsdf = _bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Macro grass vs soil patches
    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 0.015
    ns1.inputs["Detail"].default_value = 7.0
    ns1.inputs["Roughness"].default_value = 0.62

    # Fine gravel & dry soil variation
    ns2 = nt.nodes.new("ShaderNodeTexNoise")
    ns2.inputs["Scale"].default_value = 0.35
    ns2.inputs["Detail"].default_value = 8.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[0].color = (0.31, 0.23, 0.15, 1.0)  # warm red-ochre earth
    e_mid = ramp.color_ramp.elements.new(0.55)
    e_mid.color = (0.28, 0.31, 0.17, 1.0)  # dry grassy soil
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.16, 0.27, 0.11, 1.0)  # vegetated green

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.28

    ramp_fine = nt.nodes.new("ShaderNodeValToRGB")
    ramp_fine.color_ramp.elements[0].color = (0.78, 0.76, 0.72, 1.0)
    ramp_fine.color_ramp.elements[1].color = (1.15, 1.12, 1.08, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18

    nt.links.new(tc.outputs["Object"], ns1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns2.inputs["Vector"])
    nt.links.new(ns1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ns2.outputs["Fac"], ramp_fine.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(ramp_fine.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(ns2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    set_input(bsdf, "Roughness", 0.90)
    set_input(bsdf, ("Specular IOR Level", "Specular"), 0.22)
    _MAT_CACHE[name] = mat
    return mat
